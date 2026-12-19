"""Kinetic word-highlighted ASS subtitle generator for YouTube Shorts safe zones.

Adapted from open-source subtitle patterns in harry0703/MoneyPrinterTurbo (MIT)
and enhanced with edge-tts WordBoundary karaoke highlighting inside Shorts safe zones.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Sequence

from tts_engine import WordTiming
from video import (
    SAFE_ZONE_BOTTOM,
    SAFE_ZONE_LEFT,
    SAFE_ZONE_RIGHT,
    SAFE_ZONE_TOP,
    SHORTS_HEIGHT,
    SHORTS_WIDTH,
)

# ASS colour format is &HAABBGGRR (alpha, blue, green, red)
ASS_ACTIVE_WORD_COLOR = "&H0012D4FF&"  # Bright warm gold (#FFD412)
ASS_INACTIVE_WORD_COLOR = "&H00FFFFFF&"  # Crisp white (#FFFFFF)
ASS_BOX_BACK_COLOR = "&H96101824&"  # Semi-transparent slate pill
ASS_OUTLINE_COLOR = "&H96101824&"

# Safe-zone margins for 1080x1920 canvas:
# Left >= 60, Right >= 150 (x <= 930), MarginV = 580 -> baseline at y = 1340 (strictly <= 1440)
ASS_MARGIN_LEFT = SAFE_ZONE_LEFT
ASS_MARGIN_RIGHT = SHORTS_WIDTH - SAFE_ZONE_RIGHT
ASS_MARGIN_VERTICAL = 598


@dataclass(frozen=True)
class CaptionPhrase:
    """A 2-4 word phrase with per-word timing boundaries."""

    words: List[WordTiming]

    @property
    def start(self) -> float:
        return self.words[0].start

    @property
    def end(self) -> float:
        return self.words[-1].end


def format_ass_timestamp(seconds: float) -> str:
    """Format seconds as ASS H:MM:SS.cc (centiseconds)."""
    clamped = max(0.0, float(seconds))
    total_cs = int(round(clamped * 100))
    hours, rem = divmod(total_cs, 360000)
    minutes, rem = divmod(rem, 6000)
    secs, cs = divmod(rem, 100)
    return f"{hours}:{minutes:02d}:{secs:02d}.{cs:02d}"


def escape_ass_text(text: str) -> str:
    """Escape ASS control characters so spoken text renders cleanly."""
    cleaned = text.replace("\\", "\\\\").replace("{", "(").replace("}", ")")
    return cleaned.replace("\n", " ").strip()


def group_word_timings(
    word_timings: Sequence[WordTiming],
    *,
    max_words: int = 3,
    max_chars: int = 22,
    max_gap_s: float = 0.45,
) -> List[CaptionPhrase]:
    """Group WordTiming entries into tight, punchy 2-4 word Shorts phrases."""
    phrases: List[CaptionPhrase] = []
    current: List[WordTiming] = []
    current_chars = 0

    for timing in word_timings:
        word = timing.text.strip()
        if not word:
            continue
        gap = (timing.start - current[-1].end) if current else 0.0
        next_chars = current_chars + (1 if current else 0) + len(word)
        ends_sentence = bool(current and re.search(r"[.?!,:;]$", current[-1].text))

        if current and (
            len(current) >= max_words
            or next_chars > max_chars
            or gap > max_gap_s
            or ends_sentence
        ):
            phrases.append(CaptionPhrase(words=list(current)))
            current = []
            current_chars = 0

        current.append(timing)
        current_chars = current_chars + (1 if len(current) > 1 else 0) + len(word)

    if current:
        phrases.append(CaptionPhrase(words=list(current)))
    return phrases


def build_kinetic_ass(
    word_timings: Sequence[WordTiming],
    *,
    font_name: str = "Inter",
    font_size: int = 62,
    active_color: str = ASS_ACTIVE_WORD_COLOR,
    inactive_color: str = ASS_INACTIVE_WORD_COLOR,
    box_color: str = ASS_BOX_BACK_COLOR,
    margin_v: int = ASS_MARGIN_VERTICAL,
    max_words_per_phrase: int = 3,
    max_chars_per_phrase: int = 22,
) -> str:
    """Build an ASS subtitle script with per-word kinetic gold highlighting."""
    phrases = group_word_timings(
        word_timings,
        max_words=max_words_per_phrase,
        max_chars=max_chars_per_phrase,
    )

    header = [
        "[Script Info]",
        "ScriptType: v4.00+",
        f"PlayResX: {SHORTS_WIDTH}",
        f"PlayResY: {SHORTS_HEIGHT}",
        "WrapStyle: 2",
        "ScaledBorderAndShadow: yes",
        "",
        "[V4+ Styles]",
        (
            "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, "
            "OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, "
            "ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
            "Alignment, MarginL, MarginR, MarginV, Encoding"
        ),
        (
            f"Style: Kinetic,{font_name},{font_size},{inactive_color},{active_color},"
            f"{box_color},{box_color},-1,0,0,0,100,100,0,0,3,16,0,2,"
            f"{ASS_MARGIN_LEFT},{ASS_MARGIN_RIGHT},{margin_v},1"
        ),
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]

    events: List[str] = []
    for phrase_idx, phrase in enumerate(phrases):
        words = phrase.words
        next_phrase_start = (
            phrases[phrase_idx + 1].start if phrase_idx + 1 < len(phrases) else None
        )
        for i, active_word in enumerate(words):
            start_s = active_word.start
            if i + 1 < len(words):
                end_s = max(active_word.end, words[i + 1].start)
            else:
                end_s = active_word.end
                if next_phrase_start is not None:
                    end_s = min(end_s + 0.08, next_phrase_start)

            end_s = max(start_s + 0.04, end_s)

            rendered_tokens: List[str] = []
            for j, token in enumerate(words):
                safe_tok = escape_ass_text(token.text)
                if j == i:
                    rendered_tokens.append(f"{{\\c{active_color}\\fscx106\\fscy106}}{safe_tok}{{\\c{inactive_color}\\fscx100\\fscy100}}")
                else:
                    rendered_tokens.append(safe_tok)

            line_text = " ".join(rendered_tokens)
            events.append(
                f"Dialogue: 0,{format_ass_timestamp(start_s)},{format_ass_timestamp(end_s)},"
                f"Kinetic,,0,0,0,,{line_text}"
            )

    return "\n".join(header + events) + "\n"


def write_kinetic_ass_file(
    word_timings: Sequence[WordTiming],
    output_path: str,
    **kwargs,
) -> str:
    """Generate and write a kinetic ASS subtitle file to disk."""
    ass_content = build_kinetic_ass(word_timings, **kwargs)
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(ass_content, encoding="utf-8")
    return str(out)


def validate_ass_safe_zone(ass_content: str) -> Dict[str, object]:
    """Verify PlayRes and Style margins stay strictly inside YouTube Shorts safe zones."""
    res_x = re.search(r"^PlayResX:\s*(\d+)", ass_content, re.MULTILINE)
    res_y = re.search(r"^PlayResY:\s*(\d+)", ass_content, re.MULTILINE)
    style = re.search(r"^Style:\s*Kinetic,([^\n]+)", ass_content, re.MULTILINE)

    width = int(res_x.group(1)) if res_x else 0
    height = int(res_y.group(1)) if res_y else 0
    margin_l = margin_r = margin_v = -1
    if style:
        cols = [c.strip() for c in style.group(1).split(",")]
        # After Name: Fontname(0)..Alignment(17), MarginL(18), MarginR(19), MarginV(20)
        if len(cols) >= 21:
            margin_l = int(cols[18])
            margin_r = int(cols[19])
            margin_v = int(cols[20])

    right_edge = width - margin_r
    baseline_y = height - margin_v
    passed = (
        width == SHORTS_WIDTH
        and height == SHORTS_HEIGHT
        and margin_l >= SAFE_ZONE_LEFT
        and right_edge <= SAFE_ZONE_RIGHT
        and SAFE_ZONE_TOP < baseline_y <= SAFE_ZONE_BOTTOM
    )
    return {
        "passed": passed,
        "width": width,
        "height": height,
        "margin_l": margin_l,
        "right_edge": right_edge,
        "baseline_y": baseline_y,
    }
