"""Checks for the australia_moon reel ("Is the Moon wider than Australia?"): every number on screen and in the caption
(the three W-E widths as WGS84 geodesics, the Moon's 3,474.8 km, every counter key), the same-scale picture measured
through the hero's own camera (the Moon's silhouette vs the posts at the payoff, in px), the Watch list (REELS_PLANS #62),
the timing rules (length, an event every <= 3 s, payoff place), and after the draft the ending and kit checks.
The picture loops seamlessly (the Moon lifts back to frame 0); the header cuts answer -> bet at the seam.
   python verify.py [--maths]
"""
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "core"))
sys.path.insert(0, str(HERE))
from reel.checks import check, summary  # noqa: E402
import bake  # noqa: E402
from make_spec import km  # noqa: E402

SPEC = json.loads((HERE / "shots.json").read_text(encoding="utf-8"))
FRAME = json.loads((HERE / "frame.json").read_text(encoding="utf-8"))
NAME = json.loads((HERE / "reel.json").read_text())["name"]
EV = {k: t for t, k in SPEC["events"]}
DUR = SPEC["dur"]
GEO = json.loads((ROOT / "three/src/shots/data/australia_moon.json").read_text())
TL = json.loads((ROOT / "three/src/shots/data/australia_moon_tl.json").read_text())
HERO = (ROOT / "three/src/shots/australia_moon_reel.tsx").read_text(encoding="utf-8")
CODE = re.sub(r"/\*.*?\*/|//[^\n]*", "", HERO, flags=re.S)        # the hero without its comments
UPLOAD = (HERE / "UPLOAD.md").read_text(encoding="utf-8") if (HERE / "UPLOAD.md").exists() else ""
C = GEO["countries"]
MOON = 3474.8


def unit(lat, lon):
    la, lo = math.radians(lat), math.radians(lon)
    return np.array([math.cos(la) * math.cos(lo), math.sin(la), -math.cos(la) * math.sin(lo)])


def state(t):
    F = np.array(TL["frames"])
    i = int(round(t * TL["fps"]))
    f = F[i]
    return dict(m=f[1:4] / np.linalg.norm(f[1:4]), up=f[4:7] / np.linalg.norm(f[4:7]), zoom=f[7], g=f[8], aimY=f[9], side=f[10])


def camera(s):
    """the hero's camera (makeCamera in australia_moon_reel.tsx): position, axes, focal length in design px"""
    R, D = TL["R"], TL["D"]
    pos = s["m"] * (R + D)
    fwd = -s["m"]
    right = np.cross(fwd, s["up"]); right /= np.linalg.norm(right)
    up = np.cross(right, fwd)
    fov = 2 * math.atan(s["aimY"] / (TL["S0"] * s["zoom"]) / D)
    f = s["aimY"] / math.tan(fov / 2)
    return pos, fwd, right, up, f, s["aimY"]


def project(p, cam):
    pos, fwd, right, up, f, aim_y = cam
    v = p - pos
    z = v @ fwd
    return TL["AIM_X"] + f * (v @ right) / z, aim_y - f * (v @ up) / z, z     # design px, y down


