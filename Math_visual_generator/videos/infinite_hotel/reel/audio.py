"""Sound for the infinite_hotel reel, all synthesized here (core/reel/synth.py voices), on timeline.py's events (cuts.json).
Palette: plucked strings (pizzicato, a plucked upright bass), wooden footsteps and knocks, two bells (the elevator, the
front desk). No drums but a soft low knock.
  build/audio_a.wav  quiet cut sounds only (the elevator ding, the suitcase, the stamps, the desk bell, one wooden knock
                     per hop, the drop, the sign's click): a trend sound attached in-app from 0:00 plays over it
  build/audio_b.wav  self-contained, 120 BPM, B minor -> D major on the drop. The elevator ding opens it; a pizzicato
                     ostinato and a walking plucked bass carry it; at the bell each hopping guest plucks the next note of
                     a rising pentatonic run (one note per room, 16ths), the run accelerates into a shimmer as the wave
                     races off (6-8 s), a held breath and a pull-back whoosh, then the drop: a low plucked chord, a sub,
                     bells, and the sign's NO buzzing off. The new guest's steps, NO's click and hum when it relights, the
                     groove thins to the seam (tails wrap round to 0:00).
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
from reel.synth import (SR, bell, bp, buffer, env, hp, hz, loop_wrap, lp, pad, place, pluck, reverb, riser, sub_drop,  # noqa: E402
                        tick, whoosh, write)
import timeline as T  # noqa: E402

DUR = T.DUR
LONG = DUR + 4.0
CUTS = json.loads((HERE / "cuts.json").read_text())
EV = list(zip(CUTS["cuts"], CUTS["kinds"]))
BEAT = T.BEAT
PENTA = [0, 2, 4, 7, 9]                       # D major pentatonic degrees


def mix(*xs):
    out = np.zeros(max(len(x) for x in xs))
    for x in xs:
        out[:len(x)] += x
    return out


def pent(i, base=62):
    return base + 12 * (i // 5) + PENTA[i % 5]


# ---- voices --------------------------------------------------------------------------------------------------

def pizz(midi, bright=1.0, dur=0.6):
    """A pizzicato string: the pluck plus a short bow-wood click on the attack."""
    x = pluck(hz(midi), dur, bright)
    n = int(SR * 0.02)
    click = bp(np.random.default_rng(midi).normal(0, 1, n), 2500, 9000) * env(n, 0.0003, 0.002)
    x[:n] += 0.35 * click
    return x


def upright(midi, dur=0.5):
    """A plucked upright bass: low pluck, warm, a thump of the string on the fingerboard."""
    x = lp(pluck(hz(midi), dur, bright=0.5), 900)
    n = int(SR * dur)
    t = np.arange(n) / SR
    x += 0.35 * np.sin(2 * np.pi * hz(midi) * t) * env(n, 0.004, 0.18)
    return x


def knock(seed, pitch=1.0, gain=1.0):
    """Wood: a footstep or a suitcase landing on a carpet runner over boards."""
    n = int(SR * 0.25)
    t = np.arange(n) / SR
    r = np.random.default_rng(seed)
    body = np.sin(2 * np.pi * np.cumsum(140 * pitch + 120 * pitch * np.exp(-t / 0.01)) / SR) * env(n, 0.001, 0.05)
    tap = bp(r.normal(0, 1, n), 1800 * pitch, 6500) * env(n, 0.0004, 0.006)
    return gain * (0.9 * body + 0.7 * tap)


def ding(f0=hz(81)):
    """The elevator's ding: one clean bell with a soft octave."""
    return mix(bell(f0, 2.6), 0.25 * bell(f0 * 2, 1.4))


def desk_bell():
    """The front-desk bell, struck twice."""
    n = int(SR * 2.8)
    x = np.zeros(n)
    for dt, g in ((0.0, 1.0), (0.125, 0.75)):
        b = mix(bell(hz(88), 2.6) * g, 0.2 * bell(hz(88) * 1.5, 1.2) * g)
        i = int(dt * SR)
        x[i:i + len(b)] += b[: n - i]
    return x


