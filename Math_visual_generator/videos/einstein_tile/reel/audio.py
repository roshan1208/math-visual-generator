"""Sound for the einstein_tile reel (v2), all synthesized here (core/reel/synth.py helpers), on timeline.py's events (cuts.json).
Palette: porcelain and glass. Glass-on-glaze snaps (a bright click, a glassy ring, a small ceramic tock), tile flips as
clattering porcelain rolls, near-misses as a dull glass "tunk" with a sour porcelain dyad, a bowed cello underneath.
No drums: a soft felt knock marks the bar.
  build/audio_a.wav  quiet cut sounds only (frame 0's tap, the landing, the snaps, the flips, the hat drop, the misses, the
                     best slide, the payoff, the text traces, the lift, the glint): a trend sound attached in-app plays over it
  build/audio_b.wav  self-contained, 120 BPM, D minor. Spiccato cello 8ths and porcelain off-beats under the lattice snaps;
                     on the drop a low cello swell and the hat floor's long clatter; each miss is a step up a sour arpeggio;
                     the check is a rising shimmer of tiny clinks (one per tile checked, thinned) into the main drop:
                     the payoff, the loudest moment: a glass crackle racing out with the red flare, a sub, a D minor
                     cello chord. The why climbs Bb -> C -> A under the four cluster blooms (each a porcelain cascade,
                     higher each level) and lands on D MAJOR with the biggest clusters (17.5): a held, resolved chord
                     with soft porcelain twinkles, no fade, to the hard cut into frame 0's tap.
   python audio.py
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[2] / "core"))
sys.path.insert(0, str(HERE))
from reel.synth import SR, bp, buffer, env, hz, lp, place, reverb, riser, sub_drop, write  # noqa: E402
import timeline as T  # noqa: E402

DUR = T.DUR
LONG = DUR + 4.0
CUTS = json.loads((HERE / "cuts.json").read_text())
EV = list(zip(CUTS["cuts"], CUTS["kinds"]))
BEAT, BAR = T.BEAT, T.BAR


def mix(*xs):
    out = np.zeros(max(len(x) for x in xs))
    for x in xs:
        out[:len(x)] += x
    return out


# ---- voices --------------------------------------------------------------------------------------------------

def clink(f0, dur=0.7, seed=0, bright=1.0):
    """Porcelain: a hard, slightly inharmonic ring (cup-like partials) with a tiny click on the attack."""
    n = int(SR * dur)
    t = np.arange(n) / SR
    r = np.random.default_rng(seed)
    parts = ((1.0, 1.0, 7.0), (2.32, 0.55, 11.0), (4.25, 0.32 * bright, 17.0), (6.8, 0.18 * bright, 26.0), (9.9, 0.08 * bright, 34.0))
    x = sum(a * np.sin(2 * np.pi * f0 * m * (1 + 0.002 * r.normal()) * t + r.random() * 6) * np.exp(-t * d) for m, a, d in parts)
    k = int(SR * 0.004)
    x[:k] += 0.6 * bp(r.normal(0, 1, k), 3000, 12000) * env(k, 0.0002, 0.0012)
    return x * np.minimum(1, t / 0.0006)


def glass_snap(seed=0, f0=2950.0):
    """Glass landing flat on glaze: a sharp click, a short glassy ring, and the ceramic tock underneath."""
    n = int(SR * 0.9)
    t = np.arange(n) / SR
    r = np.random.default_rng(seed)
    click = bp(r.normal(0, 1, n), 3500, 14000) * env(n, 0.0002, 0.0025)
    ring = sum(a * np.sin(2 * np.pi * f0 * m * t) * np.exp(-t * d) for m, a, d in ((1, 1, 9), (1.47, 0.6, 12), (2.09, 0.4, 16), (3.3, 0.2, 22)))
    tock = np.sin(2 * np.pi * np.cumsum(520 + 260 * np.exp(-t / 0.006)) / SR) * env(n, 0.0005, 0.018)
    return 1.0 * click + 0.16 * ring + 0.55 * tock


def clatter(secs, n_hits, seed, f_lo=1500, f_hi=3600, gain=1.0):
    """A roll of tiles flipping over: many small porcelain ticks, dense at first, thinning out."""
    r = np.random.default_rng(seed)
    x = np.zeros(int(SR * (secs + 0.5)))
    for j in range(n_hits):
        tt = secs * (j / n_hits) ** 1.6 + r.normal(0, 0.006)
        c = clink(r.uniform(f_lo, f_hi), 0.18, seed + j, 0.8) * (1 - 0.6 * j / n_hits)
        i = max(0, int(tt * SR))
        x[i:i + len(c)] += c[: len(x) - i] * r.uniform(0.25, 0.6)
    x[: int(SR * 0.004)] += bp(r.normal(0, 1, int(SR * 0.004)), 3000, 12000) * 0.9      # the first tile, on the beat
    return gain * x


def tunk(seed=0, f=330.0):
    """A dull glass 'tunk' (the slide stops, nothing clicks into place)."""
    n = int(SR * 0.5)
    t = np.arange(n) / SR
    r = np.random.default_rng(seed)
    body = lp(np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.7 * t), 1400) * env(n, 0.001, 0.06)
    click = bp(r.normal(0, 1, n), 2600, 9000) * env(n, 0.0002, 0.0018)
    return 0.8 * body + 0.7 * click


def scrape(secs, seed=0):
    """Glass sliding on glaze: a soft hiss that rises into the stop."""
    n = int(SR * secs)
    k = np.linspace(0, 1, n)
    x = bp(np.random.default_rng(seed).normal(0, 1, n), 1800, 7000) * (k ** 1.5) * np.sin(np.pi * np.minimum(1, k * 1.05)) ** 0.5
    return 0.22 * x


def pen(secs=0.4, seed=0):
    """Text tracing on: a fine nib on paper, quick strokes, starting with a small tick on the cue."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(seed)
    am = 0.5 + 0.5 * np.abs(np.sin(2 * np.pi * (9 + 3 * r.random()) * t))
    x = bp(r.normal(0, 1, n), 3500, 11000) * am * env(n, 0.003, secs * 0.6) * 0.3
    k = int(SR * 0.003)
    x[:k] += bp(r.normal(0, 1, k), 3500, 12000) * 0.9
    return x


