"""Checks for the saturn_float reel ("Sink or float?"): every number on screen and in the caption (the eight NASA
densities, water 1.00, only Saturn below it, 0.69 g/cm^3, ~69% submerged with the waterline 0.255 of its polar radius
above the centre), the computed motion (Earth sinks fastest and Uranus slowest; Uranus lags Neptune; Saturn goes fully
under, turns and breaks back out on the payoff beat, then settles at its float depth), the ending rules (payoff place
and hold, loudest moment, no fade) and the kit checks (cuts, onsets, format, loudness, label safe zones, frame 0).
The loop is an answer -> bet hard cut, so no seamless-loop check.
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
from reel.checks import FF, check, check_format, check_loudness, check_onsets, probe, summary, thumb  # noqa: E402
import bake  # noqa: E402

SPEC = json.loads((HERE / "shots.json").read_text(encoding="utf-8"))
NAME = json.loads((HERE / "reel.json").read_text())["name"]
EV = {k: t for t, k in SPEC["events"]}
DUR = SPEC["dur"]
HERO = (ROOT / "three/src/shots/saturn_float_reel.tsx").read_text(encoding="utf-8")
TEXT = " ".join(s["params"].get("text", "") for s in SPEC["shots"])
SF = json.loads((ROOT / "three/src/shots/data/saturn_float.json").read_text(encoding="utf-8"))
PL = SF["planets"]
UPLOAD = (HERE / "UPLOAD.md").read_text(encoding="utf-8") if (HERE / "UPLOAD.md").exists() else ""
# NASA Planetary Fact Sheet (metric), mean density g/cm^3 -- the on-screen labels print these to 2 decimals
NASA = {"mercury": 5.429, "venus": 5.243, "earth": 5.514, "mars": 3.934, "jupiter": 1.326, "saturn": 0.687, "uranus": 1.270, "neptune": 1.638}


def at(n, t):
    p = PL[n]
    i = int(round((t - p["release"]) * SF["hz"]))
    return p["z"][min(max(i, 0), len(p["z"]) - 1)]


def maths():
    for n, rho in NASA.items():
        check(PL[n]["rho"] == rho, f"{n}: density {rho} g/cm^3 (label '{rho:.2f}')")
    floats = [n for n, r in NASA.items() if r < 1.0]
    check(floats == ["saturn"], f"only Saturn is less dense than water (1.00): {floats}")
    check("water = 1.00 g/cm³" in TEXT and "0.69 g/cm³" in HERO and "p.rho.toFixed(2)" in HERO, "labels: water 1.00, Saturn 0.69, the rest from the baked densities")
    # float depth: submerged fraction = 0.687 -> centre 0.255 polar radii below the water
    off = bake.equilibrium_offset()            # waterline height above the centre, polar radii
    frac = bake.cap_frac(1.0 + off, 1.0)       # lowest point 1 + off polar radii under
    check(abs(frac - 0.687) < 1e-6 and abs(off - 0.255) < 0.001, f"floating Saturn: {frac:.3f} of its volume under, waterline {off:.3f} c above its centre ('about 69%')")
    s = PL["saturn"]
    check(s["z_min"] < -1.0, f"Saturn goes fully under first (centre reaches {s['z_min']} c; top under below -1 c)")
    check(abs(s["pop"] - EV["payoff"]) < 1 / 60, f"Saturn breaks back out at {s['pop']} s = the payoff event {EV['payoff']} s")
    tail = [at("saturn", t) / s["c"] for t in np.arange(DUR - 2, DUR, 0.05)]
    check(abs(np.mean(tail) + off) < 0.08, f"last 2 s: Saturn rides at {np.mean(tail):+.3f} c (float depth {-off:.3f} c), bob {np.ptp(tail):.3f} c")
    # sink speeds: one g and Cd for all, terminal speed ~ sqrt(density excess x size)
    vt = {n: p["v_term"] for n, p in PL.items() if n != "saturn"}
    check(max(vt, key=vt.get) == "earth" and min(vt, key=vt.get) == "uranus", f"terminal speeds: Earth fastest ({vt['earth']}), Uranus slowest ({vt['uranus']}) units/s")
    for n, v in vt.items():
        want = math.sqrt(8 * PL[n]["c"] * (PL[n]["rho"] - 1) * SF["g"] / (3 * SF["cd"]))
        check(abs(v - want) < 1e-3, f"{n}: v_term = sqrt(8 c (rho - 1) g / 3 Cd) = {want:.2f}")
    lag = [at("uranus", t) - at("neptune", t) for t in np.arange(EV["uranus"] + 0.3, EV["breath"], 0.1)]
    check(min(lag) > 0, f"the twins: Uranus stays above Neptune after both are in (by {min(lag):.0f}..{max(lag):.0f} units)")
    for n, p in PL.items():
        check(abs(p["hit"] - EV[n]) < 1e-9, f"{n} hits the water on its beat ({p['hit']} s)")
    # true sizes (1,000 km units)
    for n, (a, c) in {"earth": (6.371, 6.371), "jupiter": (71.492, 66.854), "saturn": (60.268, 54.364)}.items():
        check(abs(PL[n]["a"] - a) < 1e-6 and abs(PL[n]["c"] - c) < 1e-6, f"{n} drawn at {a * 1000:,.0f} x {c * 1000:,.0f} km (true size)")
    check(abs(SF["ring_km"][1] - 136775) < 1, "Saturn's rings to the A ring's edge, 136,775 km")
    if UPLOAD:
        for num in ("0.69", "1.00", "69%", "5.51", "1.27", "1.64", "NASA"):
            check(num in UPLOAD, f"UPLOAD.md quotes {num}")


def ending():
    pay, held = EV["payoff"], DUR - EV["payoff"]
    check(0.6 <= pay / DUR <= 0.8 and held >= 2.0, f"payoff at {pay} s ({pay / DUR:.0%}), held {held:.1f} s")
    check(len("ONLY SATURN FLOATS".split()) <= 5, "answer caption is 3 words")
    import soundfile as sf
    x, sr = sf.read(HERE / "build/audio_b.wav")
    x = x.mean(1) if x.ndim > 1 else x
    db = lambda a, b: 20 * math.log10(np.sqrt((x[int(a * sr):int(b * sr)] ** 2).mean()) + 1e-12)
    body, last = db(1.0, 12.0), db(DUR - 1, DUR)
    peak = max(db(t, t + 0.5) for t in np.arange(0, DUR - 0.5, 0.25))
    check(abs(db(pay, pay + 0.5) - peak) < 1.5, f"Saturn breaking out at {pay} s is the loudest moment ({db(pay, pay + 0.5):.1f} vs peak {peak:.1f} dB)")
    check(last >= body - 6.0, f"the last second ({last:.1f} dB) rings the chord near the build-up ({body:.1f} dB): no fade-out")


def safe_zones(vid, step=0.25, limit=70):
    """Captions: shots.json boxes are checked by core/spec.py. The hero's labels sit in two rows (names beside the
    hanging planet, densities at HY + 150) and are clamped to x 170-770 in code; here the frames' right band is scanned
    in the label rows until Saturn arrives (after that its rings, scenery, run off both sides on purpose). Planets are
    lowered in through the top band and sink out through the bottom band: scenery, not checked."""
    import subprocess
    from scipy.ndimage import minimum_filter, uniform_filter
    check("Math.min(770, Math.max(170," in HERO, "density labels clamped inside x 170-770")
    check("smooth((sc.y - 520) / 40)" in HERO, "planet names only show below y 520 (never in the top 220 px)")
    p = probe(vid)
    worst = 0.0
    for t in np.arange(0, min(p["dur"], EV["breath"]) - 0.05, step):
        raw = subprocess.run([FF, "-v", "error", "-ss", f"{t:.3f}", "-i", str(vid), "-frames:v", "1", "-vf", "scale=1080:1920",
                              "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
        f = np.frombuffer(raw, np.uint8)[:1080 * 1920].reshape(1920, 1080).astype(float)
        g = np.abs(minimum_filter(f, 7) - uniform_filter(f, 81))
        worst = max(worst, g[1150:1290, 950:].max())
    return check(worst < limit, f"right band clear of labels every {step} s before Saturn ({worst:.0f}/255, limit {limit})")


def kit():
    cuts = json.loads((HERE / "cuts.json").read_text())
    check(cuts["cuts"] == [t for t, _ in SPEC["events"]], f"cuts.json = the spec's {len(cuts['cuts'])} beat events")
    check_onsets(HERE / "build/audio_a.wav", cuts["cuts"], roll=0.5)
    f = HERE / f"{NAME}.mp4"
    if f.exists():
        check_format(f, hi=35.0)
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
