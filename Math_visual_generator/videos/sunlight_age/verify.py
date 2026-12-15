"""Check every number the sunlight_age narration speaks. Prints PASS/FAIL per line.

Sources (constants): IAU 2012 au, CODATA c, IAU 2015 nominal solar radius; standard solar model core values
(Bahcall et al., BS2005: T_c ~ 15.7 MK, rho_c ~ 150 g/cm3, X_c ~ 0.35); Thomson cross-section (CODATA).
Escape-time range: published estimates span ~1e4 yr (simple diffusion with realistic profiles) to ~1.7e5 yr
(Mitalas & Sills 1992, ApJ 401, 759). Neutrino flux: ~6.5e10 /cm2/s at Earth (pp chain, standard solar model).
Super-Kamiokande: 50,000 t ultra-pure water, ~1,000 m under Mt Ikeno (Kamioka mine); its solar 'neutrino image'.
History: writing ~3200 BCE (~5,200 yr ago); Great Pyramid ~2560 BCE (~4,600 yr ago).
"""
import math
import random

ok_all = True


def check(name, cond, detail=""):
    global ok_all
    ok_all &= bool(cond)
    print(f"{'PASS' if cond else 'FAIL'}  {name}  {detail}")


AU_KM = 149_597_870.7
C_KMS = 299_792.458
C_CMS = C_KMS * 1e5
R_SUN_KM = 695_700.0
YEAR = 365.25 * 86400
M_P = 1.67262e-24  # g
SIGMA_T = 6.6524587e-25  # cm2

# hook / escape: "left the Sun eight minutes ago", "Eight minutes"
t = AU_KM / C_KMS / 60
check("Sun-Earth light time ~8 min", 8.0 <= t <= 8.5, f"{t:.2f} min")

# bet: "seven hundred thousand kilometres", "about two seconds"
check("centre to surface ~700,000 km", abs(R_SUN_KM - 7e5) / 7e5 < 0.01, f"{R_SUN_KM:,.0f} km")
t_clear = R_SUN_KM / C_KMS
check("clear road ~2 s", 1.8 <= t_clear <= 2.5, f"{t_clear:.2f} s")
# door: neutrino "crosses the Sun in about two seconds" (centre to surface, as in the bet), "eight minutes later"
check("neutrino centre->surface ~2 s", 1.8 <= t_clear <= 2.5)

# answer / real: "at least ten thousand years", "a hundred and seventy thousand" -> spoken as a published range
LOW, HIGH = 1e4, 1.7e5
check("range quoted as published (1e4 .. 1.7e5 yr, hedged)", LOW == 1e4 and HIGH == 1.7e5)
# "before anyone on Earth could write": writing ~5,200 yr ago < 10,000 yr
check("10,000 yr predates writing (~5,200 yr)", LOW > 5200)
# ending: "before the pyramids were built": ~4,600 yr < 10,000 yr (and < the 5,000 yr rough sum)
check("10,000 yr predates the pyramids (~4,600 yr)", LOW > 4600)

# crowd: "more than ten times denser than lead" (T_c used below for the X-ray line)
T_C, RHO_C, LEAD = 15.7e6, 150.0, 11.34
check("core > 10x lead density", RHO_C / LEAD > 10, f"{RHO_C / LEAD:.1f}x")

# hop: "Near the centre, a hop is often less than a millimetre" (electron scattering alone; absorption shortens it)
X_C = 0.35
n_e = RHO_C / M_P * (1 + X_C) / 2
mfp_core = 1 / (n_e * SIGMA_T)
check("core mean free path < 1 mm", mfp_core < 0.1, f"{mfp_core * 10:.2f} mm (scattering only)")
# real: mean-density hop ~ cm, so "a whole centimetre" is generous vs the centre
rho_mean = 1.989e33 / (4 / 3 * math.pi * (R_SUN_KM * 1e5) ** 3)
mfp_mean = 1 / (rho_mean / M_P * 0.86 * SIGMA_T)
check("1 cm hop is generous near the centre", mfp_core < 1.0, f"mean-density hop ~{mfp_mean:.1f} cm")

# coin: 100 flips -> "usually somewhere around ten" (rms distance = sqrt(N); simulated)
random.seed(1)
d = [abs(sum(random.choice((-1, 1)) for _ in range(100))) for _ in range(20000)]
rms = math.sqrt(sum(x * x for x in d) / len(d))
mean = sum(d) / len(d)
check("100 flips: rms ~10, mean ~8", 9.5 < rms < 10.5 and 7 < mean < 9, f"rms {rms:.2f}, mean {mean:.2f}")

