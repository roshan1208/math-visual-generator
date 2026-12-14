"""The reel's clock and world, shared by scene.py (picture), audio.py (sound) and verify.py.
120 BPM (beat 0.5 s, bar 2 s), 20 s = 10 bars, 1080x1920 @ 60 fps. Screen units are px at 1080 wide.

One true-scale world, stood on end: Earth at the bottom, the Moon on top, the gap between their surfaces is the
"well" the planets drop into. Every size and every gap on screen uses the same scale S (px per km).

  0.0 s   frame 0: Jupiter dropping into the empty well; the other six wait in the rack on the left
  0.5     Jupiter lands (thud)                      2.0  Saturn          3.0  Uranus
  3.5/4.0/4.5  Venus, Mars, Mercury on the beats    5.5-6.0  held breath: Neptune hangs above the well
  6.0     Neptune lands and sticks out past the Moon (3,700 km too big): rejected, back to the rack
  8.0-11.5  the Moon drifts out to its farthest point (time compressed): the gap grows past the planets' total
  12.0    the drop: Neptune lands and fits, 17,000 km to spare
  14.2-   the Moon swings in towards its nearest point; the lid meets the row at 15.7, squeezes it, and at 16.0 the
          row pops: six fly back to the rack, Jupiter shoots up out of frame, the Moon swings back out to its average
          distance, and Jupiter falls back in: frame 0
   python timeline.py      write cuts.json (the beat events) and print the key numbers
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
DUR, FPS, BPM = 20.0, 60, 120.0
BEAT, BAR = 60 / BPM, 240 / BPM

# ---- true scale (NASA planetary fact sheets; the long video's numbers) ------------------------------------------
EARTH_R, MOON_R = 6371.0, 1737.4                                 # volumetric mean radii, km
AVG, PER, APO = 384400.0, 363300.0, 405500.0                      # Moon centre distance, km (typical)
D = {"Jupiter": 139822, "Saturn": 116464, "Uranus": 50724, "Venus": 12104, "Mars": 6779, "Mercury": 4879,
     "Neptune": 49244}                                            # mean diameters, km; Saturn without its rings
TOTAL = sum(D.values())


def gap_km(dist):
    return dist - EARTH_R - MOON_R


YE = 1460.0                                  # Earth's surface (the floor of the well), just above the bottom safe band
XC = 640.0                                   # the well's axis
S = 1230.0 / gap_km(APO)                     # the lid at the Moon's farthest point sits at y = 230 (top safe band 220)
R = {n: d * S / 2 for n, d in D.items()}
R_EARTH, R_MOON = EARTH_R * S, MOON_R * S

STACK = list(D)                              # bottom -> top in the well
REST = {}
_c = 0.0
for _n in STACK:
    REST[_n] = YE - (_c + D[_n] / 2) * S
    _c += D[_n]
TOP_SIX = YE - (TOTAL - D["Neptune"]) * S    # Mercury's top: the floor Neptune lands on
TOP_ALL = YE - TOTAL * S                     # the row's top with all seven in

RACK_X, RACK_TOP, RACK_GAP = 214.0, 560.0, 24.0
RACK0 = ["Saturn", "Uranus", "Venus", "Mars", "Mercury", "Neptune"]   # top -> bottom, as at frame 0


def rack_slots(names):
    out, y = {}, RACK_TOP
    for n in names:
        out[n] = y + R[n]
        y += 2 * R[n] + RACK_GAP
    return out


# ---- events -----------------------------------------------------------------------------------------------------
LAND = {"Jupiter": 0.5, "Saturn": 2.0, "Uranus": 3.0, "Venus": 3.5, "Mars": 4.0, "Mercury": 4.5}
TOSS = {"Saturn": 1.15, "Uranus": 2.3, "Venus": 3.0, "Mars": 3.5, "Mercury": 4.0}      # leave the rack
T_NEP_UP, T_BONK, T_BACK = 5.0, 6.0, 6.55   # Neptune leaves the rack, lands too big, starts back
T_HOME = 7.4                                # Neptune back in the rack
T_DRIFT0, T_DRIFT1 = 8.0, 11.5              # the Moon drifts out to apogee
T_NEP2, T_FIT = 11.0, 12.0                  # Neptune again; the drop
T_IN0, T_IN1 = 14.64, 17.04                  # the Moon swings in towards perigee
T_POP = 16.0
T_OUT1 = 19.4                               # the Moon back at its average distance (and still, for the seam)
T_JUP_IN = 19.2                             # Jupiter re-enters from the top


def smooth(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def smoother(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * u * (u * (6 * u - 15) + 10)


def moon_dist(t):
    if t < T_DRIFT0:
        return AVG
    if t < T_IN0:
        return AVG + (APO - AVG) * smoother((t - T_DRIFT0) / (T_DRIFT1 - T_DRIFT0))
    if t < T_IN1:
        return APO + (PER - APO) * smooth((t - T_IN0) / (T_IN1 - T_IN0))
    return PER + (AVG - PER) * smoother((t - T_IN1) / (T_OUT1 - T_IN1))


def lid(t):
    """y of the Moon's near surface (the top of the well)."""
    return YE - gap_km(moon_dist(t)) * S


