"""Sound for slice_einstein, all synthesized here (nothing from the trend clip), on cuts.json's 254 cut times.
  build/audio_a.wav  quiet knife cuts only: the trend sound is attached in-app over it ("Use audio"), from 0:00
  build/audio_b.wav  self-contained: the cuts are the beat (knife + kick + a climbing pluck line), a pad and riser
                     that build to the last cut, the reveal hit at 24.19 s, soft bells for the lines, glass sweeps
                     for the heals, silence before the loop point.
   python audio.py
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "core"))
from reel.synth import SR, bell, bp, env, hp, hz, kick, knife, lp, place, pluck, reverb, write  # noqa: E402

HERE = Path(__file__).parent
DUR = 29.0
NS = int(SR * DUR)
CUTS = json.loads((HERE / "cuts.json").read_text())["cuts"]
SIZES = [1, 1, 2, 2, 4, 4, 8, 8, 16, 16, 32, 32, 64, 64]
T_LAST = CUTS[-1]
TL = {"lineA": 25.4, "lineB": 26.35, "end": 27.7, "heal1": (25.3, 25.85), "heal2": (28.22, 28.78)}
rng = np.random.default_rng(1921)


def run_index():
    idx, k = [], 0
    for hl, n in enumerate(SIZES):
        for j in range(n):
            idx.append((hl, j, n))
            k += 1
    return idx


def line_pos():
    """Normalised knife position of every cut (for stereo placement of vertical cuts)."""
    out = []
    for hl, n in enumerate(SIZES):
        L = hl // 2 + 1
        ps = [(2 * j + 1) / (1 << L) for j in range(n)]
        if L % 2 == 0:
            ps.reverse()
        out += [(hl % 2 == 0, p) for p in ps]
    return out


def cuts_layer(buf, gain):
    pos = line_pos()
    for i, t in enumerate(CUTS):
        dt = CUTS[i] - CUTS[i - 1] if i else 0.6
        v, p = pos[i]
        place(buf, knife(dt, 1000 + i), t - 0.002, gain, pan=(p - 0.5) * 0.7 if v else 0.0)


def build_b():
    buf = np.zeros((NS, 2))
    cuts_layer(buf, 0.55)
    idx = run_index()
    # D minor; one chord per half-level, the arpeggio climbing an octave every two levels
    chords = [[62, 65, 69, 72], [58, 62, 65, 69], [65, 69, 72, 76], [60, 64, 67, 72]]
    last_kick = -9.0
    music = np.zeros((NS, 2))
    for i, t in enumerate(CUTS):
        hl, j, n = idx[i]
        dt = CUTS[i] - CUTS[i - 1] if i else 0.6
        ch = chords[hl % 4]
        oct_ = 12 * min(2, hl // 5)
        note = ch[j % 4] + oct_ + (12 if (j // 4) % 2 and n >= 16 else 0)
        place(music, pluck(hz(note), dur=min(0.6, 0.12 + dt * 1.6), bright=0.7 + 0.1 * hl), t, 0.16 * (0.75 + 0.25 * min(1, dt / 0.3)),
              pan=0.25 * np.sin(i * 1.7))
        if t - last_kick >= 0.19 or j == 0:          # the kick follows the cuts up to ~5 per second
            place(music, kick(i, 1.0 if j == 0 else 0.75), t, 0.55 if j == 0 else 0.42)
            last_kick = t
    # pad: the current chord, low-passed, opening up as the cuts speed up; ducks in each run's pause
    tt = np.arange(NS) / SR
    pad = np.zeros(NS)
    starts = [CUTS[sum(SIZES[:h])] for h in range(len(SIZES))] + [T_LAST]
    for h in range(len(SIZES)):
        a, b = starts[h] - 0.02, starts[h + 1] + 0.02
        m = (tt >= a) & (tt < b)
        for nn in chords[h % 4]:
            f0 = hz(nn - 12)
            pad[m] += np.sin(2 * np.pi * f0 * tt[m] + np.sin(2 * np.pi * 0.3 * tt[m])) + 0.4 * np.sin(2 * np.pi * f0 * 2.003 * tt[m])
    pad_env = np.clip((tt - 3.5) / 14, 0, 1) ** 1.5 * (tt < T_LAST)
    pad = lp(pad, 900) * pad_env * 0.035
    music[:, 0] += pad
    music[:, 1] += np.roll(pad, int(0.011 * SR))
    # riser over the last run
    r0 = starts[13]
    m = (tt >= r0) & (tt < T_LAST)
    k = np.zeros(NS)
    k[m] = (tt[m] - r0) / (T_LAST - r0)
    noise = rng.normal(0, 1, NS)
    riser = (hp(noise, 3000) * k ** 2.2 * 0.05) + np.sin(2 * np.pi * np.cumsum(220 + 660 * k ** 2) / SR) * k ** 3 * 0.03 * m
    music[:, 0] += riser
    music[:, 1] += np.roll(riser, 37)
    # the reveal: sub drop, air burst, bright Dm(add9) stab
    n = int(SR * 4.0)
    t4 = np.arange(n) / SR
    sub = np.sin(2 * np.pi * np.cumsum(38 + 60 * np.exp(-t4 / 0.08)) / SR) * env(n, 0.003, 0.9)
    air = hp(rng.normal(0, 1, n), 2500) * env(n, 0.001, 0.35) * 0.35
    stab = sum(pluck(hz(nn), dur=4.0, bright=2.0) for nn in (62, 69, 74, 76, 77, 81)) * 0.22
    place(music, np.tanh(1.4 * sub) * 0.75, T_LAST, 1.0)
    place(music, air, T_LAST, 1.0, -0.2)
    place(music, stab, T_LAST, 0.85)
    # lines: one soft bell each (no narration)
    for t0, nn in ((TL["lineA"], 81), (TL["lineB"], 86), (TL["end"], 84)):
        place(music, bell(hz(nn)), t0, 0.07, 0.15)
        place(music, bell(hz(nn - 12)), t0 + 0.02, 0.05, -0.15)
    # heals: a reversed glass sweep (the cuts closing)
    for a, b in (TL["heal1"], TL["heal2"]):
        n = int(SR * (b - a))
        x = bp(rng.normal(0, 1, n), 1800, 7000) * np.linspace(0.0, 1.0, n) ** 2 * 0.06
        x += sum(np.sin(2 * np.pi * hz(nn) * np.arange(n) / SR) for nn in (86, 93)) * np.linspace(0, 1, n) ** 3 * 0.012
        place(music, x * np.minimum(1, (n - np.arange(n)) / (0.04 * SR)), a, 1.0)
    # one long build: the first chops sit in space, the mix swells toward the last cut, the reveal hits at full level
    ramp = np.where(tt < T_LAST, 0.32 + 0.68 * np.clip(tt / T_LAST, 0, 1) ** 1.4, 1.0)[:, None]
    buf = buf * ramp + reverb(music * ramp, 2.4, 0.28)
    fade = np.clip((28.7 - tt) / 0.6, 0, 1)[:, None]    # silence before the loop point, so 0:00 starts clean
    return buf * fade


def build_a():
    buf = np.zeros((NS, 2))
    cuts_layer(buf, 0.55)
    return reverb(buf, 0.8, 0.12, seed=9)


def main():
    b = HERE / "build"
    write(b / "audio_a.wav", build_a())
    write(b / "audio_b.wav", build_b())


if __name__ == "__main__":
    main()