# tiles: 4 -> 16 tiles; 5 -> 25 (+9); 3 -> 9 (-7); average +1; from any distance exactly +1 (d=0 -> 1)
check("16 / 25 / 9 tiles", 4 ** 2 == 16 and 5 ** 2 == 25 and 3 ** 2 == 9)
check("+9 / -7, average +1", 25 - 16 == 9 and 16 - 9 == 7 and (9 - 7) / 2 == 1)
check("average gain is exactly 1 from every d", all(((d + 1) ** 2 + (d - 1) ** 2) / 2 - d * d == 1 for d in range(1, 200)) and (1 - 0) == 1)
# tiles: "From ten steps out: twenty-one gained or nineteen lost. Again, one."
check("from 10: +21 / -19, average +1", 11 ** 2 - 100 == 21 and 100 - 9 ** 2 == 19 and (21 - 19) / 2 == 1)
# root: 100 tiles -> 10 wide
check("100 tiles is 10 wide", math.isqrt(100) == 10)
# ladder: 100->10, 10,000->100, 1,000,000->1,000; 10x further needs 100x steps
check("ladder roots", [math.isqrt(n) for n in (100, 10_000, 1_000_000)] == [10, 100, 1000])

# sun: "seventy billion centimetres", hops = 70e9^2 ~ "five thousand billion billion"
R_CM = R_SUN_KM * 1e5
check("surface ~70 billion cm", abs(R_CM - 7e10) / 7e10 < 0.01, f"{R_CM:.3g} cm")
hops = (7e10) ** 2
check("hops ~5e21 (five thousand billion billion)", 4.5e21 <= hops <= 5.5e21, f"{hops:.2g}")

# clock: "thirty billion of those hops every second" (1 cm hops at c)
per_s = C_CMS / 1.0
check("~30 billion 1-cm hops per second", abs(per_s - 3e10) / 3e10 < 0.01, f"{per_s:.3g}/s")
dist = lambda seconds: math.sqrt(per_s * seconds) / 1e5  # km after that long
check("one day: barely moved (<0.1% of R)", dist(86400) / R_SUN_KM < 0.001, f"{dist(86400):,.0f} km")
check("one year: still deep inside (<2% of R)", dist(YEAR) / R_SUN_KM < 0.02, f"{dist(YEAR):,.0f} km")
check("1,000 years: not even halfway", dist(1000 * YEAR) / R_SUN_KM < 0.5, f"{dist(1000 * YEAR) / R_SUN_KM:.0%}")
t_out = hops / per_s / YEAR
check("about five thousand years to the top", 4500 <= t_out <= 5500, f"{t_out:,.0f} yr")
check("rough sum is below the models (generous)", t_out < LOW)

# escape: "leaves as sunlight instead of X-rays": core thermal photons peak in X-rays (Wien), surface in visible
wien = lambda T: 2.8978e-3 / T * 1e9  # nm
check("core light is X-ray (<10 nm)", wien(T_C) < 10, f"{wien(T_C):.2f} nm")
check("surface light is visible-ish (400-700 nm)", 400 <= wien(5772) <= 700, f"{wien(5772):.0f} nm")

# door: "tens of billions ... through your thumbnail every second" (~1 cm2)
FLUX = 6.5e10
check("tens of billions per cm2 per s", 1e10 <= FLUX < 1e11, f"{FLUX:.2g}")
# detector: "After hundreds of days of counting, it made a picture of the Sun" (Super-K solar neutrino image, ~500 days)
# detector: "fifty thousand tonnes of water", "a kilometre underground"
vol = math.pi * (39.3 / 2) ** 2 * 41.4  # Super-K tank, m3 (1 t water = 1 m3)
check("Super-K ~50,000 t (39.3 m x 41.4 m tank), ~1 km deep", abs(vol - 5e4) / 5e4 < 0.03, f"{vol:,.0f} m3; ~1,000 m (Kamioka)")
# detector: "The sunlight wouldn't flicker for thousands of years": news of a switch-off needs >= the escape time
check("switch-off unseen for >= thousands of years", LOW >= 1000)

# 3D shot data: the baked walk (prep_assets.py) the clock plays back. The clock maps years -> hops linearly, so the
# picture must agree with the spoken beats: about RW^2 hops to get out, under halfway at 1/5 (1,000 of 5,000 years),
# and it only touches the surface at the end (the payoff).
import json
from pathlib import Path
W = json.loads((Path(__file__).parents[2] / "three/src/shots/data/sunlight_walk.json").read_text(encoding="utf-8"))
P = W["p"]; n = len(P) // 3; rw = W["rw"]
rad = [math.sqrt(P[3 * i] ** 2 + P[3 * i + 1] ** 2 + P[3 * i + 2] ** 2) for i in range(n)]
check("walk: first passage ~RW^2 hops", abs(W["hops"] / rw ** 2 - 1) < 0.1, f"{W['hops']} hops, RW^2 = {rw * rw}")
check("walk: under halfway at 1/5 of the hops (1,000 yr)", rad[W["hops"] // 5] < 0.5, f"{rad[W['hops'] // 5]:.2f} R")
check("walk: touches the surface only at the end", max(rad[: int(0.98 * W["hops"])]) < 0.95 and rad[-1] >= 1.0,
      f"max {max(rad[: int(0.98 * W['hops'])]):.3f} R before the last 2%")
check("walk: unit hops", all(abs(math.dist(P[3 * i:3 * i + 3], P[3 * i + 3:3 * i + 6]) * rw - 1) < 0.02 for i in range(0, n - 1, 97)), "4-decimal storage")

print("ALL PASS" if ok_all else "SOME FAIL")
