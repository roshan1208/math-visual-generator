"""Checks for the solar_motion reel (python verify.py).
Maths
 1. The three step speeds: 1,670 km/h (equator, 40,075 km per 24 h), 107,000 km/h (29.78 km/s), 828,000 km/h (230 km/s,
    the long video's number).
 2. The geometry: the Sun's direction of travel is ~60 deg out of Earth's orbital plane, and the orbital plane is
    ~60 deg to the galaxy's disk ("tilted 60° to the disk"), from the J2000 galactic and ecliptic frames.
 3. The ride: Earth's speed round the galaxy = |Sun's velocity + Earth's orbital velocity|; its maximum falls in June
    and its minimum in December; the swing is ~30 km/s top to bottom (the long video says "around thirty"). With the
    Sun's own drift (U, V, W = 11.1, 12.24, 7.25 km/s, Schoenrich et al. 2010) the peak moves to about June 2 (the
    dark-matter annual-modulation date); without it, early June. Either way: June.
 4. The readouts are true states: in the ride the gauge shows that speed on the calendar date on screen; the 1st of
    each month lands on a beat; the calendar clock only moves forwards; two whole orbits per loop.
Seam and frame
 5. At the seam the camera (zoom, centre, orientation), the needle (0, first gear), Earth's spin and its place on the
    orbit equal frame 0's; every overlay that isn't on frame 0 has gone; the headline is fully back.
 6. Safe zones: every text item (headline, payoff, readout, dial labels, object labels as they move) stays right of
    nothing past x 940, below y 220 and above y 1500; the payoff caption is at most 6 words.
Kit
 7. cuts.json = timeline events; our cut sounds (audio_a) land on them; both exports: format, loudness, loop;
    colour card round trip; frame 0 at feed size -> build/thumb_200.png.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[2] / "core"))
sys.path.insert(0, str(HERE))
from reel.checks import check, check_format, check_loop, check_loudness, check_onsets, summary, thumb  # noqa: E402
import timeline as T  # noqa: E402

NAME = json.loads((HERE / "reel.json").read_text())["name"]


def maths():
    check(round(40_075 / 24, -1) == T.V_SPIN, f"spin at the equator: 40,075 km / 24 h = {40_075 / 24:,.0f} km/h -> {T.V_SPIN:,}")
    check(T.V_ORBIT == 107_000 and T.V_GAL == 828_000, f"orbit {T.V_EARTH} km/s = {T.V_EARTH * 3600:,.0f} km/h; "
          f"galaxy {T.V_SUN} km/s = {T.V_SUN * 3600:,.0f} km/h")
    lat = 90 - math.degrees(math.acos(T.TRAVEL @ T.N_ECL))
    tilt = math.degrees(math.acos(T.N_ECL[2]))
    check(abs(lat - 60) < 1 and abs(tilt - 60) < 1, f"travel is {lat:.1f} deg out of the orbital plane; orbit vs disk {tilt:.1f} deg")
    ds = np.arange(0, T.P_YEAR, 0.1)
    for label, vs_ in (("model (230 km/s along l=90)", None), ("with the Sun's drift", np.array([11.1, 230 + 12.24, 7.25]))):
        v = np.array([T.galactic_speed(T.D0 + x, vs_) for x in ds])
        dmax, dmin = T.date_of(T.D0 + ds[v.argmax()]), T.date_of(T.D0 + ds[v.argmin()])
        swing = v.max() - v.min()
        check(dmax.month == 6 or (label != "model (230 km/s along l=90)" and dmax.month == 5 and dmax.day >= 28),
              f"{label}: fastest {v.max() * 3600:,.0f} km/h on {dmax:%d %b}, slowest {v.min() * 3600:,.0f} on {dmin:%d %b}, "
              f"swing {swing:.1f} km/s")
        check(dmin.month == 12 or (dmin.month == 11 and dmin.day >= 28), f"{label}: slowest in December ({dmin:%d %b})")
        check(27 < swing < 33, f"{label}: swing {swing:.1f} km/s (long video: 'around thirty')")
    ts = np.arange(9.4, 20.2, 1 / 30)
    check(all(abs(T.speed_kmh(t) - T.ride_kmh(t)) < 1 for t in ts), "ride: the gauge = Earth's true speed on the date shown, every frame")
    check(all(abs(T.cal(tm) - T.day(x)) < 1e-6 and (tm / T.BEAT) % 1 == 0 for tm, x in T.MONTHS),
          "the 1st of every month (Nov 2026 ... Jun 2028) lands on a beat")
    for tm, name in ((T.T_JUN1, "June"), (T.T_DEC, "December"), (T.T_JUN2, "June")):
        check(T.month_now(tm + 0.01).strftime("%B") == name, f"{tm:.1f} s shows {name}")
    tt = np.arange(0, T.DUR, 1 / T.FPS)
    cs = np.array([T.cal(t) for t in tt] + [T.D_END])
    check(np.all(np.diff(cs) > 0), "the calendar only moves forwards")
    check(np.allclose(T.earth_pos(T.D_END), T.earth_pos(T.D0), atol=1.0), f"two whole orbits per loop ({T.date_of(T.D0)} -> {T.date_of(T.D_END)})")
    pk = max(T.ride_kmh(t) for t in np.arange(T.T_JUN2, 20.2, 0.01))
    check(abs(round(pk, -3) - 886_000) <= 1000, f"payoff reading in June: {round(pk, -3):,.0f} km/h")


def seam():
    e = T.DUR - 1e-6
    s0, c0, R0 = T.camera(0.0)
    s1, c1, R1 = T.camera(e)
    check(abs(math.log10(s0) - math.log10(s1)) < 1e-4 and np.linalg.norm(c0 - c1) < 50 and np.allclose(R0, R1, atol=1e-6),
          f"camera at the seam = frame 0 (zoom {math.log10(s0):.4f} vs {math.log10(s1):.4f}, centre off by {np.linalg.norm(c0 - c1):.1f} km)")
    v0, v1 = (T.logs(0.01) - T.logs(0.0)) / 0.01, (T.logs(e) - T.logs(e - 0.01)) / 0.01
    check(abs(v0 - v1) < 0.01, f"zoom speed matches across the seam ({v0:.4f} vs {v1:.4f} decades/s)")
    check(T.speed_kmh(e) == 0 and T.gear(e)[:2] == (0, 0), "needle at 0 in first gear at the seam")
    check(abs((T.spin(e) - T.spin(0)) % (2 * math.pi)) < 1e-4 or abs((T.spin(e) - T.spin(0)) % (2 * math.pi) - 2 * math.pi) < 1e-3,
          "Earth's spin: whole turns per loop")
    import scene
    ends = [T.HEAD[1][1], T.FUNNEL[1], T.RIDE_LABEL[1], T.ORBIT_D[1], T.STREAKS[1], T.SHEET[1], T.ARROW[1],
            max(b for _, b in T.OBJ.values()), T.STEP[-1][1]]
    check(max(ends) < T.DUR - 0.1, f"payoff, labels, orbit, streaks, disk guide and arrows are gone by {max(ends):.2f} s")
    check(scene.gold_level(e) == 0 and T.HEAD[-1][0] + 0.25 < T.DUR, "gold off; the frame-0 headline is fully back before the seam")


def safe():
    from PIL import ImageFont
    import scene
    k = 1.0
    worst = []

    def box(x, y, s, f, anchor):
        l, t_, r, b = ImageFont.truetype(f[0], f[1]).getbbox(s, anchor=anchor)
        return x + l, y + t_, x + r, y + b

    fh, fp = (scene.F_HEAD, 104), (scene.F_HEAD, 76)
    for t0, t1, lines, ck in T.HEAD:
        f, lh = (fp, 90) if ck == "PAY" else (fh, 112)
        for i, s in enumerate(lines):
            worst.append((box(44, 236 + i * lh, s, f, "la"), s))
    worst.append((box(46, 236 + 194, T.FUNNEL[2], (scene.F_SEMI, 38), "la"), T.FUNNEL[2]))
    cx, cy, R = T.RING_C[0], T.RING_C[1], T.RING_R
    for labs in T.GEAR_LABELS:
        for j, lab in enumerate(labs):
            ang = math.radians(225 - 270 * j / 4)
            for slide in (-1, 0, 1):
                rr = R - (58 - 22 * slide)
                worst.append((box(cx + rr * math.cos(ang), cy - rr * math.sin(ang), lab, (scene.F_SEMI, 25), "mm"), lab))
    fnum = ImageFont.truetype(scene.F_NUM, 92)
    wn = fnum.getlength("886,000") + ImageFont.truetype(scene.F_SEMI, 34).getlength(" km/h")
    worst.append(((cx - wn / 2, 1262 - 70, cx + wn / 2, 1262), "readout"))
    for _, _, lab, note in T.STEP:
        worst.append((box(cx, 1318, scene.spaced(lab), (scene.F_HEAD, 36), "mm"), lab))
        worst.append((box(cx, 1362, note, (scene.F_SEMI, 27), "mm"), note))
    worst.append((box(cx, 1318, scene.spaced("SEPTEMBER"), (scene.F_HEAD, 36), "mm"), "SEPTEMBER"))
    # object labels, as they move: record the positions frame() hands to the text layer
    rec = {}
    orig = scene.text_layer

    def spy(t, W, H, pos):
        rec[t] = {kk: v for kk, v in pos.items()}
        return orig(t, W, H, {})
    scene.text_layer = spy
    for t in np.arange(0, T.DUR, 1 / 15):
        scene.frame(float(t), 360, 640, seed=0)
    scene.text_layer = orig
    for t, pos in rec.items():
        for key, (t0, t1) in T.OBJ.items():
            if key in pos and scene._win(t, t0, t1, 0.2, 0.25) > 0.02:
                x, y, lines, anchor = pos[key]
                x, y = x * 3, y * 3
                for i, s in enumerate(lines):
                    f = (scene.F_HEAD, 28) if i == 0 else (scene.F_SEMI, 25)
                    worst.append((box(x, y + i * 31, s, f, anchor), f"{key} '{s}' at {t:.2f} s"))
    bad = [(b, s) for b, s in worst if b[2] > 940 or b[1] < 220 or b[3] > 1500 or b[0] < 0]
    for b, s in bad[:6]:
        print(f"       outside: {s} box {tuple(round(v) for v in b)}")
    xs = max(b[2] for b, _ in worst)
    ys = (min(b[1] for b, _ in worst), max(b[3] for b, _ in worst))
    check(not bad, f"safe zones: {len(worst)} text boxes, right edge {xs:.0f} (<= 940), y {ys[0]:.0f}..{ys[1]:.0f} (220..1500)")
    words = " ".join(T.HEAD[1][2]).split()
    check(len(words) <= 6, f"payoff caption '{' '.join(T.HEAD[1][2])}' is {len(words)} words (<= 6)")


def kit():
    import scene
    cuts = json.loads((HERE / "cuts.json").read_text())
    check(cuts["cuts"] == [round(t, 4) for _, t in T.events()], f"cuts.json = the timeline's {len(cuts['cuts'])} beat events")
    check_onsets(HERE / "build/audio_a.wav", cuts["cuts"], roll=0.5)
    errs = scene.card()
    check(errs["bt709"] <= 2, f"colour card round trip as BT.709: max error {errs['bt709']}/255 (BT.601 would be {errs['bt601']})")
    for f, lufs in ((HERE / f"{NAME}.mp4", -14), (HERE / f"{NAME}_trendsync.mp4", -24)):
        check_format(f)
        check_loudness(f, lufs)
        check_loop(f)
    print("     frame 0 at feed size:", thumb(HERE / f"{NAME}.mp4", HERE / "build/thumb_200.png"))


if __name__ == "__main__":
    maths()
    seam()
    safe()
    if "--no-kit" not in sys.argv:
        kit()
    sys.exit(0 if summary() else 1)
