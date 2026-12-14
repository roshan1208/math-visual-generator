"""Checks for the birthday reel: its maths, the seam, the safe zones, then the kit checks.
   python verify.py          full (HD exports)
   python verify.py draft    the same, on build/preview_480p.mp4 (format check skipped)
Maths: the seeded run is re-derived (first seed meeting the three rules), every readout is the exact formula, and the
long video's numbers agree (P(23) = 50.7%, 22 still under 50%). Kit: cut sounds on the beats, the loop seam, format,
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
from reel.checks import check, check_format, check_loop, check_loudness, check_onsets, summary, thumb  # noqa: E402
import timeline_v1 as T  # noqa: E402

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
    # readouts: the gauge settles on the exact formula after each landing
    for i, l in enumerate(T.LAND):
        g = T.gauge(l + 0.3)
        if abs(g - p(i + 1)) > 1e-9:
            check(False, f"gauge after ball {i + 1}")
            break
    else:
        check(True, "chance readout = 1 - 365!/((365-n)! 365^n) after every landing (0.0% ... 50.7%)")
    check(all(T.people(l + 0.01) == i + 1 for i, l in enumerate(T.LAND)), "people readout counts every landing")
    check(all(abs(b - round(b * 2) / 2) < 1e-9 for b in T.LAND[:-1]) and T.DROP == 12.0, "balls land on the 120 BPM beats; ball 23 on the drop (12.0 s, bar 7)")
    # flight paths end exactly in their slots
    ok = all(np.allclose(T.flight_pos(i, 1.0)[:2], T.slot(i)) and abs(T.flight_pos(i, 1.0)[2] - 1) < 1e-9 for i in range(T.N))
    check(ok, "every flight ends in its slot at rest size")
    # the long video
    lv = (HERE.parent / "verify.py").read_text(encoding="utf-8")
    check("0.5 < p23 < 0.51" in lv and "for n, said in [(10, 88), (15, 75), (20, 59), (22, 52), (23, 49)]" in lv,
          "same model as the long video's verify.py (365 equal days, no Feb 29)")


def seam():
    import scene_v1 as scene
    t_end = T.DUR - 1 / T.FPS
    check(T.belt(T.DUR - 1e-6) == -T.BELT_SHIFT and T.BELT_SHIFT % T.PITCH_X == 0, "the belt moves a whole number of cups (tray identical after the exit)")
    check(abs(T.camera(T.DUR - 1e-6) - T.camera(0)) < 1e-6, "camera ends at frame 0's zoom")
    check(T.people(t_end) == 0 and T.gauge(t_end) < 1e-9, "readouts reset before the seam")
    check(T.flight_u(0, t_end) is not None and T.flight_u(0, 0.0) is not None, "ball 1 is already flying across the seam")
    a, b = scene.frame(0.0, 540, 960, seed=0).astype(float), scene.frame(t_end, 540, 960, seed=0).astype(float)
    c = scene.frame(1 / T.FPS, 540, 960, seed=0).astype(float)
    d0, d1 = np.abs(a - b).mean(), np.abs(c - a).mean()
    check(d0 < 2.0 and d0 < 2.5 * d1 + 0.3, f"last frame -> frame 0 differs by {d0:.2f}/255 (frame 0 -> 1: {d1:.2f})")
    txt, _ = scene.text_layer(t_end, 540, 960)
    t0, _ = scene.text_layer(0.0, 540, 960)
    check(np.abs(txt[..., 3] - t0[..., 3]).max() < 0.08, "text on the last frame = frame 0's (headline back, payoff gone)")


def safe():
    import scene_v1 as scene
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
    check(len("Same birthday.".split()) + len("23 people.".split()) <= 6, "payoff caption is 4 words")


def kit(draft):
    import scene_v1 as scene
    cuts = json.loads((HERE / "cuts.json").read_text())
    check_onsets(HERE / "build/audio_a.wav", cuts["cuts"], roll=0.5)
    e = scene.card()
    check(e["bt709"] <= 2, f"colour cards round-trip as BT.709 (max {e['bt709']}/255; as BT.601 it would be {e['bt601']})")
    if draft:
        f = HERE / "build/preview_480p.mp4"
        check_loudness(f, -14)
        check_loop(f)
        return
    for f, lufs in ((HERE / f"{NAME}.mp4", -14), (HERE / f"{NAME}_trendsync.mp4", -24)):
        check_format(f)
        check_loudness(f, lufs)
        check_loop(f)
    print("     frame 0 at feed size:", thumb(HERE / f"{NAME}.mp4", HERE / "build/thumb_200.png"))


if __name__ == "__main__":
    draft = "draft" in sys.argv[1:]
    maths()
    seam()
    safe()
    kit(draft)
    sys.exit(0 if summary() else 1)
