"""solar_motion reel renderer (engine "python"): numpy, linear light, one true-scale world and camera (timeline.py).
Earth is NASA Blue Marble (day) + Black Marble (city lights) on a lit, spinning sphere; the Milky Way is our own
procedural texture (prep_assets.py); the speedometer, orbit, arrows and streaks are drawn here.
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
from scipy.ndimage import gaussian_filter, map_coordinates, zoom as nd_zoom

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import timeline as T  # noqa: E402

FF = imageio_ffmpeg.get_ffmpeg_exe()
BUILD = HERE / "build"
ASSETS = HERE / "assets"
F_HEAD, F_SEMI, F_NUM = "C:/Windows/Fonts/seguibl.ttf", "C:/Windows/Fonts/seguisb.ttf", "C:/Windows/Fonts/seguisb.ttf"

PAL = {"INK": (236, 242, 250), "DIM": (138, 156, 182), "ICE": (140, 205, 255), "GOLD": (255, 196, 92), "RED": (225, 52, 62),
       "BG": (5, 9, 20), "CHROME": (150, 162, 182), "PAY": (255, 196, 92)}
GAL_N, GAL_HALF = 2048, 56_000.0


def lin(a):
    a = np.asarray(a, np.float32) / 255
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4).astype(np.float32)


def to_srgb(l):
    l = np.clip(l, 0, 1)
    return np.where(l <= 0.0031308, l * 12.92, 1.055 * np.power(l, 1 / 2.4) - 0.055)


def col(key, k=1.0):
    return lin(np.array(PAL[key])) * k


def _ss(u):
    u = np.clip(u, 0.0, 1.0)
    return u * u * (3 - 2 * u)


def _win(t, a, b, fin=0.22, fout=0.22):
    if t < a or t > b:
        return 0.0
    return float(min(1.0, (t - a) / fin if fin else 1.0, (b - t) / fout if fout else 1.0))


# ---- assets ------------------------------------------------------------------------------------------------------
@lru_cache(None)
def tex(name):
    return np.load(ASSETS / f"{name}.npy").astype(np.float32)


def bilinear(img, u, v, wrap_u=False):
    h, w = img.shape[:2]
    u = u - 0.5
    v = np.clip(v - 0.5, 0, h - 1.001)
    u = np.mod(u, w) if wrap_u else np.clip(u, 0, w - 1.001)
    u0 = np.floor(u).astype(np.int32)
    v0 = np.floor(v).astype(np.int32)
    fu, fv = (u - u0)[..., None], (v - v0)[..., None]
    u1 = (u0 + 1) % w if wrap_u else np.minimum(u0 + 1, w - 1)
    v1 = np.minimum(v0 + 1, h - 1)
    return img[v0, u0] * (1 - fu) * (1 - fv) + img[v0, u1] * fu * (1 - fv) + img[v1, u0] * (1 - fu) * fv + img[v1, u1] * fu * fv


# ---- splatting (points, curves, streaks) ---------------------------------------------------------------------------
def splat(acc, xs, ys, ws):
    H, W = acc.shape
    x0 = np.floor(xs - 0.5).astype(np.int64)
    y0 = np.floor(ys - 0.5).astype(np.int64)
    fx, fy = xs - 0.5 - x0, ys - 0.5 - y0
    for dx, dy, w in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)):
        xi, yi = x0 + dx, y0 + dy
        m = (xi >= 0) & (xi < W) & (yi >= 0) & (yi < H)
        np.add.at(acc, (yi[m], xi[m]), (ws * w)[m])


def curve(acc, xs, ys, a, step=0.5):
    """resample a polyline at ~step px and splat it (weight = arc length, so the line is even at any slant)"""
    xs, ys, a = np.asarray(xs, float), np.asarray(ys, float), np.broadcast_to(np.asarray(a, float), np.shape(xs))
    seg = np.hypot(np.diff(xs), np.diff(ys))
    n = np.maximum(1, np.ceil(seg / step).astype(int))
    if n.sum() > 400_000:
        return
    idx = np.repeat(np.arange(len(seg)), n)
    f = (np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n)) / np.repeat(n, n)
    px = xs[idx] + (xs[idx + 1] - xs[idx]) * f
    py = ys[idx] + (ys[idx + 1] - ys[idx]) * f
    pa = a[idx] + (a[idx + 1] - a[idx]) * f
    splat(acc, px, py, pa * np.repeat(seg / n, n))


def line_layer(acc, k, core=0.8, glow=5.0, gw=0.35):
    """a splatted line buffer -> soft core + glow"""
    return gaussian_filter(acc, core * k) + gw * gaussian_filter(acc, glow * k)


# ---- the frame ---------------------------------------------------------------------------------------------------
@lru_cache(None)
def background(W, H):
    k = W / 1080
    yy, xx = np.mgrid[:H, :W].astype(np.float32)
    d = np.hypot((xx - T.RING_C[0] * k) / (900 * k), (yy - T.RING_C[1] * k) / (1300 * k))
    lo, hi = lin(np.array([3, 5, 12])), lin(np.array([12, 20, 40]))
    base = lo + (hi - lo) * np.clip(1 - d, 0, 1)[..., None] ** 1.8
    return base.astype(np.float32)


@lru_cache(None)
def star_list():
    rng = np.random.default_rng(21)
    n = 900
    return rng.uniform(0, 2 * np.pi, n), rng.uniform(0, 1.5, n), rng.uniform(0.02, 0.5, n) ** 1.7, rng.uniform(0, 2 * np.pi, n)


def star_layer(t, W, H):
    """a self-similar star field that zooms with the camera (0.35 decades per camera decade): loop-safe"""
    k = W / 1080
    phi, rho, mag, tw = star_list()
    acc = np.zeros((H, W), np.float32)
    cx, cy = T.RING_C[0] * k, T.RING_C[1] * k

    def pos(tt):
        c = (rho + 0.35 * T.logs(tt)) % 1.5
        r = 30 * k * 10 ** c
        return cx + r * np.cos(phi), cy + r * np.sin(phi), c

    x1, y1, c1 = pos(t)
    x0, y0, _ = pos(t - 1.5 / 60)
    fade = np.clip(c1 / 0.25, 0, 1) * np.clip((1.5 - c1) / 0.08, 0, 1)
    jump = np.hypot(x1 - x0, y1 - y0) > 300 * k
    a = mag * fade * (0.8 + 0.2 * np.sin(2 * np.pi * 3 * t / T.DUR + tw)) * 0.9
    n = 12
    f = np.linspace(0, 1, n)[:, None]
    xs = (x0 + (x1 - x0) * f).ravel()
    ys = (y0 + (y1 - y0) * f).ravel()
    ws = np.broadcast_to(np.where(jump, 0, a) / n, (n, len(a))).ravel()
    splat(acc, xs, ys, ws)
    return gaussian_filter(acc, 0.6 * k) * (2 * np.pi * 0.36 * k * k) ** 0 * 1.6


def galaxy_layer(img, t, cam, W, H, alpha):
    """the procedural Milky Way on the galactic plane (z = 0), orthographic: screen px -> plane is affine"""
    if alpha <= 0.003:
        return
    k = W / 1080
    s, c, R = cam
    A = np.array([[R[0, 0], R[0, 1]], [R[1, 0], R[1, 1]]]) * s * k   # plane (x, y) km -> screen (x, -y) px
    off = -(c @ R.T)[:2] * s * k + np.array([T.RING_C[0] * k, -T.RING_C[1] * k])
    Ai = np.linalg.inv(A)
    yy, xx = np.mgrid[:H, :W].astype(np.float32)
    sx, sy = xx + 0.5 - off[0], -(yy + 0.5) - off[1]
    px = Ai[0, 0] * sx + Ai[0, 1] * sy                     # km from the Sun along galactic x
    py = Ai[1, 0] * sx + Ai[1, 1] * sy
    gx = px / T.LY - T.R0_LY                               # ly from the centre
    gy = py / T.LY
    g = tex("galaxy")
    u = (gx + GAL_HALF) / (2 * GAL_HALF) * GAL_N
    v = (gy + GAL_HALF) / (2 * GAL_HALF) * GAL_N
    inside = (u > 1) & (u < GAL_N - 1) & (v > 1) & (v < GAL_N - 1)
    out = np.zeros((H, W, 3), np.float32)
    out[inside] = bilinear(g, u[inside], v[inside])
    img += out * np.array([0.85, 0.95, 1.12], np.float32) * alpha * 0.55


def draw_earth(img, t, cam, W, H):
    """Earth as a lit, spinning sphere (day map, city lights, atmosphere) when it is big enough; returns its screen
    (x, y, radius px)"""
    k = W / 1080
    s, c, R = cam
    d = T.cal(t)
    E = T.earth_pos(d)
    ex, ey, _ = T.to_screen(t, E, cam)
    ex, ey = ex * k, ey * k
    rp = T.R_EARTH * s * k
    L = -E / np.linalg.norm(E)                              # towards the Sun
    if rp < 1.2:
        return ex, ey, rp
    pad = rp * 0.12 + 3
    x0, x1 = int(max(0, ex - rp - pad)), int(min(W, ex + rp + pad + 1))
    y0, y1 = int(max(0, ey - rp - pad)), int(min(H, ey + rp + pad + 1))
    if x0 >= x1 or y0 >= y1:
        return ex, ey, rp
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    nx, ny = (xx + 0.5 - ex) / rp, -(yy + 0.5 - ey) / rp
    rad = np.sqrt(nx * nx + ny * ny)
    cov = np.clip((1 - rad) * rp + 0.5, 0, 1)
    sub = img[y0:y1, x0:x1]
    m = cov > 0
    if m.any():
        nxm, nym = nx[m], ny[m]
        nz = np.sqrt(np.clip(1 - nxm * nxm - nym * nym, 0, 1))
        N = nxm[:, None] * R[0] + nym[:, None] * R[1] + nz[:, None] * R[2]
        mu = N @ L
        x_ref = T.ECL2GAL @ np.array([1.0, 0, 0])            # the equinox direction: on the equator
        y_ref = np.cross(T.POLE, x_ref)
        lon = np.arctan2(N @ y_ref, N @ x_ref) - T.spin(t)
        lat = np.arcsin(np.clip(N @ T.POLE, -1, 1))
        day_t, night_t = tex("earth_day"), tex("earth_night")
        th, tw = day_t.shape[:2]
        u = (np.mod(lon / (2 * np.pi) + 0.5, 1.0)) * tw
        v = (0.5 - lat / np.pi) * th
        dayc = bilinear(day_t, u, v, wrap_u=True)
        nightc = bilinear(night_t, u, v, wrap_u=True)
        lit = _ss((mu + 0.04) / 0.16)
        dark = 1 - _ss((mu + 0.10) / 0.16)
        c_out = dayc * (np.clip(mu, 0, 1) ** 0.8 * 7.0 * lit)[:, None]
        c_out += nightc * (dark * 2.2)[:, None] * np.array([1.0, 0.86, 0.66], np.float32)
        c_out += lin(np.array([10, 18, 34])) * 0.6               # earthshine/airglow: the night side isn't black
        rim = (1 - nz) ** 2.5
        sun_side = np.clip(mu + 0.25, 0, 1)
        c_out += lin(np.array([80, 150, 255]))[None] * (rim * (0.10 + 1.4 * sun_side))[:, None]
        a = cov[m][:, None]
        sub[m] = sub[m] * (1 - a) + c_out * a
    # the atmosphere's halo just outside the limb, strongest on the Sun's side and when backlit
    out = (rad > 0.985) & (rad < 1.12)
    if out.any():
        ls = np.array([L @ R[0], L @ R[1]])
        ln = np.linalg.norm(ls)
        cosang = (nx[out] * ls[0] + ny[out] * ls[1]) / (rad[out] * max(ln, 1e-6)) if ln > 1e-6 else np.zeros(out.sum())
        back = max(0.0, -(L @ R[2]))
        h = np.exp(-np.clip(rad[out] - 1.0, 0, None) * rp / max(0.022 * rp, 1.0))
        strength = (0.18 + 1.6 * np.clip(cosang, 0, 1) ** 3 * (0.4 + back)) * h
        sub[out] += lin(np.array([95, 165, 255]))[None] * strength[:, None] * 0.55
    return ex, ey, rp


def glow_dot(acc3, x, y, colr, core, halo, a):
    H, W = acc3.shape[:2]
    r = int(halo * 4 + 2)
    x0, x1, y0, y1 = int(max(0, x - r)), int(min(W, x + r + 1)), int(max(0, y - r)), int(min(H, y + r + 1))
    if x0 >= x1 or y0 >= y1 or a <= 0:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32) + 0.5
    d2 = (xx - x) ** 2 + (yy - y) ** 2
    f = np.exp(-d2 / (2 * core * core)) * 1.0 + np.exp(-d2 / (2 * halo * halo)) * 0.22
    acc3[y0:y1, x0:x1] += colr * (f * a)[..., None]


def disc(acc3, x, y, r, colr, a):
    H, W = acc3.shape[:2]
    x0, x1, y0, y1 = int(max(0, x - r - 2)), int(min(W, x + r + 3)), int(max(0, y - r - 2)), int(min(H, y + r + 3))
    if x0 >= x1 or y0 >= y1 or a <= 0:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32) + 0.5
    cov = np.clip(r + 0.5 - np.hypot(xx - x, yy - y), 0, 1)
    acc3[y0:y1, x0:x1] += colr * (cov * a)[..., None]


def orbit_pts(t, n=720, d_from=None):
    d0 = T.cal(t) if d_from is None else d_from
    ds = d0 - np.linspace(0, T.P_YEAR, n)
    return np.array([T.earth_pos(x) for x in ds]), ds


def sheet_params():
    return 2.7 * T.AU                                      # radius of the galaxy-plane guide around the Sun


def behind_sheet(P, R, rad):
    """True where a point is hidden behind the disk guide (the ray to the camera crosses the plane inside it)"""
    v = R[2]
    if abs(v[2]) < 1e-6:
        return np.zeros(len(P), bool)
    tau = -P[:, 2] / v[2]
    X = P + tau[:, None] * v
    return (tau > 0) & (np.hypot(X[:, 0], X[:, 1]) < rad)


def sheet_layer(img, t, cam, W, H, a):
    if a <= 0.003:
        return
    k = W / 1080
    s, c, R = cam
    A = np.array([[R[0, 0], R[0, 1]], [R[1, 0], R[1, 1]]]) * s * k
    off = -(c @ R.T)[:2] * s * k + np.array([T.RING_C[0] * k, -T.RING_C[1] * k])
    Ai = np.linalg.inv(A)
    rad = sheet_params()
    rpx = rad * s * k * 1.05
    sx0, sy0, _ = T.to_screen(t, np.zeros(3), cam)
    x0, x1 = int(max(0, sx0 * k - rpx)), int(min(W, sx0 * k + rpx))
    y0, y1 = int(max(0, sy0 * k - rpx)), int(min(H, sy0 * k + rpx))
    if x0 >= x1 or y0 >= y1:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    sx, sy = xx + 0.5 - off[0], -(yy + 0.5) - off[1]
    px = (Ai[0, 0] * sx + Ai[0, 1] * sy) / rad
    py = (Ai[1, 0] * sx + Ai[1, 1] * sy) / rad
    r = np.hypot(px, py)
    fill = np.clip(1 - r, 0, 1) ** 0.6 * (r < 1)
    edge = np.exp(-((r - 1) * rad * s * k / (1.4 * k)) ** 2)
    lanes = np.exp(-((np.mod(px * 6 + 0.5, 1) - 0.5) * (rad * s * k / 6) / (0.9 * k)) ** 2) * np.clip(1 - r, 0, 1) ** 1.5
    tint = lin(np.array([70, 120, 200]))
    img[y0:y1, x0:x1] += tint * ((0.05 * fill + 0.35 * edge + 0.10 * lanes) * a)[..., None]


def streak_layer(t, W, H, cam, a):
    if a <= 0.003:
        return None
    k = W / 1080
    rng = np.random.default_rng(5)
    n = 1300
    X = rng.uniform(-6, 6, n) * T.AU
    Z = rng.normal(0, 1.4, n) * T.AU
    Y0 = rng.uniform(-10, 10, n) * T.AU
    mag = rng.uniform(0.15, 1.0, n) ** 2
    span = 20 * T.AU
    acc = np.zeros((H, W), np.float32)

    def at(tt):
        flow = 0.13283 * T.cal(tt) * T.AU                  # 230 km/s for a day = 0.1328 AU: space streams past us
        y = np.mod(Y0 - flow + span / 2, span) - span / 2
        return np.stack([X, y, Z], 1)

    P1, P0 = at(t), at(t - 3.0 / 60)
    x1, y1, _ = T.to_screen(t, P1, cam)
    x0, y0, _ = T.to_screen(t, P0, cam)
    wrap = np.abs(P1[:, 1] - P0[:, 1]) > span / 2
    edge = np.clip((span / 2 - np.abs(P1[:, 1])) / (3 * T.AU), 0, 1)
    m = 40
    f = np.linspace(0, 1, m)[:, None]
    xs = ((x0 + (x1 - x0) * f) * k).ravel()
    ys = ((y0 + (y1 - y0) * f) * k).ravel()
    ws = np.broadcast_to(np.where(wrap, 0, mag * edge) / m * f ** 1.5 * 2, (m, n)).ravel()
    splat(acc, xs, ys, ws)
    return gaussian_filter(acc, 0.7 * k) * a


def arrow(acc, x0, y0, x1, y1, a, head, k):
    curve(acc, [x0, x1], [y0, y1], [a, a])
    ang = math.atan2(y1 - y0, x1 - x0)
    for s in (1, -1):
        hx = x1 - head * math.cos(ang - s * 0.45)
        hy = y1 - head * math.sin(ang - s * 0.45)
        curve(acc, [x1, hx], [y1, hy], [a, a])


# ---- the speedometer ------------------------------------------------------------------------------------------------
@lru_cache(None)
def gauge_grid(W, H):
    k = W / 1080
    cx, cy, R = T.RING_C[0] * k, T.RING_C[1] * k, T.RING_R * k
    pad = 40 * k
    x0, x1, y0, y1 = int(cx - R - pad), int(cx + R + pad), int(cy - R - pad), int(cy + R + pad)
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32) + 0.5
    r = np.hypot(xx - cx, yy - cy)
    th = np.degrees(np.arctan2(-(yy - cy), xx - cx))
    u = np.mod(225 - th, 360) / 270
    return (x0, x1, y0, y1), r, u


def gauge_layer(img, t, W, H):
    k = W / 1080
    (x0, x1, y0, y1), r, u = gauge_grid(W, H)
    R = T.RING_R * k
    un = T.gauge_u(t)
    on = u <= 1.0
    arc_len = np.radians(270) * R
    dr = r - R
    out = np.zeros(r.shape + (3,), np.float32)
    # chrome track: a thin bright line with a softer bevel, lit from the top left
    lightk = 0.55 + 0.45 * np.cos(np.radians(270 * u - 225 + 135 - 90))
    track = np.exp(-(dr / (1.3 * k)) ** 2) * 0.9 + np.exp(-(dr / (5 * k)) ** 2) * 0.12
    out += col("CHROME", 0.55) * (track * lightk * on)[..., None]
    # ticks: minor every 2.5 %, major every 25 % (inside the track)
    for step, length, wpx, br in ((0.025, 12, 1.1, 0.45), (0.25, 26, 1.8, 1.0)):
        fr = u / step
        dist = np.abs(fr - np.round(fr)) * step * arc_len
        m = (dist < 3 * k) & (dr < -4 * k) & (dr > -(4 + length) * k) & on
        out += col("CHROME", br) * (np.clip(wpx * k + 0.5 - dist, 0, 1) * m)[..., None]
    # the red zone (top 10 %; 880K+ in the fine gear), pulsing on the beat while the needle is in it
    ga, gb, gw = T.gear(t)
    rf = T.RED_FROM[ga] * (1 - gw) + T.RED_FROM[gb] * gw
    red = on & (u >= rf)
    hot = float(_ss((un - rf) / 0.02)) * (1 - gold_level(t))
    beat = 0.5 + 0.5 * math.cos(2 * math.pi * t / T.BEAT)
    rk = 1.1 + hot * (1.0 + 1.4 * beat)
    out += col("RED", 1.0) * (np.exp(-((dr - 1 * k) / ((3.2 + 3 * hot) * k)) ** 2) * red * rk)[..., None]
    # the fill up to the needle: ice, turning gold in June
    gold = gold_level(t)
    dim = 1 - 0.45 * dec_level(t)
    fc = col("ICE") * (1 - gold) + col("GOLD") * gold
    fill = on & (u <= un)
    soft = np.clip((un - u) * arc_len / (2 * k) + 0.5, 0, 1)
    band = np.exp(-(dr / (3.6 * k)) ** 2) * 1.6 + np.exp(-(dr / (14 * k)) ** 2) * 0.28
    out += fc * (band * soft * fill * dim)[..., None]
    # the payoff: the whole track floods gold, with a flash on the drop
    if gold > 0:
        fl = flash(t)
        flood = np.exp(-(dr / (2.5 * k)) ** 2) * 0.9 + np.exp(-(dr / (22 * k)) ** 2) * (0.25 + 0.9 * fl)
        out += col("GOLD") * (flood * on * gold * (0.55 + 1.6 * fl))[..., None]
    # the needle tip: a bright notch across the track
    du = (u - un) * arc_len
    tip = np.exp(-(du / (2.2 * k)) ** 2) * ((dr > -40 * k) & (dr < 10 * k)) * on
    tip_glow = np.exp(-(du / (9 * k)) ** 2 - (dr / (12 * k)) ** 2) * on
    out += (col("INK", 2.2) * tip[..., None] + fc * 0.9 * tip_glow[..., None]) * (1.0 if un > 0.002 else 0.5)
    img[y0:y1, x0:x1] += out


def gold_level(t):
    return _win(t % T.DUR, T.T_PAY, T.END, 0.06, 0.0)


def flash(t):
    """the payoff's flash: instant on the drop, gone in ~0.6 s"""
    u = t % T.DUR - T.T_PAY
    return float(math.exp(-u / 0.22)) if u >= 0 else 0.0


