"""Checks for the paper_tube reel ("Same paper: which tube holds more?"): every number on screen (the two volumes, the ratio,
"29% MORE", the counter's popcorn count and "77%"), the fill level measured on the baked popcorn the hero draws (decoded
here from three/src/shots/data/paper_tube_reel.json, independently of sim.py), the popcorn's honesty (none escapes, none
inside a paper wall), the plan's Watch list, the text test, and the kit checks (format, safe zones; cuts, onsets, loudness and
the ending once audio and a draft exist). Loop: answer -> bet hard cut (the held answer cuts to frame 0's two sheets).
   python verify.py [--maths]"""
import base64
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "core"))
from reel.checks import check, check_format, check_safe, summary, thumb  # noqa: E402

SPEC = json.loads((HERE / "shots.json").read_text(encoding="utf-8"))
FRAME = json.loads((HERE / "frame.json").read_text(encoding="utf-8"))
NAME = json.loads((HERE / "reel.json").read_text(encoding="utf-8"))["name"]
D = json.loads((ROOT / "three/src/shots/data/paper_tube_reel.json").read_text(encoding="utf-8"))
HERO = (ROOT / "three/src/shots/paper_tube_reel.tsx").read_text(encoding="utf-8")
EV = {k: t for t, k in SPEC["events"]}
DUR = SPEC["dur"]
W_IN, H_IN = 8.5, 11.0                       # US Letter
# top/bottom bands, from the sleeve on, hold only scenery or the hero running off the frame edge: the machine's roof and the popcorn
# stream falling in from above (sleeve .. full), the lifted tube leaving through the top while the wide tube runs off the bottom of the
# follow shot (lift .. payoff), the counter's reflection under the tubes (after). All checked by eye on the peek frames; text never sits
# there (the frame's layout is fixed), and the right strip is checked the whole time.
FLOOR = [(EV["sleeve"], DUR)]


def vol(c, h):
    return c * c * h / (4 * math.pi)


def level(pos, rad, R, probe=0.25, step=0.05):
    """Mean height of the popcorn's rough top inside radius R: a 0.25 in probe disc dropped on a 0.05 in grid."""
    g = np.arange(-R, R + 1e-9, step)
    X, Z = np.meshgrid(g, g)
    m = X ** 2 + Z ** 2 <= (R - probe) ** 2
    X, Z = X[m], Z[m]
    top = np.zeros(X.size)
    for (x, y, z), r in zip(pos, rad):
        rr, d2 = (r + probe) ** 2, (X - x) ** 2 + (Z - z) ** 2
        top = np.maximum(top, np.where(d2 < rr, y + np.sqrt(np.maximum(rr - d2, 0)) - probe, 0))
    return float(top.mean())


def maths():
    vt, vw = vol(W_IN, H_IN), vol(H_IN, W_IN)
    check(round(vt, 1) == 63.2 and round(vw, 1) == 81.8, f"tall (8.5 round, 11 high) {vt:.2f} in^3; wide (11 round, 8.5 high) {vw:.2f} in^3")
    ratio = vw / vt
    check(abs(ratio - H_IN / W_IN) < 1e-12 and round((ratio - 1) * 100) == 29, f"wide / tall = 11 / 8.5 = {ratio:.4f}: 29% more")
    hdr = [s.replace("*", "").replace("\n", " ") for _, s in FRAME["header"]]
    check("29%" in hdr[-1], f"answer header says 29%: '{hdr[-1]}'")
    fill = vt / vw
    check(round(fill * 100, 1) == 77.3, f"the tall tube's contents fill the wide one to 8.5/11 = {fill:.4f} = 77.3%")
    # the tubes the hero builds: radius = circumference / 2 pi (edge to edge, no overlap), the same sheet both ways
    check(abs(D["RT"] - W_IN / (2 * math.pi)) < 1e-9 and abs(D["RW"] - H_IN / (2 * math.pi)) < 1e-9,
          f"tube radii {D['RT']:.4f} / {D['RW']:.4f} in = 8.5/2pi and 11/2pi (edges meet: no overlap seam)")
    pw, ph = float(re.search(r"const PW = ([\d.]+)", HERO).group(1)), float(re.search(r"PH = ([\d.]+)", HERO).group(1))
    check((pw, ph) == (W_IN, H_IN) and "makeSheet(PW, PH)" in HERO and "makeSheet(PH, PW)" in HERO,
          "Watch: both sheets are the same 8.5 x 11 in sheet (one built portrait, one landscape), shown side by side before rolling")
    check(HERO.count("<Tube ") == 2 and "lerp(bow, 1, smoother((t - v.roll) / 1.0))" in HERO,
          "Watch: the same seam on both (one curl for both sheets, to exactly one full turn: edges butt at the back, no overlap)")
    check("fillText" not in HERO and "strokeText" not in HERO, "Watch: no brand or lettering in the lobby (no text drawn in textures)")


