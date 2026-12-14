"""The infinite_hotel reel's clock: the corridor, the camera, the hop wave and the new guest, on a 120 BPM grid.
Shared by the picture (three/src/shots/infinite_hotel_reel.tsx reads data/infinite_hotel_reel_tl.json), audio.py and
verify.py. 20 s = 10 bars, 1080x1920 @ 60 fps.

An endless hotel corridor: doors on the left wall, room s at z = -(s-1) * D, a guest (with a suitcase) standing at every
door. The elevator on the right wall brings one more guest.
  0.0        frame 0: every door taken; "...every room is full"; the elevator dings (the loop's downbeat)
  0.15-1.0   the new guest steps out of the elevator and plants his suitcase (1.0, "New guest")
  2.0        "Where does he go?"
  4.0        the bell: "Everyone: move one room up." Guest s hops to door s+1, one door per 16th (rooms 1-16)
  6.0        the wave accelerates down the corridor (room 17 -> 1,000,000,000 by 8.0); the readout counts it
  8.0        "every room: n -> n + 1"; the camera has ridden in; it pulls back
  10.0       the drop: room 1 is empty; the sign's NO goes dark (VACANCY); "Room 1 is free."
  10.6-12.0  the new guest walks to room 1; turns to face the corridor (12.45)
  13.0       NO lights again; the hotel is full; "And the guest it can never fit?" (13.5), "Full video" (15.0)
  17.5       "Still..."; 19.5 "...every room is full" lands and runs across the seam (frame 0 shows it whole)
The wave is how the reel shows "everyone at once": the rule is the same for every n (said in the description).
   python timeline.py      write cuts.json + the picture's copy and print the plan
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.interpolate import CubicHermiteSpline
from scipy.optimize import brentq

HERE = Path(__file__).parent
ROOT = HERE.parents[2]                       # Math_visual_generator/
SHOT_DATA = ROOT / "three/src/shots/data/infinite_hotel_reel_tl.json"

DUR, FPS, BPM = 20.0, 60, 120.0
BEAT, BAR = 60 / BPM, 240 / BPM
D, HW, HC = 2.4, 1.3, 3.0                    # door spacing, corridor half-width, ceiling height (m)
GX = -0.72                                   # where a guest stands (x), in front of his door
NS = 130                                     # guests drawn (room 130 is 310 m away, deep in the haze)
ZE = 1.0                                     # the elevator (right wall)
NEW_STAND = (0.9, 1.55)                     # where the new guest waits

BELL, ACCEL, EVERY, DROP, ARRIVE, FULL = 4.0, 6.0, 8.0, 10.0, 12.0, 13.0
N_NEAR = 16                                  # rooms 1-16 hop one per 16th
HOP = 0.5                                    # one hop (s)
# the accelerating front for room > 16: log10 N(tau) = a0 + a1 tau + a2 tau^2 + a3 tau^3, tau = t - ACCEL, with
# N(0) = 17, the slope matching 8 rooms/s, and N(2 s) = 1e9 exactly on the EVERY beat
A0, A1, A2 = math.log10(17), 8 / (17 * math.log(10)), 0.6
A3 = (9 - A0 - 2 * A1 - 4 * A2) / 8

TL = {
    "dur": DUR, "bell": BELL, "accel": ACCEL, "every": EVERY, "drop": DROP, "arrive": ARRIVE, "full": FULL,
    "D": D, "HW": HW, "HC": HC, "GX": GX, "NS": NS, "ZE": ZE, "hop": HOP,
    # text: [in, out] (seconds); "full_line" is frame 0's line, which spans the seam
    "full_line": [19.5, 1.75], "sub": [19.5, 3.6], "newlabel": [1.0, 3.75], "where": [2.0, 3.75],
    "move": [BELL, 7.85], "readout": [BELL, 9.6], "every_line": [EVERY, 9.6],
    "payoff": [DROP, 13.25], "never": [13.5, 16.9], "fullvideo": [15.0, 16.9], "still": [17.5, 19.5],
    "doors_open": [0.0, 0.3], "doors_close": [1.6, 2.2], "vacancy": [DROP, FULL],
}


def hop_start(s: int) -> float:
    """When guest s (counting from room 1) leaves for room s + 1."""
    if s <= N_NEAR:
        return BELL + (s - 1) * BEAT / 4
    return ACCEL + brentq(lambda tau: A0 + A1 * tau + A2 * tau ** 2 + A3 * tau ** 3 - math.log10(s), 0, 3)


def front(t: float) -> int:
    """The highest room whose guest has left by time t (the readout's n)."""
    if t < BELL:
        return 0
    if t < ACCEL:
        return min(N_NEAR, int((t - BELL) * 4 / BEAT + 1e-9) + 1)
    tau = min(t - ACCEL, 2.0)
    return int(10 ** (A0 + A1 * tau + A2 * tau ** 2 + A3 * tau ** 3) + 1e-6)


# ---- camera: periodic Hermite knots (t, value, slope); slope at 0 = slope at DUR, so it runs through the seam ----
CAM_Z = [(0.0, 6.0, -0.12), (3.8, 5.45, -0.2), (EVERY, 2.6, 0.0), (DROP, 4.85, 0.0), (13.0, 5.05, 0.1),
         (17.0, 6.22, 0.0), (DUR, 6.0, -0.12)]
CAM_X = [(0.0, 0.35, 0.0), (3.8, 0.3, 0.0), (EVERY, -0.3, 0.0), (DROP, 0.22, 0.0), (17.0, 0.35, 0.0), (DUR, 0.35, 0.0)]
CAM_YAW = [(0.0, 4.0, 0.0), (3.8, 4.5, 0.0), (EVERY, 2.0, 0.0), (DROP, 6.0, 0.0), (13.0, 6.0, 0.0), (17.0, 4.0, 0.0),
           (DUR, 4.0, 0.0)]
CAM_Y, FOV = 1.6, 58.0


def spline(knots):
    return CubicHermiteSpline([k[0] for k in knots], [k[1] for k in knots], [k[2] for k in knots])


_cz, _cx, _cy = spline(CAM_Z), spline(CAM_X), spline(CAM_YAW)


def cam(t: float):
    t = t % DUR
    return float(_cx(t)), CAM_Y, float(_cz(t)), float(_cy(t))


# ---- the new guest ------------------------------------------------------------------------------------------
def smooth(x):
    x = min(1.0, max(0.0, x))
    return x * x * x * (x * (x * 6 - 15) + 10)


def new_guest(t: float):
    """(x, z, yaw, travelled metres, amber 0..1, visible). yaw 0 faces +z (the camera), pi faces down the corridor."""
    t = t % DUR
    p0, p1, p2 = (1.85, ZE), NEW_STAND, (GX, 0.0)
    if t < ARRIVE + 0.45 and t >= 10.6:                      # to room 1, then turn to face the corridor
        k = smooth((t - 10.6) / 1.4)
        x, z = p1[0] + (p2[0] - p1[0]) * k, p1[1] + (p2[1] - p1[1]) * k
        a_walk = math.atan2(p2[0] - p1[0], p2[1] - p1[1])     # -2.39
        yaw = -math.pi + (a_walk + math.pi) * smooth((t - 10.6) / 0.3)
        yaw += (0.0 - a_walk) * smooth((t - ARRIVE) / 0.45)
        trav = 1.6 + math.dist(p1, p2) * k
        return x, z, yaw, trav, 1.0 - smooth((t - 12.9) / 0.4), 1
    if t >= ARRIVE + 0.45:                                   # he is the guest in room 1 now
        return GX, 0.0, 0.0, 1.6 + math.dist(p1, p2), 1.0 - smooth((t - 12.9) / 0.4), 1
    if t < 0.08:
        return p0[0], p0[1], -math.pi / 2, 0.0, 1.0, 0
    k = smooth((t - 0.08) / 0.72)                            # out of the elevator, turning to look down the corridor
    x = p0[0] + (p1[0] - p0[0]) * k
    z = p0[1] + (p1[1] - p0[1]) * k ** 0.6
    yaw = -math.pi / 2 - (math.pi / 2) * smooth((t - 0.45) / 0.6)
    return x, z, yaw, 1.6 * k, 1.0, 1


def events():
    """Every sound the picture is cut to: (time, kind)."""
    ev = [(0.0, "ding"), (1.0, "plant"), (2.0, "text"), (BELL, "bell")]
    ev += [(hop_start(s), "hop") for s in range(2, N_NEAR + 1)]
    ev += [(ACCEL, "accel"), (EVERY, "every"), (DROP, "drop"), (ARRIVE, "arrive"), (FULL, "relight"),
           (13.5, "text"), (15.0, "text"), (17.5, "still"), (19.5, "fullline")]
    return sorted((round(t, 4), k) for t, k in ev)


def tl_json():
    frames = np.arange(int(DUR * FPS)) / FPS
    cams = [cam(t) for t in frames]
    ng = [new_guest(t) for t in frames]
    return {**TL, "bpm": BPM, "fov": FOV, "cam_y": CAM_Y,
            "hops": [round(hop_start(s), 5) for s in range(1, NS + 1)],
            "cx": [round(c[0], 5) for c in cams], "cz": [round(c[2], 5) for c in cams], "yaw": [round(c[3], 4) for c in cams],
            "front": [front(t) for t in frames],
            "ng": [[round(v, 5) for v in g] for g in ng]}


def write():
    sys.path.insert(0, str(ROOT / "core"))
    from reel.beats import write_cuts
    ev = events()
    write_cuts(HERE / "cuts.json", [t for t, _ in ev], "own 120 BPM grid (no trend sound measured)", bpm=BPM,
               kinds=[k for _, k in ev])
    SHOT_DATA.write_text(json.dumps(tl_json()), encoding="utf-8")


if __name__ == "__main__":
    write()
    print("hops:", [round(hop_start(s), 3) for s in (1, 2, 16, 17, 30, 60, 130)])
    print("front:", {t: front(t) for t in (4.0, 5.9, 6.0, 6.5, 7.0, 7.5, 7.99, 8.0)})
    zs = [cam(t)[2] for t in np.arange(0, DUR, 1 / FPS)]
    print(f"camera z {min(zs):.2f}..{max(zs):.2f}; slope 0/20: {float(_cz(0, 1)):.3f} {float(_cz(DUR, 1)):.3f}")
    print("new guest at 0, 1, 12.45, 19.99:", [tuple(round(v, 2) for v in new_guest(t)) for t in (0, 1, 12.45, 19.99)])
