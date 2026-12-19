"""Render 3 Week 1 Batch 2 YouTube Shorts for @AussieHomeUpkeep (APPROVE-FIRST LOCKED).

Upgrades over Batch 1 v2:
- Pure FFmpeg filtergraph compositing (Backend/visuals.py) with alternating Ken Burns
  motion, xfade transitions, subtle dark vignette scrim, step-badged callout cards,
  animated safe-zone progress bar, and licensed-tradie disclaimer strip.
- Kinetic word-highlighted ASS captions (Backend/captions.py) driven directly from
  edge-tts WordBoundary millisecond timings.
- Automated Publish-Guard QC (Backend/qc.py) with ffprobe, volumedetect/silencedetect,
  local CPU faster-whisper transcript accuracy check ($0), SHA-256, and 3-frame export.
- ZERO public uploads.
"""

from __future__ import annotations

import json
import os
import sys
import time
import uuid
from pathlib import Path
from typing import Dict, List, Set

from dotenv import load_dotenv

REPO_ROOT = Path(__file__).resolve().parents[1]
BACKEND_DIR = REPO_ROOT / "Backend"
sys.path.insert(0, str(BACKEND_DIR))

load_dotenv(REPO_ROOT / ".env")

from captions import validate_ass_safe_zone, write_kinetic_ass_file  # noqa: E402
from qc import run_publish_guard  # noqa: E402
import requests  # noqa: E402
from search import search_for_stock_videos  # noqa: E402
from templates.au_home_services import ShortsTemplate, list_templates  # noqa: E402
from tts_engine import WordTiming, synthesize_speech  # noqa: E402
from utils import FONTS_DIR, SUBTITLES_DIR, TEMP_DIR  # noqa: E402
from video import CalloutOverlay, prepare_clean_audio_with_offset, save_video  # noqa: E402
from visuals import RenderSpec, render_broadcast_short  # noqa: E402

OUTPUT_DIR = REPO_ROOT / "output" / "w1b2-aussie-home-upkeep"
W1B1_MANIFEST = REPO_ROOT / "output" / "w1-aussie-home-upkeep" / "manifest.json"
EDGE_VOICE = "en-AU-WilliamNeural"
EDGE_RATE = "+8%"
EDGE_PITCH = "+1Hz"
CLIPS_PER_SHORT = 6  # ~4.5-5s total / 6 clips -> ~2.5-3.2s pacing per cut!


def _load_b1_used_urls() -> Set[str]:
    """Load Batch 1 Pixabay URLs so Batch 2 has zero clip overlap with Batch 1."""
    used: Set[str] = set()
    if W1B1_MANIFEST.exists():
        try:
            data = json.loads(W1B1_MANIFEST.read_text(encoding="utf-8"))
            for item in data.get("shorts", []):
                for url in item.get("clip_urls", []):
                    used.add(str(url))
        except Exception:
            pass
    return used


OFF_TOPIC_TAGS = {
    "desert", "canyon", "coffee", "espresso", "cafe", "mall", "escalator",
    "subway", "metro", "train", "station", "airport", "library", "bookstore",
    "restaurant", "beach", "ocean", "mountain", "forest", "dog", "cat", "car",
    "traffic", "airplane", "crowd", "shopping", "fashion", "concert",
    "fish", "aquarium", "underwater", "sea", "coral", "shark", "animal",
    "cartoon", "animation", "anime", "illustration", "3d", "abstract", "space",
    "galaxy", "yoga", "fitness", "workout", "gym", "dance", "party",
}