def popcorn():
    n, nf = D["n"], D["nf"]
    P = np.frombuffer(base64.b64decode(D["pos"]), np.int16).reshape(nf, n, 3).astype(float) / 1000
    rad = np.array(D["rad"])
    fps, t0 = D["fps"], D["t0"]
    f_full = int(round((EV["lift"] - 0.05 - t0) * fps))
    lt, lw = level(P[f_full], rad, D["RT"]), level(P[-1], rad, D["RW"])
    check(abs(lt - D["HT"]) / D["HT"] < 0.01, f"tall tube at FULL: popcorn top {lt:.3f} in vs brim {D['HT']} in ({lt / D['HT']:.1%})")
    pct = lw / D["HW"]
    check(abs(pct - 8.5 / 11) < 0.015, f"measured on screen: the same popcorn fills the wide tube to {lw:.3f} in = {pct:.1%} "
          f"(formula 77.3%; popcorn's rough top +-1.5 pt)")
    check(abs(lw - D["level_wide"]) < 0.01 and abs(lt - D["level_full"]) < 0.01, f"the gold rings are drawn at the measured levels "
          f"({D['level_full']:.3f}, {D['level_wide']:.3f} in)")
    rho = np.hypot(P[:, :, 0], P[:, :, 2])
    spawned = np.arange(nf)[:, None] / fps >= np.array(D["ts"])[None, :]
    check(not (spawned & (rho > D["RW"])).any(), f"no piece ever leaves the tubes ({n} pieces, {nf} frames)")
    pre = int(round((EV["lift"] - t0) * fps))
    ovm = rho[:pre] + rad[None, :] - D["RT"]
    ov = ovm[spawned[:pre] & (P[:pre, :, 1] < D["HT"] - 0.4)]
    rim = int((ovm[spawned[:pre] & (P[:pre, :, 1] >= D["HT"] - 0.4) & (P[:pre, :, 1] < D["HT"])] > 0.06).sum())
    check(ov.max() < 0.06 and rim <= 2, f"before the lift no piece pushes more than {ov.max():.3f} in into the tall tube's wall "
          f"(soft contact); {rim} single-frame touch(es) of a piece landing on the rim")
    ov2 = (rho[-1] + rad - D["RW"]).max()
    check(ov2 < 0.06, f"settled in the wide tube: worst wall contact {ov2:.3f} in")
    sp = np.linalg.norm(P[-1] - P[-2], axis=1) * fps
    check(sp.max() < 3, f"popcorn at rest at the end of the simulation (fastest piece {sp.max():.2f} in/s); settled by {D['settle']} s, "
          f"payoff at {EV['payoff']} s")
    # the counter
    keys = FRAME["counter"]["keys"]
    nums = [int(v) for _, v, *rest in keys if not rest]
    check(nums == sorted(nums) and nums[-1] == int(((P[f_full, :, 1] < D["HT"]) & (rho[f_full] < D["RT"])).sum()) == n,
          f"POPCORN counter climbs 0 .. {nums[-1]} (every piece, counted as it drops inside the brim), never backwards")
    fin = keys[-1]
    check(fin[1] == f"{round(8.5 / 11 * 100)}%" and abs(pct * 100 - round(8.5 / 11 * 100)) < 1.5,
          f"final counter '{fin[1]}' ({fin[2]}) = 8.5/11 rounded; the drawn popcorn measures {pct:.1%} (within 1.5 pt)")


def text():
    hdr = [s.replace("*", "").replace("\n", " ") for _, s in FRAME["header"]]
    check(all(len(h.split()) <= 6 for h in hdr), f"headers <= 6 words: {' / '.join(hdr)}")
    check("HOLDS MORE" in hdr[0] and "HOLDS" in hdr[1] and "MORE" in hdr[1], "the answer reuses the question's words (HOLDS ... MORE)")
    check(not any(c in "".join(hdr) for c in "→≈÷/"), "no arrows, approximations or ratios in headers")
    chips = FRAME["chips"][0]
    check(chips["in"] < 2 and chips["items"][chips["win"]] == "WIDE" and chips["win_at"] == EV["payoff"],
          "chips TALL / WIDE / SAME show in the first 2 s; WIDE lights at the payoff")
    pay = EV["payoff"]
    check(0.55 <= pay / DUR <= 0.75 and DUR - pay >= 2.5, f"payoff at {pay} s ({pay / DUR:.0%}), answer held {DUR - pay:.1f} s")
    check(15 <= DUR <= 25, f"length {DUR} s (15-25)")


def kit():
    f = HERE / f"{NAME}.mp4"
    if not f.exists():
        f = HERE / "build/preview_480p.mp4"
    if not f.exists():
        f = HERE / "build/overview.mp4"
        print(f"INFO no draft yet: layout and safe zones checked on {f.name} (4 fps); format, loudness and onsets wait for the draft")
        check_safe(f, step=0.5, floor=FLOOR)
        return
    check_format(f, lo=15.0, hi=25.5)
    check_safe(f, floor=FLOOR)
    print("     frame 0 at feed size:", thumb(f, HERE / "build/thumb_200.png"))


if __name__ == "__main__":
    maths()
    popcorn()
    text()
    if "--maths" not in sys.argv:
        kit()
    sys.exit(0 if summary() else 1)
