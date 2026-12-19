import os
from typing import List, Optional, Set, Tuple

import requests

from logstream import log

PEXELS_VIDEO_SEARCH_URL = "https://api.pexels.com/videos/search"
PIXABAY_VIDEO_SEARCH_URL = "https://pixabay.com/api/videos/"
REQUEST_TIMEOUT_SECONDS = 20

_PLACEHOLDER_PREFIXES = (
    "placeholder",
    "your_",
    "your-",
    "changeme",
    "replace_",
    "xxx",
)


def is_valid_api_key(value: Optional[str]) -> bool:
    """Return True when an API key is non-empty and not an obvious placeholder."""
    if not value:
        return False
    cleaned = value.strip()
    if not cleaned:
        return False
    lowered = cleaned.lower()
    return not any(lowered.startswith(prefix) for prefix in _PLACEHOLDER_PREFIXES)


def resolve_stock_provider(
    pexels_api_key: Optional[str] = None,
    pixabay_api_key: Optional[str] = None,
    preferred: Optional[str] = None,
) -> Tuple[str, str]:
    """
    Resolve which stock-video provider and key to use.

    Priority:
    1. Explicit preferred argument or STOCK_VIDEO_PROVIDER env var if its key is valid.
    2. Pexels if pexels_api_key is valid.
    3. Pixabay if pixabay_api_key is valid.
    """
    pexels_key = (
        pexels_api_key if pexels_api_key is not None else os.getenv("PEXELS_API_KEY", "")
    )
    pixabay_key = (
        pixabay_api_key
        if pixabay_api_key is not None
        else os.getenv("PIXABAY_API_KEY", "")
    )
    pref = (
        (preferred if preferred is not None else os.getenv("STOCK_VIDEO_PROVIDER", ""))
        .strip()
        .lower()
    )

    if pref == "pixabay" and is_valid_api_key(pixabay_key):
        return ("pixabay", pixabay_key.strip())
    if pref == "pexels" and is_valid_api_key(pexels_key):
        return ("pexels", pexels_key.strip())

    if is_valid_api_key(pexels_key):
        return ("pexels", pexels_key.strip())
    if is_valid_api_key(pixabay_key):
        return ("pixabay", pixabay_key.strip())

    return ("", "")


def _pick_best_pixabay_variant(
    videos: dict, prefer_vertical: bool = True
) -> Optional[Tuple[int, int, str]]:
    """Pick the highest-value downloadable variant from a Pixabay hit videos dict."""
    candidates: List[Tuple[int, int, str]] = []
    for variant_name in ("large", "medium", "small", "tiny"):
        variant = videos.get(variant_name)
        if not isinstance(variant, dict):
            continue
        url = (variant.get("url") or "").strip()
        width = int(variant.get("width") or 0)
        height = int(variant.get("height") or 0)
        if not url or width <= 0 or height <= 0:
            continue

        is_vertical = 1 if (prefer_vertical and height > width) else 0
        short_side = min(width, height)
        if 1080 <= short_side <= 1440:
            quality_score = 3_000_000 + short_side
        elif short_side > 1440:
            quality_score = 2_000_000 + short_side
        elif short_side >= 720:
            quality_score = 1_000_000 + short_side
        else:
            quality_score = short_side
        candidates.append((is_vertical, quality_score, url))

    if not candidates:
        return None
    candidates.sort(key=lambda item: (item[0], item[1]), reverse=True)
    return candidates[0]


def search_pixabay_videos(
    query: str,
    api_key: str,
    it: int = 15,
    min_dur: int = 5,
    prefer_vertical: bool = True,
    exclude_urls: Optional[Set[str]] = None,
) -> List[str]:
    """Search Pixabay Video API for stock clips matching query."""
    excluded = exclude_urls or set()
    per_page = max(3, min(int(it), 200))
    params = {
        "key": api_key,
        "q": query,
        "per_page": per_page,
        "safesearch": "true",
        "video_type": "film",
    }

    ranked_urls: List[Tuple[int, int, str]] = []
    seen: Set[str] = set()
    try:
        response = requests.get(
            PIXABAY_VIDEO_SEARCH_URL,
            params=params,
            timeout=REQUEST_TIMEOUT_SECONDS,
        )
        if response.status_code != 200:
            log(
                f"[-] Pixabay video search failed with HTTP {response.status_code} for '{query}'.",
                "error",
            )
            return []

        payload = response.json()
        for hit in payload.get("hits", []):
            duration = int(hit.get("duration") or 0)
            if duration < min_dur:
                continue
            picked = _pick_best_pixabay_variant(
                hit.get("videos", {}), prefer_vertical=prefer_vertical
            )
            if not picked:
                continue
            _, _, url = picked
            if url in excluded or url in seen:
                continue
            seen.add(url)
            ranked_urls.append(picked)
    except Exception as exc:
        log(f"[-] Pixabay search error for '{query}': {exc}", "error")
        return []

    ranked_urls.sort(key=lambda item: (item[0], item[1]), reverse=True)
    urls = [item[2] for item in ranked_urls]
    log(f"\t=> [pixabay] \"{query}\" found {len(urls)} Videos", "info")
    return urls


