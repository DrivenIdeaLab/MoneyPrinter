import os
import re
import subprocess
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional, Tuple

import assemblyai as aai
import numpy as np
import requests
import srt_equalizer
from dotenv import load_dotenv
from moviepy import (
    AudioFileClip,
    CompositeVideoClip,
    ImageClip,
    VideoFileClip,
    concatenate_videoclips,
)
from PIL import Image, ImageDraw, ImageFont

from logstream import log
from utils import ENV_FILE, FONTS_DIR, SUBTITLES_DIR, TEMP_DIR

load_dotenv(ENV_FILE)

ASSEMBLY_AI_API_KEY = os.getenv("ASSEMBLY_AI_API_KEY")
FRAME_EPSILON = 1 / 120

# YouTube Shorts 9:16 canvas and UI safe-zone bounds (clear of top 20%, bottom 25%, right 150px)
SHORTS_WIDTH = 1080
SHORTS_HEIGHT = 1920
SAFE_ZONE_TOP = 384
SAFE_ZONE_BOTTOM = 1440
SAFE_ZONE_LEFT = 60
SAFE_ZONE_RIGHT = 930
SAFE_ZONE_MAX_WIDTH = SAFE_ZONE_RIGHT - SAFE_ZONE_LEFT


@dataclass(frozen=True)
class CalloutOverlay:
    """Timed on-screen callout card rendered inside YouTube Shorts UI safe zones."""

    text: str
    start: float
    end: float
    kind: str = "checklist"  # "hook" | "checklist" | "stat"


