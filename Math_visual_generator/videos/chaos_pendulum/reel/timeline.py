"""The reel's clock: which simulated instant each video frame shows (s(t)), the camera, the beat events and the text.
Shared by scene.py (picture), audio.py (sound) and verify.py. 120 BPM, 20 s = 10 bars, 1080x1920 @ 60 fps.

  0 s        hook: "THERE ARE 1,000 PENDULUMS HERE" over what looks like ONE white pendulum (all 1,000 coincide)
  bars 1-2   0-4 s     playback ~2.6x, tick-tock on every beat; from 1.5 s the camera starts orbiting and the white
                       pendulum opens into a rainbow stack: 1,000 planes on one axle
  bar 3      4 s       snare: the first hairline split at the tip; time eases into bullet time
  bars 3-6   4-12 s    bullet time, slowing towards the fork; the fan widens; riser over bars 5-6
  bar 7      12 s      the drop = the fork: the upper arms stall near the top together and the crowd splits both ways.
                       Playback snaps back to ~1.35x: full chaos
  bars 7-9   12-18 s   chaos; the open question
  bar 10     18-20 s   tape stop, then the same simulation run backwards (the equations are time-reversible) back to
                       the release instant, where every pendulum is at rest: the loop seam is a natural turning point

Playback speed changes are retiming only: every frame shows the true simulated state at s(t).
   python timeline.py      write cuts.json (the beat events) and print the key instants
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.interpolate import CubicHermiteSpline

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import sim  # noqa: E402

DUR, FPS, BPM = 20.0, 60, 120.0
BEAT, BAR = 60 / BPM, 240 / BPM
T_SPLIT, T_DROP, T_STOP = 4.0, 12.0, 18.0
T_ORBIT = 1.5
T_TURN = T_STOP + 0.15
HAIR_L = 0.006            # tip spread (in arm lengths) that reads as the first hairline (~1.4 px at 1080 wide)
V_CHAOS = 1.35
DT = 1e-4


def _first(cond_fn, lo, hi, step=1 / 600):
    for s in np.arange(lo, hi, step):
        if cond_fn(s):
            return float(s)
    raise ValueError("event not found")


def _tip_spread(s):
    a1, a2 = sim.angles(s)
    _, _, tx, ty = sim.tips(a1, a2)
    return float(np.hypot(np.ptp(tx), np.ptp(ty)))


def _key_instants():
    s_hair = _first(lambda s: _tip_spread(s) >= HAIR_L, 9.0, 12.0)
    # the fork: the crowd's upper arms stall together near the top (the turning point of their mean angle, while
    # the crowd is still within a few degrees); straight after it they fall both ways
    ss = np.arange(13.5, 14.1, 1 / 600)
    m = np.array([np.mean(sim.angles(s)[0]) for s in ss])
    s_fork = float(ss[np.argmin(m)])
    return s_hair, s_fork


S_HAIR, S_FORK = _key_instants()
V_OPEN = S_HAIR / T_SPLIT


def _smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def _speed_build(t, v1):
    """Bars 5-12: ease from V_OPEN into bullet time (over 1.2 s), then keep slowing (exponentially, to 0.3 of v1) as
    the fork approaches. Linear in v1, so v1 is solved exactly."""
    e = _smooth((t - T_SPLIT) / 1.2)
    slow = v1 * 0.3 ** np.clip((t - 9.2) / (T_DROP - 9.2), 0, 1)
    return V_OPEN * (1 - e) + slow * e


def _build_table():
    t = np.arange(0, T_STOP + DT / 2, DT)
    tb = t[(t >= T_SPLIT) & (t < T_DROP)]
    # solve v1 so that the fork lands exactly on the drop
    i0 = np.trapz(_speed_build(tb, 0.0), dx=DT)
    i1 = np.trapz(_speed_build(tb, 1.0), dx=DT) - i0
    v1 = (S_FORK - S_HAIR - i0) / i1
    v = np.where(t < T_SPLIT, V_OPEN, np.where(t < T_DROP, _speed_build(t, v1), 0.0))
    # the drop: playback snaps to chaos speed within 0.12 s
    k = (t >= T_DROP)
    v[k] = _speed_build(np.full(k.sum(), T_DROP - 1e-9), v1) + (V_CHAOS - _speed_build(T_DROP - 1e-9, v1)) * _smooth((t[k] - T_DROP) / 0.12)
    s = np.concatenate([[0.0], np.cumsum((v[1:] + v[:-1]) / 2 * DT)])
    # exact pins (removes the tiny quadrature drift): s(T_SPLIT) = S_HAIR, s(T_DROP) = S_FORK
    return t, s, v, v1


_T, _S, _V, V1 = _build_table()
S_STOP = float(_S[-1])
# bar 15: tape stop, the reversal (s keeps climbing 0.1 s, stalls), rewind through chaos, the fold-back slows down so
# the crowd is seen merging, then the single pendulum races back and lands at rest on the release instant
_RK = np.array([T_STOP, T_TURN, T_STOP + 0.55, T_STOP + 1.35, DUR])
_RS = np.array([S_STOP, S_STOP + 0.1, S_FORK + 0.75, S_HAIR, 0.0])
_RV = np.array([V_CHAOS, 0.0, -10.0, -10.0, 0.0])
_REW = CubicHermiteSpline(_RK, _RS, _RV)


def s_of(t):
    """Simulated time shown at video time t (periodic, period DUR)."""
    t = float(t) % DUR
    if t < T_STOP:
        return float(np.interp(t, _T, _S))
    return float(_REW(t))


def speed(t):
    t = float(t) % DUR
    return float(np.interp(t, _T, _V)) if t < T_STOP else float(_REW(t, 1))


# rewind inverse on its decreasing part, for the afterglow of the path just retraced
_TR = np.linspace(T_TURN, DUR, 4000)
_SR = _REW(_TR)


def t_rewound(u):
    """Video time at which the rewind passed sim time u (u <= S_STOP + 0.1)."""
    return np.interp(-np.asarray(u), -_SR, _TR)


# ---- camera ----------------------------------------------------------------------------------------------------
# az/el in degrees, dist relative to the frame-0 distance. Zero velocity at the seam (0 = 30 s).

_OX = np.linspace(0, 1, 2001)
_OW = _smooth(_OX / 0.06) * (1 - _OX) ** 2.2          # orbit speed: a quick (soft) start, easing out into the drop
_OC = np.concatenate([[0], np.cumsum((_OW[1:] + _OW[:-1]) / 2)])
_OC /= _OC[-1]


def camera(t):
    t = float(t) % DUR
    push = 0.06 * _smooth(t / T_ORBIT)
    o = float(np.interp((t - T_ORBIT) / (T_DROP - T_ORBIT), _OX, _OC))
    az = 38.0 * o
    el = 13.0 * o
    dist = 1.0 - push + 0.13 * o
    if t >= T_DROP:
        c = _smooth((t - T_DROP) / (T_STOP - T_DROP))
        az, el, dist = 38.0 + 5.0 * c, 13.0 - 1.5 * c, 1.07 + 0.07 * c
    if t >= T_STOP:
        r = _smooth((t - T_STOP) / (DUR - T_STOP))
        az, el, dist = (43.0 * (1 - r), 11.5 * (1 - r), 1.14 + (1.0 - 1.14) * r)
    return az, el, dist


# ---- beat events (cuts.json): every sound the picture is cut to ---------------------------------------------------

def events():
    ev = []
    for i in range(int(T_SPLIT / BEAT)):
        ev.append((i * BEAT, "tick" if i % 2 == 0 else "tock"))
    ev.append((T_SPLIT, "snare"))
    for b in np.arange(T_SPLIT + BAR, T_DROP, BAR):
        ev.append((float(b), "pulse"))          # one low pulse per bar through bullet time
    ev.append((T_DROP, "drop"))
    for i in range(1, int((T_STOP - T_DROP) / BEAT)):
        ev.append((T_DROP + i * BEAT, "beat"))
    ev.append((T_STOP, "stop"))
    return [(round(t, 4), k) for t, k in ev]


# ---- on-screen text (video seconds) -----------------------------------------------------------------------------
TEXT = {
    "hook": (DUR - 0.75, T_SPLIT - 0.3),   # THERE ARE 1,000 / PENDULUMS HERE: spans the seam, so it is in frame 0
    "hud": (0.4, T_DROP - 0.3),            # WAIT FOR IT... / live average gap between neighbours ("0.000000001 deg APART")
    "q": (T_DROP + 0.9, T_STOP - 0.15),    # WHY CAN'T ANYONE / FORECAST THIS?
    "cta": (T_DROP + 1.9, T_STOP - 0.15),  # -> FULL VIDEO
}


def write_cuts():
    sys.path.insert(0, str(HERE.parents[2] / "core"))
    from reel.beats import write_cuts as wc
    ev = events()
    wc(HERE / "cuts.json", [t for t, _ in ev], "own 120 BPM grid (no trend sound measured)", bpm=BPM,
       kinds=[k for _, k in ev], s_hair=round(S_HAIR, 4), s_fork=round(S_FORK, 4))


if __name__ == "__main__":
    write_cuts()
    print(f"hairline at sim {S_HAIR:.3f} s (video {T_SPLIT}), fork at sim {S_FORK:.3f} s (video {T_DROP}); "
          f"opening speed {V_OPEN:.3f}x, bullet time {V1:.3f}x -> {0.3 * V1:.3f}x, chaos {V_CHAOS}x, sim at stop {S_STOP:.2f} s")
    for t in (0, 1.5, 3, 4, 5, 7, 9, 11, 11.9, 12, 14, 16, 18, 18.15, 18.55, 19, 19.35, 19.7, 19.9, 20):
        print(f"t {t:6.2f}  s {s_of(t):7.3f}  v {speed(t):7.3f}  cam {tuple(round(c, 2) for c in camera(t))}")
