"""Checks for the coin_rotation reel ("1 spin or 2?"): the maths (a no-slip roll once around an equal coin turns it
twice; upright at the halfway point; the centre's loop is twice the edge's; the picture's spin = 2x the angle
travelled; the caption's SAT numbers), the ending rules (payoff place and hold, loudest moment, no fade), and the kit
checks (cuts, onsets, format, loudness, safe zones, seamless loop, frame 0 at feed size).
   python verify.py [--maths]
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "core"))
from reel.checks import check, check_format, check_loop, check_loudness, check_onsets, check_safe, summary, thumb  # noqa: E402

SPEC = json.loads((HERE / "shots.json").read_text(encoding="utf-8"))
NAME = json.loads((HERE / "reel.json").read_text())["name"]
EV = {k: t for t, k in SPEC["events"]}
DUR = SPEC["dur"]
TEXT = " ".join(s["params"].get("text", "") for s in SPEC["shots"])
UPLOAD = (HERE / "UPLOAD.md").read_text(encoding="utf-8") if (HERE / "UPLOAD.md").exists() else ""
TSX = (ROOT / "three/src/shots/coin_rotation_reel.tsx").read_text(encoding="utf-8")


def turns(R, r, frac=1.0, steps=200_000):
    """Roll a coin of radius r around a fixed coin of radius R without slipping, for `frac` of a lap. Each step solves
    the no-slip condition: the rolling coin's point touching the fixed coin has zero velocity. Returns turns seen
    from the table."""
    d, spin, dphi = R + r, 0.0, 2 * math.pi * frac / steps
    for i in range(steps):
        phi = (i + 0.5) * dphi
        v = np.array([-d * math.sin(phi), d * math.cos(phi)]) * dphi          # centre displacement
        rc = -r * np.array([math.cos(phi), math.sin(phi)])                    # centre -> contact
        a = np.array([-rc[1], rc[0]])                                          # d(contact)/d(spin)
        spin += -(v @ a) / (a @ a)
    return spin / (2 * math.pi)


def lap_at(t, t0, t1, a=0.07):
    """coin_rotation_reel.tsx lapAt (kept in step: checked against the source below)."""
    u = min(1.0, max(0.0, (t - t0) / (t1 - t0))); vm = 1 / (1 - a)
    if u < a:
        return vm * u * u / (2 * a)
    if u > 1 - a:
        return 1 - vm * (1 - u) ** 2 / (2 * a)
    return vm * (u - a / 2)


def maths():
    t = turns(1, 1)
    check(abs(t - 2) < 1e-6, f"equal coins, once around without slipping: {t:.6f} turns (on screen: 2)")
    h = turns(1, 1, 0.5)
    check(abs(h - 1) < 1e-6, f"halfway round: {h:.6f} turns, the face is upright again ('Halfway... already 1.')")
    road = (2 * math.pi * 1) / (2 * math.pi * 1)
    check(road == 1, "rolled along a straight road one circumference long: 1 turn (the intuition the bet plays on)")
    check((2 * math.pi * 2) / (2 * math.pi * 1) == 2, "the centre's loop (radius 2R) is twice the twin's rim (radius R): '1x' / '2x'")
    sat = turns(3, 1)
    check(abs(sat - 4) < 1e-6, f"1982 SAT (big coin 3x as wide): {sat:.6f} turns = 3 + 1 (the caption's 'four, not three')")
    check("spin = 2 * phi" in TSX and "ORB = 2 * R" in TSX, "the picture spins the coin by 2x the angle it travels, around a loop of radius 2R")
    check("const lapAt = (t: number, t0: number, t1: number, a = 0.07)" in TSX, "verify's lap_at mirrors the picture's lapAt")
    s_half, s_end = lap_at(EV["half"], EV["go"], EV["two"]), lap_at(EV["two"], EV["go"], EV["two"])
    check(abs(s_half - 0.5) < 1e-9 and abs(s_end - 1) < 1e-9, f"upright #1 at {EV['half']} s (lap {s_half:.3f}), #2 at {EV['two']} s (lap {s_end:.3f})")
    frames = [n / 60 for n in range(round(EV["go"] * 60), round(EV["two"] * 60) + 1)]
    ups = [tt for tt in frames if abs(2 * lap_at(tt, EV["go"], EV["two"]) - round(2 * lap_at(tt, EV["go"], EV["two"]))) < 1e-6]
    check(len(ups) == 3, f"the face is upright on exactly 3 frames of the lap: start, halfway, finish ({[round(u, 2) for u in ups]})")
    for s in ("1 spin or 2?", "2 spins, not 1.", "Halfway... already 1."):
        check(s in TEXT, f"on screen: '{s}'")
    if UPLOAD:
        for s in ("1982", "300,000", "answer is 4"):
            check(s in UPLOAD, f"UPLOAD.md quotes '{s}' (from the long video's checked script)")


def ending():
    import soundfile as sf
    pay, held = EV["two"], EV["why"] - EV["two"]
    check(0.58 <= pay / DUR <= 0.8 and held >= 2.0, f"payoff at {pay} s ({pay / DUR:.0%}), held {held:.1f} s before the why")
    check(len("2 spins, not 1.".split()) <= 5, "answer caption is 4 words")
    x, sr = sf.read(HERE / "build/audio_b.wav")
    x = x.mean(1) if x.ndim > 1 else x
    db = lambda a, b: 20 * math.log10(np.sqrt((x[int(a * sr):int(b * sr)] ** 2).mean()) + 1e-12)
    peak = max(db(t, t + 0.5) for t in np.arange(0, DUR - 0.5, 0.25))
    check(abs(db(pay, pay + 0.5) - peak) < 1.5, f"the stamp at {pay} s is the loudest moment ({db(pay, pay + 0.5):.1f} vs peak {peak:.1f} dB)")
    body, last = db(2.5, 16.0), db(DUR - 1, DUR)
    check(last >= body - 4.0, f"the last second ({last:.1f} dB) is not a fade to silence (body {body:.1f} dB); it runs into frame 0's coin")


def kit():
    cuts = json.loads((HERE / "cuts.json").read_text())
    check(cuts["cuts"] == [t for t, _ in SPEC["events"]], f"cuts.json = the spec's {len(cuts['cuts'])} beat events")
    check_onsets(HERE / "build/audio_a.wav", cuts["cuts"], roll=0.5)
    f = HERE / f"{NAME}.mp4"
    if f.exists():
        check_format(f, hi=35.0)
    else:
        f = HERE / "build/preview_480p.mp4"
        print(f"INFO no HD export yet; checking the draft {f.name}")
        check_format(f, w=540, h=960, hi=35.0)
    check_loudness(f, -14)
    check_safe(f)
    check_loop(f)
    print("     frame 0 at feed size:", thumb(f, HERE / "build/thumb_200.png"))


if __name__ == "__main__":
    maths()
    ending()
    if "--maths" not in sys.argv:
        kit()
    sys.exit(0 if summary() else 1)
