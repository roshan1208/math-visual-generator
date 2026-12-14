"""The card_shuffle reel's clock: a 20 s higher-or-lower game against 52!, over a riffle shuffle that never stops.
Shared by the picture (three/src/shots/card_shuffle_reel.tsx reads data/card_shuffle_reel_tl.json), audio.py and
verify.py. 120 BPM, 20 s = 10 bars, 1080x1920 @ 60 fps.

The deck runs one riffle cycle per 2 bars (4 s), so the 20 s loop holds exactly five and the seam is the cycle's own
start (the bridge, about to cascade). Cycle time u = t mod 4:
  0.00-0.55  the bridge cascades flat, bottom card first (the purr), and the deck squares up
  0.85-1.25  split: the bottom half slides left, the top half right
  1.25-1.45  the inner ends bend up
  1.45-2.45  the riffle: 52 cards drop alternately (clumped like a real riffle), bottom first
  2.45-2.85  the two halves push together (still interleaved)
  2.85-3.40  they bow into the bridge, and hold it until the next cascade
Game:
  0 s        frame 0: the bridge; "WAYS TO SHUFFLE 52 CARDS", "52!", "Bigger or smaller?" (the hit: the cascade)
  1/3/5/7 s  rounds 1-4, one challenger each (flip in on a chip clack)
  10 s       52!'s 68 digit slots appear, spinning (riser)
  12 s       the drop: the digits lock in, 4 per 16th, left to right (12.0-14.0)
  14.5 s     "Bigger than all of them."   15.5 s  the open question + "Full video"
  16.75-18.4 the wipe: a stream of cards flies across the lens; behind it the overlays return to frame 0's
  18.4-20 s  the deck bows back into the bridge: frame 0
   python timeline.py      write cuts.json + the picture's copy and print the plan
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
ROOT = HERE.parents[2]                       # Math_visual_generator/
SHOT_DATA = ROOT / "three/src/shots/data/card_shuffle_reel_tl.json"

DUR, FPS, BPM = 20.0, 60, 120.0
BEAT, BAR = 60 / BPM, 240 / BPM
CYCLE = 2 * BAR                              # one riffle + bridge per 2 bars
N = 52

FACT52 = math.factorial(52)
DIGITS = str(FACT52)                         # 68 digits

# The challengers (well-sourced estimates; the description cites them, verify.py recomputes what it can).
AGE_GYR = 13.787                             # Planck 2018 (TT,TE,EE+lowE+lensing), +-0.020 Gyr
YEAR_S = 365.25 * 86400
ROUNDS = [
    {"n": 1, "suit": "♠", "name": "SECONDS SINCE THE BIG BANG", "mant": "4.4", "exp": 17, "approx": False,
     "value": AGE_GYR * 1e9 * YEAR_S},
    {"n": 2, "suit": "♥", "name": "GRAINS OF SAND ON EARTH", "mant": "7.5", "exp": 18, "approx": True, "value": 7.5e18},
    {"n": 3, "suit": "♦", "name": "STARS IN THE OBSERVABLE UNIVERSE", "mant": "", "exp": 23, "approx": True, "value": 1e23},
    {"n": 4, "suit": "♣", "name": "ATOMS IN THE WHOLE EARTH", "mant": "1.3", "exp": 50, "approx": True, "value": 1.33e50},
]
ROUND_T = [1.0, 3.0, 5.0, 7.0]               # each challenger flips in on a beat
ROUND_END = 10.0                             # the last challenger holds until the digits arrive

SPIN = 10.0                                  # the 68 digit slots appear, spinning
DROP = 12.0                                  # bar 6: they lock in, 4 digits per 16th
LOCK_PER = 4
LOCK_STEP = BEAT / 4
PAYOFF = 14.5                                # "Bigger than all of them."
CTA = 15.5
WIPE = (16.75, 18.4)                         # the card stream crosses the lens; overlays swap behind it
WIPE_HIT = 17.0                              # the stream's densest moment, on the beat

TL = {
    "dur": DUR, "cycle": CYCLE, "rounds": ROUNDS, "round_t": ROUND_T, "round_end": ROUND_END,
    "spin": SPIN, "drop": DROP, "lock_per": LOCK_PER, "lock_step": LOCK_STEP, "payoff": PAYOFF, "cta": CTA,
    "wipe": list(WIPE), "wipe_hit": WIPE_HIT, "digits": DIGITS,
    # deck phases in cycle time u
    "ph": {"cascade": [0.02, 0.50], "settle": 0.62, "split": [0.85, 1.25], "bend": [1.25, 1.45], "riffle": [1.45, 2.45],
           "push": [2.45, 2.85], "bow": [2.85, 3.40]},
}


def riffle_order(seed=52):
    """The release sequence of a real-looking riffle, bottom card first: 'L' (left packet: the old bottom half) or 'R'.
    Clumps of 1-3 alternate, so the interleave isn't a perfect weave (Gilbert-Shannon-Reeds-like)."""
    r = np.random.default_rng(seed)
    nl = nr = 26
    side = "L"                               # the bottom half's bottom card falls first
    out = []
    while nl or nr:
        k = int(r.choice([1, 1, 1, 2, 2, 3]))
        for _ in range(k):
            if side == "L" and nl:
                out.append("L"); nl -= 1
            elif side == "R" and nr:
                out.append("R"); nr -= 1
        side = "R" if side == "L" else "L"
    assert len(out) == N and out.count("L") == 26
    return "".join(out)


