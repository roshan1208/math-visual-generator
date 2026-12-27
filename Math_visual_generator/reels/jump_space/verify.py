"""Checks for the jump_space reel ("Can you jump into space?"): every number on screen and in the caption, re-derived
independently of bake.py where a closed form exists (energy conservation with 1/r^2 gravity:
h = R / (2GM / (R v^2) - 1)); bake.py's integrations re-run with a smaller step; the Watch list (REELS_PLANS #27);
the ending rules (payoff place, loudest moment, no fade); and the kit checks (cuts, onsets, format, loudness, frame 0,
safe zones). The loop is an answer -> bet cut (the drifting jumper cuts back to the crouch on the Moon), so the kit's
seamless-loop check does not apply.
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
from reel.checks import check, check_format, check_loudness, check_onsets, check_safe, summary, thumb  # noqa: E402
import bake  # noqa: E402
from make_spec import fmt_h  # noqa: E402

SPEC = json.loads((HERE / "shots.json").read_text(encoding="utf-8"))
FRAME = json.loads((HERE / "frame.json").read_text(encoding="utf-8"))
NAME = json.loads((HERE / "reel.json").read_text())["name"]
EV = {k: t for t, k in SPEC["events"]}
DUR = SPEC["dur"]
PHYS = json.loads((ROOT / "three/src/shots/data/jump_space.json").read_text())
TL = json.loads((ROOT / "three/src/shots/data/jump_space_tl.json").read_text())
HERO = (ROOT / "three/src/shots/jump_space_reel.tsx").read_text(encoding="utf-8")
UPLOAD = (HERE / "UPLOAD.md").read_text(encoding="utf-8") if (HERE / "UPLOAD.md").exists() else ""
V0 = 3.0
W = bake.WORLDS
KEYS = FRAME["counter"]["keys"]


def h_closed(GM, R, v=V0):
    """apex height of a vertical jump at speed v from radius R, gravity falling off as 1/r^2 (no spin, no tides)"""
    return R / (2 * GM / (R * v * v) - 1)


def key_at(t):
    return [k for k in KEYS if k[0] <= t + 1e-9][-1]


def maths():
    check(bake.V0 == V0 and PHYS["v0"] == V0, "the same take-off speed everywhere: 3.0 m/s straight up (one constant in bake.py)")
    he = h_closed(W["earth"]["GM"], W["earth"]["R"])
    check(fmt_h(he) == "46 cm" and KEYS[0][1:] == ["46 cm", "ON EARTH"], f"on Earth that is a {he * 100:.1f} cm jump: frame 0 counter 'ON EARTH 46 cm'")
    for name, shown in (("moon", "2.8 m"), ("ceres", "16 m"), ("deimos", "2.4 km")):
        w = W[name]
        hc = h_closed(w["GM"], w["R"])
        hb = PHYS[name]["h_max"]
        peak = max((k for k in KEYS if TL["worlds"][name]["show"][0] <= k[0] < TL["worlds"][name]["show"][1]),
                   key=lambda k: float(k[1].split()[0].replace(',', '')) * {'cm': 0.01, 'm': 1, 'km': 1000}[k[1].split()[1]])
        check(fmt_h(hc) == shown and fmt_h(hb) == shown and peak[1] == shown,
              f"{name}: closed form {hc:,.2f} m, integrated (spin{' + Mars tide' if name == 'deimos' else ''}) {hb:,.2f} m; counter peaks at '{peak[1]}'")
        check(PHYS[name]["landed"], f"  {name}: it comes back down after {PHYS[name]['t_flight']:,.1f} s")
    # Ceres: spin at the 45 deg site changes the height by < 5%
    check(abs(PHYS["ceres"]["h_max"] / h_closed(W["ceres"]["GM"], W["ceres"]["R"]) - 1) < 0.05, "Ceres's spin changes the height by < 5% (pole vs the 45 deg site)")
    # Deimos: Mars's tide and Deimos's spin change it by < 5% (plan's Watch item); an hour up and down
    d = PHYS["deimos"]
    check(abs(d["h_max"] / d["h_max_no_mars"] - 1) < 0.05 and abs(d["h_max_no_mars"] / h_closed(W["deimos"]["GM"], W["deimos"]["R"]) - 1) < 0.002,
          f"Deimos: {d['h_max']:,.0f} m with Mars's tide + spin vs {d['h_max_no_mars']:,.0f} m without ({100 * (d['h_max'] / d['h_max_no_mars'] - 1):+.1f}%)")
    check(55 <= d["t_flight"] / 60 <= 65, f"  up and back down in {d['t_flight'] / 60:.1f} min ('an hour')")
    j, _ = bake.jump("deimos", dt=d["t_flight"] / 16000)                  # 4x smaller step
    check(abs(j["hmax"] - d["h_max"]) < 1 and abs(j["t"] - d["t_flight"]) < 2, f"  re-integrated at a 4x smaller step: {j['hmax']:,.1f} m, {j['t'] / 60:.2f} min")
    # Bennu: escape speed, never comes back, distances on the counter
    b, wb = PHYS["bennu"], W["bennu"]
    ve = math.sqrt(2 * wb["GM"] / wb["R"])
    check(abs(ve - 0.1998) < 1e-3 and abs(b["v_esc"] - ve) < 1e-9, f"Bennu's escape speed sqrt(2GM/R) = {ve * 100:.1f} cm/s ('20 cm/s'); 3 m/s is {V0 / ve:.0f}x that")
    check(not b["landed"] and abs(b["v_left"] - math.sqrt(V0 ** 2 - ve ** 2)) < 0.01, f"  never lands: still leaving at {b['v_left']:.3f} m/s after 2 days (sqrt(v^2 - v_esc^2) = {math.sqrt(V0 ** 2 - ve ** 2):.3f})")
    at = b["after"]
    check(fmt_h(at["1 h"]) == "10.8 km" and fmt_h(at["1 day"]) == "259 km", f"  {fmt_h(at['1 h'])} after 1 hour, {fmt_h(at['1 day'])} after 1 day")
    check(key_at(EV["payoff"])[1] == "10.8 km" and KEYS[-1][1] == "259 km", f"  counter: '{key_at(EV['payoff'])[1]}' at the payoff (1 h), '{KEYS[-1][1]}' at the end (1 day)")
    # time-lapse labels = the cruise rates make_spec solved
    r = {n: TL["worlds"][n]["rate"] for n in ("moon", "ceres", "deimos")}
    check(round(r["moon"]) == 2 and round(r["ceres"]) == 11 and round(r["deimos"] / 100) * 100 == 1100,
          f"time-lapse labels x2, x11, x1100 = the cruise rates x{r['moon']:.2f}, x{r['ceres']:.2f}, x{r['deimos']:.0f} (eased to real speed at take-off and landing)")
    for name in ("moon", "ceres", "deimos"):
        tb = np.array(TL["worlds"][name]["table"])
        land = TL["worlds"][name]["land"]
        check(abs(np.interp(land, tb[:, 0], tb[:, 1]) - PHYS[name]["t_flight"]) < 0.05, f"  {name}: the reel's clock reaches the real flight time exactly at the landing ({land} s)")
    # Watch list (REELS_PLANS #27)
    check("SAME JUMP,<br />EVERY WORLD" in HERO, "Watch: 'SAME JUMP, EVERY WORLD' on screen (the premise)")
    check("SIMULATION · " in HERO and "TIME SINCE JUMP" in HERO and "TIME-LAPSE" in HERO, "Watch: every shot says SIMULATION and its speed (real, x2, x11, time-lapse x1100, a clock on Bennu)")
    check("ESCAPED?" in HERO and EV["peak"] < TL["worlds"]["deimos"]["land"], "Watch: the Deimos fake-out ('ESCAPED?') lands again (one beat)")
    hdr = [h[1] for h in FRAME["header"]]
    check(hdr[0].replace("\n", " ") == "CAN YOU JUMP INTO SPACE?" and hdr[1].startswith("YOU CAN") and "BENNU" in hdr[1],
          f"text test: bet '{hdr[0].replace(chr(10), ' ')}' -> answer '{hdr[1].replace(chr(10), ' ')}' (reuses 'you can')")
    check(FRAME.get("kicker", {}).get("text") == "FAMOUS CLAIMS, TESTED" and FRAME["kicker"]["out"] == EV["payoff"], "subscriber test: kicker 'FAMOUS CLAIMS, TESTED' until the payoff")
    if UPLOAD:
        for s_ in ("46 cm", "2.8 m", "16 m", "2.4 km", "20 cm/s", "10.8 km", "259 km", "3 m/s", "OSIRIS-REx", "no grip", "mean radius",
                   "A famous claim, tested every day"):
            check(s_ in UPLOAD, f"UPLOAD.md quotes {s_}")


def ending():
    pay = EV["payoff"]
    check(0.6 <= pay / DUR <= 0.8 and EV["why"] - pay >= 2.0, f"payoff at {pay} s ({pay / DUR:.0%}), held {EV['why'] - pay:.1f} s before the why line")
    import soundfile as sf
    x, sr = sf.read(HERE / "build/audio_b.wav")
    x = x.mean(1) if x.ndim > 1 else x
    db = lambda a, b: 20 * math.log10(np.sqrt((x[int(a * sr):int(b * sr)] ** 2).mean()) + 1e-12)
    peak = max(db(t, t + 0.5) for t in np.arange(0, DUR - 0.5, 0.25))
    check(abs(db(pay, pay + 0.5) - peak) < 1.5, f"the payoff is the loudest moment ({db(pay, pay + 0.5):.1f} vs peak {peak:.1f} dB)")
    body, last = db(2.0, 13.5), db(DUR - 1, DUR)
    check(last >= body - 8.0, f"the last second ({last:.1f} dB) still rings the A-major pad (build-up {body:.1f} dB): no fade-out")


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
    # the right strip: Mars and Bennu's boulders are scenery meant to run off the edge on the Deimos and Bennu ground shots
    # top/bottom: only regolith and boulders run off the frame there in these windows (Moon rocks under the crouch, the Bennu
    # boulder field); the jumper, the bar and all text stay inside (checked on the peek frames)
    check_safe(f, scenery=((700, 1500),), floor=((0.0, 0.75), (2.0, 2.5), (5.0, 5.5), (10.0, 13.0)))
    print("     loop: answer -> bet cut (the drifting jumper cuts to frame 0's crouch on the Moon), REEL_CARD loop types")
    print("     frame 0 at feed size:", thumb(f, HERE / "build/thumb_200.png"))


if __name__ == "__main__":
    maths()
    if "--maths" not in sys.argv:
        ending()
        kit()
    summary()
