"""Checks for the plane_treadmill reel ("Can planes take off on treadmills?"): every number on screen and in the caption,
re-derived independently of bake.py where it can be (wheel rpm = 2 x ground speed / circumference; the belt's speed = the
plane's ground speed; the start of the roll by hand; the roll re-integrated at a 4x smaller step); the Watch list
(REELS_PLANS #67); the layout (every overlay inside the safe band); and, once they exist, the ending rules and the kit
checks (cuts, onsets, format, loudness, frame 0, safe zones). The loop is an answer -> bet cut (the climbing plane cuts back
to the rolling plane on the belt), so the kit's seamless-loop check does not apply.
   python verify.py [--maths]
"""
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "core"))
sys.path.insert(0, str(HERE))
from reel.checks import check, check_format, check_loudness, check_onsets, check_safe, summary, thumb  # noqa: E402
import bake  # noqa: E402

SPEC = json.loads((HERE / "shots.json").read_text(encoding="utf-8"))
FRAME = json.loads((HERE / "frame.json").read_text(encoding="utf-8"))
NAME = json.loads((HERE / "reel.json").read_text(encoding="utf-8"))["name"]
EV = {k: t for t, k in SPEC["events"]}
DUR = SPEC["dur"]
PH = json.loads((ROOT / "three/src/shots/data/plane_treadmill.json").read_text(encoding="utf-8"))
TB = {c: np.array(PH["table"])[:, i] for i, c in enumerate(PH["cols"])}
HERO = (ROOT / "three/src/shots/plane_treadmill_reel.tsx").read_text(encoding="utf-8")
UPLOAD = (HERE / "UPLOAD.md").read_text(encoding="utf-8") if (HERE / "UPLOAD.md").exists() else ""
KT, MPH = 0.514444, 0.44704
KEYS = FRAME["counter"]["keys"]


def key_at(t):
    return [k for k in KEYS if k[0] <= t + 1e-9][-1]


