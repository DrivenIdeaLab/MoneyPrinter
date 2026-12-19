"""Fast FFmpeg-native broadcast visual compositor for YouTube Shorts (1080x1920).

Combines open-source architectural patterns from:
- harry0703/MoneyPrinterTurbo (MIT): FFmpeg-native clip prep & transitions
- RayVentura/ShortGPT (MIT): Z-ordered declarative visual layers
- office233/MoneyPrinterPro (MIT): Structured shot pacing & motion variety

Replaces slow per-frame Python MoviePy compositing with a single FFmpeg filtergraph
supporting subtle Ken Burns motion, xfade transitions, kinetic ASS captions,
safe-zone hook/step callouts, animated progress bar, and licensed-tradie disclaimer.
"""

from __future__ import annotations

import os
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional, Sequence, Tuple

from PIL import Image, ImageDraw, ImageFont

from homelab_assets import HomelabSceneResolution, load_homelab_scene_assets
from logstream import log
from video import (
    CalloutOverlay,
    SAFE_ZONE_BOTTOM,
    SAFE_ZONE_LEFT,
    SAFE_ZONE_MAX_WIDTH,
    SAFE_ZONE_RIGHT,
    SAFE_ZONE_TOP,
    SHORTS_HEIGHT,
    SHORTS_WIDTH,
    _wrap_text,
)

# Available subtle xfade transitions cycled across cuts for visual variety
XFADE_TRANSITIONS: Tuple[str, ...] = ("fade", "smoothleft", "wipeleft", "smoothup")
DEFAULT_XFADE_DURATION = 0.25
DEFAULT_CLIP_PACE_SECONDS = 3.0
DEFAULT_FRAME1_CLEAR_SECONDS = 1.0
IMAGE_EXTENSIONS = frozenset({".png", ".jpg", ".jpeg", ".webp"})


def is_image_asset(path: str) -> bool:
    """Return True if media path is a still image (e.g. NanoBanana3 PNG/JPG)."""
    return Path(path).suffix.lower() in IMAGE_EXTENSIONS


def resolve_callout_window(
    callout: CalloutOverlay,
    *,
    frame1_visual_proof: bool = True,
    frame1_clear_seconds: float = DEFAULT_FRAME1_CLEAR_SECONDS,
) -> Tuple[float, float]:
    """Return (start, end) for a callout overlay, keeping Frame 1 (0..1s) unobstructed.

    Quality Bar v2 requires opening immediately on photorealistic visual proof in
    seconds 0-1 with no chapter or text card covering Frame 1.
    """
    start = float(callout.start)
    end = float(callout.end)
    if frame1_visual_proof and start < frame1_clear_seconds:
        start = max(start, float(frame1_clear_seconds))
        if end <= start:
            end = start + 0.75
    return (start, end)


def resolve_render_media(
    homelab_job_ids: Sequence[str],
    fallback_clips: Sequence[str],
    *,
    artifacts_dir: Optional[str] = None,
) -> HomelabSceneResolution:
    """Resolve ordered render media from MoneyPrinter-Lab artifacts with stock fallback."""
    return load_homelab_scene_assets(
        homelab_job_ids,
        artifacts_dir=artifacts_dir,
        fallback_clips=fallback_clips,
    )


@dataclass(frozen=True)
class RenderSpec:
    """Configuration for an FFmpeg-native Shorts render."""

    output_path: str
    audio_path: str
    clip_paths: Sequence[str]
    ass_path: str
    callouts: Sequence[CalloutOverlay]
    disclaimer_text: str
    font_path: str
    fps: int = 30
    xfade_duration: float = DEFAULT_XFADE_DURATION
    crf: int = 20
    preset: str = "fast"
    frame1_visual_proof: bool = True
    frame1_clear_seconds: float = DEFAULT_FRAME1_CLEAR_SECONDS


def _probe_duration(media_path: str) -> float:
    """Return media duration in seconds using ffprobe."""
    proc = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            media_path,
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return float(proc.stdout.strip())


