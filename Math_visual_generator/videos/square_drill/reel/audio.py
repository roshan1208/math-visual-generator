"""Sound for the square_drill reel (v2), all synthesized here (core/reel/synth.py voices), on timeline.py's events (cuts.json).
Palette: deep drums (wood-body kicks, low toms, a taiko on the drop) and the drill's own motor whine, tuned: its pitch
follows the bit's spin rate, so it dives two octaves on the drop (slow motion) and climbs back. Wood clacks when the
plank lands, sawdust hiss while the bit cuts, a glass shimmer for the x-ray.
  build/audio_a.wav  quiet cut sounds only (the frame-0 drum, each plank clack and bit-drop thunk, the type-on keys, the
                     x-ray hit, the payoff hit, the landing): a trend sound attached in-app from 0:00 plays over it
  build/audio_b.wav  self-contained, 120 BPM, D minor resolving to D major. Bars 0-3: kick + tom on every bore, the whine
                     under it; bars 4-5: double time and a riser; the drop at 12 s: taiko + sub, the whine dives, a held
                     pad; the fill (13.5-18): a slow rising bell line and a quickening pulse into a riser; the PAYOFF at
                     18 s: the loudest hit (double taiko, sub, crash, bright chimes) on a D major chord; the landing at 20 s:
                     a deep tom + bells, the chord held to the end; a last soft knock at 23 s. The loop is a hard cut,
                     so nothing wraps: the end is trimmed with a 15 ms fade.
   python audio.py
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[2] / "core"))
sys.path.insert(0, str(HERE))
from reel.synth import (SR, bell, bp, buffer, env, hp, hz, kick, lp, pad, place, reverb, riser, sub_drop,  # noqa: E402
                        tick, whoosh, write)
import timeline as T  # noqa: E402

DUR = T.DUR
LONG = DUR + 4.0
CUTS = json.loads((HERE / "cuts.json").read_text())
EV = list(zip(CUTS["cuts"], CUTS["kinds"]))
BEAT, BAR = T.BEAT, T.BAR


def mix(*xs):
    out = np.zeros(max(len(x) for x in xs))
    for x in xs:
        out[:len(x)] += x
    return out


# ---- voices --------------------------------------------------------------------------------------------------

def tom(f0, seed, dur=0.6, gain=1.0):
    """A deep wood-shell tom: pitch-dropping body, a skin slap, a little shell knock."""
    n = int(SR * dur)
    t = np.arange(n) / SR
    body = np.sin(2 * np.pi * np.cumsum(f0 * (1 + 0.5 * np.exp(-t / 0.03))) / SR) * env(n, 0.001, dur * 0.35)
    slap = bp(np.random.default_rng(seed).normal(0, 1, n), 2600, 9000) * env(n, 0.0004, 0.006)
    return gain * (body + 0.35 * slap)


def taiko(seed):
    n = int(SR * 2.2)
    t = np.arange(n) / SR
    body = np.sin(2 * np.pi * np.cumsum(52 * (1 + 0.8 * np.exp(-t / 0.05))) / SR) * env(n, 0.002, 0.7)
    skin = lp(np.random.default_rng(seed).normal(0, 1, n), 1800) * env(n, 0.001, 0.05)
    crack = bp(np.random.default_rng(seed + 1).normal(0, 1, n), 3000, 11000) * env(n, 0.0003, 0.008)
    return body + 0.6 * skin + 0.4 * crack


def clack(seed, pitch=1.0):
    """The plank landing against its stop: a hard maple clack."""
    n = int(SR * 0.2)
    t = np.arange(n) / SR
    r = np.random.default_rng(seed)
    body = sum(np.sin(2 * np.pi * f * pitch * t) * a for f, a in ((610, 0.6), (1530, 0.35), (2870, 0.2))) * env(n, 0.0005, 0.03)
    tap = bp(r.normal(0, 1, n), 2500, 10000) * env(n, 0.0003, 0.004)
    return 0.8 * body + 0.9 * tap


def thunk(seed):
    """The bit biting into oak: a low wooden thud with a bright chip crack on top."""
    n = int(SR * 0.4)
    t = np.arange(n) / SR
    r = np.random.default_rng(seed)
    thud = np.sin(2 * np.pi * np.cumsum(95 + 80 * np.exp(-t / 0.012)) / SR) * env(n, 0.0008, 0.07)
    crack = bp(r.normal(0, 1, n), 2800, 12000) * env(n, 0.0003, 0.012)
    return thud + 0.8 * crack


def key(seed):
    """A type-on key: a small, soft mechanical click."""
    return 0.7 * tick(seed, 1.4)


def crash(seed, secs=1.6):
    """A dark wooden-room crash: bright noise burst with a long hiss tail."""
    n = int(SR * secs)
    r = np.random.default_rng(seed)
    return bp(r.normal(0, 1, n), 3000, 14000) * env(n, 0.001, secs * 0.3)


def chime_cluster(t0, notes, gap, gain, buf, pan_span=0.6):
    for j, m in enumerate(notes):
        place(buf, bell(hz(m), 3.0), t0 + j * gap, gain, pan=-pan_span / 2 + pan_span * j / max(1, len(notes) - 1))


# ---- the drill: whine pitch follows the spin rate; cutting adds grit and sawdust hiss ----------------------------

def whine_layer():
    n = int(SR * DUR)
    tt = np.arange(n) / SR
    rate = np.array([T.omega(t) / T.FAST_W for t in tt[::48]])               # 1 = full speed, 0.125 = slow motion
    rate = np.interp(tt, tt[::48], rate)
    f = 146.83 * 2 * rate                                                    # D3 at full speed (x2 = D4 on the 2nd harmonic)
    ph = 2 * np.pi * np.cumsum(f) / SR
    tone = np.sin(ph) + 0.45 * np.sin(2 * ph) + 0.22 * np.sin(3 * ph + 0.4) + 0.08 * np.sin(5 * ph)
    tone *= 1 + 0.06 * np.sin(2 * np.pi * 3 * rate * tt)                     # the three-lobed bit's flutter
    # loudness: louder while the bit is in the wood
    cut = np.zeros(n)
    for (a, b, k, e) in T.CYCLES:
        i0, i1 = int(k * SR), int(min(e, DUR) * SR)
        cut[i0:i1] = 1
    cut = lp(cut, 12)
    amp = 0.05 + 0.07 * cut
    grit = bp(np.random.default_rng(3).normal(0, 1, n), 900, 4000) * (0.5 + 0.5 * np.sin(ph * 3)) * cut * rate
    hiss = hp(np.random.default_rng(4).normal(0, 1, n), 5000) * cut * (0.5 + 0.5 * rate)
    x = amp * lp(tone, 3000) + 0.03 * grit + 0.012 * hiss
    buf = np.zeros((n, 2))
    buf[:, 0], buf[:, 1] = x * 1.0, x * 0.94
    return np.vstack([buf, np.zeros((int(SR * (LONG - DUR)), 2))])


# ---- layers ----------------------------------------------------------------------------------------------------

def cut_layer():
    buf = buffer(LONG)
    for t, k in EV:
        if k == "open":
            place(buf, tom(55, 1, 0.9), t, 0.8)
            place(buf, kick(2, 1.2), t, 0.7)
            place(buf, key(3), t, 0.4)
        elif k == "slide":
            place(buf, clack(int(t * 10)), t, 0.55, pan=-0.2)
        elif k == "bore":
            place(buf, thunk(int(t * 10) + 1), t, 0.8)
        elif k == "text":
            place(buf, key(int(t * 10) + 2), t, 0.45)
        elif k == "xray":
            place(buf, taiko(12), t, 0.6)
            place(buf, sub_drop(3.0), t, 0.45)
            place(buf, key(13), t, 0.3)
        elif k == "paint":
            place(buf, bell(hz(86), 2.0), t, 0.2)
            place(buf, key(14), t, 0.3)
        elif k == "payoff":                                   # the biggest moment of the reel
            place(buf, taiko(16), t, 1.0)
            place(buf, taiko(17)[::1], t + 0.004, 0.55, pan=0.25)
            place(buf, sub_drop(3.5), t, 0.9)
            place(buf, crash(18), t, 0.35)
            place(buf, clack(19, 1.6), t, 0.6)
        elif k == "unglass":
            place(buf, clack(15, 1.3), t, 0.35)
        elif k == "land":                                     # "Real.": the wood is solid again
            place(buf, tom(hz(26), 20, 1.4), t, 0.9)
            place(buf, kick(21, 1.3), t, 0.7)
            place(buf, thunk(22), t, 0.6)
            place(buf, key(23), t, 0.35)
        elif k == "final":                                    # a last soft knock, so the reel ends on a hit
            place(buf, thunk(24), t, 0.45)
            place(buf, tom(hz(38), 25, 1.0), t, 0.45)
    # the type-on keys after each typed line's first word (frame 0's bet is already on screen)
    for name in ("caption", "full"):
        t0 = T.TEXT[name][0]
        for j in range(1, len(T.WORDS[name])):
            place(buf, key(100 + j + int(t0)), t0 + j * T.WORD_GAP, 0.3)
    return buf


def bed():
    buf = buffer(LONG)
    prog = [(38, [62, 65, 69]), (34, [62, 65, 70]), (41, [60, 65, 69]), (36, [60, 64, 67])]    # Dm Bb F C
    for bar in range(int(T.DROP / BAR)):
        t0 = bar * BAR
        root, chord = prog[bar % 4]
        place(buf, pad(chord, t0, t0 + BAR, LONG, cutoff=1100, gain=0.02 if t0 < 8 else 0.026), 0, 1.0)
        # the groove: kick on 1 and 3 (the bit-drop already carries beat 2), a low tom answering on the "and" of 4
        for b in range(4):
            tb = t0 + b * BEAT
            if b in (0, 2):
                place(buf, kick(bar * 4 + b, 1.0), tb, 0.55 if b == 0 else 0.4)
            if t0 >= 8:                                                                # double time: toms in 8ths
                place(buf, tom(hz(root - 12 + [0, 7, 12, 7][b]), 40 + bar * 4 + b, 0.35), tb + BEAT / 2, 0.22, pan=0.2 * (-1) ** b)
            nb = int(SR * 0.45)                                                        # a deep pulse bass on the root
            tt = np.arange(nb) / SR
            place(buf, np.sin(2 * np.pi * hz(root - 12) * tt) * env(nb, 0.005, 0.18), tb, 0.22)
        place(buf, tom(hz(root - 12) * 1.5, 60 + bar, 0.5), t0 + 3.5 * BEAT, 0.3, pan=0.3)
    # the build into the drop
    place(buf, riser(1.95, 7, 1.3), T.DROP - 1.98, 0.9)
    place(buf, whoosh(0.6, 21), T.DROP - 0.62, 0.3)
    # the x-ray: glass chimes on the drop, a held D minor (add 9) pad
    chime_cluster(T.DROP + 0.04, [74, 77, 81, 86, 88], 0.05, 0.06, buf)
    place(buf, pad([50, 57, 62, 64, 69], T.DROP, T.PAYOFF + 0.2, LONG, cutoff=1500, gain=0.028), 0, 1.0)
    # the fill: a slow rising bell line (one note per beat) and a pulse that quickens into the payoff
    line = [62, 64, 65, 67, 69, 70, 72, 74, 76]
    for j, m in enumerate(line):
        place(buf, bell(hz(m), 2.2), T.PAINT[0] + j * BEAT, 0.05 + 0.006 * j, pan=-0.4 + 0.1 * j)
    pulses = [13.0, 14.0, 15.0, 16.0, 16.5, 17.0, 17.25, 17.5, 17.625, 17.75, 17.875]
    for j, tb in enumerate(pulses):
        place(buf, kick(int(tb * 7), 0.6 + 0.04 * j), tb, 0.2 + 0.025 * j)
    place(buf, riser(1.95, 9, 1.2), T.PAYOFF - 1.98, 0.8)
    place(buf, whoosh(0.5, 27), T.PAYOFF - 0.52, 0.3)
    # the payoff: bright chimes and the reel's chord turns major (D major add 9), held to the end
    chime_cluster(T.PAYOFF + 0.02, [74, 78, 81, 86, 90, 93], 0.045, 0.12, buf, pan_span=0.9)
    place(buf, pad([38, 50, 57, 62, 66, 69, 76], T.PAYOFF, DUR + 1.0, LONG, cutoff=1900, gain=0.04), 0, 1.0)
    # out of the x-ray: the spin-up whoosh as the wood comes back
    place(buf, riser(0.5, 9, 0.8), T.XRAY[1] - 0.5, 0.3)
    place(buf, whoosh(1.0, 31), T.XRAY[1] + 0.05, 0.25)
    # the landing: low bells on the chord, and the last knock's bell
    chime_cluster(T.LAND + 0.02, [62, 66, 69, 74], 0.06, 0.09, buf)
    place(buf, pad([50, 57, 62, 66, 69, 74], T.LAND, DUR + 1.0, LONG, cutoff=2400, gain=0.05), 0, 1.0)   # the chord swells and holds
    place(buf, bell(hz(74), 2.6), T.FINAL + 0.01, 0.09)
    place(buf, bell(hz(66), 2.6), T.FINAL + 0.05, 0.06, pan=0.3)
    # each lift out of the wood: a short whoosh; each plank feed: a soft slide
    for a, b, k, e in T.CYCLES:
        place(buf, whoosh(0.4, int(e * 10)), e, 0.12)
    for a, b in T.SLIDES:
        place(buf, whoosh(max(0.15, b - a), int(a * 10) + 1, rising=False), a, 0.1, pan=-0.3)
    return buf


def trim(x):
    """The loop is a hard cut back to frame 0: cut at DUR with a 15 ms fade so it doesn't click."""
    x = x[:int(SR * DUR)].copy()
    n = int(SR * 0.015)
    x[-n:] *= np.linspace(1, 0, n)[:, None]
    return x


def main():
    a = cut_layer()
    b = reverb(a + bed(), secs=1.6, wet=0.18) + whine_layer()
    a = reverb(a, secs=0.9, wet=0.08)
    write(HERE / "build/audio_a.wav", trim(a), drive=3.0)
    write(HERE / "build/audio_b.wav", trim(b))


if __name__ == "__main__":
    main()
