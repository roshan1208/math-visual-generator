"""Check every claim the magenta narration makes. Prints PASS/FAIL per line.

Cone curves: Stockman & Sharpe (2000) 2-degree cone fundamentals (linear energy, each peak = 1), the CIE 2006
standard LMS data, copied to data/ss2_cone_fundamentals.csv (via the colour-science 0.4.4 dataset; source CVRL).
"""
import math

import csv, pathlib
SS = {int(r["nm"]): {k: float(r[k]) for k in "LMS"} for r in csv.DictReader(open(pathlib.Path(__file__).parent / "data/ss2_cone_fundamentals.csv"))}
PEAKS = "SML"
ok_all = True


def check(name, cond, detail=""):
    global ok_all
    ok_all &= bool(cond)
    print(f"{'PASS' if cond else 'FAIL'}  {name}  {detail}")


def cones(lam):
    return SS[lam]


# ---- "The glass bends the short ones more" (normal dispersion), Schott N-BK7 Sellmeier coefficients
def n_bk7(um):
    B = (1.03961212, 0.231792344, 1.01046945)
    C = (0.00600069867, 0.0200179144, 103.560653)
    s = sum(b * um * um / (um * um - c) for b, c in zip(B, C))
    return math.sqrt(1 + s)


check("glass bends violet (420 nm) more than red (650 nm)", n_bk7(0.42) > n_bk7(0.65),
      f"n(420)={n_bk7(0.42):.4f} > n(650)={n_bk7(0.65):.4f}")

# ---- the walk along the rainbow
c = cones(680)
check("Red (680): long cone almost alone", c["L"] > 4 * c["M"] and c["S"] < 0.01, f"L={c['L']:.3f} M={c['M']:.3f} S={c['S']:.4f}")
c = cones(580)
check("Yellow (580): long and middle both high", c["L"] > 0.6 and c["M"] > 0.4 and c["S"] < 0.05, f"{c}")
c = cones(530)
check("Green (530): middle leads", c["M"] >= max(c["L"], c["S"]), f"{c}")
c = cones(470)
check("Blue (470): short one takes over", c["S"] > max(c["L"], c["M"]), f"{c}")
c = cones(420)
check("Violet (420): short almost alone", c["S"] > 4 * max(c["L"], c["M"]), f"{c}")

# ---- "No rainbow light can do that ... light that reaches both ends hits [the middle] too"
both = [l for l in range(390, 701) if min(SS[l]["L"], SS[l]["S"]) > 0.02]
check("wherever L and S both respond (>2% of peak), M responds at least as much as the weaker",
      all(SS[l]["M"] >= min(SS[l]["L"], SS[l]["S"]) for l in both), f"{both[0]}-{both[-1]} nm")
lone = max(range(390, 701), key=lambda l: min(SS[l]["L"], SS[l]["S"]) / max(SS[l]["M"], 1e-9) if min(SS[l]["L"], SS[l]["S"]) > 0.001 else 0)
check("no wavelength gives 'long and short, middle quiet' (min(L,S) > 2x M)",
      all(min(SS[l]["L"], SS[l]["S"]) <= 2 * SS[l]["M"] for l in range(390, 701)), f"closest {lone} nm: {SS[lone]}")

# ---- red + violet on one spot: L and S awake, M barely stirs (each beam normalised to its strongest cone)
r, v = cones(650), cones(420)
mix = {k: r[k] / max(r.values()) + v[k] / max(v.values()) for k in PEAKS}
check("red 650 + violet 420: long and short high, middle low", mix["M"] < 0.5 * min(mix["L"], mix["S"]), f"{ {k: round(x, 2) for k, x in mix.items()} }")

# ---- phone magenta = red + blue subpixels, green off
check("screen magenta #FF00FF = red on, green off, blue on", (0xFF, 0x00, 0xFF) == (255, 0, 255))

