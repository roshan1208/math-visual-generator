"""The gravity_tunnel reel's clock and geometry: three straight tunnels in one cut face of the Earth, three balls dropped
together, and the true race time (uniform-density Earth, no air, no friction) at every video frame.
Shared by the picture (three/src/shots/gravity_tunnel_reel.tsx reads data/gravity_tunnel_reel_tl.json), audio.py and
verify.py. 120 BPM, 22 s = 11 bars, 1080x1920 @ 60 fps.

The Earth is cut in half along the great circle through London and Paris, so all three tunnels lie in the cut face:
  lane 1  London -> Paris (344 km), at the face's upper-left rim (a loupe shows it 10x)
  lane 2  through the centre (12,742 km), top to bottom
  lane 3  a straight 8,000 km chord, parallel to lane 2, on the right
Every ball moves as x(m) = mid + (mouth - mid) * cos(pi * m / TRIP), m = race minutes: simple harmonic motion with the
same period for every chord, so all three arrive together at TRIP = pi * sqrt(R / g) = 42 min 12 s.

  0 s        frame 0: the balls rest at their mouths; "Which ball wins?"; the release hit (the loop's downbeat)
  1, 2 s     setup: "Tunnels through Earth." / "Drop all three. No air, no friction."
  4 s        live top-speed readouts
  8 s        half-way: top speed (28,460 / 17,870 / 768 km/h), the snare roll lands
  14-16 s    photo-finish approach (the clock slows into 42:12)
  16 s       the drop: dead heat, all three at 42:12
  16.4-19.4  "Dead heat: 42 minutes." / "Why the same? Full video"
  19.4-22 s  the balls fall back (the next half-period, sped up); they reach their mouths exactly at the seam
The playback speed varies; the clock and every ball are the true state at every frame.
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
SHOT_DATA = ROOT / "three/src/shots/data/gravity_tunnel_reel_tl.json"

DUR, FPS, BPM = 22.0, 60, 120.0
BEAT, BAR = 60 / BPM, 240 / BPM
R_KM, G = 6371.0, 9.81                       # mean radius, surface gravity
OMEGA = math.sqrt(G / (R_KM * 1000))         # rad/s: the same for every straight tunnel (uniform density)
TRIP_S = math.pi / OMEGA                     # one way, s: 2531.7 s = 42 min 12 s
TRIP_M = TRIP_S / 60
CITY = {"London": (51.5074, -0.1278), "Paris": (48.8566, 2.3522)}
A_LONDON = 135.0                             # London's angle in the face (deg, counter-clockwise from screen-right)
LANE3_KM = 8000.0

FINISH = 16.0                                # dead heat on the drop (bar 8)
MID = 8.0                                    # half-way, top speed (bar 4)
# (video s, race min, race min per video s): Hermite knots. Fast off the line (visible by 0.5 s), even through the
# middle, slow into the photo finish, near-frozen on the payoff, then the return swing; the slope at 22 s equals the
# slope at 0 s, so the motion runs straight through the seam.
KNOTS = [(0.0, 0.0, 4.0), (2.0, 6.5, 2.6), (MID, TRIP_M / 2, 2.4), (14.0, 38.3, 2.0), (FINISH, TRIP_M, 0.45),
         (19.4, TRIP_M + 1.0, 0.3), (20.7, TRIP_M + 21.8, 26.0), (DUR, 2 * TRIP_M, 4.0)]
_m = CubicHermiteSpline([k[0] for k in KNOTS], [k[1] for k in KNOTS], [k[2] for k in KNOTS])

TL = {
    "dur": DUR, "finish": FINISH, "mid": MID,
    "hook": [20.6, 2.6],                     # "Which ball wins?" spans the seam (fades in at 20.6, smaller after 2.6)
    "setup1": 1.0, "setup2": 2.0, "setup_out": 6.5,
    "speeds": [4.0, 19.6], "clock": [0.35, 19.6],
    "payoff": [16.35, 19.5], "cta": [17.5, 19.5], "ret": 19.4,
}


def m_at(t: float) -> float:
    """Race minutes at video time t (periodic: one full swing there and back per loop)."""
    t = t % DUR
    return float(_m(t))


def unit(lat: float, lon: float) -> np.ndarray:
    la, lo = math.radians(lat), math.radians(lon)
    return np.array([math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)])


def basis():
    """Rows of the geo -> world rotation: world x (screen-right in the face), world y (up), world z (out of the face,
    toward the camera; that half of the Earth is cut away). Geo axes: x = (0N, 0E), y = (0N, 90E), z = north."""
    L, P = unit(*CITY["London"]), unit(*CITY["Paris"])
    z = np.cross(L, P)
    z /= np.linalg.norm(z)
    v = np.cross(z, L)                         # in the face, 90 deg counter-clockwise from London
    a = math.radians(-A_LONDON)
    e1 = math.cos(a) * L + math.sin(a) * v
    e2 = np.cross(z, e1)
    return np.array([e1, e2, z])


def face_angle(lat: float, lon: float) -> float:
    w = basis() @ unit(lat, lon)
    assert abs(w[2]) < 1e-9
    return math.degrees(math.atan2(w[1], w[0]))


def lanes():
    """Each lane: mouth (start) and exit as unit-radius points in the face plane, chord length (km), top speed (km/h)."""
    aL, aP = face_angle(*CITY["London"]), face_angle(*CITY["Paris"])
    d = math.sqrt(1 - (LANE3_KM / (2 * R_KM)) ** 2)
    pt = lambda a: [math.cos(math.radians(a)), math.sin(math.radians(a))]
    out = [{"n": 1, "name": "LONDON → PARIS", "a": pt(aL), "b": pt(aP)},
           {"n": 2, "name": "THROUGH THE CENTRE", "a": [0.0, 1.0], "b": [0.0, -1.0]},
           {"n": 3, "name": "OFF-CENTRE", "a": [d, math.sqrt(1 - d * d)], "b": [d, -math.sqrt(1 - d * d)]}]
    for ln in out:
        km = R_KM * math.dist(ln["a"], ln["b"])
        ln["km"] = km
        ln["vmax_kmh"] = OMEGA * km / 2 * 3600
        ln["depth_km"] = R_KM * (1 - math.sqrt(1 - (km / (2 * R_KM)) ** 2))
    return out


def pos(lane: dict, m: float) -> np.ndarray:
    a, b = np.array(lane["a"]), np.array(lane["b"])
    mid = (a + b) / 2
    return mid + (a - mid) * math.cos(math.pi * m / TRIP_M)


def events():
    """Every sound the picture is cut to: (time, kind)."""
    ev = [(0.0, "release"), (TL["setup1"], "text"), (TL["setup2"], "text"), (4.0, "speeds"), (MID, "mid"),
          (12.0, "bar"), (14.0, "approach"), (FINISH, "finish"), (TL["cta"][0], "text"), (19.5, "return")]   # the return eases in from 19.4; its whoosh lands on the 8th
    return sorted((round(t, 4), k) for t, k in ev)


def tl_json():
    frames = np.arange(int(DUR * FPS)) / FPS
    return {**TL, "bpm": BPM, "trip_s": TRIP_S, "trip_m": TRIP_M, "omega": OMEGA, "r_km": R_KM, "g": G,
            "basis": basis().round(9).tolist(), "lanes": lanes(),
            "m": [round(m_at(t), 6) for t in frames]}


def write():
    sys.path.insert(0, str(ROOT / "core"))
    from reel.beats import write_cuts
    ev = events()
    write_cuts(HERE / "cuts.json", [t for t, _ in ev], "own 120 BPM grid (no trend sound measured)", bpm=BPM,
               kinds=[k for _, k in ev])
    SHOT_DATA.write_text(json.dumps(tl_json(), indent=1), encoding="utf-8")


if __name__ == "__main__":
    write()
    print(f"TRIP = {TRIP_S:.1f} s = {int(TRIP_S // 60)} min {TRIP_S % 60:.1f} s")
    for ln in lanes():
        print(f"lane {ln['n']}: {ln['km']:8.1f} km  top {ln['vmax_kmh']:8.0f} km/h  depth {ln['depth_km']:7.1f} km  "
              f"mouth {np.round(ln['a'], 4).tolist()}")
    B = basis()
    for name, w in [("top (lane 2 mouth)", [0, 1, 0]), ("bottom", [0, -1, 0]), ("kept side", [0, 0, -1])]:
        g = B.T @ np.array(w, float)
        print(f"{name}: lat {math.degrees(math.asin(g[2])):.1f}, lon {math.degrees(math.atan2(g[1], g[0])):.1f}")
    ts = np.arange(int(DUR * FPS) + 1) / FPS
    ms = np.array([float(_m(t)) for t in ts])
    print("monotone:", bool(np.all(np.diff(ms) > 0)), " m(0.5) =", round(m_at(0.5), 2), " m(MID) =", round(m_at(MID), 3),
          " m(FINISH) =", round(m_at(FINISH), 4), " slopes 0/22:", round(float(_m(0, 1)), 3), round(float(_m(DUR, 1)), 3))
