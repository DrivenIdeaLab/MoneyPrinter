from pathlib import Path

import tts_engine


def test_resolve_edge_voice_maps_legacy_aliases_and_passes_neural_names(monkeypatch):
    monkeypatch.delenv("EDGE_TTS_VOICE", raising=False)
    assert tts_engine.resolve_edge_voice("en_au_002") == "en-AU-WilliamNeural"
    assert tts_engine.resolve_edge_voice("en_au_001") == "en-AU-NatashaNeural"
    assert tts_engine.resolve_edge_voice("en-AU-NatashaNeural") == "en-AU-NatashaNeural"
    assert tts_engine.resolve_edge_voice("") == tts_engine.DEFAULT_EDGE_VOICE


def test_resolve_edge_rate_respects_env_and_explicit_override(monkeypatch):
    monkeypatch.setenv("EDGE_TTS_RATE", "+10%")
    assert tts_engine.resolve_edge_rate() == "+10%"
    assert tts_engine.resolve_edge_rate("+5%") == "+5%"


def test_word_timings_to_srt_groups_words_and_applies_offset():
    timings = [
        tts_engine.WordTiming(0.10, 0.35, "Check"),
        tts_engine.WordTiming(0.36, 0.55, "your"),
        tts_engine.WordTiming(0.56, 0.85, "filter."),
        tts_engine.WordTiming(0.95, 1.30, "Save"),
        tts_engine.WordTiming(1.31, 1.75, "money."),
    ]
    srt = tts_engine.word_timings_to_srt(timings, max_words=4, max_chars=24, time_offset=0.05)
    assert "00:00:00,050 --> 00:00:00,800" in srt
    assert "Check your filter." in srt
    assert "00:00:00,900 --> 00:00:01,700" in srt
    assert "Save money." in srt


def test_synthesize_speech_uses_edge_by_default(monkeypatch, tmp_path: Path):
    out_file = tmp_path / "voice.mp3"
    expected = tts_engine.TTSResult(
        audio_path=str(out_file),
        provider="edge",
        voice="en-AU-WilliamNeural",
        rate="+7%",
        word_timings=[tts_engine.WordTiming(0.0, 0.4, "Hello")],
    )
    monkeypatch.setattr(tts_engine, "synthesize_edge_tts", lambda **kwargs: expected)
    result = tts_engine.synthesize_speech("Hello", str(out_file), voice="en_au_002")
    assert result.provider == "edge"
    assert result.voice == "en-AU-WilliamNeural"
    assert len(result.word_timings) == 1


def test_synthesize_speech_falls_back_to_tiktok_when_edge_fails(monkeypatch, tmp_path: Path):
    out_file = tmp_path / "fallback.mp3"
    called = {}

    def fail_edge(**kwargs):
        raise RuntimeError("network blocked")

    def fake_tiktok(text, voice, filename):
        called["text"] = text
        called["voice"] = voice
        Path(filename).write_bytes(b"fake-mp3")

    monkeypatch.delenv("TTS_PROVIDER", raising=False)
    monkeypatch.setattr(tts_engine, "synthesize_edge_tts", fail_edge)
    monkeypatch.setattr(tts_engine, "tiktok_tts", fake_tiktok)

    result = tts_engine.synthesize_speech("Test line", str(out_file), voice="en-AU-WilliamNeural")
    assert result.provider == "tiktok"
    assert result.voice == "en_au_002"
    assert out_file.exists()
    assert called["text"] == "Test line"