def build_motion_filter(clip_index: int, duration: float, fps: int = 30) -> str:
    """Build a smooth, fast FFmpeg Ken Burns / drift motion filter for 1080x1920.

    Alternates between slow zoom-in, slow zoom-out, left-to-right pan, and
    right-to-left pan without the per-frame jitter or slowness of zoompan.
    """
    dur = max(0.5, float(duration))
    mode = clip_index % 4
    # Overscan canvas by ~10% (1188x2112) so smooth panning/zoom stays razor-sharp
    base = (
        f"fps={fps},setpts=PTS-STARTPTS,"
        "scale=1188:2112:force_original_aspect_ratio=increase,"
        "crop=1188:2112"
    )
    # Smooth eased sine-wave pan/tilt expressions (zero unescaped commas, strictly bounded)
    omega = f"{(3.14159 / dur):.4f}"
    if mode == 0:
        # Smooth left-to-right pan
        crop = f"crop={SHORTS_WIDTH}:{SHORTS_HEIGHT}:'(iw-ow)*(0.5-0.48*cos(t*{omega}))':'(ih-oh)/2'"
    elif mode == 1:
        # Smooth right-to-left pan
        crop = f"crop={SHORTS_WIDTH}:{SHORTS_HEIGHT}:'(iw-ow)*(0.5+0.48*cos(t*{omega}))':'(ih-oh)/2'"
    elif mode == 2:
        # Gentle upward tilt
        crop = f"crop={SHORTS_WIDTH}:{SHORTS_HEIGHT}:'(iw-ow)/2':'(ih-oh)*(0.5+0.48*cos(t*{omega}))'"
    else:
        # Gentle downward tilt
        crop = f"crop={SHORTS_WIDTH}:{SHORTS_HEIGHT}:'(iw-ow)/2':'(ih-oh)*(0.5-0.48*cos(t*{omega}))'"
    return f"{base},{crop},fps={fps},settb=AVTB,setsar=1,format=yuv420p"


