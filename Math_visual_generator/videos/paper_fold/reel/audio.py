"""Sound for the paper_fold reel, all synthesized here (core/reel/synth.py voices), on timeline.py's beat events (cuts.json).
  build/audio_a.wav  quiet cut sounds only (a paper snap on every fold, bigger hits on the landmark folds, the dive and
                     the loop's downbeat): a trend sound attached in-app from 0:00 plays over it
  build/audio_b.wav  self-contained, 120 BPM, D major pentatonic. Every fold rings one step of an endlessly rising
                     (Shepard) pentatonic bell: 42 doublings that never run out of pitch. The beat builds through the
                     room, the roofs and the clouds (muffled inside the cloud), opens into space, thins to a pad for the
                     to-scale Earth-Moon view where each fold is a boom, rolls up for "one more fold?", lands on the
                     Moon, and the dive glides the bell back down 41 steps onto fold 1 at 0:00. Loops seamlessly.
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
EV = list(zip(CUTS["cuts"], CUTS["kinds"], CUTS["folds"]))
rng = np.random.default_rng(42)
tt = np.arange(NS) / SR
BEAT, BAR = T.BEAT, T.BAR
PENT = [0, 2, 4, 7, 9]                      # D major pentatonic, relative to D
D0 = 50                                     # D3


def mono(n):
    return np.zeros(int(n))


# ---- voices --------------------------------------------------------------------------------------------------

def paper_snap(n, seed, big=0.0):
    """A fold landing: a crisp paper crack (bright band noise, very short) over a dull pressed-paper thud."""
    r = np.random.default_rng(seed)
    N = int(SR * 0.35)
    crack = bp(r.normal(0, 1, N), 2600, 11000, 2) * env(N, 0.0006, 0.006 + 0.004 * r.random())
    rustle = bp(r.normal(0, 1, N), 900, 5000, 2) * env(N, 0.002, 0.035)
    t = np.arange(N) / SR
    thud = np.sin(2 * np.pi * np.cumsum(120 + 90 * np.exp(-t / 0.02)) / SR) * env(N, 0.001, 0.05 + 0.1 * big)
    return 0.9 * crack + 0.35 * rustle + (0.25 + 0.6 * big) * thud


def swish(secs, seed, bright=1.0):
    """The flap / column moving before it lands (rising air)."""
    secs = max(0.08, secs)
    return whoosh(secs, seed, rising=True) * (0.6 + 0.4 * bright)


def shepard(step, dur=1.2, center=76.0, width=11.0):
    """One step of an endless rising pentatonic bell: the same pitch class in every octave, weighted by a fixed
    bell curve over absolute pitch, so 42 steps up (and 41 back down) never leave the range."""
    pc = D0 + PENT[step % 5] + 12 * (step // 5)
    n = int(SR * dur)
    x = np.zeros(n)
    base = pc - 12 * 8
    for k in range(16):
        m = base + 12 * k + 12 * 0
        w = np.exp(-0.5 * ((m - center) / width) ** 2)
        if w < 0.02 or m < 36 or m > 110:
            continue
        x += w * pluck(hz(m), dur, bright=1.4)[:n]
    return x


def boom(power=1.0, seed=0):
    return np.tanh(1.3 * kick(seed, 1.2 * power) + 0.6 * power * np.pad(sub_drop(2.0), (0, 0))[: int(SR * 0.45)])


def crash_cym(seed, secs=2.5):
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    return hp(r.normal(0, 1, n), 4500) * env(n, 0.001, 0.6) * 0.5


# ---- layers --------------------------------------------------------------------------------------------------

def fold_window(n):
    a, b = T.step_window(n)
    return a, b


def cut_layer(buf, scale=1.0, boom_k=1.0):
    """Every beat event: a paper snap with a crisp top (the onset check reads it), sized by the event."""
    for i, (t, k, n) in enumerate(EV):
        big = {"flap": 0.0, "fold": min(1.0, n / 40), "crash": 1.0, "eiffel": 0.8, "cloud": 0.8, "space": 0.9, "iss": 0.8,
               "pull": 1.0, "moon": 1.0, "loop": 0.6, "dive": 0.5}[k]
        place(buf, paper_snap(n, 300 + i, big), t, 0.55 * scale, pan=0.0, wrap=True)
        if k in ("crash", "eiffel", "cloud", "space", "iss", "pull", "moon") or (k == "fold" and n >= 38):
            place(buf, boom(0.8 + 0.4 * (k == "moon"), 500 + i), t, 0.5 * scale * boom_k, wrap=True)
        if k == "loop":
            place(buf, kick(9, 0.8), t, 0.35 * scale, wrap=True)
        if k == "dive":
            place(buf, tick(11, 1.4), t, 0.4 * scale, wrap=True)


def motion_layer(buf, scale=1.0):
    """The air before each landing: a swish over the fold's own motion window."""
    for n in range(1, 43):
        a, b = fold_window(n)
        L = b - a
        if n == 1:
            a, L = 0.0, b                              # fold 1's swish starts on the seam (its first half is under the dive)
        place(buf, swish(L, 40 + n, min(1, n / 20)), a, 0.22 * scale, pan=0.15 * np.sin(n), wrap=True)


