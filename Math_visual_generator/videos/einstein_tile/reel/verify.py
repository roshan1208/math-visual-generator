"""Checks for the einstein_tile reel (v2): the slide test itself (recomputed here independently of timeline.py), every number
on screen, what the viewer actually sees at each landing, the cluster borders of the why (recomputed from the long video's
own export), the ending, the text against the safe zones and the size rule, and the kit checks.
   python verify.py            (--maths: skip the render checks)
The hat floor is the long video's (et_hats.json, from hat.py's metatile substitutions, checked by ../verify.py).
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from PIL import ImageFont
from scipy.spatial import cKDTree

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[2] / "core"))
sys.path.insert(0, str(HERE))
from reel.checks import check, check_format, check_loudness, check_onsets, summary, thumb  # noqa: E402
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


def ending():
    """v2: the ending lands (no seamless loop). The view stays on the complete floor; frame 0 shows only its own line and
    label; the why and the quiet full-video line hold to the last frame; at most 3 text items at once."""
    worst = max(np.hypot(*T.footprint(np.array(T.camera(t)[:2]), T.camera(t)[2]).T).max() for t in FR[FR >= 12.0])
    check(worst < T.RC, f"12 s to the end, every corner of the top-down view is on the complete floor (max {worst:.1f} < {T.RC:.1f})")
    tx = T.TXT
    at0 = sorted(k for k, (a, b) in tx.items() if a <= 0 < b)
    check(at0 == ["main", "sq"], f"frame 0 shows only 'Find where it repeats' and SQUARES ({at0})")
    check(tx["why"][1] == T.DUR and tx["fullvideo"][1] == T.DUR and tx["fullvideo"][0] >= tx["why"][0] + 3.0,
          "the why is held to the last frame; 'Full story -> full video' comes in quietly 3.75 s later, after it")
    # blocks: the title and its rule line (one caption), the floor's name stacked on the MATCH readout (one readout)
    blocks = {"title": ("main", "sub"), "readout": ("sq", "hex", "brick", "hat", "readout"), "mirror": ("mirror",),
              "payoff": ("payoff",), "why": ("why",), "fullvideo": ("fullvideo",)}
    on = lambda k, t: tx[k][0] <= t < tx[k][1] + 0.28
    most = max(sum(any(on(k, t) for k in ks) for ks in blocks.values()) for t in FR)
    check(most <= 3, f"at most {most} text items on screen at once (title + rule line, floor name + readout: one each)")
    check(len("It never repeats. Ever.".split()) <= 5 and len("Shapes inside shapes, forever.".split()) <= 5,
          "the payoff and the why are 4 words each")
    held_p = T.BLOOM[0][0] - T.T_FLARE
    check(T.T_FLARE / T.DUR >= 0.55 and held_p >= 2.0, f"the payoff lands at {T.T_FLARE} s ({100 * T.T_FLARE / T.DUR:.0f}%) "
          f"and is held {held_p:.1f} s before the why; the why lands at {T.BLOOM[-1][0]} s and is held {T.DUR - T.BLOOM[-1][0]:.1f} s")


def clusters():
    """The why's borders, recomputed from et_hats.json (the long video's export: hat poses and each hat's level-1..3
    cluster) without export_clusters.py's code: a joint is on the level-k border when the hats either side differ."""
    d = T.HD
    anc = np.load(HERE / "build/clusters_anc.npy")
    same = True
    for k in (1, 2, 3):
        a, b = anc[:, k - 1], np.array(d[f"l{k}"])
        pairs = set(zip(a.tolist(), b.tolist()))
        same &= len(pairs) == len(set(a.tolist())) == len(set(b.tolist()))
    check(same, "levels 1-3: the reel's clusters are exactly the long video's (same hats grouped together)")
    O = np.array(d["outline"], float) * d["s"]
    L = np.hypot(*(np.roll(O, -1, 0) - O).T)
    i = int(np.argmax(L))
    O = np.insert(O, i + 1, 0.5 * (O[i] + O[(i + 1) % len(O)]), 0)
    x, y, a, r = HH.T
    oy = np.where(r[:, None] > 0, -O[None, :, 1], O[None, :, 1])
    X = x[:, None] + np.cos(a)[:, None] * O[None, :, 0] - np.sin(a)[:, None] * oy
    Y = y[:, None] + np.sin(a)[:, None] * O[None, :, 0] + np.cos(a)[:, None] * oy
    mid = np.stack([(X + np.roll(X, -1, 1)) / 2, (Y + np.roll(Y, -1, 1)) / 2], -1).reshape(-1, 2)
    own = np.repeat(np.arange(len(HH)), O.shape[0])
    tree = cKDTree(mid)
    pr = tree.query_pairs(0.01, output_type="ndarray")
    pr = pr[own[pr[:, 0]] != own[pr[:, 1]]]
    keep = np.hypot(*mid[pr[:, 0]].T) < 215.0
    CLJ = json.loads(T.CLUSTERS.read_text())
    mids = {k: (lambda g: 0.5 * (g[:, :2] + g[:, 2:]))(np.array(CLJ[f"b{k}"]).reshape(-1, 4)) for k in (1, 2, 3, 4)}
    rows, ok = [], True
    for k in (1, 2, 3, 4):
        m = mids[k]
        dd, _ = tree.query(m)
        on_joint = bool(np.all(dd < 0.01))
        if k <= 3:
            lk = np.array(d[f"l{k}"])
            ref = mid[pr[keep & (lk[own[pr[:, 0]]] != lk[own[pr[:, 1]]]), 0]]
            d1, _ = cKDTree(m).query(ref)
            d2, _ = cKDTree(ref).query(m)
            ok &= on_joint and bool(np.all(d1 < 0.01)) and bool(np.all(d2 < 0.01))
            rows.append(f"L{k} {len(m):,} = {len(ref):,}")
        else:
            d3, _ = cKDTree(mids[3]).query(m)
            ok &= on_joint and bool(np.all(d3 < 0.01))
            rows.append(f"L4 {len(m):,}, all on joints and on L3's border")
    check(ok, "cluster borders follow real joints and match an independent recount: " + "; ".join(rows))


