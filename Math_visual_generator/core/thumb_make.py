"""Build v2 thumbnails from thumbs_v2.json for one or more videos: 3D stills (core/thumb3d.py, one batch per comp),
backdrop, crop, overlays (arrows, loupe), lettering (core/thumbnail.py).

    python core/thumb_make.py videos/a videos/b [--final] [--compose] [--only A]

thumbs_v2.json, per variant:
  name, concept, text, box, accent, text2/box2 (second, separately sized line), scrim (default false here)
  comp       three comp id (e.g. "thumb-sunflower"); props: the 3D props for it
  hook       optional "file.py:function" in the video folder; called (variant, props) -> props (physics, paths)
  spin       optional {"key": "theta", "values": [...]}: average stills over a prop (motion blur)
  backdrop   [top, bottom] or [top, bottom, [gx, gy, radius]]; stars: true adds a star field
  crop       [cx, cy, zoom]   arrows: [{c, r, from, to, color}]   straight: [{x0, y, x1, color}]   sat
Writes thumbnail_v2_<name>.jpg in the video folder, raw renders in build/thumbs_v2/.
"""
from __future__ import annotations

import importlib.util
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance

sys.path.insert(0, str(Path(__file__).parent))
import thumbnail  # noqa: E402
from thumb3d import Stills, average, backdrop, over  # noqa: E402


