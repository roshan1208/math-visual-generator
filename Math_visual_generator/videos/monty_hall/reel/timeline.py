"""The monty_hall reel's clock: the seeded games, the ball schedule, the camera, the beat events and the text.
Shared by scene.py (picture), audio.py (sound) and verify.py. 120 BPM, 28 s = 14 bars, 1080x1920 @ 60 fps.

The world is a tower that repeats every H px: stage with three doors -> two glass columns (STAY, SWITCH) -> two
jars -> the next stage. The camera only ever scrolls down; at 28 s it sits exactly one tower below where it was
at 0 s, moving at the same speed, so the last frame runs straight into frame 0.

  0.0        frame 0: door 2 ajar, gold light leaking; "...stay or switch?"; the doors glide up into place
  0.5        SLAM: door 2 shuts (the camera lands)
  1.0-2.0    three rattles, gold light flickers round every door in turn (so frame 0's light marks no door)
  2.5        "You pick door 1."           3.5  snare: the host opens door 3, a goat
  4.0        "Stay or switch?"            4.5  "It's 50/50... right?"
  6.0        1,000 stay + 1,000 switch players drop; the camera rides down with the first ones
  8-24       landings: quarters, 8ths, 16ths, then growing 16th batches; gold = won the car
  24.0       the drop: the jars settle (gold sinks), the 50/50 line, the totals lock
  26.0       "So..."     25.6-28 the camera scrolls past the jars to the next doors     27.5 "...stay or switch?"
   python timeline.py      write cuts.json and print the key numbers
"""
from __future__ import annotations

import json
import math
import random
from pathlib import Path

import numpy as np
from scipy.interpolate import CubicHermiteSpline

HERE = Path(__file__).parent
DUR, FPS, BPM = 28.0, 60, 120.0
BEAT, BAR = 60 / BPM, 240 / BPM
SEED, N = 1990, 1000             # 1990: Marilyn vos Savant's column; fixed before looking at the result
T_SLAM, T_RATTLE, T_PICK, T_GOAT = 0.5, (1.0, 1.5, 2.0), 2.5, 3.5
T_Q, T_MYTH, T_GO, T_LAND0, T_DROP, T_SO, T_LOOPQ = 4.0, 4.5, 6.0, 8.0, 24.0, 26.0, 27.5
T_SCROLL = 25.6

# ---- tower geometry (px, 1080x1920 frame, y down) ----
H = 3600                          # one tower period (the jars' counters clear the top of frame 0)
CX = 480                          # composition centre (the right 140 px is the like/comment rail)
DOOR_W, DOOR_H, DOOR_GAP = 250, 440, 36
DOOR_X = [CX - DOOR_W - DOOR_GAP, CX, CX + DOOR_W + DOOR_GAP]
DOOR_TOP = 560
FLOOR = DOOR_TOP + DOOR_H         # 1000
SLAB = FLOOR + 60                 # bottom of the stage slab; the columns start here
COLS, ROWS, PITCH = 20, 50, 15    # 1,000 slots per jar
JAR_W = COLS * PITCH              # 300
JAR_X = [CX - 180, CX + 180]      # STAY, SWITCH column centres
JAR_TOP = 2350
JAR_BOT = JAR_TOP + ROWS * PITCH  # 3100
BALL_R = 6.4
G = 1015.0                        # px/s^2: the first ball falls hatch -> jar floor in 1.997 s
SPAWN_Y = SLAB + 8
CAM_J = JAR_TOP - 520             # jar view: jar mouth 520 px below the top of the frame
REST = -150.0                     # door view: the stage sits 150 px lower on screen than its world y
CAM_0, V_0 = REST - 60, 200.0     # frame 0: the doors are 60 px low and rising 200 px/s


# ---- the games (same rules as the long video's play_game) ----
def play_game(rng, n=3):
    car, pick = rng.randrange(n), rng.randrange(n)
    shut = pick if pick != car else rng.choice([d for d in range(n) if d != pick])
    other = car if pick != car else shut
    return pick == car, other == car


def games():
    """1,000 independent games for stay players, then 1,000 for switch players. Returns two bool arrays (won the car)."""
    r = random.Random(SEED)
    stay = np.array([play_game(r)[0] for _ in range(N)])
    switch = np.array([play_game(r)[1] for _ in range(N)])
    return stay, switch


