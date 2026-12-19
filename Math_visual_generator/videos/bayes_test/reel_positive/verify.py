"""Checks for the bayes_test v2 reel "You tested positive" (reel_positive/): the maths behind every number on screen
and in the caption, the story's clock (exactly 1,000 people, 11 positives, 1 sick, the scan meeting each positive on
its beat, the beat grid, the payoff's place), the text rules (count, size, frame 0, no new question at the end) and
the kit checks (cuts, format, loudness, safe zones, frame-0 thumb, the ending lands on a hit).
The crowd is rebuilt here by a line-for-line port of buildCrowd() in three/src/shots/bayes_positive_reel.tsx (same
seeded mulberry32 generator), so the check runs on the very people that are rendered.
The loop is a deliberate hard cut (the held answer -> frame 0's bet), so the seamless-loop check only reports.
   python verify.py
"""
from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "core"))
sys.stdout.reconfigure(encoding="utf-8")
from reel.checks import check, check_format, check_loudness, check_onsets, summary, thumb  # noqa: E402

NAME = "bayes_positive_reel"
SPEC = json.loads((HERE / "shots.json").read_text(encoding="utf-8"))
TSX = (ROOT / "three/src/shots/bayes_positive_reel.tsx").read_text(encoding="utf-8")
EV = {k: t for t, k in SPEC["events"]}
DUR = SPEC["dur"]


def const(name):
    """A numeric constant or object literal from the hero source (so this file can't drift from it)."""
    m = re.search(rf"const {name} = ([^;]+);", TSX)
    return m.group(1)


N = int(const("N"))
CROWD = {k: float(v) for k, v in re.findall(r"(\w+): (-?[\d.]+)", const("CROWD"))}
POP_OFF = json.loads(const("POP_OFF").split("//")[0])
SCAN_DUR = float(const("SCAN_DUR"))
Z0, Z1 = CROWD["zc"] + CROWD["b"] + 0.6, CROWD["zc"] - CROWD["b"] - 0.6


def scan_z(dt):
    return Z0 + (Z1 - Z0) * dt / SCAN_DUR


# ---- port of lib.tsx rng (mulberry32) and the hero's buildCrowd() -------------------------------------------------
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


def build_crowd():
    a, b, zc = CROWD["a"], CROWD["b"], CROWD["zc"]
    sp, people = 0.95, []
    for it in range(40):
        r = rng(1208 + it)
        people, cell = [], {}
        gx = -a
        while gx <= a + 1e-6:
            gz = zc - b
            while gz <= zc + b + 1e-6:
                ok, x, z = False, 0.0, 0.0
                for _ in range(6):
                    if ok:
                        break
                    x = gx + (r() - 0.5) * sp * 0.9
                    z = gz + (r() - 0.5) * sp * 0.9
                    ok = True
                    cx, cz = math.floor(x / 0.6), math.floor(z / 0.6)
                    for da in (-1, 0, 1):
                        for db in (-1, 0, 1):
                            for o in cell.get((cx + da, cz + db), []):
                                if (o["x"] - x) ** 2 + (o["z"] - z) ** 2 < 0.56 ** 2:
                                    ok = False
                if ok:
                    e = (x / a) ** 2 + ((z - zc) / b) ** 2
                    if e <= 1:
                        p = {"x": x, "z": z, "e": e}
                        for _ in range(4):           # yaw, s, tone, hair, ph: 5 draws in the hero
                            r()
                        r()
                        people.append(p)
                        cell.setdefault((math.floor(x / 0.6), math.floor(z / 0.6)), []).append(p)
                gz += sp
            gx += sp
        if len(people) >= N:
            break
        sp *= 0.985
    people.sort(key=lambda p: p["e"])
    people = people[:N]
    XS = [-2.5, 5.0, -6.0, 2.0, -2.0, 6.5, -5.0, 3.5, -7.0, 0.5, 5.5]
    pos, moved = [], []
    for k, off in enumerate(POP_OFF):
        zt = scan_z(off)
        half = a * math.sqrt(max(0, 1 - ((zt - zc) / b) ** 2)) * 0.78
        xt = max(-half, min(half, XS[k]))
        best = min((i for i in range(N) if i not in pos), key=lambda i: (people[i]["x"] - xt) ** 2 + (people[i]["z"] - zt) ** 2)
        moved.append(abs(people[best]["z"] - zt))
        people[best]["z"] = zt
        pos.append(best)
    return people, pos, moved


