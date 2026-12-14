"""Sound for the chaos_pendulum reel, all synthesized here, on timeline.py's beat events (cuts.json).
  build/audio_a.wav  quiet cut sounds only (ticks, the hairline snare, bar pulses, the drop hit, the chaos beats,
                     the tape stop): a trend sound attached in-app from 0:00 plays over it
  build/audio_b.wav  self-contained, D minor, 120 BPM: clock tick-tock and the pendulum's swish (its loudness follows
                     the real on-screen tip speed), a pad that opens through bullet time with sparkles that grow with
                     the gap, a riser into the drop, a full beat through the chaos, a tape stop and the chaos music
                     played backwards at speed for the rewind, landing on the first tick. Loops seamlessly (tails wrap).
   python audio.py
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[2] / "core"))
sys.path.insert(0, str(HERE))
from reel.synth import (SR, air, bell, bp, env, hp, hz, kick, loop_wrap, lp, pad, place, pluck, reverb, riser, snare,  # noqa: E402
                        sub_drop, tick, write)
import sim  # noqa: E402
import timeline as T  # noqa: E402

DUR = T.DUR
NS = int(SR * DUR)
EV = list(zip(json.loads((HERE / "cuts.json").read_text())["cuts"], json.loads((HERE / "cuts.json").read_text())["kinds"]))
rng = np.random.default_rng(1963)          # Lorenz's paper
tt = np.arange(NS) / SR


def mix(*parts):
    """Sum mono buffers of different lengths (each (gain, x) or x)."""
    parts = [p if isinstance(p, tuple) else (1.0, p) for p in parts]
    out = np.zeros(max(len(x) for _, x in parts))
    for g, x in parts:
        out[: len(x)] += g * x
    return out


def clock(kind, seed):
    """Tick (bright) or tock (lower): a dry click plus a short woody knock."""
    hi = kind == "tick"
    x = tick(seed, 1.15 if hi else 0.8)
    knock = pluck(hz(86 if hi else 81), dur=0.08, bright=0.6)[: len(x)]
    x[: len(knock)] += 0.35 * knock
    return x


def cut_sound(kind, i):
    """The cut layer (audio_a, and the backbone of audio_b): one short sound per beat event, each with a crisp top."""
    if kind in ("tick", "tock"):
        return clock(kind, 100 + i), 0.55
    if kind == "snare":
        return mix(snare(8, 0.35), (0.6, tick(9, 1.3))), 0.6
    if kind == "pulse":
        k = mix(kick(200 + i, 0.6), (0.5, tick(300 + i, 1.0)))
        return lp(k, 2500) * 0.9 + 0.25 * hp(k, 2500), 0.5
    if kind == "drop":
        return mix(kick(7, 1.3), (0.7, snare(11, 0.4))), 0.85
    if kind == "beat":
        return mix(kick(400 + i, 1.0), (0.3, tick(500 + i, 1.2))), 0.55
    if kind == "stop":
        return mix((0.8, snare(13, 0.2)), (0.5, tick(14, 1.4))), 0.55
    raise ValueError(kind)


def cut_layer(buf, scale=1.0):
    for i, (t, k) in enumerate(EV):
        x, g = cut_sound(k, i)
        place(buf, x, t, g * scale, pan=(0.18 if k == "tick" else -0.18 if k == "tock" else 0.0), wrap=True)


def swish():
    """Air moved by the pendulum: band noise whose level follows the reference tip's on-screen speed."""
    ts = np.arange(0, DUR, 1 / 600)
    spd = np.zeros_like(ts)
    for i, t in enumerate(ts):
        s0, s1 = T.s_of(t), T.s_of(t + 1 / 600)
        a, b = sim.angles(s0), sim.angles(s1)
        _, _, x0, y0 = sim.tips(a[0][:1], a[1][:1])
        _, _, x1, y1 = sim.tips(b[0][:1], b[1][:1])
        spd[i] = np.hypot(x1 - x0, y1 - y0)[0] * 600          # arm lengths per video second
    lvl = np.interp(tt, ts, np.clip(spd / 9.0, 0, 1.6)) ** 1.5
    n = rng.normal(0, 1, NS)
    lo = bp(n, 250, 1400)
    hi = bp(n, 1400, 5000)
    mix = np.clip(lvl, 0, 1)
    x = (lo * (1 - 0.5 * mix) + hi * 0.5 * mix) * lvl * 0.16
    x *= np.where(tt < T.T_STOP, 1.0, 0.0)                    # the rewind gets its own sound
    return x


