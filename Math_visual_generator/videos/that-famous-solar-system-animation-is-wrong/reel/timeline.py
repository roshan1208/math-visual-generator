"""The reel's clock and world, shared by scene.py (picture), audio.py (sound) and verify.py.
120 BPM (beat 0.5 s, bar 2 s), 17 s, 1080x1920 @ 60 fps (v2, 2026-12-14: satisfaction first). Screen units are px at 1080 wide.

One true-scale world in km, galactic axes centred on the Sun (x to the galaxy's centre, y the way the Sun orbits,
z galactic north). An orthographic camera with a log zoom (px per km) flies through it: Earth -> the orbit -> the
Milky Way -> riding along with the Sun, looking down onto Earth's orbit so the Sun's path points straight up the screen.
A ring speedometer sits around whatever is in the middle.

  0.0 s   frame 0: night-side Earth inside the ring, gauge 0 km/h. The needle flicks off 0 at 0.25 s
  0.95    1,670 km/h "EARTH'S SPIN"               1.6-3.0 pull back to the orbit; 2.5 gear shift (scale x60)
  3.0     107,000 km/h "AROUND THE SUN"           4.4-6.0 pull back to the galaxy; 5.5 gear shift (x8.3)
  6.0     828,000 km/h "AROUND THE GALAXY"        7.2-8.5 dive back to the Sun, now riding along with it
  8.5     the dial shifts into a fine gear (750K-900K); one month per beat (Sep 1 2026 at 8.5 ... May 1 2027 at 12.5)
  10.0    DECEMBER: the needle sinks, Earth's arrow points against the Sun's path
  12.5-14 the calendar slows into the true peak (8 Jun 2027); the needle creeps into the red zone
  14.0    PAYOFF: redline, the ring floods gold, Earth's arrow runs with the Sun's; "Fastest in June."
  16.0    the closing hit; held to 17.0, then a hard cut to frame 0 (it opens on a hit)
The calendar clock d(t) is a true clock whose playback speed varies (a month per beat in the ride); every readout is
the true state at that date.
   python timeline.py      write cuts.json (the beat events) and print the key numbers
"""
from __future__ import annotations

import datetime as dt
import json
import math
from pathlib import Path

import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation, Slerp

HERE = Path(__file__).parent
DUR, FPS, BPM = 17.0, 60, 120.0
BEAT, BAR = 60 / BPM, 240 / BPM
RING_C = (470.0, 900.0)           # gauge centre (px at 1080 wide): clear of the right rail
RING_R = 410.0

# ---- physics -----------------------------------------------------------------------------------------------------
AU = 1.495978707e8                # km
LY = 9.4607304725808e12           # km
R_EARTH, R_SUN = 6371.0, 695_700.0
V_SUN = 230.0                     # km/s, the Sun round the galaxy's centre (estimates 220-250; the long video says 230)
V_EARTH = 29.78                   # km/s, mean orbital speed
SPIN_KMH = 1670                   # Earth's rotation at the equator (40,075 km per 24 h)
R0_LY = 27_000                    # the Sun's distance from the centre (the long video's number)
GAL_R_LY = 50_000
P_YEAR = 365.25                   # days; the reel's orbit model is exactly periodic in this
EPS = math.radians(23.4393)       # obliquity

# ICRS (equatorial) -> galactic, J2000 (Hipparcos); ecliptic -> equatorial is a turn about x by the obliquity
A_G = np.array([[-0.0548755604, -0.8734370902, -0.4838350155],
                [0.4941094279, -0.4448296300, 0.7469822445],
                [-0.8676661490, -0.1980763734, 0.4559837762]])
RX = np.array([[1, 0, 0], [0, math.cos(EPS), -math.sin(EPS)], [0, math.sin(EPS), math.cos(EPS)]])
ECL2GAL = A_G @ RX
N_ECL = ECL2GAL @ np.array([0, 0, 1.0])          # ecliptic north in galactic axes
TRAVEL = np.array([0, 1.0, 0])                     # the Sun's way round the galaxy (l = 90 deg)
GC = np.array([R0_LY * LY, 0, 0])                  # galactic centre, km from the Sun
POLE_ECL = np.array([0, math.sin(EPS), math.cos(EPS)])     # Earth's spin axis (celestial north) in ecliptic axes
POLE = ECL2GAL @ POLE_ECL

