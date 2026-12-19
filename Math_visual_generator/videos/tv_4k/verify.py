"""Check every number the tv_4k narration states. Prints PASS/FAIL per claim.

Eye limits: Ashraf, Chapiro & Mantiuk, Nature Communications 2025 (doi 10.1038/s41467-025-64679-2); Cambridge release:
"For greyscale images viewed straight on, the average was 94 PPD ... red and green 89 PPD ... yellow and violet 53 PPD";
"The widely accepted 20/20 vision standard ... suggests ... 60 pixels per degree"; sliding display moved toward/away.
Pixel angle is taken at the screen centre, on axis (the strictest pixel: edge pixels look smaller), so every
"invisible" distance below is conservative.
"""
import math

ok = True


def check(name, cond, detail=""):
    global ok
    ok &= bool(cond)
    print(("PASS " if cond else "FAIL ") + name + (f"  ({detail})" if detail else ""))


EYE, EYE_RG, EYE_YV, OLD = 94, 89, 53, 60           # pixels per degree
FT, INCH = 0.3048, 0.0254
SOFA = 9 * FT                                       # "about nine feet"


def width(diag_in):                                 # 16:9 screen width in metres
    return diag_in * INCH * 16 / math.hypot(16, 9)


def ppd(pitch, d):                                  # centre pixels per degree at distance d
    return 1 / math.degrees(2 * math.atan(pitch / 2 / d))


def line(pitch, eye=EYE):                           # distance where one pixel = one net hole
    return pitch / 2 / math.tan(math.radians(1 / eye) / 2)


W55 = width(55)
p4k, pfhd = W55 / 3840, W55 / 1920

check("4K = four times the pixels of Full HD", 3840 * 2160 == 4 * 1920 * 1080)
check("eight million pixels", 7.9e6 < 3840 * 2160 < 8.5e6, 3840 * 2160)
check("9 ft is under three metres (normal living room, Cambridge example 2.5 m)", 2.5 <= SOFA < 3, f"{SOFA:.2f} m")
check("4K pixel on a 55-inch: about a third of a millimetre", 0.30e-3 < p4k < 0.35e-3, f"{p4k*1e3:.3f} mm")

thumb = math.degrees(2 * math.atan(0.02 / 2 / 0.60))
check("thumb (~2 cm) at arm's length (~60 cm) covers about two degrees", 1.6 < thumb < 2.3, f"{thumb:.2f} deg")

check("20/20 = one sixtieth of a degree = 60 per degree", OLD == 60)
fhd = ppd(pfhd, SOFA)
check("at 9 ft, 60/deg net is coarser than Full HD pixels", fhd > OLD, f"Full HD {fhd:.1f} ppd")
check("'Case closed' is the false victory: Full HD already beyond 20/20", fhd > OLD)
check("94 is about half again as sharp as 60", 1.45 < EYE / OLD < 1.65, f"{EYE/OLD:.2f}")
check("at 9 ft, 94/deg is enough to see past Full HD", EYE > fhd)

k4 = ppd(p4k, SOFA)
check("4K pixels arrive at about 150 per degree from the sofa", 145 <= k4 <= 155, f"{k4:.1f}")
per_hole = (k4 / EYE) ** 2
check("each hole swallows about two and a half pixels", 2.3 <= per_hole <= 2.8, f"{per_hole:.2f}")
kept = (EYE / k4) ** 2
check("throw away six in ten pixels: eye keeps ~40%", 0.35 <= kept <= 0.45, f"keep {kept:.1%}")
equiv = 3840 * EYE / k4
check("re-render width at the eye's limit (for the switch-off shot)", 2300 < equiv < 2560,
      f"{equiv:.0f} x {equiv*9/16:.0f} px, below 1440p's 2560")
check("eye keeps the detail of about three million pixels", 2.8e6 < kept * 3840 * 2160 < 3.5e6,
      f"{kept*3840*2160/1e6:.2f} M")
check("more than half of the detail never makes it (hook)", kept < 0.5)

l55 = line(p4k)
check("55-inch 4K line at about five and a half feet", 5.3 < l55 / FT < 5.8, f"{l55:.2f} m = {l55/FT:.2f} ft")
check("sofa is nowhere near the 4K line", SOFA - l55 > 0.9, f"{SOFA - l55:.2f} m past it")

check("yellow-violet 53/deg is blurrier than black-white 94", EYE_YV < EYE)
check("4:2:0 colour = a quarter of the pixels, = Full HD on a 4K frame",
      (3840 // 2) * (2160 // 2) * 4 == 3840 * 2160 and (3840 // 2, 2160 // 2) == (1920, 1080))
check("even Full HD colour is finer than 53/deg at the sofa", fhd > EYE_YV)

l75 = line(width(75) / 3840)
check("75-inch 4K line at about seven and a half feet", 7.3 < l75 / FT < 7.9, f"{l75:.2f} m = {l75/FT:.2f} ft")

ratio_4k = line(1.0 / 3840)                         # distance / width at the 4K line
check("rule: distance/width above about 1.5 puts 4K past the eye (true line ~1.4, so 1.5 is safe)",
      ratio_4k < 1.5, f"4K line at {ratio_4k:.2f} widths")
check("our sofa scores more than two", SOFA / W55 > 2, f"{SOFA/W55:.2f}")

# Extra (not spoken): other lines in widths, for the description / chart
print(f"info: 1440p line {line(1/2560):.2f} widths, Full HD line {line(1/1920):.2f} widths;"
      f" 55in: 1440p {line(W55/2560)/FT:.1f} ft, Full HD {line(W55/1920)/FT:.1f} ft")
print("ALL PASS" if ok else "SOME FAIL")

# Thumb-ruler pictures (fresh-eyes fixes)
THUMB = 2.0
check("20/20: a hundred and twenty holes across the thumb", OLD * THUMB == 120)
check("94/deg: nearly two hundred across the thumb", 180 <= EYE * THUMB < 200, EYE * THUMB)
check("4K from the sofa: thumb hides about three hundred pixels across", 280 <= k4 * THUMB <= 320, f"{k4*THUMB:.0f}")
check("each hole about one and a half pixels wide", 1.5 <= k4 / EYE <= 1.7, f"{k4/EYE:.2f}")
check("two or three pixels per hole", 2 <= per_hole <= 3, f"{per_hole:.2f}")
check("rebuild with four pixels in every ten", abs(kept - 0.4) < 0.03, f"{kept:.3f}")
check("53 is barely half of 94", 0.5 <= EYE_YV / EYE < 0.6, f"{EYE_YV/EYE:.2f}")
check("4:2:0 = one colour per 2x2 block of four", 2 * 2 == 4)
print("ALL PASS (incl. thumb ruler)" if ok else "SOME FAIL")
