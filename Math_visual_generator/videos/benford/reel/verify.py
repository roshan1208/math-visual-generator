"""benford reel v2: checks every number on screen and in the caption, the plan's Watch list, the ending rules and the kit
checks. The tallies are recomputed here from the frozen World Bank snapshot (data/wdi_2023_money.json), independently of
make_spec.py, then compared with the baked data the hero draws (three/src/shots/data/benford_reel.json).
Loop: seamless (the drain empties the tubes, the press slides back, the USA plate glides in = frame 0).
Run: python verify.py  (--maths: skip the video checks)"""
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "core"))
from reel.checks import check, check_format, check_loop, check_loudness, check_onsets, check_safe, summary, thumb  # noqa: E402

SNAP = json.loads((HERE / "data/wdi_2023_money.json").read_text(encoding="utf-8"))
SPEC = json.loads((HERE / "shots.json").read_text(encoding="utf-8"))
FRAME = json.loads((HERE / "frame.json").read_text(encoding="utf-8"))
NAME = json.loads((HERE / "reel.json").read_text())["name"]
DATA = json.loads((ROOT / "three/src/shots/data/benford_reel.json").read_text(encoding="utf-8"))
HERO = (ROOT / "three/src/shots/benford_reel.tsx").read_text(encoding="utf-8")
EV = {k: t for t, k in SPEC["events"]}
DUR = SPEC["dur"]
ROWS, FX = SNAP["rows"], SNAP["jpy_per_usd"]


def first_digit(x):
    s = f"{x:.15e}"
    return int(s[0])


