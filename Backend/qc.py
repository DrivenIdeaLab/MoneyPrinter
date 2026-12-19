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


# --- Quality Bar v2: Strict Copy-Consistency QC & Direct Amazon AU Product Link Validation ---

AMAZON_AU_DP_PATTERN = re.compile(
    r"^https://www\.amazon\.com\.au/dp/([A-Z0-9]{10})\?tag=mp1-home-22$"
)
MAX_TITLE_CHARS = 60

_PILLAR_FORBIDDEN_CARD_TERMS: Dict[str, Tuple[str, ...]] = {
    "aircon": ("plumber", "plumbing", "cistern", "gutter", "downpipe", "switchboard", "powerboard", "electrician"),
    "plumbing": ("aircon", "hvac", "ducted", "split system", "switchboard", "powerboard", "electrician", "smoke alarm"),
    "electrical": ("plumber", "plumbing", "cistern", "gutter", "downpipe", "hvac", "arctick"),
}

_PILLAR_REQUIRED_DISCLAIMER_TERMS: Dict[str, Tuple[str, ...]] = {
    "aircon": ("hvac", "arctick", "aircon"),
    "plumbing": ("plumber",),
    "electrical": ("electrician",),
}

_PILLAR_FORBIDDEN_DISCLAIMER_TERMS: Dict[str, Tuple[str, ...]] = {
    "aircon": ("plumber",),
    "plumbing": ("hvac", "arctick", "electrician"),
    "electrical": ("plumber", "hvac", "arctick"),
}

_WORD_NUMBER_MAP: Dict[str, str] = {
    "zero": "0",
    "one": "1",
    "two": "2",
    "three": "3",
    "four": "4",
    "five": "5",
    "six": "6",
    "seven": "7",
    "eight": "8",
    "nine": "9",
    "ten": "10",
    "fifteen": "15",
    "twenty": "20",
    "twenty-five": "25",
    "twenty five": "25",
}


@dataclass(frozen=True)
class CopyConsistencyReport:
    """Automated Quality Bar v2 copy-consistency & affiliate-compliance QC report."""

    slug: str
    passed: bool
    failures: List[str] = field(default_factory=list)
    checks: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def _extract_numeric_tokens(text: str) -> List[str]:
    """Extract normalized numeric tokens (e.g. '200', '2000', '15', '350') from copy."""
    cleaned = text.replace(",", "")
    return re.findall(r"\d+(?:\.\d+)?", cleaned)


def _normalize_numeric_corpus(text: str) -> str:
    """Normalize commas and common spelled-out numbers so script/overlay comparison is fair."""
    low = text.lower().replace(",", "")
    for word, digit in _WORD_NUMBER_MAP.items():
        low = re.sub(rf"\b{re.escape(word)}\b", digit, low)
    return low


def verify_amazon_au_url_live(url: str, *, timeout_s: float = 12.0) -> Tuple[bool, int, str]:
    """Verify an Amazon AU dp/<ASIN> URL returns HTTP 200 with a product title."""
    import html as html_lib
    import urllib.error
    import urllib.request

    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
            ),
            "Accept-Language": "en-AU,en;q=0.9",
        },
    )
    import http.client

    status = 0
    try:
        with urllib.request.urlopen(req, timeout=timeout_s) as resp:
            status = int(getattr(resp, "status", 200))
            try:
                raw = resp.read()
            except http.client.IncompleteRead as partial_exc:
                raw = partial_exc.partial
            body = raw.decode("utf-8", errors="ignore")
    except urllib.error.HTTPError as exc:
        return (False, int(exc.code), f"HTTP {exc.code}")
    except Exception as exc:
        return (False, 0, str(exc))

    match = re.search(r'id="productTitle"[^>]*>(.*?)</span>', body, re.S | re.I)
    title = html_lib.unescape(re.sub(r"\s+", " ", match.group(1)).strip()) if match else ""
    return (status == 200 and bool(title), status, title)


def validate_amazon_au_product_link(
    url: Optional[str],
    *,
    pillar: str,
    description: str,
    pinned_comment: str,
    disclosure: Optional[str],
    require_direct_dp: bool = True,
    verify_live: bool = False,
    timeout_s: float = 12.0,
) -> Tuple[bool, List[str], Dict[str, Any]]:
    """Validate Quality Bar v2 Amazon AU affiliate link and disclosure rules."""
    failures: List[str] = []
    meta: Dict[str, Any] = {"pillar": pillar, "url": url, "asin": None}

    if pillar == "electrical":
        if url:
            failures.append(
                "Safety-only electrical Short must NOT include an affiliate link."
            )
        return (len(failures) == 0, failures, meta)

    if not url:
        if require_direct_dp:
            failures.append("Commercial Short is missing a verified Amazon AU dp/<ASIN> link.")
        return (len(failures) == 0, failures, meta)

    if require_direct_dp:
        if "/s?" in url or "amazon.com.au/s" in url:
            failures.append(
                f"Generic Amazon AU search URL is disallowed under Quality Bar v2: {url}"
            )
        match = AMAZON_AU_DP_PATTERN.match(url.strip())
        if not match:
            failures.append(
                "Affiliate URL must match exact format "
                f"https://www.amazon.com.au/dp/<10-char-ASIN>?tag=mp1-home-22 (got: {url})"
            )
        else:
            meta["asin"] = match.group(1)

    if not disclosure or "amazon associate" not in disclosure.lower():
        failures.append("Missing plain-English Amazon Associates disclosure.")
    else:
        if disclosure not in description:
            failures.append("Amazon Associates disclosure missing from full description.")
        if disclosure not in pinned_comment:
            failures.append("Amazon Associates disclosure missing from full pinned comment.")

    if verify_live and not failures:
        ok, status, title = verify_amazon_au_url_live(url, timeout_s=timeout_s)
        meta["live_http_status"] = status
        meta["live_product_title"] = title
        if not ok:
            failures.append(
                f"Live Amazon AU verification failed for {url} (HTTP {status}: {title})"
            )

    return (len(failures) == 0, failures, meta)


