"""birthday reel (v2): the one seeded run, the beat timeline and the layout (1080x1920 design px). Pure data and functions.

The run: numpy default_rng(SEED).integers(0, 365, 23), 365 equally likely days, no Feb 29 (as in the long video).
SEED is the first seed whose run (a) starts on FEB 14 (frame 0), (b) first repeats at ball 23 (the median:
23 people match 50.7% of the time, 22 only 47.6%), and (c) repeats a ball from the first half of the row.
The description says the run was picked to land on 23. verify.py re-runs the search.

v2 (satisfaction first): every landing fires threads to every earlier ball (one per pair it adds: the build-up you can
see); ball 23's threads search, one turns gold, and the gold thread pulls the twins out of the rack to clink together big
in the middle (the payoff, on the drop). Then all 253 pairs light up as a web (the one-picture why), a button hit at
15.0 s and a hard loop at 16.0 s.
"""
from __future__ import annotations

import datetime as dt
import math
from functools import lru_cache

import numpy as np

SEED = 53673
N = 23
DAYS = [int(d) for d in np.random.default_rng(SEED).integers(0, 365, N)]
DUR, FPS, BEAT = 16.0, 60, 0.5
PAIRS = N * (N - 1) // 2                                               # 253


def date_str(day):
    return (dt.date(2023, 1, 1) + dt.timedelta(day)).strftime("%b %d").upper().replace(" 0", " ")


LABELS = [date_str(d) for d in DAYS]
MATCH = next(j for j in range(N - 1) if DAYS[j] == DAYS[N - 1])          # 0-based index of ball 23's twin (ball 7)
TWINS = (MATCH, N - 1)
NEAR = [(i, j) for i in range(N - 1) for j in range(i) if abs(DAYS[i] - DAYS[j]) in (1, 364)]   # one day apart


def p_match(n):
    """Chance that n people (365 equal days) include a shared birthday."""
    return 1 - math.prod((365 - k) / 365 for k in range(n))


# ---- beats ------------------------------------------------------------------------------------------------------
# balls 1..22 land on the beats 0.5 .. 11.0 s; ball 23 hangs (held breath) and lands at 12.0; the twins clink on the
# drop at 12.5; the web at 13.2; the button hit at 15.0; hard loop at 16.0 (bar 8) onto frame 0's hit
LAND = [BEAT * (i + 1) for i in range(N - 1)] + [12.0]
FLIGHT = [0.7] * (N - 1) + [1.1]
LAUNCH = [l - f for l, f in zip(LAND, FLIGHT)]                          # ball 1 launches at -0.2: it is mid-air at frame 0
ROLL = [0.16] * (N - 1) + [0.47]                                       # fraction of the flight the date keeps rolling
LAND23 = LAND[-1]
LIFT0, CLINK = 12.06, 12.5                                             # the twins fly up; they meet on the drop
DROP = CLINK
T_CAP = 12.62                                                          # "23 people. / Same birthday."
WEB0, WEB1 = 13.15, 13.75                                              # all 253 pairs light up (cascade)
T_WHY = 13.6                                                           # "253 pairs. A coin flip."
T_FULL = 14.4                                                          # "Full story → full video"
BUTTON = 15.0                                                          # the final, resolving hit

# the fan: when ball i lands, a thread grows from it to every earlier ball (nearest first), then fades
FAN_GROW, FAN_STAGGER, FAN_HOLD, FAN_FADE = 0.16, 0.010, 0.12, 0.35


