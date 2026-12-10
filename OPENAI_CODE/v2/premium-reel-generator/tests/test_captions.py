from __future__ import annotations

from reel_generator.captions import _force_align_known_text, build_caption_lines


def test_alignment_preserves_authoritative_script_words() -> None:
    timing = {
        "scenes": [
            {
                "scene_index": 0,
                "narration_text": "The model predicts the next word.",
                "start_seconds": 0.0,
                "speech_end_seconds": 3.0,
                "end_seconds": 3.2,
            }
        ]
    }
    observed = [
        {"word": "A", "normalised": "a", "start": 0.0, "end": 0.3, "scene_index": 0},
        {"word": "model", "normalised": "model", "start": 0.35, "end": 0.8, "scene_index": 0},
        {"word": "predicts", "normalised": "predicts", "start": 0.85, "end": 1.3, "scene_index": 0},
        {"word": "next", "normalised": "next", "start": 1.5, "end": 1.9, "scene_index": 0},
        {"word": "words", "normalised": "words", "start": 2.0, "end": 2.5, "scene_index": 0},
    ]
    aligned, confidence = _force_align_known_text(timing, observed)
    assert [item["word"] for item in aligned] == timing["scenes"][0]["narration_text"].split()
    assert 0 < confidence < 1
    assert all(item["end"] > item["start"] for item in aligned)


def test_caption_lines_never_cross_scene_and_respect_minimum(config) -> None:
    words = [
        {"index": 0, "word": "First", "start": 0.0, "end": 0.3, "scene_index": 0},
        {"index": 1, "word": "scene.", "start": 0.3, "end": 0.7, "scene_index": 0},
        {"index": 2, "word": "Second", "start": 0.8, "end": 1.2, "scene_index": 1},
        {"index": 3, "word": "scene", "start": 1.2, "end": 1.5, "scene_index": 1},
        {"index": 4, "word": "continues.", "start": 1.5, "end": 2.0, "scene_index": 1},
    ]
    config["video"]["resolution"] = [540, 960]
    config["captions"]["font_size"] = 42
    config["captions"]["min_font_size"] = 30
    lines = build_caption_lines(words, config, 540)
    scene_by_index = {item["index"]: item["scene_index"] for item in words}
    assert lines
    for line in lines:
        assert {scene_by_index[index] for index in line["word_indices"]} == {line["scene_index"]}
        assert line["font_size"] >= 30
