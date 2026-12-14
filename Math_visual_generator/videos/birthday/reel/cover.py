"""Cover (thumbnail.png, 1080x1920): the drum mid-run (t = 5.64 s: ball 12 high in its pop, 11 balls on the rack, ball 11's fan of threads,
no match yet), no readouts, the headline inside Instagram's 3:4 grid crop (y 240-1680). Never shows the answer.
   python cover.py
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import scene  # noqa: E402

T_COVER = 5.64


def main():
    im = Image.fromarray(scene.frame(T_COVER, 1080, 1920, seed=0, hud=False)).convert("RGBA")
    txt = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(txt)
    f = scene.font(scene.F_HEAD, 80)
    for s, y in (("When will two", 300), ("birthdays match?", 390)):
        d.text((470, y), s, font=f, fill=(*scene.PAL["INK"], 255), anchor="mm")
    d.text((470, 1010), "Guess the ball number", font=scene.font(scene.F_SEMI, 40), fill=(*scene.PAL["TEAL"], 255), anchor="mm")
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    sh.putalpha(txt.getchannel("A").filter(ImageFilter.GaussianBlur(8)).point(lambda v: int(v * 0.6)))
    out = Image.alpha_composite(Image.alpha_composite(im, sh), txt).convert("RGB")
    out.save(HERE / "thumbnail.png")
    out.crop((0, 240, 1080, 1680)).resize((270, 360), Image.LANCZOS).save(HERE / "build/cover_grid_3x4.png")
    print(HERE / "thumbnail.png")


if __name__ == "__main__":
    main()
