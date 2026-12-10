"""Authoritative-text caption alignment and phrase-aware line planning.

The narration text is known, so ASR is used only to estimate timestamps. A
sequence aligner maps those observations back onto the original script tokens;
caption wording can therefore never be silently changed by transcription.
"""
from __future__ import annotations

import json
import math
import re
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any

from reel_generator.script_gen import Script
from reel_generator.voice import voice_timing_path


def generate_captions(script: Script, voice_path: Path, config: dict, run_id: str) -> Path:
    mode = config["pipeline"]["mode"]
    output_dir = config["pipeline"]["output_dir"]
    timing = json.loads(voice_timing_path(run_id, output_dir).read_text(encoding="utf-8"))

    if mode == "dry-run" or config["captions"].get("alignment_provider") == "none":
        words = _evenly_spaced_words(timing)
        alignment = {"provider": "deterministic-even-spacing", "confidence": None}
    else:
        try:
            observed = _transcribe_observed_words(voice_path, timing, config)
            words, confidence = _force_align_known_text(timing, observed)
            alignment = {
                "provider": "faster-whisper + authoritative-text alignment",
                "confidence": round(confidence, 4),
                "observed_word_count": len(observed),
                "authoritative_word_count": len(words),
            }
        except Exception as exc:
            print(
                f"  warning: word alignment unavailable ({exc}); using deterministic "
                "scene timing while preserving the script text"
            )
            words = _evenly_spaced_words(timing)
            alignment = {"provider": "deterministic-fallback", "confidence": None, "error": str(exc)}

    frame_width = int(config["video"]["resolution"][0])
    lines = build_caption_lines(words, config, frame_width)
    captions_path = Path(output_dir) / run_id / "captions.json"
    captions_path.write_text(
        json.dumps(
            {
                "style": config["captions"],
                "alignment": alignment,
                "words": words,
                "lines": lines,
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    return captions_path


def _evenly_spaced_words(timing: dict) -> list[dict]:
    words: list[dict] = []
    global_index = 0
    for scene in timing["scenes"]:
        tokens = scene["narration_text"].split()
        if not tokens:
            continue
        speech_start = float(scene["start_seconds"])
        speech_end = float(scene.get("speech_end_seconds", scene["end_seconds"]))
        step = max((speech_end - speech_start) / len(tokens), 0.03)
        for index, token in enumerate(tokens):
            start = speech_start + index * step
            end = min(speech_end, speech_start + (index + 1) * step)
            words.append(
                {
                    "index": global_index,
                    "word": token,
                    "start": round(start, 3),
                    "end": round(max(end, start + 0.03), 3),
                    "scene_index": int(scene["scene_index"]),
                    "alignment": "estimated",
                }
            )
            global_index += 1
    return words


def _transcribe_observed_words(voice_path: Path, timing: dict, config: dict) -> list[dict]:
    from faster_whisper import WhisperModel

    model_name = str(config["captions"].get("whisper_model", "base"))
    model = WhisperModel(model_name, device="cpu", compute_type="int8")
    language = str(config["captions"].get("language") or config["voice"]["language"])
    language = language.lower().split("-")[0]
    segments, _ = model.transcribe(
        str(voice_path),
        word_timestamps=True,
        language=language,
        vad_filter=False,
        beam_size=5,
    )
    observed: list[dict] = []
    for segment in segments:
        for word in segment.words or []:
            token = word.word.strip()
            if not token:
                continue
            midpoint = (float(word.start) + float(word.end)) / 2
            observed.append(
                {
                    "word": token,
                    "normalised": _normalise_token(token),
                    "start": float(word.start),
                    "end": float(word.end),
                    "probability": float(getattr(word, "probability", 0.0) or 0.0),
                    "scene_index": _scene_index_at(timing, midpoint),
                }
            )
    if not observed:
        raise RuntimeError("speech recognizer returned no words")
    return observed


def _force_align_known_text(timing: dict, observed: list[dict]) -> tuple[list[dict], float]:
    output: list[dict] = []
    matched_total = 0
    expected_total = 0
    global_index = 0
    for scene in timing["scenes"]:
        scene_index = int(scene["scene_index"])
        expected = scene["narration_text"].split()
        seen = [item for item in observed if item["scene_index"] == scene_index]
        aligned, matched = _align_scene(expected, seen, scene)
        for item in aligned:
            item["index"] = global_index
            item["scene_index"] = scene_index
            output.append(item)
            global_index += 1
        matched_total += matched
        expected_total += len(expected)
    confidence = matched_total / max(expected_total, 1)
    return output, confidence


def _align_scene(expected: list[str], observed: list[dict], scene: dict) -> tuple[list[dict], int]:
    if not expected:
        return [], 0
    if not observed:
        pseudo_timing = {"scenes": [scene]}
        return _evenly_spaced_words(pseudo_timing), 0

    expected_norm = [_normalise_token(token) for token in expected]
    observed_norm = [item["normalised"] for item in observed]
    mapping = _minimum_edit_mapping(expected_norm, observed_norm)
    matched = sum(index is not None for index in mapping)

    speech_start = float(scene["start_seconds"])
    speech_end = float(scene.get("speech_end_seconds", scene["end_seconds"]))
    starts: list[float | None] = [None] * len(expected)
    ends: list[float | None] = [None] * len(expected)
    for expected_index, observed_index in enumerate(mapping):
        if observed_index is not None:
            starts[expected_index] = max(speech_start, float(observed[observed_index]["start"]))
            ends[expected_index] = min(speech_end, float(observed[observed_index]["end"]))

    _interpolate_missing_times(starts, ends, speech_start, speech_end)
    aligned: list[dict] = []
    previous_end = speech_start
    for index, token in enumerate(expected):
        start = max(float(starts[index]), previous_end - 0.012)
        end = max(float(ends[index]), start + 0.03)
        end = min(end, speech_end)
        if end <= start:
            end = min(speech_end, start + 0.03)
        aligned.append(
            {
                "word": token,
                "start": round(start, 3),
                "end": round(end, 3),
                "alignment": "observed" if mapping[index] is not None else "interpolated",
            }
        )
        previous_end = end
    return aligned, matched


def _minimum_edit_mapping(expected: list[str], observed: list[str]) -> list[int | None]:
    n, m = len(expected), len(observed)
    dp = [[0.0] * (m + 1) for _ in range(n + 1)]
    back: list[list[str | None]] = [[None] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        dp[i][0] = float(i)
        back[i][0] = "delete"
    for j in range(1, m + 1):
        dp[0][j] = float(j)
        back[0][j] = "insert"
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            similarity = _token_similarity(expected[i - 1], observed[j - 1])
            substitute_cost = 1.0 - similarity
            options = (
                (dp[i - 1][j] + 1.0, "delete"),
                (dp[i][j - 1] + 1.0, "insert"),
                (dp[i - 1][j - 1] + substitute_cost, "match"),
            )
            dp[i][j], back[i][j] = min(options, key=lambda item: item[0])

    mapping: list[int | None] = [None] * n
    i, j = n, m
    while i > 0 or j > 0:
        operation = back[i][j]
        if operation == "match":
            similarity = _token_similarity(expected[i - 1], observed[j - 1])
            if similarity >= 0.55:
                mapping[i - 1] = j - 1
            i -= 1
            j -= 1
        elif operation == "delete":
            i -= 1
        elif operation == "insert":
            j -= 1
        else:
            break
    return mapping


def _interpolate_missing_times(
    starts: list[float | None],
    ends: list[float | None],
    speech_start: float,
    speech_end: float,
) -> None:
    count = len(starts)
    index = 0
    while index < count:
        if starts[index] is not None:
            index += 1
            continue
        block_start = index
        while index < count and starts[index] is None:
            index += 1
        block_end = index
        left = float(ends[block_start - 1]) if block_start > 0 and ends[block_start - 1] is not None else speech_start
        right = float(starts[block_end]) if block_end < count and starts[block_end] is not None else speech_end
        span = max(right - left, 0.03 * (block_end - block_start))
        step = span / max(1, block_end - block_start)
        for offset, target in enumerate(range(block_start, block_end)):
            starts[target] = left + offset * step
            ends[target] = min(right, left + (offset + 1) * step)


def build_caption_lines(words: list[dict], config: dict, frame_width: int) -> list[dict]:
    """Group by phrase and actual pixel width; no line crosses a scene."""
    settings = config["captions"]
    maximum_words = int(settings.get("max_words_per_line", 5))
    base_size = int(settings.get("font_size", 84))
    minimum_size = int(settings.get("min_font_size", 62))
    active_scale = float(settings.get("active_word_scale", 1.18))
    maximum_width = int(frame_width * float(settings.get("max_width_fraction", 0.88)))

    groups: list[list[dict]] = []
    current: list[dict] = []
    for word in words:
        scene_changed = current and word["scene_index"] != current[-1]["scene_index"]
        if scene_changed:
            groups.append(current)
            current = []
        candidate = [*current, word]
        candidate_tokens = [_display_token(item["word"]) for item in candidate]
        fits = _line_fits(
            candidate_tokens,
            config,
            base_size,
            active_scale,
            maximum_width,
        )
        if current and (len(candidate) > maximum_words or not fits):
            groups.append(current)
            current = [word]
        else:
            current = candidate
        if _strong_break(word["word"]) or (_soft_break(word["word"]) and len(current) >= 3):
            groups.append(current)
            current = []
    if current:
        groups.append(current)

    lines: list[dict] = []
    for line_index, group in enumerate(groups):
        tokens = [_display_token(item["word"]) for item in group]
        font_size = _fit_font_size(
            tokens,
            config,
            base_size,
            minimum_size,
            active_scale,
            maximum_width,
        )
        lines.append(
            {
                "line_index": line_index,
                "scene_index": group[0]["scene_index"],
                "word_indices": [item["index"] for item in group],
                "start": group[0]["start"],
                "end": group[-1]["end"],
                "font_size": font_size,
                "active_font_size": max(font_size, int(round(font_size * active_scale))),
                "text": " ".join(tokens),
            }
        )
    return lines


def _line_fits(
    tokens: list[str],
    config: dict,
    font_size: int,
    active_scale: float,
    maximum_width: int,
) -> bool:
    return _measure_line(tokens, config, font_size, active_scale) <= maximum_width


def _fit_font_size(
    tokens: list[str],
    config: dict,
    base_size: int,
    minimum_size: int,
    active_scale: float,
    maximum_width: int,
) -> int:
    for size in range(base_size, minimum_size - 1, -2):
        if _measure_line(tokens, config, size, active_scale) <= maximum_width:
            return size
    return minimum_size


def _measure_line(tokens: list[str], config: dict, font_size: int, active_scale: float) -> int:
    from PIL import Image, ImageDraw

    draw = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    active_font = _load_font(config, max(font_size, int(round(font_size * active_scale))))
    gap = max(12, int(font_size * 0.28))
    widths = [draw.textlength(token, font=active_font) for token in tokens]
    return int(math.ceil(sum(widths) + gap * max(0, len(tokens) - 1)))


def load_font(config: dict, size: int):
    return _load_font(config, size)


def _load_font(config: dict, size: int):
    from PIL import ImageFont

    candidates = [
        Path(str(config["captions"].get("font_path", ""))),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
        Path("C:/Windows/Fonts/arialbd.ttf"),
        Path("/System/Library/Fonts/Supplemental/Arial Bold.ttf"),
    ]
    for path in candidates:
        if str(path) and path.is_file():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default(size=size)


def _scene_index_at(timing: dict, timestamp: float) -> int:
    for scene in timing["scenes"]:
        if float(scene["start_seconds"]) <= timestamp < float(scene["end_seconds"]):
            return int(scene["scene_index"])
    return int(timing["scenes"][-1]["scene_index"])


def _normalise_token(value: str) -> str:
    token = re.sub(r"[^a-z0-9']", "", value.lower())
    return token.replace("'", "")


def _token_similarity(left: str, right: str) -> float:
    if left == right:
        return 1.0
    if not left or not right:
        return 0.0
    if left in right or right in left:
        return 0.82
    return SequenceMatcher(None, left, right).ratio()


def _display_token(word: str) -> str:
    token = word.strip().upper()
    while token and token[-1] in ".,;:":
        token = token[:-1]
    return token or word.strip().upper()


def _strong_break(word: str) -> bool:
    return bool(re.search(r"[.!?][\"']?$", word))


def _soft_break(word: str) -> bool:
    return bool(re.search(r"[,;:][\"']?$", word))
