"""Checks for the einstein_tile reel: the slide test itself (recomputed here independently of timeline.py), every number on
screen, what the viewer actually sees at each landing, the seam, the text against the safe zones, and the kit checks.
   python verify.py            (--maths: skip the render checks)
The hat floor is the long video's (et_hats.json, from hat.py's metatile substitutions, checked by ../verify.py).
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import ImageFont
from scipy.spatial import cKDTree

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[2] / "core"))
sys.path.insert(0, str(HERE))
from reel.checks import check, check_format, check_loop, check_loudness, check_onsets, summary, thumb  # noqa: E402
import timeline as T  # noqa: E402

NAME = json.loads((HERE / "reel.json").read_text())["name"]
SHOT = json.loads(T.SHOT_DATA.read_text(encoding="utf-8"))
W, H = 1080, 1920
FR = np.arange(T.N) / T.FPS


# ---- the slide test, from scratch: a k-d tree of (x, y) per pose, no hashing shared with timeline.py ---------------
def pose_of(h):
    a = np.mod(h[:, 2], 2 * np.pi)
    return (np.round(a / (np.pi / 3)).astype(int) % 6) + 6 * h[:, 3].astype(int)


HH = np.array(T.HD["h"]).reshape(-1, 4)
POSE = pose_of(HH)
TREES = {p: cKDTree(HH[POSE == p, :2]) for p in np.unique(POSE)}


def slide(v, rc):
    """(compared, matched) over the tiles within rc of the centre whose shifted copy is also within rc."""
    X = HH[:, :2]
    comp = (np.hypot(*X.T) < rc) & (np.hypot(*(X + v).T) < rc)
    ok = np.zeros(len(X), bool)
    for p, tree in TREES.items():
        m = comp & (POSE == p)
        if m.any():
            dd, _ = tree.query(X[m] + v, distance_upper_bound=0.05)
            ok[np.where(m)[0]] = np.isfinite(dd)
    return int(comp.sum()), int(ok.sum())


def maths():
    check(T.HD["n"] == 54289 and int(HH[:, 3].sum()) == 6912, "the floor is the long video's: 54,289 hats, 6,912 mirrored")
    # 1. the periodic floors snap: every slide lands on a lattice vector, so every traced tile lands on a tile
    ok = True
    for ts, u in T.SLIDES[:4]:
        kind = {1.0: "sq", 2.0: "hex", 3.0: "brick", 3.5: "brick"}[ts]
        g = T.nearest_lattice(kind, np.asarray(u))
        ok &= float(np.hypot(*(g - u))) < 1e-9
        pts = np.array(T.lattice_points(kind, T.F, 30.0))
        tree = cKDTree(np.array(T.lattice_points(kind, T.F, 40.0)))
        dd, _ = tree.query(pts + u)
        ok &= bool(np.all(dd < 2e-3))   # lattice points are stored to 4 decimals
    check(ok, "squares, hexagons and bricks: each slide is a lattice vector, every traced tile lands on a tile (MATCH 100%)")
    # 2. every hat slide on screen: compared/matched recomputed with a k-d tree; the readout shows the same figure
    rows, ok = [], True
    for k, v in enumerate(T.TRIES):
        n, m = slide(v, T.RC)
        pct = round(100 * m / n, 1)
        ok &= pct == SHOT["tries"][k]["pct"] and n == SHOT["tries"][k]["n"] and m < n
        rows.append(f"{pct}%")
    check(ok and all(float(a[:-1]) < float(b[:-1]) for a, b in zip(rows, rows[1:])),
          f"the 8 hat slides (recomputed): {' -> '.join(rows)}, none 100%, each better than the last, readouts agree")
    # 3. no slide at all fits: every shift that could be a period (centre hat -> any hat of its pose, up to 121 units)
    V = T.all_shifts()
    best = 0.0
    for v in V:
        n, m = slide(v, T.RC)
        best = max(best, m / n)
    check(best < 1 and abs(best - SHOT["tries"][-1]["pct"] / 100) < 6e-4,
          f"all {len(V):,} possible slides tested: the best fits {100 * best:.2f}% of the tiles (the reel's last slide), none 100%")
    # 4. the counter ends on the whole check
    n, pct = SHOT["cnt"][int(11.6 * T.FPS)]
    check(n == SHOT["tries"][-1]["n"] and abs(pct - SHOT["tries"][-1]["pct"]) < 0.06,
          f"the check's counter ends at {n:,} tiles checked, {pct:.1f}% (= the best slide over the whole compared floor)")


# ---- what the viewer sees ------------------------------------------------------------------------------------------
def project(pts_world, t):
    pos, look, fov = T.cam_world(t)
    f = look - pos
    f /= np.linalg.norm(f)
    r = np.cross(f, [0, 1, 0])
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    v = pts_world - pos
    z = v @ f
    th = math.tan(math.radians(fov) / 2)
    x = (v @ r) / (z * th * W / H)
    y = (v @ u) / (z * th)
    return (x * 0.5 + 0.5) * W, (-y * 0.5 + 0.5) * H, z


def visible_red():
    """At each landing, red tiles show inside the picture's clear area (not under the text, not in the safe zones)."""
    tr = HH[T.TRACED]
    out = []
    for k, v in enumerate(T.TRIES):
        comp, m = T.matches(v)
        red = comp & ~m
        X = tr[red, :2] + v
        px, py, z = project(np.c_[X[:, 0], np.full(len(X), 0.17), -X[:, 1]], T.TRIES_T[k] + 0.1)
        inside = (z > 0) & (px > 40) & (px < W - 140) & (py > 520) & (py < 1220)
        out.append(int(inside.sum()))
    check(min(out) >= 3, f"red 'doesn't fit' tiles in the clear part of the picture at each landing: {out}")


