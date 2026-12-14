"""Sound for the planets_gap reel, all synthesized here, on timeline.py's beat events (cuts.json).
  build/audio_a.wav  quiet cut sounds only (the landings, the bonk, the drop, the pop, the rack clicks): a trend
                     sound attached in-app from 0:00 plays over it
  build/audio_b.wav  self-contained, A minor -> F major at the drop, 120 BPM: each landing is a thud sized by the
                     planet plus a marimba note; the held breath is real silence; a dissonant bonk; a riser and a
                     ticking gap counter while the Moon drifts out; the drop; the squeeze and the pop; the bed comes
                     back to the opening groove so the loop is seamless (tails wrap round the seam).
   python audio.py
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[2] / "core"))
sys.path.insert(0, str(HERE))
from reel.synth import (SR, bell, bp, buffer, env, hp, hz, kick, loop_wrap, lp, pad, place, pluck, reverb, riser, snare,  # noqa: E402
                        sub_drop, tick, whoosh, write)
import timeline as T  # noqa: E402

DUR = T.DUR
CUTS = json.loads((HERE / "cuts.json").read_text())
EV = list(zip(CUTS["cuts"], CUTS["names"]))
LONG = DUR + 4.0                                  # render long, then fold the tails back onto the start


def mix(*parts):
    parts = [p if isinstance(p, tuple) else (1.0, p) for p in parts]
    out = np.zeros(max(len(x) for _, x in parts))
    for g, x in parts:
        out[: len(x)] += g * x
    return out


def thud(size, seed):
    """A planet landing: a low body that deepens with size, a felt knock, a crisp top (the onset)."""
    n = int(SR * (0.35 + 0.5 * size))
    t = np.arange(n) / SR
    f = (95 - 45 * size) + (140 - 60 * size) * np.exp(-t / (0.02 + 0.03 * size))
    body = np.tanh(1.8 * np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.08 + 0.22 * size))
    knock = bp(np.random.default_rng(seed).normal(0, 1, n), 300, 1800) * env(n, 0.001, 0.025)
    top = tick(seed + 1, 1.0 + 0.3 * (1 - size))
    return mix((0.9 * (0.5 + 0.5 * size), body), (0.35, knock), (0.55, top))


def marimba(midi, dur=0.7):
    x = pluck(hz(midi), dur, bright=0.8)
    n = len(x)
    t = np.arange(n) / SR
    return x + 0.3 * np.sin(2 * np.pi * hz(midi) * 4 * t) * np.exp(-t * 30)


SIZE = {"Jupiter": 1.0, "Saturn": 0.85, "Uranus": 0.5, "Venus": 0.2, "Mars": 0.12, "Mercury": 0.08}
NOTE = {"Jupiter": 45, "Saturn": 52, "Uranus": 57, "Venus": 60, "Mars": 64, "Mercury": 69}   # A2 E3 A3 C4 E4 A4: climbing
RACK_NOTE = [76, 72, 69, 64, 60, 57]                                                          # back down as they return


def bonk():
    n = int(SR * 0.9)
    t = np.arange(n) / SR
    clang = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in ((311, 1, 7), (440, 0.8, 8), (622, 0.5, 11),
                                                                                 (1013, 0.35, 16), (1567, 0.2, 22)))
    return mix((0.9, thud(0.7, 61)), (0.45, clang), (0.6, tick(62, 1.4)), (0.4, snare(63, 0.18)))


def drop():
    chord = sum(bell(hz(m), 2.4) for m in (65, 69, 72, 76)) / 4          # F major 7: the fit
    return mix((1.0, kick(7, 1.35)), (0.7, snare(11, 0.4)), (0.8, sub_drop(2.5)), (0.35, chord), (0.6, tick(12, 1.5)))


def pop():
    return mix((0.9, snare(21, 0.3)), (0.6, kick(22, 0.9)), (0.5, tick(23, 1.6)))


def cut_layer():
    """audio_a: one short sound per beat event (the backbone of audio_b too)."""
    buf = buffer(LONG)
    for t, name in EV:
        if name == "downbeat":
            place(buf, mix(kick(1, 0.55), (0.5, tick(2, 1.1))), t, 0.45)
        elif name.startswith("land_"):
            p = name[5:]
            place(buf, thud(SIZE[p], 30 + len(p)), t, 0.95 if SIZE[p] > 0.5 else 0.7)
        elif name == "bonk":
            place(buf, bonk(), t, 0.9)
        elif name == "home":
            place(buf, thud(0.35, 71), t, 0.4, pan=-0.4)
        elif name == "fit":
            place(buf, drop(), t, 1.0)
        elif name == "pop":
            place(buf, pop(), t, 0.85)
        elif name.startswith("rack_"):
            i = T.POP_ORDER.index(name[5:])
            place(buf, mix(tick(80 + i, 1.2), (0.5, marimba(RACK_NOTE[i], 0.25))), t, 0.4, pan=-0.45)
    return buf


def bed():
    """audio_b's music and motion sounds under the cut layer."""
    buf = buffer(LONG)
    beats = np.arange(0, DUR, T.BEAT)
    groove = lambda t: (t < 5.5) or (12.0 <= t < 15.9) or (t >= 16.5)
    for i, b in enumerate(beats):                                      # 8th-note hats, a soft kick on the beat
        for h, off in ((0.22, 0.0), (0.12, T.BEAT / 2)):
            tb = b + off
            if groove(tb) or (6.3 <= tb < 12.0 and off == 0.0):
                place(buf, hp(tick(500 + 2 * i + int(off > 0), 1.4), 6000), tb, h * (0.6 if 6.3 <= tb < 12.0 else 1.0), pan=0.25)
        if (12.0 <= b < 15.9) or (b >= 16.5 and i % 2 == 0) or (b < 5.0 and i % 2 == 0 and b not in T.LAND.values()):
            place(buf, kick(600 + i, 0.75), b, 0.32)
        if 12.0 <= b < 15.9 and i % 4 in (1, 3):
            place(buf, snare(700 + i, 0.22), b, 0.25)
    # bass: A minor pulse in the groove, F major after the drop
    def bass(m, t, g=0.3):
        x = lp(pluck(hz(m), 0.45, bright=0.5), 900)
        place(buf, x, t, g)
    for b in np.arange(0, 5.5, T.BEAT):
        bass([33, 33, 36, 31][int(b / T.BEAT) % 4], b, 0.26)
    for b in np.arange(12.0, 15.9, T.BEAT):
        bass([29, 29, 36, 33][int((b - 12) / T.BEAT) % 4], b, 0.3)
    for b in np.arange(16.5, DUR, T.BEAT):
        bass([33, 33, 36, 31][int(b / T.BEAT) % 4], b, 0.22)
    # pads: A minor under the jam and the drift (opening as the Moon moves), F major for the fit
    tension = pad([57, 60, 64], 6.1, 12.0, LONG, cutoff=700, gain=0.05)
    tension *= np.clip((np.arange(len(tension)) / SR - 6.1) / 0.6, 0, 1)
    opening = np.clip((np.arange(len(tension)) / SR - 8.0) / 3.5, 0, 1)
    tension = lp(tension, 600) * (1 - opening) + tension * opening
    place(buf, tension, 0, 1.0)
    place(buf, pad([53, 57, 60, 64], 12.0, 15.9, LONG, cutoff=1400, gain=0.045), 0, 1.0)
    # motion: lobs and drops whoosh, the held breath is silent, Neptune's rise is a short riser
    for n in ("Saturn", "Uranus"):
        place(buf, whoosh(T.LAND[n] - T.TOSS[n], 40 + len(n)), T.TOSS[n], 0.35, pan=-0.2)
    place(buf, riser(0.5, 3, 0.8), T.T_NEP_UP, 1.0)
    place(buf, whoosh(0.35, 44), T.T_NEP_UP + 0.65, 0.5)
    place(buf, whoosh(0.85, 45, rising=False), T.T_BACK, 0.35, pan=-0.3)
    place(buf, riser(T.T_DRIFT1 - T.T_DRIFT0 + 0.5, 9, 2.2), T.T_DRIFT0, 1.0)
    place(buf, whoosh(0.35, 46), T.T_NEP2 + 0.65, 0.5)
    last = None                                                        # the gap counter ticks as it counts up
    for k in range(int((T.T_DRIFT1 - T.T_DRIFT0) * 60)):
        t = T.T_DRIFT0 + k / 60
        g = T.gap_label(t)
        if last is not None and g != last:
            place(buf, tick(900 + k, 1.6 if g * 1000 >= T.TOTAL else 1.2), t, 0.16)
        last = g
    # the squeeze: a low creak rising from contact to the pop; the pop's whoosh; Jupiter falling back in
    n = int(SR * (T.T_POP - T.T_CONTACT))
    k = np.arange(n) / n
    creak = np.sin(2 * np.pi * np.cumsum(55 + 40 * k) / SR) * (0.4 + 0.6 * k) * (1 + 0.5 * np.sign(np.sin(2 * np.pi * 27 * k * n / SR)))
    place(buf, lp(creak, 500) * k, T.T_CONTACT, 0.25)
    place(buf, whoosh(0.6, 47), T.T_POP, 0.6)
    place(buf, whoosh(T.DUR - T.T_JUP_IN + T.LAND["Jupiter"], 48, rising=False), T.T_JUP_IN, 0.45)
    return buf


def main():
    a = cut_layer()
    b = reverb(a + bed(), secs=1.8, wet=0.16)
    a = reverb(a, secs=1.2, wet=0.08)
    hold = (int(SR * (T.T_BONK - 0.5)), int(SR * T.T_BONK))           # the held breath: silence in the full mix
    b[hold[0]:hold[1]] *= np.linspace(1, 0, hold[1] - hold[0])[:, None] ** 3
    write(HERE / "build/audio_a.wav", loop_wrap(a, DUR))
    write(HERE / "build/audio_b.wav", loop_wrap(b, DUR))


if __name__ == "__main__":
    main()