def maths():
    R, RM = TL["R"], TL["RM"]
    # sources
    check(GEO["moon_km"] == MOON and abs(2 * RM - MOON) < 1e-9, f"Moon: {MOON:,} km mean diameter (NASA fact sheet, radius 1,737.4 km); the hero's sphere has radius {RM} km")
    check(R == 6371.0, "Earth: a sphere of the mean radius 6,371 km (true scale with the Moon)")
    ref = bake.vincenty((-37.95103342, 144.42486789), (-37.65282114, 143.92649554))
    check(abs(ref - 54.972271) < 1e-5, f"Vincenty on its published test pair (Flinders Peak -> Buninyong): {ref * 1000:,.3f} m (54,972.271 m)")
    au = C["australia"]
    check(tuple(au["west"]) == bake.CAPES["steep_point"] and tuple(au["east"]) == bake.CAPES["cape_byron"], "Australia measured Steep Point -> Cape Byron (the named W/E extremes)")
    w_au = bake.vincenty(au["west"], au["east"])
    check(abs(w_au - 3994.5) < 0.1 and abs(w_au / 4000 - 1) < 0.01, f"Australia W-E {w_au:,.1f} km geodesic (WGS84); plan: 'about 4,000 km'")
    check(abs(au["outline_width_km"] / w_au - 1) < 0.02, f"  cross-check: the Natural Earth outline's own extremes give {au['outline_width_km']:,.1f} km")
    w_in = bake.vincenty(C["india"]["west"], C["india"]["east"])
    check(abs(w_in / bake.GOI_INDIA_EW - 1) < 0.015, f"India W-E {w_in:,.1f} km between its outline's extremes (Gujarat -> Arunachal) vs Government of India 2,933 km ({w_in / 2933 - 1:+.1%})")
    w_uk = bake.vincenty(C["uk"]["west"], C["uk"]["east"])
    check(500 < w_uk < 800, f"UK W-E {w_uk:,.1f} km (Co. Fermanagh -> Lowestoft Ness, from its outline)")
    hv = lambda a, b: 2 * 6371.0088 * math.asin(math.sqrt(math.sin(math.radians(b[0] - a[0]) / 2) ** 2 + math.cos(math.radians(a[0])) * math.cos(math.radians(b[0])) * math.sin(math.radians(b[1] - a[1]) / 2) ** 2))
    check(all(abs(hv(C[k]["west"], C[k]["east"]) / bake.vincenty(C[k]["west"], C[k]["east"]) - 1) < 0.005 for k in C), "  every width agrees with a plain haversine within 0.5%")
    # the comparison, both on the ground and as the camera sees it (sphere chords)
    check(w_uk < MOON and w_in < MOON and w_au > MOON, f"Moon {MOON:,} km: wider than the UK ({w_uk:,.0f}) and India ({w_in:,.0f}), narrower than Australia ({w_au:,.0f})")
    for k in C:
        ch = np.linalg.norm(unit(*C[k]["west"]) - unit(*C[k]["east"])) * R
        check(abs(ch - C[k]["chord_km"]) < 0.1 and (ch < MOON) == (k != "australia"), f"  {k}: straight-line width seen from above {ch:,.1f} km ({'wider' if ch > MOON else 'narrower'} than the Moon)")
    spare = (C["australia"]["chord_km"] - MOON) / 2
    check(spare > 150, f"room to spare: {spare:,.0f} km each side in the picture ({(w_au - MOON) / 2:,.0f} km along the ground)")
    # counter keys: each sweep climbs to the exact width; labels match
    keys = FRAME["counter"]["keys"]
    val = lambda s_: int(s_.replace(",", "").split()[0])
    finals = {}
    for t, v, lab in keys:
        finals.setdefault(lab, []).append((t, val(v)))
    want = {"THE MOON": km(MOON), "THE UK": km(w_uk), "INDIA": km(w_in), "AUSTRALIA": km(w_au)}
    check(set(finals) == set(want), f"counter labels {sorted(finals)}")
    for lab, w in want.items():
        vs = [v for _, v in sorted(finals[lab])]
        check(max(vs) == val(w) and all(km(x).endswith(' km') for x in vs), f"  counter '{lab}' climbs to {w}")
    for name, (a, b) in TL["sweep"].items():
        seq = [val(v) for t, v, _ in keys if a <= t <= b]
        check(all(x <= y for x, y in zip(seq, seq[1:])), f"  sweep {name}: the counter only climbs ({len(seq)} keys, {seq[0]:,} -> {seq[-1]:,})")
    # same scale, measured through the hero's camera at the payoff (the Moon resting on Australia)
    t = EV["payoff"] + 0.4
    s = state(t)
    check(s["g"] < 5, f"at {t} s the Moon rests on the ground (g = {s['g']:.1f} km)")
    cam = camera(s)
    mc = s["m"] * (R + RM)
    cx, cy, cz = project(mc, cam)
    dist = np.linalg.norm(mc - cam[0])
    r_px = math.tan(math.asin(RM / dist)) * cam[4]
    xw, yw, _ = project(unit(*au["west"]) * R, cam)
    xe, ye, _ = project(unit(*au["east"]) * R, cam)
    ground = cam[4] / TL["D"]                       # px per km on the ground at the site
    e_moon = 2 * r_px / (MOON * ground) - 1
    e_aus = (xe - xw) / (au["chord_km"] * ground) - 1
    seen, true = 2 * r_px / (xe - xw), MOON / au["chord_km"]
    check(abs(e_moon) <= 0.02 and abs(seen / true - 1) <= 0.02,
          f"same scale: the Moon is drawn {e_moon:+.2%} vs the ground at the site, Australia's posts {e_aus:+.2%} (curvature); "
          f"on screen Moon/Australia = {seen:.4f} vs true {true:.4f} ({seen / true - 1:+.2%}, limit 2%)")
    check(abs(ye - yw) < 1.0 and abs(cy - (yw + ye) / 2) < 3, f"  the W-E line is level on screen (dy {ye - yw:+.2f} px) and runs through the Moon's centre")
    check(50 <= xw and xe <= 940 and xw < cx - r_px and xe > cx + r_px,
          f"  posts at x {xw:.0f} and {xe:.0f} (safe band 50-940), Moon {cx - r_px:.0f}-{cx + r_px:.0f}: gaps {cx - r_px - xw:.0f} px and {xe - cx - r_px:.0f} px")
    s0 = state(0.0)
    c0 = camera(s0)
    sun = np.array(TL["SUN"]) @ np.array([c0[2], c0[3], s0["m"]]); sun /= np.linalg.norm(sun)   # camera-frame (right, up, toward lens)
    m0 = s0["m"] * (R + RM) + sun * s0["g"]
    r0 = math.tan(math.asin(RM / np.linalg.norm(m0 - c0[0]))) * c0[4] / (c0[4] / TL["D"])
    print(f"     frame 0: the Moon hangs {s0['g']:,.0f} km back up the sunbeam; perspective makes it {r0 / RM - 1:+.1%} larger than at rest")
    # timing
    ev = sorted(EV.values()) + [DUR]
    gaps = np.diff(ev)
    check(15 <= DUR <= 22 and gaps.max() <= 3.0, f"length {DUR} s (15-22); an event at least every 3 s (longest gap {gaps.max():.1f} s)")
    check(0.6 <= EV["payoff"] / DUR <= 0.8 and EV["lift"] - EV["payoff"] >= 2.0, f"payoff at {EV['payoff']} s ({EV['payoff'] / DUR:.0%}), answer held {EV['lift'] - EV['payoff']:.1f} s")
    F = np.array(TL["frames"])
    check(np.abs(F[0, 1:11] - F[-1, 1:11]).max() < 1e-3, "the picture's last frame = frame 0 (camera, zoom and the Moon's height): seamless loop")

    # Watch list (REELS_PLANS #62)
    check("sphereGeometry args={[R," in CODE and not re.search(r"mercator|planeGeometry|PlaneGeometry", CODE, re.I),
          "Watch: a 3D globe only (a sphere of R km), no flat Mercator map anywhere in the hero")
    check("RM = TL.RM" in HERO and "multiplyScalar(R + RM)" in HERO, "Watch: the Moon is a true-scale sphere resting on the same globe (one scale for both)")
    hdr = [h[1].replace("\n", " ").replace("*", "") for h in FRAME["header"]]
    check(not any(re.search(r"\bkm\b|→|≈|/|:", h, re.I) for h in hdr), f"Watch: no 'km', arrows, ratios or units in the headers {hdr}")
    q, a = hdr
    qw, aw = re.findall(r"[A-Z']+", q), re.findall(r"[A-Z']+", a)
    check(q.endswith("?") and len(qw) <= 6 and "MOON" in qw and "AUSTRALIA" in qw, f"text test: the bet names who and where in <= 6 words: '{q}'")
    check(set(aw) <= set(qw) and len(aw) <= 6, f"text test: the answer reuses the question's words: '{a}'")
    labs = re.findall(r"label\('(\w+)'.*?win\(t, ([^,]+), ([^,]+), 0\.2\)", HERO)
    def tv(x):
        return eval(x, {}, {"EV": type("E", (), EV)})
    dur_ok = [(n, tv(b) - tv(a_)) for n, a_, b in labs]
    check(len(dur_ok) == 5 and all(d >= 1.0 for _, d in dur_ok) and "size = 64" in HERO,
          "text test: story labels 64 px, each on screen >= 1 s: " + ", ".join(f"{n} {d:.2f} s" for n, d in dur_ok))
    check("#0A1A2C" in SPEC["bg"] and "background', args={['#000" not in HERO, "Watch: no black space strip by design (navy fallback, daylight globe fills the frame); measured on the peek frames below")
    peek_black()
    if UPLOAD:
        for s_ in ("3,474.8", "3,995", "2,963", "2,933", "695", "Steep Point", "Cape Byron", "Natural Earth", "Blue Marble", "LRO"):
            check(s_ in UPLOAD, f"UPLOAD.md quotes {s_}")


