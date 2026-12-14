"""The reel's clock and world, shared by scene.py (picture), audio.py (sound) and verify.py.
120 BPM (beat 0.5 s, bar 2 s), 22 s = 11 bars, 1080x1920 @ 60 fps. Screen units are px at 1080 wide.

One true-scale atmosphere, side on: altitude h in km (0 = sea level, 15 = where the muon is born), world x in px.
A muon is born 15 km up at 99.95% of light speed. It lives 2.2 µs on average, so without slow clocks it should die
after ~660 m. Earth's clock and the muon's own clock are both true readouts; only the playback speed (Earth µs per
reel second) varies, and the km marks are timed to land on the beats.

  0.0 s   frame 0: a cosmic ray hits the air 15 km up (flash, shower); the muon shoots out of it
  0.6     "A muon. Lives 2.2 µs."                 1.2  the dashed line: should die here, after 660 m
  3.0     it crosses the line as Earth's clock reads 2.20 µs (snare): "It should be dead."
  3-5     the camera pulls back and rides with it; km marks 14 -> 1 pass on every other beat (4.0 ... 17.0)
  6.0     "Will it reach the ground?"             muons around it decay; Earth's clock counts lifetimes
  18.0    the drop: it hits the detector at sea level. Its own clock is revealed: 1.58 µs. "Its clock runs slow."
  19.3-20.5  pull out to the whole 15 km column (the trail vs the 660 m line); 20.8-22 push in to the top, where the
          next cosmic ray arrives: frame 0
   python timeline.py      write cuts.json (the beat events) and print the key numbers
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from scipy.interpolate import PchipInterpolator

HERE = Path(__file__).parent
DUR, FPS, BPM = 22.0, 60, 120.0
BEAT, BAR = 60 / BPM, 240 / BPM

# ---- physics (PDG muon lifetime; c exact) -----------------------------------------------------------------------
C = 299_792_458.0                       # m/s
TAU_US = 2.1969811                      # muon mean lifetime at rest, µs
BETA = 0.9995                           # hero muon: a typical sea-level cosmic-ray muon (~3.3 GeV)
GAMMA = 1 / math.sqrt(1 - BETA ** 2)    # 31.6
V = BETA * C * 1e-9                     # km per µs (0.29965)
M_MUON_MEV = 105.6584
H0 = 15.0                               # birth altitude, km
DIE_KM = V * TAU_US                     # 0.658 km: one lifetime of travel without time dilation
H_LINE = H0 - DIE_KM
EARTH_US = H0 / V                       # 50.06 µs on Earth's clock for the whole fall
OWN_US = EARTH_US / GAMMA               # 1.58 µs on the muon's own clock

# ---- the hero's fall: altitude knots (reel s -> km), smooth and monotone -----------------------------------------
T_LINE, T_KM0, T_LAND = 3.0, 4.0, 18.0
KNOTS_T = [0.0, T_LINE] + [T_KM0 + i for i in range(15)]                     # km 14 at 4.0 ... km 0 at 18.0
KNOTS_H = [H0, H_LINE] + [14.0 - i for i in range(15)]
_hero = PchipInterpolator(KNOTS_T, KNOTS_H)
_dhero = _hero.derivative()


def hero_h(t):
    """Hero altitude (km) at reel time t in [0, DUR); below 0 = absorbed at the detector."""
    if t <= 0:
        return H0
    if t >= T_LAND:
        return 0.0
    return float(_hero(t))


def earth_us(t):
    """Earth's clock since the hero's birth (µs)."""
    return (H0 - hero_h(t)) / V


def own_us(t):
    return earth_us(t) / GAMMA


# ---- global playback speed (Earth µs per reel s), periodic: the rain of other muons lives on this clock ---------
def _rate(t):
    if t < T_LAND:
        return -float(_dhero(t)) / V
    # after the landing: ease from the landing rate back to the birth rate, so the loop's clock is seamless
    r0, r1 = -float(_dhero(T_LAND - 1e-6)) / V, -float(_dhero(1e-6)) / V
    u = np.clip((t - T_LAND) / (DUR - T_LAND), 0, 1)
    s = u * u * (3 - 2 * u)
    return r0 + (r1 - r0) * s


_TT = np.linspace(0, DUR, 22001)
_RR = np.array([_rate(t) for t in _TT])
_LL = np.concatenate([[0], np.cumsum((_RR[1:] + _RR[:-1]) / 2 * np.diff(_TT))])
PERIOD_US = float(_LL[-1])                                                    # Earth µs per loop


def lab(t):
    """Global Earth time (µs), continuous across loops: lab(t + DUR) = lab(t) + PERIOD_US."""
    k = math.floor(t / DUR)
    return k * PERIOD_US + float(np.interp(t - k * DUR, _TT, _LL))


def lab_inv(L):
    k = math.floor(L / PERIOD_US)
    return k * DUR + float(np.interp(L - k * PERIOD_US, _LL, _TT))


# ---- the rain: other muons from other showers (illustrative positions; true speeds and decay statistics) --------
HERO_X = 440.0
DET_X = HERO_X


def _rain():
    rng = np.random.default_rng(23)
    out = []
    n = 64
    for i in range(n):
        b = PERIOD_US * (i + rng.uniform(0.1, 0.9)) / n                       # evenly spread birth times
        while True:
            x = rng.uniform(70, 1060)
            if abs(x - HERO_X) > 90:
                break
        hb = rng.uniform(9.0, 17.5)
        g = float(np.exp(rng.uniform(np.log(5), np.log(70))))
        life = float(rng.exponential(TAU_US))                                 # proper lifetime, µs
        th = math.radians(rng.normal(0, 9))
        hd = hb - V * math.cos(th) * g * life                                  # decay altitude
        if hd < 0 and abs(x - DET_X) < 170:                                    # keep the detector for the hero
            hd = max(hd, 0.6)
        out.append({"b": b, "x": x, "hb": hb, "g": g, "life": life, "th": th, "hd": hd, "seed": i})
    # two scripted neighbours decay close beside the hero (tension mid-fall): born with it, die at set altitudes
    for k, (h_die, dx) in enumerate(((7.9, 118.0), (4.3, -104.0))):
        out.append({"b": 0.0, "x": HERO_X + dx, "hb": H0 - 0.35 - 0.2 * k, "g": 20.0, "life": 0.0, "th": 0.0,
                    "hd": h_die, "seed": 100 + k})
    return out


RAIN = _rain()


def rain_state(t):
    """[(x, h, alive, birth_L, m)] for every rain muon copy whose life overlaps reel time t (positions at t)."""
    L = lab(t)
    res = []
    for m in RAIN:
        span = (m["hb"] - max(m["hd"], 0)) / (V * math.cos(m["th"]))         # Earth µs from birth to decay/ground
        for k in (-1, 0, 1):
            b = m["b"] + k * PERIOD_US
            if not (b - 0.5 <= L <= b + span + 25):                            # 25 µs: let the decay sparks fade
                continue
            res.append((m, b, span))
    return L, res


# ---- camera: (zoom z, altitude at screen centre). screen_y = 960 + (h_c - h) * S * z; screen_x = HERO_X + (x - HERO_X) * z
S = 1000.0 / H0                                   # px per km at z = 1: the whole column, 15 km = 1000 px
POSE_TOP = (4.5, H0, 610.0)                       # (z, anchor altitude, anchor screen y)
POSE_FULL = (0.93, H0, 520.0)                     # 15 km at y 520, sea level at y 1450
POSE_GROUND = (3.0, 0.0, 1400.0)
TRACK_Y = 760.0


def _hc(z, ha, ya):
    return ha - (960.0 - ya) / (S * z)


def _ss(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def _mix(p, q, u):
    (z0, h0), (z1, h1) = p, q
    s = _ss(u)
    return (math.exp(math.log(z0) * (1 - s) + math.log(z1) * s), h0 * (1 - s) + h1 * s)


def camera(t):
    """(z, h_c). Every move eases in and out; the end pose is the start pose."""
    t = t % DUR
    zt = POSE_TOP[0]
    p_top = lambda tt: ((zt * (1 + 0.035 * min(tt, 2.6) / 2.6)), _hc(zt * (1 + 0.035 * min(tt, 2.6) / 2.6), H0, POSE_TOP[2]))
    p_track = lambda tt: (3.6 - 0.25 * _ss((tt - 4.6) / 11.2), None)
    def track(tt):
        z = p_track(tt)[0]
        return (z, _hc(z, hero_h(tt), TRACK_Y))
    def ground(tt):
        z = POSE_GROUND[0] * (1 + 0.05 * _ss((tt - 17.8) / 1.5))
        return (z, _hc(z, 0.0, POSE_GROUND[2]))
    full = (POSE_FULL[0], _hc(POSE_FULL[0], H0, POSE_FULL[2]))
    if t < 2.6:
        return p_top(t)
    if t < 4.6:
        return _mix(p_top(t), track(t), (t - 2.6) / 2.0)
    if t < 15.8:
        return track(t)
    if t < 17.8:
        return _mix(track(t), ground(t), (t - 15.8) / 2.0)
    if t < 19.3:
        return ground(t)
    if t < 20.5:
        return _mix(ground(t), full, (t - 19.3) / 1.2)
    if t < 20.8:
        return full
    end = (zt, _hc(zt, H0, POSE_TOP[2]))
    return _mix(full, end, (t - 20.8) / 1.2)


def to_screen(t, x, h, cam=None):
    z, hc = cam or camera(t)
    return HERO_X + (x - HERO_X) * z, 960.0 + (hc - h) * S * z


# ---- words ------------------------------------------------------------------------------------------------------
# (t0, t1, [line1, line2], colour of line 2). The frame-0 line returns before the seam.
HEAD = [(-1.0, 2.92, ["It shouldn't", "reach the ground."], "INK"),
        (2.92, 5.7, ["It should", "be dead."], "ROSE"),
        (6.0, 17.5, ["Will it reach", "the ground?"], "INK"),
        (18.25, 21.2, ["Its clock", "runs slow."], "AMBER"),
        (21.5, DUR + 1.0, ["It shouldn't", "reach the ground."], "INK")]
SUB = [(0.6, 2.9, "A muon. Lives 2.2 µs.")]
LINE_LABEL = (1.2, 3.6)
LINE_LABEL2 = (19.9, 20.85)      # again in the full-column shot                 # "SHOULD DIE HERE / after 660 m" beside the dashed line
LINE_SHOW = (1.05, 20.8)                # the dashed line itself (also in the full-column payoff shot)
PANEL = (0.35, 19.25)                   # the readout panel riding with the muon
OWN_REVEAL = 18.2                       # its own clock appears
PRIMARY_IN = 0.40                       # the cosmic ray streaks in over the last 0.4 s before frame 0
TRAIL_FADE = (20.8, 21.85)              # the hero's trail fades during the push-in, gone before the seam

# ---- beat events -----------------------------------------------------------------------------------------------


def events():
    ev = [("impact", 0.0), ("line", T_LINE)]
    ev += [(f"km{14 - i}", T_KM0 + i) for i in range(14)]
    ev += [("land", T_LAND)]
    return ev


def main():
    ev = events()
    cuts = [t for _, t in ev]
    (HERE / "cuts.json").write_text(json.dumps({"source": "own 120 BPM grid (timeline.py)", "bpm": BPM,
                                                "names": [n for n, _ in ev], "cuts": cuts}, indent=1))
    print(f"gamma {GAMMA:.2f}, E = {GAMMA * M_MUON_MEV / 1000:.2f} GeV, die after {DIE_KM * 1000:.0f} m, "
          f"Earth {EARTH_US:.2f} µs = {EARTH_US / TAU_US:.1f} lifetimes, own {OWN_US:.2f} µs = {OWN_US / TAU_US:.2f}")
    print(f"survival over 15 km: {math.exp(-OWN_US / TAU_US):.2f} with, {math.exp(-EARTH_US / TAU_US):.1e} without")
    print(f"loop period {PERIOD_US:.1f} Earth µs; clock at the line {earth_us(T_LINE):.3f} µs; {len(cuts)} cuts")


if __name__ == "__main__":
    main()
