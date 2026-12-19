"""Automated Publish-Guard & local Whisper QC for rendered YouTube Shorts.

Adapted from open-source quality gating patterns in:
- office233/MoneyPrinterPro (MIT): publish-guard threshold evaluation
- harry0703/MoneyPrinterTurbo (MIT): lazy-loaded local faster-whisper (CPU int8)
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import tempfile
import threading
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from video import SHORTS_HEIGHT, SHORTS_WIDTH

DEFAULT_WHISPER_MODEL = "base.en"
MIN_DURATION_S = 20.0
MAX_DURATION_S = 45.0
MIN_WHISPER_ACCURACY_PCT = 85.0

_WHISPER_LOCK = threading.Lock()
_WHISPER_MODELS: Dict[str, Any] = {}


@dataclass(frozen=True)
class QCReport:
    """Structured quality-gate report for a rendered Short."""

    file_path: str
    sha256: str
    passed: bool
    failures: List[str] = field(default_factory=list)
    ffprobe: Dict[str, Any] = field(default_factory=dict)
    audio: Dict[str, Any] = field(default_factory=dict)
    whisper: Dict[str, Any] = field(default_factory=dict)
    frames: Dict[str, str] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def compute_sha256(file_path: str) -> str:
    """Compute exact SHA-256 hex digest of a file."""
    h = hashlib.sha256()
    with open(file_path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def probe_video_metadata(video_path: str) -> Dict[str, Any]:
    """Run ffprobe to inspect video/audio codecs, dimensions, duration, and size."""
    proc = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration,size,bit_rate:stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate",
            "-of",
            "json",
            video_path,
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    data = json.loads(proc.stdout)
    v_stream = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), {})
    a_stream = next((s for s in data.get("streams", []) if s.get("codec_type") == "audio"), {})
    fmt = data.get("format", {})
    return {
        "width": int(v_stream.get("width", 0)),
        "height": int(v_stream.get("height", 0)),
        "video_codec": str(v_stream.get("codec_name", "")),
        "audio_codec": str(a_stream.get("codec_name", "")),
        "fps": str(v_stream.get("r_frame_rate", "")),
        "duration_s": round(float(fmt.get("duration", 0.0)), 2),
        "size_bytes": int(fmt.get("size", 0)),
        "bit_rate": int(fmt.get("bit_rate", 0)),
    }


def analyze_audio_qc(video_path: str) -> Dict[str, Any]:
    """Run FFmpeg volumedetect and silencedetect on a rendered Short."""
    vol_proc = subprocess.run(
        ["ffmpeg", "-i", video_path, "-af", "volumedetect", "-f", "null", "-"],
        capture_output=True,
        text=True,
        check=False,
    )
    sil_proc = subprocess.run(
        [
            "ffmpeg",
            "-i",
            video_path,
            "-af",
            "silencedetect=noise=-35dB:d=0.35",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    mean_match = re.search(r"mean_volume:\s*([-0-9.]+)\s*dB", vol_proc.stderr)
    max_match = re.search(r"max_volume:\s*([-0-9.]+)\s*dB", vol_proc.stderr)
    sil_starts = [float(x) for x in re.findall(r"silence_start:\s*([0-9.]+)", sil_proc.stderr)]

    mean_db = float(mean_match.group(1)) if mean_match else None
    max_db = float(max_match.group(1)) if max_match else None
    dead_silence_at_0s = any(s <= 0.05 for s in sil_starts)

    return {
        "mean_volume_db": mean_db,
        "max_volume_db": max_db,
        "silence_starts_s": sil_starts,
        "dead_silence_at_0s": dead_silence_at_0s,
    }


def _normalize_words(text: str) -> List[str]:
    """Normalize text for fair word-level comparison (handles $, %, °C, hyphens)."""
    cleaned = text.lower()
    cleaned = cleaned.replace("°c", " degrees celsius ").replace("°", " degrees ")
    cleaned = cleaned.replace("%", " percent ").replace("$", " dollars ")
    cleaned = cleaned.replace("-", " ").replace("–", " ").replace("—", " ")
    cleaned = re.sub(r"[^a-z0-9\s]", " ", cleaned)
    return [w for w in cleaned.split() if w]


def compute_word_accuracy(reference_text: str, hypothesis_text: str) -> Tuple[float, float]:
    """Compute (word_accuracy_pct, token_recall_pct) via Levenshtein WER."""
    ref = _normalize_words(reference_text)
    hyp = _normalize_words(hypothesis_text)
    if not ref:
        return (100.0 if not hyp else 0.0, 100.0)

    # Standard dynamic programming edit distance on word tokens
    dp = list(range(len(hyp) + 1))
    for i, r_word in enumerate(ref, start=1):
        prev = dp[0]
        dp[0] = i
        for j, h_word in enumerate(hyp, start=1):
            temp = dp[j]
            cost = 0 if r_word == h_word else 1
            dp[j] = min(dp[j] + 1, dp[j - 1] + 1, prev + cost)
            prev = temp

    wer = dp[len(hyp)] / len(ref)
    accuracy_pct = round(max(0.0, (1.0 - wer) * 100.0), 1)

    hyp_set = set(hyp)
    matched = sum(1 for w in ref if w in hyp_set)
    recall_pct = round((matched / len(ref)) * 100.0, 1)
    return (accuracy_pct, recall_pct)


def _get_whisper_model(model_size: str = DEFAULT_WHISPER_MODEL):
    """Lazy-load faster-whisper on CPU with int8 quantization ($0 local)."""
    with _WHISPER_LOCK:
        if model_size not in _WHISPER_MODELS:
            from faster_whisper import WhisperModel

            _WHISPER_MODELS[model_size] = WhisperModel(
                model_size,
                device="cpu",
                compute_type="float32",
            )
        return _WHISPER_MODELS[model_size]


def transcribe_with_whisper(
    media_path: str,
    *,
    reference_script: Optional[str] = None,
    model_size: str = DEFAULT_WHISPER_MODEL,
) -> Dict[str, Any]:
    """Transcribe rendered audio locally via faster-whisper (16kHz mono WAV) and score against script."""
    model = _get_whisper_model(model_size)
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=True) as tmp_wav:
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-hide_banner",
                "-loglevel",
                "error",
                "-i",
                media_path,
                "-vn",
                "-ac",
                "1",
                "-ar",
                "16000",
                "-c:a",
                "pcm_s16le",
                tmp_wav.name,
            ],
            check=True,
        )
        segments, info = model.transcribe(
            tmp_wav.name,
            language="en",
            beam_size=3,
            condition_on_previous_text=False,
        )
        segments = list(segments)
    transcript = " ".join(seg.text.strip() for seg in segments if seg.text.strip()).strip()
    result: Dict[str, Any] = {
        "model": model_size,
        "language": getattr(info, "language", "en"),
        "transcript": transcript,
    }
    if reference_script is not None:
        acc, recall = compute_word_accuracy(reference_script, transcript)
        result["word_accuracy_pct"] = acc
        result["token_recall_pct"] = recall
    return result


def extract_review_frames(video_path: str, out_dir: str, duration_s: float) -> Dict[str, str]:
    """Extract 3 review frames (0.5s, mid, near-end) for visual safe-zone QC."""
    target = Path(out_dir)
    target.mkdir(parents=True, exist_ok=True)
    timestamps = {
        "start": 0.5,
        "mid": max(1.0, round(duration_s * 0.5, 2)),
        "end": max(1.5, round(duration_s - 0.8, 2)),
    }
    frames: Dict[str, str] = {}
    for label, ts in timestamps.items():
        jpg = str(target / f"{label}.jpg")
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-ss",
                f"{ts:.2f}",
                "-i",
                video_path,
                "-frames:v",
                "1",
                "-q:v",
                "2",
                jpg,
            ],
            capture_output=True,
            check=True,
        )
        frames[label] = jpg
    return frames


def run_publish_guard(
    video_path: str,
    *,
    reference_script: Optional[str] = None,
    frames_dir: Optional[str] = None,
    run_whisper: bool = True,
    whisper_model: str = DEFAULT_WHISPER_MODEL,
    min_whisper_accuracy_pct: float = MIN_WHISPER_ACCURACY_PCT,
) -> QCReport:
    """Run full automated Publish-Guard QC on a rendered Short."""
    sha = compute_sha256(video_path)
    meta = probe_video_metadata(video_path)
    audio = analyze_audio_qc(video_path)
    failures: List[str] = []

    if meta["width"] != SHORTS_WIDTH or meta["height"] != SHORTS_HEIGHT:
        failures.append(f"Expected {SHORTS_WIDTH}x{SHORTS_HEIGHT}, got {meta['width']}x{meta['height']}")
    if meta["video_codec"] != "h264":
        failures.append(f"Expected h264 video codec, got {meta['video_codec']}")
    if meta["audio_codec"] != "aac":
        failures.append(f"Expected aac audio codec, got {meta['audio_codec']}")
    if not (MIN_DURATION_S <= meta["duration_s"] <= MAX_DURATION_S):
        failures.append(
            f"Duration {meta['duration_s']}s outside {MIN_DURATION_S}-{MAX_DURATION_S}s target"
        )
    if audio["dead_silence_at_0s"]:
        failures.append("Dead silence detected at 0.0s")
    if audio["max_volume_db"] is not None and audio["max_volume_db"] > -0.2:
        failures.append(f"Audio clipping risk: max_volume={audio['max_volume_db']} dB")

    whisper_info: Dict[str, Any] = {}
    if run_whisper:
        whisper_info = transcribe_with_whisper(
            video_path,
            reference_script=reference_script,
            model_size=whisper_model,
        )
        if reference_script is not None:
            acc = float(whisper_info.get("word_accuracy_pct", 0.0))
            recall = float(whisper_info.get("token_recall_pct", 0.0))
            if max(acc, recall) < min_whisper_accuracy_pct:
                failures.append(
                    f"Whisper transcript check below threshold: acc={acc}%, recall={recall}% (< {min_whisper_accuracy_pct}%)"
                )

    frames: Dict[str, str] = {}
    if frames_dir:
        frames = extract_review_frames(video_path, frames_dir, meta["duration_s"])

    return QCReport(
        file_path=video_path,
        sha256=sha,
        passed=len(failures) == 0,
        failures=failures,
        ffprobe=meta,
        audio=audio,
        whisper=whisper_info,
        frames=frames,
    )
