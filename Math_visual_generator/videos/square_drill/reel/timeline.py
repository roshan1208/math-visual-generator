"""The square_drill reel's clock (v2, satisfaction first): the drill head, the oak plank it feeds, the bit's spin, the
camera and the text, on a 120 BPM grid. Shared by the picture (three/src/shots/square_drill_reel.tsx reads
data/square_drill_reel_tl.json), audio.py and verify.py. 24 s = 12 bars, 1080x1920 @ 60 fps.

A drill head (round steel housing, the square guide hidden inside it) bores square holes in a pale oak plank. The plank
feeds left one hole-spacing per bore, like a press. Each bore: lift, the plank slides, the bit drops, it bores.
  0.0        frame 0: the bit rising out of a fresh square hole; the bet "Square holes. / Fake or real?"
  0.5        first contact; a bore on every bar to 8 s, then double time (8, 9, 10), the riser
  11.5       the last bit-drop; 12.0 the drop: X-RAY. Wood and steel turn to glass, the spin slows right down, the
             camera cranes to top-down; inside: a triangle rolling in the square guide ("a triangle", 13.0)
  13.5-18.0  the triangle's outline leaves a trail; one 120-degree step = 4.5 s fills the square, corners left round
  18.0       PAYOFF: the square completes, flashes and snaps in (the biggest hit); "A triangle cuts the square."
  18.75      still in glass, the bit lifts out; 19.25-19.75 the plank feeds the fresh hole (its glowing square riding with
             it) out from under the head and the camera follows it; 19.375 glass turns back to wood, the spin climbs back
  20.0       LANDING: a real square hole in oak, seen from above, held to the end; "Real." on the hit
  21.5       "Full story -> full video" (quiet); 23.0 a last soft knock; 24.0 hard cut back to frame 0 (the bet again)
   python timeline.py      write cuts.json + the picture's copy and print the plan
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.interpolate import CubicHermiteSpline

HERE = Path(__file__).parent
ROOT = HERE.parents[2]                       # Math_visual_generator/
SHOT_DATA = ROOT / "three/src/shots/data/square_drill_reel_tl.json"

DUR, FPS, BPM = 24.0, 60, 120.0
BEAT, BAR = 60 / BPM, 240 / BPM
TAU = 2 * math.pi
S = 1.7                                      # hole spacing along the plank (the bit's width W = 1)
D = 0.40                                     # hole depth
H = 0.34                                     # the bit's tip height when raised
XRAY = (12.0, 19.375)                        # glass in / glass out (wood again by 19.975)
DROP = 12.0
PAINT = (13.5, 18.0)                         # the outline trail: one 120-degree step, ends on the payoff
PAYOFF = 18.0                                # the square completes (the biggest hit)
E_X = 18.75                                  # the x-ray bore ends: the bit lifts out (still glass)
FEED = (19.25, 19.75)                        # the last feed: the fresh hole slides out from under the head
LAND = 20.0                                  # the wood is solid again: "Real.", held to the end
FINAL = 23.0                                 # a last soft knock
FAST_W = -(TAU / 3) / (BEAT / 2)             # 120 degrees per 8th, clockwise seen from above
SLOW_W = -(TAU / 3) / (PAINT[1] - PAINT[0])  # in the x-ray: 120 degrees in 4.5 s, so the fill ends on the payoff


def cycle(c, kind):
    """(slide start, slide end, contact, bore end) of one bore. 'n': a 2 s bore, 'f': a 1 s bore, 'x': the x-ray bore."""
    if kind == "n":
        return c + 0.125, c + 0.375, c + 0.5, c + 1.625
    if kind == "f":
        return c, c + 0.25, c + 0.375, c + 0.75
    return c, c + 0.25, c + 0.5, E_X


CYCLES = [cycle(0, "n"), cycle(2, "n"), cycle(4, "n"), cycle(6, "n"), cycle(8, "f"), cycle(9, "f"), cycle(10, "f"),
          cycle(11, "x")]
PRE = tuple(v - 2 for v in cycle(0, "n")[:3]) + (-0.375,)   # the bore just before frame 0 (it ends 0.375 s before it)
SLIDES = [(a, b) for a, b, k, e in CYCLES] + [FEED]
N_SLIDES = len(SLIDES)
PERIOD = N_SLIDES * S                        # how far the plank feeds in the reel (the loop is a hard cut)

TEXT = {
    "open": [0.0, 3.6],                      # frame 0: "Square holes." / "Fake or real?" (the bet), full from frame 0
    "tri": [13.0, 17.8], "caption": [PAYOFF, DUR], "real": [LAND, DUR], "full": [21.5, DUR],
}
WORDS = {"open1": ["Square", "holes."], "open2": ["Fake", "or", "real?"], "caption": ["A", "triangle", "cuts", "the", "square."],
         "real": ["Real."], "full": ["Full", "story", "→", "full", "video"]}
WORD_GAP = BEAT / 4                          # type-on: one word per 16th


def smoother(x):
    x = min(1.0, max(0.0, x))
    return x * x * x * (x * (x * 6 - 15) + 10)


def _cycles_wrapped():
    """The cycles with the bore before frame 0 (its lift is under way at frame 0) and the next loop's first one."""
    return [PRE] + CYCLES + [tuple(v + DUR for v in CYCLES[0])]


