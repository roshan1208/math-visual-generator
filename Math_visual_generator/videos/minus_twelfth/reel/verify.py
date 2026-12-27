"""minus_twelfth reel: checks every number on screen and in the caption, the plan's Watch list, the ending rules and
the kit checks. Maths is recomputed here independently of make_spec.py, then compared with the baked data the hero
draws (three/src/shots/data/minus_twelfth_reel.json). Loop: answer -> bet hard cut (the lit row -> frame 0).
Run: python verify.py  (--maths: skip the video checks)"""
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "core"))
from reel.checks import check, check_format, check_loudness, check_onsets, check_safe, summary, thumb  # noqa: E402

SPEC = json.loads((HERE / "shots.json").read_text(encoding="utf-8"))
FRAME = json.loads((HERE / "frame.json").read_text(encoding="utf-8"))
NAME = json.loads((HERE / "reel.json").read_text())["name"]
DATA = json.loads((ROOT / "three/src/shots/data/minus_twelfth_reel.json").read_text(encoding="utf-8"))
HERO = (ROOT / "three/src/shots/minus_twelfth_reel.tsx").read_text(encoding="utf-8")
EV = {k: t for t, k in SPEC["events"]}
DUR = SPEC["dur"]
LN2 = math.log(2)
N = DATA["N"]


def orders(n):
    """The four queues, rebuilt here (not imported from make_spec)."""
    L = list(range(1, n + 1))
    R, j = [], 1
    while len(R) < n:
        R += [2 * j - 1, 4 * j - 2, 4 * j]; j += 1
    G = {}
    for g, tg in DATA["targets"].items():
        s, o, e, out = 0.0, 1, 2, []
        for _ in range(n):
            if s <= tg:
                out.append(o); s += 1 / o; o += 2
            else:
                out.append(e); s -= 1 / e; e += 2
        G[g] = out
    return {"L": L, "R": R[:n], **G}


def maths():
    Q = orders(N)
    S = {k: np.concatenate([[0.0], np.cumsum([(1 if d % 2 else -1) / d for d in q])]) for k, q in Q.items()}
    check(abs(S["L"][-1] - LN2) < 1e-6 and round(LN2, 3) == 0.693, f"in turn (1 - 1/2 + 1/3 ...) -> {S['L'][-1]:.6f} = ln 2 = 0.693")
    check(abs(S["R"][-1] - LN2 / 2) < 1e-5 and round(LN2 / 2, 3) == 0.347,
          f"full, empty, empty -> {S['R'][-1]:.6f} = ln 2 / 2 = 0.347: exactly half")
    for g, tg in DATA["targets"].items():
        check(abs(S[g][-1] - tg) < 1e-4, f"greedy order for the line at {tg}: lands on {S[g][-1]:.6f} (Riemann 1854)")
    # Watch: the same cups. In each queue no cup repeats, and every cup up to a bound has appeared (a rearrangement).
    for k, q in Q.items():
        seen = set(q)
        odd_n = sum(1 for d in q if d % 2)
        even_n = len(q) - odd_n
        full = all(d in seen for d in range(1, 2 * odd_n, 2)) and all(d in seen for d in range(2, 2 * even_n + 1, 2))
        check(len(seen) == len(q) and full, f"queue {k}: {len(q):,} cups, no cup twice, no cup skipped "
              f"(full cups 1/1 .. 1/{2 * odd_n - 1}, empty 1/2 .. 1/{2 * even_n})")
    check(Q["L"][:6] == [1, 2, 3, 4, 5, 6] and Q["R"][:6] == [1, 2, 4, 3, 6, 8],
          "the first cups on screen: L 1, 1/2, 1/3, 1/4 ...; R hops to 1, 1/2, 1/4, 1/3, 1/6, 1/8 ...")
    # Watch: what is drawn is the true running total
    lv, fps = DATA["level"], DATA["fps"]
    for k in ("L", "R", "G1", "G2"):
        cups = DATA["cups"][k]
        D = DATA["D"][k]
        ok = all(abs(lv[k][min(len(lv[k]) - 1, int(math.ceil((c["t"] + D) * fps)) + 1)] - S[k][c["k"]]) < 1e-4
                 for c in cups[:-1] if (c["t"] + D) < DATA["ff"][k][0])
        check(ok, f"{k}: after each of its {len(cups)} cups on the beat, the drawn level = the running total")
        a, b = (int(DATA["ff"][k][0] * fps), int(DATA["ff"][k][1] * fps))
        h = DATA["head"][k]
        bad = 0
        for f in range(a + 1, b):
            lo, hi = int(h[f - 1]) - 2, int(math.ceil(h[f + 1])) + 2
            seg = S[k][max(0, lo):min(N, hi) + 1]
            if not (seg.min() - 1e-5 <= lv[k][f] <= seg.max() + 1e-5):
                bad += 1
        check(bad == 0, f"{k}: fast-forward frames show a level inside that frame's true running totals ({b - a} frames, {bad} outside)")
        check(abs(lv[k][-1] - S[k][N]) < 1e-5, f"{k}: final level {lv[k][-1]:.5f} = the total after {N:,} cups")
        mx = max(lv[k])
        check(min(lv[k][int(EV['go2'] * fps) if k.startswith('G') else 0:]) >= 0 and mx <= DATA["cap"],
              f"{k}: never below empty or over the brim (max {mx:.3f} of {DATA['cap']} cups)")
    # cup 1 really holds one jar-cup: the hero's cup interior (a frustum) vs the jar's area per unit of level
    r1 = float(re.search(r"CUP_R1 = ([\d.]+)", HERO).group(1)); ch = float(re.search(r"CUP_H = ([\d.]+)", HERO).group(1))
    ri = float(re.search(r"RI = ([\d.]+)", HERO).group(1))
    a, b, h = 0.76 * r1, 0.9 * r1, (ch - 0.18) * r1
    vcup, vjar = math.pi * h / 3 * (a * a + a * b + b * b), math.pi * ri * ri
    check(abs(vcup / vjar - 1) < 0.02, f"cup 1 holds {vcup / vjar:.3f} jar-cups (cups scale as (1/k)^(1/3): volume 1/k)")
    # the counter
    keys = FRAME["counter"]["keys"]
    nums = [int(str(v).replace(",", "").replace("+", "")) for _, v in keys]
    p1 = [n for (t, _), n in zip(keys, nums) if t < EV["bet2"]]
    check(p1 == sorted(p1) and keys[[t for t, _ in keys].index(8.0)][1] == "1,000,000+",
          "counter climbs 1 .. 1,000,000+ (phase 1), never backwards; '+' = and counting, never 'infinity'")
    hdr = " ".join(s for _, s in FRAME["header"])
    check("-1/12" not in hdr and "INFINIT" not in hdr.upper(), "no -1/12 and no 'infinity' on screen (Watch)")


