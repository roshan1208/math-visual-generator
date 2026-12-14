"""Checks for the solar_motion reel, v2 (python verify.py [--no-kit]).
Maths
 1. The three step speeds: 1,670 km/h (equator, 40,075 km per 24 h), 107,000 km/h (29.78 km/s), 828,000 km/h (230 km/s,
    the long video's number).
 2. The geometry: the Sun's direction of travel is ~60 deg out of Earth's orbital plane; the orbital plane is ~60 deg
    to the galaxy's disk.
 3. The ride: Earth's speed round the galaxy = |Sun's velocity + Earth's orbital velocity|; fastest in June, slowest
    in December, a swing of ~30 km/s. With the Sun's own drift (U, V, W = 11.1, 12.24, 7.25 km/s, Schoenrich et al.
    2010) the peak moves to about June 2; without it, June 8. Either way: June.
 4. Independent cross-check: the same speeds from the published formula for Earth's velocity in galactic
    coordinates (Lee, Lisanti & Safdi 2013, JCAP 11, 033, arXiv:1307.5323, Eqs. B.4/B.7:
    V(t) = 29.79 km/s [e1 cos w(t - t1) + e2 sin w(t - t1)], t1 = the March equinox), which shares no code or rotation
    matrix with timeline.py: peak date, December low and both speeds must agree.
 5. The readouts are true states: from 9.3 s the gauge shows Earth's true speed on the date on screen; the 1st of each
    month lands on a beat; the calendar only moves forwards; the payoff lands on the true peak and the readout holds
    886,000 km/h to the last frame; December's readout is the year's low (779,000).
 6. The fine gear is honest: its dial ends read 750K and 900K and the needle sits at (v - 750K) / 150K of the arc;
    June is the only time the needle is in the red zone (880K+).
 7. The one-picture why: from the ride camera, Earth's June motion points along the Sun's path on screen and its
    December motion points against it (within 3 deg), and the forward part of Earth's motion has the matching sign.
Frame and words
 8. Safe zones (x <= 940, 220 <= y <= 1500) for every text item, as they move; every text item is >= 42 px; the
    payoff caption is <= 5 words a line; at most 3 lines of words in the middle of the frame at the payoff.
 9. Ending (hard loop): payoff at T_PAY, held to the last frame (gold, caption, readout); the full-video line arrives
    only after 1.4 s of hold.
Kit
 10. cuts.json = timeline events; our cut sounds land on them; format, loudness (-14 LUFS); the payoff is the loudest
     moment and the last second is not a fade (it ends on the landing chord); colour card round trip; frame 0 at feed
     size -> build/thumb_200.png.
"""
import datetime as dt
import json
import math
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[2] / "core"))
sys.path.insert(0, str(HERE))
from reel.checks import FF, check, check_format, check_loudness, check_onsets, summary, thumb  # noqa: E402
import timeline as T  # noqa: E402

NAME = json.loads((HERE / "reel.json").read_text())["name"]

# Lee, Lisanti & Safdi 2013, Eq. B.4: the ecliptic basis in galactic coordinates (2013 epoch), V = 29.79 km/s
LLS_E1 = np.array([0.9940, 0.1095, 0.003116])
LLS_E2 = np.array([-0.05173, 0.4945, -0.8677])
LLS_V = 29.79
EQUINOX_2027 = dt.datetime(2027, 3, 20, 14, 24)          # the March equinox, UTC (t1)


def lls_speed(d, v_sun):
    """km/s: |v_sun + Earth's orbital velocity| on reel calendar day d, from the published formula"""
    t1 = (EQUINOX_2027 - dt.datetime(2026, 1, 1)).total_seconds() / 86400
    w = 2 * math.pi / 365.25
    v = LLS_V * (LLS_E1 * math.cos(w * (d - t1)) + LLS_E2 * math.sin(w * (d - t1)))
    return float(np.linalg.norm(v_sun + v))


