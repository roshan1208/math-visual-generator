"""benford reel v2 (REELS_PLANS #22 v2, planned blind 2026-12-26): "Which digit starts most numbers?"
A daylit mint: real 2023 money numbers (World Bank WDI snapshot, data/wdi_2023_money.json) ride a conveyor of brass
plates into a coin press; the press punches out only the FIRST DIGIT as a coin, which rolls along a sorter rail and
drops into one of 9 deep glass tubes (6 coins per layer). 5 GDPs on the beat, then all 2,778 numbers in an accelerating
flood. Then "same money, in yen": the USA plate flips to its yen side, every coin is tossed up, flips, and rains into
its yen tube. Payoff: the staircase holds (1 wins in both currencies).

Writes, from one timeline (so coins, counter, header and sound can never drift apart):
  three/src/shots/data/benford_reel.json   per-coin baked motion inputs + geometry + plates
  shots.json, frame.json                   the spec and the signature frame
Run: python make_spec.py"""
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
SNAP = HERE / "data" / "wdi_2023_money.json"
DATA = ROOT / "three/src/shots/data/benford_reel.json"
FPS, DUR = 60, 26.0

# ---- geometry (world units: coin diameter = 1 = 26 mm, so g = 9.81 m/s^2 = 377 u/s^2) ----
G = 377.0
COIN_R, COIN_T, LAYER = 0.5, 0.12, 0.13
PER_LAYER = 6                              # 2 across (x) x 3 deep (z)
SLOT_DX, SLOT_DZ = 0.53, 1.06
PITCH = 2.62                               # tube spacing
TUBE_X = [(i - 4) * PITCH for i in range(9)]
FLOOR_Y = 0.08                             # tube floor (plinth top = 0)
TUBE_TOP = 18.2
X_PRESS, Y_PLATE = -6.0, 22.8            # press ram line / plate centre height
X_R0, Y_R0, X_R1, Y_R1 = -6.0, 20.4, 11.8, 18.7   # a roof: apex under the press, both sides slope down   # sorter rail (coin rolls on its edge, centre = rail + r)
RAIL_SIN = (Y_R0 - Y_R1) / math.hypot(X_R1 - X_R0, Y_R0 - Y_R1)
RAIL_COS = (X_R1 - X_R0) / math.hypot(X_R1 - X_R0, Y_R0 - Y_R1)
A_ROLL = (2 / 3) * G * RAIL_SIN            # a rolling disc on an incline
V0_ROLL = 3.0
APEX_MAX = 24.0

EV = {"bet": 0.0, "p1": 0.5, "p2": 1.0, "p3": 1.5, "p4": 2.0, "p5": 2.5, "flood": 3.0, "fair": 5.5,
      "full": 10.5, "yen": 11.0, "yenflip": 11.5, "ghost": 12.5, "toss": 13.0, "rain": 15.0,
      "landed": 17.0, "payoff": 18.0, "cta": 20.5, "drain": 22.0, "back": 23.5}
FLOOD_END = 8.5                            # last coin pressed
TOSS_LAUNCH = (13.0, 1.25)                 # launch window start, length (top coins first)
TOSS_LAND = (15.0, 1.7)                    # landing window start, length (bottom slots first)
V_DRAIN = 12.0
EXPLICIT = ["USA", "CHN", "DEU", "JPN", "IND"]


def lead(x):
    return int(f"{x:e}"[0])


def money(v, sign="$"):
    return f"{sign}{int(round(v)):,}"


def roll_time(x):
    s = abs(x - X_R0) / RAIL_COS
    return (-V0_ROLL + math.sqrt(V0_ROLL ** 2 + 2 * A_ROLL * s)) / A_ROLL


def rail_y(x):
    return Y_R0 + abs(x - X_R0) * (Y_R1 - Y_R0) / (X_R1 - X_R0)


