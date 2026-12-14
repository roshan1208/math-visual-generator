"""Textures for the gravity_tunnel reel -> three/public/gtr_*.jpg. Public domain (NASA), fetched once into assets/src/.

  gtr_earth.jpg   NASA Blue Marble Next Generation (cloud-free true colour), 8192 x 4096 equirectangular, via NASA GIBS WMS
  gtr_europe.jpg  the same at ~500 m/px for 12 W - 16 E, 40 - 60 N: the loupe over London -> Paris (10x) stays sharp
   python prep_assets.py
"""
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
HERE = Path(__file__).parent
SRC = HERE / "assets/src"
OUT = HERE.parents[2] / "three/public"
WMS = ("https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?SERVICE=WMS&REQUEST=GetMap&VERSION=1.3.0"
       "&LAYERS=BlueMarble_NextGeneration&STYLES=&CRS=EPSG:4326&FORMAT=image/jpeg")
FILES = {"bmng_8k.jpg": "&BBOX=-90,-180,90,180&WIDTH=8192&HEIGHT=4096",
         "bmng_europe.jpg": "&BBOX=40,-12,60,16&WIDTH=6720&HEIGHT=4800"}
EUROPE = {"lon": [-12.0, 16.0], "lat": [40.0, 60.0]}        # the patch's bounds (the shader blends it in)


def fetch():
    SRC.mkdir(parents=True, exist_ok=True)
    for name, q in FILES.items():
        if not (SRC / name).exists():
            subprocess.run(["curl", "-s", "-m", "600", "-o", str(SRC / name), WMS + q], check=True)


def grade(a):
    """A gentle look: deeper oceans, slightly richer land; the shader does the lighting."""
    x = a.astype(float) / 255
    lum = x @ [0.2126, 0.7152, 0.0722]
    x = lum[..., None] + (x - lum[..., None]) * 1.12
    return (np.clip(x, 0, 1) ** 1.05 * 255).astype(np.uint8)


if __name__ == "__main__":
    fetch()
    for src, dst in [("bmng_8k.jpg", "gtr_earth.jpg"), ("bmng_europe.jpg", "gtr_europe.jpg")]:
        Image.fromarray(grade(np.asarray(Image.open(SRC / src).convert("RGB")))).save(OUT / dst, quality=93)
        print(dst)
