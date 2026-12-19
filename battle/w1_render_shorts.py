"""Deterministic Week 1 renderer (v2 — Neural AU Voice + WordBoundary Captions).

Uses local Ollama llama3.1:8b, Pixabay Video API, Microsoft Edge Neural TTS
(en-AU-WilliamNeural, rate=+7%, WordBoundary exact captions), -15 LUFS loudnorm,
safe-zone callout cards, and outputs 3 1080x1920 H.264/AAC MP4s to
output/w1-aussie-home-upkeep/ without uploading publicly.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import Dict, List, Set, Tuple
from uuid import uuid4

import requests
from dotenv import load_dotenv
from moviepy import AudioFileClip

PROJECT_ROOT = Path(__file__).resolve().parents[1]
BACKEND_DIR = PROJECT_ROOT / "Backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

load_dotenv(PROJECT_ROOT / ".env")

from search import search_for_stock_videos  # noqa: E402
from templates.au_home_services import (  # noqa: E402
    ShortsTemplate,
    build_script_prompt,
    list_templates,
)
from tts_engine import synthesize_speech, word_timings_to_srt  # noqa: E402
from utils import SUBTITLES_DIR, TEMP_DIR  # noqa: E402
from video import (  # noqa: E402
    CalloutOverlay,
    combine_videos,
    generate_video,
    prepare_clean_audio_with_offset,
    save_video,
)

OUTPUT_DIR = PROJECT_ROOT / "output" / "w1-aussie-home-upkeep"
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434").rstrip("/")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.1:8b")
NEURAL_VOICE = os.getenv("EDGE_TTS_VOICE", "en-AU-WilliamNeural")
NEURAL_RATE = os.getenv("EDGE_TTS_RATE", "+7%")


def _clean_loop_script(raw: str, template: ShortsTemplate) -> str:
    """Ensure script is crisp, free of markdown/labels, and ends cleanly on loop_closer without repeating line 1."""
    cleaned = re.sub(r"\s+", " ", raw.replace("*", "").replace("#", "")).strip().strip('"')
    # Remove accidental repeated opening sentence after loop_closer
    closer = template.loop_closer.strip()
    lower_cleaned = cleaned.lower()
    lower_closer = closer.lower()
    idx = lower_cleaned.rfind(lower_closer)
    if idx != -1 and idx > len(cleaned) // 2:
        cleaned = cleaned[: idx + len(closer)].rstrip(" .,:;") + "."
    elif not lower_cleaned.endswith(lower_closer) and not lower_cleaned.endswith(lower_closer + "."):
        cleaned = cleaned.rstrip(" .,:;") + ". " + closer + "."
    return cleaned


def generate_grounded_script(template: ShortsTemplate) -> Tuple[str, int, int]:
    """Generate a tight 25-34s spoken script via local Ollama and return (script, prompt_tokens, eval_tokens)."""
    prompt = build_script_prompt(template)
    response = requests.post(
        f"{OLLAMA_BASE_URL}/api/chat",
        json={
            "model": OLLAMA_MODEL,
            "stream": False,
            "options": {"temperature": 0.3, "num_predict": 180},
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "You write crisp, natural Australian home maintenance YouTube Shorts voiceovers. "
                        "Never use markdown, bullet points, titles, emojis, or speaker labels. "
                        "Return only natural spoken sentences ready for neural text-to-speech."
                    ),
                },
                {"role": "user", "content": prompt},
            ],
        },
        timeout=120,
    )
    response.raise_for_status()
    payload = response.json()
    raw = (payload.get("message", {}).get("content") or "").strip()
    cleaned = _clean_loop_script(raw, template)
    prompt_tokens = int(payload.get("prompt_eval_count") or 0)
    eval_tokens = int(payload.get("eval_count") or 0)
    return cleaned, prompt_tokens, eval_tokens


def build_timed_callouts(template: ShortsTemplate, total_duration: float) -> List[CalloutOverlay]:
    """Distribute hook (0.0-3.0s) and checklist/stat callout cards across the Short."""
    specs = list(template.callouts)
    if not specs:
        return []
    hook_end = min(3.0, total_duration)
    overlays = [CalloutOverlay(text=specs[0].text, start=0.0, end=hook_end, kind=specs[0].kind)]
    rest = specs[1:]
    if rest and total_duration > hook_end:
        remaining = total_duration - hook_end
        step = remaining / len(rest)
        for idx, spec in enumerate(rest):
            s = hook_end + idx * step
            e = total_duration if idx == len(rest) - 1 else (hook_end + (idx + 1) * step)
            overlays.append(CalloutOverlay(text=spec.text, start=s, end=e, kind=spec.kind))
    return overlays


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def probe_video(path: Path) -> Dict[str, object]:
    """Collect ffprobe metadata, ffmpeg volumedetect, and silencedetect stats."""
    probe = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration,size,bit_rate:stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate",
            "-of",
            "json",
            str(path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    info = json.loads(probe.stdout)
    vol = subprocess.run(
        ["ffmpeg", "-i", str(path), "-af", "volumedetect", "-f", "null", "-"],
        capture_output=True,
        text=True,
        check=False,
    )
    mean_vol = re.search(r"mean_volume:\s*([-0-9.]+)\s*dB", vol.stderr)
    max_vol = re.search(r"max_volume:\s*([-0-9.]+)\s*dB", vol.stderr)

    sil = subprocess.run(
        ["ffmpeg", "-i", str(path), "-af", "silencedetect=noise=-40dB:d=0.35", "-f", "null", "-"],
        capture_output=True,
        text=True,
        check=False,
    )
    silence_starts = [float(m) for m in re.findall(r"silence_start:\s*([0-9.]+)", sil.stderr)]
    silence_durations = [float(m) for m in re.findall(r"silence_duration:\s*([0-9.]+)", sil.stderr)]
    dead_silence_at_zero = any(s < 0.05 for s in silence_starts)

    return {
        "format": info.get("format", {}),
        "streams": info.get("streams", []),
        "mean_volume_db": float(mean_vol.group(1)) if mean_vol else None,
        "max_volume_db": float(max_vol.group(1)) if max_vol else None,
        "silence_events": len(silence_starts),
        "silence_durations": silence_durations,
        "dead_silence_at_0s": dead_silence_at_zero,
    }


def render_one(template: ShortsTemplate, used_urls: Set[str]) -> Dict[str, object]:
    t0 = time.perf_counter()
    print(f"\n=== Rendering {template.slug} ({template.pillar}) ===")

    script, prompt_tokens, eval_tokens = generate_grounded_script(template)
    print(f"[script] ({len(script.split())} words, ollama {prompt_tokens}+{eval_tokens} tokens):\n  {script}")

    selected_urls: List[str] = []
    for query in template.search_queries:
        candidates = search_for_stock_videos(
            query,
            os.getenv("PEXELS_API_KEY"),
            15,
            5,
            provider="pixabay",
            pixabay_api_key=os.getenv("PIXABAY_API_KEY"),
            prefer_vertical=True,
            exclude_urls=used_urls,
        )
        for url in candidates:
            if url not in used_urls and url not in selected_urls:
                selected_urls.append(url)
                used_urls.add(url)
                break

    if len(selected_urls) < 3:
        raise RuntimeError(f"Insufficient distinct Pixabay clips for {template.slug}: {len(selected_urls)}")

    print(f"[stock] Downloading {len(selected_urls)} distinct Pixabay clips...")
    video_paths = [save_video(url) for url in selected_urls]

    # Single-pass neural AU TTS with exact WordBoundary timings
    raw_tts_path = str(TEMP_DIR / f"edge-{uuid4()}.mp3")
    tts_res = synthesize_speech(
        script,
        raw_tts_path,
        voice=NEURAL_VOICE,
        provider="edge",
        rate=NEURAL_RATE,
    )
    clean_tts_path, trimmed_offset = prepare_clean_audio_with_offset(raw_tts_path)
    clean_clip = AudioFileClip(clean_tts_path)
    try:
        audio_duration = float(clean_clip.duration)
    finally:
        clean_clip.close()

    SUBTITLES_DIR.mkdir(parents=True, exist_ok=True)
    subtitles_path = str(SUBTITLES_DIR / f"{uuid4()}.srt")
    srt_body = word_timings_to_srt(
        tts_res.word_timings,
        max_words=4,
        max_chars=24,
        time_offset=trimmed_offset,
    )
    Path(subtitles_path).write_text(srt_body, encoding="utf-8")

    print(
        f"[audio] {tts_res.provider}/{tts_res.voice} ({tts_res.rate}) | "
        f"dur={audio_duration:.2f}s | words={len(tts_res.word_timings)} | trimmed={trimmed_offset:.3f}s"
    )
    # Brisk visual cuts every 2.8s for high Shorts retention
    combined_video_path = combine_videos(video_paths, audio_duration, 2.8, threads=os.cpu_count() or 2)

    callouts = build_timed_callouts(template, audio_duration)
    output_path = OUTPUT_DIR / template.output_filename
    generate_video(
        combined_video_path=combined_video_path,
        tts_path=clean_tts_path,
        subtitles_path=subtitles_path,
        threads=os.cpu_count() or 2,
        subtitles_position="center,bottom",
        text_color="#FDE047",
        callouts=callouts,
        disclaimer_text=template.disclaimer_text,
        output_path=str(output_path),
    )

    wall_sec = round(time.perf_counter() - t0, 2)
    file_hash = sha256_file(output_path)
    probe_info = probe_video(output_path)

    frames_dir = OUTPUT_DIR / "frames" / template.slug
    frames_dir.mkdir(parents=True, exist_ok=True)
    dur = float(probe_info["format"].get("duration", audio_duration))
    frame_times = [("start", 0.5), ("mid", round(dur * 0.5, 2)), ("end", round(max(1.0, dur - 1.5), 2))]
    frame_paths: Dict[str, str] = {}
    for label, ts in frame_times:
        fp = frames_dir / f"{label}.jpg"
        subprocess.run(
            ["ffmpeg", "-y", "-ss", str(ts), "-i", str(output_path), "-frames:v", "1", "-q:v", "3", str(fp)],
            capture_output=True,
            check=True,
        )
        frame_paths[label] = str(fp)

    print(f"[done] {output_path.name} | {dur:.2f}s | {wall_sec}s render | sha256={file_hash[:16]}...")
    return {
        "slug": template.slug,
        "pillar": template.pillar,
        "output_path": str(output_path),
        "sha256": file_hash,
        "wall_seconds": wall_sec,
        "tts_provider": tts_res.provider,
        "tts_voice": tts_res.voice,
        "tts_rate": tts_res.rate,
        "word_boundaries": len(tts_res.word_timings),
        "trimmed_leading_sec": round(trimmed_offset, 3),
        "ollama_prompt_tokens": prompt_tokens,
        "ollama_eval_tokens": eval_tokens,
        "ollama_total_tokens": prompt_tokens + eval_tokens,
        "script": script,
        "word_count": len(script.split()),
        "distinct_stock_clips": len(selected_urls),
        "title": template.title,
        "title_length": len(template.title),
        "full_description": template.full_description(),
        "full_pinned_comment": template.full_pinned_comment(),
        "disclaimer_text": template.disclaimer_text,
        "affiliate_url": template.affiliate_url,
        "affiliate_disclosure": template.affiliate_disclosure,
        "hashtags": list(template.hashtags),
        "cited_sources": list(template.cited_sources),
        "probe": probe_info,
        "frames": frame_paths,
    }


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    TEMP_DIR.mkdir(parents=True, exist_ok=True)
    only_slug = None
    if "--only" in sys.argv:
        idx = sys.argv.index("--only")
        if idx + 1 < len(sys.argv):
            only_slug = sys.argv[idx + 1]

    manifest_path = OUTPUT_DIR / "manifest.json"
    existing_by_slug: Dict[str, Dict[str, object]] = {}
    if only_slug and manifest_path.exists():
        for entry in json.loads(manifest_path.read_text(encoding="utf-8")):
            existing_by_slug[str(entry["slug"])] = entry

    used_urls: Set[str] = set()
    results = []
    for tmpl in list_templates():
        if only_slug and tmpl.slug != only_slug and tmpl.slug in existing_by_slug:
            results.append(existing_by_slug[tmpl.slug])
            continue
        results.append(render_one(tmpl, used_urls))

    manifest_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"\nSaved manifest to {manifest_path} ({len(results)} Shorts in manifest)")


if __name__ == "__main__":
    main()
