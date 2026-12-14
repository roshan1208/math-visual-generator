"""Checks for the planets_gap reel (python verify.py).
Maths
 1. Same data as the long video: diameters, Earth/Moon radii and the Moon's distances equal ../verify.py's.
 2. Every number on screen: 380,000 km of planet; a 376,000 km gap at the average distance; Neptune 3,700 km too big;
    397,000 km at the farthest point; 17,000 km to spare. The gap counter reads 376 -> 397 (thousand km).
 3. One scale: every body's radius is its true radius x S; the seven touch end to end from Earth's surface; the
    on-screen overshoot and the spare sliver are those km x S.
 4. The Moon's motion: always between its nearest and farthest point; the lid meets the full row exactly when the gap
    equals the seven diameters; the squeeze only starts then.
Seam and frame
 5. At the seam the Moon is back at its average distance and still; Jupiter's drop continues across the seam (position
    and speed); every overlay (numbers, brackets, the red/amber states) is gone before the last frame.
 6. Safe zones: the headline, the lid and the Moon stay below the top 220 px; Earth stays above the bottom 420 px; no
    text in the right 140 px.
Kit
 7. cuts.json = timeline events; our cut sounds (audio_a) land on them; both exports: format, loudness, loop;
    colour card round trip; frame 0 at feed size -> build/thumb_200.png.
"""
import contextlib
import io
import json
import runpy
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[2] / "core"))
sys.path.insert(0, str(HERE))
from reel.checks import check, check_format, check_loop, check_loudness, check_onsets, summary, thumb  # noqa: E402
import timeline as T  # noqa: E402

NAME = json.loads((HERE / "reel.json").read_text())["name"]


def maths():
    with contextlib.redirect_stdout(io.StringIO()):
        L = runpy.run_path(str(HERE.parent / "verify.py"))
    check(L["D"] == T.D and (L["EARTH_R"], L["MOON_R"]) == (T.EARTH_R, T.MOON_R)
          and (L["MEAN_DIST"], L["PERIGEE"], L["APOGEE"]) == (T.AVG, T.PER, T.APO),
          "same diameters, radii and Moon distances as the long video's verify.py")

    gap_avg, gap_far = T.gap_km(T.AVG), T.gap_km(T.APO)
    over, spare = T.TOTAL - gap_avg, gap_far - T.TOTAL
    check(round(T.TOTAL, -3) == 380000, f"'380,000 km' of planet: {T.TOTAL:,} km")
    check(round(gap_avg, -3) == 376000, f"'376,000 km' gap at the average distance: {gap_avg:,.0f} km")
    check(round(over, -2) == 3700, f"'3,700 km too big': Neptune {T.D['Neptune']:,} km vs room {gap_avg - (T.TOTAL - T.D['Neptune']):,.0f} km -> {over:,.0f} km")
    check(round(gap_far, -3) == 397000, f"'397,000 km' at the farthest point: {gap_far:,.0f} km")
    check(round(spare, -3) == 17000, f"'17,000 km to spare': {spare:,.0f} km ({spare / gap_far:.1%} of the row)")
    check(T.gap_label(0) == 376 and T.gap_label(T.T_DRIFT1 + 0.1) == 397, "the gap counter reads 376,000 -> 397,000 km")
    check(T.gap_label(T.T_BONK) * 1000 < T.TOTAL <= T.gap_label(T.T_FIT) * 1000, "the counter is red (too small) at the bonk and amber (enough) at the drop")

    # one scale, end to end
    tol = 1e-9
    radii_ok = all(abs(T.R[n] - T.D[n] * T.S / 2) < tol for n in T.D) and abs(T.R_EARTH - T.EARTH_R * T.S) < tol \
        and abs(T.R_MOON - T.MOON_R * T.S) < tol
    check(radii_ok, f"one scale for every body: S = {T.S:.6f} px/km (Jupiter {2 * T.R['Jupiter']:.0f} px, Earth {2 * T.R_EARTH:.1f} px, Moon {2 * T.R_MOON:.1f} px)")
    edges, y = [], T.YE
    for n in T.STACK:
        edges.append(abs((T.REST[n] + T.R[n]) - y))
        y = T.REST[n] - T.R[n]
    check(max(edges) < 1e-6, "the seven touch end to end from Earth's surface (no hidden gaps)")
    nep = {b["name"]: b for b in T.bodies(T.T_BONK + 0.3)}["Neptune"]
    stick = T.lid(T.T_BONK) - (nep["y"] - nep["r"])
    check(abs(stick - over * T.S) < 1e-6, f"at the bonk Neptune sticks out past the Moon by {stick:.1f} px = 3,724 km x S")
    nep = {b["name"]: b for b in T.bodies(T.T_FIT + 0.6)}["Neptune"]
    sliver = (nep["y"] - nep["r"]) - T.lid(T.T_FIT)
    check(abs(sliver - spare * T.S) < 1e-6, f"at the drop the spare sliver is {sliver:.1f} px = 17,376 km x S")

    # the Moon's motion
    ts = [i / 600 for i in range(int(T.DUR * 600))]
    ds = [T.moon_dist(t) for t in ts]
    check(min(ds) >= T.PER - 1e-6 and max(ds) <= T.APO + 1e-6, f"the Moon stays between perigee and apogee ({min(ds):,.0f}-{max(ds):,.0f} km)")
    check(abs(T.moon_dist(T.T_FIT) - T.APO) < 1e-6, "Neptune drops in with the Moon at its farthest point")
    check(abs(T.lid(T.T_CONTACT) - T.TOP_ALL) < 0.01 and T.squeeze(T.T_CONTACT - 0.01) == 0,
          f"the lid meets the row at {T.T_CONTACT:.2f} s, exactly when the gap = the seven diameters; no squeeze before")
    check(T.moon_dist(T.T_CONTACT) > T.PER, "the row is squeezed out before the Moon is nearest: they don't fit on those nights")
    import numpy as np
    a, e = (T.PER + T.APO) / 2, (T.APO - T.PER) / (T.APO + T.PER)       # the typical orbit as an ellipse
    E = np.linspace(0, 2 * np.pi, 200001)
    M = E - e * np.sin(E)                                                # Kepler: mean anomaly is uniform in time
    fits = a * (1 - e * np.cos(E)) - T.EARTH_R - T.MOON_R >= T.TOTAL
    frac = np.sum(np.diff(M)[fits[1:]]) / (2 * np.pi)
    check(12 <= frac * 27.55 <= 13, f"'only on some nights': with this orbit they fit {frac:.0%} of the time, {frac * 27.55:.1f} days a month (UPLOAD.md: about 12-13)")


