"""antipodes reel: bake the country masks and every number the reel shows, from Natural Earth 1:50m (public domain).

Out:
  three/public/ap_reel_mask.png        4096x2048 equirectangular RGB: R land, G contiguous US (lower 48), B China + Argentina
  three/src/shots/data/antipodes_reel.json   the facts (verify.py recomputes them independently)
Antipode of (lat, lon) = (-lat, lon + 180).  Pixel areas are weighted by cos(lat).
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]                       # Math_visual_generator/
NE = ROOT / "assets/src/ne"
W, H = 4096, 2048
SS = 2                                       # supersample for anti-aliased edges


def polys(geom):
    if geom["type"] == "Polygon":
        return [geom["coordinates"]]
    return geom["coordinates"]


def raster(rings_list):
    im = Image.new("L", (W * SS, H * SS), 0)
    d = ImageDraw.Draw(im)
    for rings in rings_list:
        for i, ring in enumerate(rings):
            pts = [((lo + 180) / 360 * W * SS, (90 - la) / 180 * H * SS) for lo, la in ring]
            d.polygon(pts, fill=255 if i == 0 else 0)
    return im.resize((W, H), Image.LANCZOS)


def lower48(rings):
    a = np.array(rings[0])
    lo, la = a[:, 0].mean(), a[:, 1].mean()
    return -126 < lo < -66 and 24 < la < 50


def main():
    countries = json.loads((NE / "ne_50m_admin_0_countries.geojson").read_text(encoding="utf-8"))["features"]
    land = json.loads((NE / "ne_50m_land.geojson").read_text(encoding="utf-8"))["features"]
    by = {f["properties"]["ADMIN"]: f for f in countries}
    land_p = [p for f in land for p in polys(f["geometry"])]
    us_p = [p for p in polys(by["United States of America"]["geometry"]) if lower48(p)]
    cn_p = polys(by["China"]["geometry"])
    ar_p = polys(by["Argentina"]["geometry"])

    L = np.asarray(raster(land_p), dtype=np.float32) / 255
    US = np.asarray(raster(us_p), dtype=np.float32) / 255
    CN = np.asarray(raster(cn_p), dtype=np.float32) / 255
    AR = np.asarray(raster(ar_p), dtype=np.float32) / 255
    L = np.maximum(L, np.maximum(US, np.maximum(CN, AR)))   # country edges and the land layer agree
    rgb = np.stack([L, US, np.maximum(CN, AR)], -1)
    out = ROOT / "three/public/ap_reel_mask.png"
    Image.fromarray((rgb * 255 + 0.5).astype(np.uint8), "RGB").save(out, optimize=True)

    # ---- facts ----
    lat = 90 - (np.arange(H) + 0.5) / H * 180
    wgt = np.cos(np.radians(lat))[:, None] * np.ones((1, W))
    anti = lambda a: np.roll(a[::-1, :], W // 2, axis=1)    # value at each pixel's antipode
    Lb, USb, CNb, ARb = L > 0.5, US > 0.5, CN > 0.5, AR > 0.5
    La = anti(Lb)
    land_area = (wgt * Lb).sum()
    both = (wgt * (Lb & La)).sum()
    facts = {
        "source": "Natural Earth 1:50m admin-0 countries + land (public domain), rasterized 4096x2048",
        "land_share_of_surface": float(land_area / wgt.sum()),
        "land_on_land_share_of_land": float(both / land_area),
        "land_on_land_share_of_surface": float(both / wgt.sum()),
        "us48_to_ocean_share": float((wgt * (USb & ~La)).sum() / (wgt * USb).sum()),
        "china_to_land_share": float((wgt * (CNb & La)).sum() / (wgt * CNb).sum()),
        "china_to_argentina_share": float((wgt * (CNb & anti(ARb))).sum() / (wgt * CNb).sum()),
        "argentina_to_china_share": float((wgt * (ARb & anti(CNb))).sum() / (wgt * ARb).sum()),
    }
    px = lambda la_, lo_: (min(H - 1, int((90 - la_) / 180 * H)), min(W - 1, int((lo_ + 180) / 360 * W)))
    cities = {"kansas": (39.8283, -98.5795), "beijing": (39.9042, 116.4074), "shanghai": (31.2304, 121.4737),
              "madrid": (40.4168, -3.7038), "nyc": (40.7128, -74.006), "la": (34.0522, -118.2437),
              "london": (51.5074, -0.1278), "delhi": (28.6139, 77.209), "mumbai": (19.076, 72.8777)}
    facts["cities"] = {}
    for k, (la_, lo_) in cities.items():
        ala, alo = -la_, (lo_ + 360) % 360 - 180
        r, c = px(ala, alo)
        facts["cities"][k] = {"lat": la_, "lon": lo_, "anti": [ala, alo], "anti_land": bool(Lb[r, c]),
                              "anti_argentina": bool(ARb[r, c])}
    # great-circle distance from the US dig's exit (Kansas' antipode) to Beijing
    def gc(a, b):
        (p1, l1), (p2, l2) = np.radians(a), np.radians(b)
        return 6371.0 * np.arccos(np.clip(np.sin(p1) * np.sin(p2) + np.cos(p1) * np.cos(p2) * np.cos(l1 - l2), -1, 1))
    facts["exit_to_beijing_km"] = float(gc(facts["cities"]["kansas"]["anti"], cities["beijing"]))
    facts["diameter_km"] = 2 * 6371.0
    data = ROOT / "three/src/shots/data/antipodes_reel.json"
    data.write_text(json.dumps(facts, indent=1))
    print(json.dumps(facts, indent=1))


if __name__ == "__main__":
    main()
