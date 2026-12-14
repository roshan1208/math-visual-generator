"""square_drill v2 thumbnails (2026-12-13 overhaul): 3D studio stills from three/src/shots/thumb_square_drill.tsx,
finished here (spin blur, depth of field, backdrop, loupe) and lettered by core/thumbnail.py from thumbs_v2.json.

    python videos/square_drill/make_thumbs_v2.py [A] [B]
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[1] / "core"))
import thumbnail  # noqa: E402
from thumb3d import Stills, average, backdrop, dof, over  # noqa: E402

COMP = "thumb-square-drill"
RW = 2560 if "--final" in sys.argv else 1280
SPIN = 7 if "--final" in sys.argv else 3
PAL = json.loads((HERE / "script.json").read_text(encoding="utf-8"))["style"]["palette"]
BUILD = HERE / "build" / "thumbs_v2"
BUILD.mkdir(parents=True, exist_ok=True)


def crop(img, cx, cy, zoom):
    """Crop a 16:9 window (centre as fractions, zoom >= 1) and return 1280x720."""
    w, h = img.width / zoom, img.height / zoom
    x0 = min(max(cx * img.width - w / 2, 0), img.width - w)
    y0 = min(max(cy * img.height - h / 2, 0), img.height - h)
    return img.crop((round(x0), round(y0), round(x0 + w), round(y0 + h))).resize((1280, 720), Image.LANCZOS)


def contact_shadow(fg: Image.Image, strength=0.55) -> Image.Image:
    """Soft shadow on the (invisible) studio floor, from the render's own silhouette."""
    a = fg.getchannel("A")
    w, h = a.size
    bb = a.getbbox()
    sh = a.resize((w, max(1, h // 6))).filter(ImageFilter.GaussianBlur(w / 60))
    lay = Image.new("L", a.size, 0)
    lay.paste(sh, (0, bb[3] - sh.height // 2))
    lay = lay.filter(ImageFilter.GaussianBlur(w / 80)).point(lambda v: int(v * strength))
    s = Image.new("RGBA", a.size, (4, 12, 40, 0)); s.putalpha(lay)
    return s


def make_A(S):
    p = {"view": "A", "chips": 45, "tint": "#3F86FF", "hot": 0.7, "bench": "none", "lift": 0.16, "orbit": [4.0, -60, 33, 30], "look": [0.45, 0.22, 0.26], "exposure": 0.95, "env": 0.5, "steel": "#8C8680", "palette": PAL}
    th = list(np.linspace(0.445, 0.48, SPIN))
    fr = S.batch(COMP, p, [{"theta": t} for t in th] + [{"theta": 0.46, "pass": "depth"}], RW)
    fg, dep = average(fr[:-1]), fr[-1]
    bd = backdrop(fg.size, "#4A8DFF", "#0A2A8C", (0.62, 0.30, 0.45))
    bd = Image.alpha_composite(bd.convert("RGBA"), contact_shadow(fg))
    img = over(fg, bd)
    d = np.asarray(dep.convert("L"), np.float32) / 255
    focus = float(np.median(d[d < 0.99]))                                # the bit / hole (the subject fills the frame)
    img = dof(img, dep.convert("RGB"), focus=focus, strength=RW / 180, band=0.12)
    img.save(BUILD / "A_raw.png")
    return img


def make_B(S):
    p = {"view": "B", "bench": "none", "orbit": [3.6, -70, 62, 30], "look": [-0.35, -0.1, -0.35], "exposure": 1.0, "env": 0.6, "steel": "#A39D97", "palette": PAL}
    fg, z = S.batch(COMP, p, [{}, {"view": "B_zoom", "corner": [0.48, 0.48], "px": 3200 * RW // 1280, "floor": "#5E5852"}], RW)
    bd = backdrop(fg.size, "#F3EFEA", "#D8D1C9")
    img = over(fg, bd)
    over(z, backdrop(z.size, "#3A3631", "#3A3631")).save(BUILD / "B_zoom.png")
    img.save(BUILD / "B_raw.png")
    return img


def loupe(img: Image.Image, zoom: Image.Image, cx, cy, r, src, rot=0, ring=(255, 138, 61)) -> Image.Image:
    """A magnifier inset: `zoom` (already the magnified view) in a circle at (cx, cy) px, radius r, with a ring and
    two tangent lines to the small circle `src` = (x, y, radius) it magnifies (the lemon thumbnail's device)."""
    img = img.convert("RGBA")
    z = zoom.convert("RGB")
    a = np.asarray(z, np.int16)
    hot = (a[..., 0] > 200) & (a[..., 1] > 110) & (a[..., 1] < 200) & (a[..., 2] < 130)     # the amber uncut corner
    ys, xs = np.nonzero(hot)
    zx, zy = (xs.mean(), ys.mean()) if len(xs) else (z.width / 2, z.height / 2)
    s = int(z.height * 0.62)
    z = z.crop((int(zx - s), int(zy - s), int(zx + s), int(zy + s))).rotate(rot, resample=Image.BICUBIC)
    z = z.crop((s // 2, s // 2, s + s // 2, s + s // 2)).resize((2 * r, 2 * r), Image.LANCZOS)
    z = ImageEnhance.Contrast(z).enhance(1.1)
    m = Image.new("L", (2 * r, 2 * r), 0); ImageDraw.Draw(m).ellipse([0, 0, 2 * r - 1, 2 * r - 1], fill=255)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    sx, sy, sr = src
    # tangent-ish connector lines from the small circle to the lens
    import math
    ang = math.atan2(cy - sy, cx - sx)
    for sgn in (-1, 1):
        a = ang + sgn * math.pi / 2
        d.line([(sx + sr * math.cos(a), sy + sr * math.sin(a)), (cx + r * math.cos(a), cy + r * math.sin(a))], fill=(255, 255, 255, 230), width=5)
    d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], outline=(255, 255, 255, 255), width=6)
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse([cx - r - 6, cy - r + 10, cx + r + 6, cy + r + 22], fill=(0, 0, 0, 120))
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(18)))
    img = Image.alpha_composite(img, lay)
    img.paste(z, (cx - r, cy - r), m)
    d = ImageDraw.Draw(img)
    d.ellipse([cx - r - 9, cy - r - 9, cx + r + 9, cy + r + 9], outline=(20, 20, 24), width=8)
    d.ellipse([cx - r - 3, cy - r - 3, cx + r + 3, cy + r + 3], outline=ring, width=9)
    return img.convert("RGB")


def letter(img: Image.Image, v: dict) -> Image.Image:
    """thumbnail.py lettering; "text2"/"box2" add a second, separately sized line (e.g. one huge accent number)."""
    img = thumbnail.render(HERE, v, PAL, img=img)
    if "text2" in v:
        img = thumbnail.render(HERE, dict(v, text=v["text2"], box=v["box2"]), PAL, img=img)
    return img


def compose(which):
    V = {v["name"]: v for v in json.loads((HERE / "thumbs_v2.json").read_text(encoding="utf-8"))}
    outs = {}
    for k in which:
        v = V[k]
        img = Image.open(BUILD / f"{k}_raw.png").convert("RGB")
        img = crop(img, *v.get("crop", [0.5, 0.5, 1.0]))
        if "loupe" in v:
            L = v["loupe"]
            img = loupe(img, Image.open(BUILD / "B_zoom.png"), L["c"][0], L["c"][1], L["r"], L["src"], L.get("rot", 0))
        img = ImageEnhance.Color(img).enhance(v.get("sat", 1.08))
        out = letter(img, v)
        out.save(HERE / f"thumbnail_v2_{k}.jpg", quality=93)
        outs[k] = out
        print("wrote", f"thumbnail_v2_{k}.jpg")
    return outs


if __name__ == "__main__":
    which = [a for a in sys.argv[1:] if not a.startswith("--")] or ["A", "B"]
    if "--compose" not in sys.argv:
        S = Stills()
        for k in which:
            (make_A if k == "A" else make_B)(S)
    compose(which)
