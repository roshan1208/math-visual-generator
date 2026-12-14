"""YouTube thumbnails (1280x720) for a finished video, in A/B variants for Studio's "Test & compare".

Each variant is a frame of build/render/silent.mp4 (no burned captions), optionally zoomed, plus 1-3 short lines
of huge text fitted into a box. Variants live in videos/<name>/thumbs.json:

  [{"name": "A", "t": 5.0, "zoom": 1.2, "focus": [0.3, 0.5],
    "text": "FULL.|STILL *ROOM?*", "box": [0.55, 0.15, 0.97, 0.85]}, ...]

  t      seconds into the video          zoom/focus  crop factor and its centre (fractions of the frame)
  text   "|" breaks lines, *word* = accent colour (the palette's AMBER)
  box    x0, y0, x1, y1 as frame fractions: the text is fitted inside and centred
  align  "center" (default) or "left";  scrim: false to skip the soft panel behind the text
  src    optional video path inside the folder (default build/render/silent.mp4)
  mask   optional list of [x0, y0, x1, y1] boxes blended into the background (hides half-cropped labels)

Usage: python core/thumbnail.py videos/<name>
Writes videos/<name>/thumbnail_<name>.jpg per variant and build/thumbs_preview.png (full size + phone size).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
from contact_sheet import grab  # noqa: E402

W, H = 1280, 720
FONT = "C:/Windows/Fonts/seguibl.ttf"  # Segoe UI Black: the channel's thumbnail face, same on every video


def rgb(hex_: str) -> tuple[int, int, int]:
    h = hex_.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def luminance(c) -> float:
    return (0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]) / 255


def frame(video: Path, v: dict) -> Image.Image:
    img = grab(str(video), v["t"], 1920)
    z = float(v.get("zoom", 1.0))
    fx, fy = v.get("focus", [0.5, 0.5])
    cw, ch = img.width / z, img.height / z
    x0 = min(max(fx * img.width - cw / 2, 0), img.width - cw)
    y0 = min(max(fy * img.height - ch / 2, 0), img.height - ch)
    img = img.crop((round(x0), round(y0), round(x0 + cw), round(y0 + ch))).resize((W, H), Image.LANCZOS)
    img = ImageEnhance.Contrast(img).enhance(1.08)
    return ImageEnhance.Color(img).enhance(1.12)


def parse(text: str) -> list[list[tuple[str, bool]]]:
    """'FULL.|STILL *ROOM?*' -> lines of (run, accent) pieces."""
    lines = []
    for line in text.split("|"):
        parts = re.split(r"(\*[^*]+\*)", line)
        lines.append([(p.strip("*"), p.startswith("*")) for p in parts if p])
    return lines


def layout(lines, box, size):
    font = ImageFont.truetype(FONT, size)
    widths = [sum(font.getlength(run) for run, _ in line) for line in lines]
    asc, desc = font.getmetrics()
    lh = (asc + desc) * 0.92
    return font, widths, lh


def fit(lines, box) -> int:
    bw, bh = (box[2] - box[0]) * W, (box[3] - box[1]) * H
    size = 260
    while size > 20:
        font, widths, lh = layout(lines, box, size)
        if max(widths) <= bw and lh * len(lines) <= bh:
            return size
        size -= 4
    return size


def render(video_dir: Path, v: dict, pal: dict, img: Image.Image | None = None) -> Image.Image:
    """img: a ready 1280x720 background (e.g. a 3D still from core/thumb3d.py) instead of a video frame.
    v["accent"] / v["ink"] override the palette's colours for this variant."""
    # "src": another video in the folder, for builds whose silent render is gone (zoom past burned captions)
    img = (img.resize((W, H), Image.LANCZOS) if img is not None
           else frame(video_dir / v.get("src", "build/render/silent.mp4"), v)).convert("RGBA")
    bg, ink = rgb(pal.get("BG", "#0B0E14")), rgb(v.get("ink", pal.get("INK", "#ECE8E1")))
    accent = rgb(v.get("accent", pal.get("AMBER", "#FFB13B")))
    light = v.get("light", luminance(bg) > 0.5)   # "light": false forces white text with a dark stroke
    for m in v.get("mask", []):  # feathered background-colour patches over half-cropped labels
        x0, y0, x1, y1 = m[0] * W, m[1] * H, m[2] * W, m[3] * H
        ring = [(x, y) for x in (x0 - 6, (x0 + x1) / 2, x1 + 6) for y in (y0 - 6, (y0 + y1) / 2, y1 + 6)
                if (x, y) != ((x0 + x1) / 2, (y0 + y1) / 2)]
        ring = [img.getpixel((min(max(int(x), 0), W - 1), min(max(int(y), 0), H - 1)))[:3] for x, y in ring]
        col = tuple(sorted(c[i] for c in ring)[len(ring) // 2] for i in range(3))  # median of the surroundings
        alpha = Image.new("L", img.size, 0)
        ImageDraw.Draw(alpha).rectangle([x0, y0, x1, y1], fill=255)
        patch = Image.new("RGBA", img.size, (*col, 0))
        patch.putalpha(alpha.filter(ImageFilter.GaussianBlur(18)))  # feather the alpha only: no dark halo
        img = Image.alpha_composite(img, patch)
    lines, box = parse(v["text"]), v["box"]
    size = fit(lines, box)
    font, widths, lh = layout(lines, box, size)
    x0, y0, x1, y1 = box[0] * W, box[1] * H, box[2] * W, box[3] * H
    top = (y0 + y1) / 2 - lh * len(lines) / 2

    if v.get("scrim", True):  # a soft panel so the words read over any frame
        pad = size * 0.45
        tw = max(widths)
        cx = x0 + tw / 2 if v.get("align") == "left" else (x0 + x1) / 2
        sc = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(sc).rounded_rectangle(
            [cx - tw / 2 - pad, top - pad * 0.6, cx + tw / 2 + pad, top + lh * len(lines) + pad * 0.6],
            radius=pad, fill=(*bg, 140 if light else 170))
        img = Image.alpha_composite(img, sc.filter(ImageFilter.GaussianBlur(pad * 0.7)))

    main = ink if light else (255, 255, 255)
    text = Image.new("RGBA", img.size, (0, 0, 0, 0))
    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    td, sd = ImageDraw.Draw(text), ImageDraw.Draw(shadow)
    stroke = 0 if light else max(2, round(size * 0.045))
    for i, line in enumerate(lines):
        x = x0 if v.get("align") == "left" else (x0 + x1) / 2 - widths[i] / 2
        y = top + i * lh
        for run, acc in line:
            col = accent if acc else main
            sd.text((x, y + size * 0.05), run, font=font, fill=(0, 0, 0, 80 if light else 210))
            td.text((x, y), run, font=font, fill=col, stroke_width=stroke, stroke_fill=(10, 10, 14))
            x += font.getlength(run)
    img = Image.alpha_composite(img, shadow.filter(ImageFilter.GaussianBlur(size * 0.07)))
    return Image.alpha_composite(img, text).convert("RGB")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    video_dir = Path(sys.argv[1]).resolve()
    script = json.loads((video_dir / "script.json").read_text(encoding="utf-8"))
    pal = script.get("style", {}).get("palette", {})
    variants = json.loads((video_dir / "thumbs.json").read_text(encoding="utf-8"))
    outs = []
    for v in variants:
        img = render(video_dir, v, pal)
        out = video_dir / f"thumbnail_{v['name']}.jpg"
        img.save(out, quality=92)
        outs.append(img)
        print(f"wrote {out.name}: '{v['text']}' at {v['t']}s")
    # preview: each variant full width, plus phone size (~320 px wide), which is how most viewers see it
    sheet = Image.new("RGB", (W + 340, H * len(outs)), (24, 24, 28))
    for i, img in enumerate(outs):
        sheet.paste(img, (0, i * H))
        sheet.paste(img.resize((320, 180), Image.LANCZOS), (W + 10, i * H + 10))
    prev = video_dir / "build" / "thumbs_preview.png"
    sheet.resize((sheet.width // 2, sheet.height // 2), Image.LANCZOS).save(prev)
    print(f"preview: {prev}")


if __name__ == "__main__":
    main()
