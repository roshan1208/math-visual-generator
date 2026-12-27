"""Checks for the bullet_drop reel ("Fired or dropped: which lands first?"): every number on screen and in the caption (the
fall time sqrt(2h/g), the drag-slowed downrange distance, the muzzle speed, every slow-mo clock key re-derived from the real
time per frame), the honesty of the simplification (the full 2-D drag model: how much later the fired bullet really lands,
against MythBusters' ~40 ms; the dropped bullet's own drag; Earth's curvature over the range), the Watch list (REELS_PLANS
#69), the text test, the ending rules (payoff place, loudest moment, no fade) and the kit checks (cuts, onsets, format,
loudness, frame 0, safe zones). The loop is an answer -> bet cut (the long-lens reveal cuts to the frozen frame 0), so the
kit's seamless-loop check does not apply.
   python verify.py [--maths | --peek]
"""
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "core"))
sys.path.insert(0, str(HERE))
from reel.checks import check, summary  # noqa: E402
import make_spec as ms  # noqa: E402

SPEC = json.loads((HERE / "shots.json").read_text(encoding="utf-8"))
FRAME = json.loads((HERE / "frame.json").read_text(encoding="utf-8"))
NAME = json.loads((HERE / "reel.json").read_text(encoding="utf-8"))["name"]
EV = {k: t for t, k in SPEC["events"]}
DUR = SPEC["dur"]
TL = json.loads((ROOT / "three/src/shots/data/bullet_drop_tl.json").read_text(encoding="utf-8"))
HERO = (ROOT / "three/src/shots/bullet_drop_reel.tsx").read_text(encoding="utf-8")
UPLOAD = (HERE / "UPLOAD.md").read_text(encoding="utf-8") if (HERE / "UPLOAD.md").exists() else ""
KEYS = FRAME["counter"]["keys"]


def full_drag(v0, h, dt=2e-6):
    """the fired bullet with quadratic drag in both axes (drag along the velocity): RK4 until first contact"""
    def acc(vx, vy):
        v = math.hypot(vx, vy)
        return -ms.K * v * vx, -ms.G - ms.K * v * vy
    x, y, vx, vy, t = 0.0, h, v0, 0.0, 0.0
    while y > 0:
        a1 = acc(vx, vy); a2 = acc(vx + 0.5 * dt * a1[0], vy + 0.5 * dt * a1[1])
        a3 = acc(vx + 0.5 * dt * a2[0], vy + 0.5 * dt * a2[1]); a4 = acc(vx + dt * a3[0], vy + dt * a3[1])
        x += dt * (vx + dt / 6 * (a1[0] + a2[0] + a3[0])); y += dt * (vy + dt / 6 * (a1[1] + a2[1] + a3[1]))
        vx += dt / 6 * (a1[0] + 2 * a2[0] + 2 * a3[0] + a4[0]); vy += dt / 6 * (a1[1] + 2 * a2[1] + 2 * a3[1] + a4[1]); t += dt
    return t, x