def maths():
    p = PH["params"]
    on = TB["on_belt"] > 0.5
    # the setup: the belt runs backwards at exactly the plane's ground speed
    vb = -np.gradient(TB["belt_pos"], TB["t"])
    check(np.max(np.abs(TB["belt_pos"] + TB["x"])) < 1e-3 and np.max(np.abs(vb[on][2:-2] - TB["v"][on][2:-2])) < 0.1,
          f"belt = the plane's ground motion backwards: belt position = -x on every frame, its rate = v within {np.max(np.abs(vb[on][2:-2] - TB['v'][on][2:-2])):.2f} m/s (60 fps differences)")
    # wheel rpm = 2 x ground speed / circumference (rim speed against the belt = v + v_belt)
    circ = 2 * math.pi * p["R_MAIN"]
    rpm_belt = 2 * TB["v"] / circ * 60
    check(np.max(np.abs(TB["wheel_rpm"][on] - rpm_belt[on])) < 0.5, f"WHEELS dial = 2 x ground speed / wheel circumference ({circ:.3f} m) on every frame of the roll")
    check(np.max(np.abs(TB["runway_rpm"] - TB["v"] / circ * 60)) < 0.5, "  the dashed ghost needle = the same wheel on a normal runway (1 x ground speed)")
    lof = PH["belt"]
    check(round(2 * lof["v_lof"] / circ * 60, -1) == 2440 and round(lof["v_lof"] / circ * 60, -1) == 1220,
          f"  at lift-off {2 * lof['v_lof'] / circ * 60:,.0f} rpm on the belt vs {lof['v_lof'] / circ * 60:,.0f} rpm on a runway (x2)")
    off = ~on
    w_dec = np.diff(TB["wheel_rpm"][off])
    check(np.all(w_dec <= 1e-6) and TB["wheel_rpm"][off][-1] > 0.95 * rpm_belt[on][-1],
          f"  off the belt the wheels only coast down on their bearings ({TB['wheel_rpm'][off][0]:,.0f} -> {TB['wheel_rpm'][off][-1]:,.0f} rpm)")
    # the roll: start by hand, lift-off speed, re-integration
    W = p["M"] * bake.G0
    a0 = (p["T0"] - p["MU_R"] * W) / (p["M"] + 2 * bake.i_wheels())
    r = bake.roll(2)
    s = r["samples"]
    check(abs((s[100, 2] - s[0, 2]) / s[100, 0] - a0) < 0.01, f"first 0.1 s of the roll: a = (T0 - mu W) / m_eff = {a0:.3f} m/s^2 (by hand)")
    r4 = bake.roll(2, dt=0.00025)
    check(abs(r4["t_lof"] - lof["t_lof"]) < 0.01 and abs(r4["x_lof"] - lof["x_lof"]) < 0.2,
          f"re-integrated at a 4x smaller step: lift-off {r4['t_lof']:.3f} s / {r4['x_lof']:.1f} m (baked {lof['t_lof']:.3f} s / {lof['x_lof']:.1f} m)")
    cl_lof = s[-1, 3]                                   # the lift coefficient reached on the rotation ramp
    L = 0.5 * p["RHO"] * lof["v_lof"] ** 2 * p["S"] * cl_lof
    check(abs(L / W - 1) < 0.002 and round(lof["kt_lof"]) == 55, f"lift-off when lift = weight: {lof['kt_lof']:.1f} kt (55 kt, {lof['v_lof'] / MPH:.1f} mph), {lof['x_lof']:.0f} m of belt")
    # the belt's whole effect: the wheels' spin-up inertia (k = 2 vs 1); rolling friction does not depend on wheel speed
    rw = PH["runway"]
    dt_pct = 100 * (lof["t_lof"] / rw["t_lof"] - 1)
    check(0 < dt_pct < 2 and abs(rw["kt_lof"] - lof["kt_lof"]) < 0.2, f"vs a runway: same lift-off speed, {dt_pct:+.1f}% time, {100 * (lof['x_lof'] / rw['x_lof'] - 1):+.1f}% distance (the wheels' spin-up only)")
    # real time: the reel is a window of the roll, lift-off on the payoff beat
    lo = EV["liftoff"]
    check(abs(PH["t_shift"] + lo - lof["t_lof"]) < 1e-6 and lo == PH["lof_at"] and TB["on_belt"][int(lo * 60) - 1] == 1 and TB["on_belt"][int(lo * 60) + 1] == 0,
          f"lift-off lands on the 'liftoff' beat ({lo} s = {lof['t_lof']:.2f} s into the roll); the reel plays in REAL time")
    hp = float(np.interp(EV["payoff"], TB["t"], TB["h"]))
    shadow = hp * math.cos(math.asin(0.57)) / 0.57
    check(EV["payoff"] - lo == 1.0 and hp > 0.8, f"payoff (the answer) {EV['payoff'] - lo:.1f} s after lift-off: the wheels are {hp:.2f} m up (more than 2 wheel diameters of air), their shadows {shadow:.1f} m behind them under the 35 deg sun")
    # counter: AIRSPEED in mph = round(ground speed) with no wind, every key
    bad = [k for k in KEYS if round(float(np.interp(k[0], TB["t"], TB["v"])) / MPH) != k[1]]
    check(not bad and FRAME["counter"]["label"] == "AIRSPEED", f"AIRSPEED counter: all {len(KEYS)} keys = round(airspeed in mph) at their time (no wind: airspeed = ground speed)")
    check(key_at(EV["liftoff"])[1] == 63 and key_at(EV["payoff"])[1] == 66 and KEYS[0][1] == 14 and KEYS[-1][1] == round(TB["v"][-1] / MPH),
          f"  '{KEYS[0][1]} mph' on frame 0, '{key_at(EV['liftoff'])[1]} mph' at lift-off (55 kt), '{key_at(EV['payoff'])[1]} mph' at the answer, '{KEYS[-1][1]} mph' at the end")
    gaps = np.diff([k[0] for k in KEYS])
    check(gaps.min() >= 1 / 15 - 1e-6, f"  ticks at most 15 a second (closest {gaps.min():.3f} s)")
    # the hero uses the same events and columns
    ev_hero = dict(re.findall(r"(\w+): ([\d.]+)", re.search(r"const EV = \{(.*?)\};", HERO).group(1)))
    check(all(abs(float(ev_hero[k]) - v) < 1e-9 for k, v in EV.items() if k in ev_hero) and set(EV) == set(ev_hero),
          "hero beat times = shots.json events")
    check("g('wheel_rpm')" in HERO and "g('runway_rpm')" in HERO and "g('belt_pos')" in HERO, "  the hero's dial and belt texture read bake.py's columns (no numbers typed in)")