def resolve_safe_zone_position(
    subtitles_position: str, clip_width: int, clip_height: int
) -> Tuple[int, int]:
    """
    Resolve and clamp an overlay position strictly inside YouTube Shorts safe zones:
    - top >= SAFE_ZONE_TOP (384 px, clear of top 20%)
    - bottom <= SAFE_ZONE_BOTTOM (1440 px, clear of bottom 25%)
    - left >= SAFE_ZONE_LEFT (60 px) and right <= SAFE_ZONE_RIGHT (930 px, clear of right-edge UI)
    """
    parts = (subtitles_position or "center,bottom").split(",")
    horiz = parts[0].strip().lower() if len(parts) >= 1 else "center"
    vert = parts[1].strip().lower() if len(parts) >= 2 else "bottom"

    max_x = max(SAFE_ZONE_LEFT, SAFE_ZONE_RIGHT - clip_width)
    max_y = max(SAFE_ZONE_TOP, SAFE_ZONE_BOTTOM - clip_height)

    if horiz == "left":
        x = SAFE_ZONE_LEFT
    elif horiz == "right":
        x = max_x
    else:
        x = SAFE_ZONE_LEFT + max(0, (SAFE_ZONE_MAX_WIDTH - clip_width) // 2)

    if vert == "top":
        y = SAFE_ZONE_TOP + 24
    elif vert == "center":
        safe_height = SAFE_ZONE_BOTTOM - SAFE_ZONE_TOP
        y = SAFE_ZONE_TOP + max(0, (safe_height - clip_height) // 2)
    else:
        # Bottom caption band sits cleanly above the disclaimer strip and above SAFE_ZONE_BOTTOM
        y = SAFE_ZONE_BOTTOM - clip_height - 96

    clamped_x = max(SAFE_ZONE_LEFT, min(x, max_x))
    clamped_y = max(SAFE_ZONE_TOP, min(y, max_y))
    return (clamped_x, clamped_y)


def _wrap_text(
    text: str, font: ImageFont.FreeTypeFont, max_text_width: int
) -> List[str]:
    """Word-wrap text so every line fits strictly inside max_text_width pixels."""
    words = text.strip().split()
    if not words:
        return [""]
    dummy = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    lines: List[str] = []
    current = words[0]
    for word in words[1:]:
        candidate = f"{current} {word}"
        bbox = dummy.textbbox((0, 0), candidate, font=font)
        if (bbox[2] - bbox[0]) <= max_text_width:
            current = candidate
        else:
            lines.append(current)
            current = word
    lines.append(current)
    return lines


def render_text_card_array(
    text: str,
    font_path: str,
    font_size: int,
    text_color: str,
    max_width: int = SAFE_ZONE_MAX_WIDTH,
    bg_rgba: Tuple[int, int, int, int] = (15, 23, 42, 215),
    border_rgba: Optional[Tuple[int, int, int, int]] = (255, 255, 255, 65),
    padding_x: int = 28,
    padding_y: int = 18,
    radius: int = 20,
    stroke_width: int = 2,
    stroke_color: str = "black",
) -> np.ndarray:
    """Render a crisp, word-wrapped RGBA text card strictly <= max_width pixels wide."""
    font = ImageFont.truetype(font_path, font_size)
    inner_max_w = max(120, max_width - 2 * padding_x)
    lines = _wrap_text(text, font, inner_max_w)

    dummy = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    line_metrics: List[Tuple[str, int, int]] = []
    max_line_w = 0
    total_text_h = 0
    line_gap = max(8, font_size // 5)

    for idx, line in enumerate(lines):
        bbox = dummy.textbbox((0, 0), line, font=font, stroke_width=stroke_width)
        lw = bbox[2] - bbox[0]
        lh = bbox[3] - bbox[1]
        line_metrics.append((line, lw, lh))
        max_line_w = max(max_line_w, lw)
        total_text_h += lh + (line_gap if idx < len(lines) - 1 else 0)

    card_w = min(max_width, max_line_w + 2 * padding_x)
    card_h = total_text_h + 2 * padding_y

    img = Image.new("RGBA", (card_w, card_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle(
        [(0, 0), (card_w - 1, card_h - 1)],
        radius=radius,
        fill=bg_rgba,
        outline=border_rgba,
        width=3 if border_rgba else 0,
    )

    cursor_y = padding_y
    for line, lw, lh in line_metrics:
        line_x = max(padding_x, (card_w - lw) // 2)
        draw.text(
            (line_x, cursor_y),
            line,
            font=font,
            fill=text_color,
            stroke_width=stroke_width,
            stroke_fill=stroke_color,
        )
        cursor_y += lh + line_gap

    return np.array(img)


def _parse_srt_timestamp(ts: str) -> float:
    h, m, rest = ts.strip().split(":")
    s, ms = rest.replace(".", ",").split(",")
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000.0


def parse_srt_entries(srt_path: str) -> List[Tuple[float, float, str]]:
    """Parse an SRT file into (start_sec, end_sec, text) tuples."""
    raw = Path(srt_path).read_text(encoding="utf-8")
    blocks = re.split(r"\r?\n\r?\n+", raw.strip())
    entries: List[Tuple[float, float, str]] = []
    for block in blocks:
        lines = [line.strip() for line in block.splitlines() if line.strip()]
        if len(lines) < 3:
            continue
        timing_line = lines[1]
        if "-->" not in timing_line:
            continue
        start_str, end_str = timing_line.split("-->", 1)
        start_s = _parse_srt_timestamp(start_str)
        end_s = _parse_srt_timestamp(end_str)
        text = " ".join(lines[2:]).strip()
        if text and end_s > start_s:
            entries.append((start_s, end_s, text))
    return entries


def _probe_duration_seconds(path: str) -> float:
    probe = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=nw=1:nk=1",
            path,
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    try:
        return float(probe.stdout.strip())
    except ValueError:
        return 0.0


def prepare_clean_audio_with_offset(
    audio_path: str, output_path: Optional[str] = None
) -> Tuple[str, float]:
    """
    Trim leading dead silence at 0.0s and normalize loudness to -15 LUFS / -2.0 dBTP.
    Returns (cleaned_path, trimmed_leading_seconds).
    """
    raw_dur = _probe_duration_seconds(audio_path)
    target = output_path or str(TEMP_DIR / f"clean-{uuid.uuid4()}.mp3")
    cmd = [
        "ffmpeg",
        "-y",
        "-i",
        audio_path,
        "-af",
        "silenceremove=start_periods=1:start_duration=0:start_threshold=-40dB,loudnorm=I=-15:TP=-2.0:LRA=9",
        "-ar",
        "44100",
        "-c:a",
        "libmp3lame",
        "-b:a",
        "192k",
        target,
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if result.returncode == 0 and Path(target).exists() and Path(target).stat().st_size > 1024:
        clean_dur = _probe_duration_seconds(target)
        trimmed = max(0.0, raw_dur - clean_dur) if (raw_dur > 0 and clean_dur > 0) else 0.0
        return target, min(trimmed, 0.5)
    return audio_path, 0.0


def prepare_clean_audio(
    audio_path: str, output_path: Optional[str] = None
) -> str:
    """Trim leading dead silence at 0.0s and normalize loudness (-15 LUFS / -2.0 dBTP)."""
    cleaned_path, _ = prepare_clean_audio_with_offset(audio_path, output_path=output_path)
    return cleaned_path


def save_video(video_url: str, directory: str = str(TEMP_DIR)) -> str:
    """Saves a video from a given URL and returns the path to the video."""
    destination = Path(directory).expanduser().resolve()
    destination.mkdir(parents=True, exist_ok=True)
    video_id = uuid.uuid4()
    video_path = destination / f"{video_id}.mp4"
    response = requests.get(video_url, timeout=60)
    response.raise_for_status()
    with open(video_path, "wb") as f:
        f.write(response.content)

    return str(video_path)


def __generate_subtitles_assemblyai(audio_path: str, voice: str) -> str:
    """Generates subtitles from a given audio file using AssemblyAI."""
    language_mapping = {
        "br": "pt",
        "id": "en",  # AssemblyAI does not have Indonesian
        "jp": "ja",
        "kr": "ko",
    }
    lang_code = language_mapping.get(voice, voice)
    aai.settings.api_key = ASSEMBLY_AI_API_KEY
    config = aai.TranscriptionConfig(language_code=lang_code)
    transcriber = aai.Transcriber(config=config)
    transcript = transcriber.transcribe(audio_path)
    return transcript.export_subtitles_srt()


def __generate_subtitles_locally(
    sentences: List[str], audio_clips: List[AudioFileClip]
) -> str:
    """Generates subtitles locally from sentences and their audio clips."""

    def convert_to_srt_time_format(total_seconds: float) -> str:
        milliseconds_total = int(round(total_seconds * 1000))
        hours, remainder = divmod(milliseconds_total, 3_600_000)
        minutes, remainder = divmod(remainder, 60_000)
        seconds, milliseconds = divmod(remainder, 1000)
        return f"{hours:02d}:{minutes:02d}:{seconds:02d},{milliseconds:03d}"

    start_time = 0.0
    subtitles = []

    for i, (sentence, audio_clip) in enumerate(zip(sentences, audio_clips), start=1):
        duration = audio_clip.duration
        end_time = start_time + duration
        subtitle_entry = (
            f"{i}\n"
            f"{convert_to_srt_time_format(start_time)} --> {convert_to_srt_time_format(end_time)}\n"
            f"{sentence}\n"
        )
        subtitles.append(subtitle_entry)
        start_time += duration

    return "\n".join(subtitles)


def generate_subtitles(
    audio_path: str,
    sentences: List[str],
    audio_clips: List[AudioFileClip],
    voice: str,
    max_chars: int = 24,
) -> str:
    """Generates equalized SRT subtitles from audio/sentences and returns the SRT path."""

    def equalize_subtitles(srt_path: str, limit: int) -> None:
        srt_equalizer.equalize_srt_file(srt_path, srt_path, limit)

    SUBTITLES_DIR.mkdir(parents=True, exist_ok=True)
    subtitles_path = SUBTITLES_DIR / f"{uuid.uuid4()}.srt"

    if ASSEMBLY_AI_API_KEY is not None and ASSEMBLY_AI_API_KEY != "":
        log("[+] Creating subtitles using AssemblyAI", "info")
        subtitles = __generate_subtitles_assemblyai(audio_path, voice)
    else:
        log("[+] Creating subtitles locally", "info")
        subtitles = __generate_subtitles_locally(sentences, audio_clips)

    with open(subtitles_path, "w", encoding="utf-8") as file:
        file.write(subtitles)

    equalize_subtitles(str(subtitles_path), max_chars)
    log("[+] Subtitles generated.", "success")
    return str(subtitles_path)


def combine_videos(
    video_paths: List[str], max_duration: float, max_clip_duration: float, threads: int
) -> str:
    """Combines stock videos into a 1080x1920 vertical 30fps MP4 with brisk pacing."""
    video_id = uuid.uuid4()
    TEMP_DIR.mkdir(parents=True, exist_ok=True)
    combined_video_path = TEMP_DIR / f"{video_id}.mp4"

    if not video_paths:
        raise ValueError("No source videos were provided for concatenation.")

    max_duration = float(max_duration)
    max_clip_duration = float(max_clip_duration)
    req_dur = max_duration / len(video_paths)

    log("[+] Combining videos...", "info")
    log(f"[+] Each clip will be maximum {min(req_dur, max_clip_duration):.2f} seconds long.", "info")

    clips = []
    tot_dur = 0.0
    pass_idx = 0
    while tot_dur < (max_duration - FRAME_EPSILON):
        progressed = False
        for video_path in video_paths:
            remaining = max_duration - tot_dur
            if remaining <= FRAME_EPSILON:
                break

            clip = VideoFileClip(video_path)
            clip = clip.without_audio()
            max_safe_source_duration = clip.duration - FRAME_EPSILON
            if max_safe_source_duration <= 0:
                clip.close()
                continue

            # Offset slightly on second pass so visuals stay varied and never start on a black frame
            start_offset = min(0.5 + pass_idx * 1.5, max(0.0, max_safe_source_duration - 2.0))
            available_dur = max_safe_source_duration - start_offset
            if available_dur <= 0.5:
                start_offset = 0.0
                available_dur = max_safe_source_duration

            target_duration = min(req_dur, max_clip_duration, remaining, available_dur)
            if target_duration <= 0:
                clip.close()
                continue

            clip = clip.subclipped(start_offset, start_offset + target_duration)
            clip = clip.with_fps(30)

            if round((clip.w / clip.h), 4) < 0.5625:
                clip = clip.cropped(
                    width=clip.w,
                    height=round(clip.w / 0.5625),
                    x_center=clip.w / 2,
                    y_center=clip.h / 2,
                )
            else:
                clip = clip.cropped(
                    width=round(0.5625 * clip.h),
                    height=clip.h,
                    x_center=clip.w / 2,
                    y_center=clip.h / 2,
                )
            clip = clip.resized(new_size=(SHORTS_WIDTH, SHORTS_HEIGHT))

            clips.append(clip)
            tot_dur += clip.duration
            progressed = True

        pass_idx += 1
        if not progressed:
            raise RuntimeError("Could not reach target duration from source videos.")

    if not clips:
        raise RuntimeError("No valid clips were produced for concatenation.")

    final_clip = concatenate_videoclips(clips, method="compose")
    final_clip = final_clip.with_fps(30).with_duration(max_duration)
    try:
        final_clip.write_videofile(
            str(combined_video_path),
            threads=threads,
            fps=30,
            codec="libx264",
            preset="medium",
            audio=False,
            ffmpeg_params=["-pix_fmt", "yuv420p"],
        )
    finally:
        final_clip.close()
        for clip in clips:
            clip.close()

    return str(combined_video_path)


def generate_video(
    combined_video_path: str,
    tts_path: str,
    subtitles_path: str,
    threads: int,
    subtitles_position: str,
    text_color: str,
    *,
    callouts: Optional[List[CalloutOverlay]] = None,
    disclaimer_text: Optional[str] = None,
    output_path: Optional[str] = None,
) -> str:
    """
    Composite the final 1080x1920 H.264/AAC Short with safe-zone captions,
    structured on-screen callout cards, and an optional plain-English disclaimer.
    """
    font_path = str((FONTS_DIR / "bold_font.ttf").resolve())
    base_video = VideoFileClip(str(combined_video_path))
    audio = AudioFileClip(tts_path)
    target_duration = min(base_video.duration, audio.duration)

    layers = [base_video.subclipped(0, target_duration)]
    overlay_clips: List[ImageClip] = []

    # 1. Structured on-screen callout cards in the upper safe zone (y >= SAFE_ZONE_TOP)
    for overlay in callouts or []:
        start_t = max(0.0, overlay.start)
        end_t = min(target_duration, overlay.end)
        if end_t <= start_t:
            continue
        if overlay.kind == "hook":
            bg_rgba = (245, 197, 24, 240)
            fg_color = "#0F172A"
            stroke_w = 0
            border_rgba = (255, 255, 255, 220)
            f_size = 54
        elif overlay.kind == "stat":
            bg_rgba = (15, 118, 110, 235)
            fg_color = "#FFFFFF"
            stroke_w = 2
            border_rgba = (255, 255, 255, 160)
            f_size = 46
        else:
            bg_rgba = (15, 23, 42, 225)
            fg_color = "#FFFFFF"
            stroke_w = 2
            border_rgba = (245, 197, 24, 210)
            f_size = 46

        card_arr = render_text_card_array(
            text=overlay.text,
            font_path=font_path,
            font_size=f_size,
            text_color=fg_color,
            max_width=SAFE_ZONE_MAX_WIDTH - 20,
            bg_rgba=bg_rgba,
            border_rgba=border_rgba,
            padding_x=30,
            padding_y=20,
            radius=22,
            stroke_width=stroke_w,
        )
        ch, cw = card_arr.shape[:2]
        pos = resolve_safe_zone_position("center,top", cw, ch)
        clip = (
            ImageClip(card_arr)
            .with_start(start_t)
            .with_duration(end_t - start_t)
            .with_position(pos)
        )
        overlay_clips.append(clip)
        layers.append(clip)

    # 2. Safe-zone captions parsed from SRT
    caption_pos_spec = subtitles_position or "center,bottom"
    for start_t, end_t, caption_text in parse_srt_entries(subtitles_path):
        clamped_start = max(0.0, start_t)
        clamped_end = min(target_duration, end_t)
        if clamped_end <= clamped_start:
            continue
        cap_arr = render_text_card_array(
            text=caption_text,
            font_path=font_path,
            font_size=54,
            text_color=text_color or "#FFFF00",
            max_width=SAFE_ZONE_MAX_WIDTH - 30,
            bg_rgba=(15, 23, 42, 195),
            border_rgba=None,
            padding_x=26,
            padding_y=16,
            radius=18,
            stroke_width=3,
            stroke_color="black",
        )
        ch, cw = cap_arr.shape[:2]
        pos = resolve_safe_zone_position(caption_pos_spec, cw, ch)
        clip = (
            ImageClip(cap_arr)
            .with_start(clamped_start)
            .with_duration(clamped_end - clamped_start)
            .with_position(pos)
        )
        overlay_clips.append(clip)
        layers.append(clip)

    # 3. Plain-English licensed-tradie disclaimer strictly inside bottom safe boundary (<= 1440px)
    if disclaimer_text:
        disc_arr = render_text_card_array(
            text=disclaimer_text,
            font_path=font_path,
            font_size=28,
            text_color="#F8FAFC",
            max_width=SAFE_ZONE_MAX_WIDTH - 20,
            bg_rgba=(15, 23, 42, 190),
            border_rgba=(148, 163, 184, 110),
            padding_x=20,
            padding_y=10,
            radius=14,
            stroke_width=1,
        )
        dh, dw = disc_arr.shape[:2]
        dx = SAFE_ZONE_LEFT + max(0, (SAFE_ZONE_MAX_WIDTH - dw) // 2)
        dy = SAFE_ZONE_BOTTOM - dh - 10
        disc_clip = (
            ImageClip(disc_arr)
            .with_start(0.0)
            .with_duration(target_duration)
            .with_position((dx, dy))
        )
        overlay_clips.append(disc_clip)
        layers.append(disc_clip)

    result = CompositeVideoClip(layers, size=(SHORTS_WIDTH, SHORTS_HEIGHT))
    result = result.with_audio(audio.subclipped(0, target_duration)).with_duration(
        target_duration
    )

    dest_path = Path(output_path) if output_path else (TEMP_DIR / "output.mp4")
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        result.write_videofile(
            str(dest_path),
            threads=threads or 2,
            fps=30,
            codec="libx264",
            audio_codec="aac",
            audio_bitrate="192k",
            preset="medium",
            ffmpeg_params=["-pix_fmt", "yuv420p", "-movflags", "+faststart"],
        )
    finally:
        result.close()
        for clip in overlay_clips:
            clip.close()
        audio.close()
        base_video.close()

    return str(dest_path) if output_path else "output.mp4"