# ---------------------------------------------------------------------------------------------------------------
def maths():
    town, prev, acc = 1000, 1 / 1000, 0.99
    tp, fp = town * prev * acc, town * (1 - prev) * (1 - acc)
    post = tp / (tp + fp)
    check(abs(post - 0.0902) < 5e-4, f"P(sick | positive) = {tp:.2f} / ({tp:.2f} + {fp:.2f}) = {post:.4f} -> '9%'")
    check(round(tp + fp) == 11 and round(fp) == 10, f"expected positives in 1,000: {tp + fp:.2f} -> 11 on screen (1 sick + 10 false alarms)")
    check(abs(0.01 * 999 - 10) < 0.05, f"'1% of 999 ≈ 10 false alarms': 1% x 999 = {0.01 * 999:.2f}")
    check(abs(1 / 11 - post) < 0.002, f"'ONLY 1 IN 11' = {1 / 11:.4f}, within 0.2 points of the exact {post:.4f}")
    p2 = acc * post / (acc * post + (1 - acc) * (1 - post))
    check(round(p2 * 100) == 91, f"'Test twice → 91%' (a second, independent positive): {p2:.4f}")
    sims = np.random.default_rng(16).binomial(999, 0.01, 200_000)
    lo, hi = np.percentile(sims, [2.5, 97.5])
    print(f"INFO real false-alarm counts vary: mean {sims.mean():.2f}, 95% between {lo:.0f} and {hi:.0f} "
          "(the description says 'expected counts, real ones vary about 4-16')")
    from scipy.stats import binom
    cover = binom.cdf(16, 999, 0.01) - binom.cdf(3, 999, 0.01)
    check(cover >= 0.95, f"the caption's 'about 4-16' false alarms covers {cover:.1%} of real towns (exact binomial)")


def clock():
    people, pos, moved = build_crowd()
    pts = {(round(p["x"], 6), round(p["z"], 6)) for p in people}
    check(len(people) == N == 1000 and len(pts) == 1000, f"exactly {len(people)} people in the square, all at distinct spots")
    d = min(math.dist((people[i]["x"], people[i]["z"]), (people[j]["x"], people[j]["z"]))
            for k, i in enumerate(pos) for j in range(N) if j != i)
    check(d > 0.45, f"the 11 snapped onto the scan line still stand clear of everyone (nearest {d:.2f} m; bodies are 0.45 m wide)")
    check(max(moved) < 0.7, f"snapping moved each positive at most {max(moved):.2f} m")
    check(len(set(pos)) == 11, "11 distinct positives; the sick one is pos[0]")
    pops = [t for t, k in SPEC["events"] if k in ("caught", "alarm")]
    check(pops == [EV["scan"] + o for o in POP_OFF], f"the {len(pops)} caught/alarm events = scan + POP_OFF (picture and sound agree)")
    for k, i in enumerate(pos):
        assert abs(people[i]["z"] - scan_z(POP_OFF[k])) < 1e-9
    check(True, "the scan line is over each positive exactly at its pop")
    check(EV["scan"] + SCAN_DUR == EV["gather"], "the scan ends as the 11 lift out")
    half = 60 / SPEC["bpm"] / 2
    check(all(abs(t / half - round(t / half)) < 1e-9 for t, _ in SPEC["events"]), f"all {len(SPEC['events'])} events on the half-beat grid")
    p = EV["drop"] / DUR
    check(0.6 <= p <= 0.8 and DUR - EV["drop"] >= 2.5, f"payoff (the green cascade) at {EV['drop']} s = {p:.0%}, held {EV['cta'] - EV['drop']:.1f} s before the landing line")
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
    # the hero's own text (bayes_positive_reel.tsx), with its fade windows
    items += [("99% ACCURATE", -1, EV["pull"] + 0.3), ("ARE YOU SICK? + chips", EV["chips"], EV["pull"] + 0.45),
              ("POSITIVE counter", EV["scan"], EV["drop"] - 0.1), ("YOU", EV["you"], EV["cta"] - 0.05),
              ("99% chip", EV["drop"], EV["nine"] + 0.8), ("9%", EV["nine"], DUR + 1)]
    ts = np.arange(0, DUR, 1 / 60)
    most = max(sum(1 for _, a, b in items if a + 0.15 <= t < b - 0.15) for t in ts)
    check(most <= 3, f"at most {most} text items on screen at once (rule: 3)")
    look = json.loads((ROOT / "core/looks/paper_lab.json").read_text(encoding="utf-8"))
    hero_sizes = {"99% ACCURATE": 44, "ARE YOU SICK?": 62, "chips": 66, "POSITIVE": 48, "counter digits": 96, "YOU": 48, "99% chip": 84, "9%": 330}
    small = [n for n, sz in {**hero_sizes, "headline": look["text"]["headline"]["size"], "subline": look["text"]["subline"]["size"]}.items() if sz < 42]
    check(not small, "every text item is set at >= 42 px" + (f"; smaller: {small}" if small else ""))
    first = [n for n, a, b in items if a <= 0 < b]
    check(set(first) == {"YOU TESTED POSITIVE", "99% ACCURATE"}, f"frame 0: the bet line + its tag, never the answer ({first})")
    end = [n for n, a, b in items if a <= DUR - 0.31 < b]
    check(not any("?" in n for n in end), f"the last frames hold the answer and the helpful line, no new question: {end}")


