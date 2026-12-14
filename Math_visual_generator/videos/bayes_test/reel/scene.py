"""Picture for the bayes_test reel, rendered here (kit engine "python"; see timeline.py for the story and the clock).
A linear-light frame: a night sky in the video's midnight palette (with its 'lines' texture), a skyline of exactly
1,000 lit windows and its reflection, the 11 amber positives (windows, then glowing figures), the scan band, the
shockwave; then bloom, a filmic shoulder, the text (it flickers on like a window light) and grain.
Every frame is a pure function of t.
   python scene.py peek 0 1.5 3 ... | still <t> <png> | overview [fps] | draft | hd | card
"""
from __future__ import annotations

import math
import subprocess
import sys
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
SERIF, SANS = "C:/Windows/Fonts/BASKVILL.TTF", "C:/Windows/Fonts/tahoma.ttf"   # the video's fonts (identities.json)


def lin(hexs, k=1.0):
    c = np.array([int(hexs[i:i + 2], 16) for i in (1, 3, 5)]) / 255
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4) * k


SKY_TOP, SKY_GLOW = lin("#05070B"), lin("#1A2132")
BUILDING, FRAMEC = lin("#111723"), lin("#0A0D13")
ICE, AMBER, RED, GREY, WHITE = lin("#7FD8FF"), lin("#FFB13B"), lin("#FF5D73"), lin("#6F7889"), np.ones(3)
TXT = {"INK": (236, 232, 225), "DIM": (163, 172, 188), "AMBER": (255, 177, 59), "RED": (255, 93, 115)}


# ---- sprites: master masks drawn big, resampled into place with sub-pixel accuracy ---------------------------------

def _person():
    S, pad = 4, 40
    w, h = T.FIG_W * S, T.FIG_H * S
    im = Image.new("L", (w + 2 * pad, h + 2 * pad), 0)
    d = ImageDraw.Draw(im)
    hr = 0.215 * w
    d.ellipse([pad + w / 2 - hr, pad, pad + w / 2 + hr, pad + 2 * hr], fill=255)
    top = pad + 2 * hr + 0.06 * h
    d.rounded_rectangle([pad + 0.04 * w, top, pad + 0.96 * w, pad + h + 0.25 * w], radius=0.42 * w, fill=255)
    d.rectangle([0, pad + h, w + 2 * pad, h + 2 * pad], fill=0)          # flat feet line
    m = np.asarray(im, np.float32) / 255
    return m, S, pad


PERSON, PS, PPAD = _person()
_yy = np.linspace(0, 1, PERSON.shape[0])[:, None]
SHADE = (1.12 - 0.42 * _yy) * np.ones_like(PERSON)            # lit from above: brighter head and shoulders


def _glow():
    g = np.zeros((161, 161), np.float32)
    g[80, 80] = 1
    g = gaussian_filter(g, 26)
    return g / g.max()


GLOW = _glow()


def _place(buf_shape, master, cx, cy, scale_px, sy_px=None):
    """Resample master (centred on cx, cy; scale_px output px per master px) into a crop of the frame.
    Returns (y0, y1, x0, x1, crop) or None."""
    H, W = buf_shape
    sy_px = scale_px if sy_px is None else sy_px
    mh, mw = master.shape
    hw, hh = mw * scale_px / 2, mh * sy_px / 2
    x0, x1 = max(0, int(math.floor(cx - hw))), min(W, int(math.ceil(cx + hw)))
    y0, y1 = max(0, int(math.floor(cy - hh))), min(H, int(math.ceil(cy + hh)))
    if x1 <= x0 or y1 <= y0:
        return None
    # box-reduce the master by an integer factor first (no aliasing), then a bilinear affine for the sub-pixel rest
    r = max(1, int(1 / max(min(scale_px, sy_px), 1e-6)))
    key = (id(master), r)
    if key not in _RED:
        _RED[key] = Image.fromarray(master.astype(np.float32)).reduce(r) if r > 1 else Image.fromarray(master.astype(np.float32))
    m2 = _RED[key]
    kx, ky = scale_px * mw / m2.width, sy_px * mh / m2.height          # output px per reduced-master px
    data = (1 / kx, 0, (x0 - (cx - hw)) / kx, 0, 1 / ky, (y0 - (cy - hh)) / ky)
    crop = np.asarray(m2.transform((x1 - x0, y1 - y0), Image.AFFINE, data, Image.BILINEAR))
    return y0, y1, x0, x1, np.clip(crop, 0, None)


_RED = {}


