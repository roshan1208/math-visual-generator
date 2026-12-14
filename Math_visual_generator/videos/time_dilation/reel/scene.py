"""time_dilation reel renderer (engine "python"): numpy, linear light, one true-scale atmosphere (timeline.py).
   python scene.py peek 0 0.5 1.5 ...   build/peek/<t>.png (540x960)
   python scene.py still <t> <out.png>  one 1080x1920 frame
   python scene.py overview [fps] | draft | hd | card
"""
from __future__ import annotations

import math
import subprocess
import sys
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.ndimage import gaussian_filter

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import timeline as T  # noqa: E402

FF = imageio_ffmpeg.get_ffmpeg_exe()
BUILD = HERE / "build"
F_HEAD, F_SEMI = "C:/Windows/Fonts/seguibl.ttf", "C:/Windows/Fonts/seguisb.ttf"

# palette: night navy background, ice-cyan for the muon and Earth's clock, amber only for its own clock (the answer);
# rose marks "should be dead"
PAL = {"INK": (238, 243, 255), "DIM": (138, 152, 186), "CYAN": (128, 222, 255), "AMBER": (255, 186, 74),
       "ROSE": (255, 96, 116)}


def lin(a):
    a = np.asarray(a, np.float32) / 255
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4).astype(np.float32)


def to_srgb(l):
    l = np.clip(l, 0, 1)
    return np.where(l <= 0.0031308, l * 12.92, 1.055 * np.power(l, 1 / 2.4) - 0.055)


def col(key, k=1.0):
    return lin(np.array(PAL[key])) * k


CYAN_L = lin(np.array([110, 214, 255]))
WHITE_L = np.array([1.0, 1.0, 1.0], np.float32)
AMBER_L = col("AMBER")
ROSE_L = col("ROSE")


def _ss(u):
    u = np.clip(u, 0, 1)
    return u * u * (3 - 2 * u)


def _win(t, a, b, fin=0.22, fout=0.22):
    if t < a or t > b:
        return 0.0
    return float(min(1.0, (t - a) / fin if fin else 1.0, (b - t) / fout if fout else 1.0))


# ---- the world's static layers (cached per frame size) -----------------------------------------------------------
SKY_H = np.array([-0.01, 0.0, 0.5, 1.5, 4.0, 8.0, 12.0, 15.0, 18.0])
SKY_C = lin(np.array([[78, 50, 74], [74, 52, 80], [40, 42, 88], [27, 36, 84], [18, 28, 68], [12, 19, 50], [8, 13, 36],
                      [6, 9, 26], [4, 6, 16]]))


def sky_rows(h):
    """Linear sky colour per altitude (km): a warm glow on the horizon, deep navy up high."""
    return np.stack([np.interp(h, SKY_H, SKY_C[:, c]) for c in range(3)], -1).astype(np.float32)


@lru_cache(None)
def stars(W, H):
    k = W / 1080
    rng = np.random.default_rng(7)
    layers = []
    for g in range(3):
        layer = np.zeros((H, W), np.float32)
        n = 110
        xs, ys = rng.uniform(0, W, n), rng.uniform(0, H, n)
        mag = rng.uniform(0.03, 0.35, n) ** 1.7
        for x, y, m in zip(xs, ys, mag):
            layer[int(y), int(x)] += m
        layer = gaussian_filter(layer, 0.65 * k) * (2 * math.pi * (0.65 * k) ** 2)
        layers.append(layer)
    return layers


@lru_cache(None)
def cloud_tex():
    """A night cloud deck 0.7-3.0 km over world x 0..1080: fbm puffs with flat-ish bottoms (rows = altitude)."""
    rng = np.random.default_rng(31)
    Hh, Ww = 360, 1800
    f = np.zeros((Hh, Ww), np.float32)
    for s, a in ((60, 1.0), (24, 0.55), (9, 0.3), (3.5, 0.15)):
        f += a * gaussian_filter(rng.normal(0, 1, (Hh, Ww)).astype(np.float32), (s * 0.45, s), mode="wrap")
    f = (f - f.mean()) / f.std()
    h = np.linspace(3.0, 0.7, Hh)[:, None]                         # row 0 = 3.0 km
    prof = np.exp(-((h - 1.75) / 0.55) ** 2)                        # thickest at ~1.75 km
    base = np.clip((h - 0.95) / 0.25, 0, 1)                         # flat-ish bottoms
    d = np.clip((f * 0.55 + prof * 1.35 - 0.9), 0, 1) * base
    return gaussian_filter(d, 1.2).astype(np.float32)


@lru_cache(None)
def ground_lights():
    """City lights on the plain below the horizon: world x, depth below the horizon (0 = horizon), brightness."""
    rng = np.random.default_rng(5)
    n = 900
    depth = rng.power(0.35, n) * 4.0                               # crowd towards the horizon
    x = rng.uniform(-200, 1300, n)
    for cx in (180, 720, 1010):                                     # three towns
        m = 160
        x = np.concatenate([x, rng.normal(cx, 70, m)])
        depth = np.concatenate([depth, rng.power(0.5, m) * 1.4 + 0.05])
    b = rng.uniform(0.2, 1.0, len(x)) ** 2
    warm = rng.random(len(x)) < 0.8
    return x, depth, b, warm


