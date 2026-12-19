"""tv_4k assets from the real 4K frame (real/tv_frame_4k.png, 3840x2160; credits.json).

    python videos/tv_4k/prep_assets.py

- three/public/tv4k_frame.jpg: the TV's picture for the 3D room.
- three/public/tv4k_px.png: a 48x27-pixel patch at native 4K pixels (magnifier, net far end), nearest-filtered in 3D.
- assets/sw_*.png: the switch_off proof. "Eye" = the frame resampled to the eye's limit as seen from the sofa
  (94 per degree; the 4K screen delivers 151 per degree there, so 3840 -> 2391 px wide, Lanczos = a proper low-pass),
  then shown back at 4K size. "Rebuilt" = the frame rebuilt from 2391x1345 pixels (39% of the pixels).
  Raw crops differ up close; eye crops are compared numerically and the result is printed (and saved to
  assets/sw_stats.json for the on-screen claim).
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image

V = Path(__file__).resolve().parent
PUB = V.parents[1] / "three" / "public"
A = V / "assets"
A.mkdir(exist_ok=True)

W4, H4 = 3840, 2160
PPD_4K = 9 * 0.3048 * np.pi / 180 / (55 * 0.0254 * 16 / 337 ** 0.5 / W4)   # 151.0: 4K pixels per degree from 9 ft (verify.py)
EYE_W = int(W4 * 94 / PPD_4K + 0.5)        # 2391
EYE_H = int(EYE_W * 9 / 16 + 0.5)          # 1345
PX = (2268, 1110)                       # patch centre in 4K pixels: the red house's windows and shutters
CROP = (2120, 1010, 2120 + 400, 1010 + 225)   # proof crop (400x225 native pixels), same area


def lanczos(im, size):
    return im.resize(size, Image.LANCZOS)


def main():
    f = Image.open(V / "real" / "tv_frame_4k.png").convert("RGB")
    assert f.size == (W4, H4), f.size
    f.save(PUB / "tv4k_frame.jpg", quality=93)
    x0, y0 = PX[0] - 24, PX[1] - 13
    patch = f.crop((x0, y0, x0 + 48, y0 + 27))
    patch.save(PUB / "tv4k_px.png")
    avg = np.asarray(f.resize((64, 36), Image.BOX), np.float32).reshape(-1, 3).mean(0)
    (PUB / "tv4k_px.json").write_text(json.dumps({"w": 48, "h": 27, "centre": PX, "rgb": np.asarray(patch).reshape(-1, 3).tolist(),
                                                 "frame_avg": [round(float(v)) for v in avg]}), encoding="utf-8")

    rebuilt = lanczos(lanczos(f, (EYE_W, EYE_H)), (W4, H4))
    eye = lambda im: lanczos(lanczos(im, (EYE_W, EYE_H)), (W4, H4))
    e4, er = eye(f), eye(rebuilt)
    for name, im in [("raw4k", f), ("rawrebuilt", rebuilt), ("eye4k", e4), ("eyerebuilt", er)]:
        im.crop(CROP).save(A / f"sw_{name}.png")

    def diff(a, b):
        a, b = np.asarray(a.crop(CROP), np.float32), np.asarray(b.crop(CROP), np.float32)
        d = np.abs(a - b)
        return {"mean_abs_0_255": round(float(d.mean()), 3), "p99_abs": round(float(np.percentile(d, 99)), 2),
                "psnr_db": round(float(10 * np.log10(255 ** 2 / max(1e-9, (d ** 2).mean()))), 1)}

    stats = {"eye_px": [EYE_W, EYE_H], "kept_share": round(EYE_W * EYE_H / (W4 * H4), 4), "crop": CROP,
             "raw_4k_vs_rebuilt": diff(f, rebuilt), "eye_4k_vs_eye_rebuilt": diff(e4, er)}
    (A / "sw_stats.json").write_text(json.dumps(stats, indent=1), encoding="utf-8")
    print(json.dumps(stats, indent=1))


if __name__ == "__main__":
    main()
