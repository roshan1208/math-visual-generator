"""Sound for the gravity_tunnel reel (v2), all synthesized here (core/reel/synth.py voices), on timeline.py's events
(cuts.json). 120 BPM, A minor -> A major.
  build/audio_a.wav  quiet cut sounds only (kept for the kit's onset check; no trendsync export since 2026-12-14)
  build/audio_b.wav  self-contained. The release clack starts a pulse; a low whirr follows the balls' true speed; the
                     push-in is a rising whoosh; at 8 s (ball 2 through the core, top speed) an accelerating snare roll
                     lands with a core boom; the groove runs to 13 s, where the photo-finish strips slide in with a shutter
                     snap and ticking 16ths climb into a riser. The dead heat at 16 s is the drop (sub, crash, A major
                     bells). It does not fade: the A major chord rings on, and at 18 s a resolving hit (low thunk, a lower
                     bell chord) lands the ending, still ringing at the hard cut back to 0:00.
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

def shutter(seed=60):
    """The photo-finish strips snapping in: two fast mechanical clicks."""
    n = int(SR * 0.25)
    x = np.zeros(n)
    for j, dt in enumerate((0.0, 0.045)):
        c = 0.7 * tick(seed + j, 2.4)
        m = int(SR * 0.02)
        c[:m] += 0.4 * bp(np.random.default_rng(seed + 9 + j).normal(0, 1, m) * env(m, 0.0005, 0.01), 2500, 9000)
        i = int(dt * SR)
        x[i:i + len(c)] += c[: n - i]
    return x


def boom(seed=70, dur=1.6):
    """Ball 2 through the core: a deep, warm thump with a slow tail."""
    n = int(SR * dur)
    t = np.arange(n) / SR
    body = np.sin(2 * np.pi * np.cumsum(38 + 70 * np.exp(-t / 0.06)) / SR) * env(n, 0.003, 0.7)
    air = lp(np.random.default_rng(seed).normal(0, 1, n), 400) * env(n, 0.01, 0.5) * 0.4
    return body + air


def cut_layer():
    buf = buffer(LONG)
    for t, k in EV:
        if k == "release":
            place(buf, clack(), t, 1.0)
        elif k == "text":
            place(buf, pop(int(t * 10), 1.4), t, 0.45)
        elif k == "push":
            place(buf, pop(41, 1.8), t, 0.45, pan=0.2)
        elif k == "mid":
            place(buf, snare(88, 0.35), t, 0.8)
            place(buf, pop(89, 2.0), t, 0.4)
            place(buf, boom(), t, 0.8)
        elif k == "why":
            place(buf, pop(90, 1.6), t, 0.5, pan=-0.2)
        elif k == "bands":
            place(buf, shutter(), t, 0.9)
        elif k == "finish":
            place(buf, finish_hit(), t, 1.0)
            place(buf, pop(92, 2.4), t, 0.6)
        elif k == "settle":
            place(buf, pop(96, 2.6), t, 0.9)
            place(buf, boom(97, 2.0), t, 0.45)
    return buf


def bed():
    buf = buffer(LONG)
    tt = np.arange(len(buf)) / SR
    beats = np.arange(0, DUR, BEAT)
    BANDS, FIN, SET = T.TL["bands"], T.FINISH, T.TL["settle"]
    # the groove: kicks from 0.5 s (soft) to the strips; hats 8ths 4-12 s; snares on 2 & 4 from 8 s
    for i, b in enumerate(beats):
        if 0.5 <= b < BANDS:
            place(buf, kick(600 + i, 0.8), b, 0.22 if b < 4 else 0.3)
        if 8.0 < b < BANDS and i % 4 in (1, 3):
            place(buf, snare(700 + i, 0.2), b, 0.18)
    for i, h in enumerate(np.arange(4.0, 12.0, BEAT / 2)):
        if not any(abs(h - c) < 0.03 for c in CUTS["cuts"]):
            place(buf, hp(tick(900 + i, 1.6), 6000), h, 0.06, pan=0.35)
    for i, h in enumerate(np.arange(BANDS, FIN, BEAT / 4)):           # 16ths: the photo finish closing in
        if not any(abs(h - c) < 0.03 for c in CUTS["cuts"]):
            place(buf, hp(tick(950 + i, 1.8), 6500), h, 0.05 + 0.07 * (h - BANDS) / (FIN - BANDS), pan=-0.3)
    # the half-way roll: an accelerating snare roll from 6 s into the hit at 8 s
    for j, h in enumerate(accel(6.0, T.MID, 20, 2.2)):
        place(buf, snare(1000 + j, 0.12), h, 0.04 + 0.14 * (j / 20) ** 2)
    # bass + chords: Am F C G per bar to the strips, a held E (the dominant) under the photo finish, A major after the drop
    prog = [(45, [57, 60, 64]), (41, [57, 60, 65]), (48, [55, 60, 64]), (43, [55, 59, 62])]
    for bar in range(int(BANDS // T.BAR) + 1):
        root, chord = prog[bar % 4]
        t0 = bar * T.BAR
        t1 = min(t0 + T.BAR, BANDS)
        for k8 in range(8):
            tb = t0 + k8 * BEAT / 2
            if tb < 2.0 or tb >= BANDS:
                continue
            place(buf, lp(pluck(hz(root), 0.4, bright=0.6), 700), tb, 0.2 if k8 % 2 == 0 else 0.12)
        if t1 > t0:
            place(buf, pad(chord, t0, t1, LONG, cutoff=1500, gain=0.03), 0, 1.0 if t0 >= 2.0 else 0.6)
    place(buf, pad([52, 56, 59, 62], BANDS, FIN, LONG, cutoff=1300, gain=0.035), 0, 1.0)
    for k8 in range(int((FIN - BANDS) / (BEAT / 2))):
        place(buf, lp(pluck(hz(40), 0.35, bright=0.5), 600), BANDS + k8 * BEAT / 2, 0.14 + 0.06 * k8 / 8)
    # the landing: A major rings from the drop to the cut (no fade), re-voiced lower on the resolving hit at 18 s
    place(buf, pad([57, 61, 64, 69], FIN, SET + 0.2, LONG, cutoff=2400, gain=0.06), 0, 1.0)
    place(buf, pad([45, 52, 57, 61, 64], SET, DUR + 0.15, LONG, cutoff=1800, gain=0.11), 0, 1.0)
    for j, nn in enumerate([69, 73, 76, 81]):
        place(buf, bell(hz(nn), 3.0), FIN + 0.09 + 0.06 * j, 0.12)
    for j, nn in enumerate([57, 64, 69, 73]):
        place(buf, bell(hz(nn), 2.6), SET + 0.04 * j, 0.10)
    place(buf, lp(pluck(hz(33), 1.8, bright=0.4), 500), SET, 0.45)
    place(buf, kick(95, 1.1), SET + 0.004, 0.5)                     # the settle's weight (bed only, so the click stays the onset)
    # the balls: a low whirr that follows their true speed (all the same fraction of top speed)
    v = speed_curve(tt)
    noise = np.random.default_rng(5).normal(0, 1, len(tt))
    whirr = bp(noise, 120, 900) * 0.35 + np.sin(2 * np.pi * np.cumsum(70 + 150 * v) / SR) * 0.25
    buf += (whirr * v ** 1.6 * 0.22)[:, None]
    # motion + tension
    place(buf, whoosh(1.8, 41, rising=True), T.TL["push"][0] - 0.1, 0.4, pan=-0.2)
    place(buf, whoosh(1.6, 42, rising=False), T.TL["why"][0] - 0.4, 0.35, pan=0.2)
    place(buf, whoosh(0.9, 43, rising=True), BANDS - 0.35, 0.3)
    place(buf, riser(2.0, 9, 2.2), FIN - 2.06, 1.0)                 # ends just before the hit, so the hit cuts clean
    return buf


def main():
    a = cut_layer()
    b = reverb(a + bed(), secs=2.2, wet=0.2)
    a = reverb(a, secs=1.2, wet=0.1)
    write(HERE / "build/audio_a.wav", loop_wrap(a, DUR), drive=3.0)          # sparse, peaky hits: firmer soft-clip so -24 LUFS fits under -6 dBTP
    write(HERE / "build/audio_b.wav", loop_wrap(b, DUR))


if __name__ == "__main__":
    main()
