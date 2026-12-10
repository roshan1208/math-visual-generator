"""Every number the planets-gap narration states, checked (NASA planetary fact sheets, mean diameters)."""
EARTH_R, MOON_R = 6371.0, 1737.4
D = {"Mercury": 4879, "Venus": 12104, "Mars": 6779, "Jupiter": 139822,
     "Saturn": 116464, "Uranus": 50724, "Neptune": 49244}  # 2 x volumetric mean radius, km
EQ = {"Mercury": 4879, "Venus": 12104, "Mars": 6792, "Jupiter": 142984,
      "Saturn": 120536, "Uranus": 51118, "Neptune": 49528}  # equatorial, the worst case
MEAN_DIST, PERIGEE, APOGEE = 384400.0, 363300.0, 405500.0  # centre to centre, km (typical)

GAP = MEAN_DIST - EARTH_R - MOON_R
GAP_FAR = APOGEE - EARTH_R - MOON_R
TOTAL = sum(D.values())

checks = []
def check(name, ok, detail):
    checks.append(ok)
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {detail}")

check("about thirty Earths fit in the gap", 29 <= GAP / (2 * EARTH_R) <= 31, f"{GAP / (2 * EARTH_R):.1f}")
check("surface to surface: about 376,000 km", abs(GAP - 376000) < 1000, f"{GAP:,.0f} km")
small = D["Mercury"] + D["Venus"] + D["Mars"]
check("Mercury+Venus+Mars use about six percent", 0.055 <= small / GAP <= 0.065, f"{small / GAP:.1%}")
check("Venus is almost Earth's twin", 0.9 < D["Venus"] / (2 * EARTH_R) < 1.0, f"{D['Venus'] / (2 * EARTH_R):.2f} Earths")
check("Mars is about half Earth's size", 0.5 <= D["Mars"] / (2 * EARTH_R) < 0.56, f"{D['Mars'] / (2 * EARTH_R):.2f}")
check("Jupiter is eleven Earths wide", round(D["Jupiter"] / (2 * EARTH_R)) == 11, f"{D['Jupiter'] / (2 * EARTH_R):.2f}")
check("Neptune: forty-nine thousand km wide", 49000 <= D["Neptune"] < 50000, f"{D['Neptune']:,}")
left = GAP - (TOTAL - D["Neptune"])
check("at the average distance Neptune is about 4,000 km too big", 3000 < D["Neptune"] - left < 4500, f"room {left:,.0f}, short {D['Neptune'] - left:,.0f}")
check("orbit swings by more than 40,000 km a month", APOGEE - PERIGEE > 40000, f"{APOGEE - PERIGEE:,.0f}")
check("all seven: about 380,000 km of planet", abs(TOTAL - 380000) < 1000, f"{TOTAL:,}")
spare = GAP_FAR - TOTAL
check("near the farthest point they fit, thousands of km to spare", spare > 2000, f"spare {spare:,.0f} km")
spare_eq = GAP_FAR - sum(EQ.values())
check("...even with equatorial (widest) diameters", spare_eq > 2000, f"spare {spare_eq:,.0f} km")
print(f"fits whenever centre distance > {TOTAL + EARTH_R + MOON_R:,.0f} km")
print("ALL CHECKS PASSED" if all(checks) else "SOME CHECKS FAILED")
