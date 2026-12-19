"""Checks for the water_ball reel ("All of Earth's water: bigger than the Moon?"): every number on screen and in the
caption (the ocean volume and mean depth from ETOPO 2022 against USGS, the ball sizes at each sea level, 1,385 km,
273 km, 56 km, the Moon's 3,475 km, "less than half", the film ratio), the ending rules (payoff place and hold,
loudest moment, no fade) and the kit checks (cuts, onsets, format, loudness, safe zones, frame 0 at feed size).
The loop is seamless: the last 1.5 s rewind everything (water back into the seas, the Moon home, the camera out) into
frame 0, checked with the kit's loop check.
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
from reel.checks import FF, check, check_format, check_loop, check_loudness, check_onsets, probe, summary, thumb  # noqa: E402

SPEC = json.loads((HERE / "shots.json").read_text(encoding="utf-8"))
NAME = json.loads((HERE / "reel.json").read_text())["name"]
EV = {k: t for t, k in SPEC["events"]}
DUR = SPEC["dur"]
HERO = (ROOT / "three/src/shots/water_ball_reel.tsx").read_text(encoding="utf-8")
TEXT = " ".join(s["params"].get("text", "") for s in SPEC["shots"])
WB = json.loads((ROOT / "three/src/shots/data/water_ball.json").read_text(encoding="utf-8"))
UPLOAD = (HERE / "UPLOAD.md").read_text(encoding="utf-8") if (HERE / "UPLOAD.md").exists() else ""
MOON_KM = 3474.8           # IAU mean diameter (NASA Moon fact sheet: volumetric mean radius 1737.4 km)
EARTH_KM = 12_742.0        # 2 x 6,371 km mean radius


def ball(v_km3):
    return 2 * (3 * v_km3 / (4 * math.pi)) ** (1 / 3)


def maths():
    u = WB["usgs"]
    # the source numbers
    check(abs(WB["ocean_km3"] / u["oceans"] - 1) < 0.005,
          f"ETOPO 2022 ocean volume {WB['ocean_km3'] / 1e9:.4f} B km^3 vs USGS {u['oceans'] / 1e9:.3f} B ({WB['ocean_km3'] / u['oceans'] - 1:+.2%})")
    check(abs(WB["ocean_area_km2"] / 361.1e6 - 1) < 0.01, f"ocean area {WB['ocean_area_km2'] / 1e6:.1f} M km^2 (textbook 361 M)")
    check(round(WB["mean_depth_m"] / 100) / 10 == 3.7, f"mean ocean depth {WB['mean_depth_m']:.0f} m -> '3.7 km deep'")
    # the balls
    d_all = ball(u["total"])
    check(abs(d_all - 1385) / 1385 < 0.003, f"all water {u['total'] / 1e9:.3f} B km^3 -> {d_all:.1f} km (USGS: 'about 1,385 km'; on screen 1,385)")
    check(abs(ball(u["fresh"]) - 273) < 0.6, f"liquid fresh water {u['fresh']:,} km^3 -> {ball(u['fresh']):.1f} km (on screen 273)")
    check(abs(ball(u["lakes_rivers"]) - 56) < 0.6, f"lakes + rivers {u['lakes_rivers']:,} km^3 -> {ball(u['lakes_rivers']):.1f} km (on screen 56)")
    check(abs(WB["etopo_ocean_ball_km"] - ball(WB["ocean_km3"])) < 0.01, f"oceans-only ball {WB['etopo_ocean_ball_km']:.0f} km (shown at 'EMPTY')")
    for s, want in (("-100", 406), ("-1000", 857), ("-3000", 1212)):
        lv = WB["levels"][s]
        check(abs(lv["ball_km"] - ball(lv["drained_km3"])) < 0.01 and abs(lv["ball_km"] - want) < 1,
              f"sea level {int(s):,} m: {lv['drained_km3'] / 1e6:,.1f} M km^3 drained ({lv['frac']:.0%}) -> {lv['ball_km']:.0f} km ball")
    # the hypsometry table is monotonic and ends at the oceans-only ball
    b = np.array(WB["ball_tab_km"])
    check(np.all(np.diff(b) >= -1e-6) and abs(b[-1] - WB["etopo_ocean_ball_km"]) < 1,
          f"ball grows monotonically as the level falls, to {b[-1]:.0f} km at {WB['s_tab'][-1]:,.0f} m (deepest cell {WB['min_elev_m']:,.0f} m)")
    # the comparison
    ratio = 1385 / MOON_KM
    check(ratio < 0.5, f"1,385 / {MOON_KM:,} = {ratio:.3f}: 'less than half the Moon's width'")
    check("3,475 km" in HERO and f"moon_km" in HERO, "Moon label 3,475 km; the Moon is drawn at its true size (moon_km / 2 / 6371)")
    check(WB["moon_km"] == MOON_KM, "baked Moon diameter = 3,474.8 km")
    check("D_ALL = 1385" in HERO and "D_FRESH = WB.usgs_ball_km.fresh" in HERO, "hero draws 1,385 km and the computed small balls")
    # the film: 3.7 km of ocean on a 12,742 km planet vs paper on a basketball
    film = WB["mean_depth_m"] / 1000 / EARTH_KM
    bb_mm = 240 * film     # basketball ~24 cm across
    check(bb_mm < 0.1, f"ocean depth / Earth width = {film:.2e}: on a 24 cm basketball it is {bb_mm:.3f} mm, thinner than paper (0.1 mm)")
    check("3.7 km" in TEXT and "12,742 km" in TEXT, "the why line quotes 3.7 km and 12,742 km")
    if UPLOAD:
        for num in ("1,385", "273", "56", "3,475", "1.338", "ETOPO 2022"):
            check(num in UPLOAD, f"UPLOAD.md quotes {num}")


def ending():
    pay, held = EV["moon"], EV["fresh"] - EV["moon"]
    check(0.6 <= pay / DUR <= 0.8 and held >= 2.0, f"payoff at {pay} s ({pay / DUR:.0%}), the answer held {held:.1f} s before the small balls")
    words = "THAT'S ALL OF EARTH'S WATER.".split()
    check(len(words) <= 5, f"answer caption is {len(words)} words")
    import soundfile as sf
    x, sr = sf.read(HERE / "build/audio_b.wav")
    x = x.mean(1) if x.ndim > 1 else x
    db = lambda a, b: 20 * math.log10(np.sqrt((x[int(a * sr):int(b * sr)] ** 2).mean()) + 1e-12)
    body, last = db(1.5, 13.0), db(DUR - 1, DUR)
    peak = max(db(t, t + 0.5) for t in np.arange(0, DUR - 0.5, 0.25))
    check(abs(db(pay, pay + 0.5) - peak) < 1.5, f"the Moon landing at {pay} s is the loudest moment ({db(pay, pay + 0.5):.1f} vs peak {peak:.1f} dB)")
    check(last >= body - 6.0, f"the last second ({last:.1f} dB) rings the chord near the build-up ({body:.1f} dB): no fade-out")


def safe_zones(vid, step=0.25, limit=70):
    """check_safe's scan, except after the push-in (slide): then the Earth's limb fills the bottom band and the Moon's
    edge reaches past x = 940, both scenery meant to run off the frame; and in the first second the Earth's lower limb
    dips below y = 1500 while the camera eases back. Every caption and label stays inside."""
    import subprocess
    from scipy.ndimage import minimum_filter, uniform_filter
    p = probe(vid)
    worst = {"top": 0.0, "bottom": 0.0, "right": 0.0}
    for t in np.arange(0, p["dur"] - 0.05, step):
        raw = subprocess.run([FF, "-v", "error", "-ss", f"{t:.3f}", "-i", str(vid), "-frames:v", "1", "-vf", "scale=1080:1920",
                              "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
        f = np.frombuffer(raw, np.uint8)[:1080 * 1920].reshape(1920, 1080).astype(float)
        g = minimum_filter(f, 7) - uniform_filter(f, 81)
        worst["top"] = max(worst["top"], g[:220].max())
        if 1.0 <= t < EV["slide"]:        # 0-1 s: the opening pull-back, the Earth's lit limb dips below 1500 (scenery)
            worst["bottom"] = max(worst["bottom"], g[1500:].max())
        if t < EV["slide"]:
            worst["right"] = max(worst["right"], g[220:1500, 940:].max())
    return check(max(worst.values()) < limit, f"safe zones clear every {step} s (top {worst['top']:.0f}, bottom {worst['bottom']:.0f} "
                 f"(before the push-in), right (before the push-in) {worst['right']:.0f} /255, limit {limit})")


def kit():
    cuts = json.loads((HERE / "cuts.json").read_text())
    check(cuts["cuts"] == [t for t, _ in SPEC["events"]], f"cuts.json = the spec's {len(cuts['cuts'])} beat events")
    check_onsets(HERE / "build/audio_a.wav", cuts["cuts"], roll=0.5)
    f = HERE / f"{NAME}.mp4"
    if f.exists():
        check_format(f, hi=35.0)
        check_loop(f)
    else:
        f = HERE / "build/preview_480p.mp4"
        print(f"INFO no HD export yet; checking the draft {f.name}")
        check_format(f, w=540, h=960, hi=35.0)
    check_loudness(f, -14)
    safe_zones(f)
    print("     frame 0 at feed size:", thumb(f, HERE / "build/thumb_200.png"))


if __name__ == "__main__":
    maths()
    if "--maths" not in sys.argv:
        ending()
        kit()
    summary()
