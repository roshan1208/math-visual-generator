"""antipodes reel: check every number on screen and in UPLOAD.md, independently of bake.py, plus the kit checks.

Maths re-rasterizes Natural Earth 1:50m (public domain) at a different resolution (3600x1800) and with a different
antipode method (explicit (-lat, lon+180) lookup per pixel), so it does not just re-read bake.py's output.
Run: python verify.py [--maths]
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "core"))
sys.stdout.reconfigure(encoding="utf-8")
from reel.checks import check, check_format, check_loudness, check_onsets, check_safe, summary, thumb  # noqa: E402

NAME = "antipodes_reel"
SPEC = json.loads((HERE / "shots.json").read_text(encoding="utf-8"))
EV = {n: t for t, n in SPEC["events"]}
DUR = SPEC["dur"]
BAKED = json.loads((ROOT / "three/src/shots/data/antipodes_reel.json").read_text())
NE = ROOT / "assets/src/ne"
W, H = 3600, 1800
RE = 6371.0


def mask(geoms):
    im = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(im)
    for g in geoms:
        for rings in ([g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]):
            for i, ring in enumerate(rings):
                d.polygon([((lo + 180) / 360 * W, (90 - la) / 180 * H) for lo, la in ring], fill=255 if i == 0 else 0)
    return np.asarray(im) > 127


def lower48(geom):
    keep = []
    for rings in geom["coordinates"]:
        a = np.array(rings[0])
        if -126 < a[:, 0].mean() < -66 and 24 < a[:, 1].mean() < 50:
            keep.append(rings)
    return {"type": "MultiPolygon", "coordinates": keep}


def maths():
    feats = json.loads((NE / "ne_50m_admin_0_countries.geojson").read_text(encoding="utf-8"))["features"]
    by = {f["properties"]["ADMIN"]: f["geometry"] for f in feats}
    land = mask([f["geometry"] for f in json.loads((NE / "ne_50m_land.geojson").read_text(encoding="utf-8"))["features"]])
    us, cn, ar = mask([lower48(by["United States of America"])]), mask([by["China"]]), mask([by["Argentina"]])
    lat = 90 - (np.arange(H) + 0.5) / H * 180
    lon = -180 + (np.arange(W) + 0.5) / W * 360
    # explicit antipode index for every pixel: row of -lat, column of lon + 180
    ar_rows = np.clip(((90 - (-lat)) / 180 * H).astype(int), 0, H - 1)
    ar_cols = np.clip((((lon + 360) % 360 - 180 + 180) / 360 * W).astype(int), 0, W - 1)
    anti = lambda m: m[ar_rows[:, None], ar_cols[None, :]]
    w = np.cos(np.radians(lat))[:, None] * np.ones((1, W))
    share = lambda a, b: float((w * (a & b)).sum() / (w * a).sum())
    land_a = anti(land)

    s = 1 - share(us, land_a)
    check(s > 0.999, f"lower-48 US -> ocean: {s:.4%} of its area ('NOPE. INDIAN OCEAN.'; rest = rasterized coastline)")
    ind = (lon[None, :] > 20) & (lon[None, :] < 147) & (lat[:, None] < 30)
    s_ind = share(us, anti(ind) & ~land_a)
    check(s_ind > 0.99, f"...and that ocean is the Indian Ocean box (20-147 E, south of 30 N): {s_ind:.2%}")
    s = share(ar, anti(cn))
    check(s > 0.70, f"Argentina -> China: {s:.1%} of Argentina ('ARGENTINA → CHINA.'; baked {BAKED['argentina_to_china_share']:.1%})")
    s2 = share(cn, anti(ar))
    print(f"INFO caveat for the description: only {s2:.0%} of China comes out in Argentina; {share(cn, land_a):.0%} of China is opposite any land")
    lol = share(land, land_a)
    bl = BAKED['land_on_land_share_of_land']
    check(all(6.5 < 1 / x < 7.6 for x in (lol, bl)), f"land opposite land: {lol:.2%} (3600 px) / {bl:.2%} (4096 px) of land = 1 in {1 / lol:.1f} / {1 / bl:.1f} -> on screen 'ONLY 1 IN 7 HITS LAND.'")
    print(f"INFO land-on-land is {lol * (w * land).sum() / w.sum():.1%} of Earth's surface (Wikipedia, citing antipodes maps: ~15% of land, ~4.4% of surface)")

    # cities (pins and ready replies)
    def at(m, la, lo):
        return bool(m[min(H - 1, int((90 - la) / 180 * H)), min(W - 1, int((lo + 180) / 360 * W))])
    bj = (39.9042, 116.4074)
    check(at(ar, -bj[0], bj[1] - 180), f"Beijing's antipode ({-bj[0]:.1f}, {bj[1] - 180:.1f}) is in Argentina")
    for k, c in BAKED["cities"].items():
        la, lo = c["anti"]
        check(at(land, la, lo) == c["anti_land"], f"ready reply {k}: antipode ({la:.1f}, {lo:.1f}) {'land' if c['anti_land'] else 'ocean'}")

    # numbers on screen
    check(2 * RE == 12742 and BAKED["diameter_km"] == 12742, "counter ends at 12,742 km (2 x 6,371 km mean radius)")
    p1, p2 = np.radians([-39.8283, 81.4205]), np.radians([39.9042, 116.4074])
    gc = RE * math.acos(math.sin(p1[0]) * math.sin(p2[0]) + math.cos(p1[0]) * math.cos(p2[0]) * math.cos(p1[1] - p2[1]))
    check(abs(round(gc / 50) * 50 - 9550) < 1, f"Kansas' exit to Beijing {gc:,.0f} km -> tag '9,550 km away'")
    check(abs(1221.5 / RE - 0.1917) < 1e-3 and abs(3480 / RE - 0.5462) < 1e-3, "core drawn to scale: inner 1,221.5 km, outer 3,480 km (PREM)")


def ending():
    pay, held = EV["china"], EV["unroll"] - EV["china"]
    check(0.55 <= pay / DUR <= 0.8 and held >= 2.0, f"payoff at {pay} s ({pay / DUR:.0%}), held {held:.1f} s")
    words = "ARGENTINA → CHINA.".replace("→", "").split()
    check(len(words) <= 5, f"answer caption is {len(words)} big words")
    import soundfile as sf
    f = HERE / "build/audio_b.wav"
    if not f.exists():
        print("INFO no audio yet"); return
    x, sr = sf.read(f)
    x = x.mean(1) if x.ndim > 1 else x
    db = lambda a, b: 20 * math.log10(np.sqrt((x[int(a * sr):int(b * sr)] ** 2).mean()) + 1e-12)
    body, last = db(2, 10), db(DUR - 1, DUR)
    peak = max(db(t, t + 0.5) for t in np.arange(0, DUR - 0.5, 0.25))
    check(abs(db(pay, pay + 0.5) - peak) < 1.0, f"the strike at {pay} s is the loudest moment ({db(pay, pay + 0.5):.1f} vs peak {peak:.1f} dB)")
    check(last >= body - 1.0, f"the last second ({last:.1f} dB) is not below the build-up ({body:.1f} dB): no fade")


def kit():
    cuts = json.loads((HERE / "cuts.json").read_text())
    check(cuts["cuts"] == [t for t, _ in SPEC["events"]], f"cuts.json = the spec's {len(cuts['cuts'])} beat events")
    check_onsets(HERE / "build/audio_a.wav", cuts["cuts"], roll=0.5)
    check_onsets(HERE / "build/audio_b.wav", cuts["cuts"], roll=0.5)
    f = HERE / f"{NAME}.mp4"
    if f.exists():
        check_format(f, hi=35.0)
    else:
        f = HERE / "build/preview_480p.mp4"
        print(f"INFO no HD export yet; checking the draft {f.name}")
        check_format(f, w=540, h=960, hi=35.0)
    check_loudness(f, -14)
    print("INFO loop: answer -> bet hard cut (the held map -> frame 0's 'DIG DOWN… CHINA?'); seamless check not applicable")
    # scenery that runs off the right edge: the needle's shaft during the digs (y ~600-950), the unrolled map's east edge
    # (y ~1200-1260 while flat) and, after the push-in, the map's top and bottom edges crossing the strip (y ~555-590 as the push-in continues, ~1305). No text, tag or
    # counter is placed at x > 940 (pins are left-anchored), so this band only exempts scenery.
    check_safe(f, scenery=((540, 1330),))
    print("     frame 0 at feed size:", thumb(f, HERE / "build/thumb_200.png"))


if __name__ == "__main__":
    maths()
    ending()
    if "--maths" not in sys.argv:
        kit()
    sys.exit(0 if summary() else 1)