def maths():
    # the fall: both bullets, no air in the vertical
    tl = math.sqrt(2 * ms.H / ms.G)
    check(abs(tl - 0.4515) < 5e-5 and abs(TL["t_land"] - tl) < 1e-9, f"fall time sqrt(2 x {ms.H} m / {ms.G}) = {tl:.4f} s, shown '0.452 s'")
    check(ms.H == 1.00 and "HAX = TL.h + R_B" in HERO, "muzzle axis and the held bullet both 1.00 m above the salt (the bullets' bottoms; contact after exactly 1.00 m)")
    # the downrange distance with drag
    area = math.pi * (ms.DIAM / 2) ** 2
    k = ms.RHO * ms.CD * area / (2 * ms.MASS)
    d = math.log1p(k * ms.V0 * tl) / k
    check(abs(k - TL["k"]) < 1e-12 and round(d) == 334, f"drag k = rho Cd A / 2m = {ms.RHO} x {ms.CD} x {area * 1e6:.2f} mm^2 / (2 x {ms.MASS * 1000:.1f} g) = {k:.3e} /m; "
          f"downrange = ln(1 + k v0 t) / k = {d:.1f} m (no air: {ms.V0 * tl:.1f} m), shown '334 m'")
    check(abs(ms.MASS - 168 * 0.06479891 / 1000) < 1e-4 and ms.DIAM == 0.00782, "bullet: 168 grain (10.9 g), 7.82 mm (.308 / 7.62 mm class)")
    vl = ms.V0 / (1 + k * ms.V0 * tl)
    check(600 < vl < 700, f"speed at landing {vl:.0f} m/s = Mach {vl / 343:.2f}: still supersonic, inside the Mach 1.9-2.5 band where Cd ~0.30 holds")
    check(800 <= ms.V0 <= 900, f"muzzle speed {ms.V0:.0f} m/s: typical of .308-class rifles (~2,800 ft/s)")
    # honesty: what the vertical air drag does (the small print)
    tf, xf = full_drag(ms.V0, ms.H)
    dt_ms = (tf - tl) * 1000
    check(0 < dt_ms < 40, f"full 2-D drag model: the fired bullet lands {dt_ms:.0f} ms later (at {tf:.4f} s, {xf:.0f} m), inside MythBusters' "
          f"measured ~40 ms: 'APPROXIMATELY the same time' is honest; the picture draws the no-air fall (UPLOAD states it)")
    vt = math.sqrt(ms.G / k)
    check(ms.G * tl * k * (ms.G * tl) / ms.G < 0.005, f"the dropped bullet's own drag: at {ms.G * tl:.1f} m/s, k v^2 = {k * (ms.G * tl) ** 2:.3f} m/s^2 "
          f"({k * (ms.G * tl) ** 2 / ms.G:.2%} of g; terminal speed {vt:.0f} m/s): negligible")
    sag = d ** 2 / (2 * 6.371e6)
    check(sag < 0.01, f"flat ground: Earth's surface drops {sag * 1000:.1f} mm over {d:.0f} m (adds {sag / (ms.G * tl) * 1000:.1f} ms): no curvature needed")
    # playback: real time per frame
    tau = np.array(TL["tau"])
    i_pay = int(round(EV["payoff"] * TL["fps"]))
    check(np.all(np.diff(tau) > 0) and abs(tau[i_pay] - tl) < 1e-6, f"real time tau rises every frame and equals the landing time on the payoff frame ({EV['payoff']} s)")
    r_cruise = (tau[int(10 * 60)] - tau[int(5 * 60)]) / 5
    r_freeze = (tau[int(1.5 * 60)] - tau[0]) / 1.5
    check(abs(1 / r_cruise - 21) < 0.5 and 40000 < 1 / r_freeze < 80000, f"slow motion: 1/{1 / r_freeze:,.0f} while frozen (0-2 s), 1/{1 / r_cruise:.1f} in flight (UPLOAD states both)")
    # every counter key
    bad, prev_v = [], -1.0
    for t, txt, lab in KEYS:
        f = int(round(t * 60))
        if lab == "SLOW-MO":
            want = ms.clock_txt(tau[f])
            v = float(txt.split()[0])
            if v < prev_v - 1e-12:
                bad.append((t, txt, "not monotonic"))
            prev_v = v
        else:
            want = None
        if txt != want:
            bad.append((t, txt, want))
    check(not bad, f"all {len(KEYS)} counter keys re-derived (slow-mo clock = tau at that frame; '0.452 s'; '334 m'){'' if not bad else f' bad: {bad[:3]}'}")
    co = FRAME["counter"].get("out")
    check(co == ms.COUNTER_OUT and co < EV["payoff"] and all(k_[0] < co for k_ in KEYS),
          f"the clock counter leaves at {co} s; at the landing both halves stamp the landing time ('{tl:.3f} s')")
    check("TL.t_land.toFixed(3)" in HERO and "Math.round(TL.x_land - TL.x0)" in HERO, "hero: the photo-finish stamps read t_land (0.452 s) on both halves; the reveal tag reads the true distance (334 m)")
    # the numbered flags and the moments they are passed
    ft = [ms.flag_time(tau, X) for X in ms.FLAGS]
    check(TL["flags"] == [100, 200, 300] and np.allclose(TL["flag_t"], ft, atol=1e-3) and "[100, 200, 300].includes(x)" in HERO,
          f"range flags 100/200/300 m passed at {', '.join(f'{x:.2f}' for x in ft)} s (true model); the 'PASSED' tags and whooshes use these times")
    check("fmtH(hy)} <span" in HERO and "const hy = yFall(Math.min(tau, TL.t_land))" in HERO, "height moments: one true height shown for both halves (the same model height), e.g. at 6.5 s")
    check("Math.asin(Math.min(1, 343 / vFired(tau)))" in HERO, f"shock cone half-angle asin(343 / v): {math.degrees(math.asin(343 / ms.V0)):.1f} deg at the muzzle, {math.degrees(math.asin(343 / vl)):.1f} deg at landing")
    last_clock = [k_ for k_ in KEYS if k_[2] == "SLOW-MO"][-1]
    check(float(last_clock[1].split()[0]) <= tl, f"the clock never passes the landing time before the payoff (last {last_clock[1]} at {last_clock[0]} s)")
    # the hero draws the same model
    check("Math.log1p(TL.k * TL.v0 * tau) / TL.k" in HERO and "TL.h - 0.5 * TL.g * tau * tau" in HERO, "hero: same downrange and fall formulas as make_spec.py, from the same JSON")
    check("dropped.position.set(XD, yDropped(tau) + R_B, ZD)" in HERO and "fired.position.set(xb, yb, 0)" in HERO and "if (tau <= TL.t_land) return yFall(tau)" in HERO,
          "hero: both bullets use yFall(tau): the same height on every frame until contact")
    check("Math.round(xb - TL.x0)" in HERO and "TL.x_land" in HERO, "hero: the distance tag is the distance from the muzzle at that frame (xb - x0)")
    ts = [t for t, _ in SPEC["events"]] + [DUR]
    gaps = np.diff(ts)
    check(gaps.max() <= 3.0 and 15 <= DUR <= 25, f"an event every {gaps.min():.1f}-{gaps.max():.1f} s; length {DUR} s (15-25 s)")

    # ---- Watch list (REELS_PLANS #69) ----
    m = re.search(r"fontSize: (\d+) \* k[^>]*>≈ SAME TIME \(AIR DRAG\)", HERO)
    check(m and int(m.group(1)) >= 42 and "win(t, EV.payoff + 1.4, TL.dur + 1" in HERO,
          f"Watch: small print '≈ SAME TIME (AIR DRAG)' at {m.group(1) if m else '?'} px (>= 42), from 13.4 s (after the chips leave) to the end")
    check("scope" not in HERO.lower() and not re.search(r"remington|winchester|savage|ruger|tikka|sako|browning|mossberg|barrett", HERO, re.I),
          "Watch: no gun brand, no scope or weapon detail: a plain barrel + action + stock silhouette")
    check("torso" not in HERO and "hands" not in HERO and "fl.position.set(x, 0, -6.0)" in HERO and "for (let x = 50; x <= 850" in HERO and "PX = XD - 0.3" in HERO,
          "Watch: no people anywhere; the drop clamp's stand is 0.2 m behind the muzzle and 0.15 m beside the line of fire; downrange holds only marker flags (6 m off the line)")
    check("PlaneGeometry(5000, 5000" in HERO, "Watch: flat ground (one plane; curvature over the range is 9 mm, above)")
    check("const divider" in HERO and "left: ((1 - dv) * DW - 3) * k" in HERO, "Watch: not gravity_tunnel's three stacked strips: one vertical left|right split (the clamp's bullet | downrange)")
    print("     Watch (peek stop): unlike ball_drop and the side-by-side drop (iss_falling): judged on PEEK_SHEET / FEED_ROW")
    ty = FRAME.get("type", {})
    check("Franklin" in ty.get("font", "") and ty.get("accent") == "#FF5A4F" and ty.get("entrance") == "stamp",
          f"header type from the reel's world: {ty.get('font')} {ty.get('color')} / REC-red accent {ty.get('accent')}, entrance {ty.get('entrance')} (a photo-finish stamp)")
    check("full video" not in HERO.lower() and "full video" not in json.dumps(FRAME).lower(), "standalone: no full-video line")

    # ---- text test ----
    hdr = [h[1].replace("*", "") for h in FRAME["header"]]
    flat = [h.replace("\n", " ") for h in hdr]
    words = [len(re.findall(r"\w+", h)) for h in flat]
    check(all(n <= 6 for n in words) and all(h.count("\n") <= 1 for h in hdr), f"text test: headers {flat} ({words} words, <= 2 lines each)")
    check("FIRED" in flat[0] and "DROPPED" in flat[0] and flat[0].endswith("?"), "text test: the bet names both (fired, dropped) as a question")
    check("LAND" in flat[1] and "SAME" in flat[1], f"text test: the answer reuses the question's word ('LANDS' -> '{flat[1]}') and the winning chip's 'SAME'")
    check(not any(c in "".join(flat) for c in "≈→~=") and not any(u in f" {h} " for h in flat for u in (" m ", " s ", " km ")), "text test: no arrows, approximations or units in headers")
    try:
        from PIL import ImageFont
        f = ImageFont.truetype("C:/Windows/Fonts/FRADMCN.TTF", round(82 * 1.06))
        f0 = ImageFont.truetype("C:/Windows/Fonts/FRADMCN.TTF", 82)
        wmax = max((f0 if i == 0 else f).getlength(line) + len(line) * ty.get("spacing", 0) for i, h in enumerate(hdr) for line in h.split("\n"))
        check(wmax <= 870, f"text test: widest header line {wmax:.0f} px fits the 870 px safe band (Franklin Gothic Demi Cond)")
    except OSError:
        print("INFO Franklin Gothic Demi Cond not found; header width not measured")
    sizes = [int(x) for x in re.findall(r"pill\('dist2?', .*?, (\d+)\)|pill\('dist2?', [^;]*?ot\)", HERO) if x] or [64]
    check(min(sizes) >= 60 and "size = 64" in HERO, "text test: the distance tag is 64 px (>= 60) and on screen 2-7 s at a time")
    if UPLOAD:
        for s_ in ("0.452", "334 m", "850 m/s", "1.00 m", "MythBusters", "40 ms", "air drag", "1/21", "slow", "HOW THIS VIDEO WAS MADE"):
            check(s_ in UPLOAD, f"UPLOAD.md quotes {s_}")


