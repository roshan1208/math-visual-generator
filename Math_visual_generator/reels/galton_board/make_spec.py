"""galton_board reel (REELS_PLANS #66, mixed ten, standalone, 2026-12-27; Reel v4 rework): "3,000 random balls: what shape?"
A tall walnut-and-glass probability machine in a dim science-museum gallery: 3,000 chrome ball bearings (8 mm) sit in
a glass hopper behind a brass gate above 12 rows of brass pegs and 13 empty bins.
Reel v4 (structure A, engraved plaque, colour drains to mono): three lead balls drop one at a time, each leaving a strobe
trail of its zig-zag (the picture says "random"); the gate opens and the flood fills the pegs (chain reaction); the
colour drains as the pile builds; the formula curve locks onto the pile and the colour floods back (the payoff).

Honest physics (the plan's Watch list):
  * every ball's side at every peg is a seeded coin toss (numpy default_rng(66), p = 0.5); nothing is hand-placed;
  * between pegs a ball flies a ballistic arc under real gravity (g = 9.81 m/s^2 at the 8 mm scale) from a small
    inelastic rebound; after the last row it drops into its bin and settles on the pile in arrival order;
  * the bin counts are whatever those paths make; the bell curve drawn over the pile is the formula 3000 * C(12, k) / 2^12,
    the binomial coefficient written with the gamma function so it runs smoothly between bins), scaled by the same
    packing rule as the pile,
    never fitted to it. verify.py recomputes both.
Writes, from one timeline (balls, counter, header and sound can't drift apart):
  three/src/shots/data/galton_board_reel.json   per-ball baked motion + geometry + the formula curve
  shots.json, frame.json                        the spec and the signature frame
Run: python make_spec.py"""
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
DATA = ROOT / "three/src/shots/data/galton_board_reel.json"
FPS, DUR = 60, 19.0
N, ROWS, SEED = 3000, 12, 66

# ---- geometry (world units: one ball diameter = 1 = 8 mm, so g = 9.81 m/s^2 = 1226 u/s^2) ----
BALL_MM = 8.0
G = 9810.0 / BALL_MM
BR = 0.5                                   # ball radius
P = 7.4                                    # peg pitch = bin pitch (59 mm)
RS = P * math.sqrt(3) / 2                  # row spacing (equilateral lattice)
PEG_R = 0.55                               # brass peg radius (4.4 mm pins)
RC = PEG_R + BR                            # ball centre distance from a peg it touches
WALL = 0.3                                 # brass bin dividers
H_BIN = 52.0                               # divider height (bin floor y = 0)
Y_ROW_LAST = H_BIN + 10.0
Y_TOP = H_BIN + 1.0                        # where a ball crosses into its bin's mouth
V_NOZ = 25.0                               # exit speed from the funnel nozzle
LH = math.sqrt(3) / 2                      # hex layer height
LANES = 2                                  # the channel between back panel and glass is two balls deep
EVEN = 7 * LANES                           # balls in an even layer: 7 across (x = -3..3) x 2 deep
PAIR = 13 * LANES                          # balls per two layers: 7 + 6 (x = -2.5..2.5) across, x 2 deep, in a 7.1-wide bin


def y_row(r):
    return Y_ROW_LAST + (ROWS - 1 - r) * RS


Y_NOZ = y_row(0) + 8.0
# the hopper: a glass V-funnel (walls 30 deg from horizontal) on the throat above the spout, two balls deep like the board
Y_PANEL = Y_NOZ + 1.6                      # bottom of the throat (the brass gate)
HOP_THROAT = 1.3                           # half width of the throat
HOP_RUN = 1 / math.tan(math.radians(30))   # the wall moves out 1.73 per unit of height

EV = {"bet": 0.0, "second": 0.5, "third": 1.0, "gate": 3.0, "wave": 4.5, "bins": 6.0, "mid": 7.5, "last": 10.0,
      "settle": 11.5, "curve": 12.0, "payoff": 13.0, "hold": 15.0, "pull": 16.0, "rest": 18.0}
