"""birthday reel renderer, v2 (engine "python"): numpy, linear light. A glass birthday drum, one seeded run (timeline.py).
   v2: pair threads on every landing, the gold thread pulls the twins out to clink big in the middle, the 253-pair web.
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
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter, map_coordinates

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import timeline as T  # noqa: E402

FF = imageio_ffmpeg.get_ffmpeg_exe()
BUILD = HERE / "build"
F_HEAD, F_SEMI = "C:/Windows/Fonts/seguibl.ttf", "C:/Windows/Fonts/seguisb.ttf"

# palette: midnight navy background, teal for the live readouts (and the near miss), gold only for the match
PAL = {"INK": (240, 244, 252), "DIM": (150, 162, 190), "TEAL": (92, 226, 206), "GOLD": (255, 196, 84)}


def lin(a):
    a = np.asarray(a, np.float32) / 255
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4).astype(np.float32)


def to_srgb(l):
    l = np.clip(l, 0, 1)
    return np.where(l <= 0.0031308, l * 12.92, 1.055 * np.power(l, 1 / 2.4) - 0.055)


TEAL_L, GOLD_L = lin(PAL["TEAL"]), lin(PAL["GOLD"])
INK_NAVY = lin((14, 22, 46))
PEARL = lin((236, 238, 242))
STEEL = lin((176, 184, 196))


def _ss(u):
    u = np.clip(u, 0, 1)
    return u * u * (3 - 2 * u)


# ---- sprites ------------------------------------------------------------------------------------------------------
@lru_cache(64)
def _label_mask(label, n):
    """The printed date at n x n (white on black): small month over a big day number."""
    im = Image.new("L", (n, n), 0)
    d = ImageDraw.Draw(im)
    mon, day = label.split(" ")
    f1 = ImageFont.truetype(F_HEAD, int(n * 0.175))
    f2 = ImageFont.truetype(F_HEAD, int(n * 0.33))
    d.text((n / 2, n * 0.385), mon, font=f1, fill=255, anchor="mm")
    d.text((n / 2, n * 0.625), day, font=f2, fill=255, anchor="mm")
    return np.asarray(im, np.float32) / 255


@lru_cache(2048)
def ball(dpx: int, label: str | None = None, rot: int = 0, rim: str = ""):
    """A pearl lottery ball, lit by a soft key (upper left), a rim from behind and the room. Returns (premultiplied
    linear rgb, alpha), 2x supersampled. The print wraps round the sphere (it squeezes towards the edge)."""
    s = 2
    n = dpx * s + 4
    c = (n - 1) / 2
    yy, xx = np.mgrid[:n, :n].astype(np.float32)
    nx, ny = (xx - c) / (dpx * s / 2), (yy - c) / (dpx * s / 2)
    r2 = nx * nx + ny * ny
    inside = r2 < 1
    nz = np.sqrt(np.clip(1 - r2, 0, 1))
    L = np.array([-0.52, -0.70, 0.49]) / np.linalg.norm([-0.52, -0.70, 0.49])
    ndl = nx * L[0] + ny * L[1] + nz * L[2]
    diff = np.clip((ndl + 0.3) / 1.3, 0, 1) ** 1.3
    H = (L + np.array([0, 0, 1.0])) / np.linalg.norm(L + np.array([0, 0, 1.0]))
    ndh = np.clip(nx * H[0] + ny * H[1] + nz * H[2], 0, 1)
    spec = ndh ** 160 * 1.5 + ndh ** 20 * 0.06
    ao = 1 - 0.45 * np.clip(ny, 0, 1) ** 1.5
    alb = np.broadcast_to(PEARL if rim != "goldfull" else PEARL * 0.25 + GOLD_L * 0.75, (n, n, 3)).copy()
    ink = np.zeros((n, n), np.float32)
    if label:
        m = _label_mask(label, n)
        # wrap: a point on the sphere at (nx, ny) shows the flat print at (asin nx, asin ny) scaled
        a = np.arcsin(np.clip(nx, -1, 1)) / (math.pi / 2) * 1.05
        b = np.arcsin(np.clip(ny, -1, 1)) / (math.pi / 2) * 1.05
        th = math.radians(rot)
        au, bu = a * math.cos(th) + b * math.sin(th), -a * math.sin(th) + b * math.cos(th)
        ink = map_coordinates(m, [c + bu * dpx * s / 2, c + au * dpx * s / 2], order=1, mode="constant")
        alb = alb * (1 - ink[..., None]) + INK_NAVY * ink[..., None]
    fres = (1 - nz) ** 2.6
    rim_c = {"": lin((70, 130, 150)), "gold": GOLD_L, "goldfull": GOLD_L * 1.6, "teal": TEAL_L}[rim]
    back = np.clip(0.55 * nx + 0.2 - 0.3 * ny, 0, 1)
    col = alb * (0.05 + 0.95 * diff[..., None]) * ao[..., None] + (spec * (1 - 0.9 * ink))[..., None] * 0.9 + fres[..., None] * back[..., None] * rim_c * 0.55
    col = col + fres[..., None] * lin((40, 60, 90)) * 0.25
    a_ = np.clip((1 - np.sqrt(r2)) * dpx * s / 2 + 0.5, 0, 1) * inside
    col = col * a_[..., None]

    def down(x):
        h = x.shape[0] // s * s
        return x[:h, :h].reshape(h // s, s, h // s, s, *x.shape[2:]).mean((1, 3))
    return down(col).astype(np.float32), down(a_).astype(np.float32)


def put(img, spr, x, y, k=1.0):
    """Composite a premultiplied sprite centred at (x, y)."""
    rgb, a = spr
    h, w = a.shape
    x0, y0 = int(round(x - w / 2)), int(round(y - h / 2))
    H, W = img.shape[:2]
    sx0, sy0 = max(0, -x0), max(0, -y0)
    ex, ey = min(w, W - x0), min(h, H - y0)
    if ex <= sx0 or ey <= sy0:
        return
    reg = img[y0 + sy0:y0 + ey, x0 + sx0:x0 + ex]
    aa = a[sy0:ey, sx0:ex, None]
    if reg.shape[2] == 4:                                   # a premultiplied rgba layer
        reg[..., :3] = reg[..., :3] * (1 - aa) + rgb[sy0:ey, sx0:ex] * k
        reg[..., 3:] = reg[..., 3:] * (1 - aa) + aa
    else:
        reg[:] = reg * (1 - aa) + rgb[sy0:ey, sx0:ex] * k


def blob(E, x, y, r, c, inten):
    """Soft additive gaussian light."""
    H, W = E.shape[:2]
    R = int(r * 3) + 1
    x0, x1, y0, y1 = max(0, int(x) - R), min(W, int(x) + R + 1), max(0, int(y) - R), min(H, int(y) + R + 1)
    if x1 <= x0 or y1 <= y0:
        return
    yy, xx = np.ogrid[y0:y1, x0:x1]
    g = np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * r * r)).astype(np.float32)
    E[y0:y1, x0:x1] += g[..., None] * c * inten


def shade(img, x, y, rx, ry, depth):
    """Multiply a soft elliptical shadow in."""
    H, W = img.shape[:2]
    x0, x1, y0, y1 = max(0, int(x - 3 * rx)), min(W, int(x + 3 * rx)), max(0, int(y - 3 * ry)), min(H, int(y + 3 * ry))
    if x1 <= x0 or y1 <= y0:
        return
    yy, xx = np.ogrid[y0:y1, x0:x1]
    g = np.exp(-(((xx - x) / rx) ** 2 + ((yy - y) / ry) ** 2) * 1.2).astype(np.float32)
    img[y0:y1, x0:x1] *= (1 - depth * g)[..., None]


def polyline(img, pts, w, cols, alphas=None, add=False):
    """Anti-aliased thick polyline; cols per point (linear rgb), drawn over (or added to) img."""
    H, W = img.shape[:2]
    for i in range(len(pts) - 1):
        (xa, ya), (xb, yb) = pts[i], pts[i + 1]
        x0, x1 = int(max(0, min(xa, xb) - w - 2)), int(min(W, max(xa, xb) + w + 3))
        y0, y1 = int(max(0, min(ya, yb) - w - 2)), int(min(H, max(ya, yb) + w + 3))
        if x1 <= x0 or y1 <= y0:
            continue
        yy, xx = np.ogrid[y0:y1, x0:x1]
        dx, dy = xb - xa, yb - ya
        L2 = dx * dx + dy * dy + 1e-9
        u = np.clip(((xx - xa) * dx + (yy - ya) * dy) / L2, 0, 1)
        d = np.hypot(xx - (xa + u * dx), yy - (ya + u * dy))
        cov = np.clip(w / 2 - d + 0.5, 0, 1).astype(np.float32)
        a = cov * (1.0 if alphas is None else alphas[i])
        reg = img[y0:y1, x0:x1]
        if add:
            reg += a[..., None] * cols[i]
        else:
            reg[:] = np.maximum(reg * (1 - a[..., None]), 0) + a[..., None] * cols[i]


# ---- the world ---------------------------------------------------------------------------------------------------
@lru_cache(4)
def backdrop(W, H):
    k = W / 1080
    yy, xx = np.mgrid[:H, :W].astype(np.float32)
    cx, cy = T.DRUM_C[0] * k, T.DRUM_C[1] * k
    d = np.hypot((xx - cx) / (W * 0.9), (yy - cy * 1.1) / (H * 0.62))
    base = lin((16, 24, 48)) * (1 - _ss(d))[..., None] + lin((4, 6, 14)) * _ss(d)[..., None]
    # the key light's pool behind the drum (cool white-teal)
    pool = np.exp(-(((xx - cx) / (330 * k)) ** 2 + ((yy - cy) / (360 * k)) ** 2))
    base = base + pool[..., None] * lin((40, 70, 84)) * 0.55
    return base.astype(np.float32)


_rb = np.random.default_rng(11)
BOKEH = [(float(_rb.uniform(-40, 1120)), float(_rb.uniform(120, 980)), float(_rb.uniform(18, 60)), i) for i in range(14)]


def bokeh(E, t, k):
    for x0, y0, r, i in BOKEH:
        m = 1 + i % 3
        x = x0 + 26 * math.sin(2 * math.pi * m * t / T.DUR + i)
        y = y0 - 18 * math.cos(2 * math.pi * (1 + i % 2) * t / T.DUR + 0.7 * i)
        c = TEAL_L if i % 3 == 0 else lin((200, 215, 240))
        blob(E, x * k, y * k, r * k * 0.6, c, 0.010 + 0.006 * (i % 4))


# the tumbling blank balls inside the drum: a periodic, chaotic churn (integer frequencies over the loop)
_rng = np.random.default_rng(23)
NB = 96
CH_F = _rng.integers(7, 27, (NB, 3, 3))
CH_P = _rng.uniform(0, 2 * np.pi, (NB, 3, 3))
CH_A = _rng.uniform(0.15, 0.35, (NB, 3, 3)) / np.array([1, 2, 3])[None, None, :]
_v = _rng.normal(size=(NB, 3))
CH_0 = _v / np.linalg.norm(_v, axis=1, keepdims=True) * _rng.uniform(0, 1, (NB, 1)) ** (1 / 3) * 0.75


def churn(t):
    """(NB, 3) positions in the unit sphere, x right, y down, z towards the camera."""
    ph = 2 * np.pi * CH_F * t / T.DUR + CH_P
    p = CH_0 + (CH_A * np.sin(ph)).sum(2)
    p[:, 1] += 0.10                                    # gravity: a few more balls low in the drum
    r = np.linalg.norm(p, axis=1, keepdims=True)
    return p / np.maximum(r, 1e-6) * np.minimum(r, 0.84 - 0.6 * (r - 0.84).clip(0))


def drum(img, E, t, k):
    cx, cy, R = T.DRUM_C[0] * k, T.DRUM_C[1] * k, T.DRUM_R * k
    H, W = img.shape[:2]
    x0, x1, y0, y1 = int(cx - R - 4), int(cx + R + 5), int(cy - R - 4), int(cy + R + 5)
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    nx, ny = (xx - cx) / R, (yy - cy) / R
    r = np.sqrt(nx * nx + ny * ny)
    cov = np.clip((1 - r) * R + 0.5, 0, 1)[..., None]
    nz = np.sqrt(np.clip(1 - r * r, 0, 1))
    reg = img[y0:y1, x0:x1]
    # the glass darkens and tints what's behind it a little
    reg[:] = reg * (1 - cov * 0.35) + cov * lin((10, 26, 34)) * (0.6 + 0.4 * nz[..., None]) * 0.5
    th = 2 * math.pi * 5 * t / T.DUR                   # five turns per loop: the drum's spin is seamless

    def ring(phi0, front):
        ph = np.linspace(0, 2 * np.pi, 181)
        a = th + phi0
        X, Y, Z = np.sin(ph) * math.cos(a), -np.cos(ph), np.sin(ph) * math.sin(a)
        sel = (Z >= 0) if front else (Z < 0)
        pts, cols = [], []
        for i in range(180):
            if not (sel[i] and sel[i + 1]):
                if pts:
                    polyline(img, pts, 7 * k, cols)
                pts, cols = [], []
                continue
            nrm = np.array([X[i], Y[i], Z[i]])
            lit = 0.18 + 0.82 * max(0.0, nrm @ np.array([-0.45, -0.62, 0.64]))
            glint = max(0.0, nrm @ np.array([-0.2, -0.4, 0.9])) ** 30 * 2.0
            cols.append(STEEL * (lit * (1.0 if front else 0.35)) + glint * (1.0 if front else 0.2))
            pts.append((cx + X[i] * R * 0.995, cy + Y[i] * R * 0.995))
        if len(pts) > 1:
            polyline(img, pts, 7 * k, cols)

    ring(0, False)
    ring(math.pi / 2, False)
    p = churn(t)
    for i in np.argsort(p[:, 2]):
        x, y, z = p[i]
        d = int(round((40 + 9 * z) * k))
        put(img, ball(max(d, 6)), cx + x * R, cy + y * R, 0.62 + 0.38 * (z + 1) / 2)
    ring(0, True)
    ring(math.pi / 2, True)
    # front glass: fresnel rim, a thin bright edge, the softbox reflection, a faint second highlight
    reg = img[y0:y1, x0:x1]
    fres = (1 - nz) ** 3
    reg += (cov * (fres[..., None] * lin((120, 190, 205)) * 0.30
                   + np.exp(-((r - 0.985) / 0.012) ** 2)[..., None] * 0.18))
    ang = np.arctan2(ny, nx)
    cres = _ss((0.42 - np.abs(ang + 2.25)) / 0.22) * _ss((0.035 - np.abs(r - 0.86)) / 0.03)
    reg += cov * cres[..., None] * 0.34
    cres2 = _ss((0.30 - np.abs(ang - 0.75)) / 0.2) * _ss((0.02 - np.abs(r - 0.90)) / 0.02)
    reg += cov * cres2[..., None] * 0.08
    reg += cov * np.exp(-(((nx + 0.38) / 0.16) ** 2 + ((ny + 0.44) / 0.10) ** 2))[..., None] * 0.05
    # the chrome cap on top and the mouth collar at the bottom (the balls pop out of it)
    for (yc, wc, hc) in ((cy - R - 4 * k, 46 * k, 12 * k), (cy + R + 5 * k, 70 * k, 18 * k)):
        X0, X1, Y0, Y1 = int(cx - wc), int(cx + wc + 1), int(yc - hc), int(yc + hc + 1)
        yy2, xx2 = np.mgrid[Y0:Y1, X0:X1].astype(np.float32)
        e = ((xx2 - cx) / wc) ** 2 + ((yy2 - yc) / hc) ** 2
        cv = np.clip((1 - np.sqrt(e)) * hc + 0.5, 0, 1)
        g = 0.12 + 0.9 * np.exp(-((xx2 - cx + wc * 0.3) / (wc * 0.25)) ** 2) + 0.25 * _ss((yc - yy2) / hc)
        img[Y0:Y1, X0:X1] = img[Y0:Y1, X0:X1] * (1 - cv[..., None]) + cv[..., None] * STEEL * g[..., None] * 0.6
    # the mouth's dark opening
    shade(img, cx, cy + R + 8 * k, 40 * k, 6 * k, 0.85)


def rack(img, E, t, k):
    """Four chrome rails with cups."""
    H, W = img.shape[:2]
    off = 0.0
    xs = np.arange(W, dtype=np.float32)
    edge = (_ss((xs - 0) / (140 * k)) * _ss((W - xs) / (140 * k)))[None, :, None]
    for r in range(T.ROWS):
        yr = (T.SHELF_Y0 + r * T.PITCH_Y + T.BALL_R + 6) * k
        y0, y1 = int(yr - 4 * k), int(yr + 6 * k)
        yy = np.arange(y0, y1, dtype=np.float32)[:, None, None]
        # a chrome bar: a bright specular top line, a softer body, a dark underside
        prof = np.exp(-((yy - yr + 1.2 * k) / (1.0 * k)) ** 2) * 0.9 + np.exp(-((yy - yr - 1.5 * k) / (2.2 * k)) ** 2) * 0.22
        img[y0:y1] = img[y0:y1] * (1 - 0.5 * np.clip((yy - yr - 2 * k) / (3 * k), 0, 1) * edge) + prof * STEEL * edge * 0.55
        # cups (every PITCH_X along the belt)
        c0 = math.floor((-off / k - T.SHELF_X0 - 200) / T.PITCH_X)
        for c in range(c0, c0 + 14):
            x = (T.SHELF_X0 + c * T.PITCH_X) * k + off
            if -80 * k < x < W + 80 * k:
                f = float(_ss(min(x, W - x) / (140 * k)))
                shade(img, x, yr - 2 * k, 30 * k, 5 * k, 0.55 * f)
                polyline(img, [(x - 26 * k, yr - 1 * k), (x - 16 * k, yr + 3 * k), (x + 16 * k, yr + 3 * k), (x + 26 * k, yr - 1 * k)],
                         2.2 * k, [STEEL * 0.55 * f] * 4)


def roll_label(i, t):
    f = int(t * 30)
    day = int(np.random.default_rng(1000 * i + f).integers(0, 365))
    return T.date_str(day)


def balls(img, E, t, k, fl=None):
    for i in range(T.N):
        if not T.landed(i, t) or (i in T.TWINS and t >= T.LAND23):
            continue
        x, y = T.slot(i)
        dt_ = t - T.LAND[i]
        bounce = -9 * math.exp(-dt_ / 0.07) * abs(math.sin(dt_ * 26)) if dt_ < 0.4 else 0.0
        X, Y = x * k, (y + bounce) * k
        shade(img, X, Y + (T.BALL_R + 4) * k, 40 * k, 7 * k, 0.6)
        put(img, ball(int(round(2 * T.BALL_R * k)), T.LABELS[i], 0, ""), X, Y)
    # flying balls (motion blur: 5 samples over a 180-degree shutter)
    for i in range(T.N):
        u = T.flight_u(i, t)
        if u is None:
            continue
        x, y, s, spin = T.flight_pos(i, u)
        label = T.LABELS[i] if u >= T.ROLL[i] else roll_label(i, t)
        d = int(round(2 * T.BALL_R * s * k))
        spr = ball(d, label, int(round(spin / 2)) * 2)
        put(fl, spr, x * k, y * k)
        for j in (0, 1, 3, 4):
            uj = T.flight_u(i, t + (j - 2) / 4 / 120)
            if uj is None:
                continue
            xj, yj, _, _ = T.flight_pos(i, uj)
            if abs(xj - x) + abs(yj - y) > 1.5:
                put(fl, (spr[0] * 0.28, spr[1] * 0.28), xj * k, yj * k)
    # the twins (from ball 23's landing): pearl -> gold as the gold thread pulls them into the middle
    if t >= T.LAND23:
        g = float(_ss((t - T.LAND23) / 0.5))
        for b in (0, 1):
            x, y, s = T.twin_pos(b, t)
            d = int(round(2 * T.BALL_R * s * k))
            dt_ = t - T.LAND23
            if b == 1 and dt_ < 0.4:                                    # ball 23's own landing bounce
                y -= 9 * math.exp(-dt_ / 0.07) * abs(math.sin(dt_ * 26))
            pearl, gold = ball(d, T.LABELS[T.TWINS[b]], 0, "gold"), ball(d, T.LABELS[T.TWINS[b]], 0, "goldfull")
            moving = T.LIFT0 - 0.02 < t < T.CLINK + 0.02
            samples = [(x, y, 1.0)]
            if moving:
                for j in (-2, -1, 1, 2):
                    xj, yj, _ = T.twin_pos(b, t + j / 4 / 120)
                    if abs(xj - x) + abs(yj - y) > 1.5:
                        samples.append((xj, yj, 0.28))
            for xs, ys, wgt in samples:
                put(fl, (pearl[0] * wgt, pearl[1] * wgt), xs * k, ys * k)
                if g > 0:
                    put(fl, (gold[0] * wgt * g, gold[1] * wgt * g), xs * k, ys * k)


def pops(E, t, k):
    """A small burst of light at the mouth as each ball pops out."""
    mx, my = T.MOUTH
    for a in T.LAUNCH:
        dt_ = t - a
        if 0 <= dt_ < 0.25:
            blob(E, mx * k, (my + 4) * k, (22 + 60 * dt_) * k, lin((190, 235, 240)), 0.32 * math.exp(-dt_ / 0.06))


def curve(a, b, g=1.0, bulge=0.2, n=14):
    """Points of a gently arched thread from a towards b (the first fraction g of it). It bows upwards (or left)."""
    (xa, ya), (xb, yb) = a, b
    dx, dy = xb - xa, yb - ya
    L = math.hypot(dx, dy) + 1e-9
    px, py = -dy / L, dx / L
    if py > 0.05 or (abs(py) <= 0.05 and px > 0):
        px, py = -px, -py
    cx, cy = (xa + xb) / 2 + px * bulge * L, (ya + yb) / 2 + py * bulge * L
    us = np.linspace(0, g, n)
    return [((1 - u) ** 2 * xa + 2 * u * (1 - u) * cx + u * u * xb, (1 - u) ** 2 * ya + 2 * u * (1 - u) * cy + u * u * yb) for u in us]


_WEB = None


def web_pairs():
    """All 253 pairs, ranked for the cascade: from the bottom of the rack up towards the twins."""
    global _WEB
    if _WEB is None:
        ps = [(i, j) for i in range(T.N) for j in range(i)]
        _WEB = sorted(ps, key=lambda p: -(T.slot(p[0])[1] + T.slot(p[1])[1]))
    return _WEB


def person_pos(i, t):
    """Where person i is now (design px): the twins move into the middle at the payoff."""
    if i in T.TWINS and t >= T.LAND23:
        x, y, _ = T.twin_pos(T.TWINS.index(i), t)
        return x, y
    return T.slot(i)


def threads(E, t, W, H, k):
    """The pair threads, as additive light behind the rack balls: each landing's fan (one thread per new pair),
    ball 23's search, the 253-pair web. None when there is nothing to draw."""
    lines, front = [], []
    for i in range(1, T.N - 1):
        if not T.LAND[i] <= t < T.LAND[i] + 0.9:
            continue
        for j in range(i):
            g, a = T.fan_alpha(i, j, t)
            if a > 0.01 and g > 0.01:
                front.append((curve(T.slot(i), T.slot(j), g, 0.32), a))
                if g >= 1.0:                                           # the earlier ball blinks when it is checked
                    x, y = T.slot(j)
                    blob(E, x * k, y * k, 34 * k, TEAL_L, 0.10 * a)
    sa = T.search_alpha(t)
    if sa > 0.01:
        u = T.flight_u(T.N - 1, t)
        A = T.flight_pos(T.N - 1, u)[:2] if u is not None else T.slot(T.N - 1)
        for j in range(T.N - 1):
            if j == T.MATCH and t >= T.LAND23:
                continue
            sh = 0.6 + 0.4 * math.sin(2 * math.pi * (t * 2.6 + j * 0.37))
            lines.append((curve(A, T.slot(j), min(1.0, sa * 1.3) if t < T.LAND23 else 1.0, 0.12), 0.55 * sa * sh))
    if t >= T.WEB0:
        boost = 1 + 0.9 * math.exp(-max(t - T.BUTTON, 0) / 0.25) * (t >= T.BUTTON)
        for r, (i, j) in enumerate(web_pairs()):
            if {i, j} == set(T.TWINS):
                continue
            a = T.web_alpha(r, t)
            if a > 0.01:
                sh = 0.75 + 0.25 * math.sin(2 * math.pi * (t * 0.6 + r * 0.137))
                lines.append((curve(person_pos(i, t), person_pos(j, t), 1.0, 0.12, 12), min(1.0, 0.36 * a * sh * boost)))
    col = lin((150, 240, 228))
    if front:                                          # the fan is light in front of the rack (it would hide behind it)
        E += _thread_light(front, W, H, k, 3.2)[..., None] * col * 0.95
    if not lines:
        return None
    return _thread_light(lines, W, H, k, 2.4)[..., None] * col


