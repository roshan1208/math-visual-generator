"""The paper_fold reel's clock: when each of the 42 folds lands, how tall the stack is, and the beat events.
Shared by the picture (three/src/shots/paper_fold_reel.tsx reads data/paper_fold_reel_tl.json), audio.py and verify.py.
120 BPM, 28 s = 14 bars, 1080x1920 @ 60 fps.

  0 s          frame 0: fold 1 mid-air over a dark desk, the full Moon in the window. "GUESS THE FOLD"
  0.5-2 s      folds 1-4, one per beat: real flaps, A4 -> A8 (the footprint halves, the stack doubles)
  2-4 s        folds 5-12 on 8ths: the pad becomes a 41 cm column
  4.5, 5 s     folds 13, 14: 1.64 m, just under the ceiling
  6 s          fold 15 (3.3 m): through the ceiling and the roof
  6.5-9 s      folds 16-21 over the Paris rooftops, the Eiffel Tower ahead
  10 s         fold 22 (419 m): past the Eiffel Tower (330 m)
  10.5-12 s    folds 23-25: into the cloud deck, out above it at 12 s
  12.5-14 s    folds 26-30: past the jets (13 km), space at 14 s (107 km)
  15 s         fold 32 (429 km): past the Space Station (~420 km)
  15.5-17 s    folds 33-37: Earth's curve, then the whole night side; fold 37 is taller than Earth is wide
  18-22 s      pull out to Earth and Moon; folds 38-41 one per bar: 7%, 14%, 29%, 57% of the way
  24 s         fold 42 passes the Moon: 0.1 mm x 2^42 = 439,805 km (the Moon is 384,400 km away)
  24-26.5 s    payoff, then "-> full video"
  26.5-28 s    the camera dives into the top sheet; the counter rolls 42 -> 1; the paper is frame 0's sheet

The stack's height between folds is a pure function of time (each step eases from H(n-1) to H(n)).
   python timeline.py      write cuts.json + the picture's copy and print the plan
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parents[2]                       # Math_visual_generator/
SHOT_DATA = ROOT / "three/src/shots/data/paper_fold_reel_tl.json"

DUR, FPS, BPM = 28.0, 60, 120.0
BEAT, BAR = 60 / BPM, 240 / BPM
T0 = 1e-4                                    # sheet thickness (m): 80 gsm copy paper, as in the long video
MOON = 384_400e3                             # mean Earth-Moon distance, centre to centre (m)
R_EARTH, R_MOON = 6_371e3, 1_737.4e3

# fold n lands at FOLD_T[n-1]: one per beat, 8ths, holds before the landmark folds, then one per bar to the Moon
FOLD_T = ([0.5, 1.0, 1.5, 2.0]
          + [2.25, 2.5, 2.75, 3.0, 3.25, 3.5, 3.75, 4.0]
          + [4.5, 5.0, 6.0]
          + [6.5, 7.0, 7.5, 8.0, 8.5, 9.0, 10.0]
          + [10.5, 11.0, 12.0]
          + [12.5, 13.0, 13.25, 13.5, 14.0]
          + [14.5, 15.0, 15.5, 15.75, 16.0, 16.5, 17.0]
          + [18.0, 19.0, 20.0, 22.0, 24.0])
N_FLAP = 4                                   # folds 1-4 are real flaps (A4 -> A8); later folds extrude the column
GROUND = 18.75                               # the desk top is on a sixth floor: 18.75 m above the street
CLOUD_TOP = 2_800.0
# landmark folds: the top crosses the landmark exactly on the beat (heights above the desk, m)
CROSS = {15: 2.25, 22: 330.0 - GROUND, 25: CLOUD_TOP, 30: 100e3, 32: 420e3, 42: MOON - R_MOON - R_EARTH}

# the story's landmarks (heights above the desk, m) and the fold that first passes each one
LANDMARKS = {
    "ceiling": (2.25, 15), "eiffel": (330.0, 22), "jets": (11_000.0, 27), "space": (100e3, 30),
    "iss": (420e3, 32), "earth_width": (2 * R_EARTH, 37),
}

TL = {
    "dur": DUR,
    "hook": [DUR - 0.45, 2.9],               # GUESS THE FOLD: spans the seam, so it is in frame 0
    "moon_tag": [0.7, 3.6],                  # the target: MOON 384,400 km, pinned to the window Moon
    "crash": 6.0, "eiffel": 10.0, "cloud_in": 11.0, "cloud_out": 12.0, "jet": 13.0, "space": 14.0, "iss": 15.0,
    "earth_w": 17.0, "pull": [17.08, 18.0], "suspense": [22.35, 23.8], "moon": 24.0,
    "payoff": [24.15, 26.45], "cta": [25.15, 26.6], "dive": [26.45, 27.62], "roll": [26.75, 27.8], "emerge": [27.5, DUR],
}


def H(n: int) -> float:
    """Stack height after n folds (m)."""
    return T0 * 2 ** n


def step_window(n: int) -> tuple[float, float]:
    """[start, end] of fold n's motion. Flaps take most of a beat; extrusions are short, so they read as a snap.
    Fold 42's end is set so the top crosses the Moon's distance exactly on its beat (TL['moon'])."""
    t = FOLD_T[n - 1]
    if n == 1:
        return -0.32, t                       # fold 1 is already mid-air on frame 0
    if n <= N_FLAP:
        return t - 0.40, t
    gap = t - FOLD_T[n - 2]
    d = 0.22 if n in CROSS else min(0.22, max(0.11, 0.62 * gap))
    if n in CROSS:
        s = cross_fraction(n)
        return t - s * d, t + (1 - s) * d
    return t - d, t


def ease(s: float) -> float:
    """Height easing inside a fold step (the picture uses the same curve: ezH in paper_fold_reel.tsx)."""
    s = min(1.0, max(0.0, s))
    return s * s * (3 - 2 * s)


def cross_fraction(n: int) -> float:
    """Time fraction of fold n's step at which the top crosses its landmark (CROSS[n], height above the desk)."""
    target = CROSS[n]
    assert H(n - 1) < target < H(n), n
    lo, hi = 0.0, 1.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if H(n - 1) + (H(n) - H(n - 1)) * ease(mid) < target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def height(t: float) -> float:
    """Stack height (m) at video time t (folds are counted from 0 at the seam)."""
    t = t % DUR
    if t >= TL["dive"][0]:
        return H(42)
    for n in range(1, 43):
        a, b = step_window(n)
        if t < a:
            return H(n - 1)
        if t < b:
            return H(n - 1) + (H(n) - H(n - 1)) * ease((t - a) / (b - a))
    return H(42)