def peek_black():
    """Watch: 'no black space strip' (planets_gap's look). Share of near-black pixels (all channels < 14/255) in each peek
    still. Limit 6% of the frame: at zoom 0.75 a sliver of limb and sky may show above y ~ 250 (under the header,
    inside the top 220 px UI zone); a black strip like planets_gap's covers > 25%."""
    from PIL import Image
    pk = sorted((HERE / "build/peek").glob("*.png"))
    if not pk:
        print("INFO no peek stills yet")
        return
    worst = 0.0
    for f in pk:
        a = np.asarray(Image.open(f).convert("RGB")).astype(int)
        worst = max(worst, float((a.max(2) < 14).mean()))
    check(worst < 0.06, f"Watch: near-black share of the frame at most {worst:.1%} over {len(pk)} peek stills (limit 6%)")


def ending():
    pay = EV["payoff"]
    import soundfile as sf
    x, sr = sf.read(HERE / "build/audio_b.wav")
    x = x.mean(1) if x.ndim > 1 else x
    db = lambda a, b: 20 * math.log10(np.sqrt((x[int(a * sr):int(b * sr)] ** 2).mean()) + 1e-12)
    peak = max(db(t, t + 0.5) for t in np.arange(0, DUR - 0.5, 0.25))
    check(abs(db(pay, pay + 0.5) - peak) < 1.5, f"the payoff is the loudest moment ({db(pay, pay + 0.5):.1f} vs peak {peak:.1f} dB)")
    body, last = db(2.0, 11.5), db(DUR - 1, DUR)
    check(last >= body - 8.0, f"the last second ({last:.1f} dB) still rings the D-major bed (build-up {body:.1f} dB): no fade-out")