def ss(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def sm5(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * u * (u * (6 * u - 15) + 10)


def win(t, a, b, fin=0.25, fout=0.25):
    if t <= a or t >= b:
        return 0.0
    return min(1.0, (t - a) / fin if fin else 1.0, (b - t) / fout if fout else 1.0)


# ---- layout (design px, 1080x1920) -----------------------------------------------------------------------------------
CX = 470.0                       # centre of the safe band (the right 140 px are the like/comment rail)
DRUM_C, DRUM_R = (CX, 680.0), 205.0
MOUTH = (CX, DRUM_C[1] + DRUM_R + 14)
COLS, ROWS, PITCH_X, PITCH_Y = 6, 4, 132.0, 116.0
SHELF_X0, SHELF_Y0 = CX - 2.5 * PITCH_X, 1094.0
BALL_R = 54.0
TWIN_S = 2.7                     # the twins' size at the payoff (x the rack size)
TWIN_Y = 690.0
TWIN_X = (CX - BALL_R * TWIN_S - 1.0, CX + BALL_R * TWIN_S + 1.0)       # touching, either side of the centre


def slot(i):
    return SHELF_X0 + (i % COLS) * PITCH_X, SHELF_Y0 + (i // COLS) * PITCH_Y


def flight_u(i, t):
    """0..1 progress of ball i's flight (None if not flying). Ball 23 hangs at the apex (slow motion). No wrap: the
    reel hard-loops on the held payoff."""
    a, l = LAUNCH[i], LAND[i]
    if not a <= t < l:
        return None
    u = (t - a) / (l - a)
    if i == N - 1:                                  # fast out, a long hang near the apex, fast in
        u = 0.5 + 0.5 * math.copysign(abs(2 * u - 1) ** 2.4, 2 * u - 1)
    return u


def flight_pos(i, u):
    """(x, y, scale, spin) at flight progress u: a pop out of the mouth towards the camera, an arc down into the slot."""
    sx, sy = slot(i)
    mx, my = MOUTH
    lift = 150 if i < N - 1 else 600
    cxp, cyp = (mx + sx) / 2 + (40 if sx < mx else -40), my - lift
    x = (1 - u) ** 2 * mx + 2 * u * (1 - u) * cxp + u * u * sx
    y = (1 - u) ** 2 * my + 2 * u * (1 - u) * cyp + u * u * sy
    peak = 2.0 if i < N - 1 else 2.35
    s = 0.55 + (peak - 0.55) * ss(u / 0.4) if u < 0.4 else 1.0 + (peak - 1.0) * (1 - ss((u - 0.4) / 0.6))
    spin = (1 - u) * (-22 if sx < mx else 22)
    return x, y, s, spin


def landed(i, t):
    return LAND[i] <= t


def twin_u(t):
    """0..1 progress of the twins' lift (0 = in the rack, 1 = touching in the middle)."""
    return sm5((t - LIFT0) / (CLINK - LIFT0))


def twin_pos(b, t):
    """(x, y, scale) of twin b (0 = ball 7, 1 = ball 23): from its slot up an arc into the middle; a clink recoil."""
    sx, sy = slot(TWINS[b])
    tx, ty = TWIN_X[b], TWIN_Y
    u = twin_u(t)
    cxp, cyp = (sx + tx) / 2 + (-90 if b == 0 else 90), min(sy, ty) - 140
    x = (1 - u) ** 2 * sx + 2 * u * (1 - u) * cxp + u * u * tx
    y = (1 - u) ** 2 * sy + 2 * u * (1 - u) * cyp + u * u * ty
    s = 1.0 + (TWIN_S - 1.0) * ss(u)
    if t > CLINK:                                   # the clink: they knock apart a few px and settle back
        d = t - CLINK
        x += (-1 if b == 0 else 1) * 14 * math.exp(-d / 0.11) * abs(math.sin(d * 22))
    if t > CLINK + 0.4:                             # held: a slow breath, so the still never freezes
        s *= 1 + 0.012 * math.sin(2 * math.pi * (t - CLINK - 0.4) / 2.6)
        y += -4 * math.sin(2 * math.pi * (t - CLINK - 0.4) / 3.1 + b)
    return x, y, s


_v = 2 * ROLL[N - 1] - 1                            # invert flight_u's hang to find when ball 23's date locks
T_LOCK = LAUNCH[N - 1] + FLIGHT[N - 1] * (1 + math.copysign(abs(_v) ** (1 / 2.4), _v)) / 2


def people(t):
    return sum(1 for l in LAND if l <= t)


@lru_cache(None)
def _fan_rank(i):
    """rank (nearest first) of each earlier ball j as a target of ball i's fan."""
    order = sorted(range(i), key=lambda q: math.dist(slot(q), slot(i)))
    return {j: r for r, j in enumerate(order)}


def fan_alpha(i, j, t):
    """(grow 0..1, alpha 0..1) of the thread ball i fires to earlier ball j when it lands."""
    l = LAND[i]
    if i == N - 1 or t < l:
        return 0.0, 0.0
    t0 = l + FAN_STAGGER * _fan_rank(i)[j]
    g = ss((t - t0) / FAN_GROW)
    end = t0 + FAN_GROW + FAN_HOLD
    a = 1.0 - ss((t - end) / FAN_FADE)
    return g, a if t >= t0 else 0.0


def search_alpha(t):
    """Ball 23's 22 searching threads: grow once its date locks, fade at its landing (except the gold one)."""
    if T_LOCK <= t < LAND23:
        return ss((t - T_LOCK) / 0.3)
    if LAND23 <= t:
        return 1.0 - ss((t - LAND23) / 0.18)
    return 0.0


def web_alpha(rank, t):
    """The 253-pair web: pair number `rank` (0..252) joins in a quick cascade over WEB0..WEB1, then stays."""
    t0 = WEB0 + (WEB1 - WEB0 - 0.2) * rank / (PAIRS - 1)
    return ss((t - t0) / 0.2)


def camera(t):
    """World zoom around the rack/drum centre: a slow push over the run, a punch on the clink, a slow push in the hold."""
    z = 1.0 + 0.035 * ss((t - 0.5) / 11.0)
    z += 0.03 * ss((t - CLINK + 0.04) / 0.12) * (1 - ss((t - CLINK - 0.1) / 1.2))
    z += 0.025 * ss((t - CLINK - 0.3) / (DUR - CLINK - 0.3))
    return z


CAM_C = (CX, 900.0)
CNT = (812.0, 690.0)                                                   # the people counter, beside the drum (baseline)