def t_contact():
    """When the in-swinging lid meets the full row (gap = the seven diameters)."""
    lo, hi = T_IN0, T_IN1
    for _ in range(60):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if lid(m) < TOP_ALL else (lo, m)
    return (lo + hi) / 2


T_CONTACT = t_contact()


# ---- motion helpers ---------------------------------------------------------------------------------------------
def toss(p0, p1, t0, t1, t, apex=None, hang=0.0):
    """A lob from p0 to p1: x eases out (no sideways speed on arrival), y is a parabola through a control height,
    so it drops onto p1 with gravity. hang (0-0.4) stretches time around the apex (the held breath)."""
    u = min(max((t - t0) / (t1 - t0), 0.0), 1.0)
    if hang:                                         # du'/du = 1 + hang cos(2 pi u): slowest at the apex
        u = u + hang * math.sin(2 * math.pi * u) / (2 * math.pi)
    x = p0[0] + (p1[0] - p0[0]) * (1 - (1 - u) ** 2.2)
    cy = apex if apex is not None else min(p0[1], p1[1]) - 160
    y = (1 - u) ** 2 * p0[1] + 2 * u * (1 - u) * cy + u * u * p1[1]
    return x, y


def wobble(t, t_hit, amp, freq=6.0, decay=0.09):
    """Squash after a landing: + = flattened."""
    if t < t_hit:
        return 0.0
    k = t - t_hit
    return amp * math.exp(-k / decay) * math.cos(2 * math.pi * freq * k)


# ---- the rack ---------------------------------------------------------------------------------------------------
def rack_state(t):
    """Planets in the rack at t, top -> bottom, with their slot y (sliding up after each departure)."""
    gone = [n for n in RACK0 if n in TOSS and t >= TOSS[n]]
    names = [n for n in RACK0 if n not in gone]
    return names


def rack_y(name, t):
    """Slot y of a planet waiting in the rack, sliding to its new slot over 0.35 s after each departure."""
    events = sorted(v for n, v in TOSS.items())
    before = [n for n in RACK0 if not (n in TOSS and t >= TOSS[n])]
    y_now = rack_slots(before)[name]
    last = max([v for v in events if v <= t], default=None)
    if last is None:
        return y_now
    prev = [n for n in RACK0 if not (n in TOSS and last - 1e-6 >= TOSS[n])]
    y_prev = rack_slots(prev)[name]
    return y_prev + (y_now - y_prev) * smooth((t - last - 0.04) / 0.36)


# ---- where every body is -------------------------------------------------------------------------------------------
def squeeze(t):
    """Fraction the row is pressed shorter by the in-swinging lid (between contact and the pop)."""
    if T_CONTACT <= t < T_POP:
        return max(0.0, lid(t) - TOP_ALL) / (YE - TOP_ALL)
    return 0.0


JUP_Y0, JUP_V0 = 700.0, 1000.0                       # Jupiter at frame 0: centre y and speed (px/s, down)
JUP_G = 2 * ((REST["Jupiter"] - JUP_Y0) - JUP_V0 * LAND["Jupiter"]) / LAND["Jupiter"] ** 2


def jupiter_y(t):
    """Frame 0 drop (continuing the end), the stack, the pop (up and out), the fall back in."""
    if t < LAND["Jupiter"]:
        return JUP_Y0 + JUP_V0 * t + 0.5 * JUP_G * t * t
    if t < T_POP:
        return REST["Jupiter"]
    if t < T_JUP_IN:
        k = t - T_POP
        return REST["Jupiter"] - 3200 * k + 1300 * k * k if k < 1.2 else -1e4
    k = t - DUR                                       # negative: the same drop as frame 0, before it
    return JUP_Y0 + JUP_V0 * k + 0.5 * JUP_G * k * k


def pop_dest():
    return rack_slots(RACK0)


POP_ORDER = ["Neptune", "Mercury", "Mars", "Venus", "Uranus", "Saturn"]          # top of the row first
POP_T = {n: T_POP + 0.05 * i for i, n in enumerate(POP_ORDER)}
POP_DUR = {n: T_POP + 0.625 + 0.125 * i - POP_T[n] for i, n in enumerate(POP_ORDER)}   # back in the rack on 16ths