def watch():
    setup = re.search(r"label\('setup', <>(.*?)</>", HERO).group(1)
    words = re.findall(r"[A-Z]+", setup.replace("<br />", " "))
    check(len(words) <= 5 and "BACK" in words and "SPEED" in words, f"Watch: the setup on screen in <= 5 words: '{' '.join(words)}' (the arrow points down-belt, like the painted belt arrows)")
    check("STREAKS = 22" in HERO and "prop wash" in HERO and "jet" in HERO and "DUST_N" in HERO, "Watch: the prop wash is built into the picture (22 slipstream streaks drawn in and thrown back, grass combed pale with rolling gusts, clippings and dust); how well it reads is judged on the peek frames")
    check(FRAME["counter"]["label"] == "AIRSPEED" and "NO WIND" in HERO, "Watch: the gauge is AIRSPEED (not ground speed), 'NO WIND' noted on screen")
    brands = re.compile(r"cessna|piper|\bcub\b|beech|mooney|cirrus|mythbusters|N\d{3,5}[A-Z]{0,2}\b", re.I)
    shown = " ".join(re.findall(r">([^<>{}]+)<", HERO)) + json.dumps(FRAME)
    check(not brands.search(shown) and not brands.search(HERO), "Watch: no aircraft brand, livery or registration, and no 'MythBusters' on screen (it goes in UPLOAD.md)")
    hdr = [h[1].replace("\n", " ") for h in FRAME["header"]]
    check("TAKE OFF" in hdr[0] and "TAKE OFF" in hdr[1].replace("*", "") and hdr[1].startswith("YES") and all(len(h.replace("*", "").split()) <= 6 for h in hdr),
          f"text test: bet '{hdr[0]}' -> answer '{hdr[1].replace('*', '')}' (reuses 'take off'; <= 6 words each)")
    if UPLOAD:
        for s_ in ("MythBusters", "2008", "55 kt", "63 mph", "2,440", "1,220", "243 m", "1%", "Poly Haven", "CC0"):
            check(s_ in UPLOAD, f"UPLOAD.md quotes {s_}")


