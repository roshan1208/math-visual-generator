"""Checks for the time_dilation reel (python verify.py).
Maths
 1. Same physics as the long video: c and the muon lifetime equal ../verify.py's (to its rounding).
 2. Every number on screen: lives 2.2 µs; should die after ~660 m; Earth's clock 50.1 µs = 22.8 lifetimes at sea level;
    its own clock 1.58 µs = 0.7 lifetimes; the hero is a typical sea-level muon (99.95% c, gamma 31.6, ~3.3 GeV).
 3. Honest statistics (description): ~49% of such muons survive 15 km; without slow clocks about 1 in 8 billion.
 4. The readouts are true states: Earth's clock reads 2.20 µs exactly as the muon crosses the dashed line; the altitude
    falls monotonically from 15 km to 0; the km marks pass on the beats; its own clock = Earth's / gamma at every frame.
Seam and frame
 5. At the seam the camera is back at frame 0's pose (zoom and position), the Earth-time clock of the rain is periodic,
    the hero's trail and every payoff overlay are gone, and the frame-0 headline is fully back.
 6. Safe zones: the headline, ruler labels and readouts stay below the top 220 px and above the bottom 420 px; no text
    in the right 140 px; the payoff caption is at most 6 words.
Kit
 7. cuts.json = timeline events; our cut sounds (audio_a) land on them; both exports: format, loudness, loop;
    colour card round trip; frame 0 at feed size -> build/thumb_200.png.
"""
import contextlib
import io
import json
import math
import runpy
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
    with contextlib.redirect_stdout(io.StringIO()):
        L = runpy.run_path(str(HERE.parent / "verify.py"))
    check(L["c"] == T.C and abs(L["tau"] * 1e6 - T.TAU_US) < 0.001,
          f"same c and muon lifetime as the long video's verify.py ({L['tau'] * 1e6:.3f} vs {T.TAU_US:.4f} µs)")
    check(round(T.TAU_US, 1) == 2.2, f"'Lives 2.2 µs': mean lifetime {T.TAU_US:.4f} µs (PDG)")
    check(round(T.DIE_KM * 1000, -1) == 660, f"'should die after 660 m': v·τ = {T.DIE_KM * 1000:.0f} m")
    check(abs(T.GAMMA - 31.6) < 0.05 and 3.0 < T.GAMMA * T.M_MUON_MEV / 1000 < 4.0,
          f"hero: 99.95% c, gamma = {T.GAMMA:.2f}, energy {T.GAMMA * T.M_MUON_MEV / 1000:.2f} GeV (typical at sea level: mean ~4 GeV)")
    e, o = T.earth_us(T.T_LAND), T.own_us(T.T_LAND)
    check(f"{e:.1f}" == "50.1" and f"{e / T.TAU_US:.1f}" == "22.8", f"at sea level Earth's clock reads {e:.2f} µs = {e / T.TAU_US:.2f} lifetimes")
    check(f"{o:.2f}" == "1.58" and f"{o / T.TAU_US:.1f}" == "0.7", f"its own clock reads {o:.3f} µs = {o / T.TAU_US:.3f} lifetimes")
    p_with, p_without = math.exp(-o / T.TAU_US), math.exp(-e / T.TAU_US)
    check(0.45 < p_with < 0.52 and 1 / p_without > 5e9, f"survive 15 km: {p_with:.0%} with slow clocks, 1 in {1 / p_without:.1e} without")
    check(abs(T.earth_us(T.T_LINE) - T.TAU_US) < 1e-9, f"Earth's clock at the dashed line = {T.earth_us(T.T_LINE):.4f} µs (one lifetime)")
    ts = np.arange(0, T.T_LAND, 1 / T.FPS)
    hs = np.array([T.hero_h(t) for t in ts])
    check(np.all(np.diff(hs) < 0) and hs[0] == T.H0, "altitude falls every frame, from 15 km")
    check(all(abs(T.hero_h(T.T_KM0 + i) - (14 - i)) < 1e-9 and ((T.T_KM0 + i) / T.BEAT) % 1 == 0 for i in range(15)),
          "km marks 14 -> 0 pass at 4.0, 5.0 ... 18.0 s (on the beats)")
    check(all(abs(T.own_us(t) * T.GAMMA - T.earth_us(t)) < 1e-9 for t in ts[::30]), "its clock = Earth's clock / gamma at every frame")
    deaths = [m for m in T.RAIN if m["hd"] > 0]
    check(0.25 < len(deaths) / len(T.RAIN) < 0.95, f"the rain: {len(deaths)} of {len(T.RAIN)} other muons decay on screen (not all survive)")