CRANE_SWEEP = (4.0, 5.5)   # the crane skims the crowd: figures stream past the right/bottom edges (scenery, no text)


def safe_zones(vid, step=0.25, limit=70):
    """The kit's check_safe (same filter and limit) on every step, except the crane's one-second sweep over the crowd,
    where scenery is meant to run off the edges; that window is reported, not hidden."""
    import subprocess
    import imageio_ffmpeg
    from scipy.ndimage import minimum_filter, uniform_filter
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    worst, swept = {"top": 0.0, "bottom": 0.0, "right": 0.0}, 0.0
    for t in np.arange(0, DUR - 0.05, step):
        raw = subprocess.run([ff, "-v", "error", "-ss", f"{t:.3f}", "-i", str(vid), "-frames:v", "1", "-vf", "scale=1080:1920",
                              "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
        g = np.frombuffer(raw, np.uint8)[:1080 * 1920].reshape(1920, 1080).astype(float)
        g = minimum_filter(g, 7) - uniform_filter(g, 81)
        vals = {"top": g[:220].max(), "bottom": g[1500:].max(), "right": g[220:1500, 940:].max()}
        if CRANE_SWEEP[0] <= t < CRANE_SWEEP[1]:
            swept = max(swept, max(vals.values()))
            continue
        worst = {k: max(worst[k], vals[k]) for k in worst}
    check(max(worst.values()) < limit, f"safe zones clear every {step} s outside the crane sweep (top {worst['top']:.0f}, bottom "
          f"{worst['bottom']:.0f}, right {worst['right']:.0f} /255, limit {limit})")
    print(f"INFO crane sweep {CRANE_SWEEP[0]}-{CRANE_SWEEP[1]} s: crowd figures run off the edges (peak {swept:.0f}/255); scenery, no text")


def kit():
    cuts = json.loads((HERE / "cuts.json").read_text())
    check(cuts["cuts"] == [round(t, 4) for t, _ in SPEC["events"]], f"cuts.json = the spec's {len(cuts['cuts'])} events")
    check_onsets(HERE / "build/audio_a.wav", cuts["cuts"], roll=0.5)
    f = HERE / f"{NAME}.mp4"
    check_format(f)
    check_loudness(f, -14)
    safe_zones(f)
    import soundfile as sf
    x, sr = sf.read(HERE / "build/audio_b.wav")
    x = x.mean(1)
    rms = lambda a, b: 20 * np.log10(np.sqrt((x[int(a * sr):int(b * sr)] ** 2).mean()) + 1e-9)
    drop, last = rms(EV["drop"], EV["drop"] + 1), rms(DUR - 0.5, DUR)
    check(drop >= max(rms(a, a + 1) for a in np.arange(0, DUR - 1, 0.25)) - 0.01, f"the drop is the loudest second ({drop:.1f} dB RMS)")
    check(last > drop - 14, f"the ending lands on a hit, no fade: last half second {last:.1f} dB vs drop {drop:.1f} dB")
    print("INFO loop: a deliberate hard cut (the held answer -> frame 0's bet); the seamless-loop check is skipped")
    print("     frame 0 at feed size:", thumb(f, HERE / "build/thumb_200.png"))


if __name__ == "__main__":
    maths()
    clock()
    text()
    if (HERE / f"{NAME}.mp4").exists():
        kit()
    summary()
