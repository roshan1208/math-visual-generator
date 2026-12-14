"""Checks for the bayes_test reel: the maths behind every number on screen, the story's clock (the 1,000 windows,
the 11 positives, 1 sick, the beat grid, the payoff's place), the text against the v2 rules and the safe zones (text
measured with the real fonts; figures and positive windows from the timeline at every frame), and the kit checks.
The loop is a deliberate hard cut (the held answer -> frame 0's bet), so the seamless-loop check only reports.
   python verify.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import ImageFont

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[2] / "core"))
sys.path.insert(0, str(HERE))
from reel.checks import check, check_format, check_loudness, check_onsets, summary, thumb  # noqa: E402
import timeline as T  # noqa: E402

NAME = "bayes_test_reel"
SERIF, SANS = "C:/Windows/Fonts/BASKVILL.TTF", "C:/Windows/Fonts/tahoma.ttf"


def maths():
    prev, sens, spec = T.SICK_RATE, T.ACC, T.ACC
    tp, fp = T.N_TOWN * prev * sens, T.N_TOWN * (1 - prev) * (1 - spec)
    post = tp / (tp + fp)
    check(abs(post - 0.0902) < 5e-4, f"Bayes: P(sick | positive) = {tp:.3f} / ({tp:.3f} + {fp:.3f}) = {post:.4f} (about 9%, 1 in 11)")
    check(round(tp + fp) == 11, f"expected positives in a town of 1,000: {tp + fp:.2f} -> 11 on screen (1 sick + 10 false alarms)")
    check(round(fp) == 10 and T.N_TOWN - 1 == 999, f"'1% of 999 healthy people' = {0.01 * 999:.2f} -> 10 false alarms")
    check(abs(1 / 11 - post) < 0.002, f"the picture's 1 of 11 = {1 / 11:.4f}, within 0.2 points of the exact {post:.4f}")
    # the actual count of false alarms in a real town varies: Binomial(999, 1%)
    rng = np.random.default_rng(T.SEED)
    sims = rng.binomial(999, 0.01, 200_000)
    mode = int(np.bincount(sims).argmax())
    print(f"INFO false alarms in a real town of 999 healthy: mean {sims.mean():.2f}, sd {sims.std():.2f}, most likely {mode} or 10 "
          f"(P(9) {np.mean(sims == 9):.3f}, P(10) {np.mean(sims == 10):.3f}): '10' is the expected count, stated as such in the description")


def clock():
    check(len(T.WX) == 1000 and len(set(zip(T.WX.round(2), T.WY.round(2)))) == 1000, "exactly 1,000 windows, all distinct (1 per person)")
    check(len(set(T.POS)) == 11 and T.SICK in range(11), "11 distinct positive windows; the sick one is among them")
    check(sorted(T.GREY_ORDER) == [k for k in range(11) if k != T.SICK] and len(T.GREYS) == 10,
          "the 10 others each go grey exactly once; the sick one never does")
    check(all(abs(t / T.S16 - round(t / T.S16)) < 1e-9 for t, _ in T.events()), f"all {len(T.events())} beat events on the 120 BPM 16th grid")
    check(all(T.beam(b) is not None and abs(T.beam(b) - T.WX[T.POS[k]]) < 0.5 for k, b in enumerate(T.BEAM)),
          "the scan band is over each positive window at its beep")
    check(0.6 <= T.T_DROP / T.DUR <= 0.8 and T.DUR - T.T_DROP >= 2.0,
          f"payoff at {T.T_DROP} s = {T.T_DROP / T.DUR:.0%} of the reel, held {T.DUR - T.T_DROP:.1f} s")
    check(15 <= T.DUR <= 35, f"length {T.DUR} s (15-35)")


def text_boxes(key):
    s, a, b, size, col, y, fam = T.TEXT[key]
    f = ImageFont.truetype(SERIF if fam == "serif" else SANS, size)
    x0, y0, x1, y1 = f.getbbox(s, anchor="lm")
    w = f.getlength(s)
    return T.CX - w / 2, y + y0, T.CX + w / 2, y + y1, size, y1 - y0


def ending():
    times = np.arange(0, T.DUR, 1 / T.FPS)
    most = max(sum(T.text_alpha(k, t) > 0 for k in T.TEXT) for t in times)
    check(most <= 3, f"at most {most} text items on screen at once (rule: 3)")
    small = {k: h for k in T.TEXT for *_, sz, h in [text_boxes(k)] if sz < 42}
    check(not small, "every text line is set at >= 42 px" + (f"; smaller: {small}" if small else ""))
    check(T.text_alpha("bet", 0) == 1 and sum(T.text_alpha(k, 0) > 0 for k in T.TEXT) == 1, "frame 0 carries one line: the bet")
    check(T.text_alpha("bet", T.T_DROP) == 0 and T.text_alpha("only", T.T_DROP + 0.4) > 0.9, "the question is gone before the answer comes in")
    end = [k for k in T.TEXT if T.text_alpha(k, T.DUR - 1 / T.FPS) > 0]
    check(set(end) == {"only", "why1", "why2"}, f"the last frame holds the answer and its why: {end}; no new question")


def safe_zones():
    bad = []
    for k in T.TEXT:
        x0, y0, x1, y1, *_ = text_boxes(k)
        if y0 < 220 or y1 > 1500 or x1 > 940 or x0 < 0:
            bad.append((k, round(x0), round(y0), round(x1), round(y1)))
    for t in np.arange(0, T.DUR, 1 / T.FPS):
        s, dx, dy = T.camera(t)
        cam = lambda x, y: (T.CX + s * (x - T.CX) + dx, 960 + s * (y - 960) + dy)
        for k in range(11):
            if t < T.LIFTS[k]:
                x, y = cam(T.WX[T.POS[k]], T.WY[T.POS[k]])
                hw, hh = 10, 10
            else:
                x, y, sc, *_ = T.figure(k, t, cam)
                hw, hh = T.FIG_W * sc / 2, T.FIG_H * sc / 2
            if y - hh < 220 or y + hh > 1500 or x + hw > 940 or x - hw < 0:
                bad.append((round(t, 2), k, round(x), round(y)))
    check(not bad, "text, positives and figures clear the safe zones at every frame" + (f"; outside: {bad[:6]}" if bad else ""))


def kit():
    cuts = json.loads((HERE / "cuts.json").read_text())
    check(cuts["cuts"] == [round(t, 4) for t, _ in T.events()], f"cuts.json = the timeline's {len(cuts['cuts'])} beat events")
    check_onsets(HERE / "build/audio_b.wav", cuts["cuts"], roll=0.5)
    f = HERE / f"{NAME}.mp4"
    check_format(f)
    check_loudness(f, -14)
    import soundfile as sf
    x, sr = sf.read(HERE / "build/audio_b.wav")
    x = x.mean(1)
    rms = lambda a, b: 20 * np.log10(np.sqrt((x[int(a * sr):int(b * sr)] ** 2).mean()) + 1e-9)
    drop, land, last = rms(T.T_DROP, T.T_DROP + 1), rms(T.T_LAND, T.T_LAND + 1), rms(T.DUR - 1, T.DUR)
    check(drop >= max(rms(a, a + 1) for a in np.arange(0, T.DUR - 1, 0.5)) - 0.01,
          f"the drop is the loudest second ({drop:.1f} dB RMS)")
    check(land > last - 0.5 and last > drop - 14,
          f"the ending lands on a hit and rings, no fade: landing {land:.1f} dB, last second {last:.1f} dB")
    print("INFO loop: a deliberate hard cut (the held answer -> frame 0's bet), so the kit's seamless-loop check is skipped")
    print("     frame 0 at feed size:", thumb(f, HERE / "build/thumb_200.png"))


if __name__ == "__main__":
    maths()
    clock()
    ending()
    safe_zones()
    if (HERE / f"{NAME}.mp4").exists():
        kit()
    summary()
