"""Exact-script English captions for YouTube, from the narration's word timings.

    python core/captions_srt.py videos/<name> [--offset SECONDS]

Reads videos/<name>/build/narration.json (written by narrate.py) and writes videos/<name>/<name>.en.srt.
Uploading the script itself beats YouTube's auto-captions: names and numbers are spelled right.
Cues break at sentence ends, or at ~7 words / 3.5 s, 2 lines of at most 42 characters.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

MAX_WORDS, MAX_DUR, MAX_LINE = 7, 3.5, 42


def stamp(t: float) -> str:
    ms = max(0, round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def tokens(phrase: dict) -> list[tuple[str, float, float]]:
    """Words with the script's own punctuation where the token counts line up."""
    words = phrase.get("words") or []
    text = re.sub(r"\[[\d.]+\]", " ", phrase.get("text", ""))
    shown = text.split()
    if len(shown) == len(words):
        return [(s, w["start"], w["end"]) for s, w in zip(shown, words)]
    return [(w["text"], w["start"], w["end"]) for w in words]


def wrap(words: list[str]) -> str:
    line = " ".join(words)
    if len(line) <= MAX_LINE:
        return line
    best = min(range(1, len(words)), key=lambda i: abs(len(" ".join(words[:i])) - len(" ".join(words[i:]))))
    return " ".join(words[:best]) + "\n" + " ".join(words[best:])


def cues(narr: dict, offset: float):
    cur: list[tuple[str, float, float]] = []
    for ph in narr["phrases"]:
        for tok in tokens(ph):
            cur.append(tok)
            end_sentence = tok[0][-1:] in ".?!"
            if end_sentence or len(cur) >= MAX_WORDS or cur[-1][2] - cur[0][1] >= MAX_DUR:
                yield cur[0][1] + offset, cur[-1][2] + offset, wrap([w for w, _, _ in cur])
                cur = []
        if cur:
            yield cur[0][1] + offset, cur[-1][2] + offset, wrap([w for w, _, _ in cur])
            cur = []


def main(argv: list[str]) -> None:
    vd = Path(argv[0])
    offset = float(argv[argv.index("--offset") + 1]) if "--offset" in argv else 0.0
    narr = json.loads((vd / "build" / "narration.json").read_text(encoding="utf-8"))
    out = []
    cs = list(cues(narr, offset))
    for i, (a, b, txt) in enumerate(cs, 1):
        end = b + 0.15
        if i < len(cs):  # never run into the next cue: overlapping cues stack on YouTube
            end = max(a + 0.2, min(end, cs[i][0] - 0.01))
        out.append(f"{i}\n{stamp(a)} --> {stamp(end)}\n{txt}\n")
    dst = vd / f"{vd.name}.en.srt"
    dst.write_text("\n".join(out), encoding="utf-8")
    print(f"wrote {dst} ({len(out)} cues)")


if __name__ == "__main__":
    main(sys.argv[1:])
