"""Sound for the time_dilation reel, all synthesized here, on timeline.py's beat events (cuts.json).
  build/audio_a.wav  quiet cut sounds only (the impact, the line, the km ticks, the landing): a trend sound attached
                     in-app from 0:00 plays over it
  build/audio_b.wav  self-contained, D minor -> B-flat major at the landing, 120 BPM: the impact (a hit on frame 0);
                     a warning tone at the line; Earth's clock ticking faster as it races; a rising blip per km;
                     glassy pings as other muons decay; a held breath; the detector beep on the drop; whooshes on
                     every camera move; the cosmic ray's zap into the seam (tails wrap round the seam)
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
from reel.synth import (SR, air, bell, bp, buffer, env, hp, hz, kick, loop_wrap, lp, pad, place, pluck, reverb, riser,  # noqa: E402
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


def impact():
    """The cosmic ray hitting the air: a deep hit, a bright crack, a shimmer of the shower."""
    n = int(SR * 1.6)
    r = np.random.default_rng(4)
    crackle = bp(r.normal(0, 1, n), 3000, 12000) * env(n, 0.001, 0.35) * (r.random(n) < 0.06)
    return mix((1.0, kick(3, 1.3)), (0.7, snare(5, 0.35)), (0.7, sub_drop(2.0)), (0.35, air(1.5, 6)), (0.5, crackle),
               (0.7, tick(7, 1.6)))


def warning():
    """The line: a tense minor-second pair under a snare."""
    w = (tone(hz(74), 0.9, 0.004, 0.35) + 0.8 * tone(hz(75), 0.9, 0.004, 0.35)) * 0.35
    return mix((0.9, snare(31, 0.3)), (0.6, kick(32, 0.8)), (1.0, w), (0.7, tick(33, 1.5)))


def km_blip(i):
    """A km mark passing: a crisp tick and a glassy blip that climbs as the ground gets closer."""
    m = 62 + [0, 2, 3, 5, 7, 8, 10, 12, 14, 15, 17, 19, 20, 22][i]
    return mix((0.8, tick(40 + i, 1.4)), (0.35, pluck(hz(m), 0.35, bright=1.6)))


def beep():
    """The detector: two short pure beeps."""
    b = tone(1975.5, 0.09, 0.002, 0.05)
    out = np.zeros(int(SR * 0.35))
    out[: len(b)] += b
    out[int(SR * 0.14): int(SR * 0.14) + len(b)] += b
    return out


def drop():
    chord = sum(bell(hz(m), 3.0) for m in (58, 62, 65, 69)) / 4                 # B-flat major 7: it made it
    return mix((1.0, kick(7, 1.4)), (0.6, snare(11, 0.4)), (0.9, sub_drop(2.8)), (0.4, chord), (0.55, beep()),
               (0.7, tick(12, 1.6)))


def decay_ping(seed, loud=1.0):
    r = np.random.default_rng(seed)
    f = r.uniform(2300, 3600)
    n = int(SR * 0.3)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * f * t) * env(n, 0.001, 0.05) + 0.4 * np.sin(2 * np.pi * f * 1.5 * t) * env(n, 0.001, 0.03)
    return x * loud


def cut_layer():
    buf = buffer(LONG)
    for t, name in EV:
        if name == "impact":
            place(buf, impact(), t, 1.0)
        elif name == "line":
            place(buf, warning(), t, 0.85)
        elif name.startswith("km"):
            i = 14 - int(name[2:])
            place(buf, km_blip(i), t, 0.55, pan=-0.25)
        elif name == "land":
            place(buf, drop(), t, 1.0)
    return buf


def bed():
    buf = buffer(LONG)
    tt = np.arange(len(buf)) / SR
    # Earth's clock: soft 8th ticks from the panel's arrival, 16ths once it is "overdue", louder as it races
    for i in range(int(T.T_LAND / (T.BEAT / 4))):
        tb = i * T.BEAT / 4
        if tb < 0.5:
            continue
        on8 = i % 2 == 0
        if tb < T.T_LINE and not on8:
            continue
        g = (0.07 if tb < T.T_LINE else 0.05 + 0.08 * (tb - T.T_LINE) / (T.T_LAND - T.T_LINE)) * (1.0 if on8 else 0.6)
        if 17.5 <= tb < T.T_LAND:
            continue                                       # the held breath
        place(buf, hp(tick(500 + i, 1.5), 5000), tb, g, pan=0.3)
    # the groove: a pulse from 6 s, snares on 2 and 4 from 12 s, out for the held breath
    for i, b in enumerate(np.arange(0, DUR, T.BEAT)):
        if 6.0 <= b < 17.5:
            place(buf, kick(600 + i, 0.7), b, 0.28 if b < 12 else 0.34)
        if 12.0 <= b < 17.5 and i % 4 in (1, 3):
            place(buf, snare(700 + i, 0.2), b, 0.2)
        if 18.0 <= b < 21.0 and i % 2 == 0:
            place(buf, kick(800 + i, 0.7), b, 0.22)
    # bass: D minor pulse, B-flat at the landing
    def bass(m, t, g):
        place(buf, lp(pluck(hz(m), 0.5, bright=0.5), 800), t, g)
    for i, b in enumerate(np.arange(4.0, 17.5, T.BEAT)):
        bass([38, 38, 41, 36][(i // 2) % 4], b, 0.24 if b < 12 else 0.3)
    for i, b in enumerate(np.arange(18.0, 21.0, T.BEAT)):
        bass([34, 34, 41, 38][i % 4], b, 0.24)
    # pads: D minor opening as it falls; B-flat major 7 at the landing; D minor returns before the seam
    dm = pad([50, 53, 57, 62], 0, 18.0, LONG, cutoff=1400, gain=0.045)
    dm *= (0.55 + 0.45 * np.clip(tt / 17.5, 0, 1))
    place(buf, dm, 0, 1.0)
    place(buf, pad([46, 50, 53, 57, 62], 18.0, 21.4, LONG, cutoff=1800, gain=0.05), 0, 1.0)
    back = pad([50, 53, 57, 62], 21.0, LONG, LONG, cutoff=1400, gain=0.045) * np.clip((tt - 21.0) / 0.9, 0, 1) * 0.55
    place(buf, back, 0, 1.0)
    # motion: the pull-back, the pull-out, the push-in; the riser into the drop; the cosmic ray's zap into the seam
    place(buf, whoosh(2.0, 41, rising=False), 2.6, 0.45, pan=-0.2)
    place(buf, whoosh(1.2, 42, rising=False), 19.3, 0.45)
    place(buf, whoosh(1.2, 43), 20.8, 0.45, pan=0.2)
    place(buf, riser(2.5, 9, 2.4), 15.0, 1.0)
    n = int(SR * T.PRIMARY_IN)
    k = np.arange(n) / n
    zap = np.sin(2 * np.pi * np.cumsum(5200 - 3800 * k) / SR) * k ** 2 * 0.12
    place(buf, zap, DUR - T.PRIMARY_IN, 1.0)
    # pings: other muons decaying (the two beside the hero louder)
    for m in T.RAIN:
        if m["hd"] <= 0:
            continue
        span = (m["hb"] - m["hd"]) / (T.V * math.cos(m["th"]))
        for c in (-1, 0, 1):
            td = T.lab_inv(m["b"] + c * T.PERIOD_US + span)
            if 0 <= td < DUR and not (17.4 <= td < 18.05) and not any(abs(td - x) < 0.04 for x in CUTS["cuts"]):
                scripted = m["seed"] >= 100
                place(buf, decay_ping(900 + m["seed"], 1.0), td, 0.22 if scripted else 0.06,
                      pan=float(np.clip((m["x"] - 540) / 540, -0.8, 0.8)))
    return buf


def main():
    a = cut_layer()
    b = reverb(a + bed(), secs=2.0, wet=0.2)
    a = reverb(a, secs=1.2, wet=0.1)
    hold = (int(SR * 17.5), int(SR * 18.0))                             # the held breath before the landing
    b[hold[0]:hold[1]] *= (1 - 0.8 * np.linspace(0, 1, hold[1] - hold[0]) ** 0.5)[:, None]
    write(HERE / "build/audio_a.wav", loop_wrap(a, DUR))
    write(HERE / "build/audio_b.wav", loop_wrap(b, DUR))


if __name__ == "__main__":
    main()
