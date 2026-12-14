"""Picture for the chaos_pendulum reel, rendered here (kit engine "python"): a float light buffer where every rod,
trail and bob of the 1,000 pendulums adds light, then bloom and a tone map. 1,000 rainbow hues that coincide add up to
white, so the crowd reads as ONE white pendulum until it splits. The pendulums hang on one axle, each in its own
plane (DZ deep in all), seen through a long lens: from the front they overlap (the thin rainbow fringe is that
depth seen in perspective); the bullet-time orbit shows the stack.
   python scene.py peek 0 15 26 ... | still <t> <png> | overview [fps] | draft | hd | card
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
import sim  # noqa: E402
import timeline as T  # noqa: E402

FF = imageio_ffmpeg.get_ffmpeg_exe()
BUILD = HERE / "build"
N = sim.N
DZ = 1.2                 # axle length the 1,000 planes are spread over (arm lengths)
D0 = 60.0                # camera distance (arm lengths): a long lens
LPX, CX, CY = 230, 500, 820   # arm length in px and the pivot's place, at 1080 wide (right rail kept clear)
TAU_S = 0.7              # trail length behind each tip, in simulated seconds
TAU_V = 0.14             # afterglow of a path the rewind has just retraced, in video seconds
A_ROD, A_TRAIL, A_DOT = 0.16, 0.30, 1.4
EXPOSURE, KB, K1, K2 = 1.0, 2.0, 0.20, 0.07     # light bloom; a flash on the drop (frame())
INK, CYAN, DIM = (232, 236, 244), (79, 209, 255), (127, 139, 163)
FONT_B, FONT_R = "C:/Windows/Fonts/Candarab.ttf", "C:/Windows/Fonts/Candara.ttf"
FONT_SYM = "C:/Windows/Fonts/segoeuib.ttf"      # Candara has no arrow glyph


def palette():
    """Rainbow by index (red -> violet), linear light, scaled so the 1,000 add up to neutral white."""
    h = np.linspace(0.0, 0.80, N)
    i = np.floor(h * 6).astype(int) % 6
    f = h * 6 - np.floor(h * 6)
    q, t_ = 1 - f, f
    one, zero = np.ones(N), np.zeros(N)
    r = np.choose(i, [one, q, zero, zero, t_, one])
    g = np.choose(i, [t_, one, one, q, zero, zero])
    b = np.choose(i, [zero, zero, t_, one, one, q])
    lin = np.stack([r, g, b], 1) ** 2.2
    return lin / lin.mean(0)


PAL = palette()
ZK = (np.arange(N) / (N - 1) - 0.5) * DZ


# ---- camera ---------------------------------------------------------------------------------------------------

class Cam:
    def __init__(self, t, W):
        az, el, dist = T.camera(t)
        az, el = math.radians(az), math.radians(el)
        u = W / 1080
        self.D = D0 * dist
        self.C = np.array([math.sin(az) * math.cos(el), math.sin(el), math.cos(az) * math.cos(el)]) * self.D
        fwd = -self.C / self.D
        right = np.cross(fwd, [0, 1, 0])
        right /= np.linalg.norm(right)
        self.R, self.U, self.F = right, np.cross(right, fwd), fwd
        self.f = LPX * u * D0
        self.cx, self.cy = CX * u, CY * u

    def project(self, x, y, z):
        vx, vy, vz = x - self.C[0], y - self.C[1], z - self.C[2]
        xc = vx * self.R[0] + vy * self.R[1] + vz * self.R[2]
        yc = vx * self.U[0] + vy * self.U[1] + vz * self.U[2]
        zc = vx * self.F[0] + vy * self.F[1] + vz * self.F[2]
        return self.cx + self.f * xc / zc, self.cy - self.f * yc / zc


# ---- light buffer ---------------------------------------------------------------------------------------------

class Light:
    def __init__(self, W, H):
        self.W, self.H = W, H
        self.idx, self.w, self.col = [], [], []

    def points(self, x, y, w, col_idx):
        m = (x >= 0) & (x < self.W - 1) & (y >= 0) & (y < self.H - 1) & (w > 0)
        self.idx.append((x[m], y[m]))
        self.w.append(w[m])
        self.col.append(col_idx[m])

    def segments(self, x0, y0, x1, y1, w, col_idx, step=0.8):
        """Anti-aliased lines: points every <= step px, weight = w per px of length."""
        L = np.hypot(x1 - x0, y1 - y0)
        keep = (np.maximum(x0, x1) >= 0) & (np.minimum(x0, x1) < self.W) & (np.maximum(y0, y1) >= 0) & (np.minimum(y0, y1) < self.H)
        keep &= L < 4 * self.H
        x0, y0, x1, y1, w, col_idx, L = x0[keep], y0[keep], x1[keep], y1[keep], w[keep], col_idx[keep], L[keep]
        n = np.maximum(1, np.ceil(L / step)).astype(np.int64)
        sid = np.repeat(np.arange(len(n)), n)
        k = np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n)
        f = (k + 0.5) / n[sid]
        self.points(x0[sid] + f * (x1 - x0)[sid], y0[sid] + f * (y1 - y0)[sid], (w * L / n)[sid], col_idx[sid])

    def dots(self, x, y, w, col_idx, r=1.0):
        for dx, dy, k in ((0, 0, 0.4), (r, 0, 0.15), (-r, 0, 0.15), (0, r, 0.15), (0, -r, 0.15)):
            self.points(x + dx, y + dy, w * k, col_idx)

    def resolve(self, pal_ext):
        W, H = self.W, self.H
        x = np.concatenate([p[0] for p in self.idx])
        y = np.concatenate([p[1] for p in self.idx])
        w = np.concatenate(self.w)
        ci = np.concatenate(self.col)
        x0, y0 = x.astype(np.int64), y.astype(np.int64)
        fx, fy = x - x0, y - y0
        base = y0 * W + x0
        I = np.concatenate([base, base + 1, base + W, base + W + 1])
        ww = np.concatenate([w * (1 - fx) * (1 - fy), w * fx * (1 - fy), w * (1 - fx) * fy, w * fx * fy])
        cc = np.tile(ci, 4)
        out = np.empty((3, H, W), np.float32)
        for c in range(3):
            out[c] = np.bincount(I, weights=ww * pal_ext[cc, c], minlength=H * W).reshape(H, W)
        return out


AXLE = N          # extra palette rows: axle steel, white
WHITE = N + 1
PAL_EXT = np.vstack([PAL, [[0.55, 0.62, 0.75], [1.0, 1.0, 1.0]]])


def _blur(img, factor, sigma):
    """Gaussian blur at 1/factor resolution (box down, bilinear up): cheap wide bloom."""
    _, H, W = img.shape
    w, h = max(1, W // factor), max(1, H // factor)
    out = np.empty_like(img)
    for c in range(3):
        small = np.asarray(Image.fromarray(img[c], "F").resize((w, h), Image.BOX))
        small = gaussian_filter(small, sigma, mode="constant")
        out[c] = np.asarray(Image.fromarray(small.astype(np.float32), "F").resize((W, H), Image.BILINEAR))
    return out


def _bg(W, H):
    u = W / 1080
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.hypot((xx - CX * u) / (900 * u), (yy - CY * u) / (1100 * u))
    k = np.clip(1 - r, 0, 1) ** 1.8
    inner = np.array([20, 32, 58], np.float32) / 255 * 0.32
    return inner[:, None, None] * k[None]


_BG = {}


def _srgb(x):
    return np.where(x <= 0.0031308, 12.92 * x, 1.055 * np.power(np.maximum(x, 0.0031308), 1 / 2.4) - 0.055)


# ---- the scene ------------------------------------------------------------------------------------------------

def _pend_world(a1, a2):
    jx, jy, tx, ty = sim.tips(a1, a2)
    return -jx, jy, -tx, ty          # mirrored: the release pose points left, away from the like/comment rail


def draw_pendulums(Lb, cam, t, u):
    s = T.s_of(t)
    v = T.speed(t)
    # motion blur: 108-degree shutter (crisp at the fast opening), sub-samples by how far the fastest tip moves in it
    ds = v * 0.3 / T.FPS
    a1, a2 = sim.angles(s)
    jx, jy, tx, ty = _pend_world(a1, a2)
    a1b, a2b = sim.angles(s - ds)
    _, _, txb, tyb = _pend_world(a1b, a2b)
    move = float(np.max(np.hypot(tx - txb, ty - tyb))) * LPX * u
    S = int(np.clip(math.ceil(move / (2.0 * u)), 1, 14))
    ci = np.arange(N)
    zero = np.zeros(N)
    for j in range(S):
        sj = s - ds * (j / S if S > 1 else 0.0)
        b1, b2 = sim.angles(sj)
        ajx, ajy, atx, aty = _pend_world(b1, b2)
        px, py = cam.project(zero, zero, ZK)
        qx, qy = cam.project(ajx, ajy, ZK)
        rx, ry = cam.project(atx, aty, ZK)
        w = np.full(N, A_ROD / S)
        Lb.segments(px, py, qx, qy, w, ci, step=0.8 * u + 0.2)
        Lb.segments(qx, qy, rx, ry, w, ci, step=0.8 * u + 0.2)
        Lb.dots(qx, qy, np.full(N, A_DOT * 0.6 / S), ci, r=1.0 * u)
        Lb.dots(rx, ry, np.full(N, A_DOT / S), ci, r=1.2 * u)
    # axle and pivot
    ax0, ay0 = cam.project(np.array([0.0]), np.array([0.0]), np.array([-DZ / 2 - 0.06]))
    ax1, ay1 = cam.project(np.array([0.0]), np.array([0.0]), np.array([DZ / 2 + 0.06]))
    Lb.segments(ax0, ay0, ax1, ay1, np.array([0.9]), np.array([AXLE]), step=0.6)
    for xx, yy in ((ax0, ay0), (ax1, ay1)):
        Lb.dots(xx, yy, np.array([3.0]), np.array([AXLE]), r=1.5 * u)
    draw_trails(Lb, cam, t, s, u)


def _trail_world(i0, i1):
    """Tip positions for stored samples i0..i1 (inclusive), shape (n, N)."""
    d = sim.load()
    i0, i1 = max(i0, 0), min(i1, len(d["ref"]) - 1)
    if i1 < i0:
        return None, None, None
    ref = d["ref"][i0:i1 + 1]
    dev = d["dev"][i0:i1 + 1]
    a1 = ref[:, 0, None] + dev[:, 0]
    a2 = ref[:, 1, None] + dev[:, 1]
    _, _, tx, ty = _pend_world(a1, a2)
    return tx, ty, np.arange(i0, i1 + 1) / sim.HZ


def _poly(Lb, cam, tx, ty, inten, u):
    """Draw each pendulum's tip path through consecutive rows of tx/ty; inten has one value per row."""
    n = tx.shape[0]
    if n < 2:
        return
    z = np.broadcast_to(ZK, tx.shape)
    X, Y = cam.project(tx, ty, z)
    w = 0.5 * (inten[1:] + inten[:-1])
    keep = w > 0.004
    if not keep.any():
        return
    X0, Y0, X1, Y1 = X[:-1][keep], Y[:-1][keep], X[1:][keep], Y[1:][keep]
    W = np.repeat(w[keep, None], N, 1) * A_TRAIL
    C = np.broadcast_to(np.arange(N), X0.shape)
    Lb.segments(X0.ravel(), Y0.ravel(), X1.ravel(), Y1.ravel(), W.ravel(), C.ravel(), step=0.8 * u + 0.2)


