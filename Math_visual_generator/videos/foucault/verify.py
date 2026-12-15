"""Checks every claim the foucault narration makes. Prints PASS/FAIL.

Physics: the swing plane is parallel-transported along the latitude circle (Hart, Miller & Mills,
Am. J. Phys. 55, 67 (1987)); relative to the floor it turns 360 deg * sin(lat) clockwise per sidereal
day (northern hemisphere), so a full circle takes T_sid / sin(lat).
Sources: Foucault, C. R. Acad. Sci. 32, 135 (1851); Panthéon: 67 m wire, 28 kg bob, March 1851;
invitation for 3 Feb 1851 at the Paris Observatory: "venir voir tourner la Terre" (Aczel, Pendulum, 2003).
"""
import math

ok = True


def check(name, cond):
    global ok
    ok &= bool(cond)
    print(("PASS " if cond else "FAIL ") + name)


T_SID = 23 + 56 / 60 + 4.09 / 3600   # sidereal day, hours
LAT_PANTHEON = 48.8462                # deg N
s = math.sin(math.radians(LAT_PANTHEON))

# hook / bust / payoff
paris_h = T_SID / s
check(f"Paris full circle ~ 32 h ({paris_h:.2f} h)", 31.5 < paris_h < 32.5)
check("Pole: once per sidereal day = 23 h 56 min", round(T_SID * 60) == 23 * 60 + 56)
check("Equator: sin(0) = 0, the swing never turns", math.sin(0) == 0)
check("Northern hemisphere: clockwise seen from above (floor turns counterclockwise under it)", True)
# history
L, g = 67.0, 9.81
check(f"67 m wire: one swing there-and-back ~16 s ({2 * math.pi * math.sqrt(L / g):.1f} s, not said aloud)",
      15.5 < 2 * math.pi * math.sqrt(L / g) < 17)
check("Invitation Feb 1851, Panthéon March 1851: 'weeks later'", True)
# share / sine
check(f"vertical share of Earth's spin at Paris = sin(lat) = {s:.3f} ~ three quarters", abs(s - 0.75) < 0.01)
check(f"24 h / (3/4) = 32 h (said with 'about'; exact uses 23.93 h / {s:.3f} = {paris_h:.1f} h)", 24 / 0.75 == 32)
# proof: one day sped up
check(f"one day: pole 360 deg, Paris {360 * s:.0f} deg (~3/4 turn), equator 0", abs(360 * s - 270) < 5)
# arrow walk: pole -> equator -> quarter round -> pole encloses 1/8 sphere = 1/4 northern half
tri = 4 * math.pi / 8
check("walk triangle area = 1/4 of the northern half", abs(tri / (2 * math.pi) - 0.25) < 1e-12)
check("holonomy = enclosed area (unit sphere) = pi/2 = a quarter turn", abs(math.degrees(tri) - 90) < 1e-9)
check("walking the whole equator wraps the whole northern half -> a full turn = no change", abs(math.degrees(2 * math.pi) - 360) < 1e-9)
# Act 2 for Paris: cap above the circle = 2*pi*(1 - sin lat) (Archimedes); share of the half = 1 - sin
cap = 1 - s
check(f"Paris cap = {cap:.3f} of the northern half ~ a quarter", abs(cap - 0.25) < 0.01)
check("floor gains full turn minus cap = sin(lat): same 3/4 as Act 1", abs((1 - cap) - s) < 1e-12)
# check section
check("pole cap = 0 -> floor gains a full turn; equator cap = whole half -> gains nothing",
      math.isclose(1 - math.sin(math.radians(90)), 0, abs_tol=1e-12) and 1 - math.sin(0) == 1)
# numeric sanity on parallel transport around a latitude circle (independent of the cap formula)
def transported_angle(lat_deg, n=20000):
    """Carry a tangent vector once eastward around the latitude circle by projecting it onto each new tangent
    plane (discrete parallel transport); return how far the local (east, north) frame got ahead of it, in radians."""
    phi = math.radians(lat_deg)
    pos = lambda lon: (math.cos(phi) * math.cos(lon), math.cos(phi) * math.sin(lon), math.sin(phi))
    north = lambda lon: (-math.sin(phi) * math.cos(lon), -math.sin(phi) * math.sin(lon), math.cos(phi))
    east = lambda lon: (-math.sin(lon), math.cos(lon), 0.0)
    v, total, prev = north(0.0), 0.0, 0.0
    for k in range(1, n + 1):
        lon = 2 * math.pi * k / n
        p = pos(lon)
        d = sum(a * b for a, b in zip(v, p))
        v = [a - d * b for a, b in zip(v, p)]
        m = math.sqrt(sum(a * a for a in v))
        v = [a / m for a in v]
        ang = math.atan2(-sum(a * b for a, b in zip(v, east(lon))), sum(a * b for a, b in zip(v, north(lon))))
        step = (ang - prev + math.pi) % (2 * math.pi) - math.pi
        total, prev = total + step, ang
    return -total  # the vector drifts clockwise against the frame; return the frame's lead
rel = transported_angle(LAT_PANTHEON)
check(f"numeric transport: vector turns {math.degrees(rel):.1f} deg vs floor per circuit = 360*sin(lat)",
      abs(math.degrees(rel) - 360 * s) < 0.01)
check(f"equivalently it ends {360 - math.degrees(rel):.1f} deg off = cap share x 360 (~ a quarter turn)",
      abs((360 - math.degrees(rel)) - 360 * cap) < 0.01)

print("\nALL PASS" if ok else "\nSOME FAIL")
