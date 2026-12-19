"""Neural TTS engine with edge-tts (default, $0) and TikTok TTS fallback."""

from __future__ import annotations

import asyncio
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional

from logstream import log
from tiktokvoice import tts as tiktok_tts

DEFAULT_TTS_PROVIDER = "edge"
DEFAULT_EDGE_VOICE = "en-AU-WilliamNeural"
DEFAULT_EDGE_RATE = "+7%"
DEFAULT_EDGE_PITCH = "+0Hz"

VOICE_ALIASES = {
    "en_au_002": "en-AU-WilliamNeural",
    "en_au_001": "en-AU-NatashaNeural",
    "en_us_001": "en-US-JennyNeural",
    "en_us_002": "en-US-AriaNeural",
    "en_us_006": "en-US-GuyNeural",
    "en_uk_001": "en-GB-RyanNeural",
    "en_uk_003": "en-GB-SoniaNeural",
}


@dataclass(frozen=True)
class WordTiming:
    """Single spoken word timing boundary in seconds."""

    start: float
    end: float
    text: str


@dataclass(frozen=True)
class TTSResult:
    """Result of speech synthesis including optional exact word timings."""

    audio_path: str
    provider: str
    voice: str
    rate: str
    word_timings: List[WordTiming] = field(default_factory=list)


def resolve_edge_voice(voice: Optional[str] = None) -> str:
    """Resolve a configured voice or legacy TikTok voice code to an edge-tts Neural voice."""
    candidate = (voice or os.getenv("EDGE_TTS_VOICE") or DEFAULT_EDGE_VOICE).strip()
    if not candidate:
        return DEFAULT_EDGE_VOICE
    if candidate in VOICE_ALIASES:
        return VOICE_ALIASES[candidate]
    if "-" in candidate and candidate.endswith("Neural"):
        return candidate
    return DEFAULT_EDGE_VOICE


def resolve_edge_rate(rate: Optional[str] = None) -> str:
    """Resolve edge-tts speaking rate string (e.g. +7%, +0%, -5%)."""
    candidate = (rate if rate is not None else os.getenv("EDGE_TTS_RATE", DEFAULT_EDGE_RATE)).strip()
    return candidate or DEFAULT_EDGE_RATE


def resolve_edge_pitch(pitch: Optional[str] = None) -> str:
    """Resolve edge-tts pitch adjustment string (e.g. +1Hz, +0Hz, -2Hz)."""
    candidate = (pitch if pitch is not None else os.getenv("EDGE_TTS_PITCH", DEFAULT_EDGE_PITCH)).strip()
    return candidate or DEFAULT_EDGE_PITCH


async def _stream_edge_tts(
    text: str, output_path: str, voice: str, rate: str, pitch: str = DEFAULT_EDGE_PITCH
) -> List[WordTiming]:
    import edge_tts

    communicate = edge_tts.Communicate(
        text=text,
        voice=voice,
        rate=rate,
        pitch=pitch,
        boundary="WordBoundary",
    )
    timings: List[WordTiming] = []
    audio_chunks = bytearray()
    async for chunk in communicate.stream():
        chunk_type = chunk.get("type")
        if chunk_type == "audio":
            audio_chunks.extend(chunk.get("data", b""))
        elif chunk_type == "WordBoundary":
            offset_s = float(chunk.get("offset", 0)) / 1e7
            duration_s = float(chunk.get("duration", 0)) / 1e7
            word_text = str(chunk.get("text", "")).strip()
            if word_text:
                timings.append(
                    WordTiming(
                        start=offset_s,
                        end=max(offset_s + 0.05, offset_s + duration_s),
                        text=word_text,
                    )
                )

    if not audio_chunks:
        raise RuntimeError("edge-tts returned 0 audio bytes.")

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(bytes(audio_chunks))
    return timings