def bodies(t):
    """[{name, x, y, r, sq (squash), dim}] for the seven planets at time t (Earth and the Moon are separate)."""
    out = []
    sq_row = squeeze(t)

    def in_well(n):
        y = YE - (YE - REST[n]) * (1 - sq_row)
        return y

    for n in STACK:
        sq = 0.0
        if n == "Jupiter":
            x, y = XC, jupiter_y(t)
            if LAND["Jupiter"] <= t < T_POP:
                y = in_well(n)
            sq = wobble(t, LAND[n], 0.07) + wobble(t, LAND[n] + DUR, 0.07)
            if T_POP <= t < T_POP + 0.3:
                sq += -0.06 * math.exp(-(t - T_POP) / 0.1)          # stretched as it shoots up
        elif n == "Neptune":
            x, y, sq = neptune(t)
        else:
            if t < TOSS[n]:
                x, y = RACK_X, rack_y(n, t)
            elif t < LAND[n]:
                p0 = (RACK_X, rack_y(n, TOSS[n] - 1e-4))
                x, y = toss(p0, (XC, REST[n]), TOSS[n], LAND[n], t, apex=min(p0[1], REST[n]) - 40 - 0.7 * R[n])
            elif t < POP_T[n]:
                x, y = XC, in_well(n)
                sq = wobble(t, LAND[n], 0.08 if R[n] > 50 else 0.12)
            else:
                dest = (RACK_X, pop_dest()[n])
                p0 = (XC, YE - (YE - REST[n]) * (1 - squeeze(POP_T[n] - 1e-4)))
                x, y = toss(p0, dest, POP_T[n], POP_T[n] + POP_DUR[n], t, apex=min(p0[1], dest[1]) - 60 - 0.5 * R[n])
                sq = wobble(t, POP_T[n] + POP_DUR[n], 0.06)
        sq += 1.6 * sq_row
        out.append({"name": n, "x": x, "y": y, "r": R[n], "sq": sq, "dim": rack_dim(t) if in_rack(n, t) else 1.0})
    return out


HOVER = (470.0, 560.0)                       # where Neptune hangs for the held breath (below the headline)


def neptune_go(t, t0, home):
    """Neptune's run at the well, landing at t0 + 1: rise out of the rack, hang (a slow bob), then the lob."""
    land = (XC, TOP_SIX - R["Neptune"])
    if t < t0 + 0.45:
        return toss((RACK_X, home), HOVER, t0, t0 + 0.45, t, apex=HOVER[1] - 60)
    if t < t0 + 0.65:
        return HOVER[0], HOVER[1] - 4 * math.sin(math.pi * (t - t0 - 0.45) / 0.2)
    return toss(HOVER, land, t0 + 0.65, t0 + 1.0, t, apex=290.0)


def neptune(t):
    home = rack_slots(["Neptune"])["Neptune"]
    land_y = TOP_SIX - R["Neptune"]
    if t < T_NEP_UP:
        return RACK_X, rack_y("Neptune", t), 0.0
    if t < T_BONK:
        return (*neptune_go(t, T_NEP_UP, home), 0.0)
    if t < T_BACK:                                              # stuck: sits on Mercury, sticking out past the Moon
        return XC, land_y, wobble(t, T_BONK, 0.10, freq=7)
    if t < T_HOME:                                              # rejected: lobbed back to the rack
        x, y = toss((XC, land_y), (RACK_X, home), T_BACK, T_HOME, t, apex=480.0)
        return x, y, 0.0
    if t < T_NEP2:
        return RACK_X, home, wobble(t, T_HOME, 0.06)
    if t < T_FIT:
        return (*neptune_go(t, T_NEP2, home), 0.0)
    if t < POP_T["Neptune"]:
        y = YE - (YE - REST["Neptune"]) * (1 - squeeze(t))
        return XC, y, wobble(t, T_FIT, 0.09)
    dest = (RACK_X, pop_dest()["Neptune"])
    p0 = (XC, YE - (YE - REST["Neptune"]) * (1 - squeeze(POP_T["Neptune"] - 1e-4)))
    x, y = toss(p0, dest, POP_T["Neptune"], POP_T["Neptune"] + POP_DUR["Neptune"], t, apex=min(p0[1], dest[1]) - 120)
    return x, y, wobble(t, POP_T["Neptune"] + POP_DUR["Neptune"], 0.06)


def in_rack(n, t):
    if n == "Jupiter":
        return False
    if n == "Neptune":
        return t < T_NEP_UP or T_HOME <= t < T_NEP2 or t >= POP_T[n] + POP_DUR[n]
    return t < TOSS[n] or t >= POP_T[n] + POP_DUR[n]


