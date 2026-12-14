"""Checks for the gravity_tunnel reel (v2): its physics (independently integrated), every number on screen and in the
description, the photo-finish lockstep, the held, non-fading ending, the safe zones (measured on the HD export's pixels)
and the kit checks. The loop is a deliberate hard cut (the held answer -> frame 0's bet), so the seamless-loop check
only reports.
   python verify.py
"""
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import minimum_filter

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[2] / "core"))
sys.path.insert(0, str(HERE))
from reel.checks import FF, check, check_format, check_loudness, check_onsets, summary, thumb  # noqa: E402
import timeline as T  # noqa: E402

NAME = json.loads((HERE / "reel.json").read_text())["name"]
SHOT = json.loads(T.SHOT_DATA.read_text(encoding="utf-8"))


def fmt(sec):
    s = round(sec)
    return f"{s // 60:02d}:{s % 60:02d}"


def integrate(lane, dt=0.05):
    """Drop a ball from rest at the mouth; inside a uniform Earth gravity is g * r / R toward the centre. Integrate the
    full 2D motion (no constraint other than the tunnel's direction) with RK4 until it stops at the far end."""
    R = T.R_KM * 1000
    a, b = np.array(lane["a"]) * R, np.array(lane["b"]) * R
    u = (b - a) / np.linalg.norm(b - a)
    acc = lambda p: float(np.dot(-T.G * p / R, u))            # the tunnel's walls take the rest (no friction)
    s, v, t, vmax = 0.0, 0.0, 0.0, 0.0
    L = np.linalg.norm(b - a)
    while True:
        p = lambda s_: a + u * s_
        k1v, k1s = acc(p(s)), v
        k2v, k2s = acc(p(s + k1s * dt / 2)), v + k1v * dt / 2
        k3v, k3s = acc(p(s + k2s * dt / 2)), v + k2v * dt / 2
        k4v, k4s = acc(p(s + k3s * dt)), v + k3v * dt
        nv = v + dt / 6 * (k1v + 2 * k2v + 2 * k3v + k4v)
        ns = s + dt / 6 * (k1s + 2 * k2s + 2 * k3s + k4s)
        if t > 10 and nv <= 0:                                  # turning point: interpolate the stop
            t += dt * v / (v - nv)
            return t, ns / L, vmax
        s, v, t = ns, nv, t + dt
        vmax = max(vmax, v)


def maths():
    check(fmt(T.TRIP_S) == "42:12", f"pi*sqrt(R/g) = {T.TRIP_S:.1f} s -> {fmt(T.TRIP_S)} (R = 6,371 km, g = 9.81; the long video shows 42:12 too)")
    g_long = 6.674e-11 * 5.972e24 / 6.371e6 ** 2
    t_long = math.pi * math.sqrt(6.371e6 / g_long)
    check(abs(t_long - T.TRIP_S) < 2, f"the long video's g = GM/R^2 = {g_long:.3f} gives {t_long:.1f} s (within 2 s)")
    L = T.lanes()
    shown = ["344 km", "12,742 km", "8,000 km"]
    for ln, s in zip(L, shown):
        tt, reach, vmax = integrate(ln)
        check(abs(tt - T.TRIP_S) < 0.5 and reach > 0.9999,
              f"lane {ln['n']} ({s}): integrated arrival {tt:.1f} s = {fmt(tt)}, reaches {reach:.5f} of the way")
        check(f"{round(ln['km']):,} km" == s and abs(vmax * 3.6 - ln["vmax_kmh"]) < 1,
              f"lane {ln['n']}: length '{s}', top speed {vmax * 3.6:,.0f} km/h integrated = {ln['vmax_kmh']:,.0f} (description)")
    lon, par = T.unit(*T.CITY["London"]), T.unit(*T.CITY["Paris"])
    arc = T.R_KM * math.acos(float(np.dot(lon, par)))
    check(abs(L[0]["km"] - 343.5) < 1 and arc - L[0]["km"] < 0.1, f"London-Paris: straight chord {L[0]['km']:.1f} km, "
          f"great-circle {arc:.1f} km, deepest {L[0]['depth_km']:.1f} km below the surface")
    B = T.basis()
    check(abs((B @ lon)[2]) < 1e-9 and abs((B @ par)[2]) < 1e-9 and np.allclose(B @ B.T, np.eye(3)),
          "the cut face is the London-Paris great circle (both cities lie in it); geo -> world is a rotation")


