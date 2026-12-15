"""The black_hole reel's clock (PLAN.md, approved 2026-12-14). Shared by the picture
(three/src/shots/black_hole_reel.tsx reads data/black_hole_reel_tl.json), audio.py and verify.py.
120 BPM, 28 s = 14 bars, 1080x1920 @ 60 fps. Three visible states: textbook (straight light) -> bent (gravity on, no
Doppler: the Interstellar look) -> real (Doppler on). Only the end state is physically exact; the ramps are a device.
   python timeline.py      write cuts.json + the picture's copy and print the plan
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[2] / "core"))
from reel.beats import write_cuts  # noqa: E402

BPM = 120.0
BEAT = 60.0 / BPM
BAR = 4 * BEAT
FPS = 60
DUR = 28.0

# beat events: time (s), kind; every one lands on the 0.5 s grid
EVENTS = [
    (0.0, "bet"),        # frame 0: the textbook picture, "IS THIS A BLACK HOLE?"
    (2.0, "nope"),       # camera jolt, "NOT EVEN CLOSE."
    (3.0, "bend"),       # gravity switches on (bending 0 -> 1 over 3-7 s)
    (5.5, "back"),       # arrow: the BACK of the disk
    (7.0, "under"),      # arrow: its UNDERSIDE
    (8.0, "right"),      # state 2 held, push-in: "INTERSTELLAR GOT THIS RIGHT"
    (11.0, "leftout"),   # "...BUT LEFT THIS OUT" (a one-beat silence before it)
    (12.0, "dop"),       # Doppler switches on (12-15 s)
    (15.0, "real"),      # the payoff: THE REAL ONE (the drop)
    (18.0, "why"),       # coming at you / going away, 40x BRIGHTER
    (22.0, "quote"),     # Interstellar's verdict
    (25.5, "cta"),       # full story -> full video
]
TL = {k: t for t, k in EVENTS}
BEND = (3.0, 7.0)
DOP = (12.0, 15.0)
PAYOFF = TL["real"]


def events():
    return EVENTS


def main():
    data = {"dur": DUR, "fps": FPS, "bpm": BPM, "tl": TL, "bend": BEND, "dop": DOP}
    pic = HERE.parents[2] / "three/src/shots/data/black_hole_reel_tl.json"
    pic.write_text(json.dumps(data, indent=1))
    write_cuts(HERE / "cuts.json", [t for t, _ in EVENTS], "own 120 BPM grid (no trend sound)", bpm=BPM, kinds=[k for _, k in EVENTS])
    for t, k in EVENTS:
        print(f"{t:5.1f} s  {k}")
    print(f"payoff at {PAYOFF / DUR:.0%}, held {TL['why'] - PAYOFF:.1f} s before the first caveat")


if __name__ == "__main__":
    main()
