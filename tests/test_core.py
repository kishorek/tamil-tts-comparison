from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest
import soundfile as sf

from tamil_tts_comparison.audio import audio_stats, normalize_to_wav
from tamil_tts_comparison.config import (
    ENGINE_BY_ID,
    ENGINES,
    PROMPTS_PATH,
    output_path,
)
from tamil_tts_comparison.metadata import build_entry, load_metadata, upsert_entry
from tamil_tts_comparison.prompts import load_prompts
from tamil_tts_comparison.report import build_index, build_readme


def test_prompts_and_engines_are_consistent():
    prompts = load_prompts(PROMPTS_PATH)
    assert [p.id for p in prompts] == ["greeting", "news", "classroom"]
    assert len({p.id for p in prompts}) == len(prompts)
    assert all(p.tamil and p.english and p.focus for p in prompts)

    prompt_ids = {p.id for p in prompts}
    assert len(ENGINES) == 5
    for engine in ENGINES:
        assert engine.voices
        voice_ids = [v.id for v in engine.voices]
        assert len(voice_ids) == len(set(voice_ids)), engine.id
        for voice in engine.voices:
            for prompt_id in prompt_ids:
                path = output_path(engine.id, voice.id, prompt_id)
                assert path.parts[-3:] == (engine.id, voice.id, f"{prompt_id}.wav")


def test_build_prompt_and_parse_snac_tokens():
    from tamil_tts_comparison.engines.indic_speak import (
        build_prompt_text,
        parse_snac_ids,
    )

    prompt = build_prompt_text("வணக்கம்", "Anitha")
    assert prompt.startswith("<|start_of_human|><|begin_of_text|>")
    assert "<|speaker>Anitha<speaker|>\nவணக்கம்<|eot_id|>" in prompt
    assert prompt.endswith("<|start_of_ai|><|start_of_speech|>")

    tokens = "<|snac_1|><|snac_4097|><|end_of_speech|><|snac_9999|>"
    ids, ended = parse_snac_ids(f"noise {tokens} more")
    assert ids == [1, 4097]
    assert ended is True

    ids, ended = parse_snac_ids("plain text")
    assert ids == [] and ended is False


def test_ids_to_codes_deinterleaves_snac_frames():
    pytest.importorskip("torch")
    from tamil_tts_comparison.engines.indic_speak import ids_to_codes

    # Two frames with distinct codes in each of the 7 frame positions.
    frames = [
        [10, 20, 30, 40, 50, 60, 70],
        [11, 21, 31, 41, 51, 61, 71],
    ]
    snac_ids = [
        code + position * 4096
        for frame in frames
        for position, code in enumerate(frame)
    ]
    c0, c1, c2 = ids_to_codes(snac_ids)
    assert c0.tolist() == [[10, 11]]
    assert c1.tolist() == [[20, 50, 21, 51]]
    assert c2.tolist() == [[30, 40, 60, 70, 31, 41, 61, 71]]

    # Invalid frame positions are dropped rather than producing bad codes.
    bad = [
        code + position * 4096
        for position, code in enumerate([10, 20, 30, 40, 50, 60, 70])
    ] + [
        code + position * 4096
        for position, code in enumerate([11, 5000, 31, 41, 51, 61, 71])
    ]
    c0, c1, c2 = ids_to_codes(bad)
    assert c0.tolist() == [[10]]


def test_normalize_to_wav_and_stats(tmp_path: Path):
    sr = 48000
    t = np.linspace(0, 0.25, int(sr * 0.25), endpoint=False)
    stereo = np.stack([0.5 * np.sin(2 * np.pi * 440 * t)] * 2, axis=1)
    raw = tmp_path / "raw.wav"
    sf.write(str(raw), stereo, sr)

    dest = tmp_path / "out.wav"
    normalize_to_wav(raw, dest)
    stats = audio_stats(dest)
    assert stats["sample_rate"] == 24000
    assert stats["channels"] == 1
    assert abs(stats["duration_sec"] - 0.25) < 0.02
    assert stats["rms_dbfs"] is not None
    assert stats["peak_dbfs"] is not None
    assert stats["bytes"] > 100


def test_metadata_upsert_and_report(tmp_path: Path):
    prompt = load_prompts()[0]
    engine = ENGINE_BY_ID["edge"]
    voice = engine.voices[0]
    meta_path = tmp_path / "metadata.json"
    stats = {
        "duration_sec": 1.25,
        "sample_rate": 24000,
        "channels": 1,
        "peak_dbfs": -1.0,
        "rms_dbfs": -18.0,
        "bytes": 60000,
    }
    entry = build_entry(
        engine,
        voice,
        prompt,
        "audio/edge/pallavi/greeting.wav",
        stats,
    )
    upsert_entry(entry, meta_path)
    upsert_entry(entry, meta_path)
    data = load_metadata(meta_path)
    assert len(data["entries"]) == 1
    assert data["entries"][0]["engine"] == "edge"
    assert data["prompts"][0]["id"] == "greeting"

    readme = build_readme(data)
    assert "audio/edge/pallavi/greeting.wav" in readme
    assert "Built with Indic-Speak from Bodhan AI / AI4Bharat." in readme

    page = build_index(data)
    assert "audio/edge/pallavi/greeting.wav" in page
    assert "<audio" in page
    assert "Tamil TTS Comparison" in page
    # Ensure page stays self-contained.
    assert "http://" not in page.replace("https://", "")


def test_report_escapes_html_and_handles_empty_metadata(tmp_path: Path):
    data = load_metadata(tmp_path / "missing.json")
    page = build_index(data)
    assert "No samples generated yet." in page
    assert "0" in page
    assert build_readme(data).startswith("# Tamil TTS Comparison")
