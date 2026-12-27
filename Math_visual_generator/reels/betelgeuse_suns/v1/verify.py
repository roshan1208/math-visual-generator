"""Checks for the betelgeuse_suns reel ("Put Betelgeuse where the Sun is: does it swallow Earth?"): every number on
screen and in the caption re-derived from the sources (IAU au and solar radius, Joyce et al. 2020's 764 R_sun and the
640-900 R_sun spread, JPL orbital elements), the radius table and every counter key, the camera framing (one hero,
big), the Watch list (REELS_PLANS #63), the header text test, the ending rules (payoff place, loudest moment, no fade)
and the kit checks (cuts, onsets, format, loudness, frame 0, safe zones). The loop is an answer -> bet hard cut (the
held red giant cuts back to Orion), so the kit's seamless-loop check does not apply.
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
from make_spec import fmt_suns  # noqa: E402

SPEC = json.loads((HERE / "shots.json").read_text(encoding="utf-8"))
FRAME = json.loads((HERE / "frame.json").read_text(encoding="utf-8"))
NAME = json.loads((HERE / "reel.json").read_text())["name"]
EV = {k: t for t, k in SPEC["events"]}
DUR = SPEC["dur"]
TL = json.loads((ROOT / "three/src/shots/data/betelgeuse_suns_tl.json").read_text())
HERO = (ROOT / "three/src/shots/betelgeuse_suns_reel.tsx").read_text(encoding="utf-8")
UPLOAD = (HERE / "UPLOAD.md").read_text(encoding="utf-8") if (HERE / "UPLOAD.md").exists() else ""
KEYS = FRAME["counter"]["keys"]

# sources, typed in again here (independent of make_spec.py)
AU_KM = 149_597_870.7            # IAU 2012 Resolution B2
RSUN_KM = 695_700.0              # IAU 2015 Resolution B3 nominal solar radius
R_JOYCE = 764.0                  # Joyce et al. 2020, ApJ 902, 63: 764 +116/-62 R_sun
R_LO, R_HI = 640.0, 900.0        # the spread of published estimates the plan quotes
JPL = {"mercury": (0.38710, 0.20563), "venus": (0.72333, 0.00677), "earth": (1.00000, 0.01671),
       "mars": (1.52368, 0.09340), "jupiter": (5.20289, 0.04839)}   # JPL approximate elements (a au, e), J2000
SIMBAD = {"Betelgeuse": (88.7929, 7.4071), "Rigel": (78.6345, -8.2016), "Bellatrix": (81.2828, 6.3497), "Alnilam": (84.0534, -1.2019),
          "Saiph": (86.9391, -9.6696)}


def r_at(t):
    tb = np.array(TL["radius"])
    return 1.0 if t < tb[0, 0] else float(np.interp(t, tb[:, 0], tb[:, 1]))


def r_frame(t):
    """the radius on the frame a counter key sits on (keys are written at 60 fps frame times, rounded to 1 ms)"""
    tb = np.array(TL["radius"])
    return float(tb[int(np.argmin(np.abs(tb[:, 0] - t))), 1])


def s_at(t):
    tb = np.array(TL["scale"])
    return float(np.interp(t, tb[:, 0], tb[:, 1]))


def maths():
    au = AU_KM / RSUN_KM
    check(abs(au - 215.032) < 0.001 and abs(TL["au_rsun"] - au) < 1e-6, f"1 au = {au:.3f} solar radii (IAU au / IAU nominal R_sun)")
    # the size: beyond Mars, short of Jupiter, for every estimate
    mars_ap = JPL["mars"][0] * (1 + JPL["mars"][1]); jup_peri = JPL["jupiter"][0] * (1 - JPL["jupiter"][1])
    for r in (R_LO, R_JOYCE, R_HI):
        a = r / au
        check(mars_ap < a < jup_peri, f"{r:.0f} R_sun = {a:.2f} au: beyond Mars even at aphelion ({mars_ap:.2f} au), short of Jupiter even at perihelion ({jup_peri:.2f} au)")
    check(TL["r_final"] == R_JOYCE and abs(r_at(DUR) - R_JOYCE) < 1e-6, f"the star stops at {R_JOYCE:.0f} R_sun (Joyce et al. 2020) = {R_JOYCE / au:.2f} au")
    v = R_JOYCE ** 3
    check(round(v) == 445_943_744 and fmt_suns(v) == "446 MILLION" and KEYS[-1][1] == "446 MILLION",
          f"by volume: 764^3 = {v:,.0f} Suns -> counter ends '446 MILLION'")
    print(f"INFO  the 640-900 R_sun spread is {R_LO ** 3 / 1e6:.0f}-{R_HI ** 3 / 1e6:.0f} million Suns by volume "
          "(the plan's '260-450 million' covers 640-764 only); the reel shows 764 and says 'size estimates vary'")
    kepler = math.pi / math.sqrt(18)
    print(f"INFO  as solid balls (the orange_stack point): at most {kepler:.1%} of the volume, about {v * kepler / 1e6:.0f} million Suns")
    # the radius table: each swallow lands on its beat, monotone growth, Mars inside before the hold
    tb = np.array(TL["radius"])
    check(np.all(np.diff(tb[:, 1]) >= -1e-9), "the star only grows (radius table monotone)")
    check(abs(r_at(EV["swap"]) - 1.0) < 1e-6, f"at the swap ({EV['swap']} s) Betelgeuse is drawn the Sun's size (1 R_sun) = 1 Sun on the counter")
    for name in ("mercury", "venus", "earth"):
        want = JPL[name][0] * au
        check(abs(r_at(EV[name]) - want) < 0.05, f"the surface reaches {name.title()}'s orbit ({want:.1f} R_sun) on its beat at {EV[name]} s")
    tm = TL["t_mars"]
    check(EV["earth"] < tm < EV["full"] and abs(r_at(tm) - JPL["mars"][0] * au) < 0.5, f"Mars goes under at {tm:.2f} s (between the payoff and the full size)")
    # every counter key
    bad = [k for k in KEYS if fmt_suns(r_frame(k[0]) ** 3) != k[1]]
    check(not bad and KEYS[0][0] == EV["swap"] and KEYS[0][1] == "1", f"all {len(KEYS)} counter keys = (radius at that frame)^3, formatted; first '1' at the swap"
          + (f"; mismatches {bad[:3]}" if bad else ""))
    pay = [k for k in KEYS if k[0] <= EV["earth"] + 1e-9][-1]
    check(pay[1] == fmt_suns((JPL["earth"][0] * au) ** 3) == "9.94 MILLION", f"counter at the payoff: '{pay[1]}' (215.03^3 = {(au) ** 3:,.0f})")
    check(FRAME["counter"].get("placeholder") == "?" and all(k[0] >= EV["swap"] for k in KEYS), "before the swap the counter shows '?' (nothing to count yet)")
    rate = max(1 / (b[0] - a[0]) for a, b in zip(KEYS, KEYS[1:]) if b[0] - a[0] > 1e-6)
    check(rate <= 60.5, f"counter updates at most once a frame (peak {rate:.0f}/s)")
    # orbits drawn at true scale from the data; planets enlarged and labelled
    for n, (a, e) in JPL.items():
        check(abs(TL["orbits"][n]["a"] - a) < 1e-4, f"{n} orbit radius in the hero data {TL['orbits'][n]['a']:.5f} au = JPL {a:.5f}")
    check("TL.orbits[q.n].a" in HERO and "o.a * Math.cos" in HERO and "/ TL.au_rsun" in HERO,
          "the hero draws orbits and the star from the data in au (no hand-placed sizes)")
    # sky: Orion's main stars at their catalogue places
    sky = {s["n"]: s for s in TL["sky"]}
    off = max(math.hypot((sky[n]["ra"] - ra) * math.cos(math.radians(de)), sky[n]["dec"] - de) for n, (ra, de) in SIMBAD.items())
    check(off < 0.01, f"Orion's main stars at their J2000 catalogue positions (worst {off * 3600:.1f} arcsec off)")
    check(max(TL["sky"], key=lambda s: s["bv"] if abs(s["ra"] - 84) < 10 and abs(s["dec"]) < 12 else -9)["n"] == "Betelgeuse",
          "Betelgeuse is the reddest star in Orion (B-V 1.85)")
    # framing: one hero, big (mute test check 1), inside the safe band
    for t in (EV["earth"], EV["full"] + 0.5, EV["pullout"] - 0.1, DUR):
        d = 2 * r_at(t) / TL["au_rsun"] * s_at(t)
        check(360 <= d <= 900, f"  the star is {d:.0f} px wide at {t:.1f} s (>= a third of 1080, inside the safe band)")
    gaps = np.diff([t for t, _ in SPEC["events"]] + [DUR])
    check(15 <= DUR <= 22 and gaps.max() <= 3.0, f"length {DUR:.0f} s; an event every {gaps.min():.1f}-{gaps.max():.1f} s")
    watch()
    if UPLOAD:
        for s_ in ("764", "Joyce", "446 million", "estimates vary", "by volume", "3.55 au", "Mars", "Jupiter", "215", "solid"):
            check(s_ in UPLOAD, f"UPLOAD.md quotes {s_}")


def watch():
    """REELS_PLANS #63 Watch list + the header text test."""
    foot = re.search(r"BS_FOOT = '([^']+)'", HERO).group(1)
    note = re.search(r"BS_NOTE = '([^']+)'", HERO).group(1)
    foot_y = int(re.search(r"FOOT_Y = (\d+)", HERO).group(1))
    counter_bottom = 236 + 2 * 82 * 1.04 + 16 + 72 * 1.12          # frame.tsx: header top, 2 lines, gap, counter digits
    check("estimates vary" in foot and 0 <= foot_y - counter_bottom <= 40, f"Watch: '{foot}' sits right under the counter (y {foot_y}, counter ends ~{counter_bottom:.0f})")
    check("by volume" in foot and FRAME["counter"]["label"] == "SUNS INSIDE", "Watch: counted by volume, said on screen (orange_stack's honesty choice: R^3, not solid balls)")
    check("ORBITS TO SCALE" in note and "PLANETS ENLARGED" in note, f"Watch: true-scale orbits, planets enlarged and labelled ('{note}')")
    bg = SPEC["bg"].lstrip("#"); r, g, b = (int(bg[i:i + 2], 16) for i in (0, 2, 4))
    check(SPEC["look"] != "solar_cutaway" and r > g and r > b and not re.search(r"from '[^']*orange|staticFile\([^)]*(orange|os_)|oranges|market|fruit", HERO, re.I),
          "Watch: unlike orange_stack (own look red_giant, red-black deep space, no oranges/market/halved Sun)")
    hdr = [h[1].replace("\n", " ").replace("*", "") for h in FRAME["header"]]
    words = [len(h.split()) for h in hdr]
    check(max(words) <= 6, f"text test: headers {words} words (<= 6): " + " -> ".join(hdr))
    check("BETELGEUSE" in hdr[0] and "SUN" in hdr[0], "text test: the bet names who (Betelgeuse) and where (the Sun's place)")
    check("SWALLOW" in hdr[1] and "EARTH" in hdr[1] and "SWALLOW" in hdr[2] and "EARTH" in hdr[2] and FRAME["header"][2][0] == EV["earth"],
          "text test: the answer reuses the question's words (DOES IT SWALLOW EARTH? -> IT SWALLOWS EARTH!) at the payoff")
    check(not any(re.search(r"[0-9→≈/]|km|au\b", h, re.I) for h in hdr), "text test: no numbers, arrows or units in the headers")
    labs = re.findall(r"color = INK, size = (\d+)\)", HERO) + re.findall(r"fontSize: (\d+) \* k, letterSpacing: 4 \* k, color: '#FFB08A'", HERO)
    check(all(int(x) >= 60 for x in labs) and len(labs) >= 2, f"text test: story labels (planets, THE SUN, BETELGEUSE) {sorted(set(int(x) for x in labs))} px (>= 60)")