D2000 = dt.datetime(2026, 1, 1) - dt.datetime(2000, 1, 1, 12)
N0 = D2000.days + D2000.seconds / 86400          # days from J2000.0 to 2026-01-01 00:00


def day(date: dt.date) -> float:
    """days since 2026-01-01 00:00 (the reel's calendar clock)"""
    return float((date - dt.date(2026, 1, 1)).days)


def earth_ecl(d):
    """Earth's heliocentric position (AU, ecliptic axes) at calendar day d. Low-precision solar theory with both mean
    motions set to 360/P_YEAR deg/day, so the orbit repeats exactly every P_YEAR days (error < 0.3 deg over the reel)."""
    n = N0 + d
    L = math.radians(280.460 + 360 / P_YEAR * n)
    g = math.radians(357.528 + 360 / P_YEAR * n)
    lam = L + math.radians(1.915) * math.sin(g) + math.radians(0.020) * math.sin(2 * g)
    r = 1.00014 - 0.01671 * math.cos(g) - 0.00014 * math.cos(2 * g)
    return -r * np.array([math.cos(lam), math.sin(lam), 0.0])     # Earth = minus the Sun's geocentric vector


def earth_pos(d):
    """km, galactic axes, from the Sun"""
    return ECL2GAL @ earth_ecl(d) * AU


def earth_vel(d):
    """km/s, galactic axes (numerical derivative of the orbit)"""
    h = 0.01
    return (earth_pos(d + h) - earth_pos(d - h)) / (2 * h * 86400)


def galactic_speed(d, v_sun=None):
    """|Sun's velocity + Earth's orbital velocity|, km/s: Earth's speed round the galaxy on day d"""
    vs = TRAVEL * V_SUN if v_sun is None else v_sun
    return float(np.linalg.norm(vs + earth_vel(d)))


# ---- the calendar clock d(t) ---------------------------------------------------------------------------------------
D0 = day(dt.date(2026, 6, 21))                       # frame 0: the June solstice, Earth at the front of the orbit
T_RIDE, T_DEC, T_CREEP, T_PAY, T_LAND = 8.5, 10.0, 12.5, 14.0, 16.0
HOLD_RATE = 1.5                                      # days per s after the payoff: a slow drift, still at the peak
MONTHS = []                                          # (reel s, date) of each 1st of the month, one per beat
_y, _m = 2026, 9
for i in range(9):
    MONTHS.append((T_RIDE + i * BEAT, dt.date(_y, _m, 1)))
    _m += 1
    if _m == 13:
        _y, _m = _y + 1, 1
_ride = PchipInterpolator([t for t, _ in MONTHS], [day(x) for _, x in MONTHS])
_dride = _ride.derivative()
D_A = _ride(T_RIDE) - D0
P_IN = float(_dride(T_RIDE)) * T_RIDE / D_A          # d = D0 + D_A (t/8.5)^p: slope matches the ride at 8.5
_ds = np.arange(day(dt.date(2027, 5, 1)), day(dt.date(2027, 7, 1)), 0.01)
D_PK = float(_ds[np.argmax([float(np.linalg.norm(TRAVEL * V_SUN + earth_vel(x))) for x in _ds])])   # the true peak
CREEP = (T_CREEP, T_PAY, float(_ride(T_CREEP)), D_PK, float(_dride(T_CREEP)), HOLD_RATE)


def cal(t):
    """calendar day (days since 2026-01-01) shown at reel time t"""
    t = t % DUR
    if t < T_RIDE:
        return D0 + D_A * (t / T_RIDE) ** P_IN
    if t < T_CREEP:
        return float(_ride(t))
    if t < T_PAY:
        return float(_herm(t, *CREEP))
    return D_PK + HOLD_RATE * (t - T_PAY)


def date_of(d):
    return dt.date(2026, 1, 1) + dt.timedelta(days=math.floor(d + 1e-9))


