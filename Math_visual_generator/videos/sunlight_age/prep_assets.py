"""Bake the sunlight_age 3D assets from real data (run once; deterministic).

    python videos/sunlight_age/prep_assets.py

- three/public/sa_detail.png      SDO HMI flattened continuum, disk-cropped: granulation/sunspot detail as a ratio
                                   to the local radial mean (0.5 = mean), front-projected onto the 3D Sun.
- three/src/shots/data/sunlight_limb.json   HMIIC colour vs mu (limb darkening measured from the SDO frame), so the
                                   3D Sun's limb matches the real clip from any camera angle.
- three/public/sa_sdo.mp4         last 3 s of the 48 h SDO HMIIC time-lapse, disk masked (no burnt-in label), 1024 px.
- three/src/shots/data/sunlight_walk.json   seeded 3D random walk of unit hops until it first reaches radius RW.
"""
import json
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).parent
REAL = HERE / "real"
THREE = HERE.parents[1] / "three"
PUB, DATA = THREE / "public", THREE / "src" / "shots" / "data"
C4, R4 = 2048.0, 1932.0    # disk centre / radius in the 4096 px SDO frames (measured)
C1, R1 = 511.5, 483.0      # same in the 1024 px movie
RW = 100                   # walk radius in hops: ~RW^2 = 10,000 hops to get out


def radial(img, c, r, bins):
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    rr = np.hypot(xx - c, yy - c) / r
    k = np.clip((rr * bins).astype(int), 0, bins)
    return rr, k


def detail():
    a = np.asarray(Image.open(REAL / "sdo_latest_4096_HMIIF.jpg").convert("L")).astype(np.float32)
    rr, k = radial(a, C4, R4, 400)
    inside = rr < 0.995
    mean = np.bincount(k[inside], a[inside], 401) / np.maximum(np.bincount(k[inside], None, 401), 1)
    ratio = np.where(inside, a / np.maximum(mean[k], 1), 1.0)
    out = np.clip(ratio * 0.5, 0, 1)
    lo, hi = int(C4 - R4), int(C4 + R4)
    Image.fromarray((out[lo:hi, lo:hi] * 255).astype(np.uint8)).resize((2048, 2048), Image.LANCZOS).save(PUB / "sa_detail.png")


def limb():
    a = np.asarray(Image.open(REAL / "sdo_latest_4096_HMIIC.jpg").convert("RGB")).astype(np.float32)
    rr, _ = radial(a, C4, R4, 1)
    inside = rr < 0.998
    mu = np.sqrt(np.clip(1 - rr ** 2, 0, 1))
    n = 48
    kb = np.clip((mu * n).astype(int), 0, n - 1)
    prof = []
    for i in range(n):
        m = inside & (kb == i)
        prof.append([round(float(v), 2) for v in np.median(a[m], axis=0)] if m.any() else None)
    for i in range(n):  # fill empty bins from the next one inward
        if prof[i] is None:
            prof[i] = next(p for p in prof[i:] if p is not None)
    (DATA / "sunlight_limb.json").write_text(json.dumps({"n": n, "mu_bins": "mu in [i/n, (i+1)/n)", "rgb": prof}), encoding="utf-8")
    print("limb rgb mu~0:", prof[0], " mu~1:", prof[-1])


def clip():
    import imageio_ffmpeg
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    # mask everything outside the disk (drops the burnt-in label); keep the real colours, last 3 s
    # in RGB (chroma planes are half size in yuv420, which broke a yuv mask), then to limited-range yuv420
    inside = f"lt(hypot(X-{C1},Y-{C1}),{R1 + 4})"
    mask = f"format=rgb24,geq=r='if({inside},r(X,Y),0)':g='if({inside},g(X,Y),0)':b='if({inside},b(X,Y),0)',scale=out_range=tv,format=yuv420p"
    subprocess.run([ff, "-v", "error", "-y", "-sseof", "-3", "-i", str(REAL / "sdo_latest_1024_HMIIC.mp4"), "-vf", mask,
                    "-c:v", "libx264", "-crf", "14", "-color_range", "tv", "-an", str(PUB / "sa_sdo.mp4")], check=True)


def walk():
    """3D walk of unit hops in uniformly random directions, from the centre until |x| >= RW. Seed chosen so the
    walk is typical: first passage near RW^2 hops and about 45% of the way out after a fifth of them (the 1,000 of
    5,000 years beat), checked in verify.py."""
    best = None
    for seed in range(1, 400):
        g = np.random.default_rng(seed)
        v = g.normal(size=(4 * RW * RW, 3))
        v /= np.linalg.norm(v, axis=1, keepdims=True)
        x = np.vstack([np.zeros(3), np.cumsum(v, axis=0)])
        r = np.linalg.norm(x, axis=1)
        out = np.nonzero(r >= RW)[0]
        if not len(out):
            continue
        tau = int(out[0])
        score = abs(tau / RW ** 2 - 1) + abs(r[tau // 5] / RW - 0.45) * 2 + max(0, r[:tau].max() / RW - 0.97) * 4
        if best is None or score < best[0]:
            best = (score, seed, tau, x[: tau + 1])
    _, seed, tau, x = best
    x = x / RW  # radius 1 = the surface
    (DATA / "sunlight_walk.json").write_text(json.dumps({
        "seed": seed, "hops": tau, "rw": RW, "note": "unit-radius units; first passage at the last point",
        "p": [round(float(c), 4) for c in x.ravel()]}), encoding="utf-8")
    r = np.linalg.norm(x, axis=1)
    print(f"walk seed {seed}: {tau} hops (RW^2 = {RW * RW}); r at tau/5 = {r[tau // 5]:.2f}; max r before exit {r[:-1].max():.3f}")


if __name__ == "__main__":
    DATA.mkdir(parents=True, exist_ok=True)
    import sys
    steps = sys.argv[1:] or ['detail', 'limb', 'clip', 'walk']
    for k in steps:
        globals()[k]()