def maths():
    check(round(40_075 / 24, -1) == T.V_SPIN, f"spin at the equator: 40,075 km / 24 h = {40_075 / 24:,.0f} km/h -> {T.V_SPIN:,}")
    check(T.V_ORBIT == 107_000 and T.V_GAL == 828_000, f"orbit {T.V_EARTH} km/s = {T.V_EARTH * 3600:,.0f} km/h; "
          f"galaxy {T.V_SUN} km/s = {T.V_SUN * 3600:,.0f} km/h")
    lat = 90 - math.degrees(math.acos(T.TRAVEL @ T.N_ECL))
    tilt = math.degrees(math.acos(T.N_ECL[2]))
    check(abs(lat - 60) < 1 and abs(tilt - 60) < 1, f"travel is {lat:.1f} deg out of the orbital plane; orbit vs disk {tilt:.1f} deg")

    ds = np.arange(T.day(dt.date(2026, 9, 1)), T.day(dt.date(2026, 9, 1)) + T.P_YEAR, 0.05)
    peaks = {}
    for label, vs_ in (("model (230 km/s along l=90)", np.array([0, T.V_SUN, 0])), ("with the Sun's drift", np.array([11.1, 230 + 12.24, 7.25]))):
        v = np.array([T.galactic_speed(x, vs_) for x in ds])
        dmax, dmin = T.date_of(ds[v.argmax()]), T.date_of(ds[v.argmin()])
        peaks[label] = (ds[v.argmax()], ds[v.argmin()], v.max(), v.min())
        swing = v.max() - v.min()
        check(dmax.month == 6, f"{label}: fastest {v.max() * 3600:,.0f} km/h on {dmax:%d %b %Y}, slowest {v.min() * 3600:,.0f} on "
              f"{dmin:%d %b %Y}, swing {swing:.1f} km/s")
        check(dmin.month == 12, f"{label}: slowest in December ({dmin:%d %b})")
        check(27 < swing < 33, f"{label}: swing {swing:.1f} km/s (long video: 'around thirty')")

    # 4. the independent formula
    for label, vs_ in (("model (230 km/s along l=90)", np.array([0, T.V_SUN, 0])), ("with the Sun's drift", np.array([11.1, 230 + 12.24, 7.25]))):
        v = np.array([lls_speed(x, vs_) for x in ds])
        pk, mn, vmax, vmin = peaks[label]
        dpk, dmn = ds[v.argmax()] - pk, ds[v.argmin()] - mn
        # the published formula is zeroth order in the orbit's eccentricity (e = 0.0167 moves dates by up to 2e/w ~ 2 days;
        # their Eq. B.8 corrects it) on a 2013 basis: dates agree within 4 days, speeds within 0.3 km/s (~0.1 %)
        check(abs(dpk) <= 4 and abs(dmn) <= 4 and abs(v.max() - vmax) < 0.3 and abs(v.min() - vmin) < 0.3,
              f"cross-check (Lee, Lisanti & Safdi 2013), {label}: peak {T.date_of(ds[v.argmax()]):%d %b} "
              f"{v.max() * 3600:,.0f} km/h, low {T.date_of(ds[v.argmin()]):%d %b} {v.min() * 3600:,.0f} km/h "
              f"(ours: {dpk:+.1f} / {dmn:+.1f} days, {(v.max() - vmax) * 3600:+,.0f} / {(v.min() - vmin) * 3600:+,.0f} km/h)")

    # 5. readouts
    ts = np.arange(9.3, T.DUR, 1 / 30)
    check(all(abs(T.speed_kmh(t) - T.ride_kmh(t)) < 1 for t in ts), "ride: the gauge = Earth's true speed on the date shown, every frame")
    check(all(abs(T.cal(tm) - T.day(x)) < 1e-6 and (tm / T.BEAT) % 1 == 0 for tm, x in T.MONTHS),
          f"the 1st of every month ({T.MONTHS[0][1]:%b %Y} ... {T.MONTHS[-1][1]:%b %Y}) lands on a beat")
    tt = np.arange(0, T.DUR, 1 / T.FPS)
    dc = np.diff([T.cal(t) for t in tt])
    check(np.all(dc >= 0) and np.all(dc[tt[1:] > 1.0] > 0), "the calendar only moves forwards")
    pk_model = peaks["model (230 km/s along l=90)"][0]
    check(abs(T.cal(T.T_PAY) - pk_model) < 0.1, f"the payoff ({T.T_PAY} s) lands on the true peak, {T.date_of(T.cal(T.T_PAY)):%d %B %Y}")
    held = {round(T.readout_kmh(t), -3) for t in np.arange(T.T_PAY, T.DUR - 1e-6, 1 / T.FPS)}
    check(held == {886_000.0}, f"the readout holds {sorted(held)} km/h from the payoff to the last frame")
    check(T.month_now(T.T_DEC + 0.01).month == 12 and round(T.readout_kmh(T.T_DEC + 0.01), -3) == 779_000,
          f"December ({T.T_DEC} s) reads {round(T.readout_kmh(T.T_DEC + 0.01), -3):,.0f} km/h, the year's low")
    check(all(T.month_now(t).month == 6 for t in np.arange(T.T_PAY, T.DUR, 0.05)), "the month reads JUNE through the whole hold")

    # 6. the fine gear
    check(T.GEARS[3] == (750_000, 900_000) and T.GEAR_LABELS[3] == ("750K", "900K"), "fine gear: dial ends 750K and 900K")
    us = [(t, T.gauge_u(t), T.speed_kmh(t)) for t in np.arange(T.T_RIDE + 0.45, T.DUR - 1e-6, 1 / 60)]
    check(all(abs(u - (v - 750_000) / 150_000) < 1e-9 for _, u, v in us), "fine gear: needle = (v - 750K) / 150K of the arc")
    red = [t for t, u, _ in us if u >= T.RED_FROM[3]]
    check(all(T.month_now(t).month in (5, 6) for t in red) and T.month_now(T.T_PAY).month == 6,
          f"only May-June reaches the red zone (880K+): from {T.date_of(T.cal(min(red))):%d %b}, peaking in June")

    # 7. the picture of why
    _, _, R = T.camera(12.0)
    def screen_angle(d):
        vh = T.earth_vel(d)
        vh = vh / np.linalg.norm(vh)
        s_e, s_t = np.array([vh @ R[0], vh @ R[1]]), np.array([T.TRAVEL @ R[0], T.TRAVEL @ R[1]])
        return math.degrees(math.acos(np.clip(s_e @ s_t / np.linalg.norm(s_e) / np.linalg.norm(s_t), -1, 1))), float(vh @ T.TRAVEL)
    aj, fj = screen_angle(T.D_PK)
    ad, fd = screen_angle(peaks["model (230 km/s along l=90)"][1])
    check(aj < 3 and ad > 177 and fj > 0.45 and fd < -0.45,
          f"ride camera: June motion {aj:.1f} deg from the Sun's path on screen (forward part {fj:+.2f}), December {ad:.1f} deg ({fd:+.2f})")