# ---- the speedometer -----------------------------------------------------------------------------------------------
GEARS = [(0, 2_000), (0, 120_000), (0, 1_000_000), (750_000, 900_000)]   # dial range per gear (km/h)
GEAR_LABELS = [("0", "2,000"), ("0", "120K"), ("0", "1M"), ("750K", "900K")]   # only the dial's two ends are labelled
RED_FROM = [0.9, 0.9, 0.9, 130 / 150]                # red zone: the top 10 %; in the fine gear 880K and up
SHIFTS = [(2.5, 0, 1), (5.5, 1, 2), (T_RIDE, 2, 3)]  # (time, from gear, to gear): labels roll over 0.4 s
V_SPIN = SPIN_KMH
V_ORBIT = round(V_EARTH * 3600, -3)                  # 107,000
V_GAL = round(V_SUN * 3600, -3)                      # 828,000
REVS = [(0.25, 0.70, 0.0, V_SPIN), (3.0, 0.60, None, V_ORBIT), (6.0, 0.70, None, V_GAL)]


def _ease_rev(u):
    """fast attack, a small overshoot, settle (a needle slamming up)"""
    u = np.clip(u, 0, 1)
    return 1 - (1 - u) ** 3 * (1 + 2.2 * u) + 0.06 * np.sin(np.pi * u) * u


