"""New eye-catching thumbnails for screen_yellow: CC0 lemon + loupe showing only red/green subpixels."""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage as ndi

SRC, OUT = sys.argv[1], sys.argv[2]
W, H = 1280, 720
F = "C:/Windows/Fonts/"


def lemon_rgba():
    im = Image.open(SRC).convert("RGB")
    a = np.asarray(im).astype(np.float32)
    # white background: low saturation + bright; the lemon is strongly yellow (high R,G, low B)
    sat = a.max(2) - a.min(2)
    m = sat > 60
    m = ndi.binary_opening(m, iterations=3)
    lab, n = ndi.label(m)
    m = lab == (np.bincount(lab.ravel())[1:].argmax() + 1)
    m = ndi.binary_fill_holes(m)
    alpha = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))
    out = im.copy()
    out.putalpha(alpha)
    return out.crop(out.getbbox())


def background():
    y, x = np.mgrid[0:H, 0:W]
    bg = np.zeros((H, W, 3), np.float32) + [10, 10, 14]
    return bg


def glow(img, radius, gain):
    b = np.asarray(img.filter(ImageFilter.GaussianBlur(radius))).astype(np.float32)
    return b * gain


def subpixels(size, cell):
    """Square patch of a stripe-RGB screen showing pure yellow: R on, G on, B off."""
    im = Image.new("RGB", (size, size), (4, 4, 6))
    d = ImageDraw.Draw(im)
    sw, gap = cell / 3, cell * 0.06
    for cy in range(-1, size // cell + 2):
        for cx in range(-1, size // cell + 2):
            x0, y0 = cx * cell, cy * cell
            for k, col in enumerate([(255, 40, 30), (40, 255, 50), (10, 14, 40)]):
                d.rounded_rectangle([x0 + k * sw + gap, y0 + gap, x0 + (k + 1) * sw - gap, y0 + cell - gap * 2],
                                    radius=int(sw * 0.25), fill=col)
    a = np.asarray(im).astype(np.float32)
    a = a + glow(im, cell * 0.12, 0.9) + glow(im, cell * 0.4, 0.5)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def lens(base, cx, cy, r, cell, ring=16):
    patch = subpixels(2 * r, cell)
    mask = Image.new("L", (2 * r, 2 * r), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, 2 * r - 1, 2 * r - 1], fill=255)
    # dark drop shadow
    sh = Image.new("L", base.size, 0)
    ImageDraw.Draw(sh).ellipse([cx - r - ring + 14, cy - r - ring + 20, cx + r + ring + 14, cy + r + ring + 20], fill=190)
    base.paste(Image.new("RGB", base.size, (0, 0, 0)), (0, 0), sh.filter(ImageFilter.GaussianBlur(18)))
    base.paste(patch, (cx - r, cy - r), mask)
    d = ImageDraw.Draw(base)
    # metal ring: a few concentric strokes from dark to light
    for i, c in enumerate([(60, 60, 66), (200, 200, 210), (245, 245, 250), (150, 150, 160), (40, 40, 46)]):
        w = ring - i * 3
        d.ellipse([cx - r - w, cy - r - w, cx + r + w, cy + r + w], outline=c, width=4)
    # glass glint
    gl = Image.new("L", base.size, 0)
    ImageDraw.Draw(gl).arc([cx - r + 18, cy - r + 18, cx + r - 18, cy + r - 18], 200, 250, fill=150, width=10)
    base.paste(Image.new("RGB", base.size, (255, 255, 255)), (0, 0), gl.filter(ImageFilter.GaussianBlur(3)))


def handle(base, cx, cy, r, ang_deg, length=230, width=46):
    import math
    a = math.radians(ang_deg)
    x0, y0 = cx + (r + 14) * math.cos(a), cy + (r + 14) * math.sin(a)
    x1, y1 = cx + (r + 14 + length) * math.cos(a), cy + (r + 14 + length) * math.sin(a)
    d = ImageDraw.Draw(base)
    d.line([x0 + 10, y0 + 16, x1 + 10, y1 + 16], fill=(0, 0, 0), width=width)
    d.line([x0, y0, x1, y1], fill=(28, 28, 32), width=width)
    d.line([x0, y0, x1, y1], fill=(70, 70, 78), width=width - 18)
    d.line([x0, y0, x0 + 40 * math.cos(a), y0 + 40 * math.sin(a)], fill=(210, 210, 220), width=width)


def text(base, lines, x, y, anchor="la", stroke=8):
    d = ImageDraw.Draw(base)
    for s, size, col, font in lines:
        f = ImageFont.truetype(F + font, size)
        d.text((x, y), s, font=f, fill=col, stroke_width=stroke, stroke_fill=(0, 0, 0), anchor=anchor)
        y += int(size * 1.0)


def yellow_halo(base, lem, pos, gain=0.55):
    halo = Image.new("RGB", base.size, (0, 0, 0))
    halo.paste(Image.new("RGB", lem.size, (255, 200, 0)), pos, lem.split()[3])
    a = np.asarray(base).astype(np.float32) + glow(halo, 60, gain)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


lem = lemon_rgba()
YEL = (255, 222, 0)

# C: lemon + loupe; "NOT YELLOW"
base = Image.fromarray(background().astype(np.uint8))
L = lem.resize((int(lem.width * 640 / lem.height), 640), Image.LANCZOS)
pos = (-60, 50)
base = yellow_halo(base, L, pos)
base.paste(L, pos, L)
cx, cy, r = 380, 330, 175
handle(base, cx, cy, r, 125)
lens(base, cx, cy, r, 92)
text(base, [("IT'S", 120, (255, 255, 255), "impact.ttf"), ("NOT", 175, (255, 255, 255), "impact.ttf"),
            ("YELLOW", 175, YEL, "impact.ttf")], 1235, 60, anchor="ra")
base.save(OUT + "/thumbnail_C.jpg", quality=94)

# D: split — sharp yellow lemon left, extreme macro right, big "= " between; text "ZOOM IN"
base = Image.fromarray(background().astype(np.uint8))
L = lem.resize((int(lem.width * 520 / lem.height), 520), Image.LANCZOS)
pos = (20, 150)
base = yellow_halo(base, L, pos, 0.45)
base.paste(L, pos, L)
cx, cy, r = 960, 420, 270
sx, sy, sr = 300, 430, 46
d = ImageDraw.Draw(base)
for (a, b) in [((sx, sy - sr), (cx, cy - r)), ((sx, sy + sr), (cx, cy + r))]:
    d.line([a, b], fill=(0, 0, 0), width=12); d.line([a, b], fill=(255, 255, 255), width=5)
d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], outline=(0, 0, 0), width=12)
d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], outline=(255, 255, 255), width=6)
lens(base, cx, cy, r, 150, ring=18)
d = ImageDraw.Draw(base)
text(base, [("ZOOM IN: NO YELLOW", 118, (255, 255, 255), "impact.ttf")], W // 2, 8, anchor="ma")
f =ImageFont.truetype(F + "impact.ttf", 118)
full = "ZOOM IN: NO YELLOW"
tw = d.textlength(full, font=f)
x0 = W / 2 - tw / 2 + d.textlength("ZOOM IN: NO ", font=f)
d.text((x0, 8), "YELLOW", font=f, fill=YEL, stroke_width=8, stroke_fill=(0, 0, 0))
base.save(OUT + "/thumbnail_D.jpg", quality=94)

prev = Image.new("RGB", (1280 + 340, 720 * 2), (24, 24, 28))
for i, n in enumerate("CD"):
    t = Image.open(OUT + f"/thumbnail_{n}.jpg")
    prev.paste(t, (0, i * 720))
    prev.paste(t.resize((320, 180)), (1290, i * 720 + 20))
prev.save(OUT + "/thumbs_new_preview.png")