def overlay_safe(step=1 / 60):
    """Safe zones for everything we draw. The globe is full-bleed scenery (oceans, ice and coasts run into every band
    by design), so the kit's pixel scan can't tell it from text; instead every overlay is placed through the hero's own
    camera, frame by frame: the posts, the measuring lines, the gap columns, the Moon at rest and the labels must sit in
    the safe band (x 50-940, y 220-1500). The header, counter and chips are the signature frame (fixed layout)."""
    R, RM = TL["R"], TL["RM"]
    bad, n = [], 0
    for name, (a, b) in TL["posts"].items():
        if name.startswith("moon"):
            continue
        c = C[name]
        for t in np.arange(a + 0.2, b - 0.2, step):
            s = state(t)
            cam = camera(s)
            xw, yw, _ = project(unit(*c["west"]) * R, cam)
            xe, ye, _ = project(unit(*c["east"]) * R, cam)
            post = 100 * s["zoom"] / 0.8
            n += 1
            if not (50 <= xw and xe <= 940 and 220 <= min(yw, ye) - post and max(yw, ye) + post <= 1500):
                bad.append((name, round(float(t), 2), round(xw), round(xe)))
    rest = [t for t in np.arange(0, DUR, 0.05) if state(t)["g"] < 5]
    worst = 0.0
    for t in rest:
        s = state(t)
        cam = camera(s)
        mc = s["m"] * (R + RM)
        cx, cy, _ = project(mc, cam)
        r = math.tan(math.asin(RM / np.linalg.norm(mc - cam[0]))) * cam[4]
        worst = max(worst, cx + r - 940, 50 - (cx - r), cy + r - 1500, 220 - (cy - r - 92))
    labels_ok = 1372 + 64 * 1.1 <= 1500 and 1452 + 40 <= 1500
    check(not bad and worst <= 0 and labels_ok, f"overlays inside the safe band on every frame: posts and lines ({n} frames{', off: ' + str(bad[:3]) if bad else ''}), "
          f"the resting Moon and the label above it (worst overshoot {worst:.0f} px), the labels and the note (y to 1492)")


