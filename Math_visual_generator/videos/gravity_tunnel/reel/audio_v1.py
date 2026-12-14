"""Sound for the gravity_tunnel reel, all synthesized here (core/reel/synth.py voices), on timeline.py's events (cuts.json).
  build/audio_a.wav  quiet cut sounds only (the steel release clack, text ticks, the half-way snare, the finish hit,
                     the return): a trend sound attached in-app from 0:00 plays over it
  build/audio_b.wav  self-contained, 120 BPM, A minor. The release clack starts a pulse; a low whirr follows the balls'
                     true speed (loudest at half-way, 8 s, where an accelerating snare roll lands); the groove thickens
                     to 14 s, thins to ticking 16ths and a riser for the photo finish, and the dead heat at 16 s is the
                     drop (sub, A major bells). The return swing is one big whoosh into the seam, where the clack restarts
                     the race. Loops seamlessly (tails wrap round to 0:00).
   python audio.py
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[2] / "core"))
sys.path.insert(0, str(HERE))
from reel.beats import accel  # noqa: E402
from reel.synth import (SR, bell, bp, buffer, env, hp, hz, kick, loop_wrap, lp, pad, place, pluck, reverb, riser, snare,  # noqa: E402
                        sub_drop, tick, whoosh, write)
import timeline as T  # noqa: E402

DUR = T.DUR
LONG = DUR + 4.0
CUTS = json.loads((HERE / "cuts.json").read_text())
EV = list(zip(CUTS["cuts"], CUTS["kinds"]))
BEAT = T.BEAT


# ---- voices --------------------------------------------------------------------------------------------------

def clack(seed=1):
    """Steel balls let go: a bright metallic latch (inharmonic partials) over a short, deep thump."""
    r = np.random.default_rng(seed)
    n = int(SR * 0.9)
    t = np.arange(n) / SR
    metal = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in
                ((1870, 0.5, 18), (3120, 0.4, 24), (4410, 0.3, 30), (6230, 0.2, 40), (2650, 0.3, 14)))
    snap = bp(r.normal(0, 1, n), 3000, 12000) * env(n, 0.0004, 0.008)
    thump = np.sin(2 * np.pi * np.cumsum(55 + 90 * np.exp(-t / 0.03)) / SR) * env(n, 0.002, 0.22)
    return 0.55 * metal + 0.9 * snap + 0.8 * thump


def pop(seed, bright=1.0):
    """Text fading up: a soft, airy click."""
    return 0.6 * tick(seed, bright) + 0.25 * lp(tick(seed + 1, 0.6), 3000)


def finish_hit():
    n = int(SR * 3.0)
    x = np.zeros(n)
    x[:int(SR * 0.45)] += kick(77, 1.3)
    sd = sub_drop(3.0)
    x[:len(sd)] += 0.9 * sd
    crash = hp(np.random.default_rng(78).normal(0, 1, n), 4000) * env(n, 0.001, 0.9) * 0.35
    return x + crash


def speed_curve(tt):
    """|v| / v_max of every ball (all the same fraction) at audio times tt (seconds, any range)."""
    ts = np.arange(len(T.tl_json()["m"])) / T.FPS
    ms = np.array(T.tl_json()["m"])
    m = np.interp(np.mod(tt, DUR), ts, ms)
    return np.abs(np.sin(np.pi * m / T.TRIP_M))


# ---- layers ----------------------------------------------------------------------------------------------------

def cut_layer():
    buf = buffer(LONG)
    for t, k in EV:
        if k == "release":
            place(buf, clack(), t, 1.0, wrap=True)
        elif k == "text":
            place(buf, pop(int(t * 10), 1.4), t, 0.45)
        elif k == "speeds":
            place(buf, pop(41, 1.8), t, 0.5, pan=0.2)
        elif k == "mid":
            place(buf, snare(88, 0.35), t, 0.8)
            place(buf, pop(89, 2.0), t, 0.4)
        elif k == "bar":
            place(buf, pop(90, 1.2), t, 0.35, pan=-0.2)
        elif k == "approach":
            place(buf, pop(91, 2.2), t, 0.45)
        elif k == "finish":
            place(buf, finish_hit(), t, 1.0)
            place(buf, pop(92, 2.4), t, 0.6)
        elif k == "return":
            place(buf, pop(93, 2.0), t, 0.4)
            place(buf, whoosh(2.6, 94, rising=True), t, 0.7)
    return buf


def bed():
    buf = buffer(LONG)
    tt = np.arange(len(buf)) / SR
    beats = np.arange(0, DUR, BEAT)
    # the groove: kicks from 0.5 s (soft) to the photo finish; hats 8ths from 4 s, 16ths 12-14 s; snares on 2 & 4 from 8 s
    for i, b in enumerate(beats):
        if 0.5 <= b < 14.0:
            place(buf, kick(600 + i, 0.8), b, 0.22 if b < 4 else 0.3)
        if 8.0 < b < 14.0 and i % 4 in (1, 3):
            place(buf, snare(700 + i, 0.2), b, 0.18)
        if 19.4 <= b < DUR and i % 2 == 0:
            place(buf, kick(800 + i, 0.7), b, 0.16)
    for i, h in enumerate(np.arange(4.0, 12.0, BEAT / 2)):
        if not any(abs(h - c) < 0.03 for c in CUTS["cuts"]):
            place(buf, hp(tick(900 + i, 1.6), 6000), h, 0.06, pan=0.35)
    for i, h in enumerate(np.arange(12.0, 16.0, BEAT / 4)):           # 16ths: the clock racing to the line
        if not any(abs(h - c) < 0.03 for c in CUTS["cuts"]):
            place(buf, hp(tick(950 + i, 1.8), 6500), h, 0.045 + 0.05 * (h - 12) / 4, pan=-0.3)
    # the half-way roll: an accelerating snare roll from 6 s into the hit at 8 s
    for j, h in enumerate(accel(6.0, T.MID, 20, 2.2)):
        place(buf, snare(1000 + j, 0.12), h, 0.04 + 0.14 * (j / 20) ** 2)
    # bass + chords: Am F C G per bar to the line, A major after the drop
    prog = [(45, [57, 60, 64]), (41, [57, 60, 65]), (48, [55, 60, 64]), (43, [55, 59, 62])]
    for bar in range(int(T.FINISH / T.BAR)):
        root, chord = prog[bar % 4]
        t0 = bar * T.BAR
        for k8 in range(8):
            tb = t0 + k8 * BEAT / 2
            if tb < 2.0 or tb >= 14.0:
                continue
            place(buf, lp(pluck(hz(root), 0.4, bright=0.6), 700), tb, 0.2 if k8 % 2 == 0 else 0.12)
        place(buf, pad(chord, t0, t0 + T.BAR, LONG, cutoff=1500, gain=0.03), 0, 1.0 if t0 >= 2.0 else 0.6)
    place(buf, pad([57, 61, 64, 69], T.FINISH, T.TL["ret"] + 0.6, LONG, cutoff=2200, gain=0.05), 0, 1.0)
    for j, nn in enumerate([69, 73, 76, 81]):
        place(buf, bell(hz(nn), 3.0), T.FINISH + 0.09 + 0.06 * j, 0.11)
    # the balls: a low whirr that follows their true speed (all the same fraction of top speed)
    v = speed_curve(tt)
    noise = np.random.default_rng(5).normal(0, 1, len(tt))
    whirr = bp(noise, 120, 900) * 0.35 + np.sin(2 * np.pi * np.cumsum(70 + 150 * v) / SR) * 0.25
    buf += (whirr * v ** 1.6 * 0.22)[:, None]
    # motion + tension
    place(buf, whoosh(1.6, 41), 3.4, 0.35, pan=-0.2)
    place(buf, whoosh(1.6, 42, rising=False), 9.4, 0.35, pan=0.2)
    place(buf, riser(2.0, 9, 2.2), T.FINISH - 2.06, 1.0)                 # ends just before the hit, so the hit cuts clean
    place(buf, riser(2.4, 11, 1.4), DUR - 2.46, 1.0)                        # the return swing builds into the next release
    return buf


def main():
    a = cut_layer()
    b = reverb(a + bed(), secs=2.2, wet=0.2)
    a = reverb(a, secs=1.2, wet=0.1)
    write(HERE / "build/audio_a.wav", loop_wrap(a, DUR), drive=3.0)          # sparse, peaky hits: firmer soft-clip so -24 LUFS fits under -6 dBTP
    write(HERE / "build/audio_b.wav", loop_wrap(b, DUR))


if __name__ == "__main__":
    main()
