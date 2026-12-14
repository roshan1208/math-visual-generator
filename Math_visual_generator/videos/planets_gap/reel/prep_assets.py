"""Planet looks for the planets_gap reel, all public domain (NASA / JPL / GSFC / USGS imagery), from assets/src/:

  sphere maps (equirectangular, wrapped on rotating spheres in scene.py)
    tex_jupiter.png   PIA07782  Cassini global map of Jupiter (NASA/JPL/Space Science Institute)
    tex_moon.png      NASA SVS CGI Moon Kit, LRO LROC colour map
    tex_saturn.png    built here: a smooth latitude profile in Cassini's natural colours (PIA11667); no rings (the
                      reel leaves them out, as the claim does)
  photographed disks (cropped to the disk, alpha = the disk)
    disk_mars.png     PIA00407  Viking 1 mosaic          disk_venus.png    PIA23791  Mariner 10 (visible light)
    disk_uranus.png   PIA18182  Voyager 2                disk_neptune.png  PIA01492  Voyager 2
    disk_mercury.png  MESSENGER first flyby (NASA/JHUAPL/Carnegie), enhanced colour toned down to natural grey
    disk_earth.png    AS17-148-22727  Apollo 17 "Blue Marble"
  Mercury and Venus were photographed gibbous: their night side is filled with the mirrored day side (fill=True), so
  every body is shown fully lit, as in the reel's light.
   python prep_assets.py
"""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, label

HERE = Path(__file__).parent
SRC, OUT = HERE / "assets/src", HERE / "assets"


def lin(a):
    a = np.asarray(a, np.float64) / 255
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)


def srgb(l):
    l = np.clip(l, 0, 1)
    return np.round(255 * np.where(l <= 0.0031308, l * 12.92, 1.055 * l ** (1 / 2.4) - 0.055)).astype(np.uint8)


def sphere_map(src, out, width=2048):
    im = Image.open(SRC / src).convert("RGB")
    im.resize((width, width // 2), Image.LANCZOS).save(OUT / out)


def disk(src, out, box=None, thresh=18, grey=0.0, size=512, fill=False):
    """Find the disk (largest bright blob), crop a square around it, alpha = the circle."""
    im = Image.open(SRC / src).convert("RGB")
    if box:
        im = im.crop(box)
    a = np.asarray(im, np.float64)
    m = a.mean(2) > thresh
    lab, n = label(m)
    big = 1 + np.argmax(np.bincount(lab.ravel())[1:])
    ys, xs = np.nonzero(lab == big)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    R = max(x1 - x0, y1 - y0) / 2
    if fill:                                                # gibbous, lit limb on the left: height = diameter
        cx, cy = x0 + R, (y0 + y1) / 2
    else:                                                   # full disk, possibly clipped by the frame edge
        cx = (x0 + x1) / 2 if x1 - x0 >= y1 - y0 - 2 else (x1 - R if x0 <= 1 else x0 + R)
        cy = (y0 + y1) / 2 if y1 - y0 >= x1 - x0 - 2 else (y1 - R if y0 <= 1 else y0 + R)
    R *= 0.992                                              # stay just inside the dark limb pixels
    crop = im.crop((int(cx - R), int(cy - R), int(cx + R), int(cy + R))).resize((size, size), Image.LANCZOS)
    rgb = np.asarray(crop, np.float64)
    if fill:                                                # night side <- mirrored day side, blended across the terminator
        l = lin(rgb)
        lum = l.mean(2)
        mir = l[:, ::-1]
        w = np.clip((lum - 0.004) / (0.5 * np.median(lum[lum > 0.02])), 0, 1)[..., None]
        rgb = srgb(l * w + np.maximum(mir, l) * (1 - w)).astype(np.float64)
    if grey:
        l = lin(rgb)
        y = (l * [0.2126, 0.7152, 0.0722]).sum(2, keepdims=True)
        rgb = srgb(l * (1 - grey) + y * grey * np.array([1.04, 1.0, 0.94]))
    yy, xx = (np.mgrid[:size, :size] + 0.5 - size / 2) / (size / 2)
    alpha = np.clip((1 - np.hypot(xx, yy)) * size / 2 + 0.5, 0, 1)
    out_im = Image.fromarray(np.asarray(rgb, np.uint8))
    out_im.putalpha(Image.fromarray(np.round(alpha * 255).astype(np.uint8)))
    out_im.save(OUT / out)
    print(out, f"disk centre ({cx:.0f}, {cy:.0f}) r {R:.0f} in {src}")


def saturn(out, width=2048):
    """Saturn without rings: a smooth latitude profile in the colours of Cassini's natural-colour views (PIA11667 and
    the like): a cream equatorial zone, soft butterscotch belts, greyer high latitudes; faint fine banding and a little
    turbulence. Saturn's bands are low-contrast, so a profile is a fair stand-in for a map at this size."""
    keys = [(0, (236, 219, 176)), (6, (230, 210, 165)), (12, (214, 186, 136)), (18, (226, 204, 158)), (26, (208, 178, 128)),
            (34, (220, 196, 150)), (44, (202, 174, 128)), (55, (196, 172, 132)), (66, (176, 160, 128)), (78, (150, 144, 128)),
            (90, (132, 130, 122))]
    h = width // 2
    lat = np.abs(np.linspace(90, -90, h))
    kl, kc = np.array([k for k, _ in keys], float), lin(np.array([c for _, c in keys]))
    colr = np.array([np.interp(lat, kl, kc[:, c]) for c in range(3)]).T
    rng = np.random.default_rng(7)
    fine = gaussian_filter(rng.normal(0, 1, h), 1.6)
    colr *= (1 + 0.035 * fine / fine.std())[:, None]
    swirl = gaussian_filter(rng.normal(0, 1, (h, width)), (2.0, 24), mode="wrap")
    img = colr[:, None, :] * (1 + 0.02 * swirl / swirl.std())[..., None]
    Image.fromarray(srgb(img)).save(OUT / out)
    print(out)


if __name__ == "__main__":
    sphere_map("jupiter_PIA07782.jpg", "tex_jupiter.png")
    sphere_map("moon_lroc_1k.jpg", "tex_moon.png", 512)
    saturn("tex_saturn.png")
    disk("PIA00407.jpg", "disk_mars.png")
    disk("PIA23791.jpg", "disk_venus.png", box=(1122, 0, 2245, 1096), fill=True)
    disk("PIA18182.jpg", "disk_uranus.png")
    disk("PIA01492.jpg", "disk_neptune.png")
    disk("mercury_src.jpg", "disk_mercury.png", grey=0.75, fill=True)
    disk("as17-148-22727.jpg", "disk_earth.png")