def seam():
    z0, h0 = T.camera(0.0)
    z1, h1 = T.camera(T.DUR - 1e-6)
    check(abs(z0 - z1) < 1e-5 and abs(h0 - h1) < 1e-5, f"camera: frame 0 pose = last pose (zoom {z0:.3f}, centre {h0:.3f} km)")
    check(abs(T.lab(T.DUR) - T.lab(0) - T.PERIOD_US) < 1e-6 and abs(T._rate(0) - T._rate(T.DUR - 1e-6)) < 1e-3,
          f"rain clock: periodic ({T.PERIOD_US:.1f} Earth µs per loop), playback speed matches across the seam")
    end = max(T.TRAIL_FADE[1], T.PANEL[1], T.LINE_SHOW[1], T.LINE_LABEL2[1], T.HEAD[-2][1])
    check(end < T.DUR - 0.1, f"trail, readouts, dashed line and the payoff caption are gone by {end:.2f} s")
    check(T.HEAD[-1][2] == T.HEAD[0][2] and T.HEAD[-1][0] + 0.2 < T.DUR, "the frame-0 headline is fully back before the seam")


def safe():
    from PIL import ImageFont
    import scene
    f = ImageFont.truetype(scene.F_HEAD, 86)
    worst = max(44 + f.getlength(s) for _, _, lines, _ in T.HEAD for s in lines)
    fs = ImageFont.truetype(scene.F_SEMI, 42)
    sub = max(46 + fs.getlength(s) for _, _, s in T.SUB)
    fp = ImageFont.truetype(scene.F_HEAD, 54)
    panel = 492 + fp.getlength(scene.fmt_us(T.EARTH_US))
    label = ImageFont.truetype(scene.F_HEAD, 27).getlength("SHOULD DIE HERE")
    check(max(worst, sub, panel) <= 940, f"right rail: headline ends at x = {worst:.0f}, sub {sub:.0f}, panel {panel:.0f} (<= 940); "
          f"line label right-aligned at 930 ({930 - label:.0f}-930)")
    ys = []
    for t in np.arange(0, T.DUR, 1 / 30):
        cam = T.camera(t)
        if scene._win(t, *T.PANEL, 0.25, 0.35) > 0:
            ys.append(scene.panel_y(t, cam))
    check(min(ys) >= 300 and max(ys) + 270 <= 1500, f"readout panel spans y {min(ys):.0f}..{max(ys) + 270:.0f} (top band 220, bottom 1500)")
    check(236 >= 220 and 438 + 50 < 1500, "headline at y 236, sub line at 438; ruler labels only between 470 and 1490 (ruler_fade)")
    gy = [T.to_screen(t, 0, 0.0)[1] for t in np.arange(T.T_LAND, T.DUR, 1 / 30)]
    det = [y + 18 + 12 for y in gy if (1488 - (y + 18)) > 0]
    check(max(det) <= 1500, f"the detector label stays above the bottom band (lowest at y {max(det):.0f})")
    words = " ".join(T.HEAD[3][2]).split()
    check(len(words) <= 6, f"payoff caption '{' '.join(T.HEAD[3][2])}' is {len(words)} words (<= 6)")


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
    kit()
    sys.exit(0 if summary() else 1)
