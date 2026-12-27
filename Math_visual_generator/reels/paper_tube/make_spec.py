"""paper_tube reel (REELS_PLANS #68), Reel v4 rework: ONE sheet, F Transformation. Writes shots.json (events, hero, sound),
frame.json (header steps for the checks; the text itself is drawn on the paper by the hero: type.form "scene") and the hero's
baked data (three/src/shots/data/paper_tube_reel.json) from one timeline and the popcorn simulation (sim.py -> build/sim.npz), so
the popcorn, the level rings, the frozen moment and the pops can never drift apart. Run: python sim.py 336 8 --final, then
python make_spec.py

Story: the sheet (the question handwritten on it) rolls tall; popcorn pours in to the brim; the same sheet unrolls, time freezes
with the popcorn column mid-fall (bullet-time orbit), the sheet tumbles sideways and re-rolls wide round the frozen column; time
resumes, the column slumps into the wide tube and settles at 77 %; the answer is printed on the wide tube, on the off-beat.

Maths: a sheet rolled edge to edge into a tube of circumference c and height h holds V = c^2 h / 4 pi.
  US Letter 8.5 x 11 in: tall (c = 8.5, h = 11) 63.2 in^3; wide (c = 11, h = 8.5) 81.8 in^3; wide / tall = 11 / 8.5 = 1.294.
  So the tall tube's popcorn fills the wide one to 8.5 / 11 = 77.3 %. The levels drawn are measured on the simulated popcorn
  (sim.level: the mean height of the rough top), frame by frame, not set by hand."""
import base64
import json
import math
from pathlib import Path

import numpy as np

import sim

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
DATA = ROOT / "three/src/shots/data/paper_tube_reel.json"
FPS = 60
T0 = 2.0                                 # reel time of sim t = 0 (the pour starts)
EV = {"bet": 0.0, "roll": 1.0, "pour": T0, "full": 5.5, "unroll": T0 + sim.T_REL, "freeze": 6.25, "tumble": 7.0, "wrap": 8.25,
      "resume": 9.0, "payoff": 10.25, "rest": 12.5}
DUR = 15.5
FREEZE_IN, RESUME_IN = 0.18, 0.3         # s: sim time slows to a stop over 0.18 s after the release, and restarts over 0.3 s


def warp():
    """Sim time for every reel frame: real time until the release, then bullet-time (frozen while the sheet re-rolls), then real time."""
    out, s = [], -T0
    for f in range(int(round(DUR * FPS)) + 2):
        t = f / FPS
        out.append(round(s, 5))
        tm = t + 0.5 / FPS                                   # rate at the middle of the step
        if tm < EV["unroll"]:
            r = 1.0
        elif tm < EV["resume"]:
            x = min(1.0, (tm - EV["unroll"]) / FREEZE_IN)
            r = 1 - x * x * (3 - 2 * x)
        else:
            x = min(1.0, (tm - EV["resume"]) / RESUME_IN)
            r = x * x * (3 - 2 * x)
        s += r / FPS
    return out


def b64(a):
    return base64.b64encode(np.ascontiguousarray(a).tobytes()).decode("ascii")