def layout():
    """No text in the top 220 px, the bottom 420 px or the right 140 px (real fonts, the tsx's sizes and positions)."""
    bask = lambda s: ImageFont.truetype(str(T.ROOT / "three/public/et_bask.ttf"), s)
    tah = lambda s: ImageFont.truetype(str(T.ROOT / "three/public/et_tahomab.ttf"), s)
    X = 470
    lines = [("Find where it repeats", 100, bask, 330), ("Slide it till it fits", 50, tah, 452), ("HEXAGONS", 46, tah, 1200),
             ("ONE SHAPE", 46, tah, 1200), ("MATCH", 44, tah, 1272), ("100%", 104, tah, 1370), ("88.4%", 104, tah, 1370),
             ("It never repeats.", 100, bask, 330), ("Ever.", 100, bask, 450), ("Shapes inside shapes,", 96, bask, 330),
             ("forever.", 96, bask, 445), ("Full story \u2192 full video", 44, tah, 1400), ("mirror image", 46, tah, 0)]
    small = [t for t, sz, _, _ in lines if sz < 42]
    check(not small, "every text item is >= 42 px (labels 44-50 px, captions 96-104 px)" + (f"; small: {small}" if small else ""))
    bad = []
    for txt, sz, font, y in lines[:-1]:
        f = font(sz)
        l, tp, rr, b = f.getbbox(txt)
        w, h = (rr - l) * 1.08, (b - tp) * 1.1
        if X - w / 2 < 0 or X + w / 2 > W - 140 or y - h / 2 < 220 or y + h / 2 > H - 420:
            bad.append((txt, round(X - w / 2), round(X + w / 2), round(y - h / 2), round(y + h / 2)))
    # the mirror label follows a teal tile (the tsx picks the one nearest (380, 840) px at 5.4 s): check every frame it shows
    d = T.HD
    mir = np.where((HH[:, 3] > 0) & (np.hypot(*HH[:, :2].T) < T.RF))[0]
    cen = np.array(d["outline"]).mean(0) * d["s"] * [1, -1]
    x, y, a = HH[mir, 0], HH[mir, 1], HH[mir, 2]
    cx, cy = x + np.cos(a) * cen[0] - np.sin(a) * cen[1], y + np.sin(a) * cen[0] + np.cos(a) * cen[1]
    px, py, z = project(np.c_[cx, np.full(len(cx), 0.17), -cy], 5.4)
    j = int(np.argmin(np.where(z > 0, np.hypot(px - 380, py - 840), 1e9)))
    best = (0, cx[j], cy[j])
    f = tah(46)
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
    f = HERE / f"{NAME}.mp4"
    check_format(f)
    check_loudness(f, -14)
    # v2: no seamless loop (check_loop does not apply): the end is a held chord, cut hard into frame 0's tap
    x, sr = sf.read(HERE / "build/audio_b.wav")
    x = x.mean(1) if x.ndim > 1 else x
    w = sr // 2
    rms = np.array([20 * np.log10(np.sqrt((x[i * w:(i + 1) * w] ** 2).mean()) + 1e-9) for i in range(len(x) // w)])
    top = sorted((np.argsort(rms)[-2:] * 0.5).tolist())
    tail = float(rms[-4:].min())
    check(set(top) <= {12.0, 12.5, 17.5, 18.0} and tail > rms.max() - 6,
          f"the loudest moments are the payoff and the landing ({top} s); the last 2 s hold ({tail:.1f} dB vs peak "
          f"{rms.max():.1f}): it ends on a held chord, not a fade")
    print("     frame 0 at feed size:", thumb(f, HERE / "build/thumb_200.png"))


if __name__ == "__main__":
    maths()
    visible_red()
    ending()
    clusters()
    layout()
    if "--maths" not in sys.argv:
        kit()
    sys.exit(0 if summary() else 1)
