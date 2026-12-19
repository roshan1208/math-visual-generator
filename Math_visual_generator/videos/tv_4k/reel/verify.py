"""Checks for the tv_4k reel "See 4K from 9 ft?": every number on screen and in the caption (55-inch 4K pixel pitch,
151 vs 94 per degree from 9 ft, 2-3 pixels per hole, "delete 6 in 10" = the rebuild's real pixel share, the tape stops
and the hole size at each, the 4K line at 5.6 ft, the rebuild being a real resample), the ending rules (payoff place and
hold, loudest moment, no fade) and the kit checks (cuts, onsets, format, loudness, safe zones, frame 0).
The loop is an answer -> bet hard cut (held crane -> frame 0's question), so the seamless-loop check is not run.
Eye limit: Ashraf, Chapiro & Mantiuk, Nature Communications 2025 (doi 10.1038/s41467-025-64679-2): 94 ppd average
for black/white, 53 for yellow-violet. Pixel angle at the screen centre, on axis (the strictest pixel).
   python verify.py [--maths]
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
V = HERE.parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "core"))
from reel.checks import check, check_format, check_loudness, check_onsets, check_safe, summary, thumb  # noqa: E402

SPEC = json.loads((HERE / "shots.json").read_text(encoding="utf-8"))
NAME = json.loads((HERE / "reel.json").read_text())["name"]
EV = {k: t for t, k in SPEC["events"]}
DUR = SPEC["dur"]

EYE, EYE_YV = 94, 53
FT, INCH = 0.3048, 0.0254
SEAT = 9 * FT
W55 = 55 * INCH * 16 / math.hypot(16, 9)
P4K = W55 / 3840


def ppd(pitch, d):
    return 1 / math.degrees(2 * math.atan(pitch / 2 / d))


def line(pitch, eye=EYE):
    return pitch / 2 / math.tan(math.radians(1 / eye) / 2)


def maths():
    check(3840 * 2160 == 8_294_400 and 7.9e6 < 3840 * 2160 < 8.5e6, "'8 million pixels': 3840 x 2160 = 8,294,400")
    check(abs(W55 - 1.2176) < 1e-3 and 0.30e-3 < P4K < 0.35e-3, f"55-inch 16:9 width {W55:.4f} m, 4K pixel {P4K * 1e3:.3f} mm")
    k4 = ppd(P4K, SEAT)
    check(145 <= k4 <= 155, f"from 9 ft ({SEAT:.4f} m) 4K pixels arrive at {k4:.1f} per degree vs the eye's {EYE}")
    hole = k4 / EYE
    check(1.5 < hole < 1.7 and 2.0 <= hole ** 2 <= 3.0, f"'1 HOLE = 2-3 PIXELS': a hole is {hole:.2f} px wide = {hole ** 2:.2f} px in area")
    stats = json.loads((V / "assets/sw_stats.json").read_text())
    kept = stats["kept_share"]
    check(0.35 <= kept <= 0.45 and abs(kept - (EYE / k4) ** 2) < 0.005,
          f"'DELETE 6 IN 10': the rebuild keeps {stats['eye_px'][0]}x{stats['eye_px'][1]} = {kept:.1%} of the pixels (eye limit {(EYE / k4) ** 2:.1%})")
    check(stats["eye_4k_vs_eye_rebuilt"]["psnr_db"] >= 40 and stats["raw_4k_vs_rebuilt"]["psnr_db"] < 32,
          f"'NO CHANGE' from the sofa: eye-limited 4K vs rebuild PSNR {stats['eye_4k_vs_eye_rebuilt']['psnr_db']} dB "
          f"(mean diff {stats['eye_4k_vs_eye_rebuilt']['mean_abs_0_255']}/255), up close {stats['raw_4k_vs_rebuilt']['psnr_db']} dB")
    pub = ROOT / "three/public"
    a, b = json.loads((pub / "tv4k_px.json").read_text()), json.loads((pub / "tv4k_px_rebuilt.json").read_text())
    diff = np.abs(np.array(a["rgb"], float) - np.array(b["rgb"], float)).mean()
    check(a["centre"] == b["centre"] and diff > 2, f"the lens shows the real rebuilt pixels at the same spot (mean diff {diff:.1f}/255, not a drawn blur)")
    hole_ln = line(P4K)
    check(abs(hole_ln / FT - 5.6) < 0.05, f"'5.6 FT': the 4K line (one hole = one pixel) is {hole_ln:.3f} m = {hole_ln / FT:.2f} ft")
    for ft in (9, 8, 7, 6):
        hp = ppd(P4K, ft * FT) / EYE
        check(hp > 1, f"tape at {ft} ft: a hole is {hp:.2f} px wide (still more than one pixel; hero uses 1.606 x d / 9 ft = {1.606 * ft / 9:.2f})")
    check(abs(1.606 * hole_ln / SEAT - 1.0) < 0.01, "the lens holes reach exactly 1 pixel at the line (hero's linear hole size)")
    check(SEAT - hole_ln > 0.9, f"'9 FT: TOO FAR FOR 4K': the sofa is {SEAT - hole_ln:.2f} m ({(SEAT - hole_ln) / FT:.1f} ft) past the line")
    l75 = line(W55 * 75 / 55 / 3840)
    check(7.3 < l75 / FT < 7.9, f"caption caveat: on a 75-inch the line is at {l75 / FT:.1f} ft")
    check(EYE_YV < EYE, "caption caveat: colour detail is far coarser (53 per degree yellow-violet)")
    for size, want in ((43, 4.4), (65, 6.6)):
        l = line(W55 * size / 55 / 3840) / FT
        check(abs(l - want) < 0.05, f"ready reply: {size}-inch 4K line {l:.2f} ft (~{want})")
    phone = ppd(INCH / 460, 0.30)
    check(abs(phone - EYE) < 3, f"ready reply: a 460 ppi phone at 30 cm gives {phone:.1f} per degree, right at the eye's {EYE}")


def ending():
    pay, held = EV["zone"], EV["cta"] - EV["zone"]
    check(0.6 <= pay / DUR <= 0.8 and held >= 2.0, f"payoff at {pay} s ({pay / DUR:.0%}), held {held:.1f} s before the quiet CTA")
    words = "TOO FAR FOR 4K.".split()
    check(len(words) <= 5, f"answer caption is {len(words)} words; frame 0's bet 'SEE 4K FROM 9 FT?' is 5")
    import soundfile as sf
    x, sr = sf.read(HERE / "build/audio_b.wav")
    x = x.mean(1) if x.ndim > 1 else x
    db = lambda a, b: 20 * math.log10(np.sqrt((x[int(a * sr):int(b * sr)] ** 2).mean()) + 1e-12)
    body, last = db(2, 10), db(DUR - 1, DUR)
    peak = max(db(t, t + 0.5) for t in np.arange(0, DUR - 0.5, 0.25))
    check(abs(db(pay, pay + 0.5) - peak) < 1.0, f"the zone flooding at {pay} s is the loudest moment ({db(pay, pay + 0.5):.1f} vs peak {peak:.1f} dB)")
    check(last >= body - 1.0, f"the last second ({last:.1f} dB) is not below the build-up ({body:.1f} dB): no fade")


def kit():
    cuts = json.loads((HERE / "cuts.json").read_text())
    check(cuts["cuts"] == [t for t, _ in SPEC["events"]], f"cuts.json = the spec's {len(cuts['cuts'])} beat events")
    check_onsets(HERE / "build/audio_a.wav", cuts["cuts"], roll=0.5)
    check_onsets(HERE / "build/audio_b.wav", cuts["cuts"], roll=0.5)
    f = HERE / f"{NAME}.mp4"
    if f.exists():
        check_format(f, hi=35.0)
    else:
        f = HERE / "build/preview_480p.mp4"
        print(f"INFO no HD export yet; checking the draft {f.name}")
        check_format(f, w=540, h=960, hi=35.0)
    check_loudness(f, -14)
    print("INFO loop: answer -> bet hard cut (held crane -> frame 0's 'SEE 4K FROM 9 FT?'); seamless check not applicable")
    # right-strip scenery that runs off the edge: the 4K line arc on the floor sweeping through during the walk end and
    # the lift (13-14.75 s) and the floor lamp's shade under the crane (15-20 s). No text, tag or counter is ever placed
    # at x > 940 (the counter sits left of the case, tags are left-anchored), so this band only exempts scenery.
    check_safe(f, scenery=((880, 1500),))
    print("     frame 0 at feed size:", thumb(f, HERE / "build/thumb_200.png"))


if __name__ == "__main__":
    maths()
    ending()
    if "--maths" not in sys.argv:
        kit()
    sys.exit(0 if summary() else 1)