def search_pexels_videos(
    query: str,
    api_key: str,
    it: int = 15,
    min_dur: int = 10,
    exclude_urls: Optional[Set[str]] = None,
) -> List[str]:
    """Search Pexels Video API for stock clips matching query."""
    excluded = exclude_urls or set()
    headers = {"Authorization": api_key}
    qurl = f"{PEXELS_VIDEO_SEARCH_URL}?query={query}&per_page={it}"

    video_urls: List[str] = []
    try:
        response = requests.get(qurl, headers=headers, timeout=REQUEST_TIMEOUT_SECONDS)
        if response.status_code != 200:
            log(
                f"[-] Pexels video search failed with HTTP {response.status_code} for '{query}'.",
                "error",
            )
            return []

        payload = response.json()
        videos = payload.get("videos", [])
        for video_item in videos[:it]:
            if int(video_item.get("duration") or 0) < min_dur:
                continue
            raw_urls = video_item.get("video_files", [])
            temp_video_url = ""
            best_res = 0
            for video in raw_urls:
                link = video.get("link", "")
                if ".com/video-files" in link:
                    res = int(video.get("width") or 0) * int(video.get("height") or 0)
                    if res > best_res:
                        temp_video_url = link
                        best_res = res

            if temp_video_url and temp_video_url not in excluded and temp_video_url not in video_urls:
                video_urls.append(temp_video_url)
    except Exception as exc:
        log("[-] No Videos found.", "error")
        log(str(exc), "error")

    log(f"\t=> [pexels] \"{query}\" found {len(video_urls)} Videos", "info")
    return video_urls


def search_for_stock_videos(
    query: str,
    api_key: Optional[str],
    it: int,
    min_dur: int,
    *,
    provider: Optional[str] = None,
    pixabay_api_key: Optional[str] = None,
    prefer_vertical: bool = True,
    exclude_urls: Optional[Set[str]] = None,
) -> List[str]:
    """
    Search for stock videos using Pexels and/or Pixabay with automatic fallback.

    Preserves the original 4-argument signature (query, api_key, it, min_dur)
    while allowing Pixabay usage whenever PIXABAY_API_KEY is configured.
    """
    pexels_key = api_key if api_key is not None else os.getenv("PEXELS_API_KEY", "")
    pixabay_key = (
        pixabay_api_key
        if pixabay_api_key is not None
        else os.getenv("PIXABAY_API_KEY", "")
    )

    chosen_provider, chosen_key = resolve_stock_provider(
        pexels_api_key=pexels_key,
        pixabay_api_key=pixabay_key,
        preferred=provider,
    )

    if not chosen_provider:
        log(
            "[-] No valid stock video API key configured (set PEXELS_API_KEY or PIXABAY_API_KEY).",
            "error",
        )
        return []

    if chosen_provider == "pixabay":
        results = search_pixabay_videos(
            query=query,
            api_key=chosen_key,
            it=it,
            min_dur=min_dur,
            prefer_vertical=prefer_vertical,
            exclude_urls=exclude_urls,
        )
        if results or provider == "pixabay" or not is_valid_api_key(pexels_key):
            return results
        log("[!] Pixabay returned 0 clips; falling back to Pexels.", "warning")
        return search_pexels_videos(
            query=query,
            api_key=pexels_key.strip(),
            it=it,
            min_dur=min_dur,
            exclude_urls=exclude_urls,
        )

    results = search_pexels_videos(
        query=query,
        api_key=chosen_key,
        it=it,
        min_dur=min_dur,
        exclude_urls=exclude_urls,
    )
    if results or provider == "pexels" or not is_valid_api_key(pixabay_key):
        return results

    log("[!] Pexels returned 0 clips; falling back to Pixabay.", "warning")
    return search_pixabay_videos(
        query=query,
        api_key=pixabay_key.strip(),
        it=it,
        min_dur=min_dur,
        prefer_vertical=prefer_vertical,
        exclude_urls=exclude_urls,
    )
