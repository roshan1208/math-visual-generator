"""galton_board reel: checks every number on screen and in the caption, the plan's Watch list, the ending rules and the
kit checks. The bin counts are recomputed here from the seed (numpy default_rng(66), p = 0.5), independently of
make_spec.py, and compared with the per-ball paths the hero plays (three/src/shots/data/galton_board_reel.json). The
curve is recomputed from the formula and compared with the baked curve the hero draws; the pile is never fitted.
Loop: seamless (the gate drains the bins, the camera rises back to frame 0 while the pre-roll balls replay).
Run: python verify.py  (--maths: skip the video checks)"""
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "core"))
from reel.checks import check, check_format, check_loop, check_loudness, check_onsets, check_safe, summary, thumb  # noqa: E402

SPEC = json.loads((HERE / "shots.json").read_text(encoding="utf-8"))
FRAME = json.loads((HERE / "frame.json").read_text(encoding="utf-8"))
NAME = json.loads((HERE / "reel.json").read_text(encoding="utf-8"))["name"]
DATA = json.loads((ROOT / "three/src/shots/data/galton_board_reel.json").read_text(encoding="utf-8"))
HERO = (ROOT / "three/src/shots/galton_board_reel.tsx").read_text(encoding="utf-8")
LOOK = json.loads((ROOT / "core/looks" / f"{SPEC['look']}.json").read_text(encoding="utf-8"))
EV = {k: t for t, k in SPEC["events"]}
DUR = SPEC["dur"]
N, ROWS = 3000, 12
B = DATA["balls"]                                   # [t0, bin, bits, slot, jxN, jxB, C0..C12, land, theta0..11]
G = DATA["geo"]


def pile_height(c):
    return (1 - G["LH"]) + c * G["LH"] / (G["PAIR"] / 2)


