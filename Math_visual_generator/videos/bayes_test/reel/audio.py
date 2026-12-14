"""Sound for the bayes_test reel (all synthesized here; palette: a hospital monitor). Every cut in cuts.json gets a
short high transient on its exact time (checked by verify.py).
  0.0   hit: low boom + monitor beep          0.125-1.375  11 'positive' beeps rising (D minor pentatonic), panned by x
  2.5-3.5, 7.5  heartbeats                    4.5-7.0      the lineup lands: plucks rising
  8.0-11.125 10 falling 'negative' blips      11.0-12.0    riser, the music drops out
  12.0  DROP: sub boom + Bb major chord       16.0         the landing: heartbeat + D major (the D minor bed resolves)
   python audio.py      -> build/audio_b.wav
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[2] / "core"))
sys.path.insert(0, str(HERE))
from reel import synth as S  # noqa: E402
import timeline as T  # noqa: E402

SR = S.SR
PENTA = [62, 65, 67, 69, 72, 74, 77, 79, 81, 84, 86]   # D minor pentatonic, D4 up


def tone(freq, dur, a=0.003, d=0.12, f_end=None, partials=((1, 1.0), (2, 0.25), (3, 0.08))):
    n = int(SR * dur)
    t = np.arange(n) / SR
    f = freq if f_end is None else freq * (f_end / freq) ** np.minimum(1, t / (0.7 * dur))
    ph = 2 * np.pi * np.cumsum(np.broadcast_to(f, (n,))) / SR
    return sum(g * np.sin(h * ph) for h, g in partials) * S.env(n, a, d)


def heart(seed, power=1.0):
    """Lub-dub: two soft low thumps (no click, the click is the monitor's)."""
    n = int(SR * 0.5)
    x = np.zeros(n)
    for off, p in ((0.0, 1.0), (0.17, 0.7)):
        m = int(SR * 0.3)
        t = np.arange(m) / SR
        th = np.sin(2 * np.pi * np.cumsum(52 + 40 * np.exp(-t / 0.03)) / SR) * S.env(m, 0.004, 0.07)
        i = int(off * SR)
        x[i:i + m] += th[: n - i] * p
    return S.lp(x, 180) * power


def chord(notes, dur, gain=1.0, bright=1.0):
    out = np.zeros(int(SR * dur))
    for nn in notes:
        p = S.pluck(S.hz(nn), min(dur, 1.6), bright) * 0.3
        out += S.bell(S.hz(nn), dur) * (0.5 if nn < 55 else 0.35)
        out[:len(p)] += p
    return out * gain


def pan_x(x):
    return float(np.clip((x - T.CX) / 480, -0.7, 0.7))


def build():
    cuts = json.loads((HERE / "cuts.json").read_text())
    buf = S.buffer(T.DUR)
    fx = S.buffer(T.DUR)                       # everything that goes through the reverb

    # transient on every cut (the monitor's click)
    for c, k in zip(cuts["cuts"], cuts["kinds"]):
        S.place(buf, S.tick(int(c * 1000), 1.2), c, 0.32 if k not in ("drop", "hit") else 0.6)

    # 0.0 hit
    S.place(buf, S.kick(1, 1.2), 0.0, 0.9)
    S.place(buf, S.sub_drop(1.6), 0.0, 0.35)
    S.place(fx, tone(S.hz(86), 0.4, d=0.09), 0.0, 0.22)
    S.place(fx, S.whoosh(1.7, 3, rising=True), 0.0, 0.5, pan=-0.3)
    # the scan: 11 positive beeps
    for k, b in enumerate(T.BEAM):
        S.place(fx, tone(S.hz(PENTA[k] + 12), 0.25, d=0.07), b, 0.20, pan=pan_x(T.WX[T.POS[k]]))
    # rules
    S.place(fx, S.pluck(S.hz(50), 0.8, 0.6), T.T_RULE2, 0.35)
    # heartbeats
    for t in (2.5, 3.0, 3.5, T.T_PICK + 0.5):
        S.place(buf, heart(int(t * 10)), t, 0.9)
    # the lineup forms
    S.place(fx, S.whoosh(0.6, 5, rising=True), T.T_LIFT - 0.05, 0.6)
    for k, t in enumerate(T.LIFTS):
        S.place(fx, S.pluck(S.hz(PENTA[k]), 0.6, 1.3), t + T.FLY, 0.42, pan=pan_x(T.slot(k)[0]))
    S.place(fx, tone(S.hz(74), 0.5, d=0.15), T.T_PICK, 0.15)
    # the truth: falling 'negative' blips, each lower
    for i, t in enumerate(T.GREYS):
        f0 = S.hz(81 - 2 * i)
        S.place(fx, tone(f0, 0.3, d=0.1, f_end=f0 / 1.5), t, 0.26, pan=pan_x(T.slot(T.GREY_ORDER[i])[0]))
        S.place(buf, S.kick(40 + i, 0.4), t, 0.25)
    S.place(fx, S.riser(1.0, 9, 1.0), T.T_DROP - 1.0, 4.0)
    # the drop
    S.place(buf, S.kick(50, 1.5), T.T_DROP, 1.0)
    S.place(buf, S.sub_drop(3.0), T.T_DROP, 0.8)
    S.place(fx, S.air(2.5, 11), T.T_DROP, 0.5)
    S.place(fx, chord([46, 53, 58, 62, 65, 70], 4.0), T.T_DROP, 0.42)          # Bb major
    S.place(fx, tone(S.hz(74), 0.6, d=0.3), T.T_WHY1, 0.14)
    S.place(fx, tone(S.hz(77), 0.6, d=0.3), T.T_WHY2, 0.14)
    # the landing: heartbeat + D major, ringing to the end
    S.place(buf, heart(160, 1.3), T.T_LAND, 1.0)
    S.place(buf, S.kick(60, 0.8), T.T_LAND, 0.5)
    S.place(fx, chord([38, 50, 57, 62, 66, 69, 74], 3.0, bright=1.4), T.T_LAND, 0.48)

    # music bed: D minor pad -> (silence before the drop) -> Bb -> D major; a bass pulse under the lineup and the truth
    bed = np.zeros(int(SR * T.DUR))
    bed += S.pad([50, 53, 57, 62], 0.0, 11.0, T.DUR, 800, 0.05)
    bed += S.pad([46, 53, 58, 62], T.T_DROP, T.T_LAND, T.DUR, 1100, 0.06)
    bed += S.pad([50, 57, 62, 66, 69], T.T_LAND, T.DUR, T.DUR, 1300, 0.065)
    tt = np.arange(len(bed)) / SR
    swell = np.clip(tt / 0.6, 0, 1) * np.clip((11.25 - tt) / 0.25, 0, 1) + np.clip((tt - T.T_DROP) / 0.05, 0, 1)
    bed *= np.clip(swell, 0, 1)
    pulses = [T.T_LIFT + k * 0.25 for k in range(16)] + [8.0 + k * 0.125 for k in range(24)]
    for t in pulses:
        n = int(SR * 0.12)
        p = S.lp(np.sign(np.sin(2 * np.pi * S.hz(38) * np.arange(n) / SR)), 300) * S.env(n, 0.003, 0.05)
        i = int(t * SR)
        bed[i:i + n] += p[: len(bed) - i] * 0.10
    buf += bed[:, None] * np.array([1.0, 1.0])

    out = buf + S.reverb(fx, 2.4, 0.3)
    S.write(HERE / "build" / "audio_b.wav", out)


if __name__ == "__main__":
    build()
