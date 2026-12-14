"""Assets for slice_einstein (writes into three/public/ and three/src/shots/data/).

- The hidden picture: Ferdinand Schmutzer's 1921 portrait of Einstein (public domain; Commons restoration by Adam
  Cuerden), cropped square on the head. Its 128x128 finest cells hold the exact linear-light mean of the photo's
  pixels under them (12x12 source pixels each). Every cut line lies on this grid, so any block's true linear-light
  average is the mean of its cells: the shot computes block colours from these values (summed-area table) only.
- se_photo.jpg: the same crop, sharp, for the reveal.
- se_bg.png: a 1080x1920 dark starry stage (screen_yellow's palette and star recipe).
   python prep_assets.py
"""
import base64
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

HERE = Path(__file__).parent
THREE = next(p / "three" for p in HERE.resolve().parents if (p / "three" / "src").is_dir())   # any folder depth
SRC = HERE / "assets/src/einstein_schmutzer_1921_restoration.png"
N = 128
CROP = (975, 330, 1024)      # x0, y0, side (side = 8 * 128): head and collar


def to_lin(c):
    c = c / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def to_srgb(l):
    l = np.clip(l, 0, 1)
    return 255 * np.where(l <= 0.0031308, l * 12.92, 1.055 * l ** (1 / 2.4) - 0.055)


def cells():
    x0, y0, s = CROP
    img = np.asarray(Image.open(SRC).convert("RGB"), dtype=np.float64)[y0:y0 + s, x0:x0 + s]
    k = s // N
    lin = to_lin(img).reshape(N, k, N, k, 3).mean((1, 3))     # rows top->bottom, cols left->right
    return img, lin


def stars(w, h):
    rng = np.random.default_rng(7)
    yy, xx = np.mgrid[0:h, 0:w]
    cx, cy = 0.5, 0.42
    r = np.sqrt(((xx - w * cx) / w) ** 2 + ((yy - h * cy) / h) ** 2 * 0.8)
    inner, outer = np.array([30, 38, 46]), np.array([7, 9, 11])
    t = np.clip(r / 0.95, 0, 1)[..., None] ** 1.3
    img = inner * (1 - t) + outer * t + rng.normal(0, 2.0, (h, w, 1))
    k = min(w, h) / 1080
    for tint, seed, sig in (([34, 52, 110], 3, 9), ([80, 36, 92], 5, 6)):
        r2 = np.random.default_rng(seed)
        cl = gaussian_filter(r2.normal(0, 1, (-(-h // 16), -(-w // 16))), sigma=sig)
        cl = np.kron(np.clip(cl / cl.std() - 0.4, 0, None), np.ones((16, 16)))[:h, :w]
        cl = gaussian_filter(cl, 6 * k)
        img = img + (0.28 * cl / max(cl.max(), 1e-6))[..., None] * np.array(tint)
    sr = np.random.default_rng(21)
    n = int(1700 * w * h / (1920 * 1080))
    sx, sy = sr.uniform(0, w, n), sr.uniform(0, h, n)
    mag = sr.pareto(2.2, n) * 0.18 + 0.08
    col = np.array([[255, 236, 214], [214, 228, 255], [255, 255, 255]])[sr.integers(0, 3, n)]
    star = np.zeros((h, w, 3))
    for x, y, m, c in zip(sx, sy, np.minimum(mag, 1.6), col):
        rad = max(0.6, (0.7 + 1.4 * m) * k)
        x0, x1, y0, y1 = int(max(0, x - 3 * rad)), int(min(w, x + 3 * rad + 1)), int(max(0, y - 3 * rad)), int(min(h, y + 3 * rad + 1))
        gy, gx = np.mgrid[y0:y1, x0:x1]
        star[y0:y1, x0:x1] += np.exp(-((gx - x) ** 2 + (gy - y) ** 2) / (2 * (rad * 0.55) ** 2))[..., None] * c * min(m, 1.0) * 0.8
    return np.clip(img + star, 0, 255).astype(np.uint8)


def mosaic(lin, side):
    m = lin.reshape(side, N // side, side, N // side, 3).mean((1, 3))
    return Image.fromarray(to_srgb(m).astype(np.uint8)).resize((256, 256), Image.NEAREST)


def main():
    img, lin = cells()
    q = np.round(np.clip(lin, 0, 1) * 65535).astype("<u2")
    data = {"n": N, "crop": CROP, "source": SRC.name, "encoding": "uint16 little-endian, linear light, row-major [row][col][rgb], /65535",
            "lin": base64.b64encode(q.tobytes()).decode()}
    (THREE / "src/shots/data/slice_einstein_cells.json").write_text(json.dumps(data))
    Image.fromarray(img.astype(np.uint8)).save(THREE / "public/se_photo.jpg", quality=95)
    Image.fromarray(stars(1080, 1920)).save(THREE / "public/se_bg.png")
    build = HERE / "build"
    build.mkdir(exist_ok=True)
    sheet = Image.new("RGB", (256 * 5, 256))
    for i, s in enumerate((4, 8, 16, 32, 128)):
        sheet.paste(mosaic(lin, s), (256 * i, 0))
    sheet.save(build / "mosaics.png")
    print("cells", lin.shape, "mean sRGB", to_srgb(lin.mean((0, 1))).round(1))


if __name__ == "__main__":
    main()