def seam():
    a, b = np.array(T.camera(0.0)), np.array(T.camera(T.DUR - 1e-9))
    e = 1e-4
    va = (np.array(T.camera(e)) - np.array(T.camera(0.0))) / e
    vb = (np.array(T.camera(T.DUR - 1e-9)) - np.array(T.camera(T.DUR - e))) / e
    check(np.abs(a - b).max() < 1e-6 and np.abs(va - vb).max() < 1e-3,
          f"camera: same pose and the same drift/push on both sides of the seam ({np.round(va, 3).tolist()})")
    u0, u1 = T.glass_u(0.0), T.glass_u(T.DUR - 1e-9)
    rep = lambda u: u - T.nearest_lattice("sq", u)   # offsets one whole tile apart look the same
    du0 = (T.glass_u(e) - T.glass_u(0.0)) / e
    du1 = (T.glass_u(T.DUR - 1e-9) - T.glass_u(T.DUR - e)) / e
    g0, g1 = T.glass_g(0.0), T.glass_g(T.DUR - 1e-9)
    dg0, dg1 = (T.glass_g(e) - g0) / e, (g1 - T.glass_g(T.DUR - e)) / e
    check(np.abs(rep(u0 - u1)).max() < 1e-6 and np.abs(du0 - du1).max() < 1e-3 and abs(g0 - g1) < 1e-6 and abs(dg0 - dg1) < 1e-2,
          f"glass: the square tracing sits at the same offset (mod one tile) and height, moving the same way, across the seam")
    tx = T.TXT
    seam_ok = [k for k in ("main", "sq")]
    late = {k: v[1] for k, v in tx.items() if k not in seam_ok}
    check(max(late.values()) + 0.3 < T.DUR - 1.0 and tx["main"][0] > T.T_GLINT[0],
          f"every overlay but frame 0's line and floor label is gone by {max(late.values()) + 0.3:.2f} s; "
          f"'Find where it repeats' traces on at {tx['main'][0]} s, after the floor is squares again")
    check(len("Find where it repeats".split()) <= 5 and len("It never repeats. Ever.".split()) <= 6,
          "frame 0's line is 4 words; the payoff caption is 4 words")


