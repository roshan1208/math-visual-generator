"""Builds screen_yellow's picture data from the public-domain sources in assets/src/.

Block colours are averaged in LINEAR light (sRGB decoded, averaged, re-encoded): that is what an eye or a camera
pixel collects. Outputs:
  three/src/shots/data/screen_yellow_mona.json   block colours per level for the 3D slab (sides 1..64)
  three/public/sy_mona.jpg, sy_sunflowers.jpg     textures for the 3D shots
  assets/*.png                                    Manim images (blocks, blurs, edges, Lincoln, stranger)
Run from the repo's Math_visual_generator folder:  python videos/screen_yellow/prep_assets.py [--preview]
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

HERE = Path(__file__).parent
SRC, OUT = HERE / "assets" / "src", HERE / "assets"
THREE = HERE.parent.parent / "three"

# Square crop of the Mona Lisa (source 1280x1908): head and shoulders, face a little above centre.
MONA_CROP = (150, 150, 980)        # x0, y0, side
LINCOLN_CROP = (190, 80, 900)      # Gardner 1863 portrait (1280x1649)
STRANGER_CROP = (250, 360, 780)    # Petrus Christus, Portrait of a Young Woman (1280x1669)


def lin(a):
    a = a / 255.0
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)


def srgb(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - 0.055) * 255.0


def crop(name, box, size=1024):
    x0, y0, s = box
    im = Image.open(SRC / name).convert("RGB").crop((x0, y0, x0 + s, y0 + s))
    return im.resize((size, size), Image.LANCZOS)


def blocks(im, n):
    """n x n block averages in linear light -> uint8 sRGB array (n, n, 3)."""
    a = lin(np.asarray(im, float))
    h = a.shape[0] // n
    m = a[: h * n, : h * n].reshape(n, h, n, h, 3).mean(axis=(1, 3))
    return np.round(srgb(m)).astype(np.uint8)


def up(b, size=1024):
    return Image.fromarray(b).resize((size, size), Image.NEAREST)


def blur(im, r):
    """Gaussian blur in linear light."""
    a = lin(np.asarray(im, float))
    return Image.fromarray(np.round(srgb(gaussian_filter(a, (r, r, 0), mode="nearest"))).astype(np.uint8))


def main():
    mona = crop("mona.jpg", MONA_CROP)
    levels = {str(1 << k): blocks(mona, 1 << k).reshape(-1, 3).tolist() for k in range(7)}
    data = THREE / "src" / "shots" / "data"
    data.mkdir(parents=True, exist_ok=True)
    (data / "screen_yellow_mona.json").write_text(json.dumps(levels, separators=(",", ":")), encoding="utf-8")
    mona.save(THREE / "public" / "sy_mona.jpg", quality=92)

    # Manim: the 16x16 blocks, blurred versions (squint), the edge/shading split, one block's pixels.
    b16 = up(blocks(mona, 16))
    b16.save(OUT / "mona_16.png")
    for k in (1, 2, 4, 8, 32, 64):
        up(blocks(mona, k)).save(OUT / f"mona_{k}.png")
    mona.save(OUT / "mona_full.png")
    for i, r in enumerate((10, 22, 36)):
        blur(b16, r).save(OUT / f"mona_16_blur{i + 1}.png")
    low = np.asarray(blur(b16, 30), float)
    high = np.asarray(b16, float) - low
    np.save(OUT / "mona_16_high.npy", high)
    edge = np.clip(np.abs(high).mean(-1) * 3.0, 0, 255)
    Image.fromarray(edge.astype(np.uint8)).save(OUT / "mona_16_edges.png")
    Image.fromarray(low.astype(np.uint8)).save(OUT / "mona_16_soft.png")
    # the 64x64 detail behind block (row 2, col 5) of the 16x16 grid (hair, skin and sky in one block)
    r, c = BLOCK
    patch = mona.crop((c * 64, r * 64, c * 64 + 64, r * 64 + 64)).resize((16, 16), Image.BOX)
    patch.save(OUT / "block_patch16.png")
    np.save(OUT / "block_patch16.npy", np.asarray(patch))

    linc = crop("lincoln.jpg", LINCOLN_CROP).convert("L").convert("RGB")
    lb = up(blocks(linc, 16))
    lb.save(OUT / "lincoln_16.png")
    blur(lb, 30).save(OUT / "lincoln_16_blur.png")
    linc.save(OUT / "lincoln_full.png")

    stranger = crop("stranger.jpg", STRANGER_CROP)
    sb = up(blocks(stranger, 16))
    sb.save(OUT / "stranger_16.png")
    blur(sb, 30).save(OUT / "stranger_16_blur.png")
    stranger.save(OUT / "stranger_full.png")

    sun = Image.open(SRC / "sunflowers.jpg").convert("RGB")
    sun.save(THREE / "public" / "sy_sunflowers.jpg", quality=92)

    if "--preview" in sys.argv:
        tiles = [up(blocks(mona, n), 256) for n in (1, 2, 4, 8, 16)] + [mona.resize((256, 256))]
        tiles += [Image.open(OUT / "mona_16_blur2.png").resize((256, 256)), Image.open(OUT / "mona_16_edges.png").convert("RGB").resize((256, 256)),
                  lb.resize((256, 256)), Image.open(OUT / "lincoln_16_blur.png").resize((256, 256)),
                  sb.resize((256, 256)), Image.open(OUT / "stranger_16_blur.png").resize((256, 256))]
        sheet = Image.new("RGB", (256 * 6, 512))
        for i, t in enumerate(tiles):
            sheet.paste(t, ((i % 6) * 256, (i // 6) * 256))
        sheet.save(HERE / "build" / "assets_preview.png")


BLOCK = (2, 5)

if __name__ == "__main__":
    main()
