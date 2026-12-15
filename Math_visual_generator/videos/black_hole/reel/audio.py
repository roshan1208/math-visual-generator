"""Sound for the black_hole reel, all synthesized here (core/reel/synth.py voices) on timeline.py's events (cuts.json).
120 BPM, D minor -> D major on the drop. Palette (new for this reel): a deep-space drone and a heartbeat sub, glassy
shimmer instead of drums until the drop.
  build/audio_a.wav  quiet cut sounds only (the kit's onset check)
  build/audio_b.wav  self-contained mix. Frame 0 hits; "not even close" is a dry tape-stop tick; gravity switching on
                     is a long riser with the drone bending down a semitone and back; the arrows get glass clicks; "got
                     this right" swells the pad; one beat of silence before "but left this out"; the Doppler ramp is a
                     second, brighter riser; THE REAL ONE is the drop (sub, crash, D major bells). No fade: the chord
                     rings to the hard cut, re-struck at 25.5 s.
   python audio.py
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[2] / "core"))
sys.path.insert(0, str(HERE))
from reel.synth import (SR, bell, bp, buffer, env, hp, hz, kick, loop_wrap, lp, pad, place, pluck, reverb, riser,  # noqa: E402
                        sub_drop, tick, whoosh, write)
import timeline as T  # noqa: E402

DUR = T.DUR
LONG = DUR + 4.0
CUTS = json.loads((HERE / "cuts.json").read_text())
EV = list(zip(CUTS["cuts"], CUTS["kinds"]))
BEAT = T.BEAT
TL = T.TL


def glass(seed, f0=2400.0, bright=1.0):
    """A small glassy click: a tick plus two short inharmonic partials."""
    n = int(SR * 0.5)
    t = np.arange(n) / SR
    ring = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in ((f0, 0.35, 14), (f0 * 2.76, 0.18, 22)))
    x = 0.6 * tick(seed, bright)
    x = np.pad(x, (0, max(0, n - len(x))))[:n]
    return x + ring


def hit0():
    """Frame 0: a deep, wide impact (low thump + noise bloom)."""
    n = int(SR * 2.0)
    t = np.arange(n) / SR
    body = np.sin(2 * np.pi * np.cumsum(36 + 80 * np.exp(-t / 0.05)) / SR) * env(n, 0.002, 0.9)
    bloom = lp(np.random.default_rng(3).normal(0, 1, n), 900) * env(n, 0.005, 0.6) * 0.5
    return body + bloom


def tape_stop():
    """'Not even close': a dry pitch-falling blip, like a record stopping."""
    n = int(SR * 0.35)
    t = np.arange(n) / SR
    f = 520 * np.exp(-t / 0.08) + 60
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.18) * 0.8


def drop_hit():
    n = int(SR * 3.5)
    x = np.zeros(n)
    x[:int(SR * 0.45)] += kick(77, 1.4)
    sd = sub_drop(3.5)
    x[:len(sd)] += 0.95 * sd
    crash = hp(np.random.default_rng(78).normal(0, 1, n), 4200) * env(n, 0.001, 1.1) * 0.35
    return x + crash


def cut_layer():
    buf = buffer(LONG)
    for t, k in EV:
        if k == "bet":
            place(buf, hit0(), t, 0.9)
            place(buf, glass(1, 1900, 2.2), t, 0.5)
        elif k == "nope":
            place(buf, tape_stop(), t, 0.7)
            place(buf, glass(2, 3100, 2.0), t, 0.45)
        elif k == "real":
            place(buf, drop_hit(), t, 1.0)
            place(buf, glass(9, 2600, 2.6), t, 0.6)
        elif k == "leftout":
            place(buf, glass(6, 1700, 2.4), t, 0.6)
        else:
            place(buf, glass(int(t * 10), 2200 + 150 * (int(t) % 4), 1.8), t, 0.45, pan=0.15 if int(t) % 2 else -0.15)
    return buf


def drone(t0, t1, root=38, bend=None):
    """A slow, dark drone (detuned saws through a low-pass) from t0 to t1; `bend` = (a, b, semitones) glides the pitch."""
    buf = buffer(LONG)
    tt = np.arange(len(buf)) / SR
    semis = np.zeros_like(tt)
    if bend:
        a, b, s = bend
        x = np.clip((tt - a) / (b - a), 0, 1)
        semis = s * np.sin(np.pi * x)                           # down and back
    f = hz(root) * 2 ** (semis / 12)
    ph = np.cumsum(f) / SR
    saw = sum(((ph * m + o) % 1.0) * 2 - 1 for m, o in ((1.0, 0.0), (1.004, 0.3), (0.996, 0.6), (2.0, 0.1)))
    sig = lp(saw * 0.25, 380)
    gate = np.clip((tt - t0) / 0.6, 0, 1) * np.clip((t1 - tt) / 0.3, 0, 1)
    buf += (sig * gate * 0.18)[:, None]
    return buf


def bed():
    buf = buffer(LONG)
    BEND, DOP, REAL = T.BEND, T.DOP, TL["real"]
    # D minor drone from frame 0 to the drop; it bends a semitone down while gravity switches on
    buf += drone(0.0, REAL, 38, bend=(BEND[0], BEND[1], -1.0))
    # heartbeat sub: two soft hits per bar from 3 s, firmer from 8 s, stops for the silence beat (10.5-11)
    for i, b in enumerate(np.arange(3.0, REAL, T.BAR)):
        for dt, g in ((0.0, 1.0), (0.25, 0.6)):
            if 10.5 <= b + dt < 11.0:
                continue
            place(buf, kick(300 + i, 0.7), b + dt, (0.18 if b < 8 else 0.26) * g)
    # glass shimmer 8ths from 8 s to the silence, 16ths through the Doppler ramp
    for i, h in enumerate(np.arange(8.0, 10.5, BEAT / 2)):
        if not any(abs(h - c) < 0.03 for c in CUTS["cuts"]):
            place(buf, hp(tick(500 + i, 1.4), 6000), h, 0.05, pan=0.3 if i % 2 else -0.3)
    for i, h in enumerate(np.arange(DOP[0], REAL, BEAT / 4)):
        if not any(abs(h - c) < 0.03 for c in CUTS["cuts"]):
            place(buf, hp(tick(600 + i, 1.8), 6500), h, 0.04 + 0.08 * (h - DOP[0]) / (REAL - DOP[0]), pan=-0.25)
    # pads: Dm (0-8), swell on "got this right" (Dm add9), Bb under the silence-to-drop, D major from the drop on
    place(buf, pad([50, 53, 57], 0.0, 8.0, LONG, cutoff=900, gain=0.03), 0, 1.0)
    place(buf, pad([50, 53, 57, 64], 8.0, 10.5, LONG, cutoff=1600, gain=0.05), 0, 1.0)
    place(buf, pad([46, 50, 53, 58], 11.0, REAL, LONG, cutoff=1300, gain=0.045), 0, 1.0)
    place(buf, pad([50, 54, 57, 62, 66], REAL, TL["cta"] + 0.2, LONG, cutoff=2600, gain=0.08), 0, 1.0)
    place(buf, pad([38, 45, 50, 54, 57, 62], TL["cta"], DUR + 0.15, LONG, cutoff=2000, gain=0.11), 0, 1.0)
    for j, nn in enumerate([62, 66, 69, 74]):
        place(buf, bell(hz(nn), 3.2), REAL + 0.09 + 0.06 * j, 0.13)
    for j, nn in enumerate([57, 62, 66, 69]):
        place(buf, bell(hz(nn), 2.8), TL["cta"] + 0.04 * j, 0.11)
    # after the drop: a slow bass pulse in D major and soft kicks, so the ending holds its level to the cut
    for i, b in enumerate(np.arange(REAL + T.BAR, DUR, BEAT * 2)):
        place(buf, lp(pluck(hz(38), 0.9, bright=0.5), 500), b, 0.3)
        place(buf, kick(800 + i, 0.8), b, 0.2)
    place(buf, lp(pluck(hz(26), 1.8, bright=0.4), 400), TL["cta"], 0.4)
    # motion + tension
    place(buf, riser(BEND[1] - BEND[0] + 0.6, 11, 1.6), BEND[0] - 0.1, 0.8)
    place(buf, whoosh(1.2, 21, rising=False), TL["back"] - 0.3, 0.3, pan=0.2)
    place(buf, whoosh(1.2, 22, rising=False), TL["under"] - 0.3, 0.3, pan=-0.2)
    place(buf, whoosh(2.4, 23, rising=True), TL["right"] - 0.2, 0.35)              # the push-in
    place(buf, riser(REAL - DOP[0] + 0.0, 12, 2.4), DOP[0] - 0.06, 1.0)           # ends just before the drop
    place(buf, bp(np.random.default_rng(31).normal(0, 1, int(SR * DUR)), 300, 2400), 0, 0.012)   # faint space hiss under everything
    return buf


def main():
    a = cut_layer()
    b = reverb(a + bed(), secs=2.6, wet=0.22)
    a = reverb(a, secs=1.2, wet=0.1)
    (HERE / "build").mkdir(exist_ok=True)
    write(HERE / "build/audio_a.wav", loop_wrap(a, DUR), drive=3.0)
    write(HERE / "build/audio_b.wav", loop_wrap(b, DUR))


if __name__ == "__main__":
    main()