def maths():
    rng = np.random.default_rng(66)
    bits = rng.integers(0, 2, size=(N, ROWS))
    counts = np.bincount(bits.sum(1), minlength=ROWS + 1).tolist()
    check(DATA["N"] == N == len(B) and DATA["rows"] == ROWS, f"3,000 balls (header '3,000 RANDOM BALLS'), 12 rows of pegs, 13 bins")
    path_ok = all(b[1] == bin(b[2]).count("1") and b[2] == sum(int(bits[i, r]) << r for r in range(ROWS)) for i, b in enumerate(B))
    check(path_ok, "every ball's bin = the number of rights in its own seeded 12-peg path (recomputed from seed 66)")
    check(DATA["counts"] == counts and np.bincount([b[1] for b in B], minlength=13).tolist() == counts,
          f"bin counts from the paths = recomputed: {counts}")
    fr = bits.mean()
    check(abs(fr - 0.5) < 3 * math.sqrt(0.25 / bits.size), f"p = 0.5: {fr:.4f} of all 36,000 peg decisions went right")
    expect = [N * math.comb(ROWS, k) / 2 ** ROWS for k in range(ROWS + 1)]
    check(all(abs(a - b) < 1e-3 for a, b in zip(expect, DATA["expect"])), "expected counts = 3000 * C(12, k) / 2^12 (binomial)")
    mu, sd = ROWS / 2, math.sqrt(ROWS) / 2
    worst = 0.0
    for x, y in DATA["curve"]:
        u = x / G["P"] + mu
        c = N * math.gamma(ROWS + 1) / (math.gamma(u + 1) * math.gamma(ROWS - u + 1)) / 2 ** ROWS
        worst = max(worst, abs(pile_height(c) - y))
    check(worst < 0.01, f"the drawn curve = the formula 3000 * C(12, k) / 2^12 (gamma-function binomial, smooth between bins; same packing rule as the pile) [max err {worst:.4f}]")
    peak = max(DATA["curve"], key=lambda q: q[1])
    check(abs(peak[0]) < 1e-6 and abs(peak[1] - pile_height(expect[6])) < 0.01, f"curve peak at the centre bin = 676.8 balls high")
    approx = max(abs(N * math.exp(-0.5 * ((k - mu) / sd) ** 2) / (sd * math.sqrt(2 * math.pi)) - e) for k, e in enumerate(expect))
    print(f"INFO normal approximation vs exact binomial: worst bin differs by {approx:.1f} balls of 677 (de Moivre-Laplace)")
    check("CURVE = D.curve" in HERO and "counts" not in re.sub(r"//.*|/\*[\s\S]*?\*/", "", HERO),
          "the hero draws the baked formula curve and never reads the pile counts (not fitted)")
    m5, e5 = sum(counts[4:9]) / N, sum(expect[4:9]) / N
    m3, e3 = sum(counts[5:8]) / N, sum(expect[5:8]) / N
    check(abs(m5 - e5) < 0.02, f"middle 5 bins: {100 * m5:.1f}% of the balls (formula {100 * e5:.1f}%); middle 3: {100 * m3:.1f}% (formula {100 * e3:.1f}%)")
    dev = [round(pile_height(c) - pile_height(e), 1) for c, e in zip(counts, expect)]
    print(f"INFO pile minus curve per bin (units = ball diameters): {dev}  (honest noise; centre bin {counts[6]} vs 676.8)")
    sd_c = math.sqrt(N * (math.comb(12, 6) / 4096) * (1 - math.comb(12, 6) / 4096))
    check(abs(counts[6] - expect[6]) < 3 * sd_c, f"centre bin {counts[6]} is within 3 sd ({sd_c:.1f}) of the expected 676.8")
    # physics of the playback
    g = 9810 / 8
    check(abs(G["G"] - g) < 1e-6, "gravity: 9.81 m/s^2 at the 8 mm ball scale (1,226 ball diameters / s^2), real time")
    land = np.array([b[19] for b in B]); t0 = np.array([b[0] for b in B])
    C = np.array([b[6:19] for b in B])
    check(bool((np.diff(C, axis=1) > 0.03).all()) and bool((C[:, 0] > 0).all()), "every hop between pegs takes > 0.03 s (no teleporting)")
    tr = land - t0
    print(f"INFO transit spout -> pile {tr.min():.2f}..{tr.max():.2f} s")
    ok = True
    for k in range(ROWS + 1):
        bl = sorted([b for b in B if b[1] == k], key=lambda b: b[3])
        ok &= [b[3] for b in bl] == list(range(len(bl)))
        for j in range(len(bl) - G["PAIR"]):
            ok &= bl[j][19] <= bl[j + G["PAIR"]][19] + 0.005      # the ball two layers up lands after the one below
    check(ok, "every bin fills bottom-up in arrival order (no ball lands on a gap)")
    tallest = max(pile_height(c) for c in counts)
    check(tallest < G["H_BIN"] - 5, f"tallest pile {tallest:.1f} stays under the divider tops ({G['H_BIN']})")
    check(land.max() < EV["curve"] and land.max() < EV["drain"], f"the last ball lands at {land.max():.2f} s, before the curve draws ({EV['curve']} s)")
    keys = FRAME["counter"]["keys"]
    ls = np.sort(land)
    bad = sum(v != f"{int(np.searchsorted(ls, t, side='right')):,}" for t, v in keys)
    check(bad == 0 and keys[-1][1] == "3,000", f"all {len(keys)} counter values = balls landed at that moment; ends 3,000")
    pre = int((t0 < 0).sum())
    drained = EV["drain"] + 0.25 + 0.07 * ROWS + math.sqrt(2 * (tallest + 22) / G["G"])
    check(t0.min() + DUR > drained + 0.5, f"loop: the {pre} pre-roll balls replay from {t0.min() + DUR:.2f} s, after the bins "
          f"have drained ({drained:.2f} s), so the last frame = frame 0")