def events():
    """Every sound the picture is cut to: (time, kind, fold)."""
    special = {15: "crash", 22: "eiffel", 25: "cloud", 30: "space", 32: "iss", 38: "pull"}
    ev = [(0.0, "loop", 1)]
    for n, t in enumerate(FOLD_T, 1):
        ev.append((t, "moon" if n == 42 else special.get(n, "flap" if n <= N_FLAP else "fold"), n))
    ev.append((TL["dive"][0], "dive", 42))
    return sorted((round(t, 4), k, n) for t, k, n in ev)


def tl_json():
    return {
        **TL, "bpm": BPM, "t0": T0, "ground": GROUND, "cloud_top": CLOUD_TOP, "cross": {str(k): v for k, v in CROSS.items()}, "moon_dist": MOON, "r_earth": R_EARTH, "r_moon": R_MOON, "n_flap": N_FLAP,
        "folds": [{"n": n, "t": FOLD_T[n - 1], "a": round(step_window(n)[0], 5), "b": round(step_window(n)[1], 5)}
                  for n in range(1, 43)],
        "landmarks": {k: {"h": h, "fold": f} for k, (h, f) in LANDMARKS.items()},
    }


def write():
    sys.path.insert(0, str(ROOT / "core"))
    from reel.beats import write_cuts
    ev = events()
    write_cuts(HERE / "cuts.json", [t for t, _, _ in ev], "own 120 BPM grid (no trend sound measured)", bpm=BPM,
               kinds=[k for _, k, _ in ev], folds=[n for _, _, n in ev])
    SHOT_DATA.write_text(json.dumps(tl_json(), indent=1), encoding="utf-8")


if __name__ == "__main__":
    write()
    for n in range(1, 43):
        a, b = step_window(n)
        print(f"fold {n:2d}  {a:6.3f} -> {b:6.3f}  H = {H(n):.4g} m")
    print("events:", len(events()), " crossings:", {n: round(cross_fraction(n), 3) for n in CROSS})