def draw_trails(Lb, cam, t, s, u):
    hz = sim.HZ
    # behind each tip: the last TAU_S simulated seconds, fading with age; the newest point is the exact present
    i1 = int(math.floor(s * hz))
    i0 = int(math.floor((s - TAU_S) * hz))
    tx, ty, us = _trail_world(i0, i1)
    if tx is not None:
        a1, a2 = sim.angles(s)
        _, _, cx, cy = _pend_world(a1, a2)
        tx, ty, us = np.vstack([tx, cx]), np.vstack([ty, cy]), np.append(us, s)
        age = np.clip((s - us) / TAU_S, 0, 1)
        _poly(Lb, cam, tx, ty, (1 - age) ** 1.6, u)
    # ahead of each tip (only right after the rewind passed there): the afterglow of the retraced path
    tt = t % T.DUR
    if tt >= T.T_TURN:
        lo_age_t = tt
    elif tt < TAU_V:
        lo_age_t = tt + T.DUR
    else:
        return
    u_max = T.s_of(max(T.T_TURN, lo_age_t - TAU_V)) if lo_age_t - TAU_V < T.DUR else 0.0
    j0, j1 = int(math.ceil(s * hz)), int(math.floor(u_max * hz))
    tx, ty, us = _trail_world(j0, j1)
    if tx is None:
        return
    a1, a2 = sim.angles(s)
    _, _, cx, cy = _pend_world(a1, a2)
    tx, ty, us = np.vstack([cx, tx]), np.vstack([cy, ty]), np.insert(us, 0, s)
    age = (lo_age_t - T.t_rewound(us)) / TAU_V
    _poly(Lb, cam, tx, ty, np.where(age < 1, (1 - np.clip(age, 0, 1)) ** 1.6, 0.0), u)