def watch():
    steps = [s.replace("*", "").replace("\n", " ") for _, s in FRAME["header"]]
    check(steps[0] == "3,000 RANDOM BALLS: WHAT SHAPE?" and steps[1] == "RANDOM BALLS MAKE A BELL CURVE!"
          and len(steps[1].split()) <= 6, f"text test: the answer reuses the question's words: {steps[0]} -> {steps[1]}")
    ch = FRAME["chips"][0]
    check(ch["items"] == ["FLAT", "RANDOM", "CURVE"] and ch["in"] <= 0 and ch["items"][ch["win"]] == "CURVE" and ch["win_at"] == EV["payoff"],
          "chips FLAT / RANDOM / CURVE on frame 0; CURVE lights at the payoff")
    check("fontSize: 66 * k" in HERO and "50/50 AT EVERY PEG" in HERO, "story label '50/50 AT EVERY PEG' >= 60 px (66 px)")
    check("instanceColor" not in HERO and "setColorAt" not in HERO,
          "Watch: not chaos_pendulum: one chrome material for every ball, no rainbow line of objects")
    def hue(h):
        r, g_, b = (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
        mx, mn = max(r, g_, b), min(r, g_, b)
        if mx == mn:
            return None
        hh = (g_ - b) / (mx - mn) % 6 if mx == r else (b - r) / (mx - mn) + 2 if mx == g_ else (r - g_) / (mx - mn) + 4
        return 60 * hh
    cols = list(LOOK["palette"].values()) + re.findall(r"'(#[0-9A-Fa-f]{6})'", HERO) + re.findall(r'"(#[0-9A-Fa-f]{6})"', HERO)
    greens = [c for c in cols if hue(c) is not None and 90 <= hue(c) <= 170]
    check(not greens and "benford" not in HERO.split("*/", 1)[1], f"Watch: not benford: no mint/green in the look or hero, no shared code {greens}")
    check(ROWS in (12, 13, 14), "Watch: 12-14 rows (12)")
    print("PEEK  Watch: 'a satisfying, steady pour sound' is judged at the 480p draft with sound (STOP 2)")


def ending():
    pay = EV["payoff"]
    check(0.55 <= pay / DUR <= 0.8 and EV["drain"] - pay >= 2.5, f"payoff at {pay} s ({pay / DUR:.0%}), held {EV['drain'] - pay:.1f} s before the drain")
    import soundfile as sf
    x, sr = sf.read(HERE / "build/audio_b.wav")
    x = x.mean(1) if x.ndim > 1 else x
    db = lambda a, b: 20 * math.log10(np.sqrt((x[int(a * sr):int(b * sr)] ** 2).mean()) + 1e-12)
    peak = max(db(t, t + 0.5) for t in np.arange(0, DUR - 0.5, 0.25))
    check(abs(db(pay, pay + 0.5) - peak) < 1.5, f"the payoff at {pay} s is the loudest moment ({db(pay, pay + 0.5):.1f} vs peak {peak:.1f} dB)")
    body, last = db(2, 12), db(DUR - 1, DUR)
    check(last >= body - 6.0, f"the last second ({last:.1f} dB) does not fade to silence before the loop ({body:.1f} dB body)")


def layout():
    """Safe zones on whatever render exists (the overview at STOP 1). The walnut rail running off the right edge is
    scenery (safe_scenery 220-1500)."""
    for f in (HERE / f"{NAME}.mp4", HERE / "build/preview_480p.mp4", HERE / "build/overview.mp4"):
        if f.exists():
            print(f"INFO safe-zone check on {f.name}")
            cfg = json.loads((HERE / "reel.json").read_text(encoding="utf-8"))
            check_safe(f, step=0.25, scenery=[tuple(b) for b in cfg.get("safe_scenery", [])], floor=[tuple(b) for b in cfg.get("safe_floor", [])])
            return f
    print("INFO no render yet: safe zones not checked")


def kit():
    cuts = json.loads((HERE / "cuts.json").read_text(encoding="utf-8"))
    check(cuts["cuts"] == [t for t, _ in SPEC["events"]], f"cuts.json = the spec's {len(cuts['cuts'])} beat events")
    f = HERE / f"{NAME}.mp4"
    if not f.exists():
        f = HERE / "build/preview_480p.mp4"
    if not f.exists():
        print("INFO no draft yet: format / loudness / loop / onset checks wait for STOP 2")
        return
    check_onsets(HERE / "build/audio_a.wav", cuts["cuts"], roll=0.5)
    check_format(f, hi=25.5)
    check_loudness(f, -14)
    check_loop(f)
    print("     frame 0 at feed size:", thumb(f, HERE / "build/thumb_200.png"))


if __name__ == "__main__":
    maths()
    watch()
    if (HERE / "build/audio_b.wav").exists():
        ending()
    if "--maths" not in sys.argv:
        layout()
        kit()
    sys.exit(0 if summary() else 1)