def bilinear(tex, u, v):
    h, w = tex.shape[:2]
    u = np.clip(u, 0, w - 1.001)
    v = np.clip(v, 0, h - 1.001)
    u0, v0 = np.floor(u).astype(np.int32), np.floor(v).astype(np.int32)
    fu, fv = u - u0, v - v0
    return (tex[v0, u0] * (1 - fu) * (1 - fv) + tex[v0, u0 + 1] * fu * (1 - fv) + tex[v0 + 1, u0] * (1 - fu) * fv
            + tex[v0 + 1, u0 + 1] * fu * fv)


# ---- drawing primitives (all in screen px of the W x H frame, additive into linear buffers) ----------------------
def blob(E, x, y, r, c, inten):
    H, W = E.shape[:2]
    R = 3.2 * r
    x0, x1, y0, y1 = int(max(0, x - R)), int(min(W, x + R + 1)), int(max(0, y - R)), int(min(H, y + R + 1))
    if x0 >= x1 or y0 >= y1 or inten <= 0:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32) + 0.5
    g = np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * r * r))
    E[y0:y1, x0:x1] += np.asarray(c, np.float32) * (g * inten)[..., None]


def seg(E, x0, y0, x1, y1, w, c0, c1):
    """Anti-aliased line of width w px, colour (intensity included) fading from c0 at (x0, y0) to c1 at (x1, y1)."""
    H, W = E.shape[:2]
    pad = w + 2
    bx0, bx1 = int(max(0, min(x0, x1) - pad)), int(min(W, max(x0, x1) + pad + 1))
    by0, by1 = int(max(0, min(y0, y1) - pad)), int(min(H, max(y0, y1) + pad + 1))
    if bx0 >= bx1 or by0 >= by1:
        return
    yy, xx = np.mgrid[by0:by1, bx0:bx1].astype(np.float32) + 0.5
    dx, dy = x1 - x0, y1 - y0
    L2 = max(dx * dx + dy * dy, 1e-6)
    u = np.clip(((xx - x0) * dx + (yy - y0) * dy) / L2, 0, 1)
    d = np.hypot(xx - (x0 + u * dx), yy - (y0 + u * dy))
    cov = np.clip(w / 2 + 0.5 - d, 0, 1)
    c0, c1 = np.asarray(c0, np.float32), np.asarray(c1, np.float32)
    E[by0:by1, bx0:bx1] += (c0 * (1 - u[..., None]) + c1 * u[..., None]) * cov[..., None]


def ring(E, x, y, r, w, c, inten):
    H, W = E.shape[:2]
    R = r + 3 * w
    x0, x1, y0, y1 = int(max(0, x - R)), int(min(W, x + R + 1)), int(max(0, y - R)), int(min(H, y + R + 1))
    if x0 >= x1 or y0 >= y1 or inten <= 0:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32) + 0.5
    d = np.abs(np.hypot(xx - x, yy - y) - r)
    E[y0:y1, x0:x1] += np.asarray(c, np.float32) * (np.exp(-(d / w) ** 2) * inten)[..., None]


def rect(img, x0, y0, x1, y1, c, a=1.0, add=True):
    """Axis-aligned rectangle with fractional (anti-aliased) edges."""
    H, W = img.shape[:2]
    r0, r1, c0_, c1_ = int(max(0, math.floor(y0))), int(min(H, math.ceil(y1))), int(max(0, math.floor(x0))), int(min(W, math.ceil(x1)))
    if r0 >= r1 or c0_ >= c1_:
        return
    yy = np.arange(r0, r1, dtype=np.float32)[:, None] + 0.5
    xx = np.arange(c0_, c1_, dtype=np.float32)[None, :] + 0.5
    cov = np.clip(np.minimum(yy - y0, y1 - yy) + 0.5, 0, 1) * np.clip(np.minimum(xx - x0, x1 - xx) + 0.5, 0, 1) * a
    c = np.asarray(c, np.float32)
    if add:
        img[r0:r1, c0_:c1_] += c * cov[..., None]
    else:
        img[r0:r1, c0_:c1_] = img[r0:r1, c0_:c1_] * (1 - cov[..., None]) + c * cov[..., None]


def dashed_h(img, y, xa, xb, w, c, a, dash, gap, phase=0.0):
    H, W = img.shape[:2]
    r0, r1 = int(max(0, y - w - 2)), int(min(H, y + w + 2))
    if r0 >= r1:
        return
    yy = np.arange(r0, r1, dtype=np.float32)[:, None] + 0.5
    xx = np.arange(W, dtype=np.float32)[None, :] + 0.5
    cov = np.clip(w / 2 + 0.5 - np.abs(yy - y), 0, 1) * np.clip(np.minimum(xx - xa, xb - xx) + 0.5, 0, 1)
    p = dash + gap
    m = np.mod(xx - xa + phase, p)
    cov = cov * np.clip(np.minimum(m, dash - m) + 0.5, 0, 1)
    img[r0:r1] += np.asarray(c, np.float32) * (cov * a)[..., None]


