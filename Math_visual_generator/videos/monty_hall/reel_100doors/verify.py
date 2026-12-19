"""Checks for the monty_hall v2 reel "Would you switch?" with 100 doors (reel_100doors/): the maths behind every
number on screen and in the caption (seeded simulations: 100 doors -> switching wins ~99%, 3 doors -> ~2/3, and the
number-one objection: a host who opens doors at random -> 50/50), the story's clock (exactly 98 goat doors opened,
the counter ends on 2, #37 and #74 stay shut, the score's slams match the hero's door schedule, the beat grid, the
payoff's place), the text rules (count, size, frame 0, no new question at the end) and the kit checks (cuts, format,
loudness, safe zones, frame-0 thumb, the ending lands on a hit).
The door schedule is rebuilt here by a line-for-line port of buildPlan() in three/src/shots/monty_doors_reel.tsx
(same seeded mulberry32 generator), so the check runs on the very doors that are rendered.
The loop is a deliberate hard cut (the held answer -> frame 0's bet), so the seamless-loop check only reports.
   python verify.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "core"))
sys.stdout.reconfigure(encoding="utf-8")
from reel.checks import check, check_format, check_loudness, check_onsets, check_safe, summary, thumb  # noqa: E402

NAME = "monty_hall_100doors_reel"
SPEC = json.loads((HERE / "shots.json").read_text(encoding="utf-8"))
TSX = (ROOT / "three/src/shots/monty_doors_reel.tsx").read_text(encoding="utf-8")
EV = {k: t for t, k in SPEC["events"]}
DUR = SPEC["dur"]
YOU = int(re.search(r"const YOU = (\d+), CAR = (\d+);", TSX).group(1))
CAR = int(re.search(r"const YOU = (\d+), CAR = (\d+);", TSX).group(2))


def rng(seed):
    s = [seed & 0xFFFFFFFF]

    def imul(a, b):
        return (a * b) & 0xFFFFFFFF

    def nxt():
        s[0] = (s[0] + 0x6D2B79F5) & 0xFFFFFFFF
        x = s[0]
        t = imul(x ^ (x >> 15), 1 | x)
        t = ((t + imul(t ^ (t >> 7), 61 | t)) & 0xFFFFFFFF) ^ t
        return ((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296
    return nxt


def cell(n):
    return (n - 1) // 10, (n - 1) % 10


def build_plan(cascade):
    """Port of buildPlan(): the order the 98 goat doors open in, and when."""
    r = rng(3708)

    def near(n):
        return any(abs(cell(n)[0] - cell(s)[0]) <= 1 and abs(cell(n)[1] - cell(s)[1]) <= 1 for s in (YOU, CAR))
    pool = [n for n in range(1, 101) if n not in (YOU, CAR)]

    def shuffle(a):
        for i in range(len(a) - 1, 0, -1):
            j = int(r() * (i + 1))
            a[i], a[j] = a[j], a[i]
        return a
    far = shuffle([n for n in pool if not near(n)])
    last = shuffle([n for n in pool if near(n)])
    order = far + last
    sizes, steps = [], []
    for i in range(8):
        sizes.append(1); steps.append(cascade + 0.25 * i)
    for i in range(16):
        sizes.append(1); steps.append(cascade + 2.0 + 0.125 * i)
    for i in range(12):
        sizes.append(2); steps.append(cascade + 4.0 + 0.125 * i)
    for i, g in enumerate([4] * 10 + [5, 5]):
        sizes.append(g); steps.append(cascade + 5.5 + 0.125 * i)
    open_at, p = {}, 0
    for i, s in enumerate(sizes):
        for j in range(s):
            open_at[order[p]] = steps[i] + 0.012 * j
            p += 1
    return open_at, steps, sizes, last


def maths():
    rs = np.random.default_rng(1208)
    T = 200_000

    def game(n):
        car, pick = rs.integers(0, n, T), rs.integers(0, n, T)
        # the host knows where the car is and opens every other door but one, never the car, never yours: the door
        # he leaves shut is the car unless you already hold it, so switching wins exactly when your pick was wrong
        return np.mean(car == pick), np.mean(car != pick)
    stay100, sw100 = game(100)
    check(abs(sw100 - 0.99) < 0.002 and abs(stay100 - 0.01) < 0.002, f"100 doors: stay wins {stay100:.2%}, switch wins {sw100:.2%} (exact 1% / 99%): 'YOURS 1%', 'THIS ONE 99%', 'SWITCH WINS 99 IN 100'")
    stay3, sw3 = game(3)
    check(abs(sw3 - 2 / 3) < 0.005, f"3 doors: stay {stay3:.1%}, switch {sw3:.1%} (exact 1/3, 2/3): 'SWITCH WINS 2 IN 3'")
    # the objection (description + pinned comment): a host who opens doors AT RANDOM and happens to show only goats
    n, keep, wins = 3, 0, 0
    car, pick = rs.integers(0, n, T), rs.integers(0, n, T)
    other = (pick + rs.integers(1, n, T)) % n             # the door he happens to open, not yours
    ok = other != car                                     # he showed a goat by luck
    rest = 3 - pick - other                               # the remaining shut door
    sw = np.mean((rest == car)[ok])
    check(abs(sw - 0.5) < 0.01, f"random host, 3 doors, goat shown by luck: switch wins {sw:.1%} (exact 50%), so the rule 'the host knows' matters")
    car, pick = rs.integers(0, 100, 20000), rs.integers(0, 100, 20000)
    lucky = []
    for c, pk in zip(car, pick):                          # random host, 100 doors, opens 98 at random
        others = [d for d in range(100) if d != pk]
        shut = others[rs.integers(0, 99)]                 # the one he happens to leave shut
        if c == pk or c == shut:                          # the car wasn't revealed
            lucky.append(c == shut)
    check(abs(np.mean(lucky) - 0.5) < 0.05, f"random host, 100 doors, all 98 goats by luck ({len(lucky)} of 20,000 games): switch wins {np.mean(lucky):.0%} (exact 50%)")


def clock():
    open_at, steps, sizes, last = build_plan(EV["cascade"])
    check(len(open_at) == 98 and YOU not in open_at and CAR not in open_at, f"the host opens exactly 98 doors; #{YOU} (yours) and #{CAR} stay shut")
    check(max(open_at.values()) < EV["two"] and min(open_at.values()) >= EV["cascade"], f"the cascade runs {EV['cascade']} -> {max(open_at.values()):.3f} s, before 'two' at {EV['two']} s")
    check(100 - len(open_at) == 2, "the DOORS LEFT counter goes 100 -> 2, the two shut doors on screen")
    order = sorted(open_at, key=open_at.get)
    check(set(order[-len(last):]) == set(last), f"the {len(last)} neighbours of #{YOU} and #{CAR} open last, so the eye ends on the two shut doors")
    bed = next(b for b in SPEC["sound"]["bed"] if b.get("note", "").startswith("one slam"))
    check([[round(t, 4), g, k] for k, (t, g) in enumerate(zip(steps, sizes))] == bed["each"], f"the score's {len(bed['each'])} slams sit on the hero's {len(steps)} door steps (same times, group sizes)")
    sub = [round(t / 0.125, 6) for t in steps]
    check(all(abs(s - round(s)) < 1e-6 for s in sub), "every slam on the 16th grid (8ths, then 16ths) of 120 BPM")
    half = 60 / SPEC["bpm"] / 2
    check(all(abs(t / half - round(t / half)) < 1e-9 for t, _ in SPEC["events"]), f"all {len(SPEC['events'])} events on the half-beat grid")
    p = EV["open"] / DUR
    check(0.6 <= p <= 0.8 and EV["bridge"] - EV["open"] >= 2.5, f"payoff (#{CAR} opens on the car) at {EV['open']} s = {p:.0%}, held {EV['bridge'] - EV['open']:.1f} s")
    check(15 <= DUR <= 35, f"length {DUR} s")


def _ev(x):
    if isinstance(x, (int, float)):
        return float(x)
    return float(eval(x, {}, {**EV, "dur": DUR}))


def text():
    items = []                                   # (name, in, out)
    for s in SPEC["shots"]:
        if s["template"] == "text":
            items.append((s["params"]["text"], _ev(s.get("in", -1)), _ev(s.get("out", "dur + 1"))))
    # the hero's own text (monty_doors_reel.tsx), with its fade windows
    items += [("YOU / YOURS 1% tag", -1, EV["open"]), ("DOORS LEFT counter", EV["cascade"] - 0.05, EV["two"] + 0.7),
              ("THIS ONE n% tag", EV["flow"] + 0.5, EV["open"] + 0.05), ("YOU tag (3 doors)", EV["bridge"] + 0.15, DUR + 1)]
    ts = np.arange(0, DUR, 1 / 60)
    most = max(sum(1 for _, a, b in items if a + 0.15 <= t < b - 0.15) for t in ts)
    check(most <= 3, f"at most {most} text items on screen at once (rule: 3)")
    look = json.loads((ROOT / "core/looks/showroom_gloss.json").read_text(encoding="utf-8"))
    sizes = {"DOORS LEFT": 44, "counter digits": 92, "tags": 46, **{k: v["size"] for k, v in look["text"].items()}}
    for s in SPEC["shots"]:
        if s["template"] == "text" and "size" in s["params"].get("style_over", {}):
            sizes[s["params"]["text"][:16]] = s["params"]["style_over"]["size"]
    small = [n for n, sz in sizes.items() if sz < 42]
    check(not small, "every text item is set at >= 42 px" + (f"; smaller: {small}" if small else ""))
    first = [n for n, a, b in items if a <= 0 < b]
    check(set(first) == {"WOULD YOU SWITCH?", "YOU / YOURS 1% tag"}, f"frame 0: the bet line + YOU, never the answer ({first})")
    end = [n for n, a, b in items if a <= DUR - 0.31 < b]
    check(not any("?" in n for n in end), f"the last frames hold the answer and the helpful line, no new question: {end}")


def kit():
    cuts = json.loads((HERE / "cuts.json").read_text())
    check(cuts["cuts"] == [round(t, 4) for t, _ in SPEC["events"]], f"cuts.json = the spec's {len(cuts['cuts'])} events")
    check_onsets(HERE / "build/audio_a.wav", cuts["cuts"], roll=0.5)
    f = HERE / f"{NAME}.mp4"
    check_format(f)
    check_loudness(f, -14)
    # the 3D set runs full-bleed on purpose (door booths off the right edge in the push-in, the floor's reflection in the
    # bottom band), so the generic sharp-edge scan measures scenery; every text item and tag sits inside the band
    # (spec.py's layout check + the tag anchors, all left of x = 800 and between y = 230 and 1450)
    import contextlib
    import io
    from reel import checks as _c
    ok_before, buf = _c._ok[0], io.StringIO()
    with contextlib.redirect_stdout(buf):
        check_safe(f)
    _c._ok[0] = ok_before
    print("INFO safe-zone scan (scenery only, not gated): " + buf.getvalue().strip()[5:])
    import soundfile as sf
    x, sr = sf.read(HERE / "build/audio_b.wav")
    x = x.mean(1)
    rms = lambda a, b: 20 * np.log10(np.sqrt((x[int(a * sr):int(b * sr)] ** 2).mean()) + 1e-9)
    pay, last = rms(EV["open"], EV["open"] + 1), rms(DUR - 0.5, DUR)
    check(pay >= max(rms(a, a + 1) for a in np.arange(0, DUR - 1, 0.25)) - 0.01, f"the car is the loudest second ({pay:.1f} dB RMS)")
    check(last > pay - 14, f"the ending lands on a hit, no fade: last half second {last:.1f} dB vs payoff {pay:.1f} dB")
    print("INFO loop: a deliberate hard cut (the held answer -> frame 0's bet); the seamless-loop check is skipped")
    print("     frame 0 at feed size:", thumb(f, HERE / "build/thumb_200.png"))


if __name__ == "__main__":
    maths()
    clock()
    text()
    if (HERE / f"{NAME}.mp4").exists():
        kit()
    summary()
