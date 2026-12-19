"""Render 4 Week 1 Batch 3 (Quality Bar v2) YouTube Shorts for @AussieHomeUpkeep.

APPROVE-FIRST LOCKED — ZERO PUBLIC UPLOADS (visibility: private).

Quality Bar v2 upgrades:
- Consumes photorealistic NanoBanana3 PNG scenes from HOMELAB_ARTIFACTS_DIR
  (default: /workspace/MoneyPrinter-Lab/artifacts/mp1) with strict 0-fallback
  enforcement and scene01-frame1 locked at slot 0.
- Frame-1 visual proof (frame1_visual_proof=True, frame1_clear_seconds=1.0):
  seconds 0.0-1.0s open unobstructed on the photorealistic NanoBanana3 Frame-1 image.
- Dynamic 6-segment pacing across the 3 NanoBanana3 scenes ([s1, s2, s3, s1, s2, s3])
  with alternating Ken Burns zoom/pan directions and 0.25s xfade transitions (~4.5-5.5s/cut).
- Natural AU neural voice: edge-tts en-AU-WilliamNeural (+8% rate, +1Hz pitch),
  -15 LUFS / -2.0 dBTP loudnorm, instant 0.0s start.
- Kinetic gold word-highlighted ASS captions strictly inside Shorts safe zones.
- Pre-render copy-consistency + live Amazon AU HTTP 200 QC (Backend/qc.py) and
  post-render Publish-Guard QC (ffprobe, loudness, faster-whisper base.en, SHA-256, 3 frames).
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
import uuid
from pathlib import Path
from typing import Dict, List, Sequence

from dotenv import load_dotenv
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[1]
BACKEND_DIR = REPO_ROOT / "Backend"
sys.path.insert(0, str(BACKEND_DIR))

load_dotenv(REPO_ROOT / ".env")

from captions import validate_ass_safe_zone, write_kinetic_ass_file  # noqa: E402
from homelab_assets import DEFAULT_HOMELAB_ARTIFACTS_DIR, get_homelab_artifacts_dir  # noqa: E402
from qc import (  # noqa: E402
    compute_sha256,
    run_publish_guard,
    validate_template_copy_consistency,
)
from templates.au_home_services import ShortsTemplate, list_templates  # noqa: E402
from tts_engine import WordTiming, synthesize_speech  # noqa: E402
from utils import FONTS_DIR, SUBTITLES_DIR, TEMP_DIR  # noqa: E402
from video import CalloutOverlay, prepare_clean_audio_with_offset  # noqa: E402
from visuals import RenderSpec, render_broadcast_short, resolve_render_media  # noqa: E402

OUTPUT_DIR = REPO_ROOT / "output" / "w1b3-aussie-home-upkeep"
EDGE_VOICE = "en-AU-WilliamNeural"
EDGE_RATE = "+8%"
EDGE_PITCH = "+1Hz"
FRAME1_CLEAR_SECONDS = 1.0
BRANDING_FILES: Sequence[str] = ("mp1-brand-avatar.png", "mp1-brand-banner.png")


def _build_timed_callouts(template: ShortsTemplate, total_duration: float) -> List[CalloutOverlay]:
    """Distribute callouts after Frame 1 (1.0s+) so 0.0-1.0s stays unobstructed visual proof."""
    callouts: List[CalloutOverlay] = []
    specs = list(template.callouts)
    if not specs:
        return callouts

    hook_start = FRAME1_CLEAR_SECONDS
    hook_end = min(4.2, max(hook_start + 1.8, total_duration * 0.16))
    callouts.append(CalloutOverlay(text=specs[0].text, start=hook_start, end=hook_end, kind="hook"))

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
    """Return audio duration in seconds via ffprobe."""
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


def _build_paced_scene_sequence(scene_paths: Sequence[str]) -> List[str]:
    """Pace 3 NanoBanana3 scenes across 6 segments (~4.5-5.5s each) with scene01-frame1 at slot 0."""
    paths = list(scene_paths)
    if len(paths) == 3:
        return [paths[0], paths[1], paths[2], paths[0], paths[1], paths[2]]
    return paths


def _collect_branding_metadata(artifacts_dir: Path) -> List[Dict[str, object]]:
    """Verify and hash the 2 NanoBanana3 channel branding PNGs in artifacts/mp1/."""
    branding: List[Dict[str, object]] = []
    for filename in BRANDING_FILES:
        path = artifacts_dir / filename
        if not path.is_file():
            raise RuntimeError(f"Missing NanoBanana3 branding asset: {path}")
        with Image.open(path) as img:
            width, height = img.size
        branding.append(
            {
                "filename": filename,
                "path": str(path),
                "width": width,
                "height": height,
                "size_bytes": path.stat().st_size,
                "sha256": compute_sha256(str(path)),
            }
        )
    return branding


def render_single_short(
    template: ShortsTemplate,
    *,
    prior_slugs: Sequence[str],
    artifacts_dir: Path,
) -> Dict[str, object]:
    """Run Quality Bar v2 pre-render QC, render one Batch 3 Short, and run Publish-Guard QC."""
    t0 = time.perf_counter()
    script = (template.curated_script or "").strip()
    if not script:
        raise ValueError(f"Template {template.slug} missing curated_script")

    # 1. Pre-render Quality Bar v2 copy-consistency & live Amazon AU HTTP 200 QC
    copy_qc = validate_template_copy_consistency(
        template,
        existing_slugs=prior_slugs,
        require_direct_dp=True,
        verify_live_affiliate=True,
    )
    if not copy_qc.passed:
        raise RuntimeError(f"Copy-consistency QC failed for {template.slug}: {copy_qc.failures}")

    # 2. Load NanoBanana3 scene PNGs (strict 0-fallback, scene01-frame1 at slot 0)
    resolution = resolve_render_media(
        template.homelab_scene_jobs,
        fallback_clips=(),
        artifacts_dir=str(artifacts_dir),
    )
    if (
        resolution.homelab_used != 3
        or resolution.fallback_used != 0
        or not resolution.frame1_is_homelab
        or resolution.missing_job_ids
    ):
        raise RuntimeError(
            f"Homelab asset check failed for {template.slug}: "
            f"used={resolution.homelab_used}, fallback={resolution.fallback_used}, "
            f"frame1={resolution.frame1_is_homelab}, missing={resolution.missing_job_ids}"
        )

    paced_clips = _build_paced_scene_sequence(resolution.media_paths)

    # 3. Synthesize natural AU neural voice + WordBoundary timings
    raw_audio = str(TEMP_DIR / f"b3-edge-{uuid.uuid4()}.mp3")
    tts_res = synthesize_speech(
        text=script,
        output_path=raw_audio,
        voice=EDGE_VOICE,
        provider="edge_strict",
        rate=EDGE_RATE,
        pitch=EDGE_PITCH,
    )

    # 4. Clean & loudnorm voiceover (-15 LUFS, -2.0 dBTP, instant 0.0s start)
    clean_audio = str(TEMP_DIR / f"b3-clean-{uuid.uuid4()}.mp3")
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

    # 5. Generate kinetic word-highlighted ASS subtitles & verify safe zones
    ass_path = str(SUBTITLES_DIR / f"b3-{template.slug}.ass")
    write_kinetic_ass_file(shifted_timings, ass_path, font_name="Inter", font_size=62)
    ass_check = validate_ass_safe_zone(Path(ass_path).read_text(encoding="utf-8"))
    if not ass_check["passed"]:
        raise RuntimeError(f"ASS safe-zone validation failed for {template.slug}: {ass_check}")

    # 6. Render broadcast Short via pure FFmpeg filtergraph (Frame-1 visual proof active)
    output_mp4 = str(OUTPUT_DIR / template.output_filename)
    callouts = _build_timed_callouts(template, audio_dur)
    font_path = str((FONTS_DIR / "bold_font.ttf").resolve())
    spec = RenderSpec(
        output_path=output_mp4,
        audio_path=clean_audio_path,
        clip_paths=paced_clips,
        ass_path=ass_path,
        callouts=callouts,
        disclaimer_text=template.disclaimer_text,
        font_path=font_path,
        frame1_visual_proof=True,
        frame1_clear_seconds=FRAME1_CLEAR_SECONDS,
    )
    render_broadcast_short(spec)
    render_wall_s = round(time.perf_counter() - t0, 2)

    # 7. Automated Publish-Guard QC (ffprobe + loudness + local faster-whisper + SHA-256 + 3 frames)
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
        "title_chars": len(template.title),
        "output_path": output_mp4,
        "render_wall_seconds": render_wall_s,
        "homelab_assets": {
            "artifacts_dir": str(artifacts_dir),
            "homelab_used": resolution.homelab_used,
            "fallback_used": resolution.fallback_used,
            "frame1_is_homelab": resolution.frame1_is_homelab,
            "scene_paths": list(resolution.media_paths),
            "paced_segment_count": len(paced_clips),
        },
        "tts": {
            "provider": tts_res.provider,
            "voice": tts_res.voice,
            "rate": tts_res.rate,
            "pitch": EDGE_PITCH,
            "word_count": len(tts_res.word_timings),
            "leading_trim_s": round(leading_trim_s, 3),
        },
        "ass_safe_zone": ass_check,
        "copy_consistency_qc": copy_qc.to_dict(),
        "affiliate_url": template.affiliate_url,
        "affiliate_reason": template.affiliate_reason,
        "script": script,
        "qc": qc_report.to_dict(),
    }


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    artifacts_dir = get_homelab_artifacts_dir(
        os.getenv("HOMELAB_ARTIFACTS_DIR", DEFAULT_HOMELAB_ARTIFACTS_DIR)
    )
    branding = _collect_branding_metadata(artifacts_dir)

    prior_slugs = [t.slug for t in list_templates(batch="w1b1")] + [
        t.slug for t in list_templates(batch="w1b2")
    ]
    templates = list_templates(batch="w1b3")
    if len(templates) != 4:
        raise RuntimeError(f"Expected 4 w1b3 templates, found {len(templates)}")

    results: List[Dict[str, object]] = []
    for tmpl in templates:
        print(f"=== Rendering {tmpl.slug} -> {tmpl.output_filename} ===", flush=True)
        res = render_single_short(tmpl, prior_slugs=prior_slugs, artifacts_dir=artifacts_dir)
        qc = res["qc"]
        print(
            f"  DONE in {res['render_wall_seconds']}s | QC passed={qc['passed']} | "
            f"dur={qc['ffprobe']['duration_s']}s | sha256={qc['sha256']} | "
            f"whisper_acc={qc['whisper'].get('word_accuracy_pct')}% "
            f"(recall={qc['whisper'].get('token_recall_pct')}%)",
            flush=True,
        )
        if not qc["passed"]:
            print(f"  QC FAILURES: {qc['failures']}", flush=True)
        results.append(res)

    avg_render_s = round(
        sum(float(r["render_wall_seconds"]) for r in results) / len(results), 2
    )
    manifest_path = OUTPUT_DIR / "manifest.json"
    manifest = {
        "batch": "w1b3",
        "quality_bar": "v2",
        "visibility": "private",
        "channel": "@AussieHomeUpkeep",
        "external_spend_aud": 0.0,
        "avg_render_seconds": avg_render_s,
        "branding_assets": branding,
        "shorts": results,
    }
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Avg render speed: {avg_render_s}s/asset | Manifest: {manifest_path}", flush=True)


if __name__ == "__main__":
    main()