def person(img, x, y, s, u, col, alpha=1.0):
    """A figure centred at (x, y) px (1080 scale), scale s (1 = 120x200 px): opaque, lit by its own colour."""
    k = s * u / PS
    for master, mode in ((PERSON, "a"), (SHADE * PERSON, "e")):
        p = _place(img.shape[1:], master, x * u, y * u, k)
        if p is None:
            return
        y0, y1, x0, x1, m = p
        if mode == "a":
            a = np.clip(m, 0, 1) * alpha
            img[:, y0:y1, x0:x1] *= 1 - a[None]
        else:
            img[:, y0:y1, x0:x1] += col[:, None, None] * m[None] * alpha


def glow(img, x, y, rx, ry, u, col):
    p = _place(img.shape[1:], GLOW, x * u, y * u, 2 * rx * u / GLOW.shape[1], 2 * ry * u / GLOW.shape[0])
    if p:
        y0, y1, x0, x1, m = p
        img[:, y0:y1, x0:x1] += col[:, None, None] * m[None]


def rect(img, x, y, w, h, u, col):
    """Anti-aliased emissive rectangle centred at (x, y) px (1080 scale)."""
    H, W = img.shape[1:]
    X0, X1, Y0, Y1 = (x - w / 2) * u, (x + w / 2) * u, (y - h / 2) * u, (y + h / 2) * u
    xs, ys = np.arange(max(0, int(X0)), min(W, int(X1) + 1)), np.arange(max(0, int(Y0)), min(H, int(Y1) + 1))
    if not len(xs) or not len(ys):
        return
    cov_x = np.clip(np.minimum(xs + 1, X1) - np.maximum(xs, X0), 0, 1)
    cov_y = np.clip(np.minimum(ys + 1, Y1) - np.maximum(ys, Y0), 0, 1)
    img[:, ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1] += col[:, None, None] * (cov_y[:, None] * cov_x[None])[None]


# ---- static layers ----------------------------------------------------------------------------------------------

_CACHE = {}


def sky(W, H):
    """Sky (lines texture, stars, a glow behind the city) and the dark ground, linear, screen space."""
    u = W / 1080
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.hypot((xx - T.CX * u) / (820 * u), (yy - 1150 * u) / (720 * u))
    k = np.clip(1 - r, 0, 1) ** 1.6
    img = SKY_TOP[:, None, None] * (1 - k[None]) + SKY_GLOW[:, None, None] * k[None]
    for i in range(16):                                        # the 'lines' texture: faint drifting contours
        y0 = (180 + i * 74) * u + 22 * u * np.sin(xx / (260 * u) + i * 0.9)
        img += lin("#3A4558", 0.05)[:, None, None] * np.exp(-((yy - y0) / (1.1 * u)) ** 2)[None]
    rng = np.random.default_rng(7)
    n = 260
    sx, sy = rng.uniform(0, W, n), rng.uniform(0, 1100 * u, n) ** 1.0
    sb = rng.uniform(0.04, 0.22, n) * np.clip(1 - sy / (1100 * u), 0.15, 1)
    for x, y, b in zip(sx, sy, sb):
        rect(img, x / u, y / u, 2.2, 2.2, u, np.array([0.8, 0.88, 1.0]) * b)
    return img.astype(np.float32)


def city(W, H):
    """The skyline in world px (camera applied per frame): emission (3, H, W) and coverage (H, W). The 11 positive
    windows are drawn empty here (their light is drawn per frame, and the window stays dark once its person leaves).
    Below the ground line: the city's reflection on water."""
    u = W / 1080
    S = 3
    em = Image.new("RGB", (W * S, H * S), 0)
    al = Image.new("L", (W * S, H * S), 0)
    de, da = ImageDraw.Draw(em), ImageDraw.Draw(al)
    to8 = lambda c: tuple(int(round(min(1.0, v) * 255)) for v in c)
    for k, (x0, y0, x1, y1, c, r) in enumerate(T.towers()):
        da.rectangle([x0 * u * S, y0 * u * S, x1 * u * S, y1 * u * S], fill=255)
        de.rectangle([x0 * u * S, y0 * u * S, x1 * u * S, y1 * u * S], fill=to8(BUILDING))
        de.rectangle([x0 * u * S, y0 * u * S, x1 * u * S, (y0 + 2) * u * S], fill=to8(lin("#2A3446")))   # roof edge
        if k == 3:                                                                                     # antenna
            da.rectangle([(x0 + x1) / 2 * u * S - 2 * S * u, (y0 - 70) * u * S, (x0 + x1) / 2 * u * S + 2 * S * u, y0 * u * S], fill=255)
            de.rectangle([(x0 + x1) / 2 * u * S - 2 * S * u, (y0 - 70) * u * S, (x0 + x1) / 2 * u * S + 2 * S * u, y0 * u * S], fill=to8(BUILDING))
    pos = set(T.POS)
    for i in range(len(T.WX)):
        x, y = T.WX[i] * u * S, T.WY[i] * u * S
        hw, hh = T.WW / 2 * u * S, T.WH / 2 * u * S
        col = FRAMEC if i in pos else (ICE * (1 - T.WTINT[i]) + lin("#DDE6F5") * T.WTINT[i]) * (0.36 * T.WB[i])
        de.rectangle([x - hw, y - hh, x + hw, y + hh], fill=to8(col))
    e = np.asarray(em.resize((W, H), Image.BOX), np.float32).transpose(2, 0, 1) / 255
    a = np.asarray(al.resize((W, H), Image.BOX), np.float32) / 255
    g = int(T.GROUND * u)
    n = min(g, H - g)
    refl = e[:, g - n:g][:, ::-1] * 0.16                         # the reflection: flipped, rippled, softened
    ys = np.arange(n)
    shift = (3 * u * np.sin(ys / (2.3 * u) + 0.7) * np.minimum(1, ys / (60 * u))).astype(int)
    for j in range(n):
        refl[:, j] = np.roll(refl[:, j], shift[j], axis=1)
    refl = gaussian_filter(refl, (0, 2.2 * u, 0.6 * u)) * np.exp(-ys / (260 * u))[None, :, None]
    e[:, g:g + n] += refl
    a[g:g + n] = np.maximum(a[g:g + n], 0.0)
    return e, a