def maths():
    N = len(ROWS)
    usd = Counter(first_digit(r["usd"]) for r in ROWS)
    jpy = Counter(first_digit(r["usd"] * FX) for r in ROWS)
    tu, tj = [usd[d] for d in range(1, 10)], [jpy[d] for d in range(1, 10)]
    check(N == 2778 and DATA["N"] == N, f"2,778 real numbers in the snapshot and on screen (label '2,778 REAL MONEY NUMBERS') [{N}]")
    check(len({r["iso3"] for r in ROWS}) == 208, "208 countries and territories with data (caption)")
    check(len(SNAP["indicators"]) == 15 and SNAP["fetched"] == "2026-12-26", f"15 WDI money indicators, year 2023, fetched {SNAP['fetched']}")
    check(abs(FX - 140.49) < 0.01, f"yen rate = World Bank 2023 average 140.49 per $ [{FX:.4f}]")
    check(DATA["n_usd"] == tu and DATA["n_jpy"] == tj, f"baked tube counts = recomputed: $ {tu} / yen {tj}")
    su, sj = 100 * tu[0] / N, 100 * tj[0] / N
    check(f"{su:.1f}" == "28.4" and f"{sj:.1f}" == "29.1", f"1s: 28.4% in dollars, 29.1% in yen [{su:.2f}, {sj:.2f}]")
    check(f"{100 * tu[8] / N:.1f}" == "4.0" and min(tu) == tu[8] and min(tj) == tj[8], "9 is the rarest first digit in both currencies (4.0% / 4.3%)")
    check(tu == sorted(tu, reverse=True) and tj == sorted(tj, reverse=True), "both staircases fall monotonically 1 -> 9")
    diff = max(abs(100 * (a - b) / N) for a, b in zip(tu, tj))
    check(diff < 1.5, f"yen vs dollars: no tube moves 1.5 points or more (caption) [{diff:.3f}]")
    ben = [100 * math.log10(1 + 1 / d) for d in range(1, 10)]
    check(f"{ben[0]:.1f}" == "30.1" and f"{ben[8]:.1f}" == "4.6" and abs(100 / 9 - 11.1) < 0.05,
          "Benford's law 30.1% / 4.6%; a fair share would be 1 in 9 (11.1%)")
    gdp = {r["iso3"]: r["usd"] for r in ROWS if r["indicator"] == "NY.GDP.MKTP.CD"}
    check(len(gdp) == 204, f"204 GDPs (caption) [{len(gdp)}]")
    for p, iso in zip(DATA["plates"], ["USA", "CHN", "DEU", "JPN", "IND"]):
        check(p["text"] == f"${round(gdp[iso]):,}", f"plate {p['tag']}: {p['text']} = WB 2023 GDP")
    exp_digits = [first_digit(gdp[c]) for c in ["USA", "CHN", "DEU", "JPN", "IND"]]
    check([c[0] for c in DATA["coins"][:5]] == exp_digits == [2, 1, 4, 4, 3], f"the opening coins are their plates' first digits {exp_digits}")
    ys = DATA["yen_side"]["text"]
    check(ys == f"¥{round(gdp['USA'] * FX):,}" and ys[1] == "3", f"USA yen plate {ys} = $ x 140.49, starts with 3 (its coin hops 2 -> 3)")
    for s in DATA["pool"]:
        v = int(s[1:].replace(",", ""))
        check(any(abs(r["usd"] - v) < 0.6 for r in ROWS), f"flood plate {s} is a real snapshot value")
        break
    check(all(any(abs(r["usd"] - int(s[1:].replace(",", ""))) < 0.6 for r in ROWS) for s in DATA["pool"]), "all 24 flood plates are real snapshot values")
    vals = sorted(r["usd"] for r in ROWS)
    lo = min(ROWS, key=lambda r: r["usd"])
    check(round(vals[0]) == 250 and lo["country"] == "Burundi" and lo["stat"] == "GDP per person" and abs(vals[-1] - 27.8115e12) < 1e8
          and round(math.log10(vals[-1] / vals[0])) == 11, "caption reply: $250 (Burundi GDP per person) to $27.8 trillion, eleven powers of ten")
    check(round(gdp["USA"] / 1e12, 1) == 27.8 and int(gdp["USA"] * FX / 1e12) == 3907, "caption reply: USA $27.8 trillion = ¥3,907 trillion")
    # the coins the hero draws: digit multisets and slot order
    C = DATA["coins"]
    check(Counter(c[0] for c in C) == usd and Counter(c[1] for c in C) == jpy, "per-coin digits ($ face, yen face) match the snapshot tallies")
    ok_slots = True
    for d in range(1, 10):
        a = sorted([c for c in C if c[0] == d], key=lambda c: c[3])
        b = sorted([c for c in C if c[1] == d], key=lambda c: c[7])
        ok_slots &= [c[3] for c in a] == list(range(len(a))) and all(a[i][4] <= a[i + 1][4] + 0.01 for i in range(len(a) - 1))
        ok_slots &= [c[7] for c in b] == list(range(len(b))) and all(b[i][6] <= b[i + 1][6] + 0.01 for i in range(len(b) - 1))
    check(ok_slots, "every tube fills bottom-up in landing order, in both currencies (no coin lands on a gap)")
    g = DATA["geo"]
    top = g["FLOOR_Y"] + math.ceil(max(tu + tj) / g["PER_LAYER"]) * g["LAYER"]
    check(top < g["TUBE_TOP"], f"the tallest stack ({top:.2f}) fits under the tube rim ({g['TUBE_TOP']})")
    check(min(c[6] - c[5] for c in C) > 1.5 and max(c[6] for c in C) <= EV["landed"] + 0.1,
          f"toss: every coin flies > 1.5 s (slow motion) and has landed by {EV['landed']} s")
    check(max(c[4] for c in C) < EV["yen"] - 0.3, f"every dollar coin has landed before the yen step ({max(c[4] for c in C):.2f} s)")
    # counter: recomputed from the coin landing times
    keys = FRAME["counter"]["keys"]
    bad = 0
    for t, v in keys:
        if t >= EV["toss"]:                       # held through the toss; pops to the yen share once all have landed
            bad += not (t >= max(c[6] for c in C) and v == f"{100 * sum(c[1] == 1 for c in C) / len(C):.1f}%")
            continue
        if True:
            n = [c for c in C if c[4] <= t + 0.001]
            sh = 100 * sum(c[0] == 1 for c in n) / len(n)
        else:
            n = [c for c in C if c[6] <= t + 0.001]
            sh = 100 * sum(c[1] == 1 for c in n) / len(n)
        dec = 1 if "." in v else 0
        bad += f"{sh:.{dec}f}%" != v
    check(bad == 0, f"all {len(keys)} counter values = share of 1s among the coins in the tubes at that moment")
    check(keys[-1][1] == "29.1%" and any(v == "28.4%" for _, v in keys), "counter ends 28.4% ($) then 29.1% (yen)")
    fair = DATA["fair"]
    lands = sorted(c[4] for c in C)
    fr = int(round(9.0 * DATA["fps"]))
    check(abs(fair[fr] - sum(x <= fr / DATA["fps"] for x in lands) / 9) < 0.01, "the FAIR SHARE line = coins landed / 9, live")