def hexc(h: str):
    return tuple(int(h.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


def crop(img, cx, cy, zoom):
    w, h = img.width / zoom, img.height / zoom
    x0 = min(max(cx * img.width - w / 2, 0), img.width - w)
    y0 = min(max(cy * img.height - h / 2, 0), img.height - h)
    return img.crop((round(x0), round(y0), round(x0 + w), round(y0 + h))).resize((1280, 720), Image.LANCZOS)


def arc_arrow(img, cx, cy, r, a0, a1, color, width=26, head=74):
    """Curved arrow from angle a0 to a1 (degrees; screen y down, so decreasing angle = anticlockwise), head at a1."""
    S = 4
    lay = Image.new("RGBA", (img.width * S, img.height * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    pts = [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in np.linspace(a0, a1, 80)]
    ex, ey = pts[-1]
    sg = 1 if a1 > a0 else -1
    tx, ty = -math.sin(math.radians(a1)) * sg, math.cos(math.radians(a1)) * sg
    nx, ny = -ty, tx
    tri = [(ex + tx * head, ey + ty * head), (ex + nx * head * 0.62, ey + ny * head * 0.62), (ex - nx * head * 0.62, ey - ny * head * 0.62)]
    for col, w, g in [((12, 12, 16, 255), width + 12, 7), (color, width, 0)]:
        d.line([(x * S, y * S) for x, y in pts], fill=col, width=w * S, joint="curve")
        gx = [(tri[0][0] + tx * g * 1.6, tri[0][1] + ty * g * 1.6), (tri[1][0] + nx * g - tx * g, tri[1][1] + ny * g - ty * g),
              (tri[2][0] - nx * g - tx * g, tri[2][1] - ny * g - ty * g)]
        d.polygon([(x * S, y * S) for x, y in gx], fill=col)
    return Image.alpha_composite(img.convert("RGBA"), lay.resize(img.size, Image.LANCZOS)).convert("RGB")


def straight_arrow(img, x0, y, x1, color, width=22, head=54):
    S = 4
    lay = Image.new("RGBA", (img.width * S, img.height * S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    sgn = 1 if x1 > x0 else -1
    for col, w, g in [((12, 12, 16, 255), width + 12, 8), (color, width, 0)]:
        d.line([(x0 * S, y * S), ((x1 - sgn * head * 0.6) * S, y * S)], fill=col, width=w * S)
        d.polygon([((x1 + sgn * g) * S, y * S), ((x1 - sgn * (head + g)) * S, (y - head * 0.55 - g) * S),
                   ((x1 - sgn * (head + g)) * S, (y + head * 0.55 + g) * S)], fill=col)
    return Image.alpha_composite(img.convert("RGBA"), lay.resize(img.size, Image.LANCZOS)).convert("RGB")


def stars(img, n=900, seed=3):
    r = np.random.default_rng(seed)
    d = ImageDraw.Draw(img)
    for _ in range(n):
        x, y, b = r.random() * img.width, r.random() * img.height, r.random() ** 3
        s = 0.6 + 1.6 * b
        d.ellipse([x - s, y - s, x + s, y + s], fill=(int(170 + 85 * b),) * 3)
    return img


def nebula(img, seed=5, cols=("#7B2FF7", "#F72585", "#4CC9F0", "#FFB703")):
    """Soft coloured gas clouds (screen-blended blurred blobs) for space backdrops."""
    from PIL import ImageFilter
    r = np.random.default_rng(seed)
    lay = Image.new("RGB", img.size, (0, 0, 0)); d = ImageDraw.Draw(lay)
    for _ in range(26):
        c = hexc(cols[r.integers(len(cols))])[:3]
        x, y, rad = r.random() * img.width, r.random() * img.height, (0.06 + 0.16 * r.random()) * img.width
        d.ellipse([x - rad, y - rad * 0.6, x + rad, y + rad * 0.6], fill=tuple(int(v * (0.35 + 0.4 * r.random())) for v in c))
    lay = lay.filter(ImageFilter.GaussianBlur(img.width / 18))
    a, b = np.asarray(img, np.float32) / 255, np.asarray(lay, np.float32) / 255
    return Image.fromarray((255 * (1 - (1 - a) * (1 - b))).astype(np.uint8))


def make_backdrop(size, spec, star=False, neb=False):
    top, bot = spec[0], spec[1]
    glow = tuple(spec[2]) if len(spec) > 2 else None
    img = backdrop(size, top, bot, glow)
    if neb:
        img = nebula(img)
    return stars(img) if star else img


def hooked(vd: Path, v: dict) -> dict:
    props = dict(v.get("props", {}))
    if "hook" in v:
        f, fn = v["hook"].split(":")
        spec = importlib.util.spec_from_file_location(f"hook_{vd.name}", vd / f)
        mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
        props = getattr(mod, fn)(v["name"], props)
    return props


def render(videos, rw, only):
    jobs = {}   # comp -> list of (vd, v, props, k-frames)
    for vd in videos:
        for v in json.loads((vd / "thumbs_v2.json").read_text(encoding="utf-8")):
            if only and v["name"] not in only:
                continue
            props = hooked(vd, v)
            vals = v.get("spin", {}).get("values", [None])
            frames = [dict(props, **({v["spin"]["key"]: x} if x is not None else {})) for x in vals]
            jobs.setdefault(v["comp"], []).append((vd, v, frames))
    S = Stills()
    for comp, items in jobs.items():
        flat = [f for _, _, fr in items for f in fr]
        imgs = S.batch(comp, {}, flat, rw)
        i = 0
        for vd, v, fr in items:
            fg = average(imgs[i:i + len(fr)]) if len(fr) > 1 else imgs[i]
            i += len(fr)
            out = vd / "build" / "thumbs_v2"; out.mkdir(parents=True, exist_ok=True)
            img = over(fg, make_backdrop(fg.size, v.get("backdrop", ["#FFFFFF", "#DDDDDD"]), v.get("stars", False), v.get("nebula", False)))
            img.save(out / f"{v['name']}_raw.png")


def compose(videos, only):
    for vd in videos:
        sj = json.loads((vd / "script.json").read_text(encoding="utf-8")) if (vd / "script.json").exists() else {}
        pal = sj.get("style", {}).get("palette", {}) if isinstance(sj, dict) else {}   # long-form scripts have another shape
        for v in json.loads((vd / "thumbs_v2.json").read_text(encoding="utf-8")):
            if only and v["name"] not in only:
                continue
            img = Image.open(vd / "build" / "thumbs_v2" / f"{v['name']}_raw.png").convert("RGB")
            img = crop(img, *v.get("crop", [0.5, 0.5, 1.0]))
            for a in v.get("arrows", []):
                img = arc_arrow(img, *a["c"], a["r"], a["from"], a["to"], hexc(a["color"]))
            for a in v.get("straight", []):
                img = straight_arrow(img, a["x0"], a["y"], a["x1"], hexc(a["color"]))
            img = ImageEnhance.Color(img).enhance(v.get("sat", 1.06))
            t = dict(v, scrim=v.get("scrim", False), light=v.get("light", False))   # v2 house style: white text, dark stroke
            img = thumbnail.render(vd, t, pal, img=img)
            if "text2" in v:
                img = thumbnail.render(vd, dict(t, text=v["text2"], box=v["box2"]), pal, img=img)
            img.save(vd / f"thumbnail_v2_{v['name']}.jpg", quality=93)
            print("wrote", vd.name, f"thumbnail_v2_{v['name']}.jpg")


if __name__ == "__main__":
    a = sys.argv[1:]
    only = a[a.index("--only") + 1].split(",") if "--only" in a else None
    videos = [Path(x).resolve() for x in a if not x.startswith("--") and (Path(x) / "thumbs_v2.json").exists()]
    if "--compose" not in a:
        render(videos, 2560 if "--final" in a else 1280, only)
    compose(videos, only)