def slot_y(s):
    return FLOOR_Y + (s // PER_LAYER) * LAYER + COIN_T / 2


def press_schedule(n_flood):
    """Flood press times: rate R0*e^(a*tau) capped at RMAX, a solved so n_flood coins fit in [flood, FLOOD_END]."""
    R0, RMAX, T = 2.5, 1100.0, FLOOD_END - EV["flood"]

    def count(a):
        tc = math.log(RMAX / R0) / a
        return (R0 / a) * (math.exp(a * min(tc, T)) - 1) + RMAX * max(0.0, T - tc)
    lo, hi = 0.05, 10.0
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if count(mid) < n_flood else (lo, mid)
    a = (lo + hi) / 2
    tc = math.log(RMAX / R0) / a
    n_c = (R0 / a) * (math.exp(a * tc) - 1)

    def t_of(k):                            # time of the k-th flood coin (k = 0.5, 1.5, ...)
        if k < n_c:
            return EV["flood"] + math.log(1 + a * k / R0) / a
        return EV["flood"] + tc + (k - n_c) / RMAX
    return [t_of(k + 0.5) for k in range(n_flood)], a, tc


def main():
    snap = json.loads(SNAP.read_text(encoding="utf-8"))
    rows, fx = snap["rows"], snap["jpy_per_usd"]
    gdp = {r["iso3"]: r for r in rows if r["indicator"] == "NY.GDP.MKTP.CD"}
    first = [gdp[c] for c in EXPLICIT]
    rest = [r for r in rows if not (r["indicator"] == "NY.GDP.MKTP.CD" and r["iso3"] in EXPLICIT)]
    rng = np.random.default_rng(22)
    rest = [rest[i] for i in rng.permutation(len(rest))]
    order = first + rest
    N = len(order)
    usd = [lead(r["usd"]) for r in order]
    jpy = [lead(r["usd"] * fx) for r in order]

    tflood, alpha, tcap = press_schedule(N - len(first))
    tp = [EV[f"p{i + 1}"] for i in range(len(first))] + tflood

    # ---- USD: press -> drop onto the rail -> roll to the tube's hole -> fall to the slot
    t_drop = math.sqrt(2 * (Y_PLATE - (Y_R0 + COIN_R)) / G)
    slot, land = [0] * N, [0.0] * N
    fill = [0] * 9
    for i in sorted(range(N), key=lambda i: tp[i]):
        k = usd[i] - 1
        s = fill[k]; fill[k] += 1
        slot[i] = s
        dy = rail_y(TUBE_X[k]) + COIN_R - slot_y(s)
        land[i] = tp[i] + t_drop + roll_time(TUBE_X[k]) + math.sqrt(2 * dy / G)
    n_usd = fill[:]

    # ---- toss: launch top-down from each USD tube, land bottom-up in the yen tube
    tl = [0.0] * N
    for i in range(N):
        k = usd[i] - 1
        frac = (n_usd[k] - 1 - slot[i]) / max(1, n_usd[k] - 1)
        tl[i] = TOSS_LAUNCH[0] + TOSS_LAUNCH[1] * frac + 0.04 * k + 0.03 * rng.random()
    n_jpy = [0] * 9
    yslot, ty = [0] * N, [0.0] * N
    for e in range(9):
        inc = sorted([i for i in range(N) if jpy[i] - 1 == e], key=lambda i: tl[i])
        n_jpy[e] = len(inc)
        for r_, i in enumerate(inc):
            yslot[i] = r_
            ty[i] = TOSS_LAND[0] + TOSS_LAND[1] * (r_ / max(1, len(inc) - 1)) ** 0.9 + 0.03 * e
    gacc, spin, axis, apex = [0.0] * N, [0] * N, [0.0] * N, [0.0] * N
    for i in range(N):
        y0, y1 = slot_y(slot[i]), slot_y(yslot[i])
        ya = min(APEX_MAX, max(y0, y1) + 2.5 + 3.5 * rng.random())
        T = ty[i] - tl[i]
        assert T > 0.6, (i, T)
        gacc[i] = 2 * (math.sqrt(ya - y0) + math.sqrt(ya - y1)) ** 2 / T ** 2
        apex[i] = ya
        spin[i] = int(2 + rng.integers(0, 3))           # 2m+1 half turns: lands on its yen face
        axis[i] = float(rng.random() * math.pi)

    land = [round(x, 4) for x in land]; ty = [round(x, 4) for x in ty]   # exactly what the hero draws
    # ---- counter: share of coins in the tubes that start with 1
    keys = []
    landed = sorted(range(N), key=lambda i: land[i])

    def share_at(t, dig, times):
        n = sum(1 for i in range(N) if times[i] <= t)
        return n, (100 * sum(1 for i in range(N) if times[i] <= t and dig[i] == 1) / n if n else 0.0)
    for i in landed[:len(first)]:
        n, sh = share_at(land[i] + 1e-6, usd, land)
        keys.append([round(land[i], 3), f"{sh:.0f}%"])
    t = math.ceil(land[landed[len(first)]] * 15) / 15
    t_last = land[landed[-1]]
    while t < t_last:
        n, sh = share_at(round(t, 3) + 0.001, usd, land)
        keys.append([round(t, 3), f"{sh:.1f}%"])
        t += 1 / 15
    n_all = N
    sh_usd = 100 * usd.count(1) / N
    keys.append([round(t_last + 1e-3, 3), f"{sh_usd:.1f}%"])
    # during the toss the tubes empty and refill: the counter holds the dollar value, then pops to the yen share once every coin has landed
    sh_jpy = 100 * jpy.count(1) / N
    keys.append([round(max(ty) + 1e-3, 3), f"{sh_jpy:.1f}%"])

    # fair share line height (coins per tube if all 9 digits were equal), sampled per frame
    nf = int(round(DUR * FPS)) + 1
    land_sorted = np.sort(np.array(land))
    fair = [round(float(np.searchsorted(land_sorted, f / FPS, side="right")) / 9, 2) for f in range(nf)]

    # ---- plates (real numbers): the 5 explicit GDPs, the USA yen side, and a pool for the flood
    names = {"USA": "USA", "CHN": "CHINA", "DEU": "GERMANY", "JPN": "JAPAN", "IND": "INDIA"}
    plates = [{"text": money(r["usd"]), "tag": f"{names[r['iso3']]} · GDP", "t": tp[i]} for i, r in enumerate(first)]
    yen_side = {"text": money(first[0]["usd"] * fx, "¥"), "tag": "USA · GDP IN YEN"}
    pool = [money(r["usd"]) for r in rest[:24]]

    data = {
        "fps": FPS, "dur": DUR, "N": N,
        "geo": {"G": G, "COIN_R": COIN_R, "COIN_T": COIN_T, "LAYER": LAYER, "PER_LAYER": PER_LAYER, "SLOT_DX": SLOT_DX,
                "SLOT_DZ": SLOT_DZ, "PITCH": PITCH, "TUBE_X": TUBE_X, "FLOOR_Y": FLOOR_Y, "TUBE_TOP": TUBE_TOP,
                "X_PRESS": X_PRESS, "Y_PLATE": Y_PLATE, "X_R0": X_R0, "Y_R0": Y_R0, "X_R1": X_R1, "Y_R1": Y_R1,
                "A_ROLL": A_ROLL, "V0_ROLL": V0_ROLL, "RAIL_COS": RAIL_COS, "V_DRAIN": V_DRAIN, "T_DROP": t_drop},
        "ev": EV, "flood_end": FLOOD_END, "flood": {"alpha": alpha, "tcap": tcap},
        # per coin: usd digit, yen digit, press t, usd slot, usd land t, launch t, yen land t, yen slot, g, spin, axis
        "coins": [[usd[i], jpy[i], round(tp[i], 4), slot[i], round(land[i], 4), round(tl[i], 4), round(ty[i], 4),
                   yslot[i], round(gacc[i], 3), spin[i], round(axis[i], 3)] for i in range(N)],
        "n_usd": n_usd, "n_jpy": n_jpy, "fair": fair,
        "plates": plates, "yen_side": yen_side, "pool": pool,
    }
    DATA.parent.mkdir(parents=True, exist_ok=True)
    DATA.write_text(json.dumps(data, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")

    # ------------------------------------------------------------ signature frame
    Q = "WHICH DIGIT STARTS\nMOST NUMBERS?"
    frame = {
        "header": [[0.0, Q], [EV["payoff"], "*1* STARTS\nMOST NUMBERS!"], [EV["back"], Q]],
        "counter": {"label": "STARTS WITH 1", "in": keys[0][0] - 0.05, "out": EV["drain"], "keys": keys},
        "type": {"font": "Bahnschrift, 'DIN Alternate', 'Segoe UI', sans-serif", "weight": 700,
                 "color": "#F7F1E3", "accent": "#FFC93C", "spacing": 0.5, "plate": "rgba(18,50,40,0.66)",
                 "entrance": "stamp"},
        "mark": True,
    }

    # ------------------------------------------------------------ sound: mint funk (E minor -> E major at the payoff)
    clink_midi = [76, 79, 81, 83, 86, 88, 91, 93, 95]     # one pitch per tube (E minor pentatonic, rising)
    ex = [(land[i], usd[i] - 1) for i in range(len(first))]
    bassline = [40, 40, 43, 40, 45, 43, 38, 40]
    bed = [
        # slap bass on 8ths (E minor riff), turning to an E major arpeggio at the payoff
        {"sound": f"slap(hz({bassline}[i % 8] - 12), 0.32)", "every": ["0.0", "payoff - 0.01", "0.5"], "gain": 0.34, "pan": -0.05,
         "avoid_cuts": 0.02},
        {"sound": f"slap(hz({bassline}[(i + 3) % 8] - 12), 0.22, 1.4)", "every": ["flood + 0.25", "payoff - 0.01", "0.5"], "gain": 0.2, "pan": 0.05},
        {"sound": "slap(hz([28, 32, 35, 40][i % 4]), 0.4)", "every": ["payoff", "back - 0.01", "0.5"], "gain": 0.32},
        {"sound": f"slap(hz({bassline}[i % 8] - 12), 0.32)", "every": ["back", "DUR - 0.01", "0.5"], "gain": 0.34, "pan": -0.05},
        # claps on 2 and 4, hats on 16ths from the flood
        {"sound": "clap(i)", "every": ["flood + 0.5", "DUR - 0.01", "1.0"], "gain": 0.22, "pan": 0.1},
        {"sound": "tick(500 + i, 1.3)", "every": ["flood", "DUR - 0.01", "0.125"], "gain": "0.035 if i % 2 else 0.06", "pan": 0.35},
        {"sound": "tick(300 + i, 1.0)", "every": ["0.0", "flood - 0.01", "0.25"], "gain": 0.05, "pan": 0.3},
        {"sound": "pad([40, 47, 52, 55, 59], 0.0, payoff, payoff + 0.6, 1100, 0.03)", "at": 0, "gain": 1.0},
        {"sound": "pad([40, 47, 52, 56, 59, 64], payoff, back, back + 0.6, 2000, 0.05)", "at": 0, "gain": 1.0},
        {"sound": "pad([40, 47, 52, 55, 59], back, LONG, LONG, 1100, 0.03)", "at": 0, "gain": 1.0},
        {"sound": "bell(hz([76, 80, 83, 88, 83, 80][i % 6]), 1.8)", "every": ["payoff + 0.5", "drain", "0.25"],
         "gain": "0.13 + 0.03 * (i % 2)", "pan": "0.3 * ((i % 2) * 2 - 1)"},
        # the flood: coins pouring into the tubes, a rising plucked run, the press hammering faster
        {"add": "coin_shower(flood + 0.4, full, LONG, lambda u: 6 + 700 * u ** 2.2, 3, 0.9)"},
        {"sound": "pluck(hz(64 + [0, 3, 5, 7, 10][i % 5] + 12 * (i // 10)), 0.2, 1.3)", "every": ["flood", "full - 0.4", "0.125"],
         "gain": "0.04 + 0.08 * ((h - flood) / (full - flood))", "pan": "0.25 * ((i % 2) * 2 - 1)"},
        {"sound": "press_chunk(40 + i, 0.55)", "every": ["flood", "flood + 2.0", "0.25"], "gain": 0.22},
        {"sound": "press_chunk(60 + i, 0.4)", "every": ["flood + 2.0", "flood + 3.5", "0.125"], "gain": 0.14},
        # the toss and the rain
        {"add": "coin_shower(toss, toss + 1.4, LONG, lambda u: 120 + 900 * (1 - u), 5, 0.7, 1.15)"},
        {"add": "coin_shower(rain, landed, LONG, lambda u: 500 + 500 * (1 - u), 6, 1.0)"},
        {"add": "coin_shower(payoff, payoff + 1.6, LONG, lambda u: 260 * (1 - u) ** 1.5 + 5, 7, 0.8, 1.2)"},
        {"add": "coin_shower(drain, drain + 1.6, LONG, lambda u: 400 * (1 - u) + 20, 8, 0.7, 0.85)"},
    ]
    for n, (tt, k) in enumerate(ex):
        bed.append({"sound": f"coin_clink({100 + n}, hz({clink_midi[k]}), 1.0)", "at": round(tt, 3), "gain": 0.4,
                    "pan": round(-0.6 + 1.2 * k / 8, 2)})
    cuts = {
        "bet": [["logo_sting()", 0.9], ["kick(1, 0.8)", 0.35], ["whoosh(0.5, 2, False)", 0.25]],
        **{f"p{i + 1}": [["press_chunk(%d)" % (10 + i), 0.75], ["kick(%d, 0.7)" % (20 + i), 0.3]] for i in range(5)},
        "flood": [["whoosh(1.0, 3, True)", 0.4], ["riser(5.4, 11, 0.8)", 0.4], ["tick(62, 1.5)", 0.2]],
        "fair": [["glass_tone(hz(83), 1.4, 0.02)", 0.16], ["tick(63, 1.5)", 0.2]],
        "full": [["drop_hit()", 0.45], ["bell(hz(88), 2.0)", 0.3], ["sub_drop(1.4)", 0.25], ["tick(64, 1.5)", 0.2]],
        "yen": [["whoosh(0.8, 4, False)", 0.35], ["kick(30, 0.5)", 0.25], ["tick(65, 1.5)", 0.2]],
        "yenflip": [["whoosh(0.5, 5, True)", 0.3], ["coin_clink(7, hz(83), 1.0)", 0.5], ["bell(hz(83), 1.8)", 0.25]],
        "ghost": [["glass_tone(hz(88), 1.6, 0.03)", 0.18], ["lift_whine(0.6, 160, 420)", 0.2], ["tick(66, 1.5)", 0.2]],
        "toss": [["drop_hit()", 0.55], ["whoosh(1.4, 6, True)", 0.5], ["riser(2.0, 12, 0.9)", 0.45], ["held_breath(1.6, 4)", 0.2]],
        "rain": [["kick(31, 0.8)", 0.4], ["tick(67, 1.5)", 0.2]],
        "landed": [["coin_clink(9, hz(88), 1.0)", 0.4], ["tick(68, 1.5)", 0.25]],
        "payoff": [["drop_hit()", 0.85], ["sub_drop(2.6)", 0.4], ["logo_chime()", 0.9],
                   [f"brass([40, 52, 56, 59, 64], {DUR - EV['payoff'] - 3.5}, 0.03, 1.1)", 0.5], ["tick(71, 1.5)", 0.3]],
        "cta": [["glass(19, 3300)", 0.14], ["tick(75, 1.3)", 0.2]],
        "drain": [["whoosh(1.2, 9, False)", 0.4], ["press_chunk(90, 0.6)", 0.3], ["tick(76, 1.3)", 0.2]],
        "back": [["lift_whine(1.8, 420, 150)", 0.18], ["riser(2.5, 13, 0.8)", 0.35], ["whoosh(1.2, 10, True)", 0.25], ["tick(77, 1.3)", 0.15]],
        "*": [["tick(65, 1.3)", 0.15]],
    }
    spec = {
        "name": "benford_reel", "kind": "reel", "look": "mint_floor",
        "about": ("'Which digit starts most numbers?' A daylit mint: 2,778 real 2023 money numbers (World Bank) ride brass "
                  "plates into a coin press that punches out only the first digit as a coin; coins roll along a sorter rail "
                  "into 9 deep glass tubes. 5 GDPs on the beat, then the flood; a rising fair-share line; tube 1 towers "
                  "(28.4%), tube 9 is lowest (4.0%). Then 'same money, in yen': the USA plate flips to its yen side, every "
                  "coin is tossed, flips, and rains into its yen tube: 29.1% start with 1. Seamless loop via the drain."),
        "dur": DUR, "bpm": 120.0, "design": [1080, 1920], "bg": "#E6E1D8",
        "beat_source": "own 120 BPM grid (no trend sound)",
        "events": [[t, k] for k, t in sorted(EV.items(), key=lambda kv: kv[1])],
        "payoff": "payoff", "ranges": {}, "vars": {}, "hero_props": {},
        "remotion_flags": {"concurrency": "2", "scale": "2", "gl": "angle"},
        "shots": [
            {"template": "hero:benford_reel", "custom": "three/src/shots/benford_reel.tsx",
             "note": "3D hero: mint floor, plate conveyor, coin press, sorter rail, 9 deep glass tubes, 2,778 instanced coins, toss, drain",
             "params": {}},
            {"template": "text", "params": {"style": "cta", "x": 50, "y": 600, "w": 870, "text": "Why it happens → full video"},
             "in": "cta", "out": "drain", "fade": 0.3},
        ],
        "sound": {"tail": 0.7, "cuts": cuts, "bed": bed,
                  "master": {"a_reverb": [1.0, 0.1], "b_reverb": [1.5, 0.13], "a_drive": 1.08, "b_drive": 1.12}},
    }
    (HERE / "shots.json").write_text(json.dumps(spec, indent=1, ensure_ascii=False), encoding="utf-8")
    (HERE / "frame.json").write_text(json.dumps(frame, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"N={N}  usd {n_usd}  jpy {n_jpy}")
    print(f"1s: usd {sh_usd:.2f}%  jpy {sh_jpy:.2f}%  | flood alpha {alpha:.3f} cap at {EV['flood'] + tcap:.2f}s")
    print(f"last USD landing {t_last:.2f}s  toss T {min(ty[i] - tl[i] for i in range(N)):.2f}..{max(ty[i] - tl[i] for i in range(N)):.2f}s"
          f"  g {min(gacc):.1f}..{max(gacc):.1f}")
    print(f"tube 1 top: usd {slot_y(n_usd[0] - 1):.2f}  jpy {slot_y(n_jpy[0] - 1):.2f}  (tube top {TUBE_TOP})")
    print(f"data {DATA.stat().st_size / 1e3:.0f} kB; {len(keys)} counter keys")


if __name__ == "__main__":
    main()
