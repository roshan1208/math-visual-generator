"""Timed view of a video's opening, for the SCRIPT_CARD opening gate.

    python core/opening_check.py videos/<name> [--until 45]
    python core/opening_check.py --all            # one block per built video (for channel reviews)

Prints each sentence with the time it starts, from build/narration.json (real timings) or, before narration,
from script.json at 2.4 words/s. A person (or chat) still judges the gate; this only puts the clock next to it:
claim in the first sentence, thumbnail image at 0:00-0:03, proof underway by 0:30, promise shown by 0:40.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

VIDEOS = Path(__file__).resolve().parents[1] / "videos"


def sentences_timed(vd: Path) -> tuple[list[tuple[float, str]], str]:
    nj = vd / "build" / "narration.json"
    if nj.exists():
        out = []
        for ph in json.loads(nj.read_text(encoding="utf-8"))["phrases"]:
            words = ph.get("words") or []
            text = re.sub(r"\[[\d.]+\]", " ", ph.get("text", ""))
            shown = text.split()
            if len(shown) != len(words):
                if words:
                    out.append((words[0]["start"], " ".join(shown)))
                continue
            cur, t0 = [], None
            for s, w in zip(shown, words):
                t0 = w["start"] if t0 is None else t0
                cur.append(s)
                if s[-1:] in ".?!":
                    out.append((t0, " ".join(cur))); cur, t0 = [], None
            if cur:
                out.append((t0, " ".join(cur)))
        return out, "narration.json"
    s = json.loads((vd / "script.json").read_text(encoding="utf-8"))
    t, out = 0.0, []
    for sec in s.get("sections") or s.get("scenes") or []:
        text = sec.get("narration") or sec.get("text") or ""
        for part in re.split(r"(\[[\d.]+\])", text):
            m = re.fullmatch(r"\[([\d.]+)\]", part)
            if m:
                t += float(m.group(1)); continue
            for sent in re.split(r"(?<=[.?!])\s+", part.strip()):
                if sent:
                    out.append((t, sent)); t += len(sent.split()) / 2.4
    return out, "script.json @ 2.4 w/s (estimate)"


def show(vd: Path, until: float) -> None:
    try:
        rows, src = sentences_timed(vd)
    except (FileNotFoundError, KeyError, json.JSONDecodeError):
        return
    title = ""
    sj = vd / "script.json"
    if sj.exists():
        title = json.loads(sj.read_text(encoding="utf-8")).get("title", "")
    print(f"== {vd.name}: {title}   [{src}]")
    for t, txt in rows:
        if t > until:
            break
        print(f"  {int(t // 60)}:{t % 60:04.1f}  {txt}")
    print()


def main(argv: list[str]) -> None:
    until = float(argv[argv.index("--until") + 1]) if "--until" in argv else 45.0
    if "--all" in argv:
        for vd in sorted(p for p in VIDEOS.iterdir() if (p / "script.json").exists()):
            show(vd, until)
    else:
        show(Path(argv[0]), until)


if __name__ == "__main__":
    main(sys.argv[1:])