def _ss(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def ride_kmh(t):
    return galactic_speed(cal(t)) * 3600


def speed_kmh(t):
    """the number on the gauge"""
    t = t % DUR
    if t < REVS[1][0]:
        a, ln, _, b = REVS[0]
        return float(b * _ease_rev((t - a) / ln)) if t > a else 0.0
    if t < REVS[2][0]:
        a, ln, _, b = REVS[1]
        return float(V_SPIN + (b - V_SPIN) * _ease_rev((t - a) / ln))
    if t < T_RIDE:
        a, ln, _, b = REVS[2]
        return float(V_ORBIT + (b - V_ORBIT) * _ease_rev((t - a) / ln))
    w = _ss((t - T_RIDE) / 0.8)
    return V_GAL * (1 - w) + ride_kmh(t) * w


def readout_kmh(t):
    """the digits: like the needle, but they never overshoot a step's value"""
    v = speed_kmh(t)
    t = t % DUR
    for a, ln, _, b in REVS:
        if a <= t < a + ln:
            return min(v, b)
    return v


def gear(t):
    """(gear index for the dial labels, blend 0..1 to the next labels or None)"""
    t = t % DUR
    g = 0
    for ts, a, b in SHIFTS:
        if t >= ts + 0.4:
            g = b
        elif t >= ts:
            return a, b, _ss((t - ts) / 0.4)
    return g, g, 0.0


def gauge_u(t):
    """needle position 0..1 on the dial (drops during a shift: the scale jumps)"""
    t = t % DUR
    v = speed_kmh(t)
    a, b, w = gear(t)
    ua = (v - GEARS[a][0]) / (GEARS[a][1] - GEARS[a][0])
    ub = (v - GEARS[b][0]) / (GEARS[b][1] - GEARS[b][0])
    return ua * (1 - w) + ub * w


# ---- the camera -----------------------------------------------------------------------------------------------------
LA = math.log10(280 / R_EARTH)                       # Earth 280 px in radius
LB = math.log10(330 / AU)                            # the orbit 330 px across (semi-major)
LC = math.log10(232 / (R0_LY * LY))                  # the Sun 232 px from the galaxy's centre
LD = math.log10(190 / AU)                            # the ride: Earth well inside the ring, arrows included
PUSH = 0.012                                         # frame 0's slow push-in (decades per s)


def _herm(t, t0, t1, y0, y1, m0, m1):
    h = t1 - t0
    u = (t - t0) / h
    return ((2 * u ** 3 - 3 * u ** 2 + 1) * y0 + (u ** 3 - 2 * u ** 2 + u) * h * m0 + (-2 * u ** 3 + 3 * u ** 2) * y1
            + (u ** 3 - u ** 2) * h * m1)


ZOOM = [  # (t0, t1, y0, y1, m0, m1): a C1 chain of Hermite pieces for log10(px per km)
    (0.0, 1.6, LA, LA + 1.6 * PUSH, PUSH, PUSH),
    (1.6, 3.0, LA + 1.6 * PUSH, LB, PUSH, -0.03),
    (3.0, 4.4, LB, LB - 0.042, -0.03, -0.03),
    (4.4, 6.0, LB - 0.042, LC, -0.03, -0.02),
    (6.0, 7.2, LC, LC - 0.024, -0.02, -0.02),
    (7.2, 8.5, LC - 0.024, LD, -0.02, 0.008),
    (8.5, T_PAY, LD, LD + 0.04, 0.008, 0.006),
    (T_PAY, T_PAY + 0.7, LD + 0.04, LD + 0.10, 0.2, 0.006),      # the payoff's punch-in, on the drop
    (T_PAY + 0.7, DUR + 1, LD + 0.10, LD + 0.10 + 0.006 * (DUR + 0.3 - T_PAY), 0.006, 0.006),
]


def logs(t):
    t = t % DUR
    for t0, t1, y0, y1, m0, m1 in ZOOM:
        if t < t1:
            return _herm(t, t0, t1, y0, y1, m0, m1)
    return ZOOM[-1][3]


def dlogs(t, h=1 / 240):
    """zoom speed; one-sided at the ends (no wrap: the reel hard-loops, so frame 0 has no history)"""
    t = t % DUR
    lo, hi = max(t - h, 0.0), min(t + h, DUR - 1e-6)
    return (logs(hi) - logs(lo)) / (hi - lo)


def _look(v, up_hint, roll_deg):
    v = v / np.linalg.norm(v)
    up = up_hint - (up_hint @ v) * v
    up /= np.linalg.norm(up)
    right = np.cross(up, v)
    r = math.radians(roll_deg)
    right, up = math.cos(r) * right + math.sin(r) * up, -math.sin(r) * right + math.cos(r) * up
    return np.array([right, up, v])                   # rows: screen right, screen up, towards the camera


E_FRONT = earth_pos(D0) / np.linalg.norm(earth_pos(D0))
ELEV1, ROLL1 = 26.0, -24.0
O1 = _look(math.cos(math.radians(ELEV1)) * E_FRONT + math.sin(math.radians(ELEV1)) * N_ECL, N_ECL, ROLL1)
# the ride: looking down onto Earth's orbit (40 deg out of the Sun's path) with the Sun's path straight up the screen.
# From here the Sun's path projects onto the orbit's plane exactly along Earth's June velocity: Earth's June motion
# points up with it and its December motion points down against it, as the forward part of its speed does.
_p1 = np.cross(TRAVEL, [1.0, 0, 0])
_p1 /= np.linalg.norm(_p1)
_p2 = np.cross(TRAVEL, _p1)
_az, _el = math.radians(168), math.radians(40)
O3 = _look(math.cos(_el) * (math.cos(_az) * _p1 + math.sin(_az) * _p2) + math.sin(_el) * TRAVEL, TRAVEL, 0)
_h2 = np.array([-math.cos(math.radians(30)), math.sin(math.radians(30)), 0])
O2 = _look(math.cos(math.radians(58)) * _h2 + math.sin(math.radians(58)) * np.array([0, 0, 1.0]), np.array([0, 0, 1.0]), 0)
_SL = Slerp([0, 1], Rotation.from_matrix([O1, O2]))
_SL3 = Slerp([0, 1], Rotation.from_matrix([O3, O2]))


def orient(t):
    t = t % DUR
    near, sl = (O1, _SL) if t < 7.0 else (O3, _SL3)
    w = _ss((-8.0 - logs(t)) / 4.0)
    return near if w <= 0 else O2 if w >= 1 else sl([w]).as_matrix()[0]


def _centre_w(L):
    fe = _ss((L - (-5.6)) / 1.4)
    fg = _ss((-12.5 - L) / 2.4)
    return fe, fg


def camera(t):
    """(px per km at 1080 wide, centre in km, rotation rows)"""
    L = logs(t)
    fe, fg = _centre_w(L)
    c = earth_pos(cal(t)) * fe + GC * fg
    return 10 ** L, c, orient(t)


def to_screen(t, X, cam=None):
    """km (galactic, from the Sun) -> (x, y, depth) px at 1080 wide; works on (..., 3) arrays"""
    s, c, R = camera(t) if cam is None else cam
    p = (np.asarray(X, float) - c) @ R.T
    return RING_C[0] + s * p[..., 0], RING_C[1] - s * p[..., 1], p[..., 2]


# ---- Earth's spin (whole turns per loop) -------------------------------------------------------------------------
SPIN_W = 0.10                                         # rad/s on screen at frame 0 (a time-lapse)
SPIN0 = math.radians(205.0)                           # which longitude faces us at frame 0 (tuned by eye)


def spin(t):
    return SPIN0 + SPIN_W * (t % DUR)


# ---- overlays: (start, end) windows ---------------------------------------------------------------------------------
END = DUR + 1.0                                     # "until the end": held through the last frame (hard loop)
HEAD = [(-1.0, 2.4, ("How fast are", "you going?"), "INK"),
        (T_PAY, END, ("Fastest in June.", "Earth runs with the Sun."), "PAY")]
STEP = [(0.35, 2.45, "EARTH'S SPIN"), (2.95, 5.45, "AROUND THE SUN"), (5.95, 8.45, "AROUND THE GALAXY")]
RIDE_LABEL = (8.5, END)                              # the month under the readout
FUNNEL = (15.4, END, "Full story \u2192 full video")
OBJ = {"EARTH_B": (3.05, 4.45), "SUN_B": (3.05, 4.45), "SUN_C": (6.05, 7.3), "GC_C": (6.2, 7.3),
       "SUN_D": (8.7, 9.8), "EARTH_D": (8.7, 13.8)}
ORBIT_B, ORBIT_D = (2.3, 4.9), (8.0, END)
STREAKS, SHEET, ARROW = (8.0, END), (8.2, END), (8.4, END)
GALAXY = (4.4, 8.5)


def month_now(t):
    return date_of(cal(t))


def events():
    """the beat events the sound and the cuts follow"""
    ev = [("hit", 0.0), ("shift1", 2.5), ("jump_sun", 3.0), ("shift2", 5.5), ("jump_gal", 6.0), ("ride", T_RIDE)]
    for tm, x in MONTHS[1:]:
        ev.append(("december" if x.month == 12 else "month", tm))
    ev += [("creep", 13.0), ("creep", 13.5), ("payoff", T_PAY), ("land", T_LAND)]
    return ev


if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(HERE.parents[2] / "core"))
    from reel.beats import write_cuts
    ev = events()
    write_cuts(HERE / "cuts.json", [round(t, 4) for _, t in ev], "120 BPM grid: timeline.events()", names=[n for n, _ in ev])
    ds = np.arange(0, P_YEAR, 0.25)
    vs = np.array([galactic_speed(D0 + x) for x in ds])
    i_max, i_min = int(vs.argmax()), int(vs.argmin())
    print(f"cuts.json: {len(ev)} events")
    print(f"speeds: spin {V_SPIN:,} | orbit {V_ORBIT:,.0f} | galaxy {V_GAL:,.0f} km/h")
    print(f"ride: max {vs.max() * 3600:,.0f} km/h on {date_of(D0 + ds[i_max])}, min {vs.min() * 3600:,.0f} on {date_of(D0 + ds[i_min])}")
    print(f"angle travel vs ecliptic plane {90 - math.degrees(math.acos(TRAVEL @ N_ECL)):.1f} deg, "
          f"ecliptic vs galactic plane {math.degrees(math.acos(N_ECL[2])):.1f} deg")
    print(f"P_IN {P_IN:.2f}; peak {date_of(D_PK)}; cal(0) {date_of(cal(0))}, end {date_of(cal(DUR - 1e-6))}")
    for tm in (0, 3, 6, 8.5, 9, 10, 11, 12, 12.5, 13, 13.5, 14, 16, 16.99):
        print(f"  t {tm:5.2f}  {date_of(cal(tm))}  gauge {speed_kmh(tm):10,.0f} km/h  u {gauge_u(tm):.3f}  logs {logs(tm):.3f}")
