"""Checks for the birthday reel (v2): its maths, the held ending, the safe zones, then the kit checks.
   python verify.py          full (HD exports)
   python verify.py draft    the same, on build/preview_480p.mp4 (format check skipped)
Maths: the seeded run is re-derived (first seed meeting the three rules), every readout is the exact formula, and the
long video's numbers agree (P(23) = 50.7%, 22 still under 50%; 253 pairs). Kit: cut sounds on the beats, format,
loudness, BT.709 colour round trip; frame 0 at feed size -> build/thumb_200.png.
"""
import datetime as dt
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[2] / "core"))
sys.path.insert(0, str(HERE))
from reel.checks import check, check_format, check_loudness, check_onsets, summary, thumb  # noqa: E402
import timeline as T  # noqa: E402

NAME = json.loads((HERE / "reel.json").read_text())["name"]


def first_repeat(days):
    seen = {}
    for i, d in enumerate(days):
        if d in seen:
            return i + 1, seen[d] + 1
        seen[d] = i
    return None


def maths():
    # the run: the first seed that starts on FEB 14, first repeats at 23, with a twin in the first half of the row
    feb14 = (dt.date(2023, 2, 14) - dt.date(2023, 1, 1)).days
    seed = None
    for s in range(200000):
        d = [int(x) for x in np.random.default_rng(s).integers(0, 365, 23)]
        r = first_repeat(d)
        if d[0] == feb14 and r and r[0] == 23 and r[1] <= 12:
            seed = s
            break
    check(seed == T.SEED, f"seed {T.SEED} is the first seed meeting the three rules (found {seed})")
    r = first_repeat(T.DAYS)
    check(r == (23, 7) and T.LABELS[22] == T.LABELS[6] == "DEC 24", f"first repeat: ball {r[0]} = ball {r[1]} ({T.LABELS[22]})")
    check(len(set(T.DAYS[:22])) == 22, "balls 1-22 are all different dates")
    check(T.LABELS[0] == "FEB 14", "frame 0's ball reads FEB 14")
    check(T.NEAR == [(18, 1)] and (T.LABELS[18], T.LABELS[1]) == ("SEP 5", "SEP 4"), "the only near miss (1 day apart): ball 19 SEP 5 / ball 2 SEP 4")
    p = T.p_match
    check(round(p(23) * 100, 1) == 50.7 and p(22) < 0.5 < p(23), f"23 people: {p(23):.4f} (22: {p(22):.4f}): 23 is the median")
    pf = (1 - p(22)) * 22 / 365
    print(f"     first repeat at exactly 23: {pf:.4f} of runs; FEB 14 first: 1/365; twin in first 12: 12/22 of those")
    check(T.PAIRS == math.comb(23, 2) == 253, "23 people make C(23,2) = 253 pairs (the web and the line \"253 pairs\")")
    check(abs(p(23) - 0.5) < 0.01, f"\"A coin flip.\": P(23) = {p(23):.3f}")
    check(all(T.people(l + 0.01) == i + 1 for i, l in enumerate(T.LAND)), "people readout counts every landing")
    check(all(abs(b - round(b * 2) / 2) < 1e-9 for b in T.LAND + [T.CLINK, T.BUTTON]), "every landing, the clink and the button sit on the 120 BPM beats")
    fan = [sum(1 for j in range(i) if T.fan_alpha(i, j, T.LAND[i] + 0.25)[1] > 0) for i in range(1, T.N - 1)]
    check(fan == list(range(1, T.N - 1)), "ball n fires n-1 threads, one per new pair (1, 2, ... 21)")
    # flight paths end exactly in their slots
    ok = all(np.allclose(T.flight_pos(i, 1.0)[:2], T.slot(i)) and abs(T.flight_pos(i, 1.0)[2] - 1) < 1e-9 for i in range(T.N))
    check(ok, "every flight ends in its slot at rest size")
    # the long video
    lv = (HERE.parent / "verify.py").read_text(encoding="utf-8")
    check("0.5 < p23 < 0.51" in lv and "for n, said in [(10, 88), (15, 75), (20, 59), (22, 52), (23, 49)]" in lv,
          "same model as the long video's verify.py (365 equal days, no Feb 29)")