def main():
    z = np.load(HERE / "build/sim.npz")
    rad, ts, fr, spin, N = z["rad"], z["ts"], z["frames"], z["spin"], int(z["N"])
    nf = len(fr)
    f_rel = int(round(sim.T_REL * FPS))
    f_full = int(round((sim.T_REL - 0.05) * FPS))
    lv_full = sim.level(fr[f_full], rad, sim.R_T)
    lv_wide = sim.level(fr[-1], rad, sim.R_W)
    pct = lv_wide / sim.H_W
    # the live level after the release (the ring follows the popcorn as it slumps and creeps), measured on every sim frame
    lv = [sim.level(fr[f], rad, sim.R_W) for f in range(f_rel, nf)]
    wp = warp()
    s_frozen = wp[int(round((EV["resume"] - 0.05) * FPS))] - sim.T_REL
    s_pay = wp[int(round(EV["payoff"] * FPS))]
    assert s_pay - sim.T_REL > 0.5, "the column must have slumped by the payoff"
    # settle: from this sim frame no more than 2 pieces move faster than 2 in/s (a slow creep goes on, as in real popcorn)
    sp = np.linalg.norm(np.diff(fr, axis=0), axis=2) * FPS
    still = (sp > 2.0).sum(1) < 3
    fs = nf - 2
    while fs > f_rel and still[fs - 1]:
        fs -= 1
    t_settle = next(f / FPS for f, s in enumerate(wp) if s >= fs / FPS)
    q = np.round(fr * 1000).astype(np.int16)                         # 0.001 in
    ang = np.round(spin / rad[None, :] * 60).astype(np.int32) % 32768  # tumble angle (rad * 60), wraps harmlessly
    data = {
        "fps": FPS, "t0": T0, "n": N, "nf": nf, "rad": [round(float(r), 4) for r in rad], "ts": [round(float(t), 4) for t in ts],
        "pos": b64(q), "spin": b64(ang.astype(np.int16)),
        "RT": sim.R_T, "RW": sim.R_W, "HT": sim.H_T, "HW": sim.H_W, "trel": sim.T_REL, "frel": f_rel,
        "yspawn": sim.Y_SPAWN, "vspawn": 30.0, "g": sim.G, "warp": wp, "lv": [round(x, 4) for x in lv],
        "level_full": round(lv_full, 4), "level_wide": round(lv_wide, 4), "pct": round(pct, 5), "settle": round(t_settle, 3),
        "frozen": round(s_frozen, 4),
    }
    DATA.parent.mkdir(parents=True, exist_ok=True)
    DATA.write_text(json.dumps(data, separators=(",", ":")), encoding="utf-8")

    # ------------------------------------------------------------ text: in the scene (Reel v4 section 7)
    # the question is handwritten on the sheet itself (the hero's Q_LINES), the answer is printed on the wide tube (A_LINES);
    # frame.json keeps the steps so the text test and verify.py read the same words; frame.tsx then draws only the N mark
    frame = {
        "header": [[0.0, "WHICH HOLDS MORE:\nTALL OR WIDE?"], [EV["payoff"], "WIDE HOLDS\n*29%* MORE!"]],
        "type": {"form": "scene", "font": "'Ink Free' (question, marker on the sheet) / 'Gill Sans Ultra Bold Condensed' (answer, red stamp)",
                 "color": "#1C2A5A", "accent": "#C4161C", "entrance": "stamp"},
        "mark": True,
    }

    # ------------------------------------------------------------ sound: popcorn pops as the percussion, ukulele + whistle
    land = []
    for i in range(N):
        y = fr[:, i, 1]
        hit = np.nonzero((y[1:] < sim.H_T + 0.5) & (y[:-1] >= sim.H_T + 0.5))[0]
        if len(hit):
            land.append(round(T0 + hit[0] / FPS, 3))
    land = sorted(land)[::3]
    G_ = [43, 50, 55, 59]           # G major, ukulele voicing (low G)
    bed = [
        # the groove runs until the sheet unrolls, stops dead for the frozen moment (only a held pad), and comes back on the resume
        {"sound": "pt_uke(hz([55, 59, 62, 67, 62, 59][i % 6]), 0.5, 1.2)", "every": ["0.0", "unroll", "0.25"],
         "gain": "0.13 if i % 2 == 0 else 0.08", "pan": "0.2 * ((i % 2) * 2 - 1)"},
        {"sound": "pluck(hz([43, 43, 38, 40][(i // 2) % 4]), 0.5, 0.7)", "every": ["0.0", "unroll", "1.0"], "gain": 0.2, "pan": -0.1},
        {"sound": "pt_whistle(hz([74, 76, 79, 81, 79, 76, 74, 71][i % 8]), 0.42)", "every": ["roll", "full", "0.5"],
         "gain": "0.05 + 0.04 * (i % 4 == 0)", "pan": 0.25},
        {"sound": "tick(300 + i, 0.8)", "every": ["0.0", "unroll", "0.5"], "gain": 0.06, "pan": 0.3},
        {"sound": "pad([43, 50, 55, 59, 62], freeze, resume, 1.2, 1400, 0.06)", "at": 0, "gain": 1.0},
        {"sound": "pt_uke(hz([55, 59, 62, 67][i % 4]), 0.5, 1.2)", "every": ["resume", "payoff - 0.1", "0.25"], "gain": 0.1},
        {"sound": "pad([43, 50, 55, 59, 62], payoff, LONG, LONG, 1800, 0.05)", "at": 0, "gain": 1.0},
        {"sounds": [["pt_uke(hz(55), 1.4, 1.3)", 0.3, -0.25], ["pt_uke(hz(59), 1.4, 1.3)", 0.26, -0.08], ["pt_uke(hz(62), 1.4, 1.3)", 0.24, 0.08],
                    ["pt_uke(hz(67), 1.6, 1.4)", 0.22, 0.25]], "every": ["payoff + 1.0", "LONG", "1.0"]},
        {"sound": "pt_whistle(hz([79, 83, 86][j % 3]), 0.9)", "each": [EV["payoff"] + 0.5, EV["payoff"] + 1.0, EV["payoff"] + 1.5], "at": "n", "gain": 0.09},
        {"sound": "pt_pop(400 + j, 0.8 + 0.4 * ((j * 7) % 5) / 4)", "each": land, "at": "n", "gain": 0.28, "pan": "0.3 * (((j * 3) % 5) / 2 - 1)"},
    ]
    cuts = {
        "bet": [["logo_sting()", 0.9], ["pt_rustle(0.35, 1)", 0.5]],
        "roll": [["pt_roll(1.0, 3)", 0.8], ["whoosh(0.6, 2, True)", 0.2]],
        "pour": [["riser(3.4, 6, 0.6)", 0.35], ["pour_hiss(3.0, 2, 0.6)", 0.15]],
        "full": [["held_breath(0.5, 4)", 0.25], ["tick(63, 1.5)", 0.3]],
        "unroll": [["pt_rustle(0.6, 7)", 0.7], ["tape_stop()", 0.45]],
        "freeze": [["cymbal_swell(2.6, 3)", 0.18], ["glass(11, 2600)", 0.12]],
        "tumble": [["whoosh(1.0, 8, True)", 0.3], ["pt_rustle(0.8, 8)", 0.45]],
        "wrap": [["pt_roll(0.75, 9)", 0.8], ["tile_tap(4, 0.9)", 0.25]],
        "resume": [["whoosh(0.5, 10, False)", 0.35], ["sub_drop(1.2)", 0.3]],
        "payoff": [["drop_hit()", 0.85], ["sub_drop(2.4)", 0.35], ["logo_chime()", 0.9], ["press_chunk(5, 1.0)", 0.5],
                   [f"organ({G_ + [62, 67]}, {DUR - EV['payoff'] + 1.0}, 0.06, 0.5)", 0.5]],
        "rest": [["glass(19, 3300)", 0.12]],
        "*": [["tick(65, 1.3)", 0.12]],
    }
    spec = {
        "name": "paper_tube_reel", "kind": "reel", "look": "lobby_popcorn",
        "about": ("'Which holds more: tall or wide?' One ruled US Letter sheet, the question handwritten on it, stands on a dark glossy "
                  "cinema-lobby counter, a popcorn machine glowing behind. It rolls into a tall tube; popcorn (a granular simulation, "
                  "sim.py) pours in to the brim. The same sheet unrolls: time freezes with the popcorn column mid-fall (bullet-time "
                  "orbit); the sheet tumbles sideways and re-rolls wide round the frozen column. Time resumes: the column slumps into "
                  "the wide tube and settles at 77% of its height; 'WIDE HOLDS 29% MORE!' is printed on the tube, on the off-beat "
                  "(c^2 h / 4 pi)."),
        "dur": DUR, "bpm": 120.0, "design": [1080, 1920], "bg": "#1A0708",
        "beat_source": "own 120 BPM grid (no trend sound); the payoff lands on the off-beat (x.25) by design (variety wildcard)",
        "events": [[t, k] for k, t in sorted(EV.items(), key=lambda kv: kv[1])],
        "payoff": "payoff", "ranges": {}, "vars": {}, "hero_props": {},
        "remotion_flags": {"concurrency": "2", "scale": "2", "gl": "angle"},
        "shots": [
            {"template": "hero:paper_tube_reel", "custom": "three/src/shots/paper_tube_reel.tsx",
             "note": "3D hero: one sheet rolls tall, popcorn pour (baked DEM), unroll, bullet-time, tumble, re-roll wide, slump, settle",
             "params": {}},
        ],
        "sound": {"tail": 0.7, "cuts": cuts, "bed": bed,
                  "master": {"a_reverb": [1.2, 0.12], "b_reverb": [1.6, 0.15], "a_drive": 1.08, "b_drive": 1.1}},
    }
    (HERE / "shots.json").write_text(json.dumps(spec, indent=1, ensure_ascii=False), encoding="utf-8")
    (HERE / "frame.json").write_text(json.dumps(frame, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"N {N}; tall level at full {lv_full:.3f} in (brim {sim.H_T}); wide level {lv_wide:.3f} in = {pct:.4f} "
          f"(ideal {8.5 / 11:.4f}); frozen {s_frozen * 1000:.0f} ms after the release; level at the payoff {lv[int(round((s_pay - sim.T_REL) * FPS))]:.3f}; "
          f"settled (<=2 pieces > 2 in/s) at reel {t_settle:.2f} s; data {DATA.stat().st_size / 1e3:.0f} kB")


if __name__ == "__main__":
    main()