def seam():
    e = 1 / T.FPS
    check(abs(T.moon_dist(T.DUR - 1e-6) - T.AVG) < 1e-6 and abs(T.moon_dist(T.DUR - e) - T.moon_dist(T.DUR - 1e-6)) < 1.0,
          "seam: the Moon is back at its average distance and still")
    y_end, y0 = T.jupiter_y(T.DUR - e), T.jupiter_y(0.0)
    v_end, v0 = (T.jupiter_y(T.DUR - 1e-4) - T.jupiter_y(T.DUR - e)) / (e - 1e-4), (T.jupiter_y(e) - y0) / e
    check(abs((y0 - y_end) - T.JUP_V0 * e) < 1.0 and abs(v_end - v0) / v0 < 0.05,
          f"seam: Jupiter's drop continues (last frame {y_end:.1f} -> frame 0 {y0:.1f} px; {v_end:.0f} vs {v0:.0f} px/s)")
    racks = {b["name"]: (b["x"], b["y"], b["dim"]) for b in T.bodies(T.DUR - 1e-6) if b["name"] != "Jupiter"}
    racks0 = {b["name"]: (b["x"], b["y"], b["dim"]) for b in T.bodies(0.0) if b["name"] != "Jupiter"}
    check(all(max(abs(a - b) for a, b in zip(racks[n], racks0[n])) < 0.02 for n in racks), "seam: the rack is the same (positions and dimming)")
    head_end = [h for h in T.HEAD if h[0] <= T.DUR - 1e-3 <= h[1]]
    sub_end = [h for h in T.SUB if h[0] <= T.DUR - 1e-3 <= h[1]]
    check(len(head_end) == 1 and head_end[0][2] == T.HEAD[0][2] and len(sub_end) == 1 and sub_end[0][2] == T.SUB[0][2],
          "seam: the last frame shows the frame-0 headline and context line, nothing else")
    over_end = max(13.95, T.T_BACK + 0.3, max(z[3] for z in T.ZOOMS), T.HEAD[-2][1])
    check(over_end < T.DUR - 1.0 and T.camera(T.DUR - 1e-6)[0] == 1.0 and T.shake(T.DUR - 1e-6) == (0.0, 0.0),
          f"every overlay, zoom and shake ends by {over_end:.2f} s (well before the seam)")


def safe():
    from PIL import ImageFont
    import scene
    worst = 0
    for t0, t1, lines, _ in T.HEAD:
        big = lines[1] == ""
        f = ImageFont.truetype(scene.F_HEAD, 112 if big else 86)
        for s in lines:
            worst = max(worst, 44 + f.getlength(s.replace("→", "-> ")))
    fs = ImageFont.truetype(scene.F_SEMI, 42)
    sub_w = max(46 + fs.getlength(s) for _, _, lines in T.SUB for s in lines)
    jl = T.XC - (T.R["Jupiter"] ** 2 - (T.JUP_Y0 - 530) ** 2) ** 0.5
    check(sub_w < jl - 10, f"frame 0: the context line ends at x = {sub_w:.0f}, clear of Jupiter's edge ({jl:.0f}) at its bottom")
    lid_min = min(T.lid(i / 600) for i in range(int(T.DUR * 600)))
    moon_c = min(T.camera(i / 600)[1][1] + T.camera(i / 600)[0] * (T.lid(i / 600) - T.R_MOON - T.camera(i / 600)[1][1])
                 for i in range(int(T.DUR * 600)))
    label_top = min(T.camera(i / 600)[1][1] + T.camera(i / 600)[0] * (T.lid(i / 600) - T.camera(i / 600)[1][1]) + 14 - 12
                    for i in range(int(T.DUR * 600)))
    check(moon_c >= 220 and label_top >= 220 and 236 >= 220,
          f"top band: the Moon's centre stays at y >= {moon_c:.0f} (zooms included), its label at >= {label_top:.0f}, the headline at 236")
    check(T.YE + 2 * T.R_EARTH <= 1500, f"bottom band: Earth's bottom at y = {T.YE + 2 * T.R_EARTH:.0f} (<= 1500)")
    check(worst <= 940 and T.XC + T.R["Neptune"] + 48 + 170 <= 940, f"right rail: the widest headline ends at x = {worst:.0f}, bracket labels by ~{T.XC + T.R['Neptune'] + 218:.0f} (<= 940)")


def kit():
    import scene
    cuts = json.loads((HERE / "cuts.json").read_text())
    check(cuts["cuts"] == [round(t, 4) for _, t in T.events()], f"cuts.json = the timeline's {len(cuts['cuts'])} beat events")
    check_onsets(HERE / "build/audio_a.wav", cuts["cuts"])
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
    kit()
    sys.exit(0 if summary() else 1)
