"""Check every number the wagon_wheel narration states. Prints PASS/FAIL per claim."""
import math

ok = True


def check(name, cond, detail=""):
    global ok
    ok &= bool(cond)
    print(("PASS " if cond else "FAIL ") + name + (f"  ({detail})" if detail else ""))


def seen_step(step_deg, gap_deg):
    """What the eye sees: each spoke matched to the nearest spoke in the next frame.
    Returns the apparent step per frame in degrees, wrapped to (-gap/2, gap/2]."""
    r = step_deg % gap_deg
    return r - gap_deg if r > gap_deg / 2 else r


FPS_FILM, SPOKES = 24, 5
GAP = 360 / SPOKES
check("five spokes: one gap is 72 degrees", GAP == 72, GAP)

# The guesses
check("exactly one gap per frame looks frozen", seen_step(72, GAP) == 0)
check("just short of a gap (70 deg) looks like a small step back", seen_step(70, GAP) == -2)
check("just past a gap (74 deg) looks like a small step forward", seen_step(74, GAP) == 2)
check("a small true step (10 deg) looks like itself", seen_step(10, GAP) == 10)
check("half a gap is the coin toss: +36 and -36 equally near", abs(36 - 0) == abs(36 - GAP))
check("two photos per gap is the limit: below that, direction is ambiguous",
      seen_step(GAP / 2 - 1, GAP) > 0 and seen_step(GAP / 2 + 1, GAP) < 0)

# Real car: 205/55 R16, a common family-car tyre
diam = 16 * 0.0254 + 2 * 0.205 * 0.55
circ = math.pi * diam
check("a common car wheel is about 2 m round", 1.9 < circ < 2.1, f"{circ:.3f} m")
rps_freeze = FPS_FILM / SPOKES
check("freeze at about five turns a second", abs(rps_freeze - 4.8) < 1e-9, rps_freeze)
kmh1 = rps_freeze * circ * 3.6
check("first freeze at roughly 35 km/h", 32 <= kmh1 <= 37, f"{kmh1:.1f} km/h")
kmh2 = 2 * kmh1
check("frozen again at roughly 70 km/h (two gaps per photo)", 64 <= kmh2 <= 74, f"{kmh2:.1f} km/h")
check("at ~70 km/h the step is exactly two gaps", seen_step(2 * GAP, GAP) == 0)
kmh_back = (70 / 72) * kmh1
check("backwards just below 35 km/h (e.g. ~33)", seen_step(70, GAP) < 0, f"{kmh_back:.1f} km/h")

kmh_flip = 0.5 * kmh1
check("speeding up: looks forwards until ~17 km/h, then flips to backwards", seen_step(35, GAP) > 0 and seen_step(37, GAP) < 0,
      f"flip at {kmh_flip:.1f} km/h")

# Helicopter: five blades, a 25-photo-a-second camera
FPS_TV, BLADES = 25, 5
rpm = FPS_TV / BLADES * 60
check("five blades at 25 photos/s freeze at 300 rpm (five turns a second)", rpm == 300, rpm)
check("300 rpm is in the usual main-rotor range (~250-400 rpm)", 250 <= rpm <= 400)

# Turntable strobe ring
flashes = 2 * 50  # mains light flickers twice per 50 Hz cycle
rev_s = (100 / 3) / 60
dots = flashes / rev_s
check("50 Hz light flickers 100 times a second", flashes == 100)
check("33 1/3 rpm strobe ring has 180 dots", abs(dots - 180) < 1e-9, dots)

# Lathe hazard: a 2-pole motor on 50 Hz mains runs near 3000 rpm
sync_rpm = 50 * 60
check("2-pole motor on 50 Hz: about 3000 rpm = 50 turns a second", sync_rpm == 3000)
check("a two-jaw chuck at 50 turns/s shows the same picture 100 times a second = every flicker",
      2 * sync_rpm / 60 == flashes)

print("\nALL PASS" if ok else "\nSOME FAILED")