def _thread_light(lines, W, H, k, width):
    im = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(im)
    wpx = max(1, int(round(width * k)))
    for pts, a in sorted(lines, key=lambda q: q[1]):
        d.line([(x * k, y * k) for x, y in pts], fill=int(255 * min(a, 1.0)), width=wpx, joint="curve")
    soft = gaussian_filter(np.asarray(im, np.float32) / 255, 0.7 * k)
    small = np.asarray(im.resize((W // 4, H // 4), Image.BILINEAR), np.float32) / 255
    glow = np.asarray(Image.fromarray(gaussian_filter(small, 2.5 * k)).resize((W, H), Image.BILINEAR))
    return soft * 0.75 + glow * 1.4


def highlights(E, img, t, k):
    # the near miss: both balls flash teal and a dashed link joins them
    for (i, j) in T.NEAR:
        w = T.win(t, T.LAND[i], T.LAND[i] + 1.0, 0.06, 0.4)
        if w <= 0:
            continue
        for b in (i, j):
            x, y = T.slot(b)
            blob(img, x * k, y * k, 60 * k, TEAL_L, 0.22 * w)
        (xa, ya), (xb, yb) = T.slot(i), T.slot(j)
        n = 24
        pts = [((xa + (xb - xa) * q / n) * k, (ya + (yb - ya) * q / n) * k) for q in range(n + 1)]
        L = math.hypot(xb - xa, yb - ya)
        al = [w * (0.8 if (q % 2 == 0) else 0.0) * float(T.BALL_R < L * q / n < L - T.BALL_R) for q in range(n)]
        polyline(img, pts, 3 * k, [TEAL_L * 0.9] * (n + 1), al, add=True)
    # anticipation: once ball 23's date locks (slow motion at the apex), its twin starts to warm up
    if T.T_LOCK < t < T.LAND23:
        x, y = T.slot(T.MATCH)
        blob(img, x * k, y * k, 68 * k, GOLD_L, 0.28 * _ss((t - T.T_LOCK) / 0.4))
    if t < T.LAND23:
        return
    # ball 23 lands: gold halos on both twins, a ring each
    d = t - T.LAND23
    if d < 0.6:
        for b in (0, 1):
            x, y, s = T.twin_pos(b, t)
            blob(E, x * k, y * k, 70 * s * k, GOLD_L, 0.6 * math.exp(-d / 0.25))
            rr = (60 + 110 * d / 0.6) * k
            ph = np.linspace(0, 2 * np.pi, 97)
            pts = [(x * k + rr * math.cos(p), y * k + rr * math.sin(p)) for p in ph]
            polyline(E, pts, 3 * k, [GOLD_L * 1.4] * 97, [1 - d / 0.6] * 96, add=True)
    # the gold thread: it snaps from ball 23 to its twin, then pulls the two together (gone at the clink)
    if t < T.CLINK + 0.05:
        A, B = T.twin_pos(1, t)[:2], T.twin_pos(0, t)[:2]
        grow = _ss(d / 0.12)
        fade = 1 - _ss((t - T.CLINK + 0.06) / 0.1)
        pts = curve(A, B, grow, 0.18 * (1 - T.twin_u(t)), 40)
        polyline(E, [(x * k, y * k) for x, y in pts], 5 * k, [GOLD_L * 1.5] * len(pts), [fade] * (len(pts) - 1), add=True)
        polyline(E, [(x * k, y * k) for x, y in pts], 14 * k, [GOLD_L * 0.25] * len(pts), [fade] * (len(pts) - 1), add=True)
        if grow < 1:
            x, y = pts[-1]
            blob(E, x * k, y * k, 12 * k, GOLD_L, 1.2)
    # the clink: a flash, a shockwave ring and gold sparks from the contact point
    c = t - T.CLINK
    cx, cy = T.CX * k, T.TWIN_Y * k
    if 0 <= c < 1.2:
        blob(E, cx, cy, 170 * k, GOLD_L, 1.4 * math.exp(-c / 0.10))
        blob(E, cx, cy, 60 * k, lin((255, 245, 220)), 2.2 * math.exp(-c / 0.06))
        if c < 0.6:
            rr = (150 + 520 * (1 - (1 - c / 0.6) ** 2.2)) * k
            ph = np.linspace(0, 2 * np.pi, 161)
            pts = [(cx + rr * math.cos(p), cy + rr * math.sin(p)) for p in ph]
            polyline(E, pts, 4 * k, [GOLD_L * 1.2] * 161, [(1 - c / 0.6) ** 1.5] * 160, add=True)
        for (vx, vy, life, hue) in SPARKS:
            if c > life:
                continue
            x = cx + vx * c * k
            y = cy + (vy * c + 0.5 * 1400 * c * c) * k
            px, py = x - vx * 0.03 * k, y - (vy + 1400 * c) * 0.03 * k
            a = (1 - c / life) ** 1.3
            col = GOLD_L * (1.3 + hue) + lin((255, 250, 235)) * hue
            polyline(E, [(px, py), (x, y)], 3.2 * k, [col, col], [a], add=True)
    # held: a warm glow behind the pair; the button hit pulses it
    if t >= T.CLINK:
        w = _ss(c / 0.3)
        bt = t - T.BUTTON
        pulse = 0.9 * math.exp(-bt / 0.22) if bt >= 0 else 0.0
        for b in (0, 1):
            x, y, s = T.twin_pos(b, t)
            blob(E, x * k, y * k, 120 * s / T.TWIN_S * k * 1.5, GOLD_L, (0.16 + pulse * 0.5) * w)
        if 0 <= bt < 0.5:
            rr = (150 + 260 * bt / 0.5) * k
            ph = np.linspace(0, 2 * np.pi, 161)
            pts = [(cx + rr * 1.9 * math.cos(p), cy + rr * math.sin(p)) for p in ph]
            polyline(E, pts, 3 * k, [GOLD_L] * 161, [(1 - bt / 0.5) * 0.8] * 160, add=True)


_rs = np.random.default_rng(77)
SPARKS = [(float(math.cos(a) * v), float(math.sin(a) * v - 250), float(_rs.uniform(0.55, 1.1)), float(_rs.uniform(0, 0.6)))
          for a, v in zip(_rs.uniform(0, 2 * np.pi, 64), _rs.uniform(350, 1150, 64))]


# ---- text ---------------------------------------------------------------------------------------------------------
_FONTS = {}


def font(path, size):
    key = (path, size)
    if key not in _FONTS:
        _FONTS[key] = ImageFont.truetype(path, size)
    return _FONTS[key]


def text_layer(t, W, H):
    """sRGB text over the world: each item fades up; a soft shadow under everything. At most 3 items at once."""
    k = W / 1080
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    def txt(s, x, y, f, size, col, a, anchor="mm", rise=16):
        if a <= 0:
            return
        e = float(_ss(a))
        d.text((x * k, (y + rise * (1 - e)) * k), s, font=font(f, int(size * k)), fill=(*col, int(255 * e)), anchor=anchor)

    head = 1.0 if t < T.LAND23 - 0.25 else max(0.0, 1 - (t - (T.LAND23 - 0.25)) / 0.25)
    txt("When will two", T.CX, 262, F_HEAD, 78, PAL["INK"], head, rise=0)
    txt("birthdays match?", T.CX, 348, F_HEAD, 78, PAL["INK"], head, rise=0)
    txt("Each ball = 1 random birthday", T.CX, 420, F_SEMI, 44, PAL["DIM"], head, rise=0)
    # the one live readout: how many people so far (big; it pops on each landing)
    n = T.people(t)
    if n:
        a = min(T.win(t, T.LAND[0], T.LAND23 + 0.35, 0.2, 0.3), 1.0)
        pop = 1.0 + 0.16 * math.exp(-(t - T.LAND[n - 1]) / 0.08)
        e = float(_ss(a))
        d.text((T.CNT[0] * k, T.CNT[1] * k), f"{n}", font=font(F_HEAD, int(110 * pop * k)), fill=(*PAL["INK"], int(255 * e)), anchor="ms")
        d.text((T.CNT[0] * k, (T.CNT[1] + 46) * k), "people", font=font(F_SEMI, int(44 * k)), fill=(*PAL["DIM"], int(255 * e)), anchor="ms")
    # the payoff, held to the end (hard loop): the answer, the one-picture why, the quiet full-video line
    txt("23 people.", T.CX, 262, F_HEAD, 84, PAL["INK"], min(1.0, max(0.0, (t - T.T_CAP) / 0.3)))
    txt("Same birthday.", T.CX, 352, F_HEAD, 84, PAL["GOLD"], min(1.0, max(0.0, (t - T.T_CAP - 0.15) / 0.3)))
    txt(f"{T.PAIRS} pairs. A coin flip.", T.CX, 945, F_HEAD, 54, PAL["TEAL"], min(1.0, max(0.0, (t - T.T_WHY) / 0.35)))
    txt("Full story \u2192 full video", T.CX, 450, F_SEMI, 42, PAL["DIM"], min(1.0, max(0.0, (t - T.T_FULL) / 0.45)), rise=8)
    arr = np.asarray(layer, np.float32) / 255
    sh = gaussian_filter(arr[..., 3], 5 * k)
    return arr, sh


# ---- frame --------------------------------------------------------------------------------------------------------
def zoom(img, z, cx, cy):
    if abs(z - 1) < 1e-5:
        return img
    H, W = img.shape[:2]
    a, c, f = 1 / z, cx - cx / z, cy - cy / z
    out = np.empty_like(img)
    for ch in range(3):
        im = Image.fromarray(img[..., ch])
        out[..., ch] = np.asarray(im.transform((W, H), Image.AFFINE, (a, 0, c, 0, a, f), resample=Image.BICUBIC))
    return out


def frame(t, W, H, seed=None, hud=True):
    k = W / 1080
    img = backdrop(W, H).copy()
    E = np.zeros_like(img)
    bokeh(E, t, k)
    drum(img, E, t, k)
    if t > T.LAND23:                                # the drum steps back behind the twins
        H_, W_ = img.shape[:2]
        yy, xx = np.ogrid[:H_, :W_]
        r = np.hypot(xx - T.DRUM_C[0] * k, yy - T.DRUM_C[1] * k) / (k * (T.DRUM_R + 90))
        img *= (1 - 0.5 * _ss((t - T.LAND23) / 0.45) * (1 - _ss((r - 0.7) / 0.3)))[..., None]
    rack(img, E, t, k)
    tl = threads(E, t, W, H, k)
    if tl is not None:
        img += tl
    pops(E, t, k)
    highlights(E, img, t, k)
    fl = np.zeros((H, W, 4), np.float32)            # flying balls: premultiplied rgb + alpha, in front of the text
    balls(img, E, t, k, fl)
    small = np.stack([np.asarray(Image.fromarray(E[..., c]).resize((W // 4, H // 4), Image.BILINEAR)) for c in range(3)], -1)
    bl = gaussian_filter(small, (3 * k, 3 * k, 0)) * 0.6 + gaussian_filter(small, (12 * k, 12 * k, 0)) * 0.35
    bl = np.stack([np.asarray(Image.fromarray(bl[..., c].astype(np.float32)).resize((W, H), Image.BILINEAR)) for c in range(3)], -1)
    img = img + E + bl
    img = zoom(img.astype(np.float32), T.camera(t), T.CAM_C[0] * k, T.CAM_C[1] * k)
    if fl[..., 3].any():
        fl = np.concatenate([zoom(fl[..., :3].copy(), T.camera(t), T.CAM_C[0] * k, T.CAM_C[1] * k),
                             zoom(np.repeat(fl[..., 3:], 3, 2), T.camera(t), T.CAM_C[0] * k, T.CAM_C[1] * k)[..., :1]], 2)
    yy, xx = np.ogrid[:H, :W]
    vig = 1 - 0.30 * (((xx - W * 0.45) / (W * 0.8)) ** 2 + ((yy - H * 0.48) / (H * 0.72)) ** 2)
    img = img * vig[..., None]
    img = np.where(img < 0.72, img, 0.72 + 0.28 * (1 - np.exp(-(img - 0.72) / 0.28)))
    rgb = to_srgb(img)
    txt, sh = text_layer(t, W, H)
    if not hud:
        txt, sh = txt * 0, sh * 0
    rgb = rgb * (1 - 0.55 * sh[..., None])
    rgb = rgb * (1 - txt[..., 3:]) + txt[..., :3] * txt[..., 3:]
    af = np.clip(fl[..., 3:], 0, 1) * (fl[..., 3:] > 2e-3)
    if af.any():
        yy2, xx2 = np.ogrid[:H, :W]
        vg = 1 - 0.30 * (((xx2 - W * 0.45) / (W * 0.8)) ** 2 + ((yy2 - H * 0.48) / (H * 0.72)) ** 2)
        c = np.clip(fl[..., :3] / np.maximum(af, 1e-3), 0, 4) * vg[..., None]
        c = np.where(c < 0.72, c, 0.72 + 0.28 * (1 - np.exp(-(c - 0.72) / 0.28)))
        rgb = rgb * (1 - af) + to_srgb(c) * af
    rng = np.random.default_rng(int(round(t * T.FPS)) if seed is None else seed)
    rgb = rgb * 255 + rng.uniform(-1.0, 1.0, rgb.shape[:2])[..., None]
    return np.clip(np.round(rgb), 0, 255).astype(np.uint8)


# ---- outputs ------------------------------------------------------------------------------------------------------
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


CARD = [(0, 0, 0), (255, 255, 255), PAL["INK"], PAL["DIM"], PAL["TEAL"], PAL["GOLD"], (16, 24, 48), (30, 200, 60)]


def card(out=None):
    """Flat colour cards through the encoder + the kit's tv_range, decoded from raw YUV with the matrix formulas."""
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
    raw = subprocess.run([FF, "-v", "error", "-i", str(tv), "-f", "rawvideo", "-pix_fmt", "yuv444p", "-"], capture_output=True).stdout
    yuv = np.frombuffer(raw, np.uint8).reshape(-1, 3, H, W)[1::3, :, H // 2, W // 2].astype(float)
    errs = {}
    for m, (kr, kb) in {"bt709": (0.2126, 0.0722), "bt601": (0.299, 0.114)}.items():
        Y, Cb, Cr = (yuv[:, 0] - 16) / 219, (yuv[:, 1] - 128) / 224, (yuv[:, 2] - 128) / 224
        R = Y + 2 * (1 - kr) * Cr
        B = Y + 2 * (1 - kb) * Cb
        G = (Y - kr * R - kb * B) / (1 - kr - kb)
        got = np.clip(np.round(np.stack([R, G, B], 1) * 255), 0, 255)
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