def music():
    m = np.zeros((NS, 2))
    # pad: Dm(add9) under the opening, Bb then Gm through bullet time, A (the dominant) into the drop
    for notes, a, b, cut, g in (([50, 57, 62, 64, 65], -0.05, T.T_SPLIT, 800, 0.034), ([46, 53, 58, 62, 65], T.T_SPLIT, T.T_DROP - 4, 900, 0.03),
                                 ([43, 50, 55, 58, 62], T.T_DROP - 4, T.T_DROP - 2, 1300, 0.034),
                                 ([45, 52, 57, 61, 64], T.T_DROP - 2, T.T_DROP, 1900, 0.04)):
        x = pad(notes, a - 0.05, b + 0.05, DUR, cut, g)
        m[:, 0] += x
        m[:, 1] += np.roll(x, int(0.013 * SR))
    # bullet time: sparkles (D minor pentatonic bells), denser as the gap grows
    pent = [74, 77, 79, 81, 84, 86, 89, 91, 93]
    for t in np.arange(T.T_SPLIT, T.T_DROP - 0.25, T.BEAT / 2):
        k = (t - T.T_SPLIT) / (T.T_DROP - T.T_SPLIT)
        if rng.random() < 0.18 + 0.75 * k:
            place(m, bell(hz(pent[rng.integers(len(pent))]), 2.2), t, 0.025 + 0.035 * k, pan=rng.uniform(-0.7, 0.7))
    # riser into the drop, then the drop itself
    place(m, riser(4.0, 3, 1.4), T.T_DROP - 4.0, 1.0)
    place(m, np.tanh(1.4 * sub_drop(3.5)) * 0.8, T.T_DROP, 1.0)
    place(m, air(3.0, 5) * 0.35, T.T_DROP, 1.0, -0.2)
    place(m, sum(pluck(hz(n), dur=3.0, bright=2.0) for n in (62, 69, 74, 77, 81)) * 0.2, T.T_DROP, 1.0)
    # chaos: kick on the beat, clap on 2 and 4, 16th hats, a restless arpeggio, D bass
    scale = [62, 65, 67, 69, 72, 74, 77, 79, 81, 84]
    for i, t in enumerate(np.arange(T.T_DROP, T.T_STOP - 1e-6, T.BEAT / 4)):
        q = i % 4
        b = i // 4
        if q == 0 and b % 2 == 1:
            place(m, snare(600 + i, 0.25), t, 0.32)
        place(m, hp(rng.normal(0, 1, int(0.03 * SR)), 7000) * env(int(0.03 * SR), 0.0005, 0.008), t, 0.05 + 0.04 * (q == 2), pan=0.3)
        place(m, pluck(hz(scale[rng.integers(len(scale))] + 12 * (rng.random() < 0.3)), 0.35, 1.6), t, 0.075, pan=rng.uniform(-0.6, 0.6))
        if q == 0:
            place(m, lp(pluck(hz(38 if b % 4 < 2 else 41), 0.5, 0.5), 400) * 2.2, t, 0.35)
    return m


def rewind(full):
    """Bar 15: a tape stop at T_STOP, then the chaos section played backwards at speed (the reverse of what was just
    heard, as the picture runs the simulation backwards), swelling into the seam; a 6 ms fade lands it on 0:00."""
    out = np.zeros((NS, 2))
    i0, i1 = int(T.T_DROP * SR), int(T.T_STOP * SR)
    # tape stop: the last 0.3 s of the chaos music slowed to a halt
    a = int((T.T_STOP - 0.3) * SR)
    n = int(0.32 * SR)
    rate = np.linspace(1, 0, n) ** 1.3
    pos = a + np.cumsum(rate)
    for c in range(2):
        out[i1:i1 + n, c] += np.interp(pos, np.arange(NS), full[:, c]) * np.linspace(1, 0.2, n)
    # the rewind: chaos music reversed, compressed into T_TURN..DUR, pitched up, swelling
    r0, r1 = int(T.T_TURN * SR), NS
    src = full[i0:i1][::-1]
    pos = np.linspace(0, len(src) - 1, r1 - r0)
    sw = np.linspace(0, 1, r1 - r0) ** 2.2
    for c in range(2):
        out[r0:r1, c] += np.interp(pos, np.arange(len(src)), src[:, c]) * (0.35 + 0.65 * sw)
    rc = hp(rng.normal(0, 1, r1 - r0), 4000) * sw ** 1.5 * 0.12             # reverse cymbal
    out[r0:r1, 0] += rc
    out[r0:r1, 1] += np.roll(rc, 29)
    out[NS - int(0.006 * SR):] *= np.linspace(1, 0, int(0.006 * SR))[:, None]
    return out


def build_b():
    cuts = np.zeros((NS, 2))
    cut_layer(cuts, 0.9)
    m = music()
    sw = swish()
    m[:, 0] += sw
    m[:, 1] += np.roll(sw, int(0.004 * SR))
    full = cuts * np.where(tt < T.T_STOP, 1.0, 0.0)[:, None] + m
    # the picture's build: quiet at the start, swelling through bullet time, full at the drop
    ramp = np.where(tt < T.T_DROP, 0.62 + 0.38 * np.clip(tt / T.T_DROP, 0, 1) ** 1.6, 1.0)[:, None]
    full = full * ramp
    full[int(T.T_STOP * SR):] = 0                 # the beat cuts at the tape stop; rewind() reads the chaos bars before it
    rw = rewind(full)
    pad_ = np.zeros((int(2.5 * SR), 2))
    # the long hall stays on the music; the rewind gets a short room, so its swell doesn't wash over 0:00
    wet = reverb(np.vstack([full, pad_]), 2.4, 0.22) + reverb(np.vstack([rw, pad_]), 0.6, 0.12, seed=7)
    return loop_wrap(wet, DUR)


def build_a():
    buf = np.zeros((NS, 2))
    cut_layer(buf, 0.55)
    wet = reverb(np.vstack([buf, np.zeros((int(1.0 * SR), 2))]), 0.8, 0.12, seed=9)
    return loop_wrap(wet, DUR)


def main():
    b = HERE / "build"
    write(b / "audio_a.wav", build_a())
    write(b / "audio_b.wav", build_b())


if __name__ == "__main__":
    main()
