"""Review sheet for a batch of thumbnails: each new video's A and B at full size and at phone size (160 px wide),
plus a simulated channel row (live thumbnails + the new ones, in upload order) at YouTube home-grid size, once with
every new video's A and once with its B, so palette/layout clashes between neighbours show up.

    python core/thumb_sheet.py out.jpg --live paper_fold:B time_dilation:D ... --new square_drill wagon_wheel

--live entries are folder:variant (thumbnail_<variant>.jpg, e.g. square_drill:v2_A for an earlier batch); --new folders use thumbnail_v2_A/B.jpg.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

VID = Path(__file__).parent.parent / "videos"
FONT = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 22)
BOLD = ImageFont.truetype("C:/Windows/Fonts/seguibl.ttf", 30)


def load(folder, name):
    return Image.open(VID / folder / name).convert("RGB")


def main():
    a = sys.argv[1:]
    out = Path(a[0])
    live = a[a.index("--live") + 1:a.index("--new")]
    new = a[a.index("--new") + 1:]
    W = 2200
    rows = []
    # 1. each new video: A and B full (scaled to 640) + phone 160
    for v in new:
        r = Image.new("RGB", (W, 420), "white"); d = ImageDraw.Draw(r)
        d.text((20, 8), v, font=BOLD, fill=(20, 20, 20))
        for i, k in enumerate("AB"):
            im = load(v, f"thumbnail_v2_{k}.jpg")
            x = 20 + i * 1090
            r.paste(im.resize((640, 360), Image.LANCZOS), (x, 50))
            r.paste(im.resize((160, 90), Image.LANCZOS), (x + 660, 50))
            r.paste(im.resize((320, 180), Image.LANCZOS), (x + 660, 160))
            d.text((x, 50 + 362), f"{k}", font=FONT, fill=(90, 90, 90))
        rows.append(r)
    # 2. channel rows, home-grid size (~360 px wide), wrapped
    for k in "AB":
        items = [(f, f"thumbnail_{t}.jpg", "live") for f, t in (x.split(":") for x in live)] + [(v, f"thumbnail_v2_{k}.jpg", f"new {k}") for v in new]
        tw, th, per = 352, 198, 6
        nrow = -(-len(items) // per)
        r = Image.new("RGB", (W, 60 + nrow * (th + 40)), (15, 15, 15)); d = ImageDraw.Draw(r)
        d.text((20, 12), f"Channel row in upload order (new videos with {k})", font=BOLD, fill=(240, 240, 240))
        for i, (f, n, tag) in enumerate(items):
            x, y = 20 + (i % per) * (tw + 12), 60 + (i // per) * (th + 40)
            r.paste(load(f, n).resize((tw, th), Image.LANCZOS), (x, y))
            d.text((x, y + th + 4), f if tag == "live" else f"{f} ({tag})", font=FONT, fill=(200, 200, 200) if tag == "live" else (255, 200, 80))
        rows.append(r)
    sheet = Image.new("RGB", (W, sum(r.height for r in rows)), "white")
    y = 0
    for r in rows:
        sheet.paste(r, (0, y)); y += r.height
    sheet.save(out, quality=88)
    print(out)


if __name__ == "__main__":
    main()