def words():
    from PIL import ImageFont
    import scene
    boxes, sizes = [], []

    def box(x, y, s, f, anchor, what):
        sizes.append((f[1], what))
        l, t_, r, b = ImageFont.truetype(f[0], int(f[1])).getbbox(s, anchor=anchor)
        boxes.append(((x + l, y + t_, x + r, y + b), what))

    for t0, t1, lines, ck in T.HEAD:
        for i, s in enumerate(lines):
            if ck == "PAY":
                box(44, 236 if i == 0 else 360, s, (scene.F_HEAD, 104 if i == 0 else 60), "la", s)
            else:
                box(44, 236 + i * 112, s, (scene.F_HEAD, 104), "la", s)
    box(T.RING_C[0], 1420, T.FUNNEL[2], (scene.F_SEMI, 42), "mm", "funnel")
    cx, cy, R = T.RING_C[0], T.RING_C[1], T.RING_R
    for labs in T.GEAR_LABELS:
        for j, lab in enumerate(labs):
            ang = math.radians(225 - 270 * j)
            for slide in (-1, 0, 1):
                rr = R - (70 - 26 * slide)
                box(cx + rr * math.cos(ang) + (24 if j == 0 else -24), cy - rr * math.sin(ang), lab, (scene.F_SEMI, 42), "mm", lab)
    fnum, funit = ImageFont.truetype(scene.F_NUM, 112), ImageFont.truetype(scene.F_SEMI, 42)
    wn = fnum.getlength("886,000") + funit.getlength(" km/h")
    boxes.append(((cx - wn / 2, 1262 - 85, cx + wn / 2, 1262), "readout"))
    sizes += [(92, "readout"), (42, "km/h")]
    for lab in [x[2] for x in T.STEP] + ["SEPTEMBER", "DECEMBER"]:
        box(cx, 1326, scene.spaced(lab), (scene.F_HEAD, 46), "mm", lab)
    # object labels, as they move: record the positions frame() hands to the text layer
    rec = {}
    orig = scene.text_layer

    def spy(t, W, H, pos):
        rec[t] = dict(pos)
        return orig(t, W, H, {})
    scene.text_layer = spy
    for t in np.arange(0, T.DUR, 1 / 15):
        scene.frame(float(t), 360, 640, seed=0)
    scene.text_layer = orig
    for t, pos in rec.items():
        for key, (t0, t1) in T.OBJ.items():
            if key in pos and scene._win(t, t0, t1, 0.2, 0.25) > 0.02:
                x, y, lines, anchor = pos[key]
                box(x * 3, y * 3, lines[0], (scene.F_HEAD, 42), anchor, f"{key} at {t:.2f} s")
    bad = [(b, s) for b, s in boxes if b[2] > 940 or b[1] < 220 or b[3] > 1500 or b[0] < 0]
    for b, s in bad[:6]:
        print(f"       outside: {s} box {tuple(round(v) for v in b)}")
    xs = max(b[2] for b, _ in boxes)
    ys = (min(b[1] for b, _ in boxes), max(b[3] for b, _ in boxes))
    check(not bad, f"safe zones: {len(boxes)} text boxes, right edge {xs:.0f} (<= 940), y {ys[0]:.0f}..{ys[1]:.0f} (220..1500)")
    small = [w for s, w in sizes if s < 42]
    check(not small, f"every text item is >= 42 px at 1080 wide (smallest {min(s for s, _ in sizes)} px){': ' + str(small[:3]) if small else ''}")
    for line in T.HEAD[1][2]:
        check(len(line.split()) <= 5, f"payoff line '{line}' is {len(line.split())} words (<= 5)")
    live = [k for k, (a, b) in T.OBJ.items() if a <= T.T_PAY + 0.5 <= b]
    check(not live, f"at the payoff only the caption, the readout + month and the dial ends are on screen (object labels: {live or 'none'})")