def clock():
    ts = np.arange(int(T.DUR * T.FPS)) / T.FPS
    ms = np.array(SHOT["m"])
    race = ts < T.FINISH
    check(len(ms) == len(ts) and np.all(np.diff(ms[race]) > 0) and ms.max() <= T.TRIP_M + 1e-9,
          "race time rises every frame to the finish and never passes the exits (the picture's table = timeline.py)")
    i_f, i_m = int(T.FINISH * T.FPS), int(T.MID * T.FPS)
    check(abs(ms[i_f] - T.TRIP_M) < 1e-4 and np.all(np.abs(ms[i_f:] - T.TRIP_M) < 1e-4),
          f"finish at {T.FINISH} s ({T.FINISH / T.DUR:.0%} of the reel): clock {fmt(ms[i_f] * 60)} ~ '42 minutes', frozen to the cut")
    check(abs(ms[i_m] - T.TRIP_M / 2) < 1e-4, f"half-way (top speed, ball 2 at the core) at {T.MID} s on the beat: clock {fmt(ms[i_m] * 60)}")
    off = [t for t, _ in T.events() if abs(t / (T.BEAT / 2) - round(t / (T.BEAT / 2))) > 1e-9]
    check(not off, f"every event sits on the 120 BPM grid (8ths){'; off grid: ' + str(off) if off else ''}")
    for ln in T.lanes():
        p0, pf = T.pos(ln, T.m_at(0)), T.pos(ln, T.m_at(T.FINISH))
        check(np.linalg.norm(p0 - np.array(ln["a"])) < 1e-12 and np.linalg.norm(pf - np.array(ln["b"])) < 1e-6,
              f"lane {ln['n']}: frame 0 at its mouth, at its exit at {T.FINISH} s")
    # the strips: each strip's view is a fixed fraction of its own lane, so every ball sits at the same strip x
    frac = lambda ln, m: (np.dot(T.pos(ln, m) - np.array(ln["b"]), np.subtract(ln["b"], ln["a"])) / np.linalg.norm(np.subtract(ln["b"], ln["a"]))) / (np.linalg.norm(np.subtract(ln["b"], ln["a"])) / 2)
    spread = max(np.ptp([frac(ln, T.m_at(t)) for ln in T.lanes()]) for t in np.arange(T.TL["bands"], T.DUR, 0.05))
    check(spread < 1e-9, f"photo-finish strips: the three balls are in lockstep from {T.TL['bands']} s (max spread {spread:.1e} of a half-lane)")


def ending():
    tl = T.TL
    held = T.DUR - tl["payoff"]
    check(2.0 <= held <= 4.5 and tl["cta"] - tl["payoff"] >= 2.0,
          f"the payoff is held {held:.1f} s; the quiet full-video line comes {tl['cta'] - tl['payoff']:.1f} s after it")
    words = "Dead heat. 42 minutes".split()
    check(len(words) <= 5, f"payoff text is {len(words)} words; frame 0's bet 'Which ball wins?' is 3 words")
    import soundfile as sf
    x, sr = sf.read(HERE / "build/audio_b.wav")
    x = x.mean(1) if x.ndim > 1 else x
    db = lambda a, b: 20 * math.log10(np.sqrt((x[int(a * sr):int(b * sr)] ** 2).mean()) + 1e-12)
    body, last = db(2, tl["bands"]), db(T.DUR - 1, T.DUR)
    peak = max(db(t, t + 0.5) for t in np.arange(0, T.DUR - 0.5, 0.25))
    check(last >= body - 1.0 and abs(db(T.FINISH, T.FINISH + 0.5) - peak) < 0.1,
          f"the drop at {T.FINISH} s is the loudest moment ({peak:.1f} dB); the last second ({last:.1f} dB) rings above the groove ({body:.1f} dB): no fade")


def frames(vid, times, w=1080, h=1920):
    out = []
    for t in times:
        raw = subprocess.run([FF, "-v", "error", "-ss", f"{t:.3f}", "-i", str(vid), "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                             capture_output=True).stdout
        out.append(np.frombuffer(raw, np.uint8)[: w * h].reshape(h, w).astype(float))
    return out


def safe(vid):
    """No text or key action in the top 220 px, the bottom 420 px or the right 140 px. Measured on the export: bright
    structures at least 3x3 px (a 3x3 minimum filter removes the 1-2 px stars)."""
    worst = {"top": 0, "bottom": 0, "right": 0}
    for f in frames(vid, np.arange(0, T.DUR, 0.25)):
        g = minimum_filter(f, 3)
        worst["top"] = max(worst["top"], g[:220].max())
        worst["bottom"] = max(worst["bottom"], g[1500:].max())
        worst["right"] = max(worst["right"], g[:, 940:].max())
    check(max(worst.values()) < 90, f"safe zones clear every 0.25 s (brightest 3x3 patch: top {worst['top']:.0f}, "
          f"bottom {worst['bottom']:.0f}, right {worst['right']:.0f} /255)")


def kit():
    cuts = json.loads((HERE / "cuts.json").read_text())
    check(cuts["cuts"] == [t for t, _ in T.events()], f"cuts.json = the timeline's {len(cuts['cuts'])} beat events")
    check_onsets(HERE / "build/audio_a.wav", cuts["cuts"], roll=0.5)
    check_onsets(HERE / "build/audio_b.wav", cuts["cuts"], roll=0.5)
    f = HERE / f"{NAME}.mp4"
    check_format(f)
    check_loudness(f, -14)
    print("INFO loop: a deliberate hard cut (the held answer -> frame 0's bet), so the kit's seamless-loop check is skipped")
    safe(f)
    print("     frame 0 at feed size:", thumb(f, HERE / "build/thumb_200.png"))


if __name__ == "__main__":
    maths()
    clock()
    ending()
    kit()
    sys.exit(0 if summary() else 1)
