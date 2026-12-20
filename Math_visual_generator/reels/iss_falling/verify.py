"""Checks for the iss_falling reel v2 ("Is there gravity on the ISS?" / "Then why does it float?"): every number on
screen and in the caption (gravity 100 -> 88% over 0-420 km, "almost 90%"; throws 3.0 / 6.0 / 7.4 km/s landing 985 /
2,940 / 9,480 km away; 7.66 km/s ("7.7") going all the way round in 92.8 min; 4.3 m fallen per second = 4.3 m of
curve), the motion (two-body paths; crashes and the closed circle on their beats; each throw at one constant
time-lapse), the ending rules (payoff place, the loudest moment, no fade) and the kit checks (cuts, onsets, format,
loudness, frame 0). The picture loops seamlessly (the close-up is periodic in the reel's length): check_loop on the export. v1's checks are in v1/verify.py.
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
from reel.checks import check, check_format, check_loop, check_loudness, check_onsets, summary, thumb  # noqa: E402
import bake  # noqa: E402

SPEC = json.loads((HERE / "shots.json").read_text(encoding="utf-8"))
FRAME = json.loads((HERE / "frame.json").read_text(encoding="utf-8"))
NAME = json.loads((HERE / "reel.json").read_text())["name"]
EV = {k: t for t, k in SPEC["events"]}
DUR = SPEC["dur"]
D = json.loads((ROOT / "three/src/shots/data/iss_falling.json").read_text(encoding="utf-8"))
HERO = (ROOT / "three/src/shots/iss_falling_reel.tsx").read_text(encoding="utf-8")
UPLOAD = (HERE / "UPLOAD.md").read_text(encoding="utf-8") if (HERE / "UPLOAD.md").exists() else ""
GM, R = 398600.4418, 6371.0


def maths():
    g = lambda h: (R / (R + h)) ** 2
    check(D["R"] == R and D["h_iss"] == 420.0, "Earth's mean radius 6,371 km (NASA), the ISS at 420 km")
    check(abs(100 * g(420) - 88.01) < 0.01 and abs(100 * g(400) - 88.53) < 0.01, f"gravity at 420 km = {100 * g(420):.2f}% (88.5% at 400 km): 'almost 90%'")
    keys = FRAME["counter"]["keys"]
    gk = [k for k in keys[1:] if len(k) == 2]
    check([k[1] for k in gk] == [round(100 * g(420 * i / 12)) for i in range(13)] and gk[-1][1] == 88,
          f"gravity counter: {[k[1] for k in gk]} = g at 0, 35, ... 420 km")
    tk = [k for k in keys if len(k) > 2 and k[1] is not None]
    check([k[1] for k in tk] == [3.0, 6.0, 7.4, 7.7] and [k[0] for k in tk] == [EV["throw1"], EV["throw2"], EV["throw3"], EV["throw4"]],
          "throw counter: 3.0, 6.0, 7.4, 7.7 km/s, each on its throw beat")
    hdr = [h[1] for h in FRAME["header"]]
    check(hdr[1] == "Yes. Almost *90%*." and FRAME["chips"][0]["items"][FRAME["chips"][0]["win"]] == "90%", "answer 1: 'Yes. Almost 90%.', the 90% chip wins")
    th = D["throws"]
    want = {3.0: 985, 6.0: 2940, 7.4: 9480}
    for i, t in enumerate(th[:3]):
        check(abs(t["range_km"] - want[t["v"]]) < 3 and t["path"][-1][1] == R, f"{t['v']} km/s from 420 km lands {t['range_km']:,.0f} km away after {t['t_flight_s'] / 60:.1f} min")
        s, landed = bake.fly(t["v"], dt=0.05)            # re-integrate with a 5x smaller step
        check(landed and abs(R * s[-1][1] - t["range_km"]) < 2, f"  re-integrated at dt 0.05 s: {R * s[-1][1]:,.1f} km")
        lapse = t["t_flight_s"] / (t["end"] - t["at"])
        check(abs(lapse - t["lapse"]) < 1e-6 and t["at"] == EV[f"throw{i + 1}"] and t["end"] == EV[f"crash{i + 1}"],
              f"  one time-lapse x{lapse:.0f}, launch and crash on their beats")
    o = th[3]
    vc = math.sqrt(GM / (R + 420))
    check(abs(o["v"] - vc) < 1e-9 and abs(vc - 7.661) < 0.001, f"circular speed sqrt(GM/r) = {vc:.3f} km/s, shown '7.7 km/s' ({vc * 3600:,.0f} km/h)")
    check(o["r_max"] - R < 420.01 and o["r_min"] - R > 419.99 and abs(o["phi_end"] - 2 * math.pi) < 1e-3,
          f"at {vc:.3f} km/s it stays 420 km up and comes back to the start after {o['t_flight_s'] / 60:.1f} min")
    check(o["end"] == EV["payoff"], "the circle closes on the payoff beat")
    s, landed = bake.fly(7.5, dt=0.25)
    check(landed and abs(math.degrees(s[-1][1]) - 121.1) < 0.5, "7.5 km/s still lands (121 deg round): below the circular speed it always comes down")
    check(abs(D["fall_1s_m"] - 4.32) < 0.01 and abs(D["curve_drop_m"] - D["fall_1s_m"]) < 0.01, f"each second it falls {D['fall_1s_m']:.2f} m and the curve drops {D['curve_drop_m']:.2f} m")
    check(abs(D["period_min"] - 92.8) < 0.1, f"one lap = {D['period_min']:.1f} min (NASA: about 90 minutes)")
    check("imagined tower · not to scale · sped up" in HERO, "on-screen note: imagined tower, not to scale, sped up")
    check("APPLE_KM = 55" in HERO and "issScale = 40 / issInfo.size" in HERO, "apple (55 km) and ISS (40 km) drawn enlarged, as the note says")
    if UPLOAD:
        for s_ in ("88%", "420 km", "985 km", "2,940 km", "9,480 km", "7.66 km/s", "93 minutes", "4.3 m", "MODIS", "Black Marble", "Poly Haven"):
            check(s_ in UPLOAD, f"UPLOAD.md quotes {s_}")


def ending():
    pay = EV["payoff"]
    check(0.6 <= pay / DUR <= 0.8 and EV["photo"] - pay >= 2.0, f"payoff at {pay} s ({pay / DUR:.0%}), held {EV['why'] - pay:.1f} s before the why")
    import soundfile as sf
    x, sr = sf.read(HERE / "build/audio_b.wav")
    x = x.mean(1) if x.ndim > 1 else x
    db = lambda a, b: 20 * math.log10(np.sqrt((x[int(a * sr):int(b * sr)] ** 2).mean()) + 1e-12)
    peak = max(db(t, t + 0.5) for t in np.arange(0, DUR - 0.5, 0.25))
    check(abs(db(pay, pay + 0.5) - peak) < 1.5, f"the circle closing at {pay} s is the loudest moment ({db(pay, pay + 0.5):.1f} vs peak {peak:.1f} dB)")
    body, last = db(5.0, 15.0), db(DUR - 1, DUR)
    check(last >= body - 8.0, f"the last second ({last:.1f} dB) still rings the photo's chord (build-up {body:.1f} dB): no fade-out")


def kit():
    cuts = json.loads((HERE / "cuts.json").read_text())
    check(cuts["cuts"] == [t for t, _ in SPEC["events"]], f"cuts.json = the spec's {len(cuts['cuts'])} beat events")
    check_onsets(HERE / "build/audio_a.wav", cuts["cuts"], roll=0.5)
    f = HERE / f"{NAME}.mp4"
    if not f.exists():
        f = HERE / "build/preview_480p.mp4"
        print(f"INFO no HD export yet; checking the draft {f.name} (mux upscales it to 1080x1920)")
    check_format(f, hi=35.0)
    check_loudness(f, -14)
    check_loop(f)
    print("     frame 0 at feed size:", thumb(f, HERE / "build/thumb_200.png"))


if __name__ == "__main__":
    maths()
    if "--maths" not in sys.argv:
        ending()
        kit()
    summary()