def release_times(order):
    """The riffle's drop time (cycle u) of each slot in the sequence: even overall, a touch faster in the middle."""
    a, b = TL["ph"]["riffle"]
    k = np.arange(N) / (N - 1)
    w = k + 0.06 * np.sin(2 * np.pi * k)    # slightly quicker through the middle, like thumbs letting go
    return [round(a + 0.04 + (b - a - 0.1) * float(x), 4) for x in w]


def cascade_times():
    a, b = TL["ph"]["cascade"]
    k = np.arange(N) / (N - 1)
    return [round(a + (b - a) * float(x) ** 0.92, 4) for x in k]


def lock_times():
    n = math.ceil(len(DIGITS) / LOCK_PER)
    return [round(DROP + i * LOCK_STEP, 4) for i in range(n)]


def events():
    """Every sound the picture is cut to: (time, kind)."""
    ev = [(0.0, "cascade")]
    ev += [(t, f"round{i + 1}") for i, t in enumerate(ROUND_T)]
    ev += [(4.0, "cascade"), (8.0, "cascade"), (SPIN, "spin"), (DROP, "drop"), (PAYOFF, "payoff"), (CTA, "cta"),
           (16.0, "cascade"), (WIPE_HIT, "wipe")]
    return sorted((round(t, 4), k) for t, k in ev)


def tl_json():
    order = riffle_order()
    return {**TL, "bpm": BPM, "order": order, "rel": release_times(order), "cas": cascade_times(), "locks": lock_times()}


def write():
    sys.path.insert(0, str(ROOT / "core"))
    from reel.beats import write_cuts
    ev = events()
    write_cuts(HERE / "cuts.json", [t for t, _ in ev], "own 120 BPM grid (no trend sound measured)", bpm=BPM,
               kinds=[k for _, k in ev])
    SHOT_DATA.write_text(json.dumps(tl_json(), indent=1, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    write()
    print(f"52! = {DIGITS} ({len(DIGITS)} digits, {FACT52:.3e})")
    for r in ROUNDS:
        print(f"round {r['n']}: {r['name']:<34} {r['value']:.3e}   52! is {FACT52 / r['value']:.1e} x bigger")
    print("riffle order:", riffle_order())
    print("locks:", lock_times()[0], "->", lock_times()[-1], f"({len(lock_times())} steps)")
    for t, k in events():
        print(f"{t:6.2f}  {k}")
