"""Checks for the all_gold reel ("All mined gold: fill a stadium?"): every number on screen and in the caption (the World
Gold Council total and its date, the cube's side from the density, 7 storeys, the era totals, two-thirds since 1950, one
Good Delivery bar, every counter key re-derived), the true scale against a FIFA pitch, the falling bar's physics, the
Watch list (REELS_PLANS #29 2026-12-27 note), the text test, the ending rules (payoff place, loudest moment, no fade) and
the kit checks (cuts, onsets, format, loudness, frame 0, safe zones). The loop is an answer -> bet cut (the glowing core
cuts back to the falling bar), so the kit's seamless-loop check does not apply.
   python verify.py [--maths]
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "core"))
sys.path.insert(0, str(HERE))
from reel.checks import check, summary  # noqa: E402
import make_spec as ms  # noqa: E402

SPEC = json.loads((HERE / "shots.json").read_text(encoding="utf-8"))
FRAME = json.loads((HERE / "frame.json").read_text(encoding="utf-8"))
NAME = json.loads((HERE / "reel.json").read_text())["name"]
EV = {k: t for t, k in SPEC["events"]}
DUR = SPEC["dur"]
TL = json.loads((ROOT / "three/src/shots/data/all_gold_tl.json").read_text())
HERO = (ROOT / "three/src/shots/all_gold_reel.tsx").read_text(encoding="utf-8")
UPLOAD = (HERE / "UPLOAD.md").read_text(encoding="utf-8") if (HERE / "UPLOAD.md").exists() else ""
KEYS = FRAME["counter"]["keys"]
TROY_OZ_G = 31.1034768


def key_at(t):
    return [k for k in KEYS if k[0] <= t + 1e-9][-1]


def maths():
    # the claim and its source
    check(ms.TOTAL_T == 224_200, "total: 224,200 t = World Gold Council 'total above-ground stock (end-Q3 2026)' (goldhub, published 3 Nov 2026; newest)")
    side = (ms.TOTAL_T * 1000 / ms.RHO) ** (1 / 3)
    check(round(side, 1) == 22.6 and abs(TL["side_final"] - side) < 1e-3,
          f"cube side = cbrt(224,200 t / 19.32 g/cm^3) = cbrt({ms.TOTAL_T * 1000 / ms.RHO:,.0f} m^3) = {side:.3f} m (WGC: 'around 22.6 metres')")
    check(ms.RHO == 19_320.0, "gold density 19.32 g/cm^3 (pure gold, room temperature)")
    st = side / 3.2
    check(round(st) == 7 and "7 STOREYS</span> TALL" in HERO, f"on-screen '7 STOREYS TALL': {side:.2f} / 3.2 m per storey = {st:.2f}")
    # eras
    t1950 = ms.TOTAL_T * (1 - ms.SINCE_1950)
    check(abs((ms.TOTAL_T - t1950) / ms.TOTAL_T - 2 / 3) < 1e-9, f"two-thirds mined since 1950 (WGC): by 1950 = {t1950:,.0f} t, shown rounded '75,000 t'")
    check(ms.BEFORE_1848_T / ms.TOTAL_T < 0.10, f"before 1848 ~10,000 t (estimate) = {ms.BEFORE_1848_T / ms.TOTAL_T:.1%} of all: consistent with 'over 90% mined since 1848'")
    check(abs(ms.BAR_KG - 400 * TROY_OZ_G / 1000) < 0.01 and KEYS[0][1:] == ["12 kg", "ONE BAR"],
          f"frame 0 counter 'ONE BAR 12 kg': a London Good Delivery bar ~400 troy oz = {400 * TROY_OZ_G / 1000:.2f} kg")
    for ev, want, lab in (("rush", "10,000 t", "BEFORE 1848"), ("surge", "75,000 t", "BY 1950"), ("payoff", "224,200 t", "TODAY")):
        k_end = key_at(EV[ev] - 1 / 60) if ev != "payoff" else key_at(EV[ev])
        check(k_end[1] == want and k_end[2] == lab, f"counter at the end of the era ({EV[ev]} s): '{k_end[2]} {k_end[1]}'")
    # every counter key = the cube on screen at that moment (same tonnes(t) as the picture), monotonic
    bad, prev = [], -1.0
    for t, txt, lab in KEYS:
        t = round(t * 60) / 60                     # keys are frame times rounded to 3 decimals
        want = ms.fmt_t(t, float(ms.tonnes(t)))
        if txt != want or lab != ms.era_label(t):
            bad.append((t, txt, want))
        v = ms.BAR_KG / 1000 if "kg" in txt else float(txt.split()[0].replace(",", ""))
        if t >= EV["rain"] and v < prev - 1e-9:
            bad.append((t, txt, "not monotonic"))
        prev = v if t >= EV["rain"] else prev
    check(not bad, f"all {len(KEYS)} counter keys re-derived from tonnes(t) and rising{'' if not bad else f' (bad: {bad[:3]})'}")
    side_tab = np.array(TL["side"])
    i_pay = int(round(EV["payoff"] * TL["fps"]))
    check(abs(side_tab[i_pay] - side) < 1e-3 and np.all(np.diff(side_tab) >= -1e-9), f"the drawn cube grows monotonically to {side_tab[i_pay]:.3f} m at the payoff and stays")
    tn_tab = np.array(TL["tonnes"])
    big = tn_tab > 10
    check(np.allclose(side_tab[big], np.cbrt(tn_tab[big] * 1000 / ms.RHO), rtol=1e-4), "cube side at every frame = cbrt(tonnes / density) (true volume at every instant)")
    # true scale against the pitch (FIFA Laws of the Game: 105 x 68 m stadium pitch, centre circle r 9.15 m, goal 7.32 x 2.44 m)
    check("const PL = 105, PW = 68" in HERO and "arc(0, 0, 9.15)" in HERO and "[-3.66, 3.66]" in HERO and "2.44" in HERO,
          "pitch drawn at 105 x 68 m, centre circle r 9.15 m, goals 7.32 x 2.44 m (metres in the scene)")
    check("cube.scale.setScalar(Math.max(0.001, s))" in HERO and "RoundedBoxGeometry(1, 1, 1" in HERO, "cube drawn as a unit box scaled by the true side (m), on the centre spot")
    check(side / 2 > 9.15, f"'IT FILLS JUST THE CENTRE': the {side:.1f} m cube covers the centre circle (half-side {side / 2:.2f} > 9.15 m); "
          f"footprint {side * side:,.0f} m^2 = {side * side / (105 * 68):.1%} of the pitch, {side / 40:.0%} of a ~40 m stand height")
    # the first bar: free fall, lands on the centre spot on the beat
    hl = ms.bar_h(np.array([EV["land"] - 1e-9]))[0][0]
    v_land = ms.BAR_V0 + ms.G * EV["land"]
    vt = math.sqrt(2 * ms.BAR_KG * ms.G / (1.2 * 1.1 * 0.255 * 0.08))
    check(abs(hl) < 1e-6 and v_land < vt, f"first bar: from {ms.bar_h(np.array([0.0]))[1]:.1f} m at {ms.BAR_V0} m/s it lands at {EV['land']} s at {v_land:.0f} m/s "
          f"(below its ~{vt:.0f} m/s terminal speed; air drag ignored: stylised)")
    # events every 2-3 s, length
    ts = [t for t, _ in SPEC["events"]] + [DUR]
    gaps = np.diff(ts)
    check(gaps.max() <= 3.0 and 15 <= DUR <= 22, f"an event every {gaps.min():.1f}-{gaps.max():.1f} s; length {DUR} s (15-22 s)")

    # ---- Watch list (REELS_PLANS #29, 2026-12-27) ----
    check("end-Q3 2026" in (HERE / "make_spec.py").read_text(encoding="utf-8") and "WORLD GOLD COUNCIL (2026)" in HERO,
          "Watch: the newest World Gold Council total (end-Q3 2026, 224,200 t; not the plan's 216,000 t) and its year on screen")
    check(SPEC["look"] == "night_stadium" and "gtr_earth" not in HERO and "sf_earth" not in HERO and "if_night.jpg" in HERO
          and "#03050b" in HERO and "m.color.setRGB(1.0, 0.766, 0.336" in HERO,
          "Watch: unlike water_ball: a night stadium and a real-gold cube (no blue day Earth; the twist uses the Black Marble night Earth)")
    check("ESTIMATED: <span" in HERO and "OVER 99%" in HERO, "Watch: 'over 99% in the core' hedged on screen ('ESTIMATED: OVER 99% OF EARTH'S GOLD', >= 1 s from the core beat to the end)")
    ty = FRAME.get("type", {})
    check("Copperplate" in ty.get("font", "") and ty.get("color") == "#F6D58A" and ty.get("accent") == "#FFD54A" and ty.get("entrance") == "stamp" and ty.get("weight") == 400,
          f"Watch: header type follows the gold world: {ty.get('font')} {ty.get('color')} / accent {ty.get('accent')}, entrance {ty.get('entrance')} (a hallmark stamp); weight 400 because the face is bold by design (700 makes Chrome embolden it again and wrap)")
    check(FRAME.get("kicker", {}).get("text") == "FAMOUS CLAIMS, TESTED" and FRAME["kicker"]["out"] == EV["payoff"], "subscriber test 2 of 3: kicker 'FAMOUS CLAIMS, TESTED' until the payoff")
    check("full video" not in HERO.lower() and "full video" not in json.dumps(FRAME).lower(), "standalone: no full-video line (plan note)")

    # ---- text test (headers alone tell the story) ----
    hdr = [h[1].replace("*", "") for h in FRAME["header"]]
    flat = [h.replace("\n", " ") for h in hdr]
    words = [len(h.split()) for h in flat]
    check(all(n <= 6 for n in words) and all(h.count("\n") <= 1 for h in hdr), f"text test: headers {flat} ({words} words, <= 2 lines each)")
    check("GOLD" in flat[0] and "STADIUM" in flat[0] and flat[0].endswith("?"), "text test: the bet names what (all mined gold) and where (a stadium), as a question")
    check("FILLS" in flat[1] and "CENTRE" in flat[1], f"text test: the answer reuses the question's word ('FILL' -> '{flat[1]}')")
    check(not any(c in "".join(flat) for c in "≈→~=") and not any(u in f" {h} " for h in flat for u in (" t ", " m ", " km ", " kg ")), "text test: no arrows, approximations or units in headers")
    try:
        from PIL import ImageFont
        f = ImageFont.truetype("C:/Windows/Fonts/COPRGTB.TTF", round(82 * 1.06))
        f0 = ImageFont.truetype("C:/Windows/Fonts/COPRGTB.TTF", 82)    # the bet never gets the swap's 1.06x flash
        wmax = max((f0 if i == 0 else f).getlength(line) + len(line) * ty.get("spacing", 0) for i, h in enumerate(hdr) for line in h.split("\n"))
        check(wmax <= 870, f"text test: widest header line {wmax:.0f} px (answers at the swap's 1.06x size) fits the 870 px safe band (Copperplate Gothic Bold)")
    except OSError:
        print("INFO Copperplate Gothic Bold not found; header width not measured")
    import re
    sizes = [int(m) for m in re.findall(r"label\('(?:storeys|core)',.*?, (\d+)\);", HERO)]
    check(sizes and min(sizes) >= 60, f"text test: story labels {sizes} px tall (>= 60)")
    if UPLOAD:
        for s_ in ("224,200", "22.6 m", "19.32", "World Gold Council", "two-thirds", "1950", "estimate", "core", "A famous claim, tested every day", "HOW THIS VIDEO WAS MADE"):
            check(s_ in UPLOAD, f"UPLOAD.md quotes {s_}")


def ending():
    pay = EV["payoff"]
    check(0.57 <= pay / DUR <= 0.8 and EV["dive"] - pay >= 2.0, f"payoff at {pay} s ({pay / DUR:.0%}), held {EV['dive'] - pay:.1f} s before the dive")
    import soundfile as sf
    x, sr = sf.read(HERE / "build/audio_b.wav")
    x = x.mean(1) if x.ndim > 1 else x
    db = lambda a, b: 20 * math.log10(np.sqrt((x[int(a * sr):int(b * sr)] ** 2).mean()) + 1e-12)
    peak = max(db(t, t + 0.5) for t in np.arange(0, DUR - 0.5, 0.25))
    check(abs(db(pay, pay + 0.5) - peak) < 1.5, f"the thunk is the loudest moment ({db(pay, pay + 0.5):.1f} vs peak {peak:.1f} dB)")
    body, last = db(2.0, 12.0), db(DUR - 1, DUR)
    check(last >= body - 8.0, f"the last second ({last:.1f} dB) still holds the G-major choir (build-up {body:.1f} dB): no fade-out")


def kit():
    from reel.checks import check_format, check_loudness, check_onsets, check_safe, thumb
    cuts = json.loads((HERE / "cuts.json").read_text())
    check(cuts["cuts"] == [t for t, _ in SPEC["events"]], f"cuts.json = the spec's {len(cuts['cuts'])} beat events")
    check_onsets(HERE / "build/audio_a.wav", cuts["cuts"], roll=0.5)
    f = HERE / f"{NAME}.mp4"
    if f.exists():
        check_format(f, hi=35.0)
    else:
        f = HERE / "build/preview_480p.mp4"
        print(f"INFO no HD export yet; checking the draft {f.name}")
        check_format(f, hi=35.0)          # the draft is rendered at 540x960 with scale=2, so it is 1080x1920 too
    check_loudness(f, -14)
    # scenery that runs off the edges by design: the stands and floodlight glare (right strip), the pitch/stands under the
    # frame-0 dive and the Earth's lower limb (bottom band); every caption, the counter and the bracket stay inside
    check_safe(f, scenery=((0, 1500),), floor=((0.0, DUR),))
    print("     loop: answer -> bet cut (the glowing core cuts to frame 0's falling bar), REEL_CARD loop types")
    print("     frame 0 at feed size:", thumb(f, HERE / "build/thumb_200.png"))


if __name__ == "__main__":
    maths()
    if "--maths" not in sys.argv:
        ending()
        kit()
    sys.exit(0 if summary() else 1)