def stamp(seed):
    """Text landing like a rubber stamp: a soft low press with a little paper."""
    n = int(SR * 0.18)
    t = np.arange(n) / SR
    press = np.sin(2 * np.pi * np.cumsum(90 + 60 * np.exp(-t / 0.015)) / SR) * env(n, 0.001, 0.045)
    paper = bp(np.random.default_rng(seed).normal(0, 1, n), 2500, 8000) * env(n, 0.0005, 0.012)
    return 0.8 * press + 0.45 * paper


def buzz_off(seed):
    """The neon NO flickering out: two electric clicks and a short dying buzz."""
    n = int(SR * 0.6)
    t = np.arange(n) / SR
    hum = (np.sign(np.sin(2 * np.pi * 120 * t)) * 0.5 + np.sin(2 * np.pi * 240 * t)) * env(n, 0.002, 0.12)
    x = 0.18 * lp(hum, 2500)
    for dt in (0.0, 0.05, 0.09, 0.16):
        i = int(dt * SR)
        c = tick(seed + int(dt * 100), 1.8)
        x[i:i + len(c)] += 0.6 * c
    return x


def hum_on(seed):
    n = int(SR * 1.2)
    t = np.arange(n) / SR
    hum = (np.sin(2 * np.pi * 120 * t) + 0.5 * np.sin(2 * np.pi * 240 * t)) * np.minimum(1, t / 0.02) * np.exp(-t * 2.5)
    x = 0.14 * lp(hum, 1800)
    for dt in (0.0, 0.05, 0.09):
        i = int(dt * SR)
        c = tick(seed + int(dt * 100), 1.6)
        x[i:i + len(c)] += 0.6 * c
    return x


def drop_hit():
    n = int(SR * 3.0)
    x = np.zeros(n)
    sd = sub_drop(3.0)
    x[:len(sd)] += 0.85 * sd
    for j, m in enumerate([38, 45, 50, 54, 57, 62]):           # a low plucked D major chord, strummed
        p = upright(m, 2.0) if m < 46 else pluck(hz(m), 2.0, 0.8)
        i = int(0.012 * j * SR)
        x[i:i + len(p)] += p[: n - i] * (0.55 if m < 46 else 0.35)
    return x


# ---- layers ----------------------------------------------------------------------------------------------------

def cut_layer():
    buf = buffer(LONG)
    hop_i = 0
    for t, k in EV:
        if k == "ding":
            place(buf, ding(), t, 0.55, pan=0.35, wrap=True)
            place(buf, knock(1, 0.7, 0.5), t, 0.6, wrap=True)
        elif k == "plant":
            place(buf, knock(2, 0.6, 1.0), t, 0.75, pan=0.25)
        elif k in ("text", "still", "fullline"):
            place(buf, stamp(int(t * 10)), t, 0.6)
        elif k == "bell":
            place(buf, desk_bell(), t, 0.55)
            place(buf, stamp(40), t, 0.5)
            place(buf, knock(41, 0.9, 0.8), t, 0.5, pan=-0.3)    # guest 1 takes off
        elif k == "hop":
            hop_i += 1
            place(buf, knock(100 + hop_i, 0.9 + 0.03 * hop_i, 0.8), t, 0.5 * (1 - hop_i / 24), pan=-0.3 + 0.02 * hop_i)
        elif k == "accel":
            place(buf, tick(60, 2.0), t, 0.6)
            place(buf, stamp(61), t, 0.3)
        elif k == "every":
            place(buf, stamp(70), t, 0.7)
        elif k == "drop":
            place(buf, drop_hit(), t, 1.0)
            place(buf, buzz_off(80), t, 0.8, pan=0.1)
            place(buf, stamp(81), t, 0.7)
        elif k == "arrive":
            place(buf, knock(90, 0.6, 1.0), t, 0.7, pan=-0.3)
        elif k == "relight":
            place(buf, hum_on(95), t, 0.9)
    return buf


