"""coin_rotation reel sound (our own, synthesized): struck-coin chimes, a rolling purr on stone panned with the coin,
a plucked run that climbs once per spin (two runs = two spins), a bell on each upright face, a ringing E-major chord of
coins on the stamp, and 1x / 2x as an octave in the why.
Writes build/audio_a.wav (the cut hits only: the kit's onset check) and build/audio_b.wav (the mix).
  python videos/coin_rotation/reel/audio.py
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "core"))
from reel.synth import SR, bell, bp, buffer, env, hz, kick, loop_wrap, lp, pad, place, pluck, reverb, riser, sub_drop, tick, whoosh, write  # noqa: E402
from reel.sfx import glass  # noqa: E402

spec = json.loads((HERE / "shots.json").read_text(encoding="utf-8"))
DUR = spec["dur"]
EV = {k: t for t, k in spec["events"]}
LONG = DUR + 4.0
GO, HALF, TWO, WHY, CTA, HOME = EV["go"], EV["half"], EV["two"], EV["why"], EV["cta"], EV["home"]


def coin(f0=2650.0, dur=1.6, seed=0, power=1.0):
    """A struck coin: a bright click plus inharmonic plate partials (thin metal disc ratios)."""
    n = int(SR * dur)
    t = np.arange(n) / SR
    r = np.random.default_rng(seed)
    parts = ((1.0, 0.50, 3.0), (1.59, 0.32, 4.2), (2.14, 0.22, 5.5), (2.65, 0.16, 7.0), (3.6, 0.10, 9.0))
    x = sum(a * np.sin(2 * np.pi * f0 * m * (1 + 0.002 * r.normal()) * t + r.uniform(0, 6.28)) * np.exp(-t * d) for m, a, d in parts)
    x = x * np.minimum(1, t / 0.0008)
    c = bp(r.normal(0, 1, n), 3000, 12000) * env(n, 0.0003, 0.006) * 0.8
    return power * (x + c)


def lap(t):
    """Same lap fraction as the picture (coin_rotation_reel.tsx lapAt)."""
    a = 0.07
    u = np.clip((t - GO) / (TWO - GO), 0, 1)
    vm = 1 / (1 - a)
    return np.where(u < a, vm * u * u / (2 * a), np.where(u > 1 - a, 1 - vm * (1 - u) ** 2 / (2 * a), vm * (u - a / 2)))


def purr():
    """Rolling purr on stone: band-passed noise, ridged at the reeds' contact rate, loudness with speed, panned with B."""
    n = int(SR * LONG)
    t = np.arange(n) / SR
    s = lap(t)
    speed = np.gradient(s) * SR * (TWO - GO)                 # 1.0 at cruise
    phase = 2 * np.pi * np.cumsum(28 * speed) / SR            # reed clicks ~28/s at cruise
    r = np.random.default_rng(7)
    body = bp(r.normal(0, 1, n), 180, 1400) * (0.55 + 0.45 * np.sin(phase) ** 8)
    hiss = bp(r.normal(0, 1, n), 2500, 7000) * 0.18
    x = (body + hiss) * np.clip(speed, 0, 1.2) * 0.22
    pan = -np.sin(2 * np.pi * s) * 0.6                         # B's x: west = left
    l, rr = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    out = np.zeros((n, 2))
    out[:, 0], out[:, 1] = x * l * 1.414, x * rr * 1.414
    return out


A = buffer(LONG)      # the cut hits (one onset per event)
B = buffer(LONG)      # everything else

# frame 0: a coin set down on stone (click + ring) and a soft low thump
place(A, coin(2650, 1.8, 1, 1.0), 0.0, 0.55)
place(B, coin(2480, 1.4, 2, 0.6), 0.055, 0.35, pan=0.2)
place(B, kick(1, 0.6), 0.0, 0.45)
place(B, bell(hz(52), 3.0), 0.0, 0.10)
place(A, glass(3, 2900), EV["rules"], 0.30, pan=-0.1)
place(B, whoosh(1.7, 1, rising=True), 0.15, 0.20)

# go: a flick, then the purr for the whole lap
place(A, tick(4, 1.2), GO, 0.7)
place(B, coin(3100, 0.6, 5, 0.5), GO, 0.25, pan=0.1)
B += purr()