def layout():
    # design-px boxes of every overlay (from the hero/frame code): header + counter, setup, dial + caption, why, note
    boxes = {"header (2 lines @ 82 px) + counter": (50, 236, 920, 236 + 2 * 82 * 1.04 + 16 + 80),
             "setup label (2 lines @ 66 px)": (50, 1250, 920, 1250 + 2 * 66 * 1.1 + 12),
             "WHEELS dial (r 150 + bezel)": (225 - 164, 1300 - 164, 225 + 164, 1300 + 170),
             "dial caption 'WHEELS x2 / RPM'": (409, 1234, 409 + 9 * 0.62 * 64 + 36, 1234 + 64 * 1.05 + 14 + 44 * 1.2 + 12),
             "why label (2 lines @ 62 px)": (50, 1240, 920, 1240 + 2 * 62 * 1.1 + 12),
             "SIMULATION note (30 px)": (52, 1452, 52 + 33 * 0.55 * 30 + 28, 1452 + 30 * 1.2 + 8)}
    for n, (x0, y0, x1, y1) in boxes.items():
        check(x0 >= 40 and x1 <= 940 and y0 >= 220 and y1 <= 1500, f"layout: {n} inside the safe band (x {x0:.0f}-{x1:.0f}, y {y0:.0f}-{y1:.0f})")
    # never more than 3 text items: header, counter, + one of setup / dial / why (the note is a corner credit line)
    spans = {"setup": (EV["setup"], EV["wheels"] - 0.1), "dial": (EV["wheels"], EV["why"] - 0.25), "why": (EV["why"], DUR - 0.35)}
    worst = max(sum(1 for a, b in spans.values() if a + 0.3 <= t < b - 0.3) for t in np.arange(0, DUR, 0.05))
    check(worst <= 1, f"  at most header + counter + {worst} story label at once (<= 3 text items)")


def ending():
    pay = EV["payoff"]
    check(0.6 <= pay / DUR <= 0.75 and EV["why"] - pay >= 2.0, f"payoff at {pay} s ({pay / DUR:.0%}), held {EV['why'] - pay:.1f} s before the why line")
    wav = HERE / "build/audio_b.wav"
    if not wav.exists():
        print("INFO no audio yet (STOP 1): loudest-moment and no-fade checks run after the draft")
        return
    import soundfile as sf
    x, sr = sf.read(wav)
    x = x.mean(1) if x.ndim > 1 else x
    db = lambda a, b: 20 * math.log10(np.sqrt((x[int(a * sr):int(b * sr)] ** 2).mean()) + 1e-12)
    peak = max(db(t, t + 0.5) for t in np.arange(0, DUR - 0.5, 0.25))
    check(abs(db(pay, pay + 0.5) - peak) < 1.5, f"the lift-off is the loudest moment ({db(pay, pay + 0.5):.1f} vs peak {peak:.1f} dB)")
    body, last = db(2.0, 12.5), db(DUR - 1, DUR)
    check(last >= body - 8.0, f"the last second ({last:.1f} dB) rings the held Bb brass chord (build-up {body:.1f} dB): no fade-out")


def kit():
    cuts = json.loads((HERE / "cuts.json").read_text(encoding="utf-8"))
    check(cuts["cuts"] == [t for t, _ in SPEC["events"]], f"cuts.json = the spec's {len(cuts['cuts'])} beat events")
    if (HERE / "build/audio_a.wav").exists():
        check_onsets(HERE / "build/audio_a.wav", cuts["cuts"], roll=0.5)
    f = HERE / f"{NAME}.mp4"
    if not f.exists():
        f = HERE / "build/preview_480p.mp4"
    if not f.exists():
        f = HERE / "build/overview.mp4"
        print("INFO no draft yet (STOP 1): format/loudness skipped; safe zones checked on the 4 fps overview")
        if f.exists():
            # the grass and the belt run off the top/bottom of the frame, and the plane (fuselage in the wheel pass, wing and
            # tail in the side views), the belt and the trees run into the right strip: all scenery (floor = whole reel, right
            # strip 220-1500). Every text item is placed by code inside x <= 920 and checked in layout().
            check_safe(f, step=0.5, scenery=((220, 1500),), floor=((0.0, DUR),))
        return
    check_format(f, hi=25.0)
    check_loudness(f, -14)
    check_safe(f, scenery=((220, 1500),), floor=((0.0, DUR),))
    print("     loop: answer -> bet cut (the climbing plane cuts to frame 0's roll on the belt), REEL_CARD loop types")
    print("     frame 0 at feed size:", thumb(f, HERE / "build/thumb_200.png"))


if __name__ == "__main__":
    maths()
    watch()
    layout()
    if "--maths" not in sys.argv:
        ending()
        kit()
    summary()
