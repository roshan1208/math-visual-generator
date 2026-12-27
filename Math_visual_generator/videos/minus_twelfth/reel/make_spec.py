"""minus_twelfth reel (REELS_PLANS #61): "New cup order: same level?" Writes shots.json (events, hero, sound),
frame.json (header, counter, chips) and the hero's baked data (three/src/shots/data/minus_twelfth_reel.json) from one
timeline, so the cups, the levels, the counter and the glugs can never drift apart. Run: python make_spec.py

Maths: cups 1, 1/2, 1/3, ... ; odd denominators are FULL cups (pour in), even ones EMPTY cups (draw out at the spigot).
  L  in turn            1 - 1/2 + 1/3 - 1/4 ...          -> ln 2      = 0.693
  R  full, empty, empty 1 - 1/2 - 1/4 + 1/3 - 1/6 - 1/8 -> ln 2 / 2  = 0.347
  G1, G2 greedy: pour while the level is at or under the line, else draw (Riemann 1854) -> the line.
Every drawn level is the true running total (explicit cups) or the mean of the true running totals inside that frame
(fast-forward: thousands of cups per frame); verify.py re-checks both against this data."""
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
DATA = ROOT / "three/src/shots/data/minus_twelfth_reel.json"
FPS, DUR = 60, 19.5
CAP = 1.15                     # a jar holds 1.15 cups (cup 1 fills it to 87%)
N = 1_000_000                  # cups per jar in the fast-forward
TARGETS = {"G1": 0.14, "G2": 0.92}
D1, D2 = 0.30, 0.18            # stream length of one explicit transfer (phase 1, phase 2)

EV = {"bet": 0.0, "tags": 0.5, "go": 1.25, "ff": 5.25, "lock": 8.0, "half": 8.5, "ghost": 8.75,
      "bet2": 10.5, "rings": 11.5, "shuf2": 11.75, "go2": 12.5, "ff2": 14.5, "payoff": 16.0, "cta": 18.5}
FF1_END, FF2_END = 8.0, 15.75
G_OFF = {"G1": 0.0, "G2": 0.125}


# ---------------------------------------------------------------- the four queues (denominators in pour order)
def plain(n):
    return np.arange(1, n + 1, dtype=np.int64)


def one_two(n):
    out, j = [], 1
    while len(out) < n:
        out += [2 * j - 1, 4 * j - 2, 4 * j]
        j += 1
    return np.array(out[:n], dtype=np.int64)


def greedy(target, n):
    out, s, o, e = np.empty(n, dtype=np.int64), 0.0, 1, 2
    for i in range(n):
        if s <= target:
            out[i] = o; s += 1.0 / o; o += 2
        else:
            out[i] = e; s -= 1.0 / e; e += 2
    return out


def partial(den):
    sg = np.where(den % 2 == 1, 1.0, -1.0)
    return np.concatenate([[0.0], np.cumsum(sg / den)])          # S[k] = level after cup k


# ---------------------------------------------------------------- when each cup is poured
def ff_curve(k0, rate, t0, t1, kend):
    """ln k = ln k0 + r0 tau + c tau^3: continuous with the explicit rate at t0, reaching kend at t1."""
    r0 = rate / k0
    c = (math.log(kend / k0) - r0 * (t1 - t0)) / (t1 - t0) ** 3
    return lambda t: k0 * math.exp(r0 * (t - t0) + c * (t - t0) ** 3)


def schedule(first_k, n_exp, t_first, step, t_ff, t_ff_end):
    """Explicit cups first_k .. first_k + n_exp - 1 on the grid, then a fast-forward to cup N."""
    exp = {first_k + i: t_first + step * i for i in range(n_exp)}
    k0 = first_k + n_exp
    return exp, ff_curve(k0, 1.0 / step, t_ff, t_ff_end, N), k0, t_ff, t_ff_end


