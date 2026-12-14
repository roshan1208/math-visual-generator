"""The reel's clock and world, shared by scene.py (picture), audio.py (sound) and verify.py.
120 BPM (beat 0.5 s, bar 2 s), 22 s = 11 bars, 1080x1920 @ 60 fps. Screen units are px at 1080 wide.

One true-scale world in km, galactic axes centred on the Sun (x to the galaxy's centre, y the way the Sun orbits,
z galactic north). An orthographic camera with a log zoom (px per km) flies through it: Earth -> the orbit -> the
Milky Way -> riding along with the Sun -> back into Earth. A ring speedometer sits around whatever is in the middle.

  0.0 s   frame 0: night-side Earth inside the ring, gauge 0 km/h. The needle flicks off 0 at 0.25 s
  0.95    1,670 km/h "EARTH'S SPIN"               1.6-3.0 pull back to the orbit; 2.5 gear shift (scale x60)
  3.0     107,000 km/h "AROUND THE SUN"           4.4-6.0 pull back to the galaxy; 5.5 gear shift (x8.3)
  6.0     828,000 km/h "AROUND THE GALAXY"        7.2-8.5 dive back to the Sun, now riding along with it
  8.5     one month per beat: the needle swings with Earth's orbit (Nov 1 2026 at 8.5 ... Jun 1 2028 at 18.0)
  12.0    JUNE (gold)   15.0 DECEMBER (dim)   18.0 JUNE again: "Fastest in June. Slowest in December."
  20.0-22 dive back into Earth (needle drains, gears down): frame 0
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
DUR, FPS, BPM = 22.0, 60, 120.0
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
T_RIDE, T_JUN1, T_DEC, T_JUN2 = 8.5, 12.0, 15.0, 18.0
MONTHS = []                                          # (reel s, date) of each 1st of the month, one per beat
_y, _m = 2026, 11
for i in range(20):
    MONTHS.append((T_RIDE + i * BEAT, dt.date(_y, _m, 1)))
    _m += 1
    if _m == 13:
        _y, _m = _y + 1, 1
_ride = PchipInterpolator([t for t, _ in MONTHS], [day(x) for _, x in MONTHS])
_dride = _ride.derivative()
D_A = _ride(T_RIDE) - D0
P_IN = float(_dride(T_RIDE)) * T_RIDE / D_A          # d = D0 + D_A (t/8.5)^p: slope matches the ride at 8.5
D_END = D0 + 2 * P_YEAR                              # two whole orbits: the seam is the same place on the orbit
D_B = D_END - float(_ride(T_JUN2))
K_OUT = None
_s18 = float(_dride(T_JUN2))
_lo, _hi = 0.01, 50.0
for _ in range(200):                                  # slope at 18.0 = D_B k / (1 - e^(-4k)): solve for k
    _k = 0.5 * (_lo + _hi)
    if D_B * _k / (1 - math.exp(-4 * _k)) < _s18:
        _lo = _k
    else:
        _hi = _k
K_OUT = 0.5 * (_lo + _hi)


def cal(t):
    """calendar day (days since 2026-01-01) shown at reel time t"""
    t = t % DUR
    if t < T_RIDE:
        return D0 + D_A * (t / T_RIDE) ** P_IN
    if t < T_JUN2:
        return float(_ride(t))
    u = t - T_JUN2
    return float(_ride(T_JUN2)) + D_B * (1 - math.exp(-K_OUT * u)) / (1 - math.exp(-4 * K_OUT))


def date_of(d):
    return dt.date(2026, 1, 1) + dt.timedelta(days=math.floor(d + 1e-9))


# ---- the speedometer -----------------------------------------------------------------------------------------------
GEARS = [2_000, 120_000, 1_000_000]                  # dial full scale per gear (km/h); the red zone is its top 10%
GEAR_LABELS = [["0", "500", "1,000", "1,500", "2,000"], ["0", "30K", "60K", "90K", "120K"],
               ["0", "250K", "500K", "750K", "1M"]]
SHIFTS = [(2.5, 0, 1), (5.5, 1, 2), (20.9, 2, 0)]    # (time, from gear, to gear): labels roll over 0.4 s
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
    if t < 20.2:
        w = _ss((t - T_RIDE) / 0.8)
        return V_GAL * (1 - w) + ride_kmh(t) * w
    v20 = ride_kmh(20.2)
    u = (t - 20.2) / (21.6 - 20.2)
    return float(v20 * (1 - _ss(u)) ** 1.5) if u < 1 else 0.0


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
    return v / GEARS[a] * (1 - w) + v / GEARS[b] * w


# ---- the camera -----------------------------------------------------------------------------------------------------
LA = math.log10(280 / R_EARTH)                       # Earth 280 px in radius
LB = math.log10(330 / AU)                            # the orbit 330 px across (semi-major)
LC = math.log10(232 / (R0_LY * LY))                  # the Sun 232 px from the galaxy's centre
LD = math.log10(250 / AU)                            # the ride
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
    (7.2, 8.5, LC - 0.024, LD, -0.02, 0.01),
    (8.5, 20.0, LD, LD + 0.115, 0.01, 0.01),
]
DIVE = (20.0, 21.5, LD + 0.115, LA - 0.5 * PUSH, 0.01, PUSH)    # quintic: no braking left when it meets frame 0's push


def _quint(t, t0, t1, y0, y1, v0, v1):
    """quintic Hermite with zero acceleration at both ends"""
    h = t1 - t0
    u = (t - t0) / h
    h0 = 1 - 10 * u ** 3 + 15 * u ** 4 - 6 * u ** 5
    h1 = u - 6 * u ** 3 + 8 * u ** 4 - 3 * u ** 5
    h4 = -4 * u ** 3 + 7 * u ** 4 - 3 * u ** 5
    h5 = 10 * u ** 3 - 15 * u ** 4 + 6 * u ** 5
    return h0 * y0 + h1 * h * v0 + h4 * h * v1 + h5 * y1


def logs(t):
    t = t % DUR
    for t0, t1, y0, y1, m0, m1 in ZOOM:
        if t < t1:
            return _herm(t, t0, t1, y0, y1, m0, m1)
    if t < DIVE[1]:
        return _quint(t, *DIVE)
    return LA - (DUR - t) * PUSH


def dlogs(t, h=1 / 240):
    return (logs(t + h) - logs(t - h)) / (2 * h)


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
_h2 = np.array([-math.cos(math.radians(30)), math.sin(math.radians(30)), 0])
O2 = _look(math.cos(math.radians(58)) * _h2 + math.sin(math.radians(58)) * np.array([0, 0, 1.0]), np.array([0, 0, 1.0]), 0)
_SL = Slerp([0, 1], Rotation.from_matrix([O1, O2]))


def orient(t):
    w = _ss((-8.0 - logs(t)) / 4.0)
    return O1 if w <= 0 else O2 if w >= 1 else _SL([w]).as_matrix()[0]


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
    t = t % DUR
    extra = 2 * math.pi - SPIN_W * DUR
    return SPIN0 + SPIN_W * t + extra * _ss((t - 4.0) / 14.0)


# ---- overlays: (start, end) windows ---------------------------------------------------------------------------------
HEAD = [(-1.0, 2.4, ("How fast are", "you going?"), "INK"),
        (18.05, 20.35, ("Fastest in June.", "Slowest in December."), "PAY"),
        (20.9, 23.0, ("How fast are", "you going?"), "INK")]
STEP = [(0.35, 2.45, "EARTH'S SPIN", "at the equator"),
        (2.95, 5.45, "AROUND THE SUN", "Earth round the Sun"),
        (5.95, 8.45, "AROUND THE GALAXY", "the Sun round the Milky Way's centre")]
RIDE_LABEL = (8.5, 20.35, "your speed through the galaxy")
FUNNEL = (18.7, 20.35, "Why June? Full video.")
OBJ = {"EARTH_B": (3.05, 4.45), "SUN_B": (3.05, 4.45), "SUN_C": (6.05, 7.3), "GC_C": (6.2, 7.3),
       "PATH_D": (8.7, 10.3), "ORBIT_D": (9.3, 11.3), "DISK_D": (10.0, 11.9), "EARTH_D": (8.7, 19.9)}
ORBIT_B, ORBIT_D = (2.3, 4.9), (8.0, 20.6)
STREAKS, SHEET, ARROW = (8.0, 20.5), (8.2, 20.4), (8.4, 20.3)
GALAXY = (4.4, 8.5)


def month_now(t):
    return date_of(cal(t))


def events():
    """the beat events the sound and the cuts follow"""
    ev = [("hit", 0.0), ("shift1", 2.5), ("jump_sun", 3.0), ("shift2", 5.5), ("jump_gal", 6.0), ("ride", T_RIDE)]
    for tm, x in MONTHS[1:]:
        name = {(2027, 6): "june", (2027, 12): "december", (2028, 6): "payoff"}.get((x.year, x.month), "month")
        ev.append((name, tm))
    return ev


if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(HERE.parents[2] / "core"))
    from reel.beats import write_cuts
    ev = events()
    write_cuts(HERE / "cuts.json", [round(t, 4) for _, t in ev], "120 BPM grid: timeline.events()", names=[n for n, _ in ev])
    ds = np.arange(0, 2 * P_YEAR, 0.25)
    vs = np.array([galactic_speed(D0 + x) for x in ds])
    i_max, i_min = int(vs.argmax()), int(vs.argmin())
    print(f"cuts.json: {len(ev)} events")
    print(f"speeds: spin {V_SPIN:,} | orbit {V_ORBIT:,.0f} | galaxy {V_GAL:,.0f} km/h")
    print(f"ride: max {vs.max() * 3600:,.0f} km/h on {date_of(D0 + ds[i_max])}, min {vs.min() * 3600:,.0f} on {date_of(D0 + ds[i_min])}")
    print(f"angle travel vs ecliptic plane {90 - math.degrees(math.acos(TRAVEL @ N_ECL)):.1f} deg, "
          f"ecliptic vs galactic plane {math.degrees(math.acos(N_ECL[2])):.1f} deg")
    print(f"P_IN {P_IN:.2f}, K_OUT {K_OUT:.2f}, D_B {D_B:.1f} days; cal(0) {date_of(cal(0))}, cal(21.99) {date_of(cal(21.99))}")
    for tm in (0, 3, 6, 8.5, 12, 15, 18, 20, 21.99):
        print(f"  t {tm:5.2f}  {date_of(cal(tm))}  gauge {speed_kmh(tm):10,.0f} km/h  u {gauge_u(tm):.3f}  logs {logs(tm):.3f}")