def cello(midi, dur, att=0.12, rel=0.35, vib=5.3, bright=1.0, seed=0):
    """A bowed cello (additive, bow noise, delayed vibrato)."""
    n = int(SR * (dur + rel))
    t = np.arange(n) / SR
    f = hz(midi) * (1 + 0.0045 * np.sin(2 * np.pi * vib * t) * np.minimum(1, np.maximum(0, t - 0.25) / 0.4))
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = sum(np.sin(h * ph) / h ** (1.05 + 0.35 / bright) for h in range(1, 14))
    x += 0.06 * bp(np.random.default_rng(seed).normal(0, 1, n), 1200, 4000)
    e = np.minimum(1, t / att) * np.where(t < dur, 1.0, np.exp(-(t - dur) / (rel / 3)))
    return lp(x * e, 2600 * bright) * 0.25


def spiccato(midi, seed=0):
    return cello(midi, 0.08, att=0.012, rel=0.12, bright=1.2, seed=seed)


def felt(seed=0):
    """A soft felt knock (no drums)."""
    n = int(SR * 0.3)
    t = np.arange(n) / SR
    return np.sin(2 * np.pi * np.cumsum(58 + 70 * np.exp(-t / 0.02)) / SR) * env(n, 0.002, 0.09)


def crackle(secs, seed=0):
    """The payoff flare: glass crackling outward, dense at the hit and thinning as the front races to the edges."""
    r = np.random.default_rng(seed)
    x = np.zeros(int(SR * (secs + 0.4)))
    for j in range(140):
        tt = secs * (j / 140) ** 1.8
        n = int(SR * 0.012)
        c = bp(r.normal(0, 1, n), 2500, 12000) * env(n, 0.0002, 0.003) * r.uniform(0.3, 1.0) * (1 - 0.7 * j / 140)
        i = int(tt * SR)
        x[i:i + n] += c[: len(x) - i]
    return x


