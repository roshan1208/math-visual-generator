"""planets_gap reel renderer (engine "python"): numpy, linear light, one true-scale world (timeline.py).
Planets are NASA imagery: Jupiter/Saturn/Moon maps wrapped on rotating spheres, the rest photographed disks (prep_assets.py).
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
ASSETS = HERE / "assets"
F_HEAD, F_SEMI, F_NUM = "C:/Windows/Fonts/seguibl.ttf", "C:/Windows/Fonts/seguisb.ttf", "C:/Windows/Fonts/seguisb.ttf"
F_SYM = "C:/Windows/Fonts/segoeuib.ttf"

PAL = {"INK": (243, 233, 225), "DIM": (156, 133, 120), "AMBER": (255, 138, 61), "ROSE": (255, 84, 72), "LINE": (120, 104, 96)}
SPHERE = {"Jupiter": "tex_jupiter.png", "Saturn": "tex_saturn.png", "Moon": "tex_moon.png"}
DISK = {"Uranus": "disk_uranus.png", "Neptune": "disk_neptune.png", "Venus": "disk_venus.png", "Mars": "disk_mars.png",
        "Mercury": "disk_mercury.png", "Earth": "disk_earth.png"}
TURNS = {"Jupiter": 2, "Saturn": 2, "Moon": 0}           # whole turns per loop (time-lapse spin; loop-safe)
LIGHT = np.array([-0.42, -0.34, 0.84])
LIGHT /= np.linalg.norm(LIGHT)


def lin(a):
    a = np.asarray(a, np.float32) / 255
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4).astype(np.float32)


def to_srgb(l):
    l = np.clip(l, 0, 1)
    return np.where(l <= 0.0031308, l * 12.92, 1.055 * np.power(l, 1 / 2.4) - 0.055)


def col(key, k=1.0):
    return lin(np.array(PAL[key])) * k


# ---- assets (cached per process and per size) ---------------------------------------------------------------------
@lru_cache(None)
def sphere_tex(name, width):
    im = Image.open(ASSETS / SPHERE[name]).convert("RGB")
    return lin(np.asarray(im.resize((width, width // 2), Image.LANCZOS)))


@lru_cache(None)
def disk_tex(name, size):
    im = Image.open(ASSETS / DISK[name]).convert("RGBA").resize((size, size), Image.LANCZOS)
    a = np.asarray(im)
    return lin(a[..., :3])


def _pow2(n, lo=16, hi=4096):
    return int(min(hi, max(lo, 2 ** math.ceil(math.log2(max(n, 1))))))


def bilinear(tex, u, v, wrap_u=False):
    h, w = tex.shape[:2]
    u = u - 0.5
    v = np.clip(v - 0.5, 0, h - 1.001)
    if wrap_u:
        u = np.mod(u, w)
    else:
        u = np.clip(u, 0, w - 1.001)
    u0 = np.floor(u).astype(np.int32)
    v0 = np.floor(v).astype(np.int32)
    fu, fv = (u - u0)[..., None], (v - v0)[..., None]
    u1 = (u0 + 1) % w if wrap_u else np.minimum(u0 + 1, w - 1)
    v1 = np.minimum(v0 + 1, h - 1)
    return (tex[v0, u0] * (1 - fu) * (1 - fv) + tex[v0, u1] * fu * (1 - fv) + tex[v1, u0] * (1 - fu) * fv + tex[v1, u1] * fu * fv)


# ---- the frame ---------------------------------------------------------------------------------------------------
class View:
    """world px (1080-wide units) -> screen px of a W x H frame, through the zoom and the shake."""

    def __init__(self, t, W):
        self.k = W / 1080
        self.z, self.c = T.camera(t)
        self.sh = T.shake(t)

    def xy(self, x, y):
        cx, cy = self.c
        return ((cx + self.z * (x - cx) + self.sh[0]) * self.k, (cy + self.z * (y - cy) + self.sh[1]) * self.k)

    def len(self, r):
        return r * self.z * self.k


@lru_cache(None)
def background(W, H):
    """Deep space: a faint cool glow behind the well, sparse stars in three twinkle groups (loop-safe phases)."""
    yy, xx = np.mgrid[:H, :W].astype(np.float32)
    k = W / 1080
    d = np.hypot((xx - 640 * k) / (900 * k), (yy - 900 * k) / (1300 * k))
    base = lin(np.array([3, 4, 8])) + (lin(np.array([13, 14, 24])) - lin(np.array([3, 4, 8]))) * np.clip(1 - d, 0, 1)[..., None] ** 1.6
    rng = np.random.default_rng(11)
    groups = []
    for g in range(3):
        layer = np.zeros((H, W), np.float32)
        n = int(70 * k * k * 1.0) if k > 0.6 else 70
        n = 70
        xs, ys = rng.uniform(0, W, n), rng.uniform(0, H, n)
        mag = rng.uniform(0.02, 0.22, n) ** 1.6
        for x, y, m in zip(xs, ys, mag):
            xi, yi = int(x), int(y)
            if 0 <= xi < W and 0 <= yi < H:
                layer[yi, xi] += m
        layer = gaussian_filter(layer, 0.7 * k) * (2 * math.pi * (0.7 * k) ** 2)
        groups.append(layer)
    return base.astype(np.float32), groups


def draw_sphere_or_disk(img, view, name, x, y, r, sq=0.0, rot=0.0, dim=1.0, cap=None, glow=None):
    """A lit planet of world radius r at world (x, y). sq > 0 flattens it. cap = (lid_world_y, colour, strength):
    tint the part above the lid (Neptune sticking out). Returns nothing; writes into img (linear)."""
    H, W = img.shape[:2]
    sx, sy = view.xy(x, y)
    rx, ry = view.len(r) * (1 + 0.5 * sq), view.len(r) * (1 - sq)
    if rx < 0.3:
        return
    x0, x1 = int(max(0, math.floor(sx - rx - 2))), int(min(W, math.ceil(sx + rx + 2)))
    y0, y1 = int(max(0, math.floor(sy - ry - 2))), int(min(H, math.ceil(sy + ry + 2)))
    if x0 >= x1 or y0 >= y1:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    nx, ny = (xx + 0.5 - sx) / rx, (yy + 0.5 - sy) / ry
    rr = nx * nx + ny * ny
    rad = np.sqrt(rr)
    cov = np.clip((1 - rad) * min(rx, ry) + 0.5, 0, 1)
    m = cov > 0
    if not m.any():
        return
    nxm, nym = nx[m], ny[m]
    nz = np.sqrt(np.clip(1 - nxm * nxm - nym * nym, 0, 1))
    lam = np.clip(nxm * LIGHT[0] + nym * LIGHT[1] + nz * LIGHT[2], 0, 1)
    pr = min(rx, ry)
    if name in SPHERE:
        lon = np.arctan2(nxm, nz) + rot
        lat = np.arcsin(np.clip(-nym, -1, 1))
        tw = _pow2(4 * pr * 2)
        tex = sphere_tex(name, min(tw, 2048))
        th, tww = tex.shape[:2]
        c = bilinear(tex, (lon / (2 * np.pi) + 0.5) * tww, (0.5 - lat / np.pi) * th, wrap_u=True)
        shade = (0.10 + 0.90 * lam) * (0.55 + 0.45 * nz ** 0.35)
        c = c * shade[:, None] * 1.25
    else:
        size = _pow2(2 * pr * 1.5, lo=8, hi=512)
        tex = disk_tex(name, size)
        c = bilinear(tex, (nxm * 0.5 + 0.5) * size, (nym * 0.5 + 0.5) * size)
        shade = 0.62 + 0.38 * lam
        c = c * shade[:, None] * 1.12
    c = c * dim
    if cap is not None:
        lid_world, ccol, strength = cap
        _, lid_s = view.xy(0, lid_world)
        above = np.clip(lid_s - (yy[m] + 0.5) + 0.5, 0, 1)
        c = c * (1 - 0.75 * strength * above[:, None]) + ccol * (strength * above)[:, None] * 1.4
    a = cov[m][:, None]
    sub = img[y0:y1, x0:x1]
    sub[m] = sub[m] * (1 - a) + c * a
    if glow is not None:                                    # a thin atmosphere rim (Earth)
        gcol, gw = glow
        ring = np.clip(1 - np.abs(rad - 1.0) * min(rx, ry) / max(gw * min(rx, ry), 0.8), 0, 1) ** 2
        sub += gcol * ring[..., None] * 0.6


def hline(img, view, y_world, x0w, x1w, colr, alpha, width=2.0, dash=(14, 10), phase=0.0):
    H, W = img.shape[:2]
    xa, ys = view.xy(x0w, y_world)
    xb, _ = view.xy(x1w, y_world)
    w = width * view.k
    r0, r1 = int(max(0, ys - w - 2)), int(min(H, ys + w + 2))
    if r0 >= r1:
        return
    yy = np.arange(r0, r1, dtype=np.float32)[:, None] + 0.5
    xx = np.arange(W, dtype=np.float32)[None, :] + 0.5
    cov = np.clip(w / 2 + 0.5 - np.abs(yy - ys), 0, 1) * np.clip(np.minimum(xx - xa, xb - xx) + 0.5, 0, 1)
    if dash:
        p = (dash[0] + dash[1]) * view.k * view.z
        on = np.clip(np.minimum(np.mod(xx - xa + phase, p), dash[0] * view.k * view.z - np.mod(xx - xa + phase, p)) + 0.5, 0, 1)
        cov = cov * on
    img[r0:r1] += colr * (cov * alpha)[..., None]


def vbracket(img, view, x_world, ya, yb, colr, alpha, width=2.4, tick=10.0):
    """|<->| between ya and yb (world), at x_world: a vertical bar with end ticks."""
    H, W = img.shape[:2]
    xs, sa = view.xy(x_world, ya)
    _, sb = view.xy(x_world, yb)
    w, tk = width * view.k, tick * view.k
    c0, c1 = int(max(0, xs - tk - 3)), int(min(W, xs + tk + 3))
    r0, r1 = int(max(0, min(sa, sb) - w - 2)), int(min(H, max(sa, sb) + w + 2))
    if c0 >= c1 or r0 >= r1:
        return
    yy, xx = np.mgrid[r0:r1, c0:c1].astype(np.float32) + 0.5
    bar = np.clip(w / 2 + 0.5 - np.abs(xx - xs), 0, 1) * np.clip(np.minimum(yy - min(sa, sb), max(sa, sb) - yy) + 0.5, 0, 1)
    ticks = sum(np.clip(w / 2 + 0.5 - np.abs(yy - s), 0, 1) * np.clip(tk + 0.5 - np.abs(xx - xs), 0, 1) for s in (sa, sb))
    img[r0:r1, c0:c1] += colr * (np.clip(bar + ticks, 0, 1) * alpha)[..., None]


def soft_band(img, view, ya, yb, x0w, x1w, colr, alpha):
    """A soft glowing band (the spare sliver) between world ya < yb."""
    H, W = img.shape[:2]
    xa, sa = view.xy(x0w, ya)
    xb, sb = view.xy(x1w, yb)
    pad = 30 * view.k
    r0, r1 = int(max(0, sa - pad)), int(min(H, sb + pad))
    c0, c1 = int(max(0, xa - pad)), int(min(W, xb + pad))
    if r0 >= r1 or c0 >= c1:
        return
    yy, xx = np.mgrid[r0:r1, c0:c1].astype(np.float32) + 0.5
    s = 6 * view.k
    fy = 1 / (1 + np.exp(-(yy - sa) / s * 2)) * 1 / (1 + np.exp(-(sb - yy) / s * 2))
    fx = 1 / (1 + np.exp(-(xx - xa) / (3 * s))) * 1 / (1 + np.exp(-(xb - xx) / (3 * s)))
    img[r0:r1, c0:c1] += colr * (fy * fx * alpha)[..., None]


# ---- words --------------------------------------------------------------------------------------------------------
_FONTS = {}


def font(path, size):
    k = (path, int(size))
    if k not in _FONTS:
        _FONTS[k] = ImageFont.truetype(path, int(size))
    return _FONTS[k]


def _text(draw, xy, s, f, fill, anchor="la", sym=None):
    if "→" in s and sym is not None:
        x, y = xy
        a, b = s.split("→")
        draw.text((x, y), "→", font=sym, fill=fill, anchor=anchor)
        x += draw.textlength("→ ", font=sym)
        draw.text((x, y), b.strip(), font=f, fill=fill, anchor=anchor)
        return
    draw.text(xy, s, font=f, fill=fill, anchor=anchor)


def _win(t, a, b, fin=0.22, fout=0.22):
    if t < a or t > b:
        return 0.0
    return min(1.0, (t - a) / fin if fin else 1.0, (b - t) / fout if fout else 1.0)


def text_layer(t, W, H, view):
    k = W / 1080
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d, ds = ImageDraw.Draw(layer), ImageDraw.Draw(shadow)

    def put(x, y, s, f, rgb, a, anchor="la", sym=None):
        if a <= 0.003:
            return
        _text(ds, (x, y + 3 * k), s, f, (0, 0, 0, int(235 * a)), anchor, sym)
        _text(ds, (x, y), s, f, (0, 0, 0, int(160 * a)), anchor, sym)
        _text(d, (x, y), s, f, (*rgb, int(255 * a)), anchor, sym)

    # headline (top-left, two lines; fades in with a short rise)
    for t0, t1, lines, ck in T.HEAD:
        a = _win(t, t0, t1, 0.18, 0.2)
        if t0 < 0 and t <= 0.0001:
            a = 1.0
        if a <= 0:
            continue
        rise = (1 - min(1, (t - t0) / 0.22)) * 18 * k if t0 > 0 else 0
        big = lines[1] == ""
        f = font(F_HEAD, (112 if big else 86) * k)
        fs = font(F_SYM, (112 if big else 86) * k)
        y = 236 * k + rise
        for i, s in enumerate(lines):
            if s:
                put(44 * k, y + i * 92 * k, s, f, PAL[ck] if (i == 0 or ck != "AMBER") else PAL["AMBER"], a, sym=fs)

    fsub = font(F_SEMI, 42 * k)
    for t0, t1, lines in T.SUB:
        a = _win(t, t0, t1, 0.18, 0.2)
        if t0 < 0 and t <= 0.0001:
            a = 1.0
        for i, s in enumerate(lines):
            put(46 * k, (438 + i * 50) * k, s, fsub, PAL["INK"], a * 0.92)

    # planet names, briefly, as each lands
    names = dict(T.LAND)
    names["Neptune"] = T.T_FIT
    fn = font(F_HEAD, 30 * k)
    for n, tl in names.items():
        a = _win(t, tl + 0.02, tl + 1.0, 0.12, 0.3) * 0.9
        if a <= 0:
            continue
        y = T.REST[n]
        if T.R[n] > 60:
            sx, sy = view.xy(T.XC, y)
            put(sx, sy, n.upper(), fn, PAL["INK"], a, anchor="mm")
        elif n == "Mars":                                  # small ones alternate sides so neighbours don't collide
            sx, sy = view.xy(T.XC + T.R[n] + 18, y)
            put(sx, sy, n.upper(), fn, PAL["INK"], a, anchor="lm")
        else:
            sx, sy = view.xy(T.XC - T.R[n] - 18, y)
            put(sx, sy, n.upper(), fn, PAL["INK"], a, anchor="rm")

    # Earth and the Moon (always on)
    fl = font(F_SEMI, 28 * k)
    ex, ey = view.xy(T.XC + T.R_EARTH + 16, T.YE + T.R_EARTH)
    put(ex, ey, "EARTH", fl, PAL["DIM"], 0.95, anchor="lm")
    mx, my = view.xy(T.XC + 124, T.lid(t))                 # just past the lid line's end, below it: clear of the top band
    busy = max(_win(t, T.T_BONK, T.T_BACK + 0.3, 0.05, 0.2), _win(t, T.T_FIT + 0.1, 14.05, 0.15, 0.3))   # bracket labels own that spot
    put(mx, my + 14 * k, "MOON", fl, PAL["DIM"], 0.95 * (1 - busy), anchor="lm")

    # the numbers: the row's total vs the gap (counts up as the Moon drifts out)
    a = _win(t, 6.35, 13.9, 0.25, 0.3)
    if a > 0:
        fnum, flab = font(F_NUM, 44 * k), font(F_SEMI, 27 * k)
        g = T.gap_label(t)
        over = g * 1000 >= T.TOTAL
        x0, y0 = 44 * k, 820 * k
        put(x0, y0, "7 PLANETS", flab, PAL["DIM"], a)
        put(x0, y0 + 32 * k, f"{round(T.TOTAL / 1000):,},000 km", fnum, PAL["INK"], a)
        put(x0, y0 + 104 * k, "GAP TO THE MOON", flab, PAL["DIM"], a)
        put(x0, y0 + 136 * k, f"{g:,},000 km", fnum, PAL["AMBER"] if over else PAL["ROSE"], a)

    # bracket labels (bonk: too big; fit: to spare)
    fb = font(F_SEMI, 32 * k)
    a = _win(t, T.T_BONK + 0.05, T.T_BACK + 0.25, 0.1, 0.2)
    if a > 0:
        sx, sy = view.xy(T.XC + T.R["Neptune"] + 48, (T.lid(t) + T.TOP_ALL) / 2)
        put(sx, sy, "+3,700 km", fb, PAL["ROSE"], a, anchor="lm")
    a = _win(t, T.T_FIT + 0.25, 13.95, 0.2, 0.3)
    if a > 0:
        sx, sy = view.xy(T.XC + T.R["Neptune"] + 34, (T.lid(t) + T.TOP_ALL) / 2)
        put(sx, sy, "17,000 km", fb, PAL["AMBER"], a, anchor="lm")
        put(sx, sy + 34 * k, "to spare", font(F_SEMI, 26 * k), PAL["AMBER"], a * 0.9, anchor="lm")

    shadow = shadow.filter(ImageFilter.GaussianBlur(6 * k))
    out = Image.alpha_composite(shadow, layer)
    return np.asarray(out, np.float32) / 255


def frame(t, W, H, seed=None):
    t = t % T.DUR
    view = View(t, W)
    base, groups = background(W, H)
    img = base.copy()
    for g, layer in enumerate(groups):
        img += layer[..., None] * (0.65 + 0.35 * math.sin(2 * math.pi * (g + 1) * t / T.DUR + 2.1 * g))
    # parallax-free stars under a zoom: scale the star field with the camera only a little (they're "far")
    lid = T.lid(t)

    # the well's guides: Earth's surface (floor) and the Moon's near surface (lid)
    span = (T.XC - 250, T.XC + 250)
    lid_span = (T.XC - 110, T.XC + 110)                     # short: clear of the headline
    lid_col, lid_a = col("LINE"), 0.55
    hit = T.T_BONK <= t < T.T_BACK + 0.3
    fit = T.T_FIT <= t < 14.0
    if hit:
        lid_col, lid_a = col("ROSE"), 0.9
    elif fit:
        lid_col, lid_a = col("AMBER"), 0.9
    hline(img, view, T.YE, *span, col("LINE"), 0.45)
    hline(img, view, lid, *lid_span, lid_col, lid_a)

    # the spare sliver at the fit, and the overshoot bracket at the bonk
    if fit:
        a = _win(t, T.T_FIT + 0.05, 13.95, 0.15, 0.4)
        vbracket(img, view, T.XC + T.R["Neptune"] + 16, lid, T.TOP_ALL, col("AMBER"), 0.95 * a)
    if hit:
        a = _win(t, T.T_BONK, T.T_BACK + 0.25, 0.04, 0.2)
        vbracket(img, view, T.XC + T.R["Neptune"] + 16, T.TOP_ALL, lid, col("ROSE"), 0.95 * a)

    # Earth (with a thin atmosphere) and the Moon (behind the planets)
    draw_sphere_or_disk(img, view, "Earth", T.XC, T.YE + T.R_EARTH, T.R_EARTH, glow=(lin(np.array([90, 150, 255])), 0.18))
    draw_sphere_or_disk(img, view, "Moon", T.XC, lid - T.R_MOON, T.R_MOON)

    # planets: rack first (behind), flying ones last
    bs = T.bodies(t)
    bs.sort(key=lambda b: (b["dim"] == 1.0 and b["x"] != T.RACK_X, b["r"] < 30))
    for b in bs:
        n = b["name"]
        rot = 2 * math.pi * TURNS.get(n, 0) * t / T.DUR
        cap = None
        if n == "Neptune" and T.T_BONK <= t < T.T_BACK + 0.15:
            cap = (lid, col("ROSE"), _win(t, T.T_BONK, T.T_BACK + 0.15, 0.03, 0.15))
        draw_sphere_or_disk(img, view, n, b["x"], b["y"], b["r"], sq=b["sq"], rot=rot, dim=b["dim"], cap=cap)

    # gentle bloom on the brightest parts only
    lum = img.mean(2)
    bright = np.clip(lum - 0.55, 0, None)[..., None] * img / np.maximum(lum[..., None], 1e-4)
    img += gaussian_filter(bright, (10 * view.k, 10 * view.k, 0)) * 0.35

    rgb = to_srgb(img)
    txt = text_layer(t, W, H, view)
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
        for k, img in enumerate(pool.imap(_job, [(t, W, H) for t in times], chunksize=2)):
            enc.stdin.write(img.tobytes())
            if k % 240 == 0:
                print(f"  {out.name}: {k}/{len(times)}", flush=True)
    enc.stdin.close()
    enc.wait()
    print(out)


CARD = [(0, 0, 0), (255, 255, 255), (243, 233, 225), (255, 138, 61), (255, 84, 72), (20, 32, 58), (200, 30, 30), (30, 200, 60)]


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
