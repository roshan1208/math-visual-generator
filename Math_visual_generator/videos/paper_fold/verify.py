"""Every number the paper-folding narration states, checked."""
import math

T = 0.1e-3                 # sheet thickness (m): ordinary 80 gsm copy paper
h = lambda n: T * 2 ** n
MOON = 384_400e3           # mean Earth–Moon distance (m)
AU = 149.6e9
UNIVERSE = 8.8e26          # observable universe diameter (m), ~93 billion ly
A4 = 0.210 * 0.297

checks = []
def check(name, ok, detail):
    checks.append(ok)
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {detail}")

def first(limit):
    return next(n for n in range(200) if h(n) > limit)

check("42 folds reach the Moon", h(41) < MOON < h(42), f"h(41) = {h(41)/1e3:,.0f} km, h(42) = {h(42)/1e3:,.0f} km")
check("'four hundred and forty thousand km'", abs(h(42) / 1e3 - 440_000) < 1_000, f"{h(42)/1e3:,.0f} km")
check("the last fold is half the distance", abs((h(42) - h(41)) / h(42) - 0.5) < 1e-12, f"+{(h(42)-h(41))/1e3:,.0f} km")
check("1, 2, 3 folds: 2, 4, 8 layers", [2 ** n for n in (1, 2, 3)] == [2, 4, 8], "2ⁿ")
check("7 folds ≈ a notebook (1–1.5 cm)", 0.010 < h(7) < 0.015, f"{h(7)*1e3:.1f} mm")
check("adding one sheet per fold: ~4 mm after 42", abs(43 * T * 1e3 - 4.3) < 1e-9, f"{43 * T * 1e3:.1f} mm")
check("10 folds ≈ 10 cm", abs(h(10) - 0.10) < 0.005, f"{h(10)*100:.2f} cm")
check("14 folds ≈ a person", 1.5 < h(14) < 1.8, f"{h(14):.2f} m")
check("23 is the first fold past the Burj Khalifa (828 m)", first(828) == 23, f"{h(23):.0f} m")
check("27 is the first fold past Everest (8,849 m) and jets (~11 km)", first(8_849) == 27 and h(27) > 12_000, f"{h(27)/1e3:.1f} km")
check("30 is the first fold past the Kármán line (100 km)", first(100e3) == 30, f"{h(30)/1e3:.0f} km")
check("32 folds pass the ISS (~420 km)", h(31) < 420e3 < h(32), f"{h(32)/1e3:.0f} km")
ratio = MOON / h(32)
check("the Moon is then ~900× farther", 850 < ratio < 950, f"×{ratio:.0f}")
check("10 more folds multiply by more than that", 2 ** 10 > ratio, f"2¹⁰ = {2**10}")
w = math.sqrt(A4 / 2 ** 42)
check("footprint at 42 folds narrower than a bacterium (~1 µm)", w < 0.5e-6, f"{w*1e6:.2f} µm square")
check("51 is the first fold past the Sun", first(AU) == 51, f"{h(51)/1e9:.0f} million km")
check("103 is the first fold wider than the observable universe", first(UNIVERSE) == 103, f"{h(103):.2e} m")
check("on a decade dial each fold is the same step (log10 2)", all(abs(math.log10(h(n+1)/h(n)) - math.log10(2)) < 1e-12 for n in range(103)), f"{math.log10(2):.3f} decade per fold")
check("42 folds = 12.6 decades above 0.1 mm", abs(math.log10(h(42)/T) - 12.64) < 0.01, f"{math.log10(h(42)/T):.2f}")
print("ALL CHECKS PASSED" if all(checks) else "SOME CHECKS FAILED")