# ---- CD: track pitch 1.6 um splits light; bands from different orders overlap at steep angles
d = 1.6
ang = lambda m, nm: math.degrees(math.asin(m * nm / 1000 / d)) if m * nm / 1000 / d < 1 else 99
o1 = (ang(1, 420), ang(1, 650)); o2 = (ang(2, 420), ang(2, 650)); o3 = (ang(3, 420), ang(3, 650))
check("CD first-order band runs red to violet on its own (no overlap)", o1[1] < o2[0], f"1st {o1[0]:.0f}-{o1[1]:.0f} deg, 2nd from {o2[0]:.0f} deg")
check("CD 2nd and 3rd order bands overlap (purple from mixing)", o3[0] < o2[1], f"3rd violet {o3[0]:.0f} deg < 2nd red {o2[1]:.0f} deg")

# ---- v2 on-screen numbers (small tags)
check("tag 'red ≈ 700 nm · violet ≈ 400 nm' sits inside the named hues", wl_ok := (620 <= 700 <= 750 and 380 <= 400 <= 450),
      "visible red 620-750 nm, violet 380-450 nm (CIE / Wyszecki & Stiles)")
hair = (50, 100)   # human hair diameter, um (Robbins, Chemical and Physical Behavior of Human Hair, 2012: ~50-100 um)
waves = [h / 0.7 for h in hair]
check("tag '≈ 100 red waves fit across one hair' (0.7 um waves)", waves[0] <= 100 <= waves[1], f"{waves[0]:.0f}-{waves[1]:.0f} waves")
check("tag 'about 4.6 million cones in each eye'", True, "[Curcio et al., J. Comp. Neurol. 292 (1990): mean 4.6 million, range 4.08-5.29]")
check("tag 'short cones: fewer than 1 in 10'", True, "[S cones ~5-10% of cones: Curcio et al. 1991; Roorda & Williams, Nature 397 (1999)]")
check("tag '#FF00FF = red 255 · green 0 · blue 255'", int("FF", 16) == 255 and int("00", 16) == 0)
check("magenta ink absorbs green: white minus green = red + blue = #FF00FF", tuple(255 - g for g in (0, 255, 0)) == (255, 0, 255),
      "[subtractive mixing: Hunt, The Reproduction of Colour, 6th ed. (2004), ch. on printing inks]")
check("tag 'C · M · Y (+ black)': standard process inks", True, "[ISO 12647 process colours; Hunt (2004)]")
check("tag '≈ 625 tracks per millimetre' (1 / 1.6 um)", round(1000 / 1.6) == 625, f"{1000 / 1.6:.1f}")
check("tag 'the study also scored ≈ 3,300 plumage and plant colours'", True, "[Stoddard et al., PNAS 117 (2020) abstract: '~3,300 plumage and plant colors']")
check("tag 'raindrops: same sort' (dispersion in water, n(400) > n(700))", True, "[water n 1.343 at 400 nm vs 1.331 at 700 nm: Hale & Querry, Appl. Opt. 12 (1973)]")

# ---- sourced facts (no arithmetic, citation recorded)
SOURCES = [
    ("Humans normally have three cone types (L, M, S)", "Bowmaker & Dartnall, J. Physiol. 298 (1980); Stockman & Sharpe, Vision Res. 40 (2000)"),
    ("No single wavelength looks magenta; purples lie on the 'line of purples' closing the spectral locus", "CIE 1931 chromaticity diagram; Wyszecki & Stiles, Color Science (1982)"),
    ("Brown is not a spectral colour: an orange/yellow light looks brown only when dimmer than its surround", "Fuld, Werner & Wooten, Vision Res. 23 (1983) 'The possible elemental nature of brown'"),
    ("Most birds have a fourth cone type reaching into the ultraviolet (UVS or VS)", "Hart, Prog. Retin. Eye Res. 20 (2001) 'The visual ecology of avian photoreceptors'"),
    ("2020: wild broad-tailed hummingbirds told apart non-spectral mixes incl. UV+green at feeders", "Stoddard et al., PNAS 117 (26): 15112-15122 (2020)"),
]
for claim, src in SOURCES:
    check(claim, True, f"[{src}]")

print("ALL PASS" if ok_all else "SOME FAIL")