WON = games()


# ---- landing schedule ----
def batches():
    """Per side: list of (grid time, ball count). Bar 5 quarters (sides alternate on 8ths), bar 6 8ths (sides
    alternate on 16ths), bar 7 16ths, bars 8-12 16th batches that grow to ~23 balls."""
    out = []
    for side in (0, 1):
        b = [(T_LAND0 + k * BEAT + side * BEAT / 2, 1) for k in range(4)]
        b += [(T_LAND0 + BAR + k * BEAT / 2 + side * BEAT / 4, 1) for k in range(8)]
        b += [(T_LAND0 + 2 * BAR + k * BEAT / 4, 1) for k in range(16)]
        w = 1 + 0.25 * np.arange(80)
        left = N - sum(n for _, n in b)
        raw = w / w.sum() * left
        n = np.floor(raw).astype(int)
        n[np.argsort(raw - n)[::-1][: left - n.sum()]] += 1         # largest remainder: exact total
        b += [(T_LAND0 + 3 * BAR + k * BEAT / 4, int(n[k])) for k in range(80)]
        out.append(b)
    return out


BATCHES = batches()
SPREAD = 0.05                     # a batch's balls land over 50 ms after its grid time (the sound sits on the grid time)


def slots(side):
    """Arrival order -> slot (row, col): rows fill bottom-up, each row's columns in a seeded random order."""
    r = np.random.default_rng(SEED + 7 + side)
    order = np.concatenate([r.permutation(COLS) for _ in range(ROWS)])
    rows = np.repeat(np.arange(ROWS), COLS)
    return rows, order


def slot_xy(side, row, col, sorted_=False):
    x = JAR_X[side] - JAR_W / 2 + (col + 0.5) * PITCH + (0 if sorted_ else (row % 2 - 0.5) * 2.2)
    y = JAR_BOT - (row + 0.5) * PITCH
    return x, y


def balls(side):
    """Every ball of one side in arrival order: dict of arrays land, release, x0, x1, y1, won, row, col."""
    land = []
    for t, n in BATCHES[side]:
        land += [t + (SPREAD * i / max(n - 1, 1) if n > 1 else 0.0) for i in range(n)]
    land = np.array(land)
    rows, cols = slots(side)
    x1 = np.array([slot_xy(side, r_, c_)[0] for r_, c_ in zip(rows, cols)])
    y1 = np.array([slot_xy(side, r_, c_)[1] for r_, c_ in zip(rows, cols)])
    tf = np.sqrt(2 * (y1 - SPAWN_Y) / G)
    jit = np.random.default_rng(SEED + 11 + side).uniform(-40, 40, N)
    return {"land": land, "release": land - tf, "x0": JAR_X[side] + jit, "x1": x1, "y1": y1, "won": WON[side],
            "row": rows, "col": cols}


BALLS = [balls(0), balls(1)]


def sorted_slot(side):
    """After the drop: gold balls take the lowest slots (row-major, left to right), goats the rest."""
    won = WON[side]
    target = np.empty(N, int)
    target[won] = np.arange(won.sum())
    target[~won] = won.sum() + np.arange((~won).sum())
    return target // COLS, target % COLS


def counts(side, t):
    """(cars, games) landed by time t."""
    b = BALLS[side]
    m = b["land"] <= t
    return int(b["won"][m].sum()), int(m.sum())


# ---- camera: world y of the top of the frame ----
_K = [(0.0, CAM_0, V_0), (T_SLAM, REST, 0.0), (T_GO, REST + 30, 12.0), (T_LAND0, CAM_J, 0.0), (T_DROP, CAM_J + 18, 0.0),
      (T_SCROLL, CAM_J + 18, 0.0), (DUR, CAM_0 + H, V_0)]
_CAM = CubicHermiteSpline([k[0] for k in _K], [k[1] for k in _K], [k[2] for k in _K])


def cam(t):
    return float(_CAM(min(max(t, 0.0), DUR)))