def validate_template_copy_consistency(
    template: Any,
    *,
    existing_slugs: Sequence[str] = (),
    require_direct_dp: bool = False,
    verify_live_affiliate: bool = False,
) -> CopyConsistencyReport:
    """Run strict Quality Bar v2 copy-consistency QC before any Short renders.

    Catches:
    1. Duplicate slugs/topics against earlier batches.
    2. Title length violations (>60 chars).
    3. Cross-pillar card label mismatches (e.g. 'PLUMBING' label on an aircon Short).
    4. Wrong or copy-pasted tradie disclaimers for the Short's pillar.
    5. Script/overlay numeric drift (callout stat numbers missing from script/facts).
    6. Amazon AU direct dp/<ASIN>?tag=mp1-home-22 & disclosure compliance.
    """
    failures: List[str] = []
    checks: Dict[str, Any] = {}

    # 1. Duplicate topic/slug check
    dup = template.slug in set(existing_slugs)
    checks["duplicate_slug"] = not dup
    if dup:
        failures.append(f"Duplicate slug '{template.slug}' overlaps an earlier batch.")

    # 2. Title length check
    title_len = len(template.title)
    checks["title_chars"] = title_len
    if title_len > MAX_TITLE_CHARS:
        failures.append(f"Title exceeds {MAX_TITLE_CHARS} chars ({title_len}): {template.title}")

    # 3. Card label / pillar consistency
    pillar = template.pillar
    forbidden_cards = _PILLAR_FORBIDDEN_CARD_TERMS.get(pillar, ())
    mismatched_cards: List[str] = []
    for callout in template.callouts:
        low_text = callout.text.lower()
        for bad in forbidden_cards:
            if re.search(rf"\b{re.escape(bad)}\b", low_text):
                mismatched_cards.append(f"{callout.text!r} (contains {bad!r} on {pillar} Short)")
    checks["card_label_consistency"] = len(mismatched_cards) == 0
    if mismatched_cards:
        failures.append("Mismatched card labels: " + "; ".join(mismatched_cards))

    # 4. Pillar-matched licensed-tradie disclaimer check
    disc_low = template.disclaimer_text.lower()
    req_terms = _PILLAR_REQUIRED_DISCLAIMER_TERMS.get(pillar, ())
    forb_terms = _PILLAR_FORBIDDEN_DISCLAIMER_TERMS.get(pillar, ())
    has_req = any(term in disc_low for term in req_terms) if req_terms else True
    bad_disc = [term for term in forb_terms if term in disc_low]
    checks["disclaimer_consistency"] = has_req and not bad_disc
    if not has_req:
        failures.append(
            f"Disclaimer for '{pillar}' Short must reference one of {req_terms}: {template.disclaimer_text!r}"
        )
    if bad_disc:
        failures.append(
            f"Copy-pasted/wrong disclaimer on '{pillar}' Short references {bad_disc}: {template.disclaimer_text!r}"
        )

    # 5. Script/overlay numeric drift check
    corpus_parts = [template.curated_script or "", template.description_summary, " ".join(template.grounded_facts)]
    norm_corpus = _normalize_numeric_corpus(" ".join(corpus_parts))
    drifted_nums: List[str] = []
    for callout in template.callouts:
        if callout.kind == "stat":
            for num in _extract_numeric_tokens(callout.text):
                if not re.search(rf"\b{re.escape(num)}\b", norm_corpus):
                    drifted_nums.append(f"{num} in {callout.text!r}")
    checks["script_overlay_alignment"] = len(drifted_nums) == 0
    if drifted_nums:
        failures.append("Script/overlay numeric drift detected: " + ", ".join(drifted_nums))

    # 6. Affiliate link & disclosure validation
    aff_ok, aff_failures, aff_meta = validate_amazon_au_product_link(
        template.affiliate_url,
        pillar=pillar,
        description=template.full_description(),
        pinned_comment=template.full_pinned_comment(),
        disclosure=template.affiliate_disclosure,
        require_direct_dp=require_direct_dp,
        verify_live=verify_live_affiliate,
    )
    checks["affiliate_validation"] = aff_meta
    if not aff_ok:
        failures.extend(aff_failures)

    # 7. Commercial Batch 3+ Shorts must include a clear reason to pick the product
    if require_direct_dp and pillar != "electrical":
        reason = getattr(template, "affiliate_reason", None)
        checks["affiliate_reason_present"] = bool(reason and reason.strip())
        if not checks["affiliate_reason_present"]:
            failures.append("Commercial Quality Bar v2 Short must include an honest affiliate_reason.")

    return CopyConsistencyReport(
        slug=template.slug,
        passed=len(failures) == 0,
        failures=failures,
        checks=checks,
    )