def ending():
    import scene
    e = T.DUR - 1e-6
    check(T.T_PAY / T.DUR <= 0.85 and T.DUR - T.T_PAY >= 2.5,
          f"payoff at {T.T_PAY:.1f} s ({T.T_PAY / T.DUR:.0%} of {T.DUR:.0f} s), held {T.DUR - T.T_PAY:.1f} s to the last frame")
    check(scene.gold_level(e) == 1 and T.HEAD[1][1] > T.DUR and T.RIDE_LABEL[1] > T.DUR,
          "the last frame is the held payoff: gold ring, caption, 886,000 km/h, JUNE")
    check(T.FUNNEL[0] - T.T_PAY >= 1.4, f"'{T.FUNNEL[2]}' arrives {T.FUNNEL[0] - T.T_PAY:.1f} s after the payoff, small, under the readout")
    check(T.cal(0.0) == T.D0 and scene.gold_level(0.0) == 0, "frame 0 is the v1 thumbnail pose (June solstice, needle at 0, no gold)")


def momentary(vid):
    r = subprocess.run([FF, "-hide_banner", "-nostats", "-i", str(vid), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True)
    pts = re.findall(r"t:\s*([0-9.]+)\s+TARGET.*?M:\s*(-?[0-9.]+)", r.stderr)
    return np.array([(float(a), float(b)) for a, b in pts])


def kit():
    import scene
    cuts = json.loads((HERE / "cuts.json").read_text())
    check(cuts["cuts"] == [round(t, 4) for _, t in T.events()], f"cuts.json = the timeline's {len(cuts['cuts'])} beat events")
    check_onsets(HERE / "build/audio_a.wav", cuts["cuts"], roll=0.5)
    errs = scene.card()
    check(errs["bt709"] <= 2, f"colour card round trip as BT.709: max error {errs['bt709']}/255 (BT.601 would be {errs['bt601']})")
    f = HERE / f"{NAME}.mp4"
    check_format(f)
    check_loudness(f, -14)
    m = momentary(f)
    t_loud = m[np.argmax(m[:, 1]), 0]
    check(T.T_PAY <= t_loud <= T.T_PAY + 0.8, f"the loudest moment is the payoff ({t_loud:.1f} s, {m[:, 1].max():.1f} LUFS momentary)")
    last = m[m[:, 0] >= T.DUR - 1.0, 1]
    land = m[(m[:, 0] >= T.T_LAND) & (m[:, 0] <= T.T_LAND + 0.6), 1].max()
    check(last.min() > -20, f"it ends on the landing chord, not a fade: {land:.1f} LUFS at {T.T_LAND:.0f} s, "
          f"{last.min():.1f} LUFS at the lowest in the last second")
    print("     frame 0 at feed size:", thumb(f, HERE / "build/thumb_200.png"))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    maths()
    words()
    ending()
    if "--no-kit" not in sys.argv:
        kit()
    sys.exit(0 if summary() else 1)