def synthesize_edge_tts(
    text: str,
    output_path: str,
    voice: Optional[str] = None,
    rate: Optional[str] = None,
    pitch: Optional[str] = None,
) -> TTSResult:
    """Synthesize speech with Microsoft Edge Neural TTS and return exact word timings."""
    resolved_voice = resolve_edge_voice(voice)
    resolved_rate = resolve_edge_rate(rate)
    resolved_pitch = resolve_edge_pitch(pitch)
    timings = asyncio.run(
        _stream_edge_tts(text, output_path, resolved_voice, resolved_rate, resolved_pitch)
    )
    log(
        f"[+] edge-tts synthesized {len(timings)} words with {resolved_voice} (rate={resolved_rate})",
        "success",
    )
    return TTSResult(
        audio_path=output_path,
        provider="edge",
        voice=resolved_voice,
        rate=resolved_rate,
        word_timings=timings,
    )


def synthesize_speech(
    text: str,
    output_path: str,
    voice: Optional[str] = None,
    *,
    provider: Optional[str] = None,
    rate: Optional[str] = None,
    pitch: Optional[str] = None,
) -> TTSResult:
    """
    Synthesize speech using edge-tts by default with automatic fallback to TikTok TTS.
    """
    chosen = (provider or os.getenv("TTS_PROVIDER") or DEFAULT_TTS_PROVIDER).strip().lower()
    if chosen == "tiktok":
        fallback_voice = (voice or "en_au_002").strip()
        tiktok_tts(text, fallback_voice, filename=output_path)
        return TTSResult(
            audio_path=output_path,
            provider="tiktok",
            voice=fallback_voice,
            rate="+0%",
            word_timings=[],
        )

    try:
        return synthesize_edge_tts(text=text, output_path=output_path, voice=voice, rate=rate, pitch=pitch)
    except Exception as exc:
        if chosen == "edge_strict":
            raise
        log(f"[!] edge-tts failed ({exc}); falling back to TikTok TTS.", "warning")
        fallback_voice = (voice if (voice and "_" in voice) else "en_au_002")
        tiktok_tts(text, fallback_voice, filename=output_path)
        return TTSResult(
            audio_path=output_path,
            provider="tiktok",
            voice=fallback_voice,
            rate="+0%",
            word_timings=[],
        )


def _format_srt_ts(seconds: float) -> str:
    ms_total = max(0, int(round(seconds * 1000)))
    hours, rem = divmod(ms_total, 3_600_000)
    minutes, rem = divmod(rem, 60_000)
    secs, ms = divmod(rem, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{ms:03d}"


def word_timings_to_srt(
    word_timings: List[WordTiming],
    *,
    max_words: int = 4,
    max_chars: int = 24,
    time_offset: float = 0.0,
) -> str:
    """Group exact WordBoundary timings into tight, readable Shorts caption cues (SRT)."""
    if not word_timings:
        return ""

    cues: List[tuple[float, float, str]] = []
    buf_words: List[WordTiming] = []

    def flush() -> None:
        if not buf_words:
            return
        start_t = max(0.0, buf_words[0].start - time_offset)
        end_t = max(start_t + 0.12, buf_words[-1].end - time_offset)
        text = " ".join(w.text for w in buf_words).strip()
        cues.append((start_t, end_t, text))
        buf_words.clear()

    for wt in word_timings:
        candidate_text = " ".join([*(w.text for w in buf_words), wt.text])
        if buf_words and (len(buf_words) >= max_words or len(candidate_text) > max_chars):
            flush()
        buf_words.append(wt)
        if wt.text.endswith((".", "!", "?", ";", ":")):
            flush()

    flush()

    lines: List[str] = []
    for idx, (start_t, end_t, text) in enumerate(cues, start=1):
        # Prevent overlap with next cue
        if idx < len(cues):
            next_start = cues[idx][0]
            if end_t > next_start:
                end_t = max(start_t + 0.08, next_start - 0.01)
        lines.append(f"{idx}\n{_format_srt_ts(start_t)} --> {_format_srt_ts(end_t)}\n{text}\n")
    return "\n".join(lines)
