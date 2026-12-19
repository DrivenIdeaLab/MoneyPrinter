from pathlib import Path
from unittest.mock import patch

import captions
import qc
import tts_engine
import video
import visuals
from templates.au_home_services import (
    AMAZON_AU_DISCLOSURE,
    AMAZON_AU_TAG,
    get_template,
    list_templates,
)


def test_kinetic_ass_generation_and_safe_zone_validation():
    timings = [
        tts_engine.WordTiming(0.0, 0.25, "Stop"),
        tts_engine.WordTiming(0.26, 0.50, "setting"),
        tts_engine.WordTiming(0.51, 0.80, "AC"),
        tts_engine.WordTiming(0.85, 1.15, "to"),
        tts_engine.WordTiming(1.16, 1.50, "18°C."),
    ]
    ass_text = captions.build_kinetic_ass(timings, max_words_per_phrase=3)
    assert "PlayResX: 1080" in ass_text
    assert "PlayResY: 1920" in ass_text
    assert captions.ASS_ACTIVE_WORD_COLOR in ass_text
    assert ass_text.count("Dialogue: 0,") == len(timings)

    check = captions.validate_ass_safe_zone(ass_text)
    assert check["passed"] is True
    assert check["margin_l"] >= video.SAFE_ZONE_LEFT
    assert check["right_edge"] <= video.SAFE_ZONE_RIGHT
    assert video.SAFE_ZONE_TOP < check["baseline_y"] <= video.SAFE_ZONE_BOTTOM


def test_visuals_motion_filter_and_callout_png_safe_zones(tmp_path: Path):
    for idx in range(4):
        filt = visuals.build_motion_filter(idx, duration=4.5, fps=30)
        assert "crop=1080:1920:" in filt
        assert "settb=AVTB" in filt
        assert "format=yuv420p" in filt

    font_path = str((Path(__file__).resolve().parents[1] / "fonts" / "bold_font.ttf").resolve())
    callout = video.CalloutOverlay(text="STOP SETTING AC TO 18°C", start=0.0, end=3.2, kind="hook")
    cw, ch = visuals.render_callout_png(callout, font_path, str(tmp_path / "hook.png"), step_badge="AU HOME CHECK")
    assert cw <= video.SAFE_ZONE_MAX_WIDTH
    assert ch > 60

    dw, dh = visuals.render_disclaimer_png(
        "General info only. Use a licensed AU electrician for 240V alarms.",
        font_path,
        str(tmp_path / "disc.png"),
    )
    assert dw <= video.SAFE_ZONE_MAX_WIDTH
    assert dh > 24


def test_qc_word_accuracy_and_sha256(tmp_path: Path):
    acc, recall = qc.compute_word_accuracy(
        "Set your aircon between 25 and 27 degrees to save 10 percent.",
        "Set your aircon between 25 and 27 degrees to save 10%.",
    )
    assert acc == 100.0
    assert recall == 100.0

    sample = tmp_path / "sample.bin"
    sample.write_bytes(b"moneyprinter-mp1")
    digest = qc.compute_sha256(str(sample))
    assert len(digest) == 64


def test_run_publish_guard_blocks_bad_resolution_and_passes_good_render(tmp_path: Path):
    dummy = tmp_path / "short.mp4"
    dummy.write_bytes(b"0000")

    good_meta = {
        "width": 1080,
        "height": 1920,
        "video_codec": "h264",
        "audio_codec": "aac",
        "fps": "30/1",
        "duration_s": 28.5,
        "size_bytes": 12000000,
        "bit_rate": 3500000,
    }
    good_audio = {
        "mean_volume_db": -16.0,
        "max_volume_db": -2.1,
        "silence_starts_s": [5.2],
        "dead_silence_at_0s": False,
    }
    good_whisper = {
        "model": "base.en",
        "language": "en",
        "transcript": "hello world test script",
        "word_accuracy_pct": 95.0,
        "token_recall_pct": 95.0,
    }

    with (
        patch.object(qc, "probe_video_metadata", return_value=good_meta),
        patch.object(qc, "analyze_audio_qc", return_value=good_audio),
        patch.object(qc, "transcribe_with_whisper", return_value=good_whisper),
    ):
        report = qc.run_publish_guard(str(dummy), reference_script="hello world test script", run_whisper=True)
        assert report.passed is True
        assert report.failures == []

    bad_meta = dict(good_meta, width=1920, height=1080)
    with (
        patch.object(qc, "probe_video_metadata", return_value=bad_meta),
        patch.object(qc, "analyze_audio_qc", return_value=good_audio),
    ):
        report = qc.run_publish_guard(str(dummy), run_whisper=False)
        assert report.passed is False
        assert any("1080x1920" in f for f in report.failures)


def test_w1b2_templates_are_distinct_and_compliant():
    b1 = list_templates(batch="w1b1")
    b2 = list_templates(batch="w1b2")
    assert len(b1) == 3
    assert len(b2) == 3
    assert {t.slug for t in b1}.isdisjoint({t.slug for t in b2})
    assert {t.pillar for t in b2} == {"aircon", "plumbing", "electrical"}

    for tmpl in b2:
        assert len(tmpl.title) <= 60
        assert tmpl.curated_script and len(tmpl.curated_script.split()) >= 65
        assert tmpl.cited_sources

    for slug in ("aircon-split-thermostat-au", "plumbing-silent-toilet-leak-au"):
        tmpl = get_template(slug)
        assert tmpl.affiliate_url and f"tag={AMAZON_AU_TAG}" in tmpl.affiliate_url
        assert AMAZON_AU_DISCLOSURE in tmpl.full_description()
        assert AMAZON_AU_DISCLOSURE in tmpl.full_pinned_comment()

    assert get_template("electrical-smoke-alarm-expiry-au").affiliate_url is None


def test_resolve_edge_pitch_defaults_and_override(monkeypatch):
    monkeypatch.delenv("EDGE_TTS_PITCH", raising=False)
    assert tts_engine.resolve_edge_pitch() == "+0Hz"
    assert tts_engine.resolve_edge_pitch("+1Hz") == "+1Hz"