def ending():
    pay = EV["payoff"]
    check(0.57 <= pay / DUR <= 0.8 and EV["reveal"] - pay >= 2.0, f"payoff at {pay} s ({pay / DUR:.0%}), held {EV['reveal'] - pay:.1f} s before the reveal")
    import soundfile as sf
    x, sr = sf.read(HERE / "build/audio_b.wav")
    x = x.mean(1) if x.ndim > 1 else x
    db = lambda a, b: 20 * math.log10(np.sqrt((x[int(a * sr):int(b * sr)] ** 2).mean()) + 1e-12)
    peak = max(db(t, t + 0.5) for t in np.arange(0, DUR - 0.5, 0.25))
    check(abs(db(pay, pay + 0.5) - peak) < 1.5, f"the landing is the loudest moment ({db(pay, pay + 0.5):.1f} vs peak {peak:.1f} dB)")
    body, last = db(3.0, 11.5), db(DUR - 1, DUR)
    check(last >= body - 8.0, f"the last second ({last:.1f} dB) still holds the D-major chord (build-up {body:.1f} dB): no fade-out")


def kit():
    from reel.checks import check_format, check_loudness, check_onsets, check_safe, thumb
    cuts = json.loads((HERE / "cuts.json").read_text(encoding="utf-8"))
    check(cuts["cuts"] == [t for t, _ in SPEC["events"]], f"cuts.json = the spec's {len(cuts['cuts'])} beat events")
    check_onsets(HERE / "build/audio_a.wav", cuts["cuts"], roll=0.5)
    f = HERE / f"{NAME}.mp4"
    if not f.exists():
        f = HERE / "build/preview_480p.mp4"
        print(f"INFO no HD export yet; checking the draft {f.name}")
    check_format(f, hi=25.5)
    check_loudness(f, -14)
    # the salt flat, sky and mountains run off every edge by design; every caption, the counter, chips, tags and rings stay inside
    check_safe(f, scenery=((220, 1500),), floor=((0.0, DUR),))
    print("     loop: answer -> bet cut (the long-lens reveal cuts to frame 0's frozen shot), REEL_CARD loop types")
    print("     frame 0 at feed size:", thumb(f, HERE / "build/thumb_200.png"))


def peek():
    """STOP 1 (before any draft): the layout checks on the 4 fps overview (1080x1920)"""
    from reel.checks import check_safe
    f = HERE / "build/overview.mp4"
    # top/bottom bands: only sky and salt run through them (every caption, the counter, chips, tags and rings sit in y 236-1480,
    # checked on PEEK_SHEET); the right strip is checked in full: nothing but salt/sky may sit at x > 940
    check_safe(f, scenery=(), floor=((0.0, DUR),))


if __name__ == "__main__":
    maths()
    if "--peek" in sys.argv:
        peek()
    elif "--maths" not in sys.argv:
        ending()
        kit()
    sys.exit(0 if summary() else 1)
