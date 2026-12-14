"""Thumbnail-grade stills from three/ (Remotion + three.js): one bundle, many single frames, plus the photo
finishing a raw WebGL frame lacks — real spin blur (average of several turns) and depth of field (a depth pass).

    from thumb3d import Stills
    S = Stills()                                     # bundles three/src once per call site
    img = S.still("thumb-square-drill", {"view": "A"}, w=2560)          # PIL RGB
    img = S.spin("thumb-square-drill", {"view": "A"}, "theta", [0.30, 0.34, 0.38])
    dep = S.still("thumb-square-drill", {"view": "A", "pass": "depth"})  # grey = distance / far (white = far)
    img = dof(img, dep, focus=0.27, strength=14)

Comps read their own props (view, theta, pass, cam ...); see three/src/shots/thumb_*.tsx.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

from shot3d import NODE, THREE


class Stills:
    def __init__(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="thumb3d_"))
        self.env = dict(os.environ, PATH=str(NODE) + ";" + os.environ.get("PATH", ""), NODE_OPTIONS="--use-system-ca")
        self.npx = str(NODE / "npx.cmd")
        # the bundle takes ~2 min: reuse it until any file under three/src changes
        h = hashlib.sha1()
        for f in sorted((THREE / "src").rglob("*")):
            if f.is_file():
                h.update(f.as_posix().encode()); h.update(f.read_bytes())
        self.bundle = THREE / ".thumb_bundle" / h.hexdigest()[:12]
        if not (self.bundle / "index.html").exists():
            shutil.rmtree(THREE / ".thumb_bundle", ignore_errors=True)
            subprocess.run([self.npx, "remotion", "bundle", "src/index.ts", "--out-dir", str(self.bundle), "--log=error"],
                           cwd=THREE, env=self.env, check=True)
        self.n = 0

    def batch(self, comp: str, base: dict, jobs: list[dict], w: int = 2560) -> list[Image.Image]:
        """Many stills in one browser session: frame i = base props + jobs[i] (the comp merges props.jobs[frame])."""
        h = round(w * 9 / 16)
        full = dict(dur=len(jobs) / 30, fps=30, width=w, height=h, palette=base.get("palette", {}), words=[], sections={},
                    **{k: v for k, v in base.items() if k != "palette"}, jobs=jobs)
        self.n += 1
        pf, out = self.tmp / f"p{self.n}.json", self.tmp / f"seq{self.n}"
        pf.write_text(json.dumps(full), encoding="utf-8")
        subprocess.run([self.npx, "remotion", "render", str(self.bundle), comp, str(out), f"--props={pf}", "--sequence",
                        "--image-format=png", "--gl=angle", "--log=error", "--concurrency=2"], cwd=THREE, env=self.env, check=True)
        files = sorted(out.glob("*.png"))
        return [Image.open(f).convert("RGBA") for f in files]

    def still(self, comp: str, props: dict, w: int = 2560) -> Image.Image:
        h = round(w * 9 / 16)
        full = dict(dur=1, fps=30, width=w, height=h, palette=props.pop("palette", {}), words=[], sections={}, **props)
        self.n += 1
        pf, out = self.tmp / f"p{self.n}.json", self.tmp / f"s{self.n}.png"
        pf.write_text(json.dumps(full), encoding="utf-8")
        subprocess.run([self.npx, "remotion", "still", str(self.bundle), comp, str(out), f"--props={pf}",
                        "--frame=0", "--gl=angle", "--log=error"], cwd=THREE, env=self.env, check=True)
        return Image.open(out).convert("RGBA")

    def spin(self, comp: str, props: dict, key: str, values: list[float], w: int = 2560) -> Image.Image:
        """Average frames over several values of one prop (e.g. a turning angle): a true motion blur."""
        return average(self.batch(comp, props, [{key: v} for v in values], w))


def average(frames: list[Image.Image]) -> Image.Image:
    """Mean of RGBA frames in linear light (premultiplied): motion blur from sub-frames."""
    acc = None
    for im in frames:
        a = np.asarray(im, np.float32) / 255
        a[..., :3] = a[..., :3] ** 2.2 * a[..., 3:]                          # linear light, premultiplied
        acc = a if acc is None else acc + a
    acc /= len(frames)
    rgb = (acc[..., :3] / np.maximum(acc[..., 3:], 1e-4)) ** (1 / 2.2)
    return Image.fromarray(np.clip(np.dstack([rgb, acc[..., 3:]]) * 255, 0, 255).astype(np.uint8), "RGBA")


def backdrop(size, top: str, bottom: str, glow: tuple[float, float, float] | None = None) -> Image.Image:
    """Studio sweep: vertical gradient, optional soft light pool (x, y, radius as fractions)."""
    w, h = size
    c0, c1 = (np.array([int(c.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)], np.float32) for c in (top, bottom))
    y = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    img = np.broadcast_to(c0 + (c1 - c0) * y, (h, w, 3)).copy()
    if glow:
        gx, gy, gr = glow
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        r = np.hypot(xx / w - gx, (yy / h - gy) * h / w) / gr
        img += (np.exp(-r * r) * 70)[..., None]
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def over(fg: Image.Image, bg: Image.Image) -> Image.Image:
    return Image.alpha_composite(bg.convert("RGBA").resize(fg.size), fg.convert("RGBA")).convert("RGB")


def dof(img: Image.Image, depth: Image.Image, focus: float, strength: float = 12, band: float = 0.04, levels: int = 6) -> Image.Image:
    """Lens blur by depth: pixels whose depth (0..1 grey) is near `focus` stay sharp; blur grows with |d - focus|.
    Done as a stack of pre-blurred copies picked per pixel (cheap, no halos worth noticing at thumbnail size)."""
    d = np.asarray(depth.convert("L").resize(img.size), np.float32) / 255
    coc = np.clip((np.abs(d - focus) - band) / 0.25, 0, 1)                       # 0 sharp .. 1 max blur
    coc = np.asarray(Image.fromarray((coc * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6)), np.float32) / 255
    stack = [np.asarray(img, np.float32)] + [np.asarray(img.filter(ImageFilter.GaussianBlur(strength * k / levels)), np.float32)
                                              for k in range(1, levels + 1)]
    x = coc * levels
    i0 = np.clip(np.floor(x).astype(int), 0, levels)
    i1 = np.clip(i0 + 1, 0, levels)
    f = (x - i0)[..., None]
    S = np.stack(stack)                                                           # (L+1, H, W, 3)
    yy, xx = np.indices(i0.shape)
    out = S[i0, yy, xx] * (1 - f) + S[i1, yy, xx] * f
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