def bit_y(t):
    """Height of the bit's tip (plank top = 0)."""
    cs = _cycles_wrapped()
    for (a0, b0, k0, e0), (a1, b1, k1, e1) in zip(cs, cs[1:]):
        if e0 <= t < a1:                                       # lifting, then hovering
            u = (t - e0) / min(0.5, a1 - e0)
            return -D + (H + D) * smoother(u) + 0.012 * math.sin(TAU * (t - e0) / 1.3) * smoother((t - e0 - 0.5) / 0.5)
        if a1 <= t < b1:
            return H
        if b1 <= t < k1:                                       # the drop: accelerating into the wood
            u = (t - b1) / (k1 - b1)
            return H * (1 - u * u)
        if k1 <= t < e1:                                       # boring
            u = (t - k1) / (e1 - k1)
            if e1 - k1 < 3:
                return -D * (1 - (1 - u) ** 1.6)
            # the x-ray bore: a quick bite before the drop, then slow motion to full depth (reached at 17.0)
            return -D * (0.4 * smoother((t - k1) / 0.45) + 0.6 * smoother((t - DROP - 0.4) / 4.6))
    raise ValueError(t)


def scroll(t):
    """(s, local, current-hole depth). s: how far the plank has fed (0 at frame 0, PERIOD after the last feed); local: the
    plank's offset inside the current feed step (0..S); the hole at x = -local is the one bored last (or now)."""
    done, local = 0, 0.0
    for a, b in SLIDES:
        if t >= b:
            done += 1
        elif t >= a:
            local = S * smoother((t - a) / (b - a))
    y = bit_y(t)
    cur = D
    for a, b, k, e in CYCLES:
        if b <= t < k:
            cur = 0.0
        elif k <= t < e:
            cur = min(D, max(0.0, -y))
    return done * S + local, local, cur


# ---- spin: theta(t) = integral of omega. Slow motion is steady from 12.5 to 18.5, so the paint step is exactly 120 deg ----
def omega(t):
    a = smoother((t - DROP) / 0.5) - smoother((t - XRAY[1]) / 1.0)
    return FAST_W + (SLOW_W - FAST_W) * a


_tt = np.arange(0, DUR * FPS * 8 + 1) / (FPS * 8)
_om = np.array([omega(t) for t in _tt])
_th = np.concatenate([[0], np.cumsum((_om[1:] + _om[:-1]) / 2 * np.diff(_tt))])


def theta(t):
    return float(np.interp(t, _tt, _th))


