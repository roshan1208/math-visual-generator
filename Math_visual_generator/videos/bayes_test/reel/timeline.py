"""The bayes_test reel's clock: the city, the 11 positives, the lineup, the camera, the beat events and the text.
Shared by scene.py (picture), audio.py (sound) and verify.py. 120 BPM, 18 s = 9 bars, 1080x1920 @ 60 fps.

  0.0        frame 0: a night skyline of exactly 1,000 lit windows (1,000 people); 11 burn amber. "Which one is sick?"
  0.125-1.375 a scan band sweeps the city; each amber window flares as it passes (11 beeps on 16ths)
  1.0 / 2.0  "1 in 1,000 is sick." / "The test is 99% accurate."
  4.0-7.0    the 11 lift out of their windows into a two-row lineup (one lands per 8th); the city dims and blurs
  7.0        "Pick one."  (heartbeats)
  8.0-11.125 the truth: 10 go grey (quarters -> 8ths -> 16ths: a false alarm each)
  12.0       DROP (67%): the last one flares red, grows to the centre, shockwave. "Only 1 is sick."
  13.5/14.0  the why: the 10 grey settle in a row: "10 false alarms" / "1% of 999 healthy" (the city brightens: the 999)
  16.0       the landing: a heartbeat pulse and the resolving chord; held to 18.0, then a hard cut back to frame 0
   python timeline.py      write cuts.json and print the key numbers
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
DUR, FPS, BPM = 18.0, 60, 120.0
BEAT, BAR, S16 = 60 / BPM, 240 / BPM, 60 / BPM / 4
SEED = 1000
N_TOWN, SICK_RATE, ACC = 1000, 1 / 1000, 0.99

T_RULE1, T_RULE2, T_LIFT, T_PICK, T_TRUTH, T_DROP, T_WHY1, T_WHY2, T_LAND = 1.0, 2.0, 4.0, 7.0, 8.0, 12.0, 13.5, 14.0, 16.0
FLY = 0.5                                     # a positive's flight, window -> lineup slot (lands on the next beat)
LIFTS = [T_LIFT + k * 2 * S16 for k in range(11)]            # launches on 8ths; landings at +FLY
GREYS = [8.0, 8.5, 9.0, 9.5, 10.0, 10.25, 10.5, 10.75, 11.0, 11.125]
BEAM = [S16 * (k + 1) for k in range(11)]                    # the scan passes positive k (left to right)

# ---- city (px at 1080x1920, y down). (cols, rows) per tower: 1,000 windows exactly ----
TOWERS = [(5, 24), (6, 32), (5, 20), (7, 36), (6, 27), (6, 29)]
PX, PY, WW, WH, PAD, GAP = 21, 23, 11, 13, 9, 10
GROUND = 1330
CX = 470                                      # composition centre (the right 140 px is the like/comment rail)


def towers():
    """[(x0, y0, x1, y1, cols, rows)] building rectangles."""
    widths = [c * PX + 8 for c, _ in TOWERS]
    x = CX - (sum(widths) + GAP * (len(TOWERS) - 1)) / 2
    out = []
    for (c, r), w in zip(TOWERS, widths):
        h = r * PY + 13
        out.append((x, GROUND - h, x + w, GROUND, c, r))
        x += w + GAP
    return out


def windows():
    """Every window: arrays x, y (centre px), tower index, brightness. 1,000 rows, one per person."""
    xs, ys, ti = [], [], []
    for k, (x0, y0, x1, y1, c, r) in enumerate(towers()):
        for row in range(r):
            for col in range(c):
                xs.append(x0 + PAD + col * PX + WW / 2)
                ys.append(y0 + PAD + 5 + row * PY + WH / 2)
                ti.append(k)
    rng = np.random.default_rng(SEED)
    b = rng.uniform(0.35, 1.0, len(xs)) ** 0.8
    b[rng.random(len(xs)) < 0.08] *= 0.35     # curtains drawn: still a person, just a dimmer window
    return np.array(xs), np.array(ys), np.array(ti), b, rng.uniform(0, 0.45, len(xs))


WX, WY, WT, WB, WTINT = windows()
assert len(WX) == N_TOWN


def positives():
    """11 positive windows (1 sick + 10 false alarms), spread left to right so the scan meets them on 16ths."""
    rng = np.random.default_rng(SEED + 1)
    tw = towers()
    targets = np.linspace(WX.min() + 20, WX.max() - 20, 11)
    out = []
    for tx in targets:
        cols = np.unique(WX)
        cx = cols[np.argmin(np.abs(cols - tx))]
        cand = np.where(np.isclose(WX, cx))[0]
        k = WT[cand[0]]
        y0, y1 = tw[k][1], tw[k][3]
        cand = cand[(WY[cand] > y0 + 0.15 * (y1 - y0)) & (WY[cand] < y1 - 0.12 * (y1 - y0))]
        out.append(int(rng.choice(cand)))
    assert len(set(out)) == 11
    return out


POS = positives()                              # window index of positive k (k = 0..10, left to right)
SICK = 7                                       # the one truly sick: positive 7 (front row, right of centre)
GREY_ORDER = [int(k) for k in np.random.default_rng(SEED + 2).permutation([k for k in range(11) if k != SICK])]

# ---- lineup: back row 6 (even k), front row 5 (odd k); figure base size 120 x 200 px at scale 1 ----
FIG_W, FIG_H = 120, 200


def slot(k):
    if k % 2 == 0:
        return CX + (k // 2 - 2.5) * 140, 720, 0.82
    return CX + (k // 2 - 2) * 150, 905, 1.0


SURV = (CX, 760, 2.3)                          # the survivor after the drop (x, y, scale)
ROW_Y, ROW_S, ROW_P = 1150, 0.5, 84           # the 10 false alarms after the drop
ROW = {k: (CX + (i - 4.5) * ROW_P, ROW_Y, ROW_S) for i, k in enumerate(sorted(GREY_ORDER, key=lambda k: slot(k)[0]))}


def ease(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def ease_out(u, p=3):
    u = min(max(u, 0.0), 1.0)
    return 1 - (1 - u) ** p


def back_out(u, s=1.4):
    u = min(max(u, 0.0), 1.0) - 1
    return 1 + u * u * ((s + 1) * u + s)


def camera(t):
    """Skyline camera: (scale, dx, dy) about (CX, 960). A slow truck left, a push as the lineup forms, a punch on the drop."""
    s = 1.0 + 0.035 * ease(t / 4.0) + 0.085 * ease((t - T_LIFT) / 3.5) + 0.03 * ease((t - T_DROP) / 6.0)
    dx = 16 - 32 * ease(t / 7.0) - 10 * ease((t - 7.0) / 11.0)
    u = t - T_DROP
    if 0 <= u < 0.6:
        s += 0.025 * math.exp(-u / 0.12)
    return s, dx, -20 * ease((t - T_LIFT) / 3.5)


def city_look(t):
    """(brightness, blur px at 1080 wide) of the skyline: it steps back once the lineup forms."""
    b = 1.0 - 0.68 * ease((t - T_LIFT) / 2.0)
    b += 0.30 * ease((t - T_WHY2) / 0.4) * (1 - 0.5 * ease((t - T_LAND) / 1.5))   # the 999 healthy light up for the why
    return b, 11.0 * ease((t - T_LIFT) / 2.5)


def shake(t):
    dx = dy = 0.0
    for t0, a in ((0.0, 5.0), (T_DROP, 10.0), (T_LAND, 3.0)):
        u = t - t0
        if 0 <= u < 0.35:
            k = a * math.exp(-u / 0.08)
            dy += k * math.sin(u * 2 * math.pi * 13)
            dx += 0.4 * k * math.sin(u * 2 * math.pi * 10 + 1)
    return dx, dy


def figure(k, t, cam_xy):
    """State of positive k at t: (x, y, scale, amber 0..1, red 0..1, grey 0..1, flash 0..1, alpha). cam_xy maps a
    window centre to the screen (the flight starts where its window is right now). Before its launch it is a window."""
    t_l = LIFTS[k]
    wx, wy = cam_xy(WX[POS[k]], WY[POS[k]])
    sx, sy, ss = slot(k)
    u = (t - t_l) / FLY
    if u < 1:
        e = ease_out(max(u, 0.0), 3)
        x, y = wx + (sx - wx) * e, wy + (sy - wy) * e - 90 * math.sin(math.pi * min(max(u, 0), 1))
        s = 0.11 + (ss - 0.11) * back_out(max(u, 0.0), 1.2)
    else:
        x, y, s = sx, sy, ss
    grey = flash = red = 0.0
    if k != SICK:
        tg = GREYS[GREY_ORDER.index(k)]
        g = t - tg
        grey = ease(g / 0.22)
        flash = math.exp(-g / 0.07) if g >= 0 else 0.0
        if g >= 0:
            s *= 1 - 0.05 * ease(g / 0.22)
            y += 6 * ease(g / 0.22)
        m = ease((t - T_DROP) / 0.55)
        if m > 0:
            rx, ry, rs = ROW[k]
            x, y, s = x + (rx - x) * m, y + (ry - y) * m, s + (rs - s) * m
    else:
        d = t - T_DROP
        red = ease(d / 0.12)
        flash = math.exp(-d / 0.18) if d >= 0 else 0.0
        if d >= 0:
            m = back_out(d / 0.7, 1.1)
            x, y, s = x + (SURV[0] - x) * m, y + (SURV[1] - y) * m, s + (SURV[2] - s) * m
            p = t - T_LAND                      # the landing's heartbeat pulse
            if p >= 0:
                s *= 1 + 0.06 * math.exp(-p / 0.15) * math.sin(min(p / 0.15, 1) * math.pi)
        else:
            tension = ease((t - GREYS[-1]) / 0.8)         # the last one alone: it trembles before the drop
            x += 1.6 * tension * math.sin(t * 2 * math.pi * 23)
    return x, y, s, 1.0 - grey, red, grey, flash, 1.0


def ring(t):
    """Shockwave ring from the survivor: (radius px, alpha)."""
    out = []
    for t0, r1, a0 in ((T_DROP, 900, 1.0), (T_LAND, 520, 0.45)):
        u = (t - t0) / 1.1
        if 0 <= u < 1:
            out.append((40 + r1 * ease_out(u, 3), a0 * (1 - u) ** 1.6))
    return out


def beam(t):
    """x of the scan band (px, screen) passing positive k at BEAM[k]; None when off screen."""
    if t < 0 or t > BEAM[-1] + 0.35:
        return None
    xs = [WX[POS[k]] for k in range(11)]
    ts = [0.0] + BEAM + [BEAM[-1] + 0.35]
    xs = [xs[0] - (xs[1] - xs[0])] + xs + [xs[-1] + 2.8 * (xs[-1] - xs[-2])]
    return float(np.interp(t, ts, xs))


def beam_flare(k, t):
    d = t - BEAM[k]
    return math.exp(-d / 0.22) if d >= 0 else 0.0


# ---- beat events (cuts.json): every one on the 120 BPM 16th grid ----
def events():
    ev = [(0.0, "hit")] + [(b, "scan") for b in BEAM] + [(T_RULE2, "rule")]
    ev += [(t, "heart") for t in (2.5, 3.0, 3.5)]
    ev += [(t + FLY, "land") for t in LIFTS] + [(T_LIFT, "lift")]
    ev += [(T_PICK + 0.5, "heart"), (T_PICK, "pick")]
    ev += [(t, "grey") for t in GREYS] + [(T_DROP, "drop"), (T_WHY1, "why"), (T_WHY2, "why2"), (T_LAND, "land_final")]
    seen, out = set(), []
    for t, k in sorted(ev):
        if round(t, 4) not in seen:
            seen.add(round(t, 4))
            out.append((t, k))
    return out


TEXT = {  # key: (text, start, end, size px, colour key, y centre px, font)
    "bet": ("Which one is sick?", -1.0, T_DROP - 0.16, 92, "INK", 300, "serif"),
    "rule1": ("1 in 1,000 is sick.", T_RULE1, T_LIFT - 0.1, 62, "INK", 1400, "serif"),
    "rule2": ("The test is 99% accurate.", T_RULE2, T_LIFT - 0.1, 50, "DIM", 1468, "sans"),
    "pick": ("Pick one.", T_PICK, T_TRUTH - 0.06, 64, "AMBER", 1110, "serif"),
    "only": ("Only 1 is sick.", T_DROP + 0.05, DUR + 1, 96, "INK", 300, "serif"),
    "why1": ("10 false alarms", T_WHY1, DUR + 1, 60, "INK", 1262, "serif"),
    "why2": ("1% of 999 healthy people", T_WHY2, DUR + 1, 46, "DIM", 1328, "sans"),
}


def flicker(t, a):
    """Text switches on like a window light: on, off, on, dim, on (0.3 s)."""
    u = t - a
    if u < 0:
        return 0.0
    for t0, t1, v in ((0.0, 0.04, 1.0), (0.04, 0.08, 0.15), (0.08, 0.14, 0.9), (0.14, 0.19, 0.35), (0.19, 0.3, 0.85 + 0.15 * (u - 0.19) / 0.11)):
        if t0 <= u < t1:
            return v
    return 1.0


def text_alpha(key, t):
    s, a, b, *_ = TEXT[key]
    if t < a or t >= b + 0.12:
        return 0.0
    out = flicker(t, a) if a > 0 else 1.0
    if t > b:
        out *= max(0.0, 1 - (t - b) / 0.12)
    return out


def main():
    ev = events()
    (HERE / "cuts.json").write_text(json.dumps({"source": "own 120 BPM grid (no trend sound)", "bpm": BPM,
                                                "cuts": [round(t, 4) for t, _ in ev], "kinds": [k for _, k in ev]}, indent=1))
    off = [t for t, _ in ev if abs(t / S16 - round(t / S16)) > 1e-6]
    print(f"{len(ev)} beat events, off the 16th grid: {off}")
    print("towers:", [(round(a), round(b), round(c)) for a, b, c, *_ in towers()], "windows:", len(WX))
    print("positives (window, x, y):", [(p, round(WX[p]), round(WY[p])) for p in POS])
    print("grey order:", GREY_ORDER, " sick:", SICK)
    p_pos = SICK_RATE * ACC + (1 - SICK_RATE) * (1 - ACC)
    print(f"expected positives per 1,000: {N_TOWN * p_pos:.2f}; P(sick | positive) = {SICK_RATE * ACC / p_pos:.4f}")
    print(f"drop at {T_DROP} s = {T_DROP / DUR:.0%}; held {DUR - T_DROP:.1f} s")


if __name__ == "__main__":
    main()
