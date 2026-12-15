"""Validation image: predicted shadow edge (b = sqrt 27, static observer at the frame's camera radius) over a beauty frame."""
import math, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, __file__.rsplit('\\', 1)[0].rsplit('/', 1)[0])
from checks import cam, W, H, BC
src, t, out, meas = sys.argv[1], float(sys.argv[2]), sys.argv[3], float(sys.argv[4])
r, az, th, fov = cam(t)
f = (H / 2) / math.tan(math.radians(fov / 2))
rp = f * math.tan(math.asin(BC * math.sqrt(1 - 2 / r) / r))
im = Image.open(src).convert('RGB'); d = ImageDraw.Draw(im)
cx, cy = (W - 1) / 2, (H - 1) / 2
for k in range(180):                                    # dashed circle
    if k % 2: continue
    a0, a1 = 2 * k, 2 * k + 2
    d.arc([cx - rp, cy - rp, cx + rp, cy + rp], a0, a1, fill=(0, 230, 255), width=2)
fnt = ImageFont.truetype('arial.ttf', 26)
d.text((40, 40), f"dashed: predicted shadow edge  b_c = sqrt(27) = {BC:.4f} M  ->  {rp:.2f} px  (camera r = {r:.1f} M, FOV {fov:.0f} deg)", fill=(0, 230, 255), font=fnt)
d.text((40, 80), f"measured from 16-spp capture mask: b = {meas:.5f} M  (error {100*(meas/BC-1):+.4f} %)", fill=(0, 230, 255), font=fnt)
im.save(out)