# ---- the hero muon -----------------------------------------------------------------------------------------------
_TP = np.linspace(0, T.T_LAND, 4000)
_HP = np.array([T.hero_h(t) for t in _TP])


def t_pass(h):
    """Reel time at which the hero passed altitude h (vectorised)."""
    return np.interp(-np.asarray(h), -_HP, _TP)


def hero(E, t, cam, k):
    hh = T.hero_h(t)
    _, yb = T.to_screen(t, T.HERO_X, T.H0, cam)
    _, yh = T.to_screen(t, T.HERO_X, hh, cam)
    H, W = E.shape[:2]
    x = T.HERO_X * k
    fade = 1.0 - _ss((t - T.TRAIL_FADE[0]) / (T.TRAIL_FADE[1] - T.TRAIL_FADE[0]))
    if fade > 0 and t > 0:
        # the trail: every altitude it passed, bright where it just was, a lasting faint thread behind
        r0, r1 = int(max(0, yb * k - 2)), int(min(H, yh * k + 1))
        if r1 > r0:
            ys = np.arange(r0, r1, dtype=np.float32) + 0.5
            z, hc = cam
            h_rows = hc - (ys / k - 960.0) / (T.S * z)
            age = t - t_pass(h_rows)
            br = (0.3 + 0.7 * np.exp(-np.clip(age, 0, None) / 0.7)) * fade
            endcov = np.clip(yh * k - ys + 0.5, 0, 1) * np.clip(ys - yb * k + 0.5, 0, 1)
            wcore = (1.1 + 1.6 * np.exp(-np.clip(age, 0, None) / 0.5)) * k
            c0, c1 = int(max(0, x - 8 * k)), int(min(W, x + 8 * k + 1))
            xx = np.arange(c0, c1, dtype=np.float32)[None, :] + 0.5
            cov = np.clip(wcore[:, None] / 2 + 0.5 - np.abs(xx - x), 0, 1)
            E[r0:r1, c0:c1] += CYAN_L * (cov * (br * endcov * 1.6)[:, None])[..., None]
    if 0 <= t < T.T_LAND:
        # the head: a white-hot point with a short motion smear (it moves several px per frame)
        v = (yh - T.to_screen(t - 1 / 60, T.HERO_X, T.hero_h(max(t - 1 / 60, 0)), T.camera(t - 1 / 60))[1]) * k
        seg(E, x, yh * k - max(abs(v), 1.0), x, yh * k, 3.6 * k, WHITE_L * 0.6, WHITE_L * 3.0)
        blob(E, x, yh * k, 2.4 * k, WHITE_L, 5.0)
        blob(E, x, yh * k, 9 * k, CYAN_L, 0.55)


# ---- the cosmic ray, its shower, and the rain of other muons -------------------------------------------------------
def collision(E, t, cam, k):
    cx, cy = T.to_screen(t, T.HERO_X, T.H0, cam)
    cx, cy = cx * k, cy * k
    z = cam[0]
    tt = t - T.DUR if t > T.DUR - 1.0 else t                       # time since the impact (negative before it)
    # the primary: a violet-white streak falling in from space over the last PRIMARY_IN s
    if -T.PRIMARY_IN <= tt < 0.18:
        span = 2.2                                                  # km it covers before the impact
        hp = T.H0 + span * max(0.0, -tt) / T.PRIMARY_IN
        _, yp = T.to_screen(t, T.HERO_X, hp, cam)
        tail = min(T.H0 + span * 1.2, hp + 1.4)
        _, yt = T.to_screen(t, T.HERO_X, tail, cam)
        a = 1.0 if tt < 0 else max(0.0, 1 - tt / 0.18)
        c = lin(np.array([210, 200, 255]))
        ytop = 470 * k                                              # it fades in below the words, never across them
        if yp * k > ytop:
            yt2 = max(yt * k, ytop)
            seg(E, cx, yt2, cx, yp * k, 2.6 * k, c * 0.0, c * 2.2 * a * min(1, (yp * k - ytop) / (90 * k)))
        if tt < 0.03 and yp * k > ytop:
            blob(E, cx, yp * k, 2.6 * k, WHITE_L, 3.0)
    # the impact flash (rises over the last 60 ms, so frame 0 is lit) and a shock ring
    if -0.06 <= tt < 1.2:
        f = 1.35 * (1 + tt / 0.06) ** 2 if tt < 0 else math.exp(-tt / 0.16) + 0.35 * math.exp(-tt / 0.6)
        blob(E, cx, cy, 6 * k, WHITE_L, 3.5 * f)
        blob(E, cx, cy, 26 * k, lin(np.array([190, 210, 255])), 0.9 * f)
        blob(E, cx, cy, 90 * k, lin(np.array([90, 120, 230])), 0.16 * f)
    if 0 <= tt < 0.9:
        r = (30 + 330 * (1 - math.exp(-tt / 0.22))) * k
        ring(E, cx, cy, r, 3.5 * k, lin(np.array([170, 200, 255])), 0.9 * (1 - tt / 0.9) ** 1.5)
    # the shower: a cone of short-lived sparks thrown downward
    if 0 <= tt < 1.4:
        rng = np.random.default_rng(3)
        for i in range(44):
            ang = math.radians(rng.normal(0, 16))
            sp = rng.uniform(260, 620)                               # px/s at z = 4.5 (scaled with z)
            life = rng.uniform(0.25, 1.1)
            if tt > life + 0.25:
                continue
            d0 = sp * min(tt, life) * z / 4.5
            d1 = max(0.0, d0 - sp * 0.07 * z / 4.5)
            sx, sy = math.sin(ang), math.cos(ang)
            a = (1 - min(tt, life) / life * 0.5) * (1.0 if tt <= life else max(0.0, 1 - (tt - life) / 0.25))
            c = (CYAN_L if i % 3 else lin(np.array([200, 180, 255]))) * 1.1 * a
            seg(E, cx + sx * d1 * k, cy + sy * d1 * k, cx + sx * d0 * k, cy + sy * d0 * k, 1.5 * k, c * 0.2, c)