def _search_pixabay_filtered(query: str, per_page: int = 12) -> List[str]:
    """Query Pixabay Video API and filter out off-topic tagged clips."""
    api_key = os.getenv("PIXABAY_API_KEY", "").strip()
    if not api_key:
        return search_for_stock_videos(query=query, api_key="", it=per_page, min_dur=4)
    resp = requests.get(
        "https://pixabay.com/api/videos/",
        params={"key": api_key, "q": query, "per_page": per_page, "video_type": "film", "safesearch": "true"},
        timeout=20,
    )
    resp.raise_for_status()
    hits = resp.json().get("hits", [])
    urls: List[str] = []
    for hit in hits:
        if int(hit.get("duration", 0)) < 4:
            continue
        tags = {t.strip().lower() for t in str(hit.get("tags", "")).split(",") if t.strip()}
        if tags & OFF_TOPIC_TAGS:
            continue
        videos = hit.get("videos", {})
        best = videos.get("large") or videos.get("medium") or videos.get("small") or {}
        url = best.get("url", "")
        if url:
            urls.append(url)
    return urls


def _pick_distinct_clips(
    queries: tuple[str, ...],
    used_urls: Set[str],
    *,
    target_count: int = CLIPS_PER_SHORT,
) -> List[str]:
    """Fetch distinct on-topic Pixabay clips with zero reuse across Shorts."""
    picked: List[str] = []
    for query in queries:
        if len(picked) >= target_count:
            break
        urls = _search_pixabay_filtered(query, per_page=15)
        for url in urls:
            if url not in used_urls:
                used_urls.add(url)
                picked.append(url)
                break
    # Top up from queries if still under target_count
    if len(picked) < target_count:
        for query in queries:
            if len(picked) >= target_count:
                break
            for url in _search_pixabay_filtered(query, per_page=20):
                if url not in used_urls:
                    used_urls.add(url)
                    picked.append(url)
                    if len(picked) >= target_count:
                        break
    if len(picked) < 4:
        raise RuntimeError(f"Only found {len(picked)} distinct clips for queries={queries}")
    return picked


def _build_timed_callouts(template: ShortsTemplate, total_duration: float) -> List[CalloutOverlay]:
    """Distribute hook (0.0s..3.2s) and subsequent tip/stat callouts cleanly across duration."""
    callouts: List[CalloutOverlay] = []
    specs = list(template.callouts)
    if not specs:
        return callouts

    hook_end = min(3.2, total_duration * 0.15)
    callouts.append(CalloutOverlay(text=specs[0].text, start=0.0, end=hook_end, kind="hook"))

    rest = specs[1:]
    if rest:
        span = max(1.0, total_duration - hook_end - 0.3)
        step = span / len(rest)
        for idx, spec in enumerate(rest):
            start_t = hook_end + idx * step
            end_t = min(total_duration - 0.1, start_t + step - 0.08)
            callouts.append(CalloutOverlay(text=spec.text, start=start_t, end=end_t, kind=spec.kind))
    return callouts


def _probe_audio_duration(path: str) -> float:
    import subprocess

    proc = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            path,
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return float(proc.stdout.strip())