def watch():
    text = " ".join(s for _, s in FRAME["header"]) + " " + " ".join(re.findall(r"text: '([^']+)'", HERO))
    text += " " + " ".join(sh["params"].get("text", "") for sh in SPEC["shots"])
    check(not re.search(r"UNCHANGED|EXACTLY|IDENTICAL|SAME SHAPE", text.upper()), "Watch: never 'unchanged/exactly' about the yen step on screen")
    steps = [s.replace("*", "").replace("\n", " ") for _, s in FRAME["header"]]
    check(steps[0] == "WHICH DIGIT STARTS MOST NUMBERS?" and steps[1] == "1 STARTS MOST NUMBERS!" and len(steps[0].split()) <= 6,
          f"text test: the answer reuses the question's words: {steps[0]} -> {steps[1]}")
    labs = re.findall(r"\{text: '([^']+)', a:", HERO)
    check(labs == ["REAL 2023 GDPs", "2,778 REAL MONEY NUMBERS", "SAME MONEY, IN YEN"], f"story labels in order: {labs}")
    check("fontSize: 64 * k" in HERO and "fontSize: 62 * k" in HERO, "story labels >= 60 px (64 / 62 px)")
    check("GOLD_C" in HERO and "d === 1 ? GOLD_C : SILVER_C" in HERO, "gold only for coins that start with 1 (and the answer)")
    lt = re.findall(r"\{text: '[^']+', a: ([^,]+), b: ([^}]+)\}", HERO)
    print("INFO label windows:", lt)


def ending():
    pay = EV["payoff"]
    check(0.6 <= pay / DUR <= 0.8 and EV["drain"] - pay >= 2.5, f"payoff at {pay} s ({pay / DUR:.0%}), held {EV['drain'] - pay:.1f} s before the drain")
    import soundfile as sf
    x, sr = sf.read(HERE / "build/audio_b.wav")
    x = x.mean(1) if x.ndim > 1 else x
    db = lambda a, b: 20 * math.log10(np.sqrt((x[int(a * sr):int(b * sr)] ** 2).mean()) + 1e-12)
    peak = max(db(t, t + 0.5) for t in np.arange(0, DUR - 0.5, 0.25))
    check(abs(db(pay, pay + 0.5) - peak) < 1.5, f"the payoff at {pay} s is the loudest moment ({db(pay, pay + 0.5):.1f} vs peak {peak:.1f} dB)")
    body, last = db(2, 12), db(DUR - 1, DUR)
    check(last >= body - 6.0, f"the last second ({last:.1f} dB) does not fade to silence before the loop ({body:.1f} dB body)")


def kit():
    cuts = json.loads((HERE / "cuts.json").read_text())
    check(cuts["cuts"] == [t for t, _ in SPEC["events"]], f"cuts.json = the spec's {len(cuts['cuts'])} beat events")
    check_onsets(HERE / "build/audio_a.wav", cuts["cuts"], roll=0.5)
    f = HERE / f"{NAME}.mp4"
    if not f.exists():
        f = HERE / "build/preview_480p.mp4"
        print(f"INFO no HD export yet; checking the draft {f.name}")
    check_format(f, hi=35.0)
    check_loudness(f, -14)
    check_loop(f)
    # background / moving scenery that runs off the right edge: the plate conveyor (the next number arriving) and the
    # wall's green dado meeting the floor
    check_safe(f, scenery=((540, 700), (1120, 1300)))
    print("     frame 0 at feed size:", thumb(f, HERE / "build/thumb_200.png"))


if __name__ == "__main__":
    maths()
    watch()
    if (HERE / "build/audio_b.wav").exists():
        ending()
    if "--maths" not in sys.argv:
        kit()
    sys.exit(0 if summary() else 1)
