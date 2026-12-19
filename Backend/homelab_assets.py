"""Homelab NanoBanana3 artifact loader for MoneyPrinter-Lab handoff (Quality Bar v2).

Consumes rendered images from HOMELAB_ARTIFACTS_DIR (default:
/workspace/MoneyPrinter-Lab/artifacts/mp1) mapped by deterministic job_id, validates
image dimensions and readability, and falls back gracefully to local/stock clips
when homelab artifacts have not yet arrived.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional, Sequence, Tuple, Union

from PIL import Image

DEFAULT_HOMELAB_ARTIFACTS_DIR = "/workspace/MoneyPrinter-Lab/artifacts/mp1"
SUPPORTED_IMAGE_EXTENSIONS: Tuple[str, ...] = (".png", ".jpg", ".jpeg", ".webp")


@dataclass(frozen=True)
class HomelabAssetMatch:
    """Validation result for a single homelab NanoBanana3 scene job artifact."""

    job_id: str
    path: Optional[str]
    width: Optional[int]
    height: Optional[int]
    valid: bool
    reason: str


@dataclass(frozen=True)
class HomelabSceneResolution:
    """Resolved media list for a Short, combining homelab visuals with graceful fallback."""

    media_paths: List[str] = field(default_factory=list)
    homelab_used: int = 0
    fallback_used: int = 0
    missing_job_ids: List[str] = field(default_factory=list)
    matches: List[HomelabAssetMatch] = field(default_factory=list)
    frame1_is_homelab: bool = False


def get_homelab_artifacts_dir(override: Optional[Union[str, Path]] = None) -> Path:
    """Return the configured homelab artifacts directory for MP1."""
    if override is not None:
        return Path(override)
    env_val = os.getenv("HOMELAB_ARTIFACTS_DIR", "").strip()
    return Path(env_val) if env_val else Path(DEFAULT_HOMELAB_ARTIFACTS_DIR)


def _find_artifact_file(artifacts_dir: Path, job_id: str) -> Optional[Path]:
    """Locate a rendered image file for job_id inside artifacts_dir."""
    if not artifacts_dir.exists() or not artifacts_dir.is_dir():
        return None
    for ext in SUPPORTED_IMAGE_EXTENSIONS:
        direct = artifacts_dir / f"{job_id}{ext}"
        if direct.is_file():
            return direct
    nested_dir = artifacts_dir / job_id
    if nested_dir.is_dir():
        for ext in SUPPORTED_IMAGE_EXTENSIONS:
            candidate = nested_dir / f"output{ext}"
            if candidate.is_file():
                return candidate
        for child in sorted(nested_dir.iterdir()):
            if child.is_file() and child.suffix.lower() in SUPPORTED_IMAGE_EXTENSIONS:
                return child
    return None


def validate_homelab_image(
    path: Path,
    *,
    min_width: int = 720,
    min_height: int = 1280,
) -> Tuple[bool, Optional[int], Optional[int], str]:
    """Verify an artifact image is readable and meets minimum portrait resolution."""
    try:
        with Image.open(path) as img:
            width, height = img.size
            img.verify()
    except Exception as exc:
        return (False, None, None, f"unreadable image: {exc}")

    if width < min_width or height < min_height:
        return (
            False,
            width,
            height,
            f"dimensions {width}x{height} below minimum {min_width}x{min_height}",
        )
    return (True, width, height, "ok")


def load_homelab_scene_assets(
    job_ids: Sequence[str],
    *,
    artifacts_dir: Optional[Union[str, Path]] = None,
    fallback_clips: Sequence[str] = (),
    min_width: int = 720,
    min_height: int = 1280,
) -> HomelabSceneResolution:
    """Resolve ordered scene media from homelab artifacts with graceful fallback.

    Slot 0 corresponds to Frame-1 visual proof. Missing or invalid artifacts fall
    back to fallback_clips in order so unit tests and dry runs remain green even
    before NanoBanana3 outputs are committed to MoneyPrinter-Lab.
    """
    base_dir = get_homelab_artifacts_dir(artifacts_dir)
    media_paths: List[str] = []
    matches: List[HomelabAssetMatch] = []
    missing_job_ids: List[str] = []
    homelab_used = 0
    fallback_used = 0
    frame1_is_homelab = False

    valid_fallbacks = [str(p) for p in fallback_clips if p]
    fb_cursor = 0

    for idx, job_id in enumerate(job_ids):
        found = _find_artifact_file(base_dir, job_id)
        if found is not None:
            ok, w, h, reason = validate_homelab_image(
                found,
                min_width=min_width,
                min_height=min_height,
            )
            matches.append(
                HomelabAssetMatch(
                    job_id=job_id,
                    path=str(found),
                    width=w,
                    height=h,
                    valid=ok,
                    reason=reason,
                )
            )
            if ok:
                media_paths.append(str(found))
                homelab_used += 1
                if idx == 0:
                    frame1_is_homelab = True
                continue
            missing_job_ids.append(job_id)
        else:
            matches.append(
                HomelabAssetMatch(
                    job_id=job_id,
                    path=None,
                    width=None,
                    height=None,
                    valid=False,
                    reason="artifact not found",
                )
            )
            missing_job_ids.append(job_id)

        if valid_fallbacks:
            media_paths.append(valid_fallbacks[fb_cursor % len(valid_fallbacks)])
            fb_cursor += 1
            fallback_used += 1

    if not job_ids and valid_fallbacks:
        media_paths.extend(valid_fallbacks)
        fallback_used = len(valid_fallbacks)

    return HomelabSceneResolution(
        media_paths=media_paths,
        homelab_used=homelab_used,
        fallback_used=fallback_used,
        missing_job_ids=missing_job_ids,
        matches=matches,
        frame1_is_homelab=frame1_is_homelab,
    )
