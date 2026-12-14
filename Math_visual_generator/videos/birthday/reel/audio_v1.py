"""Sound for the birthday reel, all synthesized here, on timeline.py's beats (writes cuts.json first).
  build/audio_a.wav  quiet cut sounds only (the hit on frame 0, a clack per landing, the drop): a trend sound
                     attached in-app from 0:00 plays over it
  build/audio_b.wav  self-contained, 120 BPM, A minor -> F major on the drop: a hit on frame 0; an air pop as each ball
                     leaves the drum; a glassy clack per landing that climbs a pentatonic scale (one note per person);
                     a ratchet while a date rolls; a rising "almost" for the near miss; the groove builds, then a held
                     breath while ball 23 hangs; the drop (match); the conveyor's whoosh; tails wrap round the seam
   python audio.py
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[2] / "core"))
sys.path.insert(0, str(HERE))
from reel.beats import write_cuts  # noqa: E402
from reel.synth import (SR, air, bell, bp, buffer, env, hp, hz, kick, loop_wrap, lp, pad, place, pluck, reverb, riser,  # noqa: E402
                        snare, sub_drop, tick, whoosh, write)
import timeline_v1 as T  # noqa: E402

DUR = T.DUR
LONG = DUR + 4.0
CUTS = [0.0] + T.LAND[:-1] + [T.DROP]
NAMES = ["hit"] + [f"ball{i + 1}" for i in range(T.N - 1)] + ["drop"]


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


def pop(seed):
    """A ball leaving the drum: a soft pneumatic 'fwup' (low band noise with a quick upward sweep)."""
    n = int(SR * 0.18)
    k = np.arange(n) / n
    r = np.random.default_rng(seed)
    body = np.sin(2 * np.pi * np.cumsum(180 + 420 * k) / SR) * env(n, 0.003, 0.03)
    return 0.5 * lp(r.normal(0, 1, n), 900) * env(n, 0.004, 0.04) + 0.35 * body


SCALE = [57, 60, 62, 64, 67]            # A minor pentatonic


def clack(i):
    """Ball i landing: a hard click (the cut onset) and a glassy note that climbs one pentatonic step per person."""
    m = SCALE[i % 5] + 12 * (i // 5)
    m = min(m, 93)
    return mix((0.9, tick(100 + i, 1.6)), (0.45, pluck(hz(m), 0.45, bright=1.8)), (0.12, tone(hz(m + 24), 0.25, 0.001, 0.05)))


def hit0():
    """Frame 0: a punchy downbeat and a bright shimmer."""
    return mix((1.0, kick(1, 1.2)), (0.6, tick(2, 1.8)), (0.25, air(0.8, 3)), (0.2, bell(hz(81), 1.2)))


def ratchet(secs, seed, rate=30.0):
    """A date rolling: fast tiny ticks."""
    out = np.zeros(int(SR * (secs + 0.05)))
    for j in range(int(secs * rate)):
        c = tick(seed * 100 + j, 2.2) * 0.5
        i = int(j / rate * SR)
        out[i:i + len(c)] += c[: len(out) - i]
    return out


def near():
    """The near miss: two notes gliding up a semitone apart, an 'almost'."""
    n = int(SR * 0.9)
    k = np.arange(n) / n
    f = hz(76) * 2 ** (k * 2 / 12)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.7 * np.sin(2 * np.pi * np.cumsum(f * 2 ** (1 / 12)) / SR)
    return x * env(n, 0.02, 0.35) * 0.3


def drop():
    chord = sum(bell(hz(m), 3.2) for m in (65, 69, 72, 76, 81)) / 5     # F major 7 (with a high A): the match
    return mix((1.0, kick(7, 1.5)), (0.6, snare(11, 0.45)), (0.9, sub_drop(2.8)), (0.55, chord), (0.5, air(1.6, 12)),
               (0.7, tick(13, 1.8)))


def cut_layer():
    buf = buffer(LONG)
    place(buf, hit0(), 0.0, 1.0, wrap=True)
    for i in range(T.N - 1):
        place(buf, clack(i), T.LAND[i], 0.6, pan=-0.3 + 0.12 * (i % 6))
    place(buf, drop(), T.DROP, 1.0)
    return buf


def bed():
    buf = buffer(LONG)
    tt = np.arange(len(buf)) / SR
    # pops, and the ratchet while each date rolls (ball 23's long roll is the suspense)
    for i, a in enumerate(T.LAUNCH):
        place(buf, pop(300 + i), a % DUR, 0.30, wrap=True)
        secs = T.ROLL[i] * T.FLIGHT[i] if i < T.N - 1 else 0.52
        place(buf, hp(ratchet(secs, 40 + i), 3000), a % DUR, 0.10 if i < T.N - 1 else 0.16, pan=0.2, wrap=True)
    # the groove: kick from 2 s, off-beat hats from 4 s, snares on 2 and 4 from 8 s; out for the held breath (11-12)
    for j, b in enumerate(np.arange(0, DUR, T.BEAT / 2)):
        onbeat = j % 2 == 0
        if 2.0 <= b < 11.0 and onbeat:
            place(buf, kick(600 + j, 0.75), b, 0.30 if b < 8 else 0.36)
        if 4.0 <= b < 11.0 and not onbeat:
            place(buf, hp(tick(700 + j, 2.0), 6000), b, 0.10 if b < 8 else 0.14, pan=0.35)
        if 8.0 <= b < 11.0 and onbeat and (j // 2) % 4 in (1, 3):
            place(buf, snare(800 + j, 0.2), b, 0.22)
        # after the drop: a relaxed half-time groove until the exit
        if 12.5 <= b < 17.5 and onbeat and (j // 2) % 2 == 0:
            place(buf, kick(900 + j, 0.7), b, 0.24)
        if 12.5 <= b < 17.5 and not onbeat:
            place(buf, hp(tick(950 + j, 1.8), 6500), b, 0.07, pan=-0.3)
    # bass: A minor pulse in 8ths, F on the drop
    def bass(m, t, g):
        place(buf, lp(pluck(hz(m), 0.4, bright=0.5), 700), t, g)
    for j, b in enumerate(np.arange(4.0, 11.0, T.BEAT / 2)):
        bass([45, 45, 48, 43][(j // 4) % 4], b, 0.16 if b < 8 else 0.2)
    for j, b in enumerate(np.arange(12.0, 17.5, T.BEAT)):
        bass([41, 41, 48, 45][(j // 2) % 4], b, 0.2)
    # heartbeat in the held breath
    for b in (11.0, 11.5):
        place(buf, lp(kick(990, 0.5), 300), b, 0.22)
    # pads: A minor through the run (opening the filter as the chance climbs); F major 7 after the drop;
    # A minor fades back in for the seam
    am = pad([57, 60, 64, 69], 0, 12.0, LONG, cutoff=1300, gain=0.04) * (0.5 + 0.5 * np.clip(tt / 11, 0, 1))
    place(buf, am, 0, 1.0)
    place(buf, pad([53, 57, 60, 64, 69], 12.0, 18.2, LONG, cutoff=1800, gain=0.05) * np.clip((18.2 - tt) / 0.8, 0, 1), 0, 1.0)
    back = pad([57, 60, 64, 69], 17.6, LONG, LONG, cutoff=1300, gain=0.04) * np.clip((tt - 17.6) / 1.5, 0, 1) * 0.5
    place(buf, back, 0, 1.0)
    # the near miss; the riser into the drop; the conveyor; a soft lift into the seam
    for (i, j) in T.NEAR:
        place(buf, near(), T.LAND[i] + 0.05, 0.5, pan=-0.2)
    place(buf, riser(2.0, 9, 2.6), T.DROP - 2.0, 1.0)
    place(buf, whoosh(2.1, 41, rising=False), T.EXIT0 - 0.1, 0.55, pan=-0.3)
    place(buf, whoosh(0.9, 42), DUR - 0.75, 0.25, pan=0.2)
    # the payoff caption and the open question get a soft chime each
    place(buf, bell(hz(84), 1.6), T.T_CAP, 0.06, pan=0.3)
    place(buf, bell(hz(79), 1.6), T.T_Q, 0.05, pan=-0.3)
    return buf


def main():
    write_cuts(HERE / "cuts.json", CUTS, "120 BPM grid (core/reel/beats.py); balls land on beats, ball 23 on the drop",
               names=NAMES, bpm=120, drop=T.DROP)
    a = loop_wrap(cut_layer(), DUR)
    write(HERE / "build/audio_a.wav", a)
    b = loop_wrap(reverb(cut_layer() * 0.9 + bed(), 2.0, 0.18), DUR)
    write(HERE / "build/audio_b.wav", b)


if __name__ == "__main__":
    main()
