from __future__ import annotations

import json

import soundfile as sf

from reel_generator.sfx import SAMPLE_RATE, build_sfx_track


def test_sfx_ends_on_exact_timeline(tmp_path) -> None:
    timing = {
        "total_duration_seconds": 1.25,
        "scenes": [
            {"scene_index": 0, "start_seconds": 0.0, "beat": "hook"},
            {"scene_index": 1, "start_seconds": 0.7, "beat": "cta"},
        ],
    }
    captions = {"lines": [{"start": 0.15}, {"start": 0.8}]}
    timing_path = tmp_path / "timing.json"
    captions_path = tmp_path / "captions.json"
    output = tmp_path / "sfx.wav"
    timing_path.write_text(json.dumps(timing), encoding="utf-8")
    captions_path.write_text(json.dumps(captions), encoding="utf-8")

    build_sfx_track(timing_path, captions_path, output)
    info = sf.info(output)
    assert info.samplerate == SAMPLE_RATE
    assert info.frames == round(1.25 * SAMPLE_RATE)