def rack_dim(t):
    """The rack is dimmed at frame 0 (one subject in the thumbnail) and wakes up as Jupiter lands."""
    if t < 1.0:
        return 0.16 + 0.84 * smooth((t - 0.35) / 0.65)
    if t > DUR - 0.9:
        return 0.16 + 0.84 * smooth((DUR - t - 0.05) / 0.65)
    return 1.0


# ---- camera (zoom about a point) and shake ------------------------------------------------------------------------
ZOOMS = [  # (t_in0, t_in1, t_out0, t_out1, zoom, (cx, cy))
    (6.05, 6.5, 7.35, 7.95, 1.32, (XC, 300.0)),
    (12.1, 12.65, 13.45, 14.05, 1.55, (XC, 228.0)),   # centred near the lid: the Moon stays below the top band
]


def camera(t):
    z, c = 1.0, (XC, 300.0)
    for a, b, cc, d, zz, ctr in ZOOMS:
        if a <= t <= d:
            k = smoother((t - a) / (b - a)) if t < b else (1.0 if t < cc else 1 - smoother((t - cc) / (d - cc)))
            z, c = 1 + (zz - 1) * k, ctr
    return z, c


HITS = {"Jupiter": (0.5, 7.0), "Saturn": (2.0, 5.0), "Uranus": (3.0, 3.0), "Venus": (3.5, 1.2), "Mars": (4.0, 1.0),
        "Mercury": (4.5, 0.8), "bonk": (T_BONK, 7.0), "fit": (T_FIT, 6.0), "pop": (T_POP, 6.0)}


def shake(t):
    dx = dy = 0.0
    for i, (th, a) in enumerate(HITS.values()):
        k = t - th
        if 0 <= k < 0.5:
            e = a * math.exp(-k / 0.08)
            dx += e * math.sin(2 * math.pi * 23 * k + i)
            dy += e * math.sin(2 * math.pi * 31 * k + 2 * i)
    return dx, dy


# ---- on-screen words ----------------------------------------------------------------------------------------------
HEAD = [  # (t0, t1, lines, colour key)
    (-1.0, 5.9, ("WILL THEY", "ALL FIT?"), "INK"),
    (6.0, 7.9, ("3,700 km", "TOO BIG"), "ROSE"),
    (8.05, 11.6, ("WAIT FOR", "THE MOON"), "INK"),
    (12.0, 14.05, ("IT FITS!", ""), "AMBER"),
    (14.2, 16.35, ("ONLY SOME", "NIGHTS…"), "INK"),
    (16.45, 18.55, ("WHY?", "→ FULL VIDEO"), "AMBER"),
    (18.75, 21.0, ("WILL THEY", "ALL FIT?"), "INK"),
]


# the challenge, spelled out under the hook (frame 0 and the seam only; gone before Neptune rises past it)
SUB = [(-1.0, 4.95, ("All 7 planets, between", "Earth and the Moon")),
       (18.75, 21.0, ("All 7 planets, between", "Earth and the Moon"))]


def gap_label(t):
    return int(round(gap_km(moon_dist(t)) / 1000.0))


# ---- the beat events (what audio.py plays and verify.py checks) --------------------------------------------------
def events():
    ev = [("downbeat", 0.0)]
    ev += [(f"land_{n}", t) for n, t in LAND.items()]
    ev += [("bonk", T_BONK), ("home", T_HOME), ("fit", T_FIT), ("pop", T_POP)]
    ev += [(f"rack_{n}", POP_T[n] + POP_DUR[n]) for n in POP_ORDER]
    return sorted(ev, key=lambda e: e[1])


if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(HERE.parents[2] / "core"))
    from reel import beats
    ev = events()
    beats.write_cuts(HERE / "cuts.json", [t for _, t in ev], "own 120 BPM grid (no trend)", bpm=BPM,
                     names=[n for n, _ in ev], drop=T_FIT, bonk=T_BONK)
    print(f"S = {S:.6f} px/km  |  Jupiter {2 * R['Jupiter']:.0f} px, Neptune {2 * R['Neptune']:.1f} px, Earth {2 * R_EARTH:.1f}, Moon {2 * R_MOON:.1f}")
    print(f"lid: avg {lid(0):.1f}, apo {YE - gap_km(APO) * S:.1f}, per {YE - gap_km(PER) * S:.1f}; row top six {TOP_SIX:.1f}, all {TOP_ALL:.1f}")
    print(f"Neptune overshoot at avg {lid(0) - TOP_ALL:.1f} px; spare at apo {TOP_ALL - (YE - gap_km(APO) * S):.1f} px")
    print(f"contact {T_CONTACT:.3f} s (pop {T_POP}); Jupiter g {JUP_G:.0f} px/s^2")
    for e in ev:
        print(f"  {e[1]:6.3f}  {e[0]}")