# ---- camera: Hermite knots (t, value, slope). (az, el in degrees; dist; look-at x and height.) Bench pose with small
# push-ins on bars 2 and 4 -> crane to top-down for the x-ray -> a punch-in on the payoff -> follow the fresh hole as the
# plank feeds it out, tilting a little so its walls show -> a slow push-in to the end. The loop is a hard cut.
HOLD_X = -S + 0.15                           # the fresh hole a little left of centre, the steel housing at the right edge
CAM = {
    "el": [(0, 40, 0), (11.6, 41, 0), (13.4, 86, 0), (19.15, 86, 0), (20.3, 70, 0), (DUR, 67, -0.8)],
    "az": [(0, 74, 0.25), (4, 75, 0.2), (8, 76, 0.2), (11.6, 77, 0), (13.4, 90, 0), (DUR, 90, 0)],
    "dist": [(0, 11.2, -0.03), (3.6, 11.1, 0), (4.4, 10.7, 0), (7.6, 10.6, 0), (8.4, 10.2, 0), (11.6, 10.1, 0), (13.4, 6.4, 0),
             (17.9, 6.1, -0.07), (18.3, 5.75, 0), (19.15, 5.85, 0), (20.3, 6.2, 0), (DUR, 5.7, -0.15)],
    "ly": [(0, 0.45, 0), (11.6, 0.45, 0), (13.4, 0.95, 0), (19.15, 0.95, 0), (20.3, 0.0, 0), (DUR, -0.05, 0)],
    "lx": [(0, -0.55, 0), (11.6, -0.5, 0), (13.4, 0.0, 0), (19.2, 0.0, 0), (20.0, HOLD_X, 0), (DUR, HOLD_X, 0)],
}
FOV = 30.0
_cam = {k: CubicHermiteSpline([p[0] for p in v], [p[1] for p in v], [p[2] for p in v]) for k, v in CAM.items()}


def cam(t):
    t = t % DUR
    return {k: float(f(t)) for k, f in _cam.items()}


def glass(t):
    """0 = wood and steel, 1 = glass (x-ray)."""
    return smoother((t - XRAY[0]) / 0.35) - smoother((t - XRAY[1]) / 0.6)


def events():
    """Every sound the picture is cut to: (time, kind)."""
    ev = [(0.0, "open")]
    for a, b, k, e in CYCLES:
        ev += [(b, "slide"), (k, "bore")]
    ev += [(FEED[1], "slide"), (DROP, "xray"), (PAINT[0], "paint"), (PAYOFF, "payoff"), (XRAY[1], "unglass"), (LAND, "land"),
           (TEXT["full"][0], "text"), (FINAL, "final")]
    return sorted((round(t, 4), k) for t, k in ev)


def tl_json():
    frames = np.arange(int(DUR * FPS)) / FPS
    sc = [scroll(t) for t in frames]
    cams = [cam(t) for t in frames]
    return {"dur": DUR, "fps": FPS, "bpm": BPM, "S": S, "D": D, "H": H, "period": PERIOD, "xray": XRAY, "drop": DROP,
            "paint": PAINT, "payoff": PAYOFF, "land": LAND, "done_payoff": sum(b <= PAYOFF for a, b in SLIDES), "fov": FOV, "text": TEXT, "words": WORDS, "word_gap": WORD_GAP,
            "contacts": [PRE[2]] + [c[2] for c in CYCLES], "bore_ends": [PRE[3]] + [c[3] for c in CYCLES], "dur_x": XRAY[1] - XRAY[0],
            "y": [round(bit_y(t), 5) for t in frames], "s": [round(v[0], 5) for v in sc], "local": [round(v[1], 5) for v in sc],
            "cur": [round(v[2], 5) for v in sc], "th": [round(theta(t), 5) for t in frames],
            "el": [round(c["el"], 4) for c in cams], "az": [round(c["az"], 4) for c in cams],
            "dist": [round(c["dist"], 4) for c in cams], "ly": [round(c["ly"], 4) for c in cams], "lx": [round(c["lx"], 4) for c in cams],
            "glass": [round(glass(t), 4) for t in frames]}


def write():
    sys.path.insert(0, str(ROOT / "core"))
    from reel.beats import write_cuts
    ev = events()
    write_cuts(HERE / "cuts.json", [t for t, _ in ev], "own 120 BPM grid (no trend sound measured)", bpm=BPM,
               kinds=[k for _, k in ev])
    SHOT_DATA.write_text(json.dumps(tl_json()), encoding="utf-8")


if __name__ == "__main__":
    write()
    print(f"slides {N_SLIDES}, plank feed {PERIOD:.2f}, paint step {(theta(PAINT[0]) - theta(PAINT[1])) / (TAU / 3):.5f} x 120 deg")
    print("bit y at 0, 0.5, 1.0, 12, 17.5, 19.5, 23.99:", [round(bit_y(t), 3) for t in (0, 0.5, 1.0, 12, 17.5, 19.5, 23.99)])
    print("scroll at 0, 0.25, 0.4, 19.75, 23.99:", [tuple(round(v, 3) for v in scroll(t)) for t in (0, 0.25, 0.4, 19.75, 23.99)])
    print("events:", events())