def statics(W, H):
    if (W, H) not in _CACHE:
        e, a = city(W, H)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        u = W / 1080
        vig = 1 - 0.45 * np.clip(np.hypot((xx - T.CX * u) / (900 * u), (yy - 940 * u) / (1250 * u)) - 0.45, 0, 1) ** 1.5
        _CACHE[(W, H)] = {"sky": sky(W, H), "e": e, "a": a, "xx": xx, "yy": yy, "vig": vig.astype(np.float32)}
    return _CACHE[(W, H)]


def _affine(ch, W, H, s, dx, dy, u):
    """Camera: screen = C + s (world - C) + d, C = (CX, 960)."""
    cx, cy = T.CX * u, 960 * u
    a = 1 / s
    data = (a, 0, cx - (cx + dx * u) * a, 0, a, cy - (cy + dy * u) * a)
    return np.asarray(Image.fromarray(ch, "F").transform((W, H), Image.AFFINE, data, Image.BILINEAR))


def _blur(img, factor, sigma):
    _, H, W = img.shape
    w, h = max(1, W // factor), max(1, H // factor)
    out = np.empty_like(img)
    for c in range(3):
        small = np.asarray(Image.fromarray(img[c], "F").resize((w, h), Image.BOX))
        small = gaussian_filter(small, sigma, mode="nearest")
        out[c] = np.asarray(Image.fromarray(small.astype(np.float32), "F").resize((W, H), Image.BILINEAR))
    return out


def _srgb(x):
    return np.where(x <= 0.0031308, 12.92 * x, 1.055 * np.power(np.maximum(x, 0.0031308), 1 / 2.4) - 0.055)


# ---- text ---------------------------------------------------------------------------------------------------------

_FONTS = {}


def font(path, size):
    if (path, size) not in _FONTS:
        _FONTS[(path, size)] = ImageFont.truetype(path, size)
    return _FONTS[(path, size)]


def spans(key):
    s = T.TEXT[key][0]
    if key == "only":
        return [("Only ", "INK"), ("1", "RED"), (" is sick.", "INK")]
    if key == "why1":
        return [("10", "AMBER"), (" false alarms", "INK")]
    return [(s, T.TEXT[key][4])]


def text_layer(t, W, H):
    u = W / 1080
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for key, (s, a, b, size, col, y, fam) in T.TEXT.items():
        al = T.text_alpha(key, t)
        if al <= 0:
            continue
        f = font(SERIF if fam == "serif" else SANS, int(round(size * u)))
        L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(L)
        parts = spans(key)
        total = sum(d.textlength(p, font=f) for p, _ in parts)
        x = T.CX * u - total / 2
        for p, c in parts:
            d.text((x, y * u), p, font=f, fill=TXT[c] + (255,), anchor="lm")
            x += d.textlength(p, font=f)
        A = np.asarray(L)[..., 3]
        sh = Image.fromarray(np.clip(A * 0.95, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(9 * u))
        shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        shadow.putalpha(sh)
        L = Image.alpha_composite(shadow, L)
        arr = np.asarray(L).astype(np.float32)
        arr[..., 3] *= al
        layer.alpha_composite(Image.fromarray(arr.astype(np.uint8)))
    return np.asarray(layer).astype(np.float32) / 255


# ---- frame --------------------------------------------------------------------------------------------------------

def frame(t, W, H, seed=None):
    u = W / 1080
    st = statics(W, H)
    s, dx, dy = T.camera(t)
    sx_, sy_ = T.shake(t)
    dx, dy = dx + sx_, dy + sy_
    cam_xy = lambda x, y: (T.CX + s * (x - T.CX) + dx, 960 + s * (y - 960) + dy)

    # city through the camera, over the sky
    e = np.stack([_affine(st["e"][c], W, H, s, dx, dy, u) for c in range(3)])
    a = _affine(st["a"], W, H, s, dx, dy, u)
    bright, blur_px = T.city_look(t)
    img = st["sky"] * (1 - a[None]) + e
    # positives still in their windows
    for k in range(11):
        if t < T.LIFTS[k]:
            x, y = cam_xy(T.WX[T.POS[k]], T.WY[T.POS[k]])
            pulse = 1.0 + 1.6 * math.exp(-max(t, 0) / 0.3) + 2.6 * T.beam_flare(k, t)
            rect(img, x, y, T.WW * s, T.WH * s, u, AMBER * 1.7 * pulse)
            glow(img, x, y, 48 * s, 48 * s, u, AMBER * (0.20 + 0.30 * T.beam_flare(k, t) + 0.25 * math.exp(-max(t, 0) / 0.3)))
    # the scan band
    bx = T.beam(t)
    if bx is not None:
        X = st["xx"] / u
        Y = st["yy"] / u
        vert = np.clip((Y - 380) / 120, 0, 1) * np.clip((T.GROUND + 40 - Y) / 80, 0, 1)
        band = (0.07 * np.exp(-((X - bx) / 70) ** 2) + 0.28 * np.exp(-((X - bx) / 2.5) ** 2)) * vert
        img += (ICE * 0.6 + 0.4)[:, None, None] * band[None]
    if blur_px > 0.05:
        img = _blur(img, 2, blur_px * u / 2)
    img *= bright

    # figures: back row, front row; after the drop the false alarms, then the survivor on top
    figs = [(k, *T.figure(k, t, cam_xy)) for k in range(11) if t >= T.LIFTS[k]]
    figs.sort(key=lambda f: (f[0] == T.SICK and t >= T.T_DROP, f[2]))
    for k, x, y, sc, amb, red, grey, flash, alpha in figs:
        col = AMBER * 1.25 * amb + GREY * 0.8 * grey
        if k == T.SICK:
            col = AMBER * 1.25 * (1 - red) + RED * 1.3 * red
        col = col + WHITE * 2.5 * flash
        gl = (AMBER * 0.16 * amb + RED * 0.36 * red) * (0.6 + 0.4 * min(1, sc))
        if gl.max() > 0.003:
            glow(img, x, y + 0.5 * T.FIG_H * sc, 90 * sc, 22 * sc, u, gl * 1.6)      # light pool at its feet
            glow(img, x, y, 110 * sc, 140 * sc, u, gl * 0.7)
        person(img, x, y, sc, u, col, alpha)
    for r, al in T.ring(t):
        X = st["xx"] - T.SURV[0] * u
        Y = st["yy"] - T.SURV[1] * u
        d = np.hypot(X, Y) / u
        img += (RED * 1.2 + 0.25)[:, None, None] * (al * np.exp(-((d - r) / 7) ** 2))[None]
    if t >= T.T_DROP:                                   # the room takes the survivor's red light
        d = t - T.T_DROP
        k = 0.03 * (1 - 0.5 * T.ease(d / 2)) + 0.12 * math.exp(-d / 0.10)
        img += RED[:, None, None] * k * np.exp(-(((st["xx"] / u - T.SURV[0]) / 700) ** 2 + ((st["yy"] / u - T.SURV[1]) / 900) ** 2))[None]

    # bloom, shoulder, grade
    B = np.maximum(img - 0.55, 0)
    X = img + 0.32 * _blur(B, 4, 2.5 * u) + 0.22 * _blur(B, 8, 7.0 * u)
    kn = 0.72
    X = np.where(X < kn, X, kn + (1 - kn) * (1 - np.exp(-(X - kn) / (1 - kn))))
    X *= st["vig"][None]
    rgb = _srgb(np.clip(X, 0, 1)).transpose(1, 2, 0)
    txt = text_layer(t, W, H)
    rgb = rgb * (1 - txt[..., 3:]) + txt[..., :3] * txt[..., 3:]
    rng = np.random.default_rng(int(round(t * T.FPS)) if seed is None else seed)
    rgb = rgb * 255 + rng.normal(0, 1.6, rgb.shape[:2])[..., None] + rng.uniform(-0.5, 0.5, rgb.shape)
    return np.clip(np.round(rgb), 0, 255).astype(np.uint8)


# ---- outputs (as chaos_pendulum/reel) -------------------------------------------------------------------------------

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
            if k % 120 == 0:
                print(f"  {out.name}: {k}/{len(times)}", flush=True)
    enc.stdin.close()
    enc.wait()
    print(out)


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
        render_video(BUILD / "silent_hd.mp4", 1080, 1920, T.FPS, 12, procs=8)


if __name__ == "__main__":
    main()