def cascade(secs, f_lo, f_hi, seed, n=40):
    """A cluster lighting up: porcelain notes tumbling outward, rising from f_lo to f_hi."""
    r = np.random.default_rng(seed)
    x = np.zeros(int(SR * (secs + 0.8)))
    for j in range(n):
        k = j / n
        tt = secs * k ** 1.4 + (r.normal(0, 0.004) if j else 0.0)          # the first note exactly on the beat
        c = clink(f_lo * (f_hi / f_lo) ** (k + r.normal(0, 0.03)), 0.5, seed + j, 0.7) * (1 - 0.5 * k) * r.uniform(0.4, 0.7)
        i = max(0, int(tt * SR))
        x[i:i + len(c)] += c[: len(x) - i]
    return x


# ---- layers ----------------------------------------------------------------------------------------------------
MISS_ROOT = [62, 63, 65, 66, 68, 70, 71, 73]          # the misses climb a sour, unresolved line


def cut_layer():
    buf = buffer(LONG)
    miss = 0
    for t, k in EV:
        if k == "hit":
            place(buf, clink(hz(86), 1.6, 1, 1.0), t, 0.5, pan=0.1)
            place(buf, clink(hz(93), 1.2, 2, 0.8), t, 0.3, pan=-0.2)
            place(buf, felt(3), t, 0.6)
        elif k in ("land", "snap"):
            place(buf, glass_snap(int(t * 10), 2950 * (1 + 0.04 * (k == "land"))), t, 0.75, pan=0.05)
        elif k == "flip":
            place(buf, clatter(0.4, 22, int(t * 10)), t, 0.7, pan=0.1)
        elif k == "drop":
            place(buf, clatter(0.9, 60, 40, 900, 3000), t, 0.7)
            place(buf, glass_snap(41, 2200), t, 0.45)
        elif k in ("miss", "best"):
            place(buf, tunk(50 + miss, 300 + 18 * miss), t, 0.85)
            place(buf, clink(hz(MISS_ROOT[miss] + 12), 0.5, 60 + miss), t, 0.22, pan=-0.25)
            place(buf, clink(hz(MISS_ROOT[miss] + 13), 0.5, 70 + miss), t, 0.18, pan=0.25)   # a minor 2nd: it doesn't fit
            miss += 1
        elif k == "payoff":
            place(buf, glass_snap(80, 2400), t, 0.95)
            place(buf, sub_drop(3.0), t, 0.85)
            place(buf, felt(81), t, 0.8)
            for side in (-0.6, 0.6):
                place(buf, crackle(T.FLARE_SECS, 82 + int(side > 0)), t, 0.55, pan=side)
        elif k.startswith("bloom"):
            lv = int(k[-1])
            place(buf, cascade(0.8, 1400 * 1.26 ** lv, 3000 * 1.26 ** lv, 100 * lv), t, 0.42, pan=0.15 * (-1) ** lv)
            place(buf, felt(110 + lv), t, 0.4 + 0.1 * lv)
            place(buf, glass_snap(130 + lv, 2500 + 250 * lv), t, 0.3 + 0.05 * lv)   # a crisp tap on the beat
            if lv == 4:                                            # the resolution: the biggest clusters land
                place(buf, glass_snap(120, 2200), t, 0.7)
                place(buf, sub_drop(3.0), t, 0.8)
        elif k == "text":
            place(buf, pen(0.45, int(t * 10)), t, 0.6)
    return buf