def rain(E, t, cam, k):
    L, live = T.rain_state(t)
    z = cam[0]
    for m, b, span in live:
        s = L - b
        if s < 0:
            continue
        cth, tth = math.cos(m["th"]), math.tan(m["th"])
        hx = lambda h: m["x"] + (m["hb"] - h) * T.S * tth          # world x along its path (world px per km = S)
        trail_km = 0.95
        tint = 0.42 + 0.25 * ((m["seed"] * 37) % 7) / 6
        scripted = m["seed"] >= 100
        if scripted:
            tint = 0.62
        if s <= span:
            h = m["hb"] - T.V * cth * s
            ht = min(m["hb"], h + trail_km)
            x0, y0 = T.to_screen(t, hx(ht), ht, cam)
            x1, y1 = T.to_screen(t, hx(h), h, cam)
            seg(E, x0 * k, y0 * k, x1 * k, y1 * k, 1.3 * k, CYAN_L * 0.0, CYAN_L * tint)
            blob(E, x1 * k, y1 * k, 1.6 * k, WHITE_L, 1.2 * tint)
        else:
            t_end = T.lab_inv(b + span)
            age = t - t_end
            h = max(m["hd"], 0.0)
            ht = min(m["hb"], h + trail_km)
            a = math.exp(-age / 0.35)
            if a > 0.01:
                x0, y0 = T.to_screen(t, hx(ht), ht, cam)
                x1, y1 = T.to_screen(t, hx(h), h, cam)
                seg(E, x0 * k, y0 * k, x1 * k, y1 * k, 1.3 * k, CYAN_L * 0.0, CYAN_L * tint * a)
            if age < 0.7:
                xd, yd = T.to_screen(t, hx(h), h, cam)
                xd, yd = xd * k, yd * k
                if m["hd"] > 0:                                     # a decay: a pop and two daughters flying apart
                    f = math.exp(-age / 0.12)
                    blob(E, xd, yd, 3 * k, WHITE_L, 2.2 * f * (1.4 if scripted else 1.0))
                    blob(E, xd, yd, 14 * k, CYAN_L, 0.35 * f * (1.6 if scripted else 1.0))
                    rng = np.random.default_rng(m["seed"])
                    for j in range(2):
                        ang = m["th"] + (1 if j else -1) * rng.uniform(0.3, 0.9)
                        dd = (40 + 110 * (1 - math.exp(-age / 0.2))) * k * (0.6 + 0.4 * z / 3.6)
                        aa = max(0.0, 1 - age / 0.7)
                        cc = (lin(np.array([255, 170, 210])) if j else lin(np.array([200, 255, 230]))) * 0.9 * aa
                        seg(E, xd + math.sin(ang) * dd * 0.55, yd + math.cos(ang) * dd * 0.55, xd + math.sin(ang) * dd,
                            yd + math.cos(ang) * dd, 1.2 * k, cc * 0.1, cc)
                else:                                               # reached the ground: a faint blip
                    f = math.exp(-age / 0.2)
                    blob(E, xd, yd, 6 * k, CYAN_L, 0.5 * f)


# ---- ground, detector ---------------------------------------------------------------------------------------------
def detector(img, E, t, cam, k):
    x, y = T.to_screen(t, T.DET_X, 0.0, cam)
    x, y = x * k, y * k
    w, h = 190 * k, 40 * k
    rect(img, x - w / 2, y - 4 * k, x + w / 2, y + h, lin(np.array([16, 20, 32])), 1.0, add=False)
    rect(img, x - w / 2, y - 4 * k, x + w / 2, y - 1 * k, CYAN_L * 0.55, 1.0)            # the scintillator's lit top
    for i in range(7):                                                                  # its readout LEDs
        rect(img, x - w / 2 + (16 + 24 * i) * k, y + 14 * k, x - w / 2 + (26 + 24 * i) * k, y + 18 * k,
             CYAN_L * (0.25 if i != 3 else 0.5), 1.0)
    tt = t - T.T_LAND
    if 0 <= tt < 3.0:
        f = math.exp(-tt / 0.35) + 0.25 * math.exp(-tt / 1.6)
        blob(E, x, y - 2 * k, 7 * k, WHITE_L, 4.0 * f)
        blob(E, x, y - 2 * k, 34 * k, AMBER_L, 1.0 * f)
        blob(E, x, y - 2 * k, 120 * k, AMBER_L, 0.14 * f)
        rect(E, x - w / 2, y - 4 * k, x + w / 2, y - 1 * k, AMBER_L * 2.0 * f, 1.0)
        if tt < 1.1:
            ring(E, x, y - 2 * k, (24 + 420 * (1 - math.exp(-tt / 0.3))) * k, 3 * k, AMBER_L, 1.1 * (1 - tt / 1.1) ** 1.5)