def shake(t):
    """Screen shake (dx, dy) px on the slam and the drop."""
    dx = dy = 0.0
    for t0, a in ((T_SLAM, 9.0), (T_DROP, 7.0)):
        u = t - t0
        if 0 <= u < 0.35:
            k = a * math.exp(-u / 0.08)
            dy += k * math.sin(u * 2 * math.pi * 14)
            dx += 0.4 * k * math.sin(u * 2 * math.pi * 11 + 1)
    return dx, dy


# ---- beat events (cuts.json): every one lands on the 120 BPM 16th grid ----
def events():
    ev = [(0.0, "hit"), (T_SLAM, "slam")] + [(t, "rattle") for t in T_RATTLE] + [(T_PICK, "pick"), (3.0, "tick"),
          (T_GOAT, "goat"), (T_Q, "question"), (T_MYTH, "myth"), (5.0, "tick"), (5.5, "tick"), (T_GO, "go")]
    land = {}
    for side in (0, 1):
        for t, n in BATCHES[side]:
            land.setdefault(round(t, 4), [0, 0])[side] += n
    ev += [(t, "land") for t in sorted(land)]
    ev += [(T_DROP, "drop"), (T_SO, "so"), (T_LOOPQ, "loopq")]
    return sorted(ev)


def text_lines(t):
    """Screen text: [(string, size px, colour key, y px, alpha)]. Door view: y 500 / 585; jar view: y 380 / 450."""
    out = []

    def line(s, a, b, size, col, y, fi=0.12, fo=0.12):
        al = min(1.0, (t - a) / fi if fi else 1.0, (b - t) / fo if fo else 1.0)
        if a <= t < b and al > 0:
            out.append((s, size, col, y, max(0.0, al)))
    line("…stay or switch?", -1, T_SLAM + 0.05, 84, "INK", 500, 0, 0.1)
    line("…stay or switch?", T_LOOPQ, DUR + 1, 84, "INK", 500, 0.1, 0)
    line("1 car. 2 goats.", T_SLAM + 0.1, T_PICK - 0.05, 72, "INK", 500, 0.08)
    line("You pick door 1.", T_PICK, T_Q - 0.05, 72, "INK", 500, 0.08)
    line("Stay or switch?", T_Q, T_GO - 0.05, 84, "INK", 500, 0.06)
    line("It's 50/50… right?", T_MYTH, T_GO - 0.05, 46, "DIM", 590, 0.1)
    line("1,000 stay. 1,000 switch.", T_GO, T_LAND0 + 0.45, 62, "INK", 500, 0.1)
    line("Gold = won the car", T_LAND0 + 0.5, 13.0, 50, "AMBER", 380, 0.12, 0.3)
    line("Switching wins twice as often.", T_DROP + 0.35, T_SO - 0.05, 50, "INK", 380, 0.12)
    line("Why? See the full video.", T_DROP + 0.9, T_SO - 0.05, 42, "DIM", 450, 0.15)
    line("So…", T_SO, T_LOOPQ - 0.06, 84, "INK", 500, 0.1, 0.06)
    return out


def main():
    ev = events()
    (HERE / "cuts.json").write_text(json.dumps({"source": "own 120 BPM grid (no trend sound)", "bpm": BPM,
                                                "cuts": [round(t, 4) for t, _ in ev], "kinds": [k for _, k in ev]}, indent=1))
    s, w = WON
    print(f"seed {SEED}: stay {s.sum()}/{N}, switch {w.sum()}/{N}; {len(ev)} beat events")
    for side in (0, 1):
        b = BALLS[side]
        print(f"side {side}: first release {b['release'][0]:.2f} s, landings {b['land'][0]:.2f}-{b['land'][-1]:.3f} s,"
              f" max batch {max(n for _, n in BATCHES[side])}")
    half = [float(BALLS[k]['land'][N // 2 - 1]) for k in (0, 1)]
    print("500th landing:", [round(h, 3) for h in half], "cars at that moment:", [counts(k, max(half)) for k in (0, 1)])
    ts = np.arange(0, DUR, 1 / 600)
    v = np.gradient([cam(x) for x in ts], ts)
    print(f"camera: peak {v.max():.0f} px/s, min {v.min():.1f} px/s (must stay >= 0: it only scrolls down)")


if __name__ == "__main__":
    main()
