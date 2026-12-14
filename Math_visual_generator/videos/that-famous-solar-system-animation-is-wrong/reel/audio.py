"""Sound for the solar_motion reel (v2), all synthesized here, on timeline.py's beat events (cuts.json).
  build/audio_b.wav  the mix, 120 BPM, E minor -> G major on the payoff: the frame-0 hit; an engine voice whose pitch IS
                     the needle (it revs on each jump, swings with the months, bounces off the rev limiter in the red
                     zone); a mechanical clunk per gear shift; a bigger hit per step; whooshes on the camera moves; a
                     groove through the ride with a tick per month whose pitch follows the speed; a low sigh on
                     December; a riser and a breath into the payoff; the drop with a gold chord; a resolving final
                     chord on the landing (16 s), still ringing at the hard cut back to frame 0
  build/audio_a.wav  the cut sounds alone (used by verify.py's onset check; not exported)
   python audio.py
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[2] / "core"))
sys.path.insert(0, str(HERE))
from reel.synth import (SR, air, bell, buffer, env, hp, hz, kick, lp, pad, place, pluck, reverb, riser,  # noqa: E402
                        snare, sub_drop, tick, whoosh, write)
import timeline as T  # noqa: E402

DUR = T.DUR
CUTS = json.loads((HERE / "cuts.json").read_text())
EV = list(zip(CUTS["cuts"], CUTS["names"]))
LONG = DUR + 3.0


def mix(*parts):
    parts = [p if isinstance(p, tuple) else (1.0, p) for p in parts]
    out = np.zeros(max(len(x) for _, x in parts))
    for g, x in parts:
        out[: len(x)] += g * x
    return out


def tone(f, dur, a=0.002, d=0.1):
    n = int(SR * dur)
    t = np.arange(n) / SR
    return np.sin(2 * np.pi * f * t) * env(n, a, d)


def hit0():
    """frame 0: a deep hit, a bright click (the ignition), a breath of air"""
    return mix((1.0, kick(3, 1.3)), (0.7, sub_drop(1.6)), (0.6, tick(4, 1.8)), (0.3, air(1.2, 5)))


def clunk(seed):
    """a gear shift: a dry mechanical thunk and a short metal ring"""
    n = int(SR * 0.5)
    r = np.random.default_rng(seed)
    thunk = lp(r.normal(0, 1, n), 380) * env(n, 0.001, 0.035) * 2.5
    ring = (tone(hz(88), 0.5, 0.001, 0.09) + 0.6 * tone(hz(95), 0.5, 0.001, 0.07)) * 0.25
    return mix((0.8, kick(seed, 0.6)), (1.0, thunk), (0.7, tick(seed + 1, 1.2)), (1.0, ring))


def step_hit(i):
    """each new speed: a hit with a chord that climbs a step (E minor, A minor, B minor)"""
    root = [52, 57, 59][i]
    chord = sum(bell(hz(m), 2.2) for m in (root, root + 3, root + 7, root + 12)) / 4
    return mix((1.0, kick(10 + i, 1.2)), (0.5, snare(20 + i, 0.3)), (0.7, sub_drop(1.8)), (0.32 + 0.06 * i, chord),
               (0.5, tick(30 + i, 1.5)))


def sigh():
    """December: a low, soft falling tone"""
    n = int(SR * 1.0)
    t = np.arange(n) / SR
    f = hz(40) * (1 - 0.06 * t)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.02, 0.35)
    return mix((0.6, kick(50, 0.7)), (0.5, x), (0.3, tick(51, 0.8)))


def payoff():
    """the drop: the biggest hit of the reel, a wide G major bell chord, a crash of air"""
    chord = sum(bell(hz(m), 3.4) for m in (43, 55, 59, 62, 67, 71, 74)) / 6
    n = int(SR * 2.2)
    crash = hp(np.random.default_rng(63).normal(0, 1, n), 3000) * env(n, 0.002, 0.7)
    return mix((1.25, kick(60, 1.6)), (0.7, snare(61, 0.5)), (1.2, sub_drop(2.4)), (0.75, chord), (0.7, tick(62, 2.0)),
               (0.55, crash))


def land():
    """the landing: a soft low hit and a resolved G major chord that rings into the cut"""
    chord = sum(bell(hz(m), 2.6) for m in (31, 43, 50, 55, 59, 62, 67)) / 6
    return mix((0.9, kick(90, 1.1)), (0.6, sub_drop(1.6)), (0.85, chord), (0.35, tick(91, 1.2)))


def month_tick(t):
    """a month passing: a crisp tick and a blip whose pitch follows the speed (higher = faster)"""
    v = T.speed_kmh(t)
    m = 64 + 12 * (v - 779_000) / (886_000 - 779_000)
    return mix((0.7, tick(int(t * 100), 1.4)), (0.3, pluck(hz(m), 0.3, bright=1.5)))


def cut_layer():
    buf = buffer(LONG)
    steps = 0
    for t, name in EV:
        if name == "hit":
            place(buf, hit0(), t, 1.0)
        elif name.startswith("shift"):
            place(buf, clunk(int(t * 10)), t, 0.7)
        elif name.startswith("jump"):
            steps += 1
            place(buf, step_hit(steps), t, 0.9)
        elif name == "ride":
            place(buf, clunk(85), t, 0.7)                     # the shift into the fine gear
            place(buf, kick(70, 1.0), t, 0.6)
        elif name in ("month", "creep"):
            place(buf, month_tick(t), t, 0.45 if name == "month" else 0.6, pan=0.2)
        elif name == "december":
            place(buf, month_tick(t), t, 0.45, pan=0.2)
            place(buf, sigh(), t, 0.8)
        elif name == "payoff":
            place(buf, payoff(), t, 1.0)
        elif name == "land":
            place(buf, land(), t, 0.85)
    return buf


def engine():
    """the needle's voice: pitch follows the dial position; loud while the needle moves, a quiet hum otherwise.
    In the red zone it bounces off the rev limiter (a ~16 Hz stutter) until the payoff releases it."""
    n = int(SR * LONG)
    ctl = np.arange(0, LONG, 1 / 500)
    u = np.array([T.gauge_u(min(x, DUR - 1e-6)) for x in ctl])
    du = np.abs(np.gradient(u, 1 / 500))
    amp = np.clip(0.05 + 0.9 * np.tanh(du * 1.5), 0, 1) * (0.25 + 0.75 * np.clip(u * 1.3, 0, 1))
    ride = (ctl >= T.T_RIDE) & (ctl < T.T_PAY)
    amp[ride] = np.maximum(amp[ride], 0.32 + 0.5 * np.clip(u[ride], 0, 1))      # it keeps singing through the ride
    after = ctl >= T.T_PAY
    amp[after] = 0.42 * np.exp(-(ctl[after] - T.T_PAY) / 0.9) + 0.06              # released: settles to a purr
    amp = np.convolve(amp, np.ones(25) / 25, mode="same")
    tt = np.arange(n) / SR
    u_a = np.interp(tt, ctl, u)
    a_a = np.interp(tt, ctl, amp)
    red = np.clip((u_a - T.RED_FROM[3]) / 0.02, 0, 1) * (tt >= T.T_RIDE + 1) * (tt < T.T_PAY)
    limiter = 1 - red * 0.75 * (np.sin(2 * np.pi * 16 * tt) > 0.2)
    a_a = a_a * lp(limiter, 120)
    f = 46 * 2 ** (2.6 * np.clip(u_a, 0, 1.05))
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = sum(np.sin(k * ph) / k ** 1.1 for k in range(1, 9))         # a soft saw
    x = (lp(x, 1600) * (1 - red) + lp(x, 3000) * red) * a_a      # brighter, harsher in the red
    r = np.random.default_rng(80)
    grit = lp(r.normal(0, 1, n), 900) * a_a * (0.12 + 0.18 * red)
    return (x + grit) * 0.16


def bed():
    buf = buffer(LONG)
    tt = np.arange(len(buf)) / SR
    place(buf, engine(), 0.0, 1.0)
    # the ride's groove: kick on the beat, 8th hats, a bass pulse on the root (E minor); it stops for the breath
    for i, b in enumerate(np.arange(T.T_RIDE, T.T_PAY - 0.01, T.BEAT)):
        place(buf, kick(600 + i, 0.75), b, 0.30)
        if i % 4 in (1, 3):
            place(buf, snare(700 + i, 0.18), b, 0.12)
        place(buf, lp(pluck(hz(40), 0.45, bright=0.5), 700), b, 0.26)
    for i, b in enumerate(np.arange(T.T_RIDE, T.T_PAY - 0.3, T.BEAT / 2)):
        place(buf, hp(tick(800 + i, 1.6), 6000), b, 0.05 if i % 2 else 0.07, pan=-0.3)
    # after the drop: a half-time groove in G for one bar, then the landing chord rings alone
    for i, b in enumerate(np.arange(T.T_PAY + T.BEAT, T.T_LAND - 0.01, T.BEAT)):
        place(buf, kick(650 + i, 0.6), b, 0.22)
        place(buf, lp(pluck(hz(43), 0.45, bright=0.6), 800), b, 0.24)
    # pads: E minor under everything, G major from the payoff to the end
    em = pad([52, 55, 59, 64], 0, LONG, LONG, cutoff=1200, gain=0.035)
    gm = pad([55, 59, 62, 67], 0, LONG, LONG, cutoff=1600, gain=0.05)
    wg = np.clip(np.interp(tt, [T.T_PAY - 0.05, T.T_PAY + 0.1], [0, 1]), 0, 1)
    place(buf, em * (1 - wg) * (0.6 + 0.4 * np.clip((tt - 8.0) / 1.0, 0, 1)) + gm * wg, 0, 1.0)
    # camera moves, and the riser into the payoff
    place(buf, whoosh(1.4, 41, rising=False), 1.6, 0.5, pan=-0.2)
    place(buf, whoosh(1.6, 42, rising=False), 4.4, 0.55, pan=0.2)
    place(buf, whoosh(1.3, 43), 7.2, 0.5)
    place(buf, riser(1.5, 10, 1.6), T.T_PAY - 1.5, 0.75)
    place(buf, whoosh(0.7, 45), T.T_PAY - 0.05, 0.45)            # the punch-in
    return buf


def finish(x):
    """cut to the reel's length (a hard loop: frame 0 opens on its own hit), with a 15 ms fade against a click"""
    x = x[: int(SR * DUR)].copy()
    nf = int(SR * 0.015)
    x[-nf:] *= np.linspace(1, 0, nf)[:, None]
    return x


def main():
    a = cut_layer()
    b = reverb(a + bed(), secs=2.2, wet=0.22)
    hold = (int(SR * (T.T_PAY - 0.25)), int(SR * T.T_PAY))       # a breath before the drop
    b[hold[0]:hold[1]] *= (1 - 0.65 * np.linspace(0, 1, hold[1] - hold[0]) ** 0.5)[:, None]
    write(HERE / "build/audio_a.wav", finish(reverb(a, secs=1.2, wet=0.1)))
    write(HERE / "build/audio_b.wav", finish(b))
    print("build/audio_b.wav (+ audio_a.wav for the onset check)")


if __name__ == "__main__":
    main()