def scenery_safe(vid):
    """report (not a check) how much scenery runs into the UI bands: the kit's scan on the globe"""
    import subprocess
    from scipy.ndimage import minimum_filter, uniform_filter
    from reel.checks import FF, probe
    worst = {"top": 0.0, "bottom": 0.0, "right": 0.0}
    for t in np.arange(0, probe(vid)["dur"] - 0.05, 0.5):
        raw = subprocess.run([FF, "-v", "error", "-ss", f"{t:.3f}", "-i", str(vid), "-frames:v", "1", "-vf", "scale=1080:1920",
                              "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
        g = np.frombuffer(raw, np.uint8)[:1080 * 1920].reshape(1920, 1080).astype(float)
        g = minimum_filter(g, 7) - uniform_filter(g, 81)
        worst["top"] = max(worst["top"], g[:220].max()); worst["bottom"] = max(worst["bottom"], g[1500:].max())
        worst["right"] = max(worst["right"], g[220:1500, 940:].max())
    print(f"INFO scenery in the UI bands (kit scan, globe coasts and ice; not text): top {worst['top']:.0f}, bottom {worst['bottom']:.0f}, right {worst['right']:.0f} /255")


def picture_loop(f, header_y=480):
    """The picture loops seamlessly but the header cuts answer -> bet at the seam by design, so the kit's check_loop
    (whole frame) sees the header change. Judge the seam below the header band (y >= 480 of 1920) the same way."""
    from reel.checks import _frames
    head = _frames(f, [], 3)
    tail = _frames(f, ["-sseof", "-0.1"], 30)[-3:]
    y = header_y * head.shape[1] // 1920
    mad = lambda a, b: float(np.abs(a[y:] - b[y:]).mean())
    seam, steps = mad(tail[-1], head[0]), [mad(tail[1], tail[2]), mad(head[0], head[1])]
    print(f"INFO whole-frame seam {float(np.abs(tail[-1] - head[0]).mean()):.2f}/255 (the header's answer -> bet cut)")
    check(seam < 2.0 or seam <= 1.6 * max(steps) + 2.0,
          f"loop position (below the header): last frame -> frame 0 differs by {seam:.2f}/255, neighbouring steps {np.round(steps, 2).tolist()}")


def kit():
    from reel.checks import check_format, check_loop, check_loudness, check_onsets, check_safe, thumb
    cuts = json.loads((HERE / "cuts.json").read_text())
    check(cuts["cuts"] == [t for t, _ in SPEC["events"]], f"cuts.json = the spec's {len(cuts['cuts'])} beat events")
    check_onsets(HERE / "build/audio_a.wav", cuts["cuts"], roll=0.5)
    f = HERE / f"{NAME}.mp4"
    if not f.exists():
        f = HERE / "build/preview_480p.mp4"
        print(f"INFO no HD export yet; checking the draft {f.name}")
    check_format(f, hi=35.0)          # the draft is rendered at 2x (reel.json scale 2), so it is 1080x1920 too
    check_loudness(f, -14)
    if f.name.endswith("_reel.mp4"):
        picture_loop(f)
    overlay_safe()
    scenery_safe(f)
    print("     frame 0 at feed size:", thumb(f, HERE / "build/thumb_200.png"))


if __name__ == "__main__":
    maths()
    if "--maths" not in sys.argv:
        ending()
        kit()
    sys.exit(0 if summary() else 1)