# a plucked run that climbs once per spin: E major from E4, 9 steps per spin, the second spin an octave up
scale = [64, 66, 68, 69, 71, 73, 75, 76, 78]
for i in range(1, 18):
    tt = GO + 0.5 * i
    if abs(tt - HALF) < 0.01 or abs(tt - TWO) < 0.01:
        continue
    note = scale[(i - 1) % 9] + (12 if i > 9 else 0)
    place(B, pluck(hz(note), 0.6, 1.3), tt, 0.16 + 0.05 * (i % 9) / 9, pan=float(-np.sin(2 * np.pi * lap(np.array([tt]))[0]) * 0.4))
    place(B, tick(10 + i, 1.4), tt, 0.10)

# half: upright #1
place(A, coin(2650, 2.0, 11, 1.0), HALF, 0.5, pan=0.0)
place(B, bell(hz(76), 2.6), HALF, 0.28)
place(B, kick(12, 0.7), HALF, 0.40)

# build into the stamp
place(B, riser(2.4, 13, 0.8), TWO - 2.4, 0.22)

# two: the stamp, the loudest moment; a chord of ringing coins
place(A, kick(14, 1.3), TWO, 0.9)
place(B, sub_drop(3.0), TWO, 0.55)
for j, (note, dt) in enumerate(((52, 0.0), (64, 0.0), (68, 0.03), (71, 0.06), (76, 0.09), (80, 0.12))):
    place(B, bell(hz(note), 4.0), TWO + dt, 0.20 if note > 60 else 0.14, pan=(j - 2.5) * 0.15)
for j in range(7):
    place(B, coin(2400 + 170 * j, 2.2, 20 + j, 0.7), TWO + 0.02 + 0.045 * j, 0.22, pan=(j - 3) * 0.2)
B += pad([52, 59, 64, 68, 71], TWO, WHY + 0.6, LONG, cutoff=1100, gain=0.05)[:, None] * np.array([[1, 1]])

# why: dashes tick on as the loop draws; 1x and 2x as an octave (E4 then E5)
place(A, glass(30, 2300), WHY, 0.35)
for i in range(8):
    place(B, glass(31 + i, 2600 + 60 * i), WHY + 0.2 + 0.14 * i, 0.12, pan=-0.6 + 0.17 * i)
place(B, pluck(hz(64), 1.2, 1.0), WHY + 0.6, 0.35, pan=-0.3)
place(B, pluck(hz(76), 1.2, 1.0), WHY + 0.95, 0.35, pan=0.3)
place(B, bell(hz(76), 2.4), WHY + 0.95, 0.10, pan=0.3)
B += pad([52, 59, 64, 71], WHY, HOME + 0.5, LONG, cutoff=800, gain=0.035)[:, None] * np.array([[1, 1]])

# cta + home: a soft tick, then the camera settles back down (a falling whoosh into frame 0's coin)
place(A, tick(40, 1.0), CTA, 0.45)
place(B, pluck(hz(71), 0.8), CTA, 0.18)
place(A, glass(41, 2200), HOME, 0.25)
place(B, whoosh(1.0, 42, rising=False), HOME, 0.18)
# the loop pulls forward: a chord under the descent and a reversed coin ring that swells into frame 0's clink
B += pad([52, 59, 64, 68, 71], CTA - 0.2, DUR, LONG, cutoff=1300, gain=0.07)[:, None] * np.array([[1, 1]])
for j, (note, tt) in enumerate(((64, HOME), (68, HOME + 0.25), (71, HOME + 0.5), (76, HOME + 0.75))):
    place(B, pluck(hz(note), 0.9, 1.2), tt, 0.24, pan=-0.3 + 0.2 * j)
sw = coin(2650, 1.4, 43, 1.0)[::-1] + 0.6 * bell(hz(76), 1.4)[::-1]
place(B, sw * np.linspace(0, 1, len(sw)) ** 1.5, DUR - len(sw) / SR, 0.42)

B = reverb(A + B, secs=2.0, wet=0.22)
A = reverb(A, secs=1.2, wet=0.1)
out = HERE / "build"
write(out / "audio_a.wav", loop_wrap(A, DUR), drive=1.2)
write(out / "audio_b.wav", loop_wrap(B, DUR), drive=1.25)