def ground(img, t, cam, k):
    H, W = img.shape[:2]
    z, hc = cam
    _, yg = T.to_screen(t, 0, 0.0, cam)
    yg *= k
    if yg >= H:
        return
    r0 = int(max(0, math.floor(yg)))
    ys = np.arange(r0, H, dtype=np.float32) + 0.5
    depth = (ys / k - yg / k) / (T.S * z)                          # km below the horizon line, in screen terms
    land = lin(np.array([7, 8, 14])) * (1 - 0.45 * np.clip(depth / 3, 0, 1))[:, None]
    cov = np.clip(ys - yg, 0, 1)[:, None]
    img[r0:H] = img[r0:H] * (1 - cov[..., None]) + land[:, None, :] * cov[..., None]
    # a thin haze line where land meets sky
    rows = np.arange(max(0, int(yg - 30 * k)), min(H, int(yg + 8 * k)))
    if len(rows):
        g = np.exp(-((rows + 0.5 - yg) / (6 * k)) ** 2)
        img[rows] += lin(np.array([70, 80, 120]))[None, :] * 0.5 * g[:, None, None]
    # town lights
    x, d, b, warm = ground_lights()
    sx = (T.HERO_X + (x - T.HERO_X) * z) * k
    sy = yg + d * T.S * z * k * 0.35
    m = (sx > -4) & (sx < W + 4) & (sy > yg + 1) & (sy < H - 1)
    if m.any():
        acc = np.zeros((H, W), np.float32)
        accw = np.zeros((H, W), np.float32)
        xi, yi = np.clip(sx[m].astype(int), 0, W - 1), np.clip(sy[m].astype(int), 0, H - 1)
        np.add.at(acc, (yi, xi), b[m] * (0.25 + 0.75 * np.clip(1 - d[m] / 4, 0, 1)))
        np.add.at(accw, (yi, xi), (b[m] * warm[m]))
        sig = 0.8 * k * max(1.0, z / 3)
        acc = gaussian_filter(acc, sig) * 2 * math.pi * sig * sig
        img += acc[..., None] * lin(np.array([255, 190, 120]))[None, None, :] * 0.9


def clouds(img, E, t, cam, k):
    H, W = img.shape[:2]
    z, hc = cam
    ys = np.arange(H, dtype=np.float32) + 0.5
    h = hc - (ys / k - 960.0) / (T.S * z)
    rows = np.where((h > 0.7) & (h < 3.0))[0]
    if not len(rows):
        return
    tex = cloud_tex()
    th, tw = tex.shape
    xs = np.arange(W, dtype=np.float32) + 0.5
    wx = T.HERO_X + (xs / k - T.HERO_X) / z                         # world x of each column
    drift = 18.0 * t / T.DUR * 0                                    # (still: loop-safe)
    u = (wx + drift) / 1080 * (tw - 1)
    v = (3.0 - h[rows]) / 2.3 * (th - 1)
    d = bilinear(tex, np.broadcast_to(u[None, :], (len(rows), W)), np.broadcast_to(v[:, None], (len(rows), W)))
    hr = h[rows][:, None]
    top = np.clip((hr - 1.0) / 1.6, 0, 1)
    c = (lin(np.array([40, 46, 70]))[None, None, :] * (0.55 + 0.45 * top[..., None])
         + lin(np.array([70, 44, 48]))[None, None, :] * (1 - top[..., None]) * 0.6)
    a = (d * 0.7)[..., None]
    img[rows] = img[rows] * (1 - a) + c * a
    E[rows] *= (1 - 0.35 * a)


# ---- words and gauges ----------------------------------------------------------------------------------------------
_FONTS = {}


def font(path, size):
    key = (path, int(size))
    if key not in _FONTS:
        _FONTS[key] = ImageFont.truetype(path, int(size))
    return _FONTS[key]


def fmt_us(v):
    return f"{v:.2f} µs" if v < 10 else f"{v:.1f} µs"


def panel_y(t, cam):
    _, yh = T.to_screen(t, T.HERO_X, T.hero_h(t), cam)
    return float(np.clip(yh - 124, 300, 1010))           # the panel sits above-right of the head


def ruler_fade(y):
    """The ruler gives way under the headline (top) and above the bottom band."""
    return float(np.clip((y - 470) / 60, 0, 1) * np.clip((1490 - y) / 30, 0, 1))