def ending():
    pay = EV["payoff"]
    check(DUR - pay >= 2.5, f"payoff at {pay} s ({pay / DUR:.0%}), answer held {DUR - pay:.1f} s; first payoff at {EV['half']} s")
    steps = [s.replace("*", "").replace("\n", " ") for _, s in FRAME["header"]]
    check("LEVEL" in steps[0] and "LEVEL" in steps[1] and "LEVEL" in steps[2] and "LEVEL" in steps[3],
          f"headers tell the story and reuse the question's word: {' / '.join(steps)}")
    import soundfile as sf
    x, sr = sf.read(HERE / "build/audio_b.wav")
    x = x.mean(1) if x.ndim > 1 else x
    db = lambda a, b: 20 * math.log10(np.sqrt((x[int(a * sr):int(b * sr)] ** 2).mean()) + 1e-12)
    body, last = db(2, 12), db(DUR - 1, DUR)
    peak = max(db(t, t + 0.5) for t in np.arange(0, DUR - 0.5, 0.25))
    check(abs(db(pay, pay + 0.5) - peak) < 1.5, f"the payoff at {pay} s is the loudest moment ({db(pay, pay + 0.5):.1f} vs peak {peak:.1f} dB)")
    check(last >= body - 3.0, f"the last second ({last:.1f} dB) does not fade away from the build-up ({body:.1f} dB)")


def kit():
    cuts = json.loads((HERE / "cuts.json").read_text())
    check(cuts["cuts"] == [t for t, _ in SPEC["events"]], f"cuts.json = the spec's {len(cuts['cuts'])} beat events")
    check_onsets(HERE / "build/audio_a.wav", cuts["cuts"], roll=0.5)
    f = HERE / f"{NAME}.mp4"
    if f.exists():
        check_format(f, hi=35.0)
    else:
        f = HERE / "build/preview_480p.mp4"
        print(f"INFO no HD export yet; checking the draft {f.name}")
        check_format(f, hi=35.0)
    check_loudness(f, -14)
    print("INFO loop: hard cut from the lit row of jars to frame 0's hop (answer -> bet)")
    check_safe(f)
    print("     frame 0 at feed size:", thumb(f, HERE / "build/thumb_200.png"))


if __name__ == "__main__":
    maths()
    if (HERE / "build/audio_b.wav").exists():
        ending()
    if "--maths" not in sys.argv:
        kit()
    sys.exit(0 if summary() else 1)
