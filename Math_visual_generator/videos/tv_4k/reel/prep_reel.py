"""tv_4k reel assets (from the long video's real 4K frame, real/tv_frame_4k.png; credits.json).

    python videos/tv_4k/reel/prep_reel.py

- three/public/tv4k_rebuilt.jpg: the frame rebuilt from 2391x1345 pixels (the eye's limit from 9 ft; 39% of the
  pixels, "delete 6 in 10"), Lanczos down and back up to 3840x2160 exactly as prep_assets.py's switch_off proof.
- three/public/tv4k_px_rebuilt.json: the same 48x27 patch as tv4k_px.json, cut from the rebuilt frame, so the lens
  shows the real rebuilt pixels (not a drawn blur).
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image

R = Path(__file__).resolve().parent
V = R.parent
PUB = V.parents[1] / "three" / "public"
W4, H4 = 3840, 2160
PPD_4K = 9 * 0.3048 * np.pi / 180 / (55 * 0.0254 * 16 / 337 ** 0.5 / W4)   # 151.0 (verify.py)
EYE_W = int(W4 * 94 / PPD_4K + 0.5)        # 2391
EYE_H = int(EYE_W * 9 / 16 + 0.5)          # 1345


def main():
    f = Image.open(V / "real" / "tv_frame_4k.png").convert("RGB")
    rebuilt = f.resize((EYE_W, EYE_H), Image.LANCZOS).resize((W4, H4), Image.LANCZOS)
    rebuilt.save(PUB / "tv4k_rebuilt.jpg", quality=93)
    px = json.loads((PUB / "tv4k_px.json").read_text(encoding="utf-8"))
    cx, cy = px["centre"]
    x0, y0 = cx - 24, cy - 13
    patch = np.asarray(rebuilt.crop((x0, y0, x0 + 48, y0 + 27))).reshape(-1, 3)
    raw = np.asarray(f.crop((x0, y0, x0 + 48, y0 + 27))).reshape(-1, 3)
    assert raw.tolist() == px["rgb"], "tv4k_px.json is out of date: run videos/tv_4k/prep_assets.py"
    out = dict(px, rgb=patch.tolist())
    (PUB / "tv4k_px_rebuilt.json").write_text(json.dumps(out), encoding="utf-8")
    d = np.abs(patch.astype(float) - raw)
    print(f"rebuilt {EYE_W}x{EYE_H} = {EYE_W * EYE_H / (W4 * H4):.1%} of the pixels; lens patch mean diff {d.mean():.1f}/255")


if __name__ == "__main__":
    main()
