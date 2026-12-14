"""Sound for the solar_motion reel, all synthesized here, on timeline.py's beat events (cuts.json).
  build/audio_a.wav  quiet cut sounds only (the hit, the gear shifts, the jumps, the month ticks, June/December, the
                     payoff): a trend sound attached in-app from 0:00 plays over it
  build/audio_b.wav  self-contained, 120 BPM, E minor -> G major on each June: the frame-0 hit; an engine voice whose
                     pitch IS the needle (it revs on each jump, swings with the months, drains on the dive back);
                     a mechanical clunk per gear shift; a bigger hit per step; whooshes on every camera move; a pulse
                     through the ride with a tick per month whose pitch follows the speed; a gold bell chord on June,
                     a low sigh on December; the drop on the payoff; a riser into the seam (tails wrap round it)
   python audio.py
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[2] / "core"))
sys.path.insert(0, str(HERE))
from reel.synth import (SR, air, bell, buffer, env, hp, hz, kick, loop_wrap, lp, pad, place, pluck, reverb, riser,  # noqa: E402
                        snare, sub_drop, tick, whoosh, write)
import timeline as T  # noqa: E402

DUR = T.DUR
CUTS = json.loads((HERE / "cuts.json").read_text())
EV = list(zip(CUTS["cuts"], CUTS["names"]))
LONG = DUR + 4.0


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


def gold():
    """June: a bright G major add9 bell chord"""
    chord = sum(bell(hz(m), 2.6) for m in (67, 71, 74, 81)) / 4
    return mix((0.8, kick(40, 1.0)), (0.6, chord), (0.4, tick(41, 1.8)))


def sigh():
    """December: a low, soft falling tone"""
    n = int(SR * 1.0)
    t = np.arange(n) / SR
    f = hz(40) * (1 - 0.06 * t)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.02, 0.35)
    return mix((0.6, kick(50, 0.7)), (0.5, x), (0.3, tick(51, 0.8)))


def payoff():
    chord = sum(bell(hz(m), 3.2) for m in (55, 59, 62, 67, 71)) / 5                # G major: fastest in June
    return mix((1.0, kick(60, 1.5)), (0.6, snare(61, 0.45)), (1.0, sub_drop(3.0)), (0.55, chord), (0.6, tick(62, 1.8)),
               (0.3, air(2.0, 63)))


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
            place(buf, kick(70, 1.0), t, 0.6)
        elif name == "month":
            place(buf, month_tick(t), t, 0.45, pan=0.2)
        elif name == "june":
            place(buf, gold(), t, 0.9)
        elif name == "december":
            place(buf, sigh(), t, 0.8)
        elif name == "payoff":
            place(buf, payoff(), t, 1.0)
    place(buf, clunk(99), T.SHIFTS[2][0], 0.45)                    # the gear down on the dive back
    return buf


def engine():
    """the needle's voice: pitch follows the dial position; loud while the needle moves, a quiet hum otherwise"""
    n = int(SR * LONG)
    ctl = np.arange(0, LONG, 1 / 500)
    u = np.array([T.gauge_u(min(x, DUR - 1e-6)) if x < DUR else T.gauge_u(x - DUR) for x in ctl])
    du = np.abs(np.gradient(u, 1 / 500))
    amp = np.clip(0.05 + 0.9 * np.tanh(du * 1.5), 0, 1) * (0.25 + 0.75 * np.clip(u * 1.3, 0, 1))
    amp = np.convolve(amp, np.ones(25) / 25, mode="same")
    tt = np.arange(n) / SR
    u_a = np.interp(tt, ctl, u)
    a_a = np.interp(tt, ctl, amp)
    f = 46 * 2 ** (2.6 * np.clip(u_a, 0, 1.05))
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = sum(np.sin(k * ph) / k ** 1.1 for k in range(1, 9))         # a soft saw
    x = lp(x, 1600) * a_a
    r = np.random.default_rng(80)
    grit = lp(r.normal(0, 1, n), 900) * a_a * 0.12
    return (x + grit) * 0.16


def bed():
    buf = buffer(LONG)
    tt = np.arange(len(buf)) / SR
    eng = engine()
    place(buf, eng, 0.0, 1.0)
    # the ride's groove: kick on the beat, 8th hats, a bass pulse on the root (E minor, G major in June)
    for i, b in enumerate(np.arange(T.T_RIDE, 20.0, T.BEAT)):
        place(buf, kick(600 + i, 0.75), b, 0.30)
        if i % 4 in (1, 3):
            place(buf, snare(700 + i, 0.18), b, 0.12)
        mo = T.month_now(b).month
        root = 43 if mo in (5, 6, 7) else 40
        place(buf, lp(pluck(hz(root), 0.45, bright=0.5), 700), b, 0.26)
    for i, b in enumerate(np.arange(T.T_RIDE, 20.0, T.BEAT / 2)):
        place(buf, hp(tick(800 + i, 1.6), 6000), b, 0.05 if i % 2 else 0.07, pan=-0.3)
    # pads: E minor under everything, G major on each June, back to E minor before the seam
    em = pad([52, 55, 59, 64], 0, LONG, LONG, cutoff=1200, gain=0.035)
    gm = pad([55, 59, 62, 67], 0, LONG, LONG, cutoff=1500, gain=0.04)
    wg = np.clip(np.maximum(np.interp(tt, [11.9, 12.1, 12.5, 12.9], [0, 1, 1, 0]),
                            np.interp(tt, [17.9, 18.1, 20.0, 20.8], [0, 1, 1, 0])), 0, 1)
    place(buf, em * (1 - wg) * (0.6 + 0.4 * np.clip((tt - 8.0) / 1.0, 0, 1)) + gm * wg, 0, 1.0)
    # camera moves: the pull-backs, the dive into the ride, the dive back into Earth (a riser into the seam)
    place(buf, whoosh(1.4, 41, rising=False), 1.6, 0.5, pan=-0.2)
    place(buf, whoosh(1.6, 42, rising=False), 4.4, 0.55, pan=0.2)
    place(buf, whoosh(1.3, 43), 7.2, 0.5)
    place(buf, whoosh(2.0, 44), 20.0, 0.55)
    place(buf, riser(2.0, 9, 1.6), 20.0, 0.8)
    place(buf, riser(1.4, 10, 1.4), 16.6, 0.6)                    # into the payoff
    return buf


def main():
    a = cut_layer()
    b = reverb(a + bed(), secs=2.2, wet=0.22)
    a = reverb(a, secs=1.2, wet=0.1)
    hold = (int(SR * 17.6), int(SR * 18.0))                        # a breath before the drop
    b[hold[0]:hold[1]] *= (1 - 0.6 * np.linspace(0, 1, hold[1] - hold[0]) ** 0.5)[:, None]
    write(HERE / "build/audio_a.wav", loop_wrap(a, DUR))
    write(HERE / "build/audio_b.wav", loop_wrap(b, DUR))
    print("build/audio_a.wav, build/audio_b.wav")


if __name__ == "__main__":
    main()