def render_single_short(template: ShortsTemplate, used_urls: Set[str]) -> Dict[str, object]:
    """Render and QC one Batch 2 Short end-to-end."""
    t0 = time.perf_counter()
    script = (template.curated_script or "").strip()
    if not script:
        raise ValueError(f"Template {template.slug} missing curated_script")

    # 1. Fetch distinct Pixabay clips & download locally
    clip_urls = _pick_distinct_clips(template.search_queries, used_urls, target_count=CLIPS_PER_SHORT)
    clip_paths = [save_video(url, directory=str(TEMP_DIR)) for url in clip_urls]

    # 2. Synthesize natural AU neural voice + WordBoundary timings
    raw_audio = str(TEMP_DIR / f"b2-edge-{uuid.uuid4()}.mp3")
    tts_res = synthesize_speech(
        text=script,
        output_path=raw_audio,
        voice=EDGE_VOICE,
        provider="edge_strict",
        rate=EDGE_RATE,
        pitch=EDGE_PITCH,
    )

    # 3. Clean & loudnorm voiceover (-14 LUFS, -1.5 dBTP, instant 0.0s start)
    clean_audio = str(TEMP_DIR / f"b2-clean-{uuid.uuid4()}.mp3")
    clean_audio_path, leading_trim_s = prepare_clean_audio_with_offset(tts_res.audio_path, clean_audio)
    audio_dur = _probe_audio_duration(clean_audio_path)

    shifted_timings: List[WordTiming] = [
        WordTiming(
            start=max(0.0, wt.start - leading_trim_s),
            end=max(0.05, wt.end - leading_trim_s),
            text=wt.text,
        )
        for wt in tts_res.word_timings
    ]

    # 4. Generate kinetic word-highlighted ASS subtitles & verify safe zones
    ass_path = str(SUBTITLES_DIR / f"b2-{template.slug}.ass")
    write_kinetic_ass_file(shifted_timings, ass_path, font_name="Inter", font_size=62)
    ass_check = validate_ass_safe_zone(Path(ass_path).read_text(encoding="utf-8"))
    if not ass_check["passed"]:
        raise RuntimeError(f"ASS safe-zone validation failed for {template.slug}: {ass_check}")

    # 5. Render broadcast Short via pure FFmpeg filtergraph
    output_mp4 = str(OUTPUT_DIR / template.output_filename)
    callouts = _build_timed_callouts(template, audio_dur)
    font_path = str((FONTS_DIR / "bold_font.ttf").resolve())
    spec = RenderSpec(
        output_path=output_mp4,
        audio_path=clean_audio_path,
        clip_paths=clip_paths,
        ass_path=ass_path,
        callouts=callouts,
        disclaimer_text=template.disclaimer_text,
        font_path=font_path,
    )
    render_broadcast_short(spec)
    render_wall_s = round(time.perf_counter() - t0, 2)

    # 6. Automated Publish-Guard QC (ffprobe + audio + local faster-whisper + SHA-256 + 3 frames)
    frames_dir = str(OUTPUT_DIR / "frames" / template.slug)
    qc_report = run_publish_guard(
        output_mp4,
        reference_script=script,
        frames_dir=frames_dir,
        run_whisper=True,
        whisper_model="base.en",
    )

    return {
        "slug": template.slug,
        "pillar": template.pillar,
        "title": template.title,
        "output_path": output_mp4,
        "render_wall_seconds": render_wall_s,
        "tts": {
            "provider": tts_res.provider,
            "voice": tts_res.voice,
            "rate": tts_res.rate,
            "pitch": EDGE_PITCH,
            "word_count": len(tts_res.word_timings),
            "leading_trim_s": round(leading_trim_s, 3),
        },
        "ass_safe_zone": ass_check,
        "clip_count": len(clip_urls),
        "clip_urls": clip_urls,
        "script": script,
        "qc": qc_report.to_dict(),
    }


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    used_urls = _load_b1_used_urls()
    templates = list_templates(batch="w1b2")
    if len(templates) != 3:
        raise RuntimeError(f"Expected 3 w1b2 templates, found {len(templates)}")

    results: List[Dict[str, object]] = []
    for tmpl in templates:
        print(f"=== Rendering {tmpl.slug} -> {tmpl.output_filename} ===", flush=True)
        res = render_single_short(tmpl, used_urls)
        qc = res["qc"]
        print(
            f"  DONE in {res['render_wall_seconds']}s | QC passed={qc['passed']} | "
            f"dur={qc['ffprobe']['duration_s']}s | sha256={qc['sha256'][:16]}... | "
            f"whisper_acc={qc['whisper'].get('word_accuracy_pct')}% "
            f"(recall={qc['whisper'].get('token_recall_pct')}%)",
            flush=True,
        )
        if not qc["passed"]:
            print(f"  QC FAILURES: {qc['failures']}", flush=True)
        results.append(res)

    manifest_path = OUTPUT_DIR / "manifest.json"
    manifest = {
        "batch": "w1b2",
        "visibility": "private",
        "channel": "@AussieHomeUpkeep",
        "shorts": results,
    }
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Manifest written to {manifest_path}", flush=True)


if __name__ == "__main__":
    main()