def dec_level(t):
    return _win(t, T.T_DEC, T.T_DEC + 0.6, 0.06, 0.35)


# ---- words --------------------------------------------------------------------------------------------------------
_FONTS = {}


def font(path, size):
    key = (path, int(size))
    if key not in _FONTS:
        _FONTS[key] = ImageFont.truetype(path, int(size))
    return _FONTS[key]


MONTH_NAMES = ["JANUARY", "FEBRUARY", "MARCH", "APRIL", "MAY", "JUNE", "JULY", "AUGUST", "SEPTEMBER", "OCTOBER", "NOVEMBER",
               "DECEMBER"]


def fmt_kmh(v):
    v = int(round(v))
    if v >= 10_000:
        v = int(round(v, -3))
    return f"{v:,}"


def spaced(s):
    return "\u200a".join(s)


def text_layer(t, W, H, pos):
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

    # headline / payoff (top-left, two lines; fade-up)
    for t0, t1, lines, ck in T.HEAD:
        a = _win(t, t0, t1, 0.2, 0.22)
        if t0 < 0 and t <= 0.0001:
            a = 1.0
        if a <= 0:
            continue
        rise = (1 - min(1, (t - t0) / 0.25)) * 20 * k if t0 > 0 else 0
        pay = ck == "PAY"
        for i, s in enumerate(lines):
            if pay:
                f, y = font(F_HEAD, (104 if i == 0 else 60) * k), (236 if i == 0 else 360) * k
                rgb = PAL["GOLD"] if i == 0 else PAL["INK"]
                ai = a if i == 0 else _win(t, t0 + 0.35, t1, 0.25, 0.22)
                put(44 * k, y + rise, s, f, rgb, ai)
            else:
                put(44 * k, 236 * k + rise + i * 112 * k, s, font(F_HEAD, 104 * k), PAL["INK"], a)
    a = _win(t, T.FUNNEL[0], T.FUNNEL[1], 0.35, 0.22)
    put(T.RING_C[0] * k, 1420 * k, T.FUNNEL[2], font(F_SEMI, 42 * k), PAL["ICE"], a * 0.9, "mm")

    # dial labels (roll during a gear shift)
    ga, gb, w = T.gear(t)
    fl = font(F_SEMI, 42 * k)
    cx, cy, R = T.RING_C[0] * k, T.RING_C[1] * k, T.RING_R * k
    for gi, aw, slide in ((ga, 1 - w, w), (gb, w, -(1 - w))) if ga != gb else ((ga, 1.0, 0.0),):
        for j, lab in enumerate(T.GEAR_LABELS[gi]):
            ang = math.radians(225 - 270 * j)
            rr = R - (70 - 26 * slide) * k
            put(cx + rr * math.cos(ang) + (24 if j == 0 else -24) * k, cy - rr * math.sin(ang), lab, fl,
                PAL["RED"] if j == 1 else PAL["DIM"], aw * 0.95, "mm")

    # the readout: number + unit, the step label and its note
    v = T.readout_kmh(t)
    num = fmt_kmh(v)
    pop = float(_ss((t % T.DUR - T.T_PAY) / 0.18))
    fn, fu = font(F_NUM, (92 + 20 * pop) * k), font(F_SEMI, 42 * k)
    wn = d.textlength(num, font=fn)
    wu = d.textlength(" km/h", font=fu)
    x0 = cx - (wn + wu) / 2
    gold = gold_level(t)
    rgb_num = tuple(int(a_ * (1 - gold) + b_ * gold) for a_, b_ in zip(PAL["INK"], PAL["GOLD"]))
    put(x0, 1262 * k, num, fn, rgb_num, 1.0, "ls")
    put(x0 + wn, 1262 * k, " km/h", fu, PAL["DIM"], 1.0, "ls")
    fs = font(F_HEAD, 46 * k)
    for t0, t1, lab in T.STEP:
        put(cx, 1326 * k, spaced(lab), fs, PAL["INK"], _win(t, t0, t1, 0.18, 0.2), "mm")
    a = _win(t, T.RIDE_LABEL[0], T.RIDE_LABEL[1], 0.25, 0.22)
    if a > 0:
        mo = T.month_now(t).month
        rgb = PAL["GOLD"] if (mo == 6 and gold > 0) else PAL["ICE"] if mo == 12 else PAL["INK"]
        put(cx, 1326 * k, spaced(MONTH_NAMES[mo - 1]), fs, rgb, a, "mm")

    # object labels
    fo = font(F_HEAD, 42 * k)
    for key, (t0, t1) in T.OBJ.items():
        a = _win(t, t0, t1, 0.2, 0.25)
        if a <= 0 or key not in pos:
            continue
        x, y, lines, anchor = pos[key]
        put(x, y, lines[0], fo, PAL["INK"], a * 0.95, anchor)

    shadow = shadow.filter(ImageFilter.GaussianBlur(6 * k))
    out = Image.alpha_composite(shadow, layer)
    return np.asarray(out, np.float32) / 255