def layout():
    """No text in the top 220 px, the bottom 420 px or the right 140 px (real fonts, the tsx's sizes and positions)."""
    bask = lambda s: ImageFont.truetype(str(T.ROOT / "three/public/et_bask.ttf"), s)
    tah = lambda s: ImageFont.truetype(str(T.ROOT / "three/public/et_tahomab.ttf"), s)
    X = 470
    lines = [("Find where it repeats", bask(100), 330), ("Slide the tracing until it fits again", tah(34), 440),
             ("HEXAGONS", tah(30), 1250), ("MATCH", tah(26), 1305), ("100%", tah(92), 1378), ("88.0%", tah(92), 1378),
             ("21,954 tiles checked", tah(30), 1462), ("It never repeats.", bask(100), 330), ("Ever.", bask(100), 450),
             ("Who found it?", bask(88), 330), ("A retired print technician.", bask(58), 440), ("Full video", tah(38), 530)]
    bad = []
    for txt, f, y in lines:
        l, tp, rr, b = f.getbbox(txt)
        w, h = (rr - l) * 1.08, (b - tp) * 1.1
        if X - w / 2 < 0 or X + w / 2 > W - 140 or y - h / 2 < 220 or y + h / 2 > H - 420:
            bad.append((txt, round(X - w / 2), round(X + w / 2), round(y - h / 2), round(y + h / 2)))
    # the mirror label follows a teal tile: check every frame it shows
    d = T.HD
    mir = [i for i in range(d["n"]) if HH[i, 3] and np.hypot(*HH[i, :2]) < 12]
    look5 = T.cam_world(5.0)[1]
    cen = np.array(d["outline"]).mean(0) * d["s"] * [1, -1]
    best = None
    for i in mir:
        x, y, a = HH[i, :3]
        cx, cy = x + math.cos(a) * cen[0] - math.sin(a) * cen[1], y + math.sin(a) * cen[0] + math.cos(a) * cen[1]
        dd = math.hypot(cx - (look5[0] - 1.5), -cy - (look5[2] - 2.5))
        if best is None or dd < best[0]:
            best = (dd, cx, cy)
    f = tah(32)
    l, tp, rr, b = f.getbbox("mirror image")
    a0, a1 = T.TXT["mirror"]
    for t in FR[(FR >= a0) & (FR <= a1 + 0.3)]:
        px, py, _ = project(np.array([[best[1], 0.16, -best[2]]]), t)
        cx, cy = px[0] + 150, py[0] - 70
        if cx - (rr - l) / 2 < 0 or cx + (rr - l) / 2 > W - 140 or cy < 240 or cy > H - 440 or px[0] > W - 140:
            bad.append(("mirror label", round(t, 2), round(cx), round(cy)))
            break
    check(not bad, "text clears the safe zones (top 220, bottom 420, right 140 px)" + (f"; outside: {bad}" if bad else ""))


def kit():
    cuts = json.loads((HERE / "cuts.json").read_text())
    check(cuts["cuts"] == [t for t, _ in T.events()], f"cuts.json = the timeline's {len(cuts['cuts'])} beat events")
    off = [t for t in cuts["cuts"] if abs(t / (T.BEAT / 4) - round(t / (T.BEAT / 4))) > 1e-9]
    check(not off, "every cut sits on the 120 BPM grid (16ths)" + (f"; off: {off}" if off else ""))
    check_onsets(HERE / "build/audio_a.wav", cuts["cuts"], roll=0.25)
    check_onsets(HERE / "build/audio_b.wav", cuts["cuts"], roll=0.25)
    for f, lufs in ((HERE / f"{NAME}.mp4", -14), (HERE / f"{NAME}_trendsync.mp4", -24)):
        check_format(f)
        check_loudness(f, lufs)
        check_loop(f)
    print("     frame 0 at feed size:", thumb(HERE / f"{NAME}.mp4", HERE / "build/thumb_200.png"))


if __name__ == "__main__":
    maths()
    visible_red()
    seam()
    layout()
    if "--maths" not in sys.argv:
        kit()
    sys.exit(0 if summary() else 1)
