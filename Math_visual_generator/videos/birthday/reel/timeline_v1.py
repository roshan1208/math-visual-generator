"""birthday reel: the one seeded run, the beat timeline and the layout (1080x1920 design px). Pure data and functions.

The run: numpy default_rng(SEED).integers(0, 365, 23), 365 equally likely days, no Feb 29 (as in the long video).
SEED is the first seed whose run (a) starts on FEB 14 (the planned frame 0), (b) first repeats at ball 23 (the median:
23 people match 50.7% of the time, 22 only 47.6%), and (c) repeats a ball from the first half of the row, so the thread
crosses the shelf. The description says the run was picked to land on 23. verify.py re-runs the search.
"""
from __future__ import annotations

import datetime as dt
import math

import numpy as np

SEED = 53673
N = 23
DAYS = [int(d) for d in np.random.default_rng(SEED).integers(0, 365, N)]
DUR, FPS, BEAT = 20.0, 60, 0.5


def date_str(day):
    return (dt.date(2023, 1, 1) + dt.timedelta(day)).strftime("%b %d").upper().replace(" 0", " ")


LABELS = [date_str(d) for d in DAYS]
MATCH = next(j for j in range(N - 1) if DAYS[j] == DAYS[N - 1])          # 0-based index of ball 23's twin (ball 7)
NEAR = [(i, j) for i in range(N - 1) for j in range(i) if abs(DAYS[i] - DAYS[j]) in (1, 364)]   # one day apart


def p_match(n):
    """Chance that n people (365 equal days) include a shared birthday."""
    return 1 - math.prod((365 - k) / 365 for k in range(n))


# ---- beats ------------------------------------------------------------------------------------------------------
# balls 1..22 land on the beats 0.5 .. 11.0 s; ball 23 lands on the drop at 12.0 (bar 7), after a held breath
LAND = [BEAT * (i + 1) for i in range(N - 1)] + [12.0]
FLIGHT = [0.7] * (N - 1) + [1.1]
LAUNCH = [l - f for l, f in zip(LAND, FLIGHT)]                          # ball 1 launches at -0.2: it is mid-air at frame 0
ROLL = [0.16] * (N - 1) + [0.47]                                       # fraction of the flight the date keeps rolling
DROP = 12.0
T_CAP, T_CAVEAT, T_Q, T_FULL = 12.35, 13.6, 15.4, 16.3                  # payoff caption, caveat, open question, "full video"
EXIT0, EXIT1 = 17.6, 19.55                                             # the belt carries the row out
TEXT_OUT0 = 17.3                                                       # payoff texts leave from here
HEAD_IN0 = 18.95                                                       # frame-0 headline and rule return (gone 12.0 -> back)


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
BELT_SHIFT = 8 * PITCH_X         # the exit moves the belt a whole number of dimples: the tray looks the same after


def slot(i):
    return SHELF_X0 + (i % COLS) * PITCH_X, SHELF_Y0 + (i // COLS) * PITCH_Y


def belt(t):
    """Belt offset (px, negative = left): still during the run, then it speeds up and carries the row out."""
    t = t % DUR
    if t <= EXIT0:
        return 0.0
    u = min((t - EXIT0) / (EXIT1 - EXIT0), 1.0)
    e = u ** 2.2 / (u ** 2.2 + (1 - u) ** 1.6) if 0 < u < 1 else u
    return -BELT_SHIFT * e


def flight_u(i, t):
    """0..1 progress of ball i's flight (None if not flying). Ball 23 hangs at the apex (slow motion)."""
    t = t % DUR
    a, l = LAUNCH[i], LAND[i]
    if a < 0 and t > DUR + a:
        t -= DUR
    if not a <= t < l:
        return None
    u = (t - a) / (l - a)
    if i == N - 1:                                  # fast out, a long hang near the apex, fast in on the drop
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
    """Has ball i landed (and is it still on the belt)?"""
    t = t % DUR
    return LAND[i] <= t


def people(t):
    t = t % DUR
    n = sum(1 for l in LAND if l <= t)
    if t >= EXIT0 + 1.1:
        n = 0
    return n


def gauge(t):
    """The chance readout's bar fill (0..1 of the bar = 0..100%): eases to p_match(people) after each landing,
    drains during the exit."""
    t = t % DUR
    v = 0.0
    for k, l in enumerate(LAND):
        if t >= l:
            v = p_match(k) + (p_match(k + 1) - p_match(k)) * ss((t - l) / 0.25)
    if t > EXIT0:
        v *= 1 - ss((t - EXIT0) / (EXIT1 - 0.25 - EXIT0))
    return v


def camera(t):
    """World zoom around the shelf/drum centre: a slow push over the run, a punch on the drop, back to 1 by the seam."""
    t = t % DUR
    z = 1.0 + 0.035 * ss((t - 0.5) / 11.0)
    z += 0.025 * ss((t - DROP + 0.05) / 0.25) * (1 - ss((t - DROP - 0.3) / 1.6))
    z -= 0.035 * ss((t - EXIT0) / (EXIT1 - EXIT0 + 0.3))
    return z


CAM_C = (CX, 920.0)