# ---- post -----------------------------------------------------------------------------------------------------------
def bloom(img, k):
    H, W = img.shape[:2]
    q = 4
    small = img.reshape(H // q, q, W // q, q, 3).mean((1, 3))
    lum = small.mean(2, keepdims=True)
    bright = np.clip(lum - 0.35, 0, None) / np.maximum(lum, 1e-4) * small
    b = gaussian_filter(bright, (3 * k, 3 * k, 0)) * 0.5 + gaussian_filter(bright, (12 * k, 12 * k, 0)) * 0.35
    return nd_zoom(b, (q, q, 1), order=1)[:H, :W]


def zoom_blur(img, t, k):
    """radial blur from the gauge centre while the camera zooms fast (a 180-degree shutter's worth)"""
    dl = T.dlogs(t) * (0.5 / T.FPS)
    if abs(dl) < 0.003:
        return img
    H, W = img.shape[:2]
    scale_end = 10 ** (-dl)                                 # where a pixel was half a frame ago, relative
    n = int(np.clip(abs(dl) * 400, 3, 16))
    cx, cy = T.RING_C[0] * k, T.RING_C[1] * k
    yy, xx = np.mgrid[:H, :W].astype(np.float32)
    acc = np.zeros_like(img)
    for i in range(n):
        f = scale_end ** (i / max(n - 1, 1))
        ys, xs = cy + (yy - cy) * f, cx + (xx - cx) * f
        for ch in range(3):
            acc[..., ch] += map_coordinates(img[..., ch], [ys, xs], order=1, mode="constant")
    return acc / n


def tonemap(x):
    return x * (1 + x / 9.0) / (1 + x)


# ---- frame ---------------------------------------------------------------------------------------------------------
def frame(t, W, H, seed=None):
    t = t % T.DUR
    k = W / 1080
    cam = T.camera(t)
    s, c, R = cam
    L = T.logs(t)
    img = background(W, H).copy()
    img += star_layer(t, W, H)[..., None] * lin(np.array([200, 215, 255]))[None, None] * 1.0
    pos = {}

    # the Milky Way (fades in as the zoom passes ~10^4 ly)
    ga = _win(t, *T.GALAXY, 0.0, 0.0) * float(_ss((-13.7 - L) / 1.1))
    if t > 7.0:                                             # diving back in: gone before it magnifies into haze
        ga *= float(_ss((-14.55 - L) / 0.35))
    galaxy_layer(img, t, cam, W, H, ga)

    scene = np.zeros_like(img)
    lines = np.zeros((H, W), np.float32)
    sx0, sy0, _ = T.to_screen(t, np.zeros(3), cam)            # the Sun on screen (1080 units)
    in_ride = _win(t, *T.ORBIT_D, 0.4, 0.5)

    # the galaxy-plane guide and the streaming stars (the ride)
    st = streak_layer(t, W, H, cam, _win(t, *T.STREAKS, 0.5, 0.5))
    if st is not None:
        scene += st[..., None] * lin(np.array([170, 200, 255]))[None, None] * 1.9

    # Earth's orbit (B: around the Sun; D: tilted against the disk guide)
    oa = max(_win(t, *T.ORBIT_B, 0.4, 0.4), in_ride) * float(_ss((-5.25 - L) / 0.35))   # only once the orbit fits
    if oa > 0.003:
        P, ds = orbit_pts(t)
        xs, ys, _ = T.to_screen(t, P, cam)
        age = (T.cal(t) - ds) / T.P_YEAR                   # 0 at Earth, 1 a year ago
        a = 0.28 + 0.9 * np.exp(-age / 0.10)
        curve(lines, xs * k, ys * k, a * oa)
    # the Sun's path (up the screen) and Earth's own motion: with it in June, against it in December (the ride)
    aa = _win(t, *T.ARROW, 0.5, 0.5)
    gold = gold_level(t)
    if aa > 0.003:
        arr_s = np.zeros((H, W), np.float32)
        arr_e = np.zeros((H, W), np.float32)
        bx, by, _ = T.to_screen(t, T.TRAVEL * 0.16 * T.AU, cam)
        tx, ty, _ = T.to_screen(t, T.TRAVEL * 1.55 * T.AU, cam)
        arrow(arr_s, bx * k, by * k, tx * k, ty * k, 1.0, 34 * k, k)
        d = T.cal(t)
        E = T.earth_pos(d)
        vh = T.earth_vel(d)
        vh /= np.linalg.norm(vh)
        fwd = float(vh @ T.TRAVEL)                        # -0.5 .. 0.5: the forward part of Earth's motion
        e0x, e0y, _ = T.to_screen(t, E + vh * 0.14 * T.AU, cam)
        e1x, e1y, _ = T.to_screen(t, E + vh * 0.95 * T.AU, cam)
        arrow(arr_e, e0x * k, e0y * k, e1x * k, e1y * k, 1.0, 30 * k, k)
        c_s = col("ICE") * (1 - gold) + col("GOLD") * gold
        c_e = (col("INK") * (0.55 + 0.9 * max(0.0, fwd)) * (1 - 0.5 * dec_level(t))) * (1 - gold) + col("GOLD") * gold
        boost = 1 + 1.5 * flash(t)
        scene += line_layer(arr_s, k, 1.9, 7.0, 0.55)[..., None] * c_s * 1.5 * aa * boost
        scene += line_layer(arr_e, k, 1.9, 7.0, 0.55)[..., None] * c_e * 1.5 * aa * boost
        pos["SUN_D"] = (sx0 * k, sy0 * k + 48 * k, ["SUN"], "mm")
    lt = line_layer(lines, k, 0.75, 5.0, 0.4)
    scene += lt[..., None] * col("ICE") * 0.9

    # the Sun
    sa = max(_win(t, 2.0, 5.2, 0.4, 0.4), _win(t, 7.6, T.END, 0.4, 0.5))
    if sa > 0:
        rs = max(T.R_SUN * s * k, 0.0)
        glow_dot(scene, sx0 * k, sy0 * k, lin(np.array([255, 236, 200])), max(2.4 * k, rs * 0.8), 22 * k, 3.2 * sa)
        disc(scene, sx0 * k, sy0 * k, max(rs, 3.5 * k), lin(np.array([255, 246, 228])) * 3.0, sa)
        pos["SUN_B"] = (sx0 * k, sy0 * k + 30 * k, ["SUN"], "mm")
    # the Sun as a marked star in the galaxy view, and the galaxy's centre
    if ga > 0.05:
        ring_acc = np.zeros((H, W), np.float32)
        th = np.linspace(0, 2 * np.pi, 120)
        curve(ring_acc, sx0 * k + 13 * k * np.cos(th), sy0 * k + 13 * k * np.sin(th), np.full(120, 1.0))
        scene += line_layer(ring_acc, k, 0.7, 3.0, 0.3)[..., None] * col("INK") * ga
        glow_dot(scene, sx0 * k, sy0 * k, lin(np.array([255, 240, 210])), 2.2 * k, 7 * k, 2.0 * ga)
        pos["SUN_C"] = (sx0 * k + 26 * k, sy0 * k - 2 * k, ["SUN"], "lm")
        gx, gy, _ = T.to_screen(t, T.GC, cam)
        pos["GC_C"] = (gx * k, gy * k - 92 * k, ["MILKY WAY CENTRE"], "mm")
        # the Sun's galactic orbit, dashed
        th = np.linspace(0, 2 * np.pi, 721)
        Pg = T.GC + T.R0_LY * T.LY * np.stack([-np.cos(th), -np.sin(th), np.zeros_like(th)], 1)
        ox, oy, _ = T.to_screen(t, Pg, cam)
        dash = (np.mod(th * 40, 1) < 0.55).astype(float)
        oacc = np.zeros((H, W), np.float32)
        curve(oacc, ox * k, oy * k, dash * 0.6)
        scene += line_layer(oacc, k, 0.7, 3.0, 0.3)[..., None] * col("ICE") * ga

    # Earth (sphere when big, a marked point when small)
    ex, ey, rp = draw_earth(scene, t, cam, W, H)
    ma = float(1 - _ss((rp - 1.5) / 3.0)) * max(_win(t, 1.8, 5.0, 0.3, 0.4), _win(t, 7.8, T.END, 0.4, 0.3))
    if ma > 0:
        eg = gold_level(t)
        glow_dot(scene, ex, ey, lin(np.array([150, 205, 255])) * (1 - eg) + col("GOLD") * eg, 3.4 * k, 12 * k,
                 2.6 * ma * (1 + 2.5 * flash(t)))
        disc(scene, ex, ey, 5.0 * k, col("INK", 1.6), ma)
    pos["EARTH_B"] = (ex + 20 * k, ey + 4 * k, ["EARTH"], "lm")
    sxk = T.to_screen(t, np.zeros(3), cam)[0] * k        # the label sits on Earth's outer side, clear of the Sun
    pos["EARTH_D"] = (ex + 22 * k, ey, ["EARTH"], "lm") if ex >= sxk else (ex - 22 * k, ey, ["EARTH"], "rm")

    scene = zoom_blur(scene, t, k)
    img += scene
    gauge_layer(img, t, W, H)
    u = t - T.T_PAY
    if 0 <= u < 0.9:                                        # the payoff's shockwave: a gold ring leaving the gauge
        yy, xx = np.mgrid[:H, :W].astype(np.float32)
        rr = np.hypot(xx - T.RING_C[0] * k, yy - T.RING_C[1] * k)
        rad = (T.RING_R + 620 * (1 - (1 - u / 0.9) ** 2.5)) * k
        img += col("GOLD") * (np.exp(-((rr - rad) / (9 * k)) ** 2) * 2.2 * (1 - u / 0.9) ** 1.6)[..., None]
    img += bloom(img, k)

    # grade: a cool lift in the shadows, warm highlights, a soft vignette
    img = tonemap(img)
    yy, xx = np.mgrid[:H, :W].astype(np.float32)
    vig = 1 - 0.32 * np.clip(np.hypot((xx - W * 0.45) / (W * 0.8), (yy - H * 0.47) / (H * 0.62)), 0, 1.2) ** 2
    img *= vig[..., None]
    rgb = to_srgb(img)
    txt = text_layer(t, W, H, pos)
    rgb = rgb * (1 - txt[..., 3:]) + txt[..., :3] * txt[..., 3:]
    rng = np.random.default_rng(int(round(t * T.FPS)) if seed is None else seed)
    rgb = rgb * 255 + rng.uniform(-0.6, 0.6, rgb.shape)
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


CARD = [(0, 0, 0), (255, 255, 255), (236, 242, 250), (140, 205, 255), (255, 196, 92), (225, 52, 62), (5, 9, 20), (30, 200, 60)]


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
