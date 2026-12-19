from types import SimpleNamespace

import search


class _DummyResponse:
    def __init__(self, status_code: int, payload: dict):
        self.status_code = status_code
        self._payload = payload

    def json(self):
        return self._payload


def test_is_valid_api_key_rejects_empty_and_placeholders():
    assert search.is_valid_api_key("") is False
    assert search.is_valid_api_key("   ") is False
    assert search.is_valid_api_key("placeholder_pexels_key") is False
    assert search.is_valid_api_key("your_api_key_here") is False
    assert search.is_valid_api_key("real-key-12345") is True


def test_resolve_stock_provider_prefers_pixabay_when_pexels_is_placeholder(monkeypatch):
    monkeypatch.delenv("STOCK_VIDEO_PROVIDER", raising=False)
    provider, key = search.resolve_stock_provider(
        pexels_api_key="placeholder_pexels",
        pixabay_api_key="real_pixabay_key",
    )
    assert provider == "pixabay"
    assert key == "real_pixabay_key"


def test_search_pixabay_videos_prefers_vertical_filters_duration_and_excludes(monkeypatch):
    payload = {
        "hits": [
            {
                "id": 1,
                "duration": 4,  # too short
                "videos": {"large": {"url": "https://cdn.pixabay.com/short.mp4", "width": 1080, "height": 1920}},
            },
            {
                "id": 2,
                "duration": 12,
                "videos": {
                    "large": {"url": "https://cdn.pixabay.com/landscape.mp4", "width": 1920, "height": 1080},
                    "small": {"url": "https://cdn.pixabay.com/landscape_sm.mp4", "width": 960, "height": 540},
                },
            },
            {
                "id": 3,
                "duration": 15,
                "videos": {
                    "large": {"url": "https://cdn.pixabay.com/vertical.mp4", "width": 1080, "height": 1920},
                },
            },
            {
                "id": 4,
                "duration": 14,
                "videos": {
                    "large": {"url": "https://cdn.pixabay.com/excluded.mp4", "width": 1080, "height": 1920},
                },
            },
        ]
    }

    def fake_get(url, params=None, timeout=None):
        assert url == search.PIXABAY_VIDEO_SEARCH_URL
        assert params["key"] == "pix_test_key"
        assert params["q"] == "air conditioner"
        assert params["per_page"] >= 3
        return _DummyResponse(200, payload)

    monkeypatch.setattr(search.requests, "get", fake_get)

    urls = search.search_pixabay_videos(
        "air conditioner",
        "pix_test_key",
        it=5,
        min_dur=8,
        prefer_vertical=True,
        exclude_urls={"https://cdn.pixabay.com/excluded.mp4"},
    )

    assert urls == [
        "https://cdn.pixabay.com/vertical.mp4",
        "https://cdn.pixabay.com/landscape.mp4",
    ]


def test_search_for_stock_videos_falls_back_from_pexels_to_pixabay(monkeypatch):
    calls = []

    def fake_get(url, headers=None, params=None, timeout=None):
        calls.append(url)
        if "pexels.com" in url:
            return _DummyResponse(401, {"error": "Unauthorized"})
        return _DummyResponse(
            200,
            {
                "hits": [
                    {
                        "id": 99,
                        "duration": 10,
                        "videos": {
                            "medium": {"url": "https://cdn.pixabay.com/fallback.mp4", "width": 1920, "height": 1080}
                        },
                    }
                ]
            },
        )

    monkeypatch.delenv("STOCK_VIDEO_PROVIDER", raising=False)
    monkeypatch.setattr(search.requests, "get", fake_get)

    urls = search.search_for_stock_videos(
        "plumber",
        "valid_looking_pexels_key",
        5,
        8,
        pixabay_api_key="real_pixabay_key",
    )

    assert urls == ["https://cdn.pixabay.com/fallback.mp4"]
    assert any("pexels.com" in c for c in calls)
    assert any("pixabay.com" in c for c in calls)