def text_layer(t, W, H, cam):
    k = W / 1080
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d, ds = ImageDraw.Draw(layer), ImageDraw.Draw(shadow)

    def put(x, y, s, f, rgb, a, anchor="la"):
        if a <= 0.003:
            return
        ds.text((x, y + 3 * k), s, font=f, fill=(0, 0, 0, int(235 * a)), anchor=anchor)
        ds.text((x, y), s, font=f, fill=(0, 0, 0, int(170 * a)), anchor=anchor)
        d.text((x, y), s, font=f, fill=(*rgb, int(255 * a)), anchor=anchor)

    # the headline (top-left, two lines; fades up with a short rise)
    for t0, t1, lines, ck in T.HEAD:
        tt = t if t0 < T.DUR - 1 else t
        a = _win(tt, t0, t1, 0.08 if abs(t0 - 2.92) < 1e-6 else 0.2, 0.15 if abs(t1 - 2.92) < 1e-6 else 0.22)
        if a <= 0:
            continue
        rise = (1 - min(1, (tt - t0) / 0.25)) * 18 * k if t0 > 0 else 0
        f = font(F_HEAD, 86 * k)
        for i, s in enumerate(lines):
            put(44 * k, 236 * k + rise + i * 92 * k, s, f, PAL[ck] if i == 1 else PAL["INK"], a)
    fsub = font(F_SEMI, 42 * k)
    for t0, t1, s in T.SUB:
        a = _win(t, t0, t1, 0.2, 0.22)
        rise = (1 - min(1, max(0, t - t0) / 0.25)) * 12 * k
        put(46 * k, 438 * k + rise, s, fsub, PAL["INK"], a * 0.95)

    z, hc = cam
    # the altitude ruler's labels (left edge); a label fades as it passes behind the altitude readout
    _, yh = T.to_screen(t, T.HERO_X, T.hero_h(t), cam)
    hero_on = 0 <= t < T.T_LAND
    alt_a = _win(t, 0.35, T.T_LAND + 0.6, 0.3, 0.4)
    fr = font(F_SEMI, 25 * k)
    for km in range(0, 16):
        _, y = T.to_screen(t, 0, km, cam)
        if y < 230 or y > 1490:
            continue
        if z < 1.6 and km % 5:
            continue
        near = np.clip((abs(y - yh) - 26) / 30, 0, 1) if alt_a > 0 else 1.0
        near *= ruler_fade(y)
        put(96 * k, y * k, f"{km} km" if km else "sea level", fr, PAL["DIM"], 0.9 * near, anchor="lm")
    fn = font(F_SEMI, 22 * k)
    for hh, s in ((11.0, "airliners"), (8.85, "Everest")):
        _, y = T.to_screen(t, 0, hh, cam)
        if 240 < y < 1480 and z > 1.6:
            near = np.clip((abs(y - yh) - 26) / 30, 0, 1) * ruler_fade(y)
            put((96 + (70 if hh == 11.0 else 0)) * k, (y + (0 if hh == 11.0 else 0)) * k, ("· " if hh == 11.0 else "") + s,
                fn, PAL["DIM"], 0.75 * near, anchor="lm")
    if alt_a > 0:
        hval = T.hero_h(min(t, T.T_LAND))
        put(96 * k, yh * k, f"{hval:.1f} km", font(F_HEAD, 31 * k), PAL["CYAN"], alt_a, anchor="lm")

    # the dashed line's label
    _, yl = T.to_screen(t, 0, T.H_LINE, cam)
    a = max(_win(t, *T.LINE_LABEL, 0.25, 0.3), _win(t, *T.LINE_LABEL2, 0.2, 0.25)) * ruler_fade(yl)
    if a > 0:                                                       # right of the head, under the line: clear of the panel
        put(930 * k, (yl + 12) * k, "SHOULD DIE HERE", font(F_HEAD, 27 * k), PAL["ROSE"], a, anchor="ra")
        put(930 * k, (yl + 44) * k, "after 660 m", font(F_SEMI, 24 * k), PAL["DIM"], a, anchor="ra")

    # the readout panel riding with the muon
    a = _win(t, *T.PANEL, 0.25, 0.35)
    if a > 0:
        y0 = panel_y(t, cam)
        x0 = 492 * k
        L = T.earth_us(min(t, T.T_LAND))
        dead = t >= T.T_LINE
        put(x0, y0 * k, "EARTH'S CLOCK", font(F_SEMI, 24 * k), PAL["DIM"], a)
        put(x0, (y0 + 26) * k, fmt_us(L), font(F_HEAD, 54 * k), PAL["ROSE"] if dead else PAL["INK"], a)
        if dead:
            put(x0, (y0 + 92) * k, f"= {L / T.TAU_US:.1f} lifetimes", font(F_SEMI, 27 * k), PAL["ROSE"], a * _win(t, T.T_LINE, 99, 0.2, 0))
        b = a * _win(t, T.OWN_REVEAL, 99, 0.22, 0)
        if b > 0:
            rise = (1 - min(1, (t - T.OWN_REVEAL) / 0.25)) * 14 * k
            o = T.own_us(min(t, T.T_LAND))
            put(x0, (y0 + 150) * k + rise, "ITS OWN CLOCK", font(F_SEMI, 24 * k), PAL["AMBER"], b)
            put(x0, (y0 + 176) * k + rise, fmt_us(o), font(F_HEAD, 54 * k), PAL["AMBER"], b)
            put(x0, (y0 + 242) * k + rise, f"= {o / T.TAU_US:.1f} lifetimes", font(F_SEMI, 27 * k), PAL["AMBER"], b)

    # the detector's label
    _, yg = T.to_screen(t, 0, 0.0, cam)
    a = float(np.clip((1488 - (yg + 18)) / 20, 0, 1))              # beside the slab; fades before the bottom band
    if a > 0:
        put((T.DET_X + 108) * k, (yg + 18) * k, "DETECTOR", font(F_SEMI, 22 * k), PAL["DIM"], 0.85 * a, anchor="lm")

    shadow = shadow.filter(ImageFilter.GaussianBlur(6 * k))
    out = Image.alpha_composite(shadow, layer)
    return np.asarray(out, np.float32) / 255


