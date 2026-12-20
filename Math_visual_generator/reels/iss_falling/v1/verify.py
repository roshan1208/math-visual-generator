"""Checks for the iss_falling reel ("Is there gravity on the ISS?"): every number on screen and in the caption
(gravity at the car's height, 100.0% -> 88.0%, the answer "almost 90%", 420 km, 7.66 km/s = 27,600 km/h, a 93-minute
orbit, 4.3 m fallen per second = 4.3 m of curve), the motion (the apple's free fall lands on the 0.5 s beat; the car
reaches 420 km before the payoff; the ISS passes the tower top on the payoff beat), the ending rules (payoff place and
hold, the loudest moment, no fade) and the kit checks (cuts, onsets, format, loudness, frame 0).
The loop is an answer -> bet hard cut (the real photo with the answer cuts to the split frame 0), so no seamless check.
   python verify.py [--maths]
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "core"))
sys.path.insert(0, str(HERE))
from reel.checks import check, check_format, check_loudness, check_onsets, summary, thumb  # noqa: E402
import bake  # noqa: E402

SPEC = json.loads((HERE / "shots.json").read_text(encoding="utf-8"))
FRAME = json.loads((HERE / "frame.json").read_text(encoding="utf-8"))
NAME = json.loads((HERE / "reel.json").read_text())["name"]
EV = {k: t for t, k in SPEC["events"]}
DUR = SPEC["dur"]
D = json.loads((ROOT / "three/src/shots/data/iss_falling.json").read_text(encoding="utf-8"))
HERO = (ROOT / "three/src/shots/iss_falling_reel.tsx").read_text(encoding="utf-8")
UPLOAD = (HERE / "UPLOAD.md").read_text(encoding="utf-8") if (HERE / "UPLOAD.md").exists() else ""


def maths():
    R, GM = 6371.0, 3.986004418e14
    g = lambda h: (R / (R + h)) ** 2
    check(D["R"] == R and D["h_iss"] == 420.0, "Earth's mean radius 6,371 km (NASA), the ISS at 420 km")
    check(abs(100 * g(420) - 88.01) < 0.01, f"gravity at 420 km = (6371/6791)^2 = {100 * g(420):.2f}% of the surface value")
    check(abs(100 * g(400) - 88.53) < 0.01 and abs(100 * g(410) - 88.27) < 0.01, "at 400-410 km it is 88.3-88.5%: 'almost 90%' holds for the ISS's whole height band")
    keys = FRAME["counter"]["keys"]
    check(keys[0] == [0.0, None] and keys[1] == [EV["tower"], 100.0], "counter: '?' until the tower, then 100.0% at the ground")
    for t, v in keys[1:]:
        h = bake.car_h(t + 6e-5)
        check(abs(v - round(100 * g(h), 1)) < 1e-9, f"counter {v:.1f}% at {t:.3f} s = g at the car's {h:.1f} km") if v in (99.0, 95.0, 90.0, 89.0, 88.0) else None
    bad = [(t, v) for t, v in keys[1:] if abs(v - round(100 * g(bake.car_h(t + 6e-5)), 1)) > 1e-9]
    check(not bad, f"all {len(keys) - 1} counter steps match g(h) at the car's height (one decimal)")
    vals = [v for _, v in keys[1:]]
    check(all(a > b for a, b in zip(vals, vals[1:])) and vals[-1] == 88.0, "the counter only falls, and stops at 88.0%")
    check(keys[-1][0] < EV["top"] <= EV["payoff"], f"88.0% shows at {keys[-1][0]:.2f} s, the car stops at {EV['top']} s, the payoff at {EV['payoff']} s")
    check(abs(bake.car_h(EV["top"]) - 420) < 1e-9 and bake.car_h(EV["go"]) == 0, "the car climbs 0 -> 420 km between 'go' and 'top'")
    marks = dict(zip(D["marks_km"], D["marks_pct"]))
    check(marks == {0: 100, 100: 97, 200: 94, 300: 91, 420: 88}, f"tower marks: {marks}")
    i = D["iss"]
    v = math.sqrt(GM / ((R + 420) * 1000))
    check(abs(i["v_ms"] - v) < 1e-6 and abs(v - 7661) < 1, f"orbital speed sqrt(GM/r) = {v:.0f} m/s = {v * 3.6:,.0f} km/h (~17,100 mph; NASA: ~17,500 mph)")
    check(abs(i["period_min"] - 92.8) < 0.1, f"one orbit = {i['period_min']:.1f} min (NASA: about 90 minutes)")
    check(abs(i["fall_1s_m"] - 4.32) < 0.01 and abs(i["curve_drop_m"] - i["fall_1s_m"]) < 0.01,
          f"in 1 s it falls {i['fall_1s_m']:.2f} m and the curve drops {i['curve_drop_m']:.2f} m away: falling and missing")
    check(abs(i["g_frac"] - g(420)) < 1e-12, "the ISS's own g/g0 = the counter's 88.0%")
    a = D["apple"]
    check(abs(a["t_release"] + 0.05) < 1e-9 and abs(a["h0"] - 0.5 * 9.80665 * 0.55 ** 2) < 1e-9, f"ground apple: free fall from {a['h0']:.2f} m (released 0.05 s before frame 0)")
    land = next(k for k, y in enumerate(a["y"]) if y == 0.0) / D["hz"]
    check(abs(land - EV["thud"]) <= 1 / D["hz"], f"the apple lands at {land:.3f} s = the 0.5 s beat")
    check(a["e"] == 0.15 and abs(a["t_hop"] - 2 * 0.15 * a["v_land"] / 9.80665) < 1e-9, "one small hop (restitution 0.15), then rest")
    check("thetaAt" in HERO and "if (t <= EV.payoff) return (t - EV.payoff) * OMEGA * 30" in HERO, "the ISS crosses the tower top exactly at the payoff (theta = 0)")
    check("new THREE.Vector3(0, RI, -15)" in HERO, "its orbit passes 15 km behind the tower top (same height, it misses)")
    check(FRAME["answer"]["text"] == "Yes. Almost *90%*." and FRAME["chips"]["items"][FRAME["chips"]["win"]] == "90%", "answer 'Yes. Almost 90%.', the 90% chip wins")
    check("imagined tower · time sped up" in HERO, "on-screen note: imagined tower, time sped up")
    if UPLOAD:
        for s in ("88%", "420 km", "27,600 km/h", "93 minutes", "4.3 m", "NASA", "ISS038-E-029068", "Martin Banov", "Poly Haven", "MODIS"):
            check(s in UPLOAD, f"UPLOAD.md quotes {s}")


def ending():
    pay = EV["payoff"]
    check(0.55 <= pay / DUR <= 0.8 and EV["why"] - pay >= 2.0, f"payoff at {pay} s ({pay / DUR:.0%}), held {EV['why'] - pay:.1f} s before the why")
    import soundfile as sf
    x, sr = sf.read(HERE / "build/audio_b.wav")
    x = x.mean(1) if x.ndim > 1 else x
    db = lambda a, b: 20 * math.log10(np.sqrt((x[int(a * sr):int(b * sr)] ** 2).mean()) + 1e-12)
    peak = max(db(t, t + 0.5) for t in np.arange(0, DUR - 0.5, 0.25))
    check(abs(db(pay, pay + 0.5) - peak) < 1.5, f"the ISS pass at {pay} s is the loudest moment ({db(pay, pay + 0.5):.1f} vs peak {peak:.1f} dB)")
    body, last = db(4.0, 12.0), db(DUR - 1, DUR)
    check(last >= body - 8.0, f"the last second ({last:.1f} dB) still rings the photo's chord (build-up {body:.1f} dB): no fade-out")


def kit():
    cuts = json.loads((HERE / "cuts.json").read_text())
    check(cuts["cuts"] == [t for t, _ in SPEC["events"]], f"cuts.json = the spec's {len(cuts['cuts'])} beat events")
    check_onsets(HERE / "build/audio_a.wav", cuts["cuts"], roll=0.5)
    f = HERE / f"{NAME}.mp4"
    if f.exists():
        check_format(f, hi=35.0)
    else:
        f = HERE / "build/preview_480p.mp4"
        print(f"INFO no HD export yet; checking the draft {f.name} (mux upscales it to 1080x1920)")
        check_format(f, hi=35.0)
    check_loudness(f, -14)
    print("     frame 0 at feed size:", thumb(f, HERE / "build/thumb_200.png"))


if __name__ == "__main__":
    maths()
    if "--maths" not in sys.argv:
        ending()
        kit()
    summary()