# ---- text -----------------------------------------------------------------------------------------------------

_FONTS = {}


def font(path, size):
    k = (path, size)
    if k not in _FONTS:
        _FONTS[k] = ImageFont.truetype(path, size)
    return _FONTS[k]


def _spaced(draw, cx, y, text, f, fill, spacing):
    fs = [font(FONT_SYM, f.size) if ch == "\u2192" else f for ch in text]
    widths = [draw.textlength(ch, font=g) for ch, g in zip(text, fs)]
    total = sum(widths) + spacing * (len(text) - 1)
    x = cx - total / 2
    for ch, w, g in zip(text, widths, fs):
        draw.text((x, y - (0.12 * f.size if g is not f else 0)), ch, font=g, fill=fill)
        x += w + spacing


def _win(t, a, b, fin=0.35, fout=0.3):
    t = t % T.DUR
    if a > b:                         # a window that spans the seam: in from a, out at b of the next loop
        return float(np.clip((t - a) / fin, 0, 1)) if t >= a else float(np.clip((b - t) / fout, 0, 1))
    return float(np.clip((t - a) / fin, 0, 1) * np.clip((b - t) / fout, 0, 1))


def fmt_deg(x):
    """Two significant figures, no trailing zeros: 0.000000001, 0.0000000064, 0.00033, 0.014."""
    e = math.floor(math.log10(x))
    s = f"{x:.{max(0, 1 - e)}f}".rstrip("0").rstrip(".")
    return s + "\u00b0"