def bells(buf):
    for n in range(1, 43):
        t = T.FOLD_T[n - 1] if n not in T.CROSS else T.FOLD_T[n - 1]
        g = 0.10 if n <= 37 else 0.16
        place(buf, shepard(n, 1.6 if n >= 38 else 0.9), t, g, pan=0.25 * np.sin(1.7 * n), wrap=True)
    # the dive: the bell glides back down 41 steps while the counter rolls 42 -> 1, landing on fold 1's pitch at 0:00
    r0, r1 = T.TL["roll"]
    steps = np.arange(41)
    for j in steps:
        k = j / 40
        tj = r0 + (r1 - r0) * (1 - (1 - k) ** 1.0) ** 1.0
        tj = r0 + (r1 - r0) * (3 * k ** 2 - 2 * k ** 3)
        place(buf, shepard(41 - j, 0.35), tj, 0.045, pan=0.3 * np.sin(j), wrap=True)


def beat(buf):
    """Drums and bass by section (seconds): the build, the clouds (muffled later), space, the Earth-Moon view."""
    for i, t in enumerate(np.arange(0, DUR, BEAT / 2)):
        q = i % 2
        bt = i // 2
        if 2.0 <= t < 17.95:
            if q == 0:
                place(buf, kick(700 + i, 0.9), t, 0.38)
            if bt % 2 == 1 and q == 0 and t >= 6.0:
                place(buf, snare(800 + i, 0.22), t, 0.22, pan=0.05)
            hat = hp(rng.normal(0, 1, int(0.03 * SR)), 7500) * env(int(0.03 * SR), 0.0005, 0.010)
            place(buf, hat, t, 0.05 + 0.03 * q, pan=0.35)
            if t >= 6.0 and q == 1:
                place(buf, hat, t + BEAT / 4, 0.035, pan=-0.3)
            if t >= 6.0 and q == 0:
                note = [38, 38, 45, 43][(bt // 2) % 4]
                place(buf, lp(pluck(hz(note), 0.45, 0.5), 500) * 2.0, t, 0.30)
        elif 18.0 <= t < 22.0 and q == 0 and bt % 2 == 0:
            place(buf, tick(900 + i, 0.9), t, 0.12, pan=0.2)
        elif 22.0 <= t < 24.0:
            # the suspense: a snare roll that speeds up into fold 42
            pass
    # snare roll 22.35 -> 24.0
    k = 0
    tr = 22.35
    while tr < T.TL["moon"] - 0.03:
        gap = 0.25 * (1 - (tr - 22.35) / 1.75) + 0.035
        place(buf, snare(950 + k, 0.12), tr, 0.05 + 0.18 * (tr - 22.35) / 1.65, pan=0.1 * np.sin(k))
        tr += gap
        k += 1


def music():
    m = np.zeros((NS, 2))
    # pads: D(add9) in the room, G/D up the city, Bm in the cloud, D/A in space, a wide Dmaj9 for Earth-Moon, A for the
    # suspense, D on the Moon
    for notes, a, b, cut, g in (([50, 57, 62, 64, 66], -0.05, 6.0, 900, 0.028), ([43, 50, 55, 59, 62], 6.0, 10.0, 1200, 0.028),
                                 ([47, 54, 59, 62, 66], 10.0, 12.0, 700, 0.03), ([45, 50, 57, 62, 64], 12.0, 18.0, 1500, 0.028),
                                 ([38, 50, 57, 61, 64, 69], 18.0, 22.35, 1100, 0.034), ([45, 52, 57, 61, 64], 22.35, 24.0, 1800, 0.036),
                                 ([38, 50, 57, 62, 66, 69, 74], 24.0, 26.6, 1600, 0.04), ([50, 57, 62, 64, 66], 26.6, DUR + 0.05, 1000, 0.03)):
        x = pad(notes, a - 0.05, b + 0.05, DUR, cut, g)
        m[:, 0] += x
        m[:, 1] += np.roll(x, int(0.011 * SR))
    beat(m)
    bells(m)
    # risers into the roof, the clouds' exit, space, the side view and the Moon
    for t_end, secs, g in ((6.0, 1.0, 0.8), (12.0, 1.0, 0.6), (14.0, 1.5, 0.6), (18.0, 1.0, 0.9), (24.0, 1.65, 1.3)):
        place(m, riser(secs, int(t_end * 10), g), t_end - secs, 1.0)
    for t, g in ((6.0, 0.35), (12.0, 0.25), (14.0, 0.3), (18.0, 0.35), (24.0, 0.5)):
        place(m, crash_cym(int(t * 7)), t, g, pan=-0.2)
        place(m, air(3.0, int(t)), t, 0.2, pan=0.2)
    # the Moon: a bright chord over the boom
    place(m, sum(bell(hz(n), 3.5) for n in (74, 78, 81, 86)) * 0.07, T.TL["moon"], 1.0)
    # the dive: a falling whoosh, then the white swells and lands on 0:00
    place(m, whoosh(1.1, 77, rising=False) * 1.4, T.TL["dive"][0], 1.0)
    place(m, whoosh(0.5, 78, rising=True) * 1.0, DUR - 0.5, 1.0, wrap=True)
    # inside the cloud deck the whole mix goes muffled
    k = np.clip(1 - np.abs((tt - 11.5) / 0.6), 0, 1)[:, None]
    m = m * (1 - 0.65 * k) + np.stack([lp(m[:, 0], 600), lp(m[:, 1], 600)], 1) * 0.65 * k
    return m


def build_b():
    cuts = np.zeros((NS, 2))
    cut_layer(cuts, 0.9)
    motion_layer(cuts, 1.0)
    m = music()
    # the build: quiet at the desk, full from the roof
    ramp = (0.55 + 0.45 * np.clip((tt - 1.5) / 4.5, 0, 1))[:, None]
    full = (cuts + m) * ramp
    wet = reverb(np.vstack([full, np.zeros((int(2.5 * SR), 2))]), 2.2, 0.2)
    return loop_wrap(wet, DUR)


def build_a():
    buf = np.zeros((NS, 2))
    cut_layer(buf, 0.6, boom_k=0.6)
    motion_layer(buf, 0.5)
    wet = reverb(np.vstack([buf, np.zeros((int(1.0 * SR), 2))]), 0.8, 0.12, seed=9)
    return loop_wrap(wet, DUR)


def main():
    b = HERE / "build"
    write(b / "audio_a.wav", build_a())
    write(b / "audio_b.wav", build_b())


if __name__ == "__main__":
    main()
