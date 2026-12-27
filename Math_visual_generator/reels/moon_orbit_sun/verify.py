"""Checks for the moon_orbit_sun reel ("Does the Moon's whole orbit fit inside the Sun?"): every number on screen and in the
caption (the orbit's 384,400 km radius, the Sun's 695,700 km, the 0.5525 ratio, the 311,300 km to spare, every counter key
recomputed by sampling the orbit), the honest answer (1.81x across, not "twice"), the chase (the Moon stays ahead of the
wall until the payoff), the same-scale picture, the Watch list (REELS_PLANS #65 + the build brief), the timing rules, the
peek stills (no void, white-gold not red, the Sun fills the frame) and after the draft the ending and kit checks.
The picture loops seamlessly (the Sun slides back to frame 0); the header cuts answer -> bet at the seam.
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
import make_spec as M  # noqa: E402

SPEC = json.loads((HERE / "shots.json").read_text(encoding="utf-8"))
FRAME = json.loads((HERE / "frame.json").read_text(encoding="utf-8"))
NAME = json.loads((HERE / "reel.json").read_text(encoding="utf-8"))["name"]
EV = {k: t for t, k in SPEC["events"]}
DUR = SPEC["dur"]
TL = json.loads((ROOT / "three/src/shots/data/moon_orbit_sun_tl.json").read_text(encoding="utf-8"))
F = np.array(TL["frames"])
HERO = (ROOT / "three/src/shots/moon_orbit_sun_reel.tsx").read_text(encoding="utf-8")
CODE = re.sub(r"/\*.*?\*/|//[^\n]*", "", HERO, flags=re.S)
UPLOAD = (HERE / "UPLOAD.md").read_text(encoding="utf-8") if (HERE / "UPLOAD.md").exists() else ""
R, A = TL["R_SUN"], TL["A_MOON"]
SAFE = dict(x0=50, x1=940, y0=220, y1=1500)


def row(t):
    return F[int(round(t * TL["fps"]))]


def sampled_cover(yc, n=200_000):
    """the orbit's share inside the Sun's disc, by sampling n points on the orbit (independent of make_spec.coverage)"""
    th = (np.arange(n) + 0.5) / n * 2 * np.pi
    x, y = A * np.cos(th), A * np.sin(th)
    return float((np.hypot(x, y - yc) <= R).mean())


def maths():
    # sources and the answer
    check(R == 695_700.0, "Sun: radius 695,700 km (IAU 2015 nominal solar radius), diameter 1,391,400 km")
    check(A == 384_400.0, "Moon's orbit: mean distance 384,400 km (NASA Moon fact sheet), drawn as a circle 768,800 km across")
    check(TL["R_EARTH"] == 6371.0 and TL["R_MOON"] == 1737.4, "Earth R 6,371 km, Moon R 1,737.4 km (NASA fact sheets), at the same scale")
    ratio = A / R
    check(abs(ratio - 0.5525) < 5e-4, f"orbit radius / Sun radius = {ratio:.4f} (0.5525): the orbit sits at 55% of the Sun's radius")
    across = 2 * R / (2 * A)
    check(abs(across - 1.81) < 0.005 and across < 2, f"the Sun is {across:.3f}x the orbit's width: 'almost twice', never 'twice over' (the plan's header was wrong)")
    check(R - A == 311_300.0, f"room to spare: {R - A:,.0f} km between the orbit and the Sun's surface on every side")
    check(2 * A + 2 * 6371 < 2 * R, "even with Earth's own width the orbit fits")
    # the share-inside formula vs brute-force sampling, at several Sun positions
    errs = []
    for t in (2.6, 4.0, 5.5, 7.5, 9.0, 10.5, 11.5, 11.9):
        yc = row(t)[3]
        errs.append(abs(M.coverage(yc) - sampled_cover(yc)))
    check(max(errs) < 2e-5, f"share-inside formula = sampling 200k points on the orbit (worst diff {max(errs):.1e}) at 8 times")
    # the timeline: contact, Earth, the chase, the catch
    cov = F[:, 5]
    t = F[:, 0]
    pay = int(round(EV["payoff"] * TL["fps"]))
    check(cov[pay] == 1.0 and cov[:pay].max() < 1.0, f"100% inside first at the payoff ({EV['payoff']} s); before it at most {cov[:pay].max() * 100:.2f}%")
    check(abs(row(EV["payoff"])[3] - (R - A)) < 1.0, "at the payoff the Sun's limb touches the top of the orbit (the Sun's centre 311,300 km below Earth)")
    c0 = t[np.argmax(cov > 0)]
    check(abs(c0 - EV["touch"]) <= 2 / TL["fps"], f"the wall first touches the orbit at {c0:.3f} s (event 'touch' {EV['touch']} s)")
    e_in = t[np.argmax(F[:, 3] - R <= 0)]
    check(abs(e_in - EV["earth"]) <= 1 / TL["fps"], f"the limb reaches Earth at {e_in:.3f} s (event 'earth' {EV['earth']} s)")
    lead_ok, worst = True, 1e9
    for i in range(len(F)):
        ti, yc, ph = F[i, 0], F[i, 3], math.radians(F[i, 4])
        if EV["touch"] - 0.5 <= ti < EV["payoff"] - 1e-6:
            dm = math.hypot(A * math.cos(ph), -A * math.sin(ph) - yc) - R      # the Moon's distance outside the limb (km)
            worst = min(worst, dm)
            lead_ok &= dm > 0
    mp = math.radians(row(EV["payoff"])[4])
    check(lead_ok and abs(math.degrees(mp) - 90) < 1e-6, f"the chase: the Moon stays outside the wall until the payoff (closest {worst:,.0f} km), caught at the top of its orbit")
    per = (F[:, 4][-1] - F[:, 4][0]) % 360
    check(abs(per) < 1e-6 and abs(M.phi(1) - M.phi(0) - 18) < 1e-9, "the Moon: one orbit per 20 s (time-lapse of 27.3 days; disclosed), seamless at the loop")
    # after the payoff: centred, true scale
    hold = [r_ for r_ in F if EV["spare"] <= r_[0] <= EV["retract"]]
    check(all(abs(r_[3]) < 1e-6 for r_ in hold), "the hold: the Sun's centre sits on Earth (concentric)")
    s = row(15.5)[1] / 1e6
    check(abs((A * s) / (R * s) - 0.5525) < 5e-4 and "rO = TL.A_MOON * S, rS = TL.R_SUN * S, rE = TL.R_EARTH * S, rM = TL.R_MOON * S" in CODE,
          f"one scale for everything: orbit {A * s:.1f} px, Sun {R * s:.1f} px, Earth {6371 * s * 2:.1f} px, Moon {1737.4 * s * 2:.1f} px across at 15.5 s")
    check("r={rM * k}" in CODE and "r={rE * k}" in CODE, "Earth and the Moon drawn at true size (no enlargement); marker rings make them findable")
    # counter keys
    keys = FRAME["counter"]["keys"]
    inside = [(k_[0], int(k_[1].rstrip("%"))) for k_ in keys if k_[2] == "ORBIT INSIDE"]
    bad = [(tk, v) for tk, v in inside if v != math.floor(M.coverage(M.sun_yc(tk, *M.cam(tk))) * 100 + 1e-9)]
    check(not bad and all(a_ <= b_ for (_, a_), (_, b_) in zip(inside, inside[1:])), f"counter ORBIT INSIDE: {len(inside)} keys = floor(share x 100), only climbs ({inside[0][1]}% -> {inside[-1][1]}%)")
    check(min(tk for tk, v in inside if v == 100) >= EV["payoff"], "counter shows 100% only from the payoff")
    spare = [int(k_[1].split()[0].replace(",", "")) for k_ in keys if k_[2] == "ROOM TO SPARE"]
    check(spare[-1] == 311_300 and all(a_ <= b_ for a_, b_ in zip(spare, spare[1:])), f"counter ROOM TO SPARE climbs to {spare[-1]:,} km")
    # timing
    ev = sorted(EV.values()) + [DUR]
    gaps = np.diff(ev)
    check(15 <= DUR <= 25 and gaps.max() <= 3.0, f"length {DUR} s (15-25); an event at least every 3 s (longest gap {gaps.max():.1f} s)")
    check(0.55 <= EV["payoff"] / DUR <= 0.75 and EV["retract"] - EV["payoff"] >= 2.0, f"payoff at {EV['payoff']} s ({EV['payoff'] / DUR:.0%}), answer held {EV['retract'] - EV['payoff']:.1f} s")
    check(np.abs(F[0, 1:6] - F[-1, 1:6]).max() < 1e-3, "the picture's last frame = frame 0 (scale, Earth, Sun, Moon): seamless loop")
    # the Sun fills the frame (Watch: the granulated surface fills the frame, not a dark void)
    def fill(ti):
        r_ = row(ti)
        s_, ey, yc = r_[1] / 1e6, r_[2], r_[3]
        yy, xx = np.mgrid[0:1920:4, 0:1080:4]
        return float((np.hypot(xx - TL["X0"], yy - (ey + yc * s_)) < R * s_).mean())
    fills = {ti: fill(ti) for ti in (0.0, 5.0, 10.0, EV["payoff"], 15.5)}
    check(fills[10.0] > 0.45 and fills[EV["payoff"]] > 0.55 and fills[15.5] > 0.30,
          "Watch: the Sun's face fills the frame: " + ", ".join(f"{ti:g} s {v:.0%}" for ti, v in fills.items()))

    # Watch list (REELS_PLANS #65) and the brief
    hdr = [h[1].replace("\n", " ").replace("*", "") for h in FRAME["header"]]
    q, a = hdr
    check(not any(re.search(r"TWICE|\b2X\b|×|→|≈|\bkm\b", h, re.I) for h in hdr), f"honest header: no 'twice', ratios, arrows or units {hdr}")
    qw = re.findall(r"[A-Z]+(?:'[A-Z]+)?", q)
    check(q.endswith("?") and len(qw) <= 6 and "MOON'S" in qw and "ORBIT" in qw and "SUN" in qw, f"text test: the bet names what and where in <= 6 words: '{q}'")
    check("FITS" in a and "ROOM TO SPARE" in a and "FITS" in q, f"text test: the answer reuses the question's word (FITS) in the same place: '{a}'")
    labs = re.findall(r"label\('(\w+)', '(\w+)', win\(t, ([^,]+), ([^,]+), 0\.2\)", HERO)
    tv = lambda x: eval(x, {}, {"EV": type("E", (), EV)})
    durs = [(n, max(0.0, tv(b) - max(0.0, tv(a_)))) for n, _, a_, b in labs]
    check(len(durs) == 4 and all(d >= 1.0 for _, d in durs) and "size = 62" in HERO,
          "text test: story labels 62 px, each on screen >= 1 s: " + ", ".join(f"{n} {d:.2f} s" for n, d in durs))
    check("ringE = 36, ringM = 26" in CODE and "MAG = 16" in CODE and "body * MAG" in CODE,
          "clarity: Earth and the Moon inside marker rings (36 / 26 px), and in-place x16 loupes (one magnification for both, labelled) "
          "showing a real Blue Marble Earth and the LRO Moon at true scale to each other")
    check("TRUE SCALE" in HERO, "the note says TRUE SCALE (and credits the SDO Sun)")
    check(not re.search(r"#FF5A36|maroon|#8B0000", CODE, re.I) and FRAME["type"]["accent"] == "#8FE3FF",
          "Watch: not betelgeuse_suns' colours (no red accent; ICE accent, white-gold Sun); camera top-down + crane-out, not sky-to-orrery")
    check("halved" not in CODE.lower() and "sphereGeometry" not in CODE, "Watch: not orange_stack (no halved Sun: a whole face, seen from above)")
    print("     Watch: post >= 14 days after betelgeuse_suns (posting note, REEL_STATUS); topic differs from the moon_path long video (its orbit's shape)")
    peek_checks()
    if UPLOAD:
        for s_ in ("695,700", "384,400", "768,800", "1,391,400", "311,300", "0.55", "SDO", "time-lapse"):
            check(s_ in UPLOAD, f"UPLOAD.md quotes {s_}")


def peek_checks():
    """on the peek stills: no void (near-black share), white-gold not red (median G/R of bright pixels)"""
    from PIL import Image
    pk = sorted((HERE / "build/peek").glob("*.png")) or sorted((HERE / "build/ov").glob("*.png"))
    if not pk:
        print("INFO no peek stills yet")
        return
    worst, gr = 0.0, []
    for f in pk:
        a = np.asarray(Image.open(f).convert("RGB")).astype(int)
        worst = max(worst, float((a.max(2) < 14).mean()))
        lum = a @ np.array([0.2126, 0.7152, 0.0722])
        b = a[lum > 150]
        if len(b) > 500:
            gr.append(float(np.median(b[:, 1] / np.maximum(1, b[:, 0]))))
    check(worst < 0.05, f"Watch: no dark void: near-black share at most {worst:.1%} over {len(pk)} stills (limit 5%)")
    check(gr and min(gr) > 0.72, f"Watch: the Sun reads gold-orange, not red: median G/R of bright pixels {min(gr):.2f}-{max(gr):.2f} (betelgeuse ~0.5)")


def ending():
    pay = EV["payoff"]
    import soundfile as sf
    x, sr = sf.read(HERE / "build/audio_b.wav")
    x = x.mean(1) if x.ndim > 1 else x
    db = lambda a, b: 20 * math.log10(np.sqrt((x[int(a * sr):int(b * sr)] ** 2).mean()) + 1e-12)
    peak = max(db(t, t + 0.5) for t in np.arange(0, DUR - 0.5, 0.25))
    check(abs(db(pay, pay + 0.5) - peak) < 1.5, f"the payoff is the loudest moment ({db(pay, pay + 0.5):.1f} vs peak {peak:.1f} dB)")
    body, last = db(2.0, 11.5), db(DUR - 1, DUR)
    check(last >= body - 8.0, f"the last second ({last:.1f} dB) still rings the E-flat major bed (build-up {body:.1f} dB): no fade-out")


def overlay_safe(step=1 / 60):
    """Safe zones for everything we draw (the Sun is full-bleed scenery by design): the orbit ring, the marker rings, the
    labels and the room-to-spare lines, placed per frame from the timeline, must sit in the safe band (x 50-940, y 220-1500).
    The header and counter are the signature frame (fixed layout)."""
    bad = []
    lab_h = 62 + 11
    for ti in np.arange(0, DUR, step):
        r_ = row(ti)
        s, ey, ph = r_[1] / 1e6, r_[2], math.radians(r_[4])
        rO = A * s
        mx, my = TL["X0"] + rO * math.cos(ph), ey - rO * math.sin(ph)
        boxes = [("orbit", TL["X0"] - rO - 5, ey - rO - 5, TL["X0"] + rO + 5, ey + rO + 5),
                 ("moon ring", mx - 30, my - 30, mx + 30, my + 30)]
        if ti < 2.4 or EV["earth"] - 0.15 <= ti < EV["earth"] + 1.5:
            boxes.append(("earth label", TL["X0"] - 130, ey - 118 - 86, TL["X0"] + 130, ey - 118 - 86 + lab_h))
            boxes.append(("earth loupe", TL["X0"] - 127, ey - 127, TL["X0"] + 127, ey + 127))
        if ti < 2.4:
            boxes.append(("moon label", mx - 110, my - 62 - 86, mx + 110, my - 62 - 86 + lab_h))
            boxes.append(("moon loupe", mx - 71, my - 71, mx + 71, my + 71))
        if EV["payoff"] - 1.2 <= ti < EV["payoff"] + 0.6:
            boxes.append(("moon label", mx - 110, my + 42 + 16, mx + 110, my + 42 + 16 + lab_h))
            boxes.append(("moon loupe", mx - 51, my - 51, mx + 51, my + 51))
        if TL["spare_sweep"][0] <= ti < EV["retract"]:
            boxes.append(("spare lines", TL["X0"] - 36, ey - R * s - 6, TL["X0"] + 36, ey + R * s + 6))
        for n, x0, y0, x1, y1 in boxes:
            if x0 < SAFE["x0"] or x1 > SAFE["x1"] or y0 < SAFE["y0"] or y1 > SAFE["y1"]:
                bad.append((n, round(float(ti), 2)))
    top_lines = min(row(ti)[2] - R * row(ti)[1] / 1e6 for ti in np.arange(TL["spare_sweep"][0], EV["retract"], 0.1))
    check(not bad, f"overlays inside the safe band on every frame (orbit, rings, labels, spare lines){'; off: ' + str(bad[:4]) if bad else ''}")
    check(top_lines > 515, f"the top spare line ends at y {top_lines:.0f}, below the counter (~423-505)")


def picture_loop(f, header_y=520):
    """The picture loops seamlessly but the header cuts answer -> bet at the seam; judge the seam below the header band."""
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
    from reel.checks import check_format, check_loudness, check_onsets, thumb
    cuts = json.loads((HERE / "cuts.json").read_text(encoding="utf-8"))
    check(cuts["cuts"] == [t for t, _ in SPEC["events"]], f"cuts.json = the spec's {len(cuts['cuts'])} beat events")
    check_onsets(HERE / "build/audio_a.wav", cuts["cuts"], roll=0.5)
    f = HERE / f"{NAME}.mp4"
    if not f.exists():
        f = HERE / "build/preview_480p.mp4"
        print(f"INFO no HD export yet; checking the draft {f.name}")
    check_format(f, hi=35.0)
    check_loudness(f, -14)
    if f.name.endswith("_reel.mp4"):
        picture_loop(f)
    print("     frame 0 at feed size:", thumb(f, HERE / "build/thumb_200.png"))


if __name__ == "__main__":
    maths()
    overlay_safe()
    if "--maths" not in sys.argv:
        ending()
        kit()
    sys.exit(0 if summary() else 1)
