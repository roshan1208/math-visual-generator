"""point_nine reel v2: writes shots.json (events, hero, sound) and frame.json (header, counter, chips) from one timeline,
so the cascades, the counter's nines and the plate clinks can never drift apart. Run: python make_spec.py"""
import json
from pathlib import Path

HERE = Path(__file__).parent
DUR = 18.5
EV = {"bet": 0.0, "tag": 0.5, "dive": 1.0, "c2": 2.0, "c3": 3.25, "c4": 4.5, "c5": 5.75, "c6": 7.0, "c7": 8.25, "c8": 9.5,
      "c9": 10.0, "c10": 10.75, "atom": 11.0, "back": 12.5, "payoff": 14.5, "full": 16.5}
STAG, FRENZY, N_FRENZY = 0.055, 0.125, 24          # same as the hero (three/src/shots/point_nine_reel.tsx)


def cascade(L):
    return EV[f"c{L}"] if L <= 10 else EV["back"] + FRENZY * (L - 11)


def nines(n):
    return "0." + "9" * n


# ---- counter: one more nine when each cascade has landed; the frenzy streams them, then "0.999…" (forever)
keys = [[0.0, "0.9"]]
for L in range(2, 11):
    keys.append([round(cascade(L) + 8 * STAG + 0.06, 3), nines(L)])
for L in range(11, 14):
    keys.append([round(cascade(L) + 0.1, 3), nines(L)])
keys.append([round(cascade(14) + 0.1, 3), nines(12) + "…"])
keys.append([round(EV["back"] + 1.55, 3), "0.999…"])
frame = {
    "header": [[0.0, "IS 0.999…\nLESS THAN 1?"], [EV["payoff"], "NO! 0.999…\nIS *1*"]],
    "counter": {"label": "FILLED", "in": -1, "out": EV["payoff"] + 0.3, "keys": keys},
    "chips": {"items": ["YES", "NO"], "in": 0.25, "hide": [[1.35, EV["payoff"] - 0.2]], "win": 1, "win_at": EV["payoff"]},
    "mark": True,
}

# ---- sound: a heist bed (pizzicato cello + vault-dial ticks in D minor), gold clinks that rise in pitch as the plates
# shrink, a riser for the pull-back, the vault door and a brass D major on the payoff
bed = [
    {"sound": "pluck(hz([38, 45, 50, 45, 41, 45, 50, 53][i % 8] + (0 if b < c6 else 2 if b < c9 else 4)), 0.42, 0.7)",
     "every": ["0.0", "back", "0.25"], "gain": "0.16 if i % 2 == 0 else 0.09", "pan": -0.12, "avoid_cuts": 0.03},
    {"sound": "tick(200 + i, 0.8)", "every": ["0.25", "back", "0.5"], "gain": 0.12, "pan": 0.25},
    {"sound": "pad([38, 50, 53, 57], 0.0, back + 0.3, back + 1.5, 700, 0.03)", "at": 0, "gain": 1.0},
    {"sound": "organ([50, 57, 62, 66, 69, 74], DUR - payoff + 1.5, 0.12, 0.55)", "at": "payoff", "gain": 0.55},
    {"sound": "pluck(hz([62, 66, 69, 74, 69, 66][i % 6]), 0.5, 1.2)", "every": ["payoff + 1.0", "LONG", "0.5"], "gain": 0.2, "pan": 0.15},
    {"sound": "pad([50, 57, 62, 66, 69], payoff, LONG, LONG, 1400, 0.05)", "at": 0, "gain": 1.0},
    {"sound": "snare(800 + i, 0.12)", "every": ["back", "payoff - 0.05", "0.125"], "gain": "0.04 + 0.3 * ((h - back) / (payoff - back)) ** 2", "pan": "0.2 * ((i % 2) * 2 - 1)"},
    {"sound": "pluck(hz(62 + [0, 2, 4, 5, 7, 9, 11, 12][i % 8] + 12 * (i // 8)), 0.25, 1.4)", "every": ["back", "payoff - 0.05", "0.125"], "gain": 0.14, "pan": 0.1},
]
for L in range(1, 11):                               # each plate's landing: a gold clink, higher as the plates shrink
    ks = [0] if L == 1 else range(9)
    times = [round((0.0 if L == 1 else cascade(L) + STAG * k), 4) for k in ks]
    f0 = round(420 * 1.27 ** (L - 1), 1)
    bed.append({"sound": f"glass(300 + {L} * 10 + j, {f0} * (1 + 0.025 * j), 1.0 + 0.05 * {L})", "each": times, "at": "n",
                "gain": round(0.34 if L < 10 else 0.22, 2), "pan": "0.25 * ((j % 3) - 1)"})
    if L < 10:
        bed.append({"sound": f"kick({400 + L}, {round(1.0 - 0.06 * L, 2)})", "each": [times[-1]], "at": "n", "gain": 0.32})