def gauges(img, t, cam, k):
    """The ruler (left edge), the altitude pointer, the dashed 'should die here' line: thin lines in linear light."""
    H, W = img.shape[:2]
    z, hc = cam
    _, y15 = T.to_screen(t, 0, T.H0, cam)
    _, y0 = T.to_screen(t, 0, 0.0, cam)
    xr = 72 * k
    ya, yb = max(y15, 470.0), min(y0, 1490.0)
    if yb > ya:
        rr = np.arange(int(ya * k), int(yb * k))
        fade = np.array([ruler_fade(r / k) for r in rr], np.float32)
        img[rr, int(xr - 1.2 * k):int(xr + 1.2 * k) + 1] += (lin(np.array(PAL["DIM"])) * 0.55)[None, None, :] * fade[:, None, None]
    for km in range(16):
        _, y = T.to_screen(t, 0, km, cam)
        if -10 < y < 1930:
            w = 16 if km % 5 == 0 else 10
            rect(img, xr - w * k, y * k - 1.2 * k, xr + w * k, y * k + 1.2 * k, lin(np.array(PAL["DIM"])) * 0.7 * ruler_fade(y))
        if z > 1.6:
            for half in (0.5,):
                _, y = T.to_screen(t, 0, km + half, cam)
                if km + half < 15 and -10 < y < 1930:
                    rect(img, xr - 5 * k, y * k - 1 * k, xr + 5 * k, y * k + 1 * k, lin(np.array(PAL["DIM"])) * 0.45 * ruler_fade(y))
    a = _win(t, 0.35, T.T_LAND + 0.6, 0.3, 0.4)
    if a > 0:
        _, yh = T.to_screen(t, T.HERO_X, T.hero_h(min(t, T.T_LAND)), cam)
        dashed_h(img, yh * k, xr + 14 * k, (T.HERO_X - 16) * k, 1.4 * k, CYAN_L, 0.32 * a, 3 * k, 7 * k)
        blob(img, xr, yh * k, 3 * k, CYAN_L, 1.2 * a)
    # should die here
    a = _win(t, *T.LINE_SHOW, 0.3, 0.3)
    if a > 0:
        _, yl = T.to_screen(t, 0, T.H_LINE, cam)
        draw = _ss((t - T.LINE_SHOW[0]) / 0.5)
        xa, xb = 236 * k, (236 + (930 - 236) * draw) * k              # starts right of the altitude readout
        hot = math.exp(-(t - T.T_LINE) / 0.35) if t >= T.T_LINE else 0.0
        a *= ruler_fade(yl)
        # the line gives way behind the readout panel as the panel slides down through it
        py = panel_y(t, cam) if _win(t, *T.PANEL, 0.25, 0.35) > 0 else -999
        gap = py - 12 < yl < py + 130
        spans = [(xa, min(xb, (T.HERO_X + 30) * k)), (max(xa, 820 * k), xb)] if gap else [(xa, xb)]
        for sa, sb in spans:
            if sb > sa:
                dashed_h(img, yl * k, sa, sb, 2.6 * k, ROSE_L, (0.75 + 2.5 * hot) * a, 14 * k, 10 * k, phase=sa - xa)


