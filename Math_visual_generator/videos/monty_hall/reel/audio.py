"""Sound for the monty_hall reel, all synthesized here (core/reel/synth.py voices), on timeline.py's beat events.
  build/audio_a.wav  quiet cut sounds only (stinger, slam, rattles, pick, goat, landings, the drop): a trend sound
                     attached in-app from 0:00 plays over it
  build/audio_b.wav  self-contained, A minor -> C major, 120 BPM: a game-show stinger on frame 0, the slam, wooden
                     rattles, a bleat, a ticking clock while you choose, then a groove under the pour. Every landing
                     sounds: a chime for a car, a muted knock for a goat, STAY panned left and SWITCH right, so you
                     hear the switch side win twice as often. Riser into the drop (C major: the answer), then a
                     rising whoosh for the scroll that lands on frame 0's stinger. Loops seamlessly (tails wrap).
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
                        sub_drop, tick, whoosh, write)
import timeline as T  # noqa: E402

DUR = T.DUR
NS = int(SR * DUR)
CUTS = json.loads((HERE / "cuts.json").read_text())
EV = list(zip(CUTS["cuts"], CUTS["kinds"]))
rng = np.random.default_rng(1990)
PENT = [69, 72, 74, 76, 79, 81, 84, 86, 88]          # A minor pentatonic, the car chimes


def mono_mix(*parts):
    parts = [p if isinstance(p, tuple) else (1.0, p) for p in parts]
    out = np.zeros(max(len(x) for _, x in parts))
    for g, x in parts:
        out[: len(x)] += g * x
    return out


def knock(seed, f=180, d=0.03):
    """A wooden knock: pitch-dropping thock + a dry click on top."""
    n = int(SR * 0.12)
    t = np.arange(n) / SR
    body = np.sin(2 * np.pi * np.cumsum(f * (1 + 0.6 * np.exp(-t / 0.01))) / SR) * env(n, 0.0007, d)
    return mono_mix((0.8, body), (0.5, tick(seed, 1.0)))


def slam():
    n = int(SR * 0.5)
    r = np.random.default_rng(3)
    thud = lp(r.normal(0, 1, n), 700) * env(n, 0.001, 0.06)
    return mono_mix((1.0, kick(4, 1.5)), (0.9, thud), (0.55, snare(5, 0.3)), (0.5, tick(6, 1.2)))


def rattle(i):
    """Three quick knocks: the first on the beat (the onset), two fading after it."""
    out = np.zeros(int(SR * 0.4))
    for k, dt in enumerate((0.0, 0.055, 0.105)):
        x = knock(40 + 3 * i + k, 150 + 25 * i, 0.025)
        a = int(dt * SR)
        out[a:a + len(x)] += x * (1.0, 0.55, 0.35)[k]
    return out


def bleat():
    """A goat 'meh': a buzzy tone with fast vibrato through two vowel formants."""
    n = int(SR * 0.55)
    t = np.arange(n) / SR
    f = 330 * (1 + 0.04 * np.sin(2 * np.pi * 8.5 * t)) * (1 - 0.08 * t)
    ph = np.cumsum(f) / SR
    saw = 2 * (ph % 1) - 1
    x = bp(saw, 500, 900) * 1.2 + bp(saw, 1500, 2600) * 0.8 + bp(saw, 2600, 3500) * 0.3
    return x * env(n, 0.02, 0.25) * np.minimum(1, (n - np.arange(n)) / (0.08 * SR))


def stinger():
    """Frame 0: a bright game-show stab (A minor add9) with a crisp top and a low boom."""
    chord = sum(pluck(hz(m), 1.2, 1.8) for m in (57, 64, 69, 71, 72)) * 0.22
    return mono_mix((1.0, chord), (0.7, kick(8, 0.9)), (0.45, tick(9, 1.4)), (0.25, air(0.6, 10)))


def chime(seed, gain):
    note = PENT[np.random.default_rng(seed).integers(len(PENT))]
    return mono_mix((1.0, bell(hz(note), 0.9) * 0.5), (0.35, tick(seed, 1.6))) * gain


def tok(seed, gain):
    return mono_mix((1.0, lp(pluck(hz(50 + np.random.default_rng(seed).integers(5)), 0.18, 0.5), 900)), (0.25, tick(seed, 0.9))) * gain


def landings():
    """{grid time: [(side, cars, goats)]} from the actual balls of each batch."""
    out = {}
    for side in (0, 1):
        b = T.BALLS[side]
        for t, n in T.BATCHES[side]:
            m = (b["land"] >= t - 1e-9) & (b["land"] <= t + T.SPREAD + 1e-9)
            w = int(b["won"][m].sum())
            out.setdefault(round(t, 4), []).append((side, w, int(m.sum()) - w))
    return out


LAND = landings()


def cut_sound(t, kind, i):
    """One sound per beat event; each starts with a crisp top exactly on its time."""
    if kind == "hit":
        return [(stinger(), 0.75, 0.0)]
    if kind == "slam":
        return [(slam(), 0.9, 0.0)]
    if kind == "rattle":
        k = T.T_RATTLE.index(t)
        return [(mono_mix((1.0, rattle(k)), (0.25, bell(hz(81 + 3 * k), 0.8) * 0.4)), 0.6, (-0.5, 0.0, 0.5)[k])]
    if kind == "pick":
        return [(mono_mix((1.0, pluck(hz(76), 0.25, 2.0)), (0.6, pluck(hz(83), 0.3, 2.0)), (0.4, tick(20, 1.5))), 0.45, -0.4)]
    if kind == "tick":
        return [(tick(30 + i, 1.2), 0.45, 0.0)]
    if kind == "goat":
        return [(mono_mix((0.8, snare(21, 0.3)), (0.5, tick(22, 1.3))), 0.6, 0.4), (bleat(), 0.32, 0.45)]
    if kind == "question":
        return [(mono_mix((1.0, pluck(hz(45), 0.5, 0.8)), (0.8, pluck(hz(57), 0.5, 1.0)), (0.4, tick(23, 1.2))), 0.6, 0.0)]
    if kind == "myth":
        return [(mono_mix((1.0, pluck(hz(48), 0.4, 0.8)), (0.7, pluck(hz(60), 0.4, 1.0)), (0.4, tick(24, 1.2))), 0.5, 0.0)]
    if kind == "go":
        return [(mono_mix((1.0, kick(25, 1.0)), (0.6, knock(26, 120, 0.05)), (0.4, tick(27, 1.2))), 0.7, 0.0)]
    if kind == "land":
        out = [(tick(3000 + i, 1.5), 0.35, 0.0)]
        for side, cars, goats in LAND[round(t, 4)]:
            pan = -0.55 if side == 0 else 0.55
            n = cars + goats
            if cars:
                out.append((chime(1000 + i * 2 + side, 1.0), 0.19 * (1 + np.log(cars)) / (1 + 0.15 * np.log(n)), pan))
            if goats:
                out.append((tok(2000 + i * 2 + side, 1.0), 0.20 * (1 + 0.6 * np.log(goats)) / (1 + 0.15 * np.log(n)), pan))
        return out
    if kind == "drop":
        return [(mono_mix((1.0, kick(31, 1.5)), (0.7, snare(32, 0.45)), (0.4, tick(33, 1.3))), 0.95, 0.0)]
    if kind == "so":
        return [(mono_mix((1.0, pluck(hz(60), 0.6, 1.0)), (0.4, tick(34, 1.1))), 0.45, 0.0)]
    if kind == "loopq":
        return [(mono_mix((1.0, pluck(hz(64), 0.5, 1.2)), (0.4, tick(35, 1.2))), 0.4, 0.0)]
    raise ValueError(kind)


def cut_layer(buf, scale=1.0):
    for i, (t, k) in enumerate(EV):
        for x, g, pan in cut_sound(t, k, i):
            place(buf, x, t, g * scale, pan=pan, wrap=True)


def music():
    m = np.zeros((NS, 2))

    def pad2(notes, a, b, cut, g):
        x = pad(notes, a, b, DUR, cut, g)
        m[:, 0] += x
        m[:, 1] += np.roll(x, int(0.011 * SR))
    # the dilemma: a low Am(add9) pad, a clock on the off-beats while you choose
    pad2([45, 52, 57, 59, 60], 0.0, T.T_GO, 800, 0.075)
    for t in np.arange(T.T_SLAM, T.T_GO, T.BEAT):              # heartbeat: a soft low A on every beat
        place(m, lp(pluck(hz(33), 0.4, 0.5), 300) * 2.0, t, 0.42)
        place(m, kick(int(t * 10), 0.55), t, 0.22)
    for t in np.arange(T.T_Q + 0.25, T.T_GO, T.BEAT / 2):
        place(m, tick(int(t * 100), 0.8), t, 0.22, pan=0.2)
    # the pour: Am - F - C - G per bar, bass on the beat, kick from bar 5, snare 2 & 4 from bar 7, 16th hats from bar 7
    prog = [([45, 52, 57, 60, 64], 33), ([41, 48, 53, 57, 60], 29), ([48, 55, 60, 64, 67], 36), ([43, 50, 55, 59, 62], 31)]
    for k, t0 in enumerate(np.arange(T.T_GO, T.T_DROP, T.BAR)):
        notes, root = prog[k % 4]
        pad2(notes, t0 - 0.03, t0 + T.BAR + 0.03, 900 + 120 * k, 0.026)
        for j in range(4):
            t = t0 + j * T.BEAT
            if t >= T.T_LAND0:
                place(m, kick(300 + k * 4 + j, 0.85), t, 0.38)
                place(m, lp(pluck(hz(root), 0.45, 0.5), 420) * 2.0, t, 0.4)
                if t >= T.T_LAND0 + 2 * T.BAR and j % 2 == 1:
                    place(m, snare(400 + k * 4 + j, 0.22), t, 0.22)
        if t0 >= T.T_LAND0 + 2 * T.BAR:
            for q in range(16):
                t = t0 + q * T.BEAT / 4
                n = int(0.025 * SR)
                place(m, hp(rng.normal(0, 1, n), 7500) * env(n, 0.0005, 0.007), t, 0.04 + 0.03 * (q % 4 == 2), pan=0.3)
    place(m, whoosh(2.0, 41, rising=False) * 2.4, T.T_GO, 1.0)            # the balls drop
    place(m, lp(riser(4.0, 42, 1.0), 6000), T.T_DROP - 4.0, 1.0)
    # the drop: C major, the answer
    place(m, np.tanh(1.4 * sub_drop(3.0)) * 0.8, T.T_DROP, 1.0)
    place(m, air(2.5, 43) * 0.3, T.T_DROP, 1.0, -0.2)
    place(m, sum(pluck(hz(n), 2.6, 2.0) for n in (60, 64, 67, 72, 76, 79)) * 0.2, T.T_DROP, 1.0)
    pad2([48, 55, 60, 64, 67, 71], T.T_DROP, T.DUR, 1600, 0.03)
    # the scroll to the next doors: a rising whoosh and a reversed swell that peak on frame 0's stinger
    place(m, whoosh(DUR - T.T_SCROLL, 44, rising=True) * 1.6, T.T_SCROLL, 1.0)
    n = int((DUR - T.T_SO) * SR)
    sw = (np.arange(n) / n) ** 2.5
    rc = hp(rng.normal(0, 1, n), 4500) * sw * 0.10
    m[NS - n:, 0] += rc
    m[NS - n:, 1] += np.roll(rc, 31)
    return m


def build_b():
    cuts = np.zeros((NS, 2))
    cut_layer(cuts, 0.9)
    full = cuts + music()
    wet = reverb(np.vstack([full, np.zeros((int(2.5 * SR), 2))]), 1.6, 0.16)
    return loop_wrap(wet, DUR)


def build_a():
    buf = np.zeros((NS, 2))
    cut_layer(buf, 0.6)
    wet = reverb(np.vstack([buf, np.zeros((int(1.0 * SR), 2))]), 0.8, 0.12, seed=9)
    return loop_wrap(wet, DUR)


def main():
    b = HERE / "build"
    write(b / "audio_a.wav", build_a())
    write(b / "audio_b.wav", build_b())


if __name__ == "__main__":
    main()
