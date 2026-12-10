"""Word-level timed captions.

Output contract (captions.json):
  {"style": <config.captions verbatim>,
   "words": [{"word", "start", "end", "scene_index"}, ...]}

Times are absolute seconds across the whole video. Grouping words into
on-screen lines is a rendering concern handled in assemble.py.
"""
from __future__ import annotations

import json
from pathlib import Path

from poetry_generator.script_gen import Script
from poetry_generator.voice import voice_timing_path


def generate_captions(script: Script, voice_path: Path, config: dict, run_id: str) -> Path:
    mode = config["pipeline"]["mode"]
    output_dir = config["pipeline"]["output_dir"]
    timing = json.loads(voice_timing_path(run_id, output_dir).read_text(encoding="utf-8"))

    # Poetry always uses the CANONICAL text, never transcription: whisper-base
    # renders Hindi speech in Urdu/Arabic script, and classical verses must be
    # quoted exactly anyway. Timing comes from the measured per-scene audio
    # durations, with words spread evenly inside each scene — at recitation
    # pace that stays visually in sync.
    words = _evenly_spaced_words(timing)

    captions_path = Path(output_dir) / run_id / "captions.json"
    captions_path.write_text(
        json.dumps({"style": config["captions"], "words": words}, indent=2),
        encoding="utf-8",
    )
    return captions_path


def _evenly_spaced_words(timing: dict) -> list[dict]:
    """Canonical words spread over real audio timing. When the voice step
    recorded per-line segments (edge recitation), words sync to each recited
    line's actual window — silences between misras carry no captions."""
    words = []
    for scene in timing["scenes"]:
        windows = scene.get("segments") or [
            {"text": scene["narration_text"],
             "start_seconds": scene["start_seconds"],
             "end_seconds": scene["end_seconds"]}
        ]
        for window in windows:
            tokens = window["text"].split()
            if not tokens:
                continue
            span = window["end_seconds"] - window["start_seconds"]
            # Weight each word's share of the window by its length — equal
            # steps make the highlight drift on long words ("immortality"
            # takes far longer to say than "a").
            weights = [len(t) + 2 for t in tokens]
            total_weight = sum(weights)
            cursor = window["start_seconds"]
            for token, weight in zip(tokens, weights):
                dur = span * weight / total_weight
                words.append(
                    {
                        "word": token,
                        "start": round(cursor, 3),
                        "end": round(cursor + dur, 3),
                        "scene_index": scene["scene_index"],
                    }
                )
                cursor += dur
    return words


def _scene_index_at(timing: dict, t: float) -> int:
    for scene in timing["scenes"]:
        if scene["start_seconds"] <= t < scene["end_seconds"]:
            return scene["scene_index"]
    return timing["scenes"][-1]["scene_index"]


def _transcribe_words_live(voice_path: Path, timing: dict, config: dict) -> list[dict]:
    # Lazy import: dry-run must never load (or download) the whisper model.
    from faster_whisper import WhisperModel

    model = WhisperModel("base", device="cpu", compute_type="int8")
    # Force the language — auto-detect can pick the wrong SCRIPT for the
    # same spoken language (Hindi audio transcribed as Urdu/Arabic script).
    lang = config["voice"]["language"].lower().split("-")[0]
    segments, _ = model.transcribe(str(voice_path), word_timestamps=True,
                                   language=lang)

    words = []
    for segment in segments:
        for w in segment.words or []:
            midpoint = (w.start + w.end) / 2
            words.append(
                {
                    "word": w.word.strip(),
                    "start": round(w.start, 3),
                    "end": round(w.end, 3),
                    "scene_index": _scene_index_at(timing, midpoint),
                }
            )
    return words
