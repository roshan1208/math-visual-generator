"""Textures for the coin_rotation reel (all procedural, our own): a proof-finish coin face (embossed profile, frosted
relief on a mirror field, beaded rim, stars, date), a reeded edge, and a bright marble counter.
Writes three/public/cr_*.png.   python videos/coin_rotation/reel/make_textures.py
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi

OUT = Path(__file__).resolve().parents[3] / "three" / "public"
N = 2048                      # face texture size; coin units u, v in [-1, 1], v up
DEPTH = 0.035                 # relief height (coin radii) for height 1.0


def grid(n=N):
    c = (np.arange(n) + 0.5) / n * 2 - 1
    u, v = np.meshgrid(c, -c)
    return u, v


def to_px(x, y, n=N):
    return ((x + 1) / 2 * n, (1 - y) / 2 * n)


def catmull(pts, k=24):
    p = np.array(pts, float)
    out = []
    for i in range(len(p)):
        p0, p1, p2, p3 = p[i - 1], p[i], p[(i + 1) % len(p)], p[(i + 2) % len(p)]
        for t in np.linspace(0, 1, k, endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(0.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    return np.array(out)


def poly_mask(pts, n=N, scale=1.0, off=(0, 0)):
    im = Image.new("L", (n * 2, n * 2), 0)      # 2x supersampled
    xy = [to_px(x * scale + off[0], y * scale + off[1], n * 2) for x, y in pts]
    ImageDraw.Draw(im).polygon(xy, fill=255)
    return np.asarray(im.resize((n, n), Image.LANCZOS), np.float32) / 255


def line_mask(paths, width, n=N, scale=1.0, off=(0, 0)):
    im = Image.new("L", (n * 2, n * 2), 0)
    d = ImageDraw.Draw(im)
    for pts in paths:
        xy = [to_px(x * scale + off[0], y * scale + off[1], n * 2) for x, y in pts]
        d.line(xy, fill=255, width=int(width * n), joint="curve")
    return np.asarray(im.resize((n, n), Image.LANCZOS), np.float32) / 255


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# A classical laureate profile facing right (hand-drawn control points, coin units before scaling)
HEAD = [(-0.24, -0.56), (0.13, -0.56), (0.15, -0.42), (0.17, -0.30), (0.25, -0.23), (0.31, -0.18), (0.32, -0.12),
        (0.305, -0.085), (0.285, -0.065), (0.315, -0.035), (0.305, 0.005), (0.385, 0.055), (0.335, 0.145),
        (0.315, 0.215), (0.305, 0.31), (0.265, 0.42), (0.17, 0.52), (0.03, 0.575), (-0.15, 0.53), (-0.28, 0.42),
        (-0.345, 0.25), (-0.335, 0.11), (-0.39, 0.03), (-0.37, -0.1), (-0.27, -0.165), (-0.225, -0.31)]
S_HEAD, OFF_HEAD = 1.06, (-0.02, -0.03)


def face(mark: bool):
    u, v = grid()
    r = np.hypot(u, v)
    F = 0.30 + 0.05 * r * r                                   # mirror field, slightly dished
    h = F.copy()
    frost = np.zeros_like(h)

    # raised rim with an outer bevel
    rim = 0.30 + 0.62 * smoothstep(0.893, 0.918, r) - 0.30 * smoothstep(0.972, 1.0, r)
    h = np.maximum(h, rim)

    # bead ring
    beads = np.zeros_like(h)
    for a in np.linspace(0, 2 * np.pi, 110, endpoint=False):
        cx, cy = 0.862 * np.cos(a), 0.862 * np.sin(a)
        d = np.hypot(u - cx, v - cy) / 0.0125
        beads = np.maximum(beads, np.sqrt(np.clip(1 - d * d, 0, 1)))
    h = np.maximum(h, F + 0.34 * beads)
    frost = np.maximum(frost, (beads > 0.05).astype(np.float32))

    # portrait: dome from the distance to the silhouette's edge
    outline = catmull(HEAD)
    m = poly_mask(outline, scale=S_HEAD, off=OFF_HEAD)
    d = ndi.distance_transform_edt(m > 0.5) / N * 2
    body = ndi.gaussian_filter(0.60 * np.sqrt(np.clip(d / 0.22, 0, 1)) + 0.25 * smoothstep(0.1, 0.3, d), 12.0)
    dome = (ndi.gaussian_filter(0.33 * smoothstep(0.0, 0.03, d), 1.5) + body) * m
    # engraved details (grooves) on the relief
    eye = [[(0.215, 0.175), (0.255, 0.19), (0.285, 0.175)]]
    brow = [[(0.19, 0.235), (0.25, 0.245), (0.30, 0.225)]]
    ear = [catmull([(-0.06, 0.13), (0.0, 0.15), (0.03, 0.08), (0.0, -0.01), (-0.05, 0.0), (-0.08, 0.06)], 10).tolist()]
    mouth = [[(0.255, -0.06), (0.30, -0.055)]]
    jaw = []
    hair = []                                                  # strands sweeping back from the brow around the ear
    for i in range(8):
        rr = 0.17 + 0.045 * i
        a0, a1 = np.radians(25 + 6 * i), np.radians(200 - 4 * i)
        aa = np.linspace(a0, a1, 40)
        hair.append([(-0.03 + rr * np.cos(a), 0.12 + rr * 0.92 * np.sin(a) + 0.012 * np.sin(9 * a + i)) for a in aa])
    grooves = line_mask(eye + brow + ear + mouth, 0.010, scale=S_HEAD, off=OFF_HEAD)
    hm = poly_mask(catmull([(0.30, 0.30), (0.25, 0.42), (0.16, 0.52), (0.03, 0.575), (-0.15, 0.53), (-0.28, 0.42), (-0.345, 0.25),
                            (-0.335, 0.11), (-0.39, 0.03), (-0.37, -0.1), (-0.2, -0.08), (-0.10, -0.02), (0.06, 0.24), (0.2, 0.30)]),
                   scale=S_HEAD, off=OFF_HEAD)
    hm = ndi.gaussian_filter(hm, 3)
    grooves = np.maximum(grooves, 0.75 * line_mask(hair, 0.007, scale=S_HEAD, off=OFF_HEAD) * hm)
    # laurel: raised leaves along the band over the crown
    leaves = np.zeros_like(h)
    band = catmull([(0.22, 0.47), (0.05, 0.52), (-0.13, 0.48), (-0.27, 0.36), (-0.33, 0.20), (-0.34, 0.06)], 1)
    for i in range(len(band) - 1):
        (x0, y0), (x1, y1) = band[i], band[i + 1]
        for t in (0.25, 0.75):
            cx, cy = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            cx, cy = cx * S_HEAD + OFF_HEAD[0], cy * S_HEAD + OFF_HEAD[1]
            ang = np.arctan2(y1 - y0, x1 - x0) + (0.6 if t < 0.5 else -0.6)
            du, dv = u - cx, v - cy
            a = (du * np.cos(ang) + dv * np.sin(ang)) / 0.055
            b = (-du * np.sin(ang) + dv * np.cos(ang)) / 0.022
            leaves = np.maximum(leaves, np.sqrt(np.clip(1 - a * a - b * b, 0, 1)))
    relief = dome - 0.12 * ndi.gaussian_filter(grooves, 1.0) * m + 0.10 * leaves * m
    h = np.maximum(h, F + relief * (m > 0.02))
    h = np.where(m > 0.02, F * (1 - m) + (F + relief) * m, h)
    frost = np.maximum(frost, smoothstep(0.1, 0.6, m))

    # stars along the lower arcs and the date
    def stars(n, a0, a1, rr, size):
        out = []
        for a in np.linspace(a0, a1, n):
            cx, cy = rr * np.cos(a), rr * np.sin(a)
            out.append([(cx + size * (1 if k % 2 == 0 else 0.42) * np.cos(np.pi / 2 + k * np.pi / 5),
                         cy + size * (1 if k % 2 == 0 else 0.42) * np.sin(np.pi / 2 + k * np.pi / 5)) for k in range(10)])
        return out
    st = np.zeros_like(h)
    for pts in stars(6, np.radians(200), np.radians(245), 0.76, 0.045) + stars(6, np.radians(295), np.radians(340), 0.76, 0.045):
        st = np.maximum(st, poly_mask(pts))
    im = Image.new("L", (N, N), 0)
    font = ImageFont.truetype("C:/Windows/Fonts/pala.ttf", int(0.13 * N / 2))
    ImageDraw.Draw(im).text(to_px(0.0, -0.72), "2026", font=font, fill=255, anchor="mm")
    date = np.asarray(im, np.float32) / 255
    sd = ndi.gaussian_filter(np.maximum(st, date), 1.0)
    h = np.maximum(h, F + 0.22 * sd)
    frost = np.maximum(frost, smoothstep(0.1, 0.5, sd))

    # enamel marker: a rose arrow at 12 o'clock (only on the rolling coin)
    enamel = np.zeros_like(h)
    if mark:
        tri = [(0.0, 0.825), (-0.075, 0.70), (-0.028, 0.70), (-0.028, 0.645), (0.028, 0.645), (0.028, 0.70), (0.075, 0.70)]
        enamel = poly_mask(tri)
        h = np.where(enamel > 0.01, F + 0.10 * enamel + (1 - enamel) * (h - F), h)

    h = ndi.gaussian_filter(h, 0.8)
    # normal map (OpenGL convention, +y up in the image)
    gy, gx = np.gradient(h * DEPTH, 2 / N)
    gy = -gy                                                  # image rows run down, v runs up
    n = np.dstack([-gx, -gy, np.ones_like(h)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    nrm = ((n * 0.5 + 0.5) * 255).round().astype(np.uint8)

    frost = ndi.gaussian_filter(frost, 1.0) * (r < 0.9)
    rough = 0.07 + 0.40 * frost + 0.30 * enamel
    metal = 1.0 - enamel
    cavity = np.clip(1 - 6 * np.clip(ndi.gaussian_filter(h, 6) - h, 0, 1), 0.55, 1)   # AO in the grooves
    orm = np.dstack([cavity, rough, metal])
    orm = (np.clip(orm, 0, 1) * 255).round().astype(np.uint8)

    gold = np.array([245, 203, 112], np.float32)              # proof gold (sRGB)
    tone = 1 - 0.07 * frost                                   # frosted relief reads slightly paler/warmer
    col = gold[None, None] * tone[..., None]
    rose = np.array([214, 48, 66], np.float32)
    col = col * (1 - enamel[..., None]) + rose * enamel[..., None]
    col = np.clip(col, 0, 255).astype(np.uint8)
    return nrm, orm, col


def edge():
    w, hgt = 2048, 64
    x = (np.arange(w) + 0.5) / w
    ph = (x * 180) % 1
    slope = np.cos(2 * np.pi * ph) * 0.8
    n = np.dstack([np.broadcast_to(slope, (hgt, w)), np.zeros((hgt, w)), np.ones((hgt, w))])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return ((n * 0.5 + 0.5) * 255).round().astype(np.uint8)


def fbm(n, octaves, seed, base=4):
    rng = np.random.default_rng(seed)
    out = np.zeros((n, n), np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        g = base * 2 ** o
        z = rng.standard_normal((g + 1, g + 1)).astype(np.float32)
        z[-1, :], z[:, -1] = z[0, :], z[:, 0]                  # tileable
        out += amp * ndi.zoom(z, n / g, order=3)[:n, :n]
        tot += amp
        amp *= 0.55
    return out / tot


def marble(n=2048):
    c = np.arange(n) / n
    x, y = np.meshgrid(c, c)
    warp = fbm(n, 5, 3, base=2)
    warp2 = fbm(n, 4, 11, base=3)
    s = np.sin((x * 1.0 + y * 2.0) * np.pi * 2 + 4.0 * warp + 1.2 * warp2)
    a = np.clip(1 - np.abs(s), 0, 1)
    vein = (0.55 * ndi.gaussian_filter(a ** 5, 9.0) + 0.75 * ndi.gaussian_filter(a ** 30, 1.2)) * (0.5 + fbm(n, 3, 8, base=2)).clip(0.2, 1)
    fine = np.clip(1 - np.abs(np.sin((x * 2.0 - y * 1.0) * np.pi * 2 + 5 * fbm(n, 5, 21, base=2))), 0, 1) ** 60
    cloud = fbm(n, 5, 5, base=2)
    base = np.array([243, 241, 235], np.float32)
    veinc = np.array([150, 170, 160], np.float32)
    dark = np.array([104, 126, 116], np.float32)
    col = base[None, None] * (1 + 0.04 * cloud[..., None])
    col = col * (1 - 0.32 * vein[..., None]) + veinc * 0.32 * vein[..., None]
    col = col * (1 - 0.3 * fine[..., None]) + dark * 0.3 * fine[..., None]
    return np.clip(col, 0, 255).astype(np.uint8)


if __name__ == "__main__":
    for mark, tag in ((True, "b"), (False, "a")):
        nrm, orm, col = face(mark)
        Image.fromarray(nrm).save(OUT / f"cr_face_{tag}_n.png")
        Image.fromarray(orm).save(OUT / f"cr_face_{tag}_orm.png")
        Image.fromarray(col).save(OUT / f"cr_face_{tag}_c.png")
    Image.fromarray(edge()).save(OUT / "cr_edge_n.png")
    Image.fromarray(marble()).save(OUT / "cr_marble.jpg".replace(".jpg", ".png"))
    print("wrote", sorted(p.name for p in OUT.glob("cr_*")))
