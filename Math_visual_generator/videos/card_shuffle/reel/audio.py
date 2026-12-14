"""Sound for the card_shuffle reel, all synthesized here (core/reel/synth.py helpers), on timeline.py's clock.
Palette: a card table. Paper flicks (one per card, so every riffle and cascade is a real purr timed to the picture),
felt thuds, clay-chip clacks for the challengers and the digit locks, soft Rhodes chords, a brushed felt groove.
  build/audio_a.wav  quiet cut sounds only (the riffles and cascades, the thumb snaps, the chip clacks, the digit locks,
                     the wipe): a trend sound attached in-app plays over it
  build/audio_b.wav  self-contained, 120 BPM, D dorian. Rhodes Dm9 | G13 per bar under a felt thump and a brush; the
                     groove drops out for the spin (riser + quickening chip ratchet), the drop is a sub, a wide Rhodes
                     chord and 17 rising chip ticks as the digits lock; the payoff chord sparkles, then the wipe's
                     whoosh and card flutter carry into frame 0's cascade. Tails wrap across the seam.
   python audio.py
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[2] / "core"))
sys.path.insert(0, str(HERE))
from reel.synth import SR, bp, buffer, env, hp, hz, loop_wrap, lp, place, reverb, riser, sub_drop, whoosh, write  # noqa: E402
import timeline as T  # noqa: E402

DUR = T.DUR
LONG = DUR + 4.0
TLJ = T.tl_json()
CUTS = json.loads((HERE / "cuts.json").read_text())
EV = list(zip(CUTS["cuts"], CUTS["kinds"]))
BEAT, BAR, CYC = T.BEAT, T.BAR, T.CYCLE


# ---- voices --------------------------------------------------------------------------------------------------

def flick(seed, bright=1.0):
    """One card leaving the thumb: a papery tick (band noise, a few ms) with a faint low tap."""
    r = np.random.default_rng(seed)
    n = int(SR * 0.03)
    t = np.arange(n) / SR
    x = bp(r.normal(0, 1, n), 1400 + 600 * r.random(), 7500 * bright, 2) * env(n, 0.0004, 0.0035 + 0.002 * r.random())
    x += 0.25 * np.sin(2 * np.pi * (180 + 60 * r.random()) * t) * env(n, 0.0005, 0.006)
    return x


def snap(seed):
    """The thumb letting go of a bent deck: a crisp double paper snap."""
    r = np.random.default_rng(seed)
    n = int(SR * 0.05)
    x = bp(r.normal(0, 1, n), 2600, 11000, 2) * env(n, 0.0002, 0.004)
    k = int(SR * 0.011)
    x[k:] += 0.6 * bp(r.normal(0, 1, n - k), 2200, 9000, 2) * env(n - k, 0.0002, 0.003)
    return x


def felt_thud(seed, power=1.0):
    """A deck landing on baize: soft low thump, almost no click."""
    n = int(SR * 0.3)
    t = np.arange(n) / SR
    f = 62 + 70 * np.exp(-t / 0.02)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.07)
    x += 0.3 * lp(np.random.default_rng(seed).normal(0, 1, n), 900) * env(n, 0.001, 0.02)
    return np.tanh(1.5 * x * power) / np.tanh(1.5)


def brush(secs, seed, gain=1.0):
    """Felt brushed by cards sliding: filtered noise swelling and fading."""
    n = int(SR * secs)
    k = np.linspace(0, 1, n)
    return lp(hp(np.random.default_rng(seed).normal(0, 1, n), 300), 2200) * np.sin(np.pi * k) ** 1.2 * 0.25 * gain


def chip(seed, pitch=1.0):
    """A clay poker chip clacking on another: a hard click and short dull-ceramic partials, doubled 18 ms later."""
    r = np.random.default_rng(seed)
    n = int(SR * 0.16)
    t = np.arange(n) / SR

    def knock(g):
        y = bp(r.normal(0, 1, n), 2500, 12000) * env(n, 0.0002, 0.0015)
        y += sum(a * np.sin(2 * np.pi * f * pitch * (1 + 0.01 * r.normal()) * t) * np.exp(-t * d)
                 for f, a, d in ((2380, 0.6, 70), (3710, 0.45, 95), (5520, 0.3, 120), (1230, 0.25, 60)))
        return y * g
    x = knock(1.0)
    k = int(SR * 0.018)
    x[k:] += knock(0.45)[: n - k]
    return x


def rhodes(midi, dur=2.2, vel=1.0):
    """An electric-piano tone: a 1:1 FM body with a decaying index, a bell-like tine on the attack, slow tremolo."""
    n = int(SR * dur)
    t = np.arange(n) / SR
    f = hz(midi)
    idx = (1.2 + 1.3 * vel) * np.exp(-t / 0.35)
    body = np.sin(2 * np.pi * f * t + idx * np.sin(2 * np.pi * f * t))
    tine = 0.35 * vel * np.sin(2 * np.pi * f * 7.0 * t) * np.exp(-t / 0.05)
    x = (body + tine) * env(n, 0.004, 0.9 + 0.3 * vel) * (1 + 0.12 * np.sin(2 * np.pi * 4.6 * t))
    return lp(x, 3800)


def chord(notes, dur, vel=1.0, spread=0.012):
    out = np.zeros(int(SR * (dur + spread * len(notes))))
    for i, nn in enumerate(notes):
        x = rhodes(nn, dur, vel)
        o = int(SR * spread * i)
        out[o:o + len(x)] += x / len(notes) ** 0.6
    return out


DM9 = [50, 53, 57, 60, 64]          # D F A C E
G13 = [43, 53, 59, 64]              # G F B E
WIDE = [38, 50, 57, 60, 64, 69, 72] # the drop: Dm9 spread wide


# ---- layers --------------------------------------------------------------------------------------------------

def cut_layer():
    """Everything the picture does: per-card flicks for every riffle and cascade, snaps, thuds, chips, locks, wipe."""
    buf = buffer(LONG)
    ph = TLJ["ph"]
    for c in range(int(DUR / CYC)):
        t0 = c * CYC
        place(buf, snap(10 + c), t0, 0.9)                                       # the bridge lets go (on the cut)
        for j, u in enumerate(TLJ["cas"]):                                       # the cascade purr
            place(buf, flick(1000 * c + j, 0.9), t0 + u, 0.32 + 0.1 * (j % 3 == 0), pan=0.25 * np.sin(j))
        place(buf, felt_thud(20 + c, 0.7), t0 + ph["settle"] - 0.08, 0.5)
        place(buf, brush(0.45, 30 + c), t0 + ph["split"][0], 0.55, pan=0.1)
        place(buf, snap(40 + c) * 0.4, t0 + ph["bend"][0] + 0.12, 0.5)
        for j, (u, sd) in enumerate(zip(TLJ["rel"], TLJ["order"])):              # the riffle purr, panned by packet
            place(buf, flick(5000 + 100 * c + j), t0 + u, 0.36, pan=-0.45 if sd == "L" else 0.45)
        place(buf, brush(0.4, 50 + c, 0.8), t0 + ph["push"][0], 0.5)
        place(buf, felt_thud(60 + c, 0.4), t0 + ph["push"][1] - 0.03, 0.35)
    for t, k in EV:
        if k.startswith("round"):
            n = int(k[-1])
            place(buf, chip(100 + n, 1.0 + 0.04 * n), t, 0.85, pan=0.1)
            place(buf, felt_thud(110 + n, 0.5), t, 0.35)
        elif k == "cta":
            place(buf, chip(130, 1.12), t, 0.45)
    # the spin: a chip ratchet that quickens into the drop
    place(buf, chip(199, 1.2), T.SPIN, 0.8)                                   # the slots appear (on the cut)
    ticks = [T.SPIN + 2.0 * (1 - (1 - i / 28) ** 1.6) for i in range(1, 28)]
    for i, tt in enumerate(ticks):
        place(buf, chip(200 + i, 1.3 + 0.01 * i) * 0.5, tt, 0.25 + 0.25 * i / 28, pan=0.3 * np.sin(i))
    # the drop: each digit group locks with a rising chip tick
    for i, tt in enumerate(TLJ["locks"]):
        place(buf, chip(300 + i, 0.9 + 0.035 * i), tt, 0.55 + 0.02 * i, pan=-0.5 + i / 16)
    place(buf, felt_thud(399, 1.0), T.DROP, 0.8)
    # payoff: the four pips get their powers of ten on 16ths
    for i in range(4):
        place(buf, chip(400 + i, 1.25 + 0.06 * i), T.PAYOFF + 0.125 * i, 0.5)
    # the wipe: a whoosh and the stream's flutter (one flick per card as it crosses the middle)
    place(buf, whoosh(1.4, 7, rising=True), T.WIPE[0] - 0.1, 0.9)
    place(buf, snap(500), T.WIPE_HIT, 0.9)
    r = np.random.default_rng(9)
    for i in range(52):
        tt = T.WIPE[0] + 0.78 * i / 51 + 0.28 + 0.05 * (r.random() - 0.5)
        place(buf, flick(600 + i, 1.1), tt, 0.45, pan=float(np.clip(-1 + 2 * (tt - T.WIPE[0]) / 1.3, -1, 1)))
    place(buf, whoosh(0.9, 8, rising=False), T.WIPE[1] - 0.5, 0.35)
    return buf


def bed():
    """The music: Rhodes per bar, felt thump + brush groove (out for the spin), the drop's sub and wide chord."""
    buf = buffer(LONG)
    for b in range(int(DUR / BAR)):
        t0 = b * BAR
        if t0 == T.DROP:
            place(buf, chord(WIDE, 3.6, 1.0, 0.02), t0, 0.55)
        elif T.SPIN <= t0 < T.DROP:
            place(buf, chord(G13, 2.4, 0.6), t0, 0.3)                       # held tension under the riser
        else:
            place(buf, chord(DM9 if b % 2 == 0 else G13, 2.2, 0.8), t0, 0.38)
            place(buf, chord([62, 65, 69] if b % 2 == 0 else [65, 67, 71], 0.6, 0.5), t0 + 1.5 * BEAT, 0.16)   # an off-beat comp
        for k in range(4):
            tb = t0 + k * BEAT
            if T.SPIN <= tb < T.DROP:
                continue
            if k in (0, 2):
                place(buf, felt_thud(700 + b * 4 + k, 0.9), tb, 0.55)
            else:
                place(buf, brush(0.22, 800 + b * 4 + k, 0.9), tb - 0.03, 0.35, pan=0.2)
    place(buf, riser(2.0, 3, 1.0), T.DROP - 2.0, 1.2)
    place(buf, sub_drop(3.0), T.DROP, 0.55)
    place(buf, chord([74, 77, 81, 84], 2.5, 1.0, 0.03), T.PAYOFF, 0.25)       # payoff sparkle
    return buf


def main():
    a = cut_layer()
    b = reverb(a * 0.85 + bed(), secs=1.6, wet=0.18)
    a = reverb(a, secs=0.9, wet=0.08)
    write(HERE / "build/audio_a.wav", loop_wrap(a, DUR), drive=2.0)
    write(HERE / "build/audio_b.wav", loop_wrap(b, DUR))


if __name__ == "__main__":
    main()