def ending():
    pay = EV["earth"]
    check(0.6 <= pay / DUR <= 0.8 and EV["pullout"] - pay >= 2.0, f"payoff at {pay} s ({pay / DUR:.0%}), held {EV['pullout'] - pay:.1f} s before the pull-out")
    import soundfile as sf
    x, sr = sf.read(HERE / "build/audio_b.wav")
    x = x.mean(1) if x.ndim > 1 else x
    db = lambda a, b: 20 * math.log10(np.sqrt((x[int(a * sr):int(b * sr)] ** 2).mean()) + 1e-12)
    peak = max(db(t, t + 0.5) for t in np.arange(0, DUR - 0.5, 0.25))
    check(abs(db(pay, pay + 0.5) - peak) < 1.5, f"the payoff is the loudest moment ({db(pay, pay + 0.5):.1f} vs peak {peak:.1f} dB)")
    body, last = db(2.0, 11.5), db(DUR - 1, DUR)
    check(last >= body - 8.0, f"the last second ({last:.1f} dB) still rings the B-major choir (build-up {body:.1f} dB): no fade-out")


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
    # the star's corona and Jupiter's orbit are scenery that may run past the right edge while the star is big;
    # 0-2.5 s: Orion's legs (Rigel at ~(930, 1580) with its spikes, Saiph) sit in the bottom band: sky scenery, no text
    # (scanned 2026-12-27: after 2.5 s the bottom band peaks at 7/255)
    check_safe(f, scenery=((700, 1500),), floor=((0.0, 2.5),))
    print("     loop: answer -> bet cut (the held red giant cuts back to Orion), REEL_CARD loop types")
    print("     frame 0 at feed size:", thumb(f, HERE / "build/thumb_200.png"))


if __name__ == "__main__":
    maths()
    if "--maths" not in sys.argv:
        ending()
        kit()
    summary()