frenzy = [round(cascade(L), 4) for L in range(11, 11 + N_FRENZY) if cascade(L) < EV["payoff"] - 0.05]
bed.append({"sound": "glass(500 + j, 2600 * 1.03 ** j, 1.3)", "each": frenzy, "at": "n", "gain": 0.24, "pan": "0.3 * ((j % 2) * 2 - 1)"})
for n, L in enumerate(range(3, 9)):                  # each object squeezed out of its gap: a short swish
    bed.append({"sound": f"whoosh(0.35, {600 + n}, True)", "at": round(cascade(L) + 0.15, 3), "gain": 0.22, "pan": 0.2})
bed += [
    {"sound": "marble(701, 1.25, 1.0)", "at": "atom + 0.5", "gain": 0.4},
    {"sound": "marble(702, 1.35, 0.6)", "at": "atom + 0.78", "gain": 0.3},
    {"sound": "marble(703, 1.45, 0.35)", "at": "atom + 0.94", "gain": 0.2},
]

cuts = {
    "bet": [["logo_sting()", 0.9], ["door_slam(1, 0.55, 1.2)", 0.6], ["kick(1, 1.0)", 0.45], ["tick(60, 1.5)", 0.3]],
    "tag": [["tick(64, 1.5)", 0.3], ["pluck(hz(62), 0.5, 1.2)", 0.3, -0.3], ["pluck(hz(69), 0.5, 1.2)", 0.3, 0.3]],
    "dive": [["whoosh(1.0, 3, True)", 0.45], ["tick(61, 1.5)", 0.3]],
    "atom": [["glass_tone(hz(81), 2.0, 0.08)", 0.22], ["glass_tone(hz(86), 2.0, 0.08)", 0.16], ["held_breath(1.4, 4)", 0.3], ["tick(66, 1.5)", 0.3]],
    "back": [["riser(2.0, 13, 1.0)", 0.95], ["whoosh(1.8, 14, False)", 0.4], ["tick(67, 1.5)", 0.3], ["kick(68, 0.6)", 0.3]],
    "payoff": [["drop_hit()", 0.85], ["sub_drop(2.6)", 0.4], ["logo_chime()", 0.9], ["door_slam(2, 0.45, 1.4)", 0.55],
               ["rumble(2.2, 5)", 0.35], ["brass([50, 57, 62, 66, 69], 3.2, 0.03, 1.0, 1)", 0.6], ["tick(71, 1.5)", 0.3]],
    "full": [["glass(19, 3300)", 0.16]],
    "*": [["tick(65, 1.3)", 0.18]],
}

spec = {
    "name": "point_nine_reel", "kind": "reel", "look": "vault_gold",
    "about": ("v2 (2026-12-23, planned blind, 3D): 'Is 0.999… less than 1?' A steel rack between bookends 0 and 1 in a bank vault, "
              "nine gold plates in it (0.9), the last tenth glowing cyan. Each nine drops 9 plates 10x thinner into the gap; the camera "
              "dives x10 into the last slot each time; a real object sits in each gap (pencil, sand grain, hair, red blood cell, bacterium, "
              "virus) until the plates squeeze it out. Near 1 nm the gold is atoms; the plates after that are light (maths, not metal) and "
              "a gold atom can't fit the last gap. Long pull-back while the nines stream; the seams melt; one solid gold bar stamped 1; "
              "the vault door swings open. Hard cut to frame 0."),
    "dur": DUR, "bpm": 120.0, "design": [1080, 1920], "bg": "#06080C",
    "beat_source": "own 120 BPM grid (no trend sound)",
    "events": [[t, k] for k, t in sorted(EV.items(), key=lambda kv: kv[1])],
    "payoff": "payoff", "ranges": {}, "vars": {}, "hero_props": {},
    "safe_scenery": [[950, 1330]],                 # the steel-atom wall (10-12.5 s) runs off the right edge by design
    "remotion_flags": {"concurrency": "2", "scale": "2", "gl": "angle"},
    "shots": [
        {"template": "hero:point_nine_reel", "custom": "three/src/shots/point_nine_reel.tsx",
         "note": "3D hero: vault, rack 0..1, gold plate cascades x10 per level, objects in the gaps, atoms, pull-back, fused bar + stamp, vault door",
         "params": {}},
        {"template": "text", "params": {"style": "cta", "x": 50, "y": 1415, "w": 870, "text": "Why it's true → full video"},
         "in": "full", "out": "dur + 1", "fade": 0.3},
    ],
    "sound": {"tail": 0.7, "cuts": cuts, "bed": bed,
              "master": {"a_reverb": [1.4, 0.12], "b_reverb": [2.0, 0.18], "a_drive": 1.1, "b_drive": 1.15}},
}
(HERE / "shots.json").write_text(json.dumps(spec, indent=1, ensure_ascii=False), encoding="utf-8")
(HERE / "frame.json").write_text(json.dumps(frame, indent=1, ensure_ascii=False), encoding="utf-8")
print("wrote shots.json + frame.json;", len(keys), "counter keys,", len(frenzy), "frenzy clinks")