def bed():
    buf = buffer(LONG)
    # bars 0-1: spiccato cello 8ths (Dm), porcelain off-beats; the felt knock on 1 and 3
    for e in range(16):
        te = e * BEAT / 2
        nn = [50, 50, 57, 50, 53, 50, 57, 55][e % 8]
        place(buf, spiccato(nn, e), te, 0.55 if e % 2 == 0 else 0.4, pan=-0.15)
        if e % 2:
            place(buf, clink(hz(98 + (e % 4 == 3) * 3), 0.25, 200 + e, 0.6), te, 0.08, pan=0.35)
    for b in range(0, 8, 2):
        place(buf, felt(300 + b), b * BEAT, 0.5)
    place(buf, riser(0.48, 7, 0.9), 4.0 - 0.5, 0.6)
    # the drop (4.0): a low cello swell under the misses; a felt knock each bar
    place(buf, cello(38, 4.0, att=0.08, rel=0.6, seed=11), 4.0, 0.6)
    place(buf, cello(45, 4.0, att=0.4, rel=0.6, seed=12), 4.0, 0.35)
    place(buf, sub_drop(2.0), 4.0, 0.28)
    for tb in (4.0, 6.0):
        place(buf, felt(310 + int(tb)), tb, 0.5)
    for j, t in enumerate(T.TRIES_T):
        place(buf, scrape(0.3, 400 + j), t - 0.3, 0.9 + 0.08 * j)
    # the check (8.0-11.5): cello climbs, a shimmer of tiny clinks (density follows the tiles checked per second)
    for j, (nn, tb) in enumerate(zip([50, 52, 53, 55, 57, 58, 60, 62], np.arange(8.0, 12.0, 0.5))):
        place(buf, cello(nn, 0.5, att=0.06, rel=0.25, seed=20 + j), float(tb), 0.38 + 0.05 * j)
    r = np.random.default_rng(5)
    fr = np.arange(int(T.T_CHECK0 * T.FPS), int(T.T_CHECK1 * T.FPS))
    prev = 0
    for i in fr:
        n = T.counter(i / T.FPS)[0]
        k = min(4, (n - prev) // 120)
        for _ in range(k):
            tt = i / T.FPS + r.random() / T.FPS
            place(buf, clink(r.uniform(2600, 5200) * (1 + 0.4 * (tt - 8) / 3.5), 0.12, int(tt * 1000), 0.6), tt, 0.035, pan=r.uniform(-0.6, 0.6))
        prev = n if k else prev
    place(buf, riser(3.9, 9, 1.0), 12.0 - 3.96, 0.9)
    # the payoff (12.0): D minor cello chord and a chime cluster, held through the caption
    for nn, g in ((38, 0.95), (45, 0.65), (50, 0.55), (53, 0.45)):
        place(buf, cello(nn, 2.3, att=0.04, rel=0.5, seed=nn), 12.0, g)
    for j, nn in enumerate([86, 89, 93, 98]):
        place(buf, clink(hz(nn), 1.8, 500 + j, 0.7), 12.0 + 0.05 * j, 0.14)
    # the why (14.5-17.5): Bb -> C -> A climbing under the blooms, a spiccato pulse that thickens toward the landing
    for tb, chord in ((14.5, (34, 46, 53, 58)), (15.5, (36, 48, 55, 60)), (16.5, (33, 45, 52, 57, 61))):
        for j, nn in enumerate(chord):
            place(buf, cello(nn, 0.95, att=0.08, rel=0.3, seed=int(tb * 10) + j), tb, 0.5 if j == 0 else 0.32)
    for e in range(12):
        te = 14.5 + e * BEAT / 2
        place(buf, spiccato([58, 53, 60, 55, 57, 61][e % 6] - 12, 600 + e), te, 0.22 + 0.025 * e, pan=-0.15)
    place(buf, riser(0.95, 13, 0.9), 17.5 - 0.96, 0.7)
    # the landing (17.5): D MAJOR, held to the cut with soft porcelain twinkles on the beat; no fade
    for nn, g in ((38, 1.0), (45, 0.7), (50, 0.6), (54, 0.5), (57, 0.45), (62, 0.3)):
        place(buf, cello(nn, DUR - 17.5, att=0.05, rel=0.2, seed=900 + nn), 17.5, g)
    for j, nn in enumerate([86, 90, 93, 98]):
        place(buf, clink(hz(nn), 2.4, 950 + j, 0.7), 17.5 + 0.04 * j, 0.16)
    for e, nn in enumerate([86, 90, 93, 90, 98, 93, 90]):
        place(buf, clink(hz(nn), 0.9, 970 + e, 0.5), 18.0 + e * BEAT, 0.07, pan=0.3 * (-1) ** e)
    place(buf, felt(980), 19.5, 0.4)
    return buf


def main():
    a = cut_layer()
    b = reverb(a + bed(), secs=2.0, wet=0.24)
    a = reverb(a, secs=1.0, wet=0.1)
    N = int(SR * DUR)                            # hard cut at the end (v2): the held chord runs right up to it
    write(HERE / "build/audio_a.wav", a[:N], drive=3.0)
    write(HERE / "build/audio_b.wav", b[:N])


if __name__ == "__main__":
    main()