def bed():
    buf = buffer(LONG)
    # chords: Bm G D A (bars 0-4), then D major with a lift after the drop; thin at the end so the seam breathes
    prog = [(47, [59, 62, 66]), (43, [59, 62, 67]), (50, [57, 62, 66]), (45, [57, 61, 64])]
    for bar in range(int(DUR / T.BAR)):
        t0 = bar * T.BAR
        if t0 < T.DROP:
            root, chord = prog[bar % 4]
        else:
            root, chord = [(50, [62, 66, 69]), (43, [62, 67, 71]), (47, [62, 66, 71]), (45, [61, 64, 69]), (50, [62, 66, 69])][bar - 5]
        g = 0.6 if t0 < 4 else 1.0
        place(buf, pad(chord, t0, t0 + T.BAR, LONG, cutoff=1300, gain=0.022 * g), 0, 1.0)
        # walking plucked bass on the beats (silent through the held breath 8-10 s)
        for b in range(4):
            tb = t0 + b * BEAT
            if 8.0 <= tb < T.DROP:
                continue
            step = [0, 7, 12, 7][b] if t0 >= T.DROP else [0, 0, 7, 5][b]
            place(buf, upright(root - 12 + step + 12 * (root < 45), 0.6), tb, 0.30 * g if b == 0 else 0.22 * g)
        # pizzicato ostinato in 8ths from 2 s (not during the hop run: the hops carry the line there)
        for e in range(8):
            te = t0 + e * BEAT / 2
            if te < 2.0 or 4.0 <= te < 8.0 or 8.0 <= te < T.DROP or te >= 18.5:
                continue
            nn = chord[[0, 1, 2, 1, 0, 2, 1, 2][e]] + 12
            place(buf, pizz(nn, 0.9, 0.35), te, 0.10 if e % 2 else 0.14, pan=0.25 if e % 2 else -0.25)
    # the hop run: one pizzicato note per room, rising pentatonic, 16ths
    hops = [T.hop_start(s) for s in range(1, T.N_NEAR + 1)]
    for i, h in enumerate(hops):
        place(buf, pizz(pent(i, 62), 1.2, 0.5), h, 0.26, pan=-0.3 + 0.04 * i)
    # the wave racing off: an accelerating, rising, fading pluck shimmer (rooms 17 ... 1e9)
    for j, h in enumerate(accel(T.ACCEL, T.EVERY - 0.1, 44, 2.4)):
        place(buf, pizz(pent(16 + j % 15, 62) + 12 * (j // 15 > 1), 1.5, 0.3), h, 0.2 * (1 - j / 50), pan=-0.4 + 0.8 * (j % 7) / 6)
    place(buf, riser(1.9, 7, 1.2), T.ACCEL, 0.8)
    # the held breath at 8 s: one low note ringing; the pull-back whoosh into the drop
    place(buf, upright(35, 2.0), T.EVERY, 0.45)
    place(buf, whoosh(2.0, 21, rising=False), T.EVERY + 0.05, 0.45)
    place(buf, riser(1.9, 9, 1.6), T.DROP - 1.96, 1.0)              # ends just before the hit, so the hit cuts clean
    for j, nn in enumerate([74, 78, 81, 86]):
        place(buf, bell(hz(nn), 3.0), T.DROP + 0.08 + 0.06 * j, 0.07)
    # camera moves and the elevator doors
    place(buf, whoosh(0.5, 31), 0.02, 0.18, pan=0.5)
    place(buf, whoosh(0.7, 32, rising=False), 1.6, 0.12, pan=0.5)
    place(buf, whoosh(1.4, 33), T.BELL + 0.1, 0.25)
    # the new guest's steps: out of the elevator, then to room 1
    for i, ts in enumerate([0.25, 0.5, 0.75]):
        place(buf, knock(200 + i, 0.75, 0.6), ts, 0.35, pan=0.35)
    for i, ts in enumerate(np.arange(10.75, 12.0, 0.25)):
        place(buf, knock(210 + i, 0.75, 0.6), float(ts), 0.32, pan=0.2 - 0.1 * i)
    # the last bars thin out to two soft plucks that resolve into the ding
    for i, ts in enumerate([18.5, 19.0, 19.5]):
        place(buf, pizz(pent(4 - i, 74), 0.8, 0.8), ts, 0.12)
    return buf


def main():
    a = cut_layer()
    b = reverb(a + bed(), secs=1.8, wet=0.22)
    a = reverb(a, secs=1.0, wet=0.1)
    write(HERE / "build/audio_a.wav", loop_wrap(a, DUR), drive=3.0)
    write(HERE / "build/audio_b.wav", loop_wrap(b, DUR))


if __name__ == "__main__":
    main()