def render_callout_png(
    callout: CalloutOverlay,
    font_path: str,
    output_path: str,
    *,
    step_badge: Optional[str] = None,
) -> Tuple[int, int]:
    """Render a crisp RGBA callout card PNG sized strictly within Shorts safe zones."""
    is_hook = callout.kind == "hook"
    font_size = 54 if is_hook else 44
    badge_font_size = 26
    pad_x = 30
    pad_y = 22
    max_width = SAFE_ZONE_MAX_WIDTH - 16
    accent_color = (255, 212, 18, 255) if is_hook else (56, 189, 248, 255)
    bg_color = (15, 23, 42, 224) if is_hook else (15, 23, 42, 205)

    font = ImageFont.truetype(font_path, font_size)
    badge_font = ImageFont.truetype(font_path, badge_font_size)
    lines = _wrap_text(callout.text.strip(), font, max_width - pad_x * 2 - 14)

    dummy = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    line_heights: List[int] = []
    max_line_w = 0
    for line in lines:
        bbox = dummy.textbbox((0, 0), line, font=font)
        max_line_w = max(max_line_w, bbox[2] - bbox[0])
        line_heights.append(bbox[3] - bbox[1])

    badge_h = 0
    badge_w = 0
    if step_badge:
        bb = dummy.textbbox((0, 0), step_badge, font=badge_font)
        badge_w = (bb[2] - bb[0]) + 28
        badge_h = (bb[3] - bb[1]) + 14

    line_spacing = 12
    total_text_h = sum(line_heights) + line_spacing * max(0, len(lines) - 1)
    card_w = min(max_width, max(max_line_w, badge_w) + pad_x * 2 + 14)
    card_h = total_text_h + pad_y * 2 + (badge_h + 10 if step_badge else 0)

    img = Image.new("RGBA", (card_w, card_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle(
        [(0, 0), (card_w - 1, card_h - 1)],
        radius=22,
        fill=bg_color,
        outline=(255, 255, 255, 45),
        width=2,
    )
    # Left vertical accent bar inside the card
    draw.rounded_rectangle(
        [(10, 14), (20, card_h - 14)],
        radius=5,
        fill=accent_color,
    )

    y_cursor = pad_y
    if step_badge:
        draw.rounded_rectangle(
            [(pad_x + 8, y_cursor), (pad_x + 8 + badge_w, y_cursor + badge_h)],
            radius=10,
            fill=accent_color,
        )
        draw.text(
            (pad_x + 22, y_cursor + 5),
            step_badge,
            font=badge_font,
            fill=(15, 23, 42, 255),
        )
        y_cursor += badge_h + 10

    for line, lh in zip(lines, line_heights):
        draw.text(
            (pad_x + 10, y_cursor),
            line,
            font=font,
            fill=(255, 212, 18, 255) if is_hook else (255, 255, 255, 255),
        )
        y_cursor += lh + line_spacing

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    img.save(output_path, format="PNG")
    return (card_w, card_h)


def render_disclaimer_png(text: str, font_path: str, output_path: str) -> Tuple[int, int]:
    """Render a crisp, subtle licensed-tradie disclaimer strip strictly inside safe zones."""
    font = ImageFont.truetype(font_path, 24)
    max_width = SAFE_ZONE_MAX_WIDTH - 16
    pad_x = 20
    pad_y = 10
    lines = _wrap_text(text.strip(), font, max_width - pad_x * 2)

    dummy = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    line_heights: List[int] = []
    max_line_w = 0
    for line in lines:
        bbox = dummy.textbbox((0, 0), line, font=font)
        max_line_w = max(max_line_w, bbox[2] - bbox[0])
        line_heights.append(bbox[3] - bbox[1])

    card_w = min(max_width, max_line_w + pad_x * 2)
    card_h = sum(line_heights) + 6 * max(0, len(lines) - 1) + pad_y * 2

    img = Image.new("RGBA", (card_w, card_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle(
        [(0, 0), (card_w - 1, card_h - 1)],
        radius=12,
        fill=(10, 14, 24, 195),
    )
    y_cursor = pad_y
    for line, lh in zip(lines, line_heights):
        draw.text((pad_x, y_cursor), line, font=font, fill=(226, 232, 240, 255))
        y_cursor += lh + 6

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    img.save(output_path, format="PNG")
    return (card_w, card_h)


def render_gradient_scrim_png(output_path: str) -> str:
    """Create a subtle top/bottom dark vignette PNG so overlays pop over any stock clip."""
    img = Image.new("RGBA", (SHORTS_WIDTH, SHORTS_HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    # Soft top scrim (y=280..650) behind callout zone
    for y in range(280, 680):
        t = 1.0 - abs(y - 460) / 220.0
        alpha = int(max(0.0, t) * 95)
        if alpha > 0:
            draw.line([(0, y), (SHORTS_WIDTH, y)], fill=(8, 12, 20, alpha))
    # Soft lower scrim (y=1140..1500) behind captions + progress + disclaimer
    for y in range(1140, 1500):
        t = 1.0 - abs(y - 1340) / 200.0
        alpha = int(max(0.0, t) * 115)
        if alpha > 0:
            draw.line([(0, y), (SHORTS_WIDTH, y)], fill=(8, 12, 20, alpha))
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    img.save(output_path, format="PNG")
    return output_path


def _escape_ffmpeg_filter_path(path: str) -> str:
    """Escape path characters for FFmpeg filter arguments (ass=...)."""
    return path.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")


def render_broadcast_short(spec: RenderSpec) -> str:
    """Render a 1080x1920 YouTube Short with pure FFmpeg filtergraph compositing."""
    if not spec.clip_paths:
        raise ValueError("render_broadcast_short requires at least one video clip.")

    audio_dur = _probe_duration(spec.audio_path)
    n_clips = len(spec.clip_paths)
    xfade_d = min(spec.xfade_duration, 0.35) if n_clips > 1 else 0.0

    # Calculate per-clip duration so chained xfade output matches audio_dur + 0.1s cleanly
    total_overlap = xfade_d * max(0, n_clips - 1)
    per_clip_dur = max(1.5, (audio_dur + total_overlap) / n_clips)

    with tempfile.TemporaryDirectory(prefix="mp1_broadcast_") as tmpdir:
        tmp = Path(tmpdir)
        scrim_png = render_gradient_scrim_png(str(tmp / "scrim.png"))
        disc_png = str(tmp / "disclaimer.png")
        disc_w, disc_h = render_disclaimer_png(spec.disclaimer_text, spec.font_path, disc_png)

        # Render callout PNGs with step badges
        callout_items: List[Tuple[str, CalloutOverlay, int, int]] = []
        non_hook_total = sum(1 for c in spec.callouts if c.kind != "hook")
        step_num = 0
        for idx, callout in enumerate(spec.callouts):
            badge: Optional[str] = None
            if callout.kind == "hook":
                badge = "AU HOME CHECK"
            else:
                step_num += 1
                badge = f"TIP {step_num}/{non_hook_total}" if non_hook_total > 1 else "KEY CHECK"
            png_path = str(tmp / f"callout_{idx}.png")
            cw, ch = render_callout_png(callout, spec.font_path, png_path, step_badge=badge)
            callout_items.append((png_path, callout, cw, ch))

        # Build FFmpeg inputs:
        # [0..n_clips-1] = stock clips (stream-looped if shorter than per_clip_dur)
        # [n_clips] = audio
        # [n_clips+1] = scrim.png
        # [n_clips+2] = disclaimer.png
        # [n_clips+3..] = callout PNGs
        cmd: List[str] = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"]
        for clip_path in spec.clip_paths:
            if is_image_asset(clip_path):
                cmd.extend(["-loop", "1", "-t", f"{per_clip_dur:.3f}", "-i", clip_path])
            else:
                cmd.extend(["-stream_loop", "-1", "-t", f"{per_clip_dur:.3f}", "-i", clip_path])

        audio_idx = n_clips
        scrim_idx = n_clips + 1
        disc_idx = n_clips + 2
        cmd.extend(["-i", spec.audio_path, "-i", scrim_png, "-i", disc_png])
        for png_path, _, _, _ in callout_items:
            cmd.extend(["-i", png_path])

        filter_parts: List[str] = []
        for idx in range(n_clips):
            motion_f = build_motion_filter(idx, per_clip_dur, fps=spec.fps)
            filter_parts.append(f"[{idx}:v]{motion_f}[v{idx}]")

        if n_clips == 1:
            current_label = "v0"
        else:
            prev_label = "v0"
            cumulative = per_clip_dur
            for idx in range(1, n_clips):
                offset = max(0.1, cumulative - xfade_d)
                transition = XFADE_TRANSITIONS[(idx - 1) % len(XFADE_TRANSITIONS)]
                out_label = f"xf{idx}"
                filter_parts.append(
                    f"[{prev_label}][v{idx}]xfade=transition={transition}:"
                    f"duration={xfade_d:.3f}:offset={offset:.3f}[{out_label}]"
                )
                prev_label = out_label
                cumulative = offset + per_clip_dur
            current_label = prev_label

        # Overlay subtle vignette scrim
        filter_parts.append(f"[{current_label}][{scrim_idx}:v]overlay=0:0[vscrim]")
        current_label = "vscrim"

        # Overlay timed safe-zone callout cards (top of safe zone: y = SAFE_ZONE_TOP + 20 = 404)
        for idx, (_, callout, cw, _ch) in enumerate(callout_items):
            inp_idx = disc_idx + 1 + idx
            x_pos = SAFE_ZONE_LEFT + max(0, (SAFE_ZONE_MAX_WIDTH - cw) // 2)
            x_pos = max(SAFE_ZONE_LEFT, min(x_pos, SAFE_ZONE_RIGHT - cw))
            y_pos = SAFE_ZONE_TOP + 20
            out_label = f"vc{idx}"
            c_start, c_end = resolve_callout_window(
                callout,
                frame1_visual_proof=spec.frame1_visual_proof,
                frame1_clear_seconds=spec.frame1_clear_seconds,
            )
            filter_parts.append(
                f"[{current_label}][{inp_idx}:v]overlay={x_pos}:{y_pos}:"
                f"enable='between(t,{c_start:.3f},{c_end:.3f})'[{out_label}]"
            )
            current_label = out_label

        # Safe-zone progress bar track (y=1358, x=60..930, height=7px)
        bar_y = 1350
        bar_h = 7
        bar_x = SAFE_ZONE_LEFT
        bar_w = SAFE_ZONE_MAX_WIDTH
        filter_parts.append(
            f"[{current_label}]drawbox=x={bar_x}:y={bar_y}:w={bar_w}:h={bar_h}:"
            f"color=white@0.25:t=fill[vtrack]"
        )
        # Animated amber progress fill via 1px color source scaled/cropped? Even cleaner:
        # drawbox doesn't animate w, so overlay a solid amber bar cropped/positioned with enable
        # Actually, FFmpeg overlay x='60 - 870 + 870*min(1,t/DUR)' inside a mask or simple stepped drawbox:
        # Let's render a crisp 10-segment progress fill or a sliding indicator pill — zero extra inputs!
        # Sliding bright-gold playhead + 20 discrete filled segments across duration:
        segments = 20
        seg_w = bar_w // segments
        seg_label = "vtrack"
        for s in range(segments):
            t_on = (s / segments) * audio_dur
            sx = bar_x + s * seg_w
            sw = (bar_w - s * seg_w) if s == segments - 1 else seg_w
            nxt = f"vp{s}"
            filter_parts.append(
                f"[{seg_label}]drawbox=x={sx}:y={bar_y}:w={sw}:h={bar_h}:"
                f"color=0xFFD412@0.95:t=fill:enable='gte(t,{t_on:.3f})'[{nxt}]"
            )
            seg_label = nxt
        current_label = seg_label

        # Overlay disclaimer strip strictly <= SAFE_ZONE_BOTTOM (1440)
        disc_x = SAFE_ZONE_LEFT + max(0, (SAFE_ZONE_MAX_WIDTH - disc_w) // 2)
        disc_x = max(SAFE_ZONE_LEFT, min(disc_x, SAFE_ZONE_RIGHT - disc_w))
        disc_y = min(SAFE_ZONE_BOTTOM - disc_h - 6, 1378)
        filter_parts.append(f"[{current_label}][{disc_idx}:v]overlay={disc_x}:{disc_y}[vdisc]")
        current_label = "vdisc"

        # Burn kinetic word-highlighted ASS captions via libass
        ass_escaped = _escape_ffmpeg_filter_path(os.path.abspath(spec.ass_path))
        filter_parts.append(f"[{current_label}]ass='{ass_escaped}'[vfinal]")

        filter_complex = ";".join(filter_parts)
        Path(spec.output_path).parent.mkdir(parents=True, exist_ok=True)
        cmd.extend(
            [
                "-filter_complex",
                filter_complex,
                "-map",
                "[vfinal]",
                "-map",
                f"{audio_idx}:a",
                "-t",
                f"{audio_dur:.3f}",
                "-c:v",
                "libx264",
                "-preset",
                spec.preset,
                "-crf",
                str(spec.crf),
                "-pix_fmt",
                "yuv420p",
                "-r",
                str(spec.fps),
                "-c:a",
                "aac",
                "-b:a",
                "192k",
                "-ar",
                "44100",
                "-movflags",
                "+faststart",
                spec.output_path,
            ]
        )

        log(f"[+] Rendering broadcast Short via FFmpeg filtergraph -> {spec.output_path}", "info")
        proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if proc.returncode != 0:
            raise RuntimeError(f"FFmpeg render failed (rc={proc.returncode}): {proc.stderr[-1200:]}")
        return spec.output_path
