"""Cover / thumbnail for the slice_einstein reel (1080x1920 -> thumbnail.png).

The picture is the reel's own 16x16 moment (256 blocks: the face is there but not given away), rendered without the
HUD (prop hud: false), pushed in so the slab fills the frame. The text is laid out again for a cover: everything
sits inside the middle 3:4 (Instagram's grid crop, y 240-1680) and clear of the bottom 20% (YouTube UI).
   python cover.py [t] [knife_t]   slab state at t (default 9.3: 16 x 16, cut 30 done), knife pose at knife_t
"""
import json
import os
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).parent
THREE = next(p / "three" for p in HERE.resolve().parents if (p / "three" / "src").is_dir())   # any folder depth
NODE = Path(os.environ.get("USERPROFILE", "")) / "tools" / "node-v24.23.0-win-x64"
FONTS = Path("C:/Windows/Fonts")
LIME, INK, DIM = (198, 244, 50), (230, 234, 237), (125, 138, 148)


def raw(t: float, knife_t: float) -> Path:
    out = HERE / "build" / f"cover_raw_{t:.2f}_{knife_t:.2f}.png"
    if not out.exists():
        pf = HERE / "build" / "props_cover.json"
        pf.write_text(json.dumps({"dur": 29.0, "fps": 60, "width": 1080, "height": 1920, "palette": {}, "words": [], "sections": {}, "hud": False, "slabT": t}))
        env = dict(os.environ, PATH=str(NODE) + os.pathsep + os.environ.get("PATH", ""), NODE_OPTIONS="--use-system-ca")
        subprocess.run([str(NODE / "npx.cmd"), "remotion", "still", "src/index.ts", "slice-einstein-reel", str(out), f"--props={pf}",
                        f"--frame={int(round(knife_t * 60))}", "--log=error"], cwd=THREE, env=env, check=True)
    return out


def text(d, xy, s, font, fill, spacing=0, anchor="ma", glow=None, base=None):
    if glow is not None and base is not None:      # soft lime halo, like the reel's text-shadow
        layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
        ImageDraw.Draw(layer).text(xy, s, font=font, fill=glow + (150,), anchor=anchor)
        base.alpha_composite(layer.filter(ImageFilter.GaussianBlur(18)))
    if spacing:
        w = sum(font.getlength(c) for c in s) + spacing * (len(s) - 1)
        x = xy[0] - w / 2
        for c in s:
            d.text((x, xy[1]), c, font=font, fill=fill, anchor="la")
            x += font.getlength(c) + spacing
    else:
        d.text(xy, s, font=font, fill=fill, anchor=anchor)


def main():
    t = float(sys.argv[1]) if len(sys.argv) > 1 else 9.3          # 16 x 16, the fresh-cut glow faded
    knife_t = float(sys.argv[2]) if len(sys.argv) > 2 else 6.15   # knife raised over a right-hand line
    src = Image.open(raw(t, knife_t)).convert("RGBA")
    # push in: the slab (about y 600-1260 in the reel) grows to fill the cover's middle
    z = 1.16
    big = src.resize((int(1080 * z), int(1920 * z)), Image.LANCZOS)
    cx, top = big.width // 2, int(925 * z) - 960          # slab centre (y 925 in the reel) lands at y 960
    img = big.crop((cx - 540, top, cx + 540, top + 1920))
    # darken top and bottom so the text reads on the stars
    shade = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    for y in range(1920):
        a = 0
        if y < 620:
            a = int(235 * (1 - y / 620) ** 1.1)
        elif y > 1380:
            a = int(215 * min(1, (y - 1380) / 360) ** 1.1)
        sd.line([(0, y), (1080, y)], fill=(8, 10, 12, a))
    img.alpha_composite(shade)
    d = ImageDraw.Draw(img)
    lbl = ImageFont.truetype(str(FONTS / "FRADM.TTF"), 104)
    num = ImageFont.truetype(str(FONTS / "BOD_R.TTF"), 250)
    small = ImageFont.truetype(str(FONTS / "FRADM.TTF"), 46)
    text(d, (540, 268), "CAN YOU", lbl, INK, spacing=10)
    # line 2: GUESS (ink) + WHO? (lime, with halo), centred as one run
    gap = 34
    w_guess = sum(lbl.getlength(c) for c in "GUESS") + 10 * 4
    w_who = sum(lbl.getlength(c) for c in "WHO?") + 10 * 3
    x0 = 540 - (w_guess + gap + w_who) / 2
    text(d, (x0 + w_guess / 2, 386), "GUESS", lbl, INK, spacing=10)
    text(d, (x0 + w_guess + gap + w_who / 2, 386), "WHO?", lbl, LIME, spacing=10, glow=LIME, base=img)
    d = ImageDraw.Draw(img)
    d.rectangle([540 - 40, 528, 540 + 40, 534], fill=LIME)
    # the number under the slab
    text(d, (540, 1420), "256", num, LIME, glow=LIME, base=img)
    d = ImageDraw.Draw(img)
    text(d, (540, 1672), "BLOCKS", small, DIM, spacing=8)
    img.convert("RGB").save(HERE / "thumbnail.png")
    img.convert("RGB").resize((150, 267), Image.LANCZOS).save(HERE / "build" / "thumb_150.png")
    ig = img.crop((0, 240, 1080, 1680)).convert("RGB")
    ig.resize((300, 400), Image.LANCZOS).save(HERE / "build" / "thumb_ig_grid.png")
    print(HERE / "thumbnail.png")


if __name__ == "__main__":
    main()