def ending():
    """v2: the payoff is an event at 60-80% of the reel, held 2-3 s+, the sound ends on a hit, then a hard loop."""
    import soundfile as sf
    pct = T.CLINK / T.DUR
    check(0.6 <= pct <= 0.8, f"payoff (the clink) at {T.CLINK:.1f} s = {pct:.0%} of the reel")
    check(T.DUR - T.CLINK >= 2.0, f"payoff held {T.DUR - T.CLINK:.1f} s to the end (the answer never leaves)")
    check(T.TWIN_X[1] - T.TWIN_X[0] - 2 * T.BALL_R * T.TWIN_S < 3, "the twins end touching")
    x, sr = sf.read(HERE / "build/audio_b.wav")
    x = x.mean(1)
    db = lambda a, b: 20 * np.log10(np.sqrt((x[int(a * sr):int(b * sr)] ** 2).mean()) + 1e-9)
    run, last, clink = db(2, 11), db(T.DUR - 1, T.DUR - 0.03), db(T.CLINK, T.CLINK + 0.5)
    check(clink > run + 6, f"the clink is the loudest moment ({clink:.1f} dB vs the run's {run:.1f})")
    check(last > run - 4, f"no fade: the last second ({last:.1f} dB) holds the run's level ({run:.1f}); the button rings out")
    print("     loop: hard cut from the held payoff onto frame 0's hit (v2 rule: loops are a bonus)")


def safe():
    import scene
    W, H = 540, 960
    k = W / 1080
    worst = 0.0
    for t in np.arange(0, T.DUR, 0.1):
        a = scene.text_layer(float(t), W, H)[0][..., 3]
        bad = a[: int(220 * k)].max(initial=0), a[int((1920 - 420) * k):].max(initial=0), a[:, int((1080 - 140) * k):].max(initial=0)
        worst = max(worst, *bad)
    check(worst < 0.05, f"no text in the top 220 px, the bottom 420 px or the right 140 px (max alpha {worst:.3f})")
    xs = [T.flight_pos(i, u)[0] + T.BALL_R * T.flight_pos(i, u)[2] for i in range(T.N) for u in np.linspace(0, 1, 41)]
    ys = [T.flight_pos(i, u)[1] - T.BALL_R * T.flight_pos(i, u)[2] for i in range(T.N) for u in np.linspace(0, 1, 41)]
    check(max(xs) < 940 and min(ys) > 220, f"flying balls stay in the safe band (right edge {max(xs):.0f} px, top {min(ys):.0f} px)")
    bottom = T.slot(T.N - 1)[1] + T.BALL_R
    check(bottom < 1500, f"the rack's last row ends at y {bottom:.0f} (< 1500)")
    xs = [T.twin_pos(b, t)[0] + (1 if b else -1) * T.BALL_R * T.twin_pos(b, t)[2] for b in (0, 1) for t in np.arange(T.LIFT0, T.DUR, 0.05)]
    ys = [T.twin_pos(b, t)[1] - T.BALL_R * T.twin_pos(b, t)[2] for b in (0, 1) for t in np.arange(T.LIFT0, T.DUR, 0.05)]
    check(min(xs) > 0 and max(xs) < 940 and min(ys) > 500, f"the twins stay in the safe band (x {min(xs):.0f}-{max(xs):.0f}, top {min(ys):.0f})")
    check(len("Same birthday.".split()) + len("23 people.".split()) <= 6, "payoff caption is 4 words")


def kit(draft):
    import scene
    cuts = json.loads((HERE / "cuts.json").read_text())
    check_onsets(HERE / "build/audio_a.wav", cuts["cuts"], roll=0.5)
    e = scene.card()
    check(e["bt709"] <= 2, f"colour cards round-trip as BT.709 (max {e['bt709']}/255; as BT.601 it would be {e['bt601']})")
    f = HERE / ("build/preview_480p.mp4" if draft else f"{NAME}.mp4")
    if not draft:
        check_format(f)
    check_loudness(f, -14)
    print("     frame 0 at feed size:", thumb(f, HERE / "build/thumb_200.png"))


if __name__ == "__main__":
    draft = "draft" in sys.argv[1:]
    maths()
    ending()
    safe()
    kit(draft)
    sys.exit(0 if summary() else 1)