LEAD_AT = [EV["bet"], EV["second"], EV["third"]]       # each lead ball strikes the top peg on these beats
T_PRE, R0, RMAX, POUR_END = EV["gate"], 60.0, 450.0, 10.0   # the flood: R0 * e^(a tau) capped at RMAX, last ball at POUR_END


def release_times(n):
    T = POUR_END - T_PRE

    def count(a):
        tc = math.log(RMAX / R0) / a
        return (R0 / a) * (math.exp(a * min(tc, T)) - 1) + RMAX * max(0.0, T - tc)
    lo, hi = 0.05, 10.0
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if count(mid) < n else (lo, mid)
    a = (lo + hi) / 2
    tc = math.log(RMAX / R0) / a
    n_c = (R0 / a) * (math.exp(a * tc) - 1)

    def t_of(j):
        if j < n_c:
            return T_PRE + math.log(1 + a * j / R0) / a
        return T_PRE + tc + (j - n_c) / RMAX
    return np.array([t_of(j + 0.5) for j in range(n)]), a, T_PRE + tc


def hopper_slots():
    """The 3,000 resting places in the hopper: hex rows, two balls deep, inside the 30-degree V, filled bottom-up."""
    LH_ = math.sqrt(3) / 2
    out = []
    j = 0
    while len(out) < N + 400:
        y = Y_PANEL + 0.5 + j * LH_
        hw = min(HOP_THROAT + (y - Y_PANEL) * HOP_RUN, (ROWS + 1) * P / 2) - 0.62     # the V, then the board's side walls
        x0 = 0.5 * (j % 2)
        m = int(hw) + 2
        row = [x0 + i for i in range(-m, m + 1) if abs(x0 + i) <= hw]
        for x in sorted(row, key=abs):
            for z in (-0.5, 0.5):
                out.append((x, y, z))
        j += 1
    return out[:N]


def hop_time(u, dy):
    """Flight time of an arc that leaves with vertical speed u (up) and ends dy lower-or-higher (dy < 0 = lower)."""
    return (u + math.sqrt(u * u - 2 * G * dy)) / G


