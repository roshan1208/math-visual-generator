"""wagon_wheel v2 thumbnails (2026-12-13 overhaul): 3D studio stills from three/src/shots/thumb_wagon_wheel.tsx,
finished here (backdrop, sun glow, arrows) and lettered by core/thumbnail.py from thumbs_v2.json.

    python videos/wagon_wheel/make_thumbs_v2.py [A] [B] [--final] [--compose]
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[1] / "core"))
import thumbnail  # noqa: E402
from thumb3d import Stills, backdrop, over  # noqa: E402

COMP = "thumb-wagon-wheel"
RW = 2560 if "--final" in sys.argv else 1280
PAL = json.loads((HERE / "script.json").read_text(encoding="utf-8"))["style"]["palette"]
BUILD = HERE / "build" / "thumbs_v2"
BUILD.mkdir(parents=True, exist_ok=True)

JOBS = {
    "A": {"view": "A", "env": 1.0, "sky": "#9FE6E8",
          "panels": [["#FFFFFF", [0, 9, 4]], ["#2EC4C9", [0, 3, 9]], ["#FFD9A0", [-9, 3, 4]]]},
    "B": {"view": "B", "body": "#2A2D33", "sky": "#FFB070", "key": [-8, 1, -6], "keyI": 4,
          "rim": [-6, 2, -9], "rimI": 5, "rimC": "#FFB060", "hemi": 0.35,
          "panels": [["#FF8A3D", [-10, 1, -10]], ["#7A3B8F", [0, 10, 0]]]},
}
BACK = {"A": ("#1FA9B5", "#0D5060", (0.3, 0.3, 0.5)), "B": ("#3B1E5A", "#FF8A3D", (0.55, 0.62, 0.3))}


def render(which):
    S = Stills()
    frames = S.batch(COMP, {}, [JOBS[k] for k in which], RW)
    for k, fg in zip(which, frames):
        top, bot, glow = BACK[k]
        over(fg, backdrop(fg.size, top, bot, glow)).save(BUILD / f"{k}_raw.png")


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
    tx, ty = -math.sin(math.radians(a1)) * sg, math.cos(math.radians(a1)) * sg     # unit tangent, direction of travel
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


def letter(img, v):
    return thumbnail.render(HERE, v, PAL, img=img)


def compose(which):
    V = {v["name"]: v for v in json.loads((HERE / "thumbs_v2.json").read_text(encoding="utf-8"))}
    for k in which:
        v = V[k]
        img = crop(Image.open(BUILD / f"{k}_raw.png").convert("RGB"), *v.get("crop", [0.5, 0.5, 1.0]))
        for a in v.get("arrows", []):
            img = arc_arrow(img, *a["c"], a["r"], a["from"], a["to"], tuple(int(a["color"][i:i + 2], 16) for i in (1, 3, 5)) + (255,))
        for a in v.get("straight", []):
            img = straight_arrow(img, a["x0"], a["y"], a["x1"], tuple(int(a["color"][i:i + 2], 16) for i in (1, 3, 5)) + (255,))
        img = ImageEnhance.Color(img).enhance(v.get("sat", 1.06))
        letter(img, v).save(HERE / f"thumbnail_v2_{k}.jpg", quality=93)
        print("wrote", f"thumbnail_v2_{k}.jpg")


if __name__ == "__main__":
    which = [a for a in sys.argv[1:] if not a.startswith("--")] or ["A", "B"]
    if "--compose" not in sys.argv:
        render(which)
    compose(which)
