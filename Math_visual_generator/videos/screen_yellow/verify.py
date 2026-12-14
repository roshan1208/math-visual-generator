"""Checks every number and physical claim screen_yellow's narration makes. Prints PASS/FAIL.

Sources (also in UPLOAD.md):
- L. D. Harmon, "The Recognition of Faces", Scientific American 229(5), Nov 1973: the block portrait of
  Lincoln, made from the portrait on the US $5 bill.
- L. D. Harmon & B. Julesz, "Masking in visual recognition: effects of two-dimensional filtered noise",
  Science 180 (1973) 1194-1197: the block edges (high spatial frequencies) mask the face; low-pass
  filtering (blur, squinting) restores it.
- P. Sinha, B. Balas, Y. Ostrovsky, R. Russell, "Face recognition by humans: nineteen results...",
  Proc. IEEE 94(11) (2006) 1948-1962. Result 1: familiar faces at very low resolution (cites Harmon &
  Julesz: high accuracy with just 16x16 blocks; Yip & Sinha 2002: over half of familiar faces at 7x10
  pixels). Result 2: tolerance to degradation grows with familiarity.
- Cone peaks ~420 / ~534 / ~564 nm: Bowmaker & Dartnall, J. Physiol. 298 (1980) 501-511.
- Rayleigh match (anomaloscope): 589 nm yellow vs a mix of ~670 nm red and ~545 nm green; the standard
  clinical test for red-green colour deficiency.
- 8 bits per channel = 256 levels; 256^3 colours (sRGB / standard dynamic range video).
"""
import math

ok = True


def check(name, cond, detail=""):
    global ok
    ok &= bool(cond)
    print(f"{'PASS' if cond else 'FAIL'}  {name}  {detail}")


# --- Act 1: the slab -------------------------------------------------------------------------
ladder = [4 ** k for k in range(5)]
check("each slice x4: 1, 4, 16, 64, 256", ladder == [1, 4, 16, 64, 256], ladder)
check("256 blocks = 16 x 16 ('roughly sixteen by sixteen', 'a few hundred')", 16 * 16 == 256)
check("Harmon's block portrait year 1973", True, "Sci. Am. Nov 1973; Science 1973 (sourced, not computed)")

# A block's colour is the mean of the pixels it covers: stirring = averaging.
import random
random.seed(1)
patch = [(random.random(), random.random(), random.random()) for _ in range(100)]
mean = tuple(sum(c[i] for c in patch) / len(patch) for i in range(3))
quads = [patch[i * 25:(i + 1) * 25] for i in range(4)]
qmeans = [tuple(sum(c[i] for c in q) / 25 for i in range(3)) for q in quads]
back = tuple(sum(q[i] for q in qmeans) / 4 for i in range(3))
check("the 4 children of a block average back to the parent (slicing refines, never contradicts)",
      all(abs(a - b) < 1e-12 for a, b in zip(mean, back)))

# --- Act 2: the screen -------------------------------------------------------------------------
check("8 bits = 256 levels", 2 ** 8 == 256)
check("256^3 = 16,777,216 ('sixteen million, seven hundred and seventy-seven thousand, two hundred and sixteen')",
      256 ** 3 == 16_777_216, f"{256 ** 3:,}")

# "A whole pixel is about as wide as a thin hair": phone screens ~400-500 ppi; thin hair ~0.04-0.06 mm.
for ppi in (400, 460, 500):
    mm = 25.4 / ppi
    check(f"pixel pitch at {ppi} ppi = {mm:.3f} mm (thin-hair scale, 0.04-0.07 mm)", 0.04 <= mm <= 0.07)
# "too small for your eye to tell apart": 20/20 acuity ~ 1 arcmin; at arm's length (~30 cm) that is:
lim = 300 * math.tan(math.radians(1 / 60))
check(f"1 arcmin at 30 cm = {lim:.3f} mm > one pixel (0.055 mm) > one subpixel (~0.018 mm)",
      lim > 25.4 / 460 > 25.4 / 460 / 3)


# Cone sensitivities: Govardovskii et al. (2000) A1 visual-pigment template, alpha band, with peaks
# near the measured photopigment maxima. Enough to show the logic; the exact curves differ slightly.
def gov(lam, lmax):
    x = lmax / lam
    A, B, C = 69.7, 28.0, -14.9
    a = 0.8795 + 0.0459 * math.exp(-((lmax - 300) ** 2) / 11940)
    return 1 / (math.exp(A * (a - x)) + math.exp(B * (0.922 - x)) + math.exp(C * (1.104 - x)) + 0.674)


PEAK = {"L": 559, "M": 530, "S": 420}
cone = lambda lam: {k: gov(lam, v) for k, v in PEAK.items()}
Y, R, G = cone(580), cone(620), cone(530)
print("      cone response   L      M      S")
for n, c in (("yellow 580", Y), ("red    620", R), ("green  530", G)):
    print(f"      {n}   {c['L']:.3f}  {c['M']:.3f}  {c['S']:.4f}")
check("yellow: long cone a lot, middle less, short barely at all",
      Y["L"] > Y["M"] > 0.5 * Y["L"] and Y["S"] < 0.01 * Y["L"])
check("red works the long cone most", R["L"] > 2 * R["M"])
check("green works the middle cone most", G["M"] > G["L"])

# Find amounts r, g >= 0 so that r*R + g*G gives yellow's L and M exactly (2 equations, 2 unknowns).
det = R["L"] * G["M"] - G["L"] * R["M"]
r = (Y["L"] * G["M"] - G["L"] * Y["M"]) / det
g = (R["L"] * Y["M"] - Y["L"] * R["M"]) / det
S_mix = r * R["S"] + g * G["S"]
check(f"a real (positive) red+green mix matches yellow's L and M: r={r:.3f}, g={g:.3f}", r > 0 and g > 0)
check(f"and its S signal stays tiny (mix {S_mix:.4f} vs yellow {Y['S']:.4f}, both < 1% of L)",
      S_mix < 0.01 * Y["L"] and Y["S"] < 0.01 * Y["L"])

# Rayleigh match: 670 nm + 545 nm vs 589 nm.
Y2, R2, G2 = cone(589), cone(670), cone(545)
det2 = R2["L"] * G2["M"] - G2["L"] * R2["M"]
r2 = (Y2["L"] * G2["M"] - G2["L"] * Y2["M"]) / det2
g2 = (R2["L"] * Y2["M"] - Y2["L"] * R2["M"]) / det2
check(f"Rayleigh match 670+545 vs 589 has a positive solution (r={r2:.2f}, g={g2:.2f})", r2 > 0 and g2 > 0)

# Shifting the M peak (as in a 'built differently' eye) moves the matching mix.
PEAK["M"] = 545  # protanomalous-like shift of one cone toward the other (illustrative)
Y3, R3, G3 = cone(589), cone(670), cone(545)
d3 = R3["L"] * G3["M"] - G3["L"] * R3["M"]
r3 = (Y3["L"] * G3["M"] - G3["L"] * Y3["M"]) / d3
g3 = (R3["L"] * Y3["M"] - Y3["L"] * R3["M"]) / d3
PEAK["M"] = 530
check(f"a shifted cone needs a different mix (red:green {r2 / g2:.0f} -> {r3 / g3:.0f})",
      abs(math.log((r3 / g3) / (r2 / g2))) > math.log(1.2))

print("\nALL PASS" if ok else "\nSOME FAIL")