def slot_xy(s, perm):
    """Slot s of a bin -> (x offset, y, z lane): pairs of hex layers, two balls deep."""
    q = perm[s % PAIR]
    even = q < EVEN
    j = q if even else q - EVEN
    layer = 2 * (s // PAIR) + (0 if even else 1)
    x = (j // LANES - 3) * 1.0 if even else (j // LANES - 2.5) * 1.0
    z = (j % LANES - (LANES - 1) / 2) * 1.0
    return x, BR + layer * LH, z


def expected(u):
    """3000 * C(12, u) / 2^12 with the binomial coefficient written with the gamma function (exact at every bin centre,
    smooth in between): the drawn curve."""
    return N * math.exp(math.lgamma(ROWS + 1) - math.lgamma(u + 1) - math.lgamma(ROWS - u + 1)) / 2 ** ROWS


def surface(c):
    """Height of a pile of c balls in one bin (top of the top ball, averaged over the 7/6 layers): the one packing rule
    used for the pile and for the formula curve."""
    return (1 - LH) + c * LH / (PAIR / 2)


def main():
    rng = np.random.default_rng(SEED)
    bits = rng.integers(0, 2, size=(N, ROWS))                  # 1 = right, p = 0.5 at every peg
    k = bits.sum(1)
    theta = (2 * bits - 1) * rng.uniform(0.0, 0.3, size=(N, ROWS))   # strikes the crown a little on the side it then takes
    bounce = rng.uniform(0.06, 0.32, size=(N, ROWS))           # inelastic rebound, fraction of sqrt(2 g RS)
    jx_noz = rng.uniform(-0.35, 0.35, N)                       # the nozzle is two balls wide
    jx_bin = rng.uniform(-1.2, 1.2, N)                         # where in the bin mouth it enters
    perms = [rng.permutation(PAIR) for _ in range(ROWS + 1)]   # fill order inside each pair of layers, per bin
    perms = [np.concatenate([p[p < EVEN], p[p >= EVEN]]) for p in perms]   # the 7-layer always before the 6-layer above it
    zf = rng.uniform(-0.5, 0.5, N)                             # depth in the channel while bouncing (eases to its slot lane in the bin)
    # release order: three lead balls one at a time (the first three in seeded order that land >= 2 bins apart, so their
    # strobe trails can be told apart), then the flood when the gate opens, in index order
    leads = []
    for i in range(N):
        if all(abs(int(k[i]) - int(k[j])) >= 2 for j in leads):
            leads.append(i)
        if len(leads) == 3:
            break
    rest = [i for i in range(N) if i not in leads]
    tf, alpha, t_cap = release_times(len(rest))
    t0 = np.zeros(N)
    t0[rest] = tf

    th = np.round(theta * 100).astype(int)                     # baked in centiradians: the hero uses these exact values
    thr = th / 100.0
    UB = math.sqrt(2 * G * RS)
    C = np.zeros((N, ROWS + 1))                                # contact times rel. to release: pegs 0..11, bin mouth 12
    vyB = np.zeros(N)
    for i in range(N):
        px = 0.0
        cx = [0.0] * ROWS
        cy = [0.0] * ROWS
        for r in range(ROWS):
            cx[r] = px + RC * math.sin(thr[i, r])
            cy[r] = y_row(r) + RC * math.cos(thr[i, r])
            px += (2 * bits[i, r] - 1) * P / 2
        d0 = Y_NOZ - cy[0]
        t = (-V_NOZ + math.sqrt(V_NOZ ** 2 + 2 * G * d0)) / G
        C[i, 0] = t
        for r in range(ROWS - 1):
            u = round(bounce[i, r], 3) * UB
            t += hop_time(u, cy[r + 1] - cy[r])
            C[i, r + 1] = t
        u = round(bounce[i, ROWS - 1], 3) * UB
        T = hop_time(u, Y_TOP - cy[ROWS - 1])
        t += T
        C[i, ROWS] = t
        vyB[i] = u - G * T
    C = np.round(C, 4)
    for i, at in zip(leads, LEAD_AT):
        t0[i] = at - C[i, 0]                                    # leaves the spout just before its beat, strikes the top peg on it
    t0 = np.round(t0, 4)

    # ---- the hopper: ball i rests in a slot until it is released; the first released leave from the top centre (the
    # surface sinks into a crater over the throat, as a draining funnel does)
    hs = hopper_slots()
    key = [y - 0.6 * abs(x) + 0.01 * rng_h for (x, y, _), rng_h in zip(hs, np.random.default_rng(6).uniform(0, 1, N))]
    by_key = sorted(range(N), key=lambda s_: -key[s_])
    order = np.argsort(t0, kind="stable")
    hop = [None] * N
    for r_, i in enumerate(order):
        hop[int(i)] = hs[by_key[r_]]

    # ---- bins: arrival order at the mouth -> slot; fall to the slot -> landing time
    arrive = t0 + C[:, ROWS]
    slot = np.zeros(N, int)
    land = np.zeros(N)
    counts = np.bincount(k, minlength=ROWS + 1)
    for b in range(ROWS + 1):
        idx = np.where(k == b)[0]
        idx = idx[np.argsort(arrive[idx], kind="stable")]
        for s, i in enumerate(idx):
            slot[i] = s
            _, ys, _ = slot_xy(s, perms[b])
            dlt = Y_TOP - ys
            land[i] = arrive[i] + (vyB[i] + math.sqrt(vyB[i] ** 2 + 2 * G * dlt)) / G
    land = np.round(land, 4)
    t_first, t_last = float(land.min()), float(land.max())

    # ---- the formula: binomial expectation per bin, and its normal approximation as the drawn curve
    expect = [N * math.comb(ROWS, b) / 2 ** ROWS for b in range(ROWS + 1)]
    curve = []
    for j in range(161):
        u = -0.5 + (ROWS + 1) * j / 160                          # bin coordinate across the whole board
        curve.append([round((u - ROWS / 2) * P, 3), round(surface(expected(u)), 3)])

    # ---- counter wheel: balls landed, sampled every 1/15 s from frame 0, then 3,000
    keys = []
    ls = np.sort(land)
    t = 0.0
    while t < t_last:
        keys.append([round(t, 3), f"{int(np.searchsorted(ls, round(t, 3), side='right')):,}"])
        t += 1 / 15
    keys.append([round(t_last + 1e-3, 3), f"{N:,}"])

    data = {
        "fps": FPS, "dur": DUR, "N": N, "rows": ROWS, "seed": SEED,
        "geo": {"G": G, "BR": BR, "P": P, "RS": RS, "PEG_R": PEG_R, "RC": RC, "WALL": WALL, "H_BIN": H_BIN,
                "Y_ROW_LAST": Y_ROW_LAST, "LANES": LANES, "EVEN": EVEN, "Y_TOP": Y_TOP, "Y_NOZ": Y_NOZ, "V_NOZ": V_NOZ, "LH": LH, "PAIR": PAIR},
        "ev": EV, "pour": {"t_pre": T_PRE, "r0": R0, "rmax": RMAX, "end": POUR_END, "alpha": alpha, "t_cap": t_cap},
        "leads": leads, "hop_geo": {"Y_PANEL": Y_PANEL, "THROAT": HOP_THROAT, "RUN": HOP_RUN},
        "hopper": [[round(x, 2), round(y, 3), z] for x, y, z in hop],
        "perms": [p.tolist() for p in perms],
        # per ball: release t, bin, path bits (bit r = side at row r, 1 = right), slot, nozzle dx, mouth dx,
        #           contact times C0..C12 (rel. to release), landing t (abs), strike angles at rows 0..11 (centiradians)
        "balls": [[float(t0[i]), int(k[i]), int(sum(int(bits[i, r]) << r for r in range(ROWS))), int(slot[i]),
                   round(float(jx_noz[i]), 2), round(float(jx_bin[i]), 2), *[float(x) for x in C[i]], float(land[i]),
                   *[int(x) for x in th[i]], round(float(zf[i]), 2)] for i in range(N)],
        "counts": counts.tolist(), "expect": [round(e, 3) for e in expect], "curve": curve,
    }
    data["frame"] = None                                       # filled below: the plaque draws the same steps as frame.json
    DATA.parent.mkdir(parents=True, exist_ok=True)
    DATA.write_text(json.dumps(data, separators=(",", ":")), encoding="utf-8")

    # ------------------------------------------------------------ text: engraved on a brass plaque (Reel v4 §7, form "scene")
    # The hero draws the header and the counter wheel from these same steps (copied into the data file); frame.tsx draws
    # only the N mark. No chips: the open "WHAT SHAPE?" is the guess, and the picture asks it (Reel v4 §1).
    Q = "3,000 RANDOM BALLS:\nWHAT SHAPE?"
    A = "RANDOM BALLS MAKE\nA *BELL CURVE!*"
    frame = {
        "header": [[0.0, Q], [EV["payoff"], A]],
        "counter": {"label": "BALLS LANDED", "in": -1, "keys": keys},
        "type": {"form": "scene", "font": "'Bodoni MT Condensed', 'Bodoni MT', serif", "weight": 700,
                 "color": "#1C1209", "accent": "#2F8FE0", "spacing": 1.0, "plate": "brass plaque (engraved, black fill)",
                 "entrance": "flip"},
        "mark": True,
    }
    data["frame"] = frame
    DATA.write_text(json.dumps(data, separators=(",", ":")), encoding="utf-8")

    # ------------------------------------------------------------ sound: museum rain (C# minor -> C# major at the payoff)
    # C# Kurd hand-pan: C#3 | G#3 A3 B3 C#4 D#4 E4 F#4 G#4
    pan_notes = [49, 56, 57, 59, 61, 63, 64, 66, 68]
    bed = [
        {"add": "gb_rain('three/src/shots/data/galton_board_reel.json', LONG)"},
        # three lone balls: only the hand-pan pulse and their own pings; the flood brings the vibes and the ticks
        {"sound": f"gb_handpan(hz({pan_notes}[[0, 4, 6, 5, 2, 4, 7, 3][i % 8]]), 2.2)", "every": ["gate", "payoff - 0.01", "0.5"],
         "gain": "0.16 if i % 4 == 0 else 0.1", "pan": "0.35 * ((i % 2) * 2 - 1)", "avoid_cuts": 0.02},
        {"sound": f"gb_handpan(hz({pan_notes}[0] - 12), 3.0, 0.6)", "every": ["0.0", "payoff - 0.01", "2.0"], "gain": 0.2},
        {"sound": "gb_vibes([61, 64, 68, 71][i % 4], 1.6)", "every": ["gate", "settle", "1.0"], "gain": 0.07, "pan": -0.2},
        # the colour drains with the pad's brightness (cutoff falls); the major pad at the lock is the colour coming back
        {"sound": "pad([37, 44, 49, 52, 56], 0.0, curve, curve + 0.6, 700, 0.025)", "at": 0, "gain": 1.0},
        {"sound": "pad([37, 44, 49, 53, 56, 61], payoff, LONG, LONG, 1800, 0.04)", "at": 0, "gain": 1.0},
        {"sound": f"gb_handpan(hz([61, 65, 68, 73, 68, 65][i % 6]), 2.6)", "every": ["payoff + 0.5", "pull", "0.25"],
         "gain": "0.12 + 0.03 * (i % 2)", "pan": "0.3 * ((i % 2) * 2 - 1)"},
        {"sound": f"gb_handpan(hz([49, 56, 61, 65][i % 4]), 3.0)", "every": ["pull", "rest", "0.5"], "gain": 0.11,
         "pan": "0.3 * ((i % 2) * 2 - 1)"},
        {"sound": "tick(300 + i, 1.0)", "every": ["gate", "settle", "0.25"], "gain": 0.04, "pan": 0.3},
    ]
    cuts = {
        "bet": [["logo_sting()", 0.9], ["kick(1, 0.7)", 0.3], ["whoosh(0.5, 2, False)", 0.2]],
        "second": [["glass(5, 3600)", 0.18], ["tick(61, 1.5)", 0.2]],
        "third": [["glass(6, 3900)", 0.2], ["tick(62, 1.5)", 0.2]],
        "gate": [["gb_gate(3)", 0.6], ["kick(3, 0.8)", 0.35], ["whoosh(1.0, 3, True)", 0.35], ["riser(8.5, 11, 0.7)", 0.3]],
        "wave": [["whoosh(0.8, 4, False)", 0.25], ["tick(63, 1.3)", 0.15]],
        "bins": [["glass_tone(hz(68), 1.4, 0.02)", 0.12], ["tick(64, 1.3)", 0.15]],
        "mid": [["glass_tone(hz(73), 1.4, 0.02)", 0.14], ["tick(64, 1.3)", 0.15]],
        "last": [["gb_ping(9, hz(85), 1.0)", 0.3], ["tick(65, 1.3)", 0.15]],
        "settle": [["held_breath(1.4, 4)", 0.2], ["tick(66, 1.3)", 0.12]],
        "curve": [["riser(1.0, 12, 0.9)", 0.35], ["lift_whine(1.0, 220, 660)", 0.12]],
        "payoff": [["drop_hit()", 0.8], ["sub_drop(2.6)", 0.35], ["logo_chime()", 0.9],
                   [f"gb_vibes_chord([49, 56, 61, 65, 68, 73], {DUR - EV['payoff'] + 0.7})", 0.6], ["tick(71, 1.5)", 0.3]],
        "hold": [["glass(19, 3300)", 0.12], ["tick(75, 1.3)", 0.15]],
        "pull": [["whoosh(1.6, 9, False)", 0.22], ["tick(76, 1.3)", 0.12]],
        "rest": [["glass_tone(hz(85), 2.0, 0.02)", 0.14], [f"gb_handpan(hz(37), 3.0, 0.6)", 0.3]],
        "*": [["tick(65, 1.3)", 0.15]],
    }
    spec = {
        "name": "galton_board_reel", "kind": "reel", "look": "museum_board",
        "about": ("'3,000 random balls: what shape?' (Reel v4: A bet -> build -> payoff, engraved plaque, colour drains to "
                  "mono.) A tall walnut-and-glass probability machine in a dim science-museum gallery; 3,000 chrome ball "
                  "bearings (8 mm) wait in a glass hopper. Three lead balls drop one at a time, each leaving a strobe "
                  "trail of its zig-zag through 12 rows of brass pegs (each peg a seeded coin, p = 0.5, real ballistic "
                  "arcs) into three different bins. The gate opens and the flood fills the board; the colour drains as "
                  "the pile builds. The formula curve (3000 C(12,k)/2^12) traces over the pile and locks: the colour "
                  "floods back from the curve, the plaque flips to the answer. Resolution: a slow pull-back to the whole "
                  "machine on a held chord; hard cut back to the full hopper."),
        "dur": DUR, "bpm": 120.0, "design": [1080, 1920], "bg": "#1E140D",
        "beat_source": "own 120 BPM grid (no trend sound)",
        "events": [[t, k_] for k_, t in sorted(EV.items(), key=lambda kv: kv[1])],
        "payoff": "payoff", "ranges": {}, "vars": {}, "hero_props": {},
        "remotion_flags": {"concurrency": "2", "scale": "2", "gl": "angle"},
        "safe_scenery": [[220, 1500]],
        # top band: only the N mark and the hopper / pegs behind the plaque; bottom band: the empty bin bottoms and the
        # walnut base while the camera travels (scenery; hero and text checked by eye on the peek)
        "safe_floor": [[0.0, DUR]],
        "shots": [
            {"template": "hero:galton_board_reel", "custom": "three/src/shots/galton_board_reel.tsx",
             "note": "3D hero: museum gallery, walnut-and-glass board, glass hopper + brass gate, 12 rows of brass pegs, 13 bins, 3,000 instanced chrome balls, strobe trails, formula curve, engraved brass plaque with a counter wheel, mono drain + colour flood",
             "params": {}},
        ],
        "sound": {"tail": 0.7, "cuts": cuts, "bed": bed,
                  "master": {"a_reverb": [1.2, 0.1], "b_reverb": [1.8, 0.14], "a_drive": 1.08, "b_drive": 1.1}},
    }
    (HERE / "shots.json").write_text(json.dumps(spec, indent=1, ensure_ascii=False), encoding="utf-8")
    (HERE / "frame.json").write_text(json.dumps(frame, indent=1, ensure_ascii=False), encoding="utf-8")

    mid5 = sum(counts[4:9]) / N
    print(f"counts {counts.tolist()}")
    print(f"expect {[round(e, 1) for e in expect]}")
    print(f"middle 5 bins: sim {100 * mid5:.1f}%  formula {100 * sum(expect[4:9]) / N:.1f}%")
    print(f"release a={alpha:.3f} cap at {t_cap:.2f}s; in flight at t=0: {int(((t0 <= 0) & (land > 0)).sum())}; "
          f"first landing {t_first:.2f}s, last {t_last:.2f}s")
    print(f"transit {float((land - t0).min()):.2f}..{float((land - t0).max()):.2f}s; tallest pile top "
          f"{max(slot_xy(c - 1, perms[b])[1] + BR for b, c in enumerate(counts) if c):.1f} (dividers {H_BIN})")
    print(f"data {DATA.stat().st_size / 1e3:.0f} kB; {len(keys)} counter keys")


if __name__ == "__main__":
    main()
