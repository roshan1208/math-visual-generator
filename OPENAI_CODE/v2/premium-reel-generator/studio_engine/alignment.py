from __future__ import annotations

import importlib.util
import re
from dataclasses import dataclass
from pathlib import Path

from .models import StoryBlueprint


@dataclass(slots=True)
class WordTiming:
    word: str
    start: float
    end: float
    narration_id: str
    emphasis: bool = False


def _tokens(text: str) -> list[str]:
    return re.findall(r"\S+", text)


def _normalized(word: str) -> str:
    return re.sub(r"[^a-z0-9']", "", word.lower())


def proportional_alignment(story: StoryBlueprint) -> list[WordTiming]:
    timings: list[WordTiming] = []
    for beat in story.narration:
        start = float(beat.start or 0)
        end = float(beat.end or start + 1)
        words = _tokens(beat.text)
        if not words:
            continue
        # Character weighting gives long words more time; punctuation creates a natural hold.
        weights = []
        for word in words:
            base = max(1.0, len(_normalized(word)) ** 0.72)
            if word.endswith((".", "!", "?")):
                base += 1.25
            elif word.endswith((",", ";", ":", "—", "-")):
                base += 0.65
            weights.append(base)
        total = sum(weights)
        cursor = start
        emphasis_norm = " ".join(beat.emphasis).lower()
        for word, weight in zip(words, weights):
            duration = (end - start) * weight / total
            word_end = min(end, cursor + duration)
            timings.append(WordTiming(
                word=word,
                start=cursor,
                end=word_end,
                narration_id=beat.id,
                emphasis=_normalized(word) in re.findall(r"[a-z0-9']+", emphasis_norm),
            ))
            cursor = word_end
        timings[-1].end = end
    return timings


def _sequence_map(authoritative: list[str], heard: list[tuple[str, float, float]]) -> list[tuple[float, float] | None]:
    # Dynamic-programming sequence alignment; output never changes authoritative text.
    a = [_normalized(w) for w in authoritative]
    b = [_normalized(w[0]) for w in heard]
    n, m = len(a), len(b)
    cost = [[0] * (m + 1) for _ in range(n + 1)]
    back = [[""] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        cost[i][0], back[i][0] = i, "up"
    for j in range(1, m + 1):
        cost[0][j], back[0][j] = j, "left"
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            substitution = 0 if a[i-1] == b[j-1] else 1
            choices = [(cost[i-1][j] + 1, "up"), (cost[i][j-1] + 1, "left"), (cost[i-1][j-1] + substitution, "diag")]
            cost[i][j], back[i][j] = min(choices, key=lambda x: x[0])
    mapping: list[tuple[float, float] | None] = [None] * n
    i, j = n, m
    while i or j:
        move = back[i][j]
        if move == "diag":
            if i and j and (a[i-1] == b[j-1] or cost[i][j] == cost[i-1][j-1] + 1):
                mapping[i-1] = (heard[j-1][1], heard[j-1][2])
            i -= 1; j -= 1
        elif move == "up":
            i -= 1
        else:
            j -= 1
    return mapping


def whisper_alignment(story: StoryBlueprint, audio: Path, model_size: str = "small.en") -> list[WordTiming] | None:
    if importlib.util.find_spec("faster_whisper") is None:
        return None
    try:
        from faster_whisper import WhisperModel  # type: ignore
        model = WhisperModel(model_size, device="auto", compute_type="int8")
        segments, _ = model.transcribe(str(audio), word_timestamps=True, vad_filter=True)
        heard=[]
        for segment in segments:
            for word in segment.words or []:
                if word.start is not None and word.end is not None:
                    heard.append((word.word.strip(), float(word.start), float(word.end)))
    except Exception:
        return None
    authoritative=[]
    meta=[]
    for beat in story.narration:
        for word in _tokens(beat.text):
            authoritative.append(word)
            meta.append((beat.id, beat.emphasis))
    if not heard or not authoritative:
        return None
    mapping=_sequence_map(authoritative,heard)
    fallback=proportional_alignment(story)
    output=[]
    for idx,word in enumerate(authoritative):
        mapped=mapping[idx]
        start,end=(mapped if mapped else (fallback[idx].start,fallback[idx].end))
        beat_id,emphasis=meta[idx]
        output.append(WordTiming(word,start,end,beat_id,_normalized(word) in re.findall(r"[a-z0-9']+"," ".join(emphasis).lower())))
    # Enforce monotonic timing after ASR substitutions/deletions.
    for idx in range(1,len(output)):
        if output[idx].start < output[idx-1].end:
            output[idx].start=output[idx-1].end
        if output[idx].end <= output[idx].start:
            output[idx].end=output[idx].start+0.06
    return output


def align_words(story: StoryBlueprint, audio: Path, use_whisper: bool = True) -> list[WordTiming]:
    if use_whisper:
        result=whisper_alignment(story,audio)
        if result:
            return result
    return proportional_alignment(story)