def text_layer(t, W, H):
    u = W / 1080
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    tx = 490 * u

    def put(alpha, fn):
        if alpha <= 0:
            return
        L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        fn(ImageDraw.Draw(L))
        a = np.asarray(L)[..., 3].astype(np.float32)
        sh = Image.fromarray((np.clip(a * 0.9, 0, 255)).astype(np.uint8)).filter(ImageFilter.GaussianBlur(10 * u))
        shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        shadow.putalpha(sh)
        L = Image.alpha_composite(shadow, L)
        arr = np.asarray(L).astype(np.float32)
        arr[..., 3] *= alpha
        layer.alpha_composite(Image.fromarray(arr.astype(np.uint8)))

    put(_win(t, *T.TEXT["hook"], fin=0.6), lambda dr: (
        _spaced(dr, tx, 236 * u, "THERE ARE 1,000", font(FONT_B, int(76 * u)), INK + (255,), 5 * u),
        _spaced(dr, tx, 322 * u, "PENDULUMS HERE", font(FONT_B, int(76 * u)), CYAN + (255,), 5 * u)))
    a = _win(t, *T.TEXT["hud"])
    if a > 0:
        gap = sim.spread_deg(T.s_of(t)) / (N - 1)

        def hud(dr):
            _spaced(dr, tx, 1318 * u, "WAIT FOR IT\u2026", font(FONT_B, int(52 * u)), INK + (255,), 5 * u)
            _spaced(dr, tx, 1386 * u, fmt_deg(gap) + " APART", font(FONT_B, int(60 * u)), CYAN + (255,), 3 * u)
        put(a, hud)
    put(_win(t, *T.TEXT["q"]), lambda dr: (
        _spaced(dr, tx, 1290 * u, "WHY CAN'T ANYONE", font(FONT_B, int(66 * u)), INK + (255,), 3 * u),
        _spaced(dr, tx, 1364 * u, "FORECAST THIS?", font(FONT_B, int(66 * u)), INK + (255,), 3 * u)))
    put(_win(t, *T.TEXT["cta"]), lambda dr: _spaced(dr, tx, 1458 * u, "\u2192 FULL VIDEO", font(FONT_B, int(42 * u)), CYAN + (255,), 6 * u))
    return np.asarray(layer).astype(np.float32) / 255


def frame(t, W, H, seed=None):
    u = W / 1080
    cam = Cam(t, W)
    Lb = Light(W, H)
    draw_pendulums(Lb, cam, t, u)
    E = Lb.resolve(PAL_EXT) * EXPOSURE
    B = E / (1 + E / KB)
    dt = (t % T.DUR) - T.T_DROP
    flash = 1 + 2.5 * math.exp(-dt / 0.35) if dt >= 0 else 1.0
    X = E + flash * (K1 * _blur(B, 4, 2.2 * u) + K2 * _blur(B, 8, 5.0 * u))
    lin = 1 - np.exp(-X)
    if (W, H) not in _BG:
        _BG[(W, H)] = _bg(W, H)
    lin = 1 - (1 - lin) * (1 - _BG[(W, H)])
    rgb = _srgb(lin).transpose(1, 2, 0)
    txt = text_layer(t, W, H)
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


def render_video(out, W, H, fps, crf, procs=14):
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


CARD = [(0, 0, 0), (255, 255, 255), (79, 209, 255), (255, 107, 139), (20, 32, 58), (232, 236, 244), (200, 30, 30), (30, 200, 60)]


def card(out=None):
    """Flat colour cards through this encoder and the kit's TV-range step, decoded as BT.709 (and, for contrast,
    BT.601): max error per channel."""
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
        if not rest:
            sys.exit("peek needs times: peek 0 15 26 ...")
        out = BUILD / "peek"
        out.mkdir(exist_ok=True)
        for f in out.glob("*.png"):
            f.unlink()
        for s in rest:
            Image.fromarray(frame(float(s), 540, 960)).save(out / f"{float(s):05.2f}.png")
    elif mode == "still":          # one HD frame: still <t> <out.png>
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
