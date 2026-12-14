"""Sound for the birthday reel (v2), all synthesized here, on timeline.py's beats (writes cuts.json first).
  build/audio_b.wav  the export's mix, 120 BPM: a hit on frame 0; an air pop as each ball leaves the drum; a glassy
                     clack per landing that climbs a pentatonic scale (one note per person) with a soft sparkle for its
                     fan of threads; a rising "almost" for the near miss; the groove builds (A minor); a held breath while
                     ball 23 hangs and its threads search; a gold snap as it lands; a whoosh as the twins fly; the drop
                     on the clink (F major 9, sparks); a light groove F -> G; the web's shimmer; the button hit on
                     C major at 15.0 s that rings to the end. No fade and no wrap: the reel hard-loops onto frame 0's hit.
  build/audio_a.wav  the cut sounds alone (only for verify.py's onset check; no trendsync export since 2026-12-14)
   python audio.py
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[2] / "core"))
sys.path.insert(0, str(HERE))
from reel.beats import write_cuts  # noqa: E402
from reel.synth import (SR, air, bell, buffer, env, hp, hz, kick, lp, pad, place, pluck, reverb, riser,  # noqa: E402
                        snare, sub_drop, tick, whoosh, write)
import timeline as T  # noqa: E402

DUR = T.DUR
LONG = DUR + 3.0
CUTS = [0.0] + T.LAND + [T.CLINK, T.BUTTON]
NAMES = ["hit"] + [f"ball{i + 1}" for i in range(T.N)] + ["clink", "button"]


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
    m = min(SCALE[i % 5] + 12 * (i // 5), 93)
    return mix((0.9, tick(100 + i, 1.6)), (0.45, pluck(hz(m), 0.45, bright=1.8)), (0.12, tone(hz(m + 24), 0.25, 0.001, 0.05)))


def fan(i):
    """Ball i's fan of i threads: a soft run of i tiny high notes over the fan's stagger (more threads, longer run)."""
    out = np.zeros(int(SR * 0.6))
    for j in range(i):
        x = tone(hz(88 + SCALE[j % 5] - 57), 0.12, 0.001, 0.04) * 0.5
        s = int(SR * (T.FAN_GROW * 0.6 + T.FAN_STAGGER * j))
        out[s:s + len(x)] += x[: len(out) - s]
    return out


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


def snap():
    """Ball 23 lands and its gold thread snaps to its twin: a bright ping over the 23rd clack."""
    return mix((1.0, clack(T.N - 1)), (0.35, bell(hz(88), 1.4)), (0.2, bell(hz(95), 0.8)))


def clink():
    """The drop: the twins clink together. Two close glass partials, F major 9 in bells, the kick and the sub."""
    glass = mix(tone(2350, 0.9, 0.0005, 0.22), (0.8, tone(3110, 0.7, 0.0005, 0.16)), (0.5, tone(4720, 0.4, 0.0005, 0.08)))
    chord = sum(bell(hz(m), 3.4) for m in (53, 60, 65, 69, 72, 79)) / 6
    return mix((1.0, kick(7, 1.5)), (0.55, snare(11, 0.45)), (0.85, sub_drop(2.6)), (0.6, chord), (0.45, air(1.4, 12)),
               (0.8, tick(13, 1.8)), (0.45, glass))


def sparks(seed=21):
    """The gold sparks: a crackle of tiny bright ticks thinning out over a second."""
    out = np.zeros(int(SR * 1.2))
    r = np.random.default_rng(seed)
    for _ in range(70):
        s = r.exponential(0.25)
        if s > 1.1:
            continue
        x = hp(tick(int(r.integers(1e6)), 2.6), 5000) * np.exp(-s / 0.4) * r.uniform(0.2, 0.6)
        i = int(s * SR)
        out[i:i + len(x)] += x[: len(out) - i]
    return out


def button():
    """The final hit: C major, resolved: a round kick, a low thunk, bells and one last glass ping."""
    chord = sum(bell(hz(m), 2.4) for m in (60, 64, 67, 72, 76)) / 5
    return mix((0.9, kick(31, 1.2)), (0.5, lp(kick(32, 0.9), 220)), (0.75, chord), (0.25, tone(2350, 0.8, 0.0005, 0.25)),
               (0.5, tick(33, 1.6)), (0.25, air(1.0, 34)))


def cut_layer():
    buf = buffer(LONG)
    place(buf, hit0(), 0.0, 1.0)
    for i in range(T.N - 1):
        place(buf, clack(i), T.LAND[i], 0.6, pan=-0.3 + 0.12 * (i % 6))
    place(buf, snap(), T.LAND23, 0.7, pan=0.15)
    place(buf, clink(), T.CLINK, 1.0)
    place(buf, button(), T.BUTTON, 0.9)
    return buf


def bed():
    buf = buffer(LONG)
    tt = np.arange(len(buf)) / SR
    # pops, the ratchet while each date rolls (ball 23's long roll is the suspense), each landing's fan
    for i, a in enumerate(T.LAUNCH):
        if a >= 0:
            place(buf, pop(300 + i), a, 0.30)
        secs = T.ROLL[i] * T.FLIGHT[i] if i < T.N - 1 else T.T_LOCK - T.LAUNCH[-1]
        a0 = max(a, 0.0)
        if secs - (a0 - a) > 0.03:
            place(buf, hp(ratchet(secs - (a0 - a), 40 + i), 3000), a0, 0.10 if i < T.N - 1 else 0.16, pan=0.2)
    for i in range(1, T.N - 1):
        place(buf, fan(i), T.LAND[i], 0.05 + 0.05 * i / 21, pan=0.25 - 0.08 * (i % 6))
    # the groove: kick from 2 s, off-beat hats from 4 s, snares on 2 and 4 from 8 s; out for the held breath (11-12.5)
    for j, b in enumerate(np.arange(0, DUR, T.BEAT / 2)):
        onbeat = j % 2 == 0
        if 2.0 <= b < 11.0 and onbeat:
            place(buf, kick(600 + j, 0.75), b, 0.30 if b < 8 else 0.36)
        if 4.0 <= b < 11.0 and not onbeat:
            place(buf, hp(tick(700 + j, 2.0), 6000), b, 0.10 if b < 8 else 0.14, pan=0.35)
        if 8.0 <= b < 11.0 and onbeat and (j // 2) % 4 in (1, 3):
            place(buf, snare(800 + j, 0.2), b, 0.22)
        # after the clink: a light half-time groove up to the button
        if b in (13.5, 14.5):
            place(buf, kick(900 + j, 0.7), b, 0.26)
        if 12.75 <= b < 15.0 and not onbeat:
            place(buf, hp(tick(950 + j, 1.8), 6500), b, 0.07, pan=-0.3)
        if b == 14.0:
            place(buf, snare(970, 0.2), b, 0.14)
    # bass: A minor pulse in 8ths through the run; F after the clink, G into the button, C on it (held)
    def bass(m, t, g, dur=0.4):
        place(buf, lp(pluck(hz(m), dur, bright=0.5), 700), t, g)
    for j, b in enumerate(np.arange(4.0, 11.0, T.BEAT / 2)):
        bass([45, 45, 48, 43][(j // 4) % 4], b, 0.16 if b < 8 else 0.2)
    for b, m in ((12.5, 41), (13.0, 41), (13.5, 41), (14.0, 43), (14.5, 43)):
        bass(m, b, 0.2)
    bass(36, T.BUTTON, 0.26, 1.2)
    # heartbeat in the held breath
    for b in (11.0, 11.5, 12.0):
        place(buf, lp(kick(990, 0.5), 300), b, 0.22 if b < 12 else 0.12)
    # the search: a quiet glassy tremolo while ball 23's threads reach out
    r = np.random.default_rng(5)
    for q, b in enumerate(np.arange(T.T_LOCK, T.LAND23, 1 / 16)):
        place(buf, tone(hz(84 + SCALE[int(r.integers(5))] - 57), 0.1, 0.001, 0.03), b, 0.03 + 0.03 * q / 12, pan=float(r.uniform(-0.5, 0.5)))
    # pads: A minor through the run (opening as it fills); F maj7 after the clink; G; C major on the button, held
    am = pad([57, 60, 64, 69], 0, 12.5, LONG, cutoff=1300, gain=0.04) * (0.5 + 0.5 * np.clip(tt / 11, 0, 1))
    place(buf, am, 0, 1.0)
    place(buf, pad([53, 57, 60, 64, 69], 12.5, 14.0, LONG, cutoff=1800, gain=0.05), 0, 1.0)
    place(buf, pad([55, 59, 62, 67, 71], 14.0, 15.0, LONG, cutoff=1800, gain=0.05), 0, 1.0)
    place(buf, pad([48, 55, 60, 64, 67, 72], 15.0, LONG, LONG, cutoff=2000, gain=0.055), 0, 1.0)
    # the near miss; the riser into the clink; the twins' whoosh; the sparks; the web's shimmer
    for (i, j) in T.NEAR:
        place(buf, near(), T.LAND[i] + 0.05, 0.5, pan=-0.2)
    place(buf, riser(2.0, 9, 2.6), T.CLINK - 2.0, 1.0)
    place(buf, whoosh(T.CLINK - T.LIFT0 + 0.05, 41), T.LIFT0, 0.5)
    place(buf, sparks(), T.CLINK + 0.02, 0.6, pan=0.1)
    for q in range(14):
        m = [72, 74, 76, 79, 81][q % 5] + 12 * (q // 5)
        place(buf, pluck(hz(min(m, 100)), 0.5, bright=2.0), T.WEB0 + 0.6 * q / 13, 0.05, pan=-0.6 + 1.2 * q / 13)
    place(buf, bell(hz(84), 1.6), T.T_CAP, 0.05, pan=0.3)
    return buf


def finish(buf):
    """Cut to the reel's length; only a 25 ms edge so the hard loop doesn't click (no fade-down)."""
    out = buf[: int(SR * DUR)].copy()
    n = int(SR * 0.025)
    out[-n:] *= np.linspace(1, 0, n)[:, None]
    return out


def main():
    write_cuts(HERE / "cuts.json", CUTS, "120 BPM grid (core/reel/beats.py); balls land on beats, the twins clink on the drop (12.5), the button at 15.0",
               names=NAMES, bpm=120, drop=T.CLINK)
    write(HERE / "build/audio_a.wav", finish(cut_layer()))
    write(HERE / "build/audio_b.wav", finish(reverb(cut_layer() * 0.9 + bed(), 2.0, 0.18)))


if __name__ == "__main__":
    main()