def level_at(t, S, den, sched, D, k_before):
    """The level a frame shows: explicit cups stream over D s; in the fast-forward, the mean running total in the frame."""
    exp, kf, k0, t0, t1 = sched
    if t < t0:
        lv = S[k_before]
        for k, tk in exp.items():
            if t >= tk + D:
                lv = S[k]
            elif t >= tk:
                e = (t - tk) / D
                e = e * e * (3 - 2 * e)
                lv = S[k - 1] + (S[k] - S[k - 1]) * e
        return lv, (max([k for k, tk in exp.items() if tk <= t], default=k_before) if exp else k_before)
    if t >= t1:
        return S[N], N
    a = max(k0 - 1, int(kf(max(t0, t - 0.5 / FPS))))
    b = min(N, max(a + 1, int(math.ceil(kf(min(t1, t + 0.5 / FPS))))))
    return float(S[a:b + 1].mean()), kf(t)


def main():
    den = {"L": plain(N + 200), "R": one_two(N + 200),
           "G1": greedy(TARGETS["G1"], N + 200), "G2": greedy(TARGETS["G2"], N + 200)}
    S = {j: partial(d) for j, d in den.items()}
    sch = {
        "L": schedule(2, 8, EV["go"], 0.5, EV["ff"], FF1_END),
        "R": schedule(2, 8, EV["go"], 0.5, EV["ff"], FF1_END),
    }
    for g in ("G1", "G2"):
        o = G_OFF[g]
        sch[g] = schedule(1, 8, EV["go2"] + o, 0.25, EV["ff2"] + o, FF2_END + o)
    D = {"L": D1, "R": D1, "G1": D2, "G2": D2}
    kb = {"L": 1, "R": 1, "G1": 0, "G2": 0}                      # cup 1 is already in L and R at frame 0

    nf = int(round(DUR * FPS)) + 1
    level = {j: [] for j in den}
    head = {j: [] for j in den}
    for f in range(nf):
        t = f / FPS
        for j in den:
            lv, h = level_at(t, S[j], den[j], sch[j], D[j], kb[j])
            level[j].append(round(float(lv), 5))
            head[j].append(round(float(h), 3))

    # lock: the first frame after which a greedy jar stays within 0.4% of a jar of its line
    lock = {}
    for g, tg in TARGETS.items():
        ok = [abs(x - tg) < 0.004 * CAP for x in level[g]]
        f = nf - 1
        while f > 0 and ok[f - 1]:
            f -= 1
        lock[g] = round(f / FPS, 3)

    # per-cup transfer times (explicit cups: the hero animates each one)
    cups = {j: [{"k": k, "d": int(den[j][k - 1]), "t": round(tk, 4)} for k, tk in sch[j][0].items()] for j in den}
    # the fast-forward: the hero needs the queue's denominators around the head; L and R are analytic in TS,
    # the greedy queues are stored up to cup 400 plus a window per fast-forward frame
    W = 40
    gwin = {}
    for g in ("G1", "G2"):
        rows = {}
        for f in range(nf):
            h = head[g][f]
            if h > 300 and h < N:
                k = int(math.ceil(h))
                rows[str(f)] = [int(x) for x in den[g][k - 1:k - 1 + W]]
        gwin[g] = rows
    data = {
        "fps": FPS, "dur": DUR, "cap": CAP, "N": N, "targets": TARGETS, "lock": lock,
        "D": D, "ff": {j: [sch[j][3], sch[j][4]] for j in den},
        "level": level, "head": head, "cups": cups,
        "gden": {g: [int(x) for x in den[g][:400]] for g in ("G1", "G2")}, "gwin": gwin,
        "limits": {j: round(float(S[j][N]), 6) for j in den},
    }
    DATA.parent.mkdir(parents=True, exist_ok=True)
    DATA.write_text(json.dumps(data, separators=(",", ":")), encoding="utf-8")

    # ------------------------------------------------------------ signature frame
    def fmt(n):
        return f"{int(n):,}"
    keys = [[0.0, "1"]]
    for c in cups["L"]:
        keys.append([round(c["t"] + D1, 3), fmt(c["k"])])
    kf = sch["L"][1]
    t = EV["ff"] + 1 / 15
    while t < FF1_END - 1e-6:
        keys.append([round(t, 3), fmt(min(N, kf(t)))])
        t += 1 / 15
    keys.append([FF1_END, "1,000,000+"])
    keys.append([EV["bet2"], "0"])
    for c in cups["G1"]:
        keys.append([round(c["t"] + D2, 3), fmt(c["k"])])
    kf = sch["G1"][1]
    t = EV["ff2"] + 1 / 15
    while t < FF2_END - 1e-6:
        keys.append([round(t, 3), fmt(min(N, kf(t)))])
        t += 1 / 15
    keys.append([FF2_END, "1,000,000+"])
    frame = {
        "header": [[0.0, "NEW CUP ORDER:\nSAME LEVEL?"], [EV["half"], "NO! *HALF*\nTHE LEVEL"],
                   [EV["bet2"], "SHUFFLE AGAIN:\nANY LEVEL?"], [EV["payoff"], "YES! *ANY* LEVEL\nYOU WANT"]],
        "counter": {"label": "CUPS", "in": -1, "out": EV["payoff"] + 0.3, "keys": keys},
        "chips": [
            {"items": ["SAME", "DIFFERENT"], "in": 0.25, "out": EV["bet2"], "hide": [[1.75, EV["half"] - 0.25]], "win": 1, "win_at": EV["half"]},
            {"items": ["YES", "NO"], "in": EV["bet2"] + 0.25, "out": DUR + 1, "hide": [[EV["shuf2"] + 0.25, EV["payoff"] - 0.25]],
             "win": 0, "win_at": EV["payoff"]},
        ],
        "type": {"font": "'Rockwell Extra Bold', Rockwell, Georgia, serif", "weight": 800, "color": "#FFFFFF", "accent": "#3FE0C5",
                 "spacing": 0, "plate": "rgba(46,28,16,0.52)", "entrance": "wipe"},
        "mark": True,
    }

    # ------------------------------------------------------------ sound: café bossa, a glug per pour, a drip per draw
    # explicit cups: pour (odd d) = glug, draw (even d) = drip; pitch rises as the cups shrink
    pours1 = [c["t"] for c in cups["L"] if c["d"] % 2 == 1]
    draws1 = [c["t"] for c in cups["L"] if c["d"] % 2 == 0]
    pours1r = [c["t"] for c in cups["R"] if c["d"] % 2 == 1]
    draws1r = [c["t"] for c in cups["R"] if c["d"] % 2 == 0]
    g_ex = sorted(c["t"] for g in ("G1", "G2") for c in cups[g])
    locks = sorted(lock.values())
    chord_a_min = [45, 52, 57, 60, 64]
    chord_a_maj = [45, 52, 57, 61, 64, 69]
    bed = [
        # nylon-guitar bossa comping: bass on 1 and the "and" of 2, chord stabs syncopated
        {"sound": "pluck(hz([33, 40, 33, 40, 31, 38, 33, 40][i % 8]), 0.6, 0.6)",
         "every": ["0.0", "LONG", "1.0"], "gain": 0.2, "pan": -0.1, "avoid_cuts": 0.03},
        {"sound": "pluck(hz([57, 60, 64][i % 3] + (1 if (h >= half and i % 3 == 1) else 0)), 0.32, 1.1)",
         "every": ["0.75", "LONG", "1.5"], "gain": 0.11, "pan": 0.2},
        {"sound": "pluck(hz([60, 64, 69][i % 3] + (1 if (h >= half and i % 3 == 0) else 0)), 0.3, 1.0)",
         "every": ["1.25", "LONG", "2.0"], "gain": 0.09, "pan": -0.25},
        {"sound": "tick(300 + i, 0.6)", "every": ["0.0", "LONG", "0.25"], "gain": "0.05 if i % 2 else 0.08", "pan": 0.3},
        {"sound": "pad([45, 52, 57, 60], 0.0, half, half + 0.6, 900, 0.025)", "at": 0, "gain": 1.0},
        {"sound": "pad([45, 52, 57, 61, 64], half, LONG, LONG, 1300, 0.03)", "at": 0, "gain": 1.0},
        {"sound": "pad([57, 61, 64, 69, 73], payoff, LONG, LONG, 2200, 0.06)", "at": 0, "gain": 1.0},
        {"sound": "bell(hz([69, 73, 76, 81, 76, 73][i % 6]), 1.8)", "every": ["payoff + 0.5", "LONG", "0.25"], "gain": "0.16 + 0.04 * (i % 2)", "pan": "0.3 * ((i % 2) * 2 - 1)"},
        {"sounds": [["pluck(hz(57), 1.2, 1.2)", 0.3, -0.2], ["pluck(hz(61), 1.2, 1.2)", 0.26, 0.0], ["pluck(hz(64), 1.2, 1.2)", 0.24, 0.2], ["pluck(hz(69), 1.2, 1.3)", 0.22, 0.3]],
         "every": ["payoff + 1.0", "LONG", "1.0"]},
        # fast-forward: a plucked run that climbs, faster and faster (16ths)
        {"sound": "pluck(hz(57 + [0, 2, 4, 7, 9][i % 5] + 12 * (i // 5)), 0.22, 1.3)", "every": ["ff", "lock - 0.1", "0.125"],
         "gain": "0.05 + 0.1 * ((h - ff) / (lock - ff))", "pan": "0.25 * ((i % 2) * 2 - 1)"},
        {"sound": "pluck(hz(61 + [0, 3, 7, 8, 12][i % 5] + 12 * (i // 10)), 0.2, 1.3)", "every": ["ff2", "payoff - 0.6", "0.125"],
         "gain": "0.05 + 0.1 * ((h - ff2) / (payoff - 0.6 - ff2))", "pan": "0.25 * ((i % 2) * 2 - 1)"},
        {"add": "0.35 * patter(ff, lock, LONG, lambda u: 4 + 40 * u * u, 7, 0.6, 1.5)"},
        {"add": "0.35 * patter(ff2, ff2 + 1.5, LONG, lambda u: 8 + 40 * u, 8, 0.6, 1.7)"},
    ]
    for n, tt in enumerate(pours1):
        bed.append({"sound": f"glug({20 + n}, {round(150 * 1.12 ** n, 1)})", "at": round(tt, 3), "gain": 0.5, "pan": -0.3})
    for n, tt in enumerate(draws1):
        bed.append({"sound": f"drip({40 + n}, {round(900 * 1.1 ** n, 1)})", "at": round(tt + 0.05, 3), "gain": 0.4, "pan": -0.3})
    for n, tt in enumerate(pours1r):
        bed.append({"sound": f"glug({60 + n}, {round(160 * 1.12 ** n, 1)})", "at": round(tt + 0.02, 3), "gain": 0.45, "pan": 0.3})
    for n, tt in enumerate(draws1r):
        bed.append({"sound": f"drip({80 + n}, {round(960 * 1.1 ** n, 1)})", "at": round(tt + 0.07, 3), "gain": 0.36, "pan": 0.3})
    bed.append({"sound": "drip(100 + j, 1200 * 1.06 ** j)", "each": [round(x, 3) for x in g_ex], "at": "n", "gain": 0.3,
                "pan": "0.4 * ((j % 2) * 2 - 1)"})
    bed.append({"sound": "bell(hz([76, 81, 85, 88][j % 4]), 2.2)", "each": [round(x, 3) for x in locks], "at": "n", "gain": 0.28})
    cuts = {
        "bet": [["logo_sting()", 0.9], ["kick(1, 0.9)", 0.4], ["tick(60, 1.5)", 0.25]] +
               [[f"tile_tap({k}, {1.0 + 0.15 * k})", 0.18, 0.4] for k in range(1)],
        "tags": [["tick(64, 1.5)", 0.25]],
        "go": [["tick(61, 1.4)", 0.2]],
        "ff": [["whoosh(1.2, 3, True)", 0.45], ["riser(2.8, 11, 0.8)", 0.5], ["tick(62, 1.5)", 0.25]],
        "lock": [["held_breath(0.5, 4)", 0.25], ["tick(63, 1.5)", 0.3]],
        "half": [["drop_hit()", 0.6], ["bell(hz(81), 2.0)", 0.35], ["sub_drop(1.8)", 0.3], ["bell(hz(69), 2.4)", 0.3], ["tick(70, 1.5)", 0.3]],
        "ghost": [["glass_tone(hz(81), 1.6, 0.05)", 0.2], ["tick(72, 1.6)", 0.6]],
        "bet2": [["whoosh(1.4, 14, False)", 0.4], ["kick(68, 0.6)", 0.3], ["tick(67, 1.5)", 0.25]],
        "rings": [["glass_tone(hz(88), 1.2, 0.02)", 0.18], ["glass_tone(hz(93), 1.2, 0.02)", 0.14], ["tick(73, 1.5)", 0.3]],
        "shuf2": [["tick(69, 1.5)", 0.2]],
        "ff2": [["whoosh(1.0, 5, True)", 0.4], ["riser(1.9, 12, 0.9)", 0.55], ["tick(74, 1.5)", 0.3]],
        "payoff": [["drop_hit()", 0.85], ["sub_drop(2.6)", 0.4], ["logo_chime()", 0.9],
                   [f"organ({chord_a_maj}, {DUR - EV['payoff'] + 1.0}, 0.06, 0.5)", 0.55], ["tick(71, 1.5)", 0.3]],
        "cta": [["glass(19, 3300)", 0.14], ["tick(75, 1.3)", 0.25]],
        "*": [["tick(65, 1.3)", 0.15]],
    }
    spec = {
        "name": "minus_twelfth_reel", "kind": "reel", "look": "juice_bar",
        "about": ("'New cup order: same level?' Two glass juice dispensers on a sunlit café counter, each fed by an endless queue of "
                  "ever-smaller cups (1, 1/2, 1/3 ...): full cups pour in at the top, empty cups draw out at the spigot. The right "
                  "queue hops into a new order (full, empty, empty). 8 cups on the beat, a fast-forward to a million: the left jar "
                  "settles at ln 2, the right at exactly half. Then a pull-back: two more jars with target lines; their queues "
                  "reshuffle and the same cups land on any line (Riemann 1854). Hard cut to frame 0."),
        "dur": DUR, "bpm": 120.0, "design": [1080, 1920], "bg": "#EFE6D6",
        "beat_source": "own 120 BPM grid (no trend sound)",
        "events": [[t, k] for k, t in sorted(EV.items(), key=lambda kv: kv[1])],
        "payoff": "payoff", "ranges": {}, "vars": {}, "hero_props": {},
        "remotion_flags": {"concurrency": "2", "scale": "2", "gl": "angle"},
        "shots": [
            {"template": "hero:minus_twelfth_reel", "custom": "three/src/shots/minus_twelfth_reel.tsx",
             "note": "3D hero: café counter, juice dispensers, endless cup queues, shuffles, fast-forward, half-level ghost, target-line row",
             "params": {}},
            {"template": "text", "params": {"style": "cta", "x": 50, "y": 1415, "w": 870, "text": "Why it works → full video"},
             "in": "cta", "out": "dur + 1", "fade": 0.3},
        ],
        "sound": {"tail": 0.7, "cuts": cuts, "bed": bed,
                  "master": {"a_reverb": [1.2, 0.12], "b_reverb": [1.8, 0.16], "a_drive": 1.08, "b_drive": 1.12}},
    }
    (HERE / "shots.json").write_text(json.dumps(spec, indent=1, ensure_ascii=False), encoding="utf-8")
    (HERE / "frame.json").write_text(json.dumps(frame, indent=1, ensure_ascii=False), encoding="utf-8")
    print("limits", data["limits"], "locks", lock)
    print("max level", {j: max(level[j]) for j in level}, "min level (after first cup)", {j: min(level[j][1:]) for j in level})
    print(f"data {DATA.stat().st_size / 1e3:.0f} kB; {len(keys)} counter keys")


if __name__ == "__main__":
    main()