# ---- the frame -----------------------------------------------------------------------------------------------------
def frame(t, W, H, seed=None):
    t = t % T.DUR
    k = W / 1080
    cam = T.camera(t)
    z, hc = cam
    ys = np.arange(H, dtype=np.float32) + 0.5
    h_rows = hc - (ys / k - 960.0) / (T.S * z)
    img = np.repeat(sky_rows(h_rows)[:, None, :], W, axis=1)
    vis = np.clip((h_rows - 4.0) / 8.0, 0, 1) ** 1.5
    for g, layer in enumerate(stars(W, H)):
        tw = 0.7 + 0.3 * math.sin(2 * math.pi * (g + 1) * t / T.DUR + 2.1 * g)
        img += (layer * vis[:, None] * tw)[..., None] * lin(np.array([200, 215, 255]))
    E = np.zeros_like(img)
    ground(img, t, cam, k)
    gauges(img, t, cam, k)
    rain(E, t, cam, k)
    collision(E, t, cam, k)
    hero(E, t, cam, k)
    detector(img, E, t, cam, k)
    clouds(img, E, t, cam, k)

    # bloom from the light we added (quarter resolution, two radii)
    small = np.stack([np.asarray(Image.fromarray(E[..., c]).resize((W // 4, H // 4), Image.BILINEAR)) for c in range(3)], -1)
    bl = gaussian_filter(small, (2.5 * k, 2.5 * k, 0)) * 0.55 + gaussian_filter(small, (11 * k, 11 * k, 0)) * 0.35
    bl = np.stack([np.asarray(Image.fromarray(bl[..., c].astype(np.float32)).resize((W, H), Image.BILINEAR)) for c in range(3)], -1)
    img = img + E + bl
    # grade: a soft shoulder for the highlights, a gentle vignette
    yy, xx = np.ogrid[:H, :W]
    vig = 1 - 0.28 * (((xx - W * 0.45) / (W * 0.8)) ** 2 + ((yy - H * 0.5) / (H * 0.75)) ** 2)
    img = img * vig[..., None]
    img = np.where(img < 0.75, img, 0.75 + 0.25 * (1 - np.exp(-(img - 0.75) / 0.25)))

    rgb = to_srgb(img)
    txt = text_layer(t, W, H, cam)
    rgb = rgb * (1 - txt[..., 3:]) + txt[..., :3] * txt[..., 3:]
    rng = np.random.default_rng(int(round(t * T.FPS)) if seed is None else seed)
    rgb = rgb * 255 + rng.uniform(-0.5, 0.5, rgb.shape)
    return np.clip(np.round(rgb), 0, 255).astype(np.uint8)


# ---- outputs --------------------------------------------------------------------------------------------------
def encoder(out, W, H, fps, crf):
    """rgb24 frames on stdin -> TV-range BT.709 H.264 (what core/reel/mux.py expects of a "python" reel)."""
    return subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                             "-vf", "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p",
                             "-c:v", "libx264", "-preset", "slow", "-crf", str(crf), "-profile:v", "high", "-color_range", "tv",
                             "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart",
                             str(out)], stdin=subprocess.PIPE)


def _job(a):
    return frame(*a)


def render_video(out, W, H, fps, crf, procs=12):
    times = [i / fps for i in range(int(round(T.DUR * fps)))]
    enc = encoder(out, W, H, fps, crf)
    with Pool(procs) as pool:
        for i, img in enumerate(pool.imap(_job, [(t, W, H) for t in times], chunksize=2)):
            enc.stdin.write(img.tobytes())
            if i % 240 == 0:
                print(f"  {out.name}: {i}/{len(times)}", flush=True)
    enc.stdin.close()
    enc.wait()
    print(out)


CARD = [(0, 0, 0), (255, 255, 255), (238, 243, 255), (255, 186, 74), (255, 96, 116), (128, 222, 255), (6, 9, 24), (30, 200, 60)]


def card(out=None):
    sys.path.insert(0, str(HERE.parents[2] / "core"))
    from reel.mux import tv_range
    W, H = 64, 64
    out = out or BUILD / "card.mp4"
    enc = encoder(out, W, H, 10, 1)
    for c in CARD:
        enc.stdin.write(np.full((H, W, 3), c, np.uint8).tobytes() * 3)
    enc.stdin.close()
    enc.wait()
    tv = tv_range(out, "python")
    errs = {}
    for m in ("bt709", "bt601"):
        raw = subprocess.run([FF, "-v", "error", "-i", str(tv), "-vf", f"scale=in_color_matrix={m}:in_range=tv,format=rgb24", "-f", "rawvideo",
                              "-"], capture_output=True).stdout
        got = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)[1::3, H // 2, W // 2].astype(int)
        errs[m] = int(np.abs(got - np.array(CARD)).max())
    return errs


def main():
    mode, rest = sys.argv[1], sys.argv[2:]
    BUILD.mkdir(exist_ok=True)
    if mode == "peek":
        out = BUILD / "peek"
        out.mkdir(exist_ok=True)
        for f in out.glob("*.png"):
            f.unlink()
        for s in rest:
            Image.fromarray(frame(float(s), 540, 960)).save(out / f"{float(s):05.2f}.png")
    elif mode == "still":
        Image.fromarray(frame(float(rest[0]), 1080, 1920)).save(rest[1])
    elif mode == "overview":
        render_video(BUILD / "overview.mp4", 540, 960, int(rest[0]) if rest else 6, 18)
    elif mode == "draft":
        render_video(BUILD / "silent_480p.mp4", 540, 960, T.FPS, 16)
    elif mode == "hd":
        render_video(BUILD / "silent_hd.mp4", 1080, 1920, T.FPS, 12, procs=10)
    elif mode == "card":
        print("colour card round trip, max error /255:", card())


if __name__ == "__main__":
    main()
