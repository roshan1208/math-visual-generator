"""Checks for the paper_fold reel (python verify.py [video.mp4]).
Maths
 1. Doubling: H(n) = 0.1 mm x 2^n. Fold 41 = 219,902 km is short of the Moon (384,400 km); fold 42 = 439,805 km passes it.
 2. Landmarks: each landmark fold is the first fold past it (ceiling, Eiffel Tower, cloud deck, jets, 100 km, the Space
    Station, Earth's width), and the stack crosses it exactly on that fold's beat.
 3. Every number on screen: the counter's height readouts (3 significant figures, as the long video), the
    "% of the way" lines, the payoff (440,000 km).
 4. The 3D world: the Moon sits 384,400 km from Earth's centre, straight above the stack, and the column passes it
    600 km from its limb; at fold 42 the top is beyond the Moon's far side.
Timing
 5. 42 folds, strictly increasing, on the 120 BPM grid (8th notes), inside the 28 s loop; the loop restarts on fold 1
    mid-air at 0.1 mm; the picture's timeline JSON matches timeline.py.
Kit
 6. Beat events = cuts.json; our cut sounds (audio_a) land on them; the loop; frame 0 thumb; format and loudness of
    both exports.
"""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[2] / "core"))
sys.path.insert(0, str(HERE))
from reel.checks import check, check_format, check_loop, check_loudness, check_onsets, summary, thumb  # noqa: E402
import timeline as T  # noqa: E402

KM = 1e3


def fmt_len(m):
    """The counter's readout, as paper_fold_reel.tsx fmtLen (3 significant figures)."""
    sig = lambda x: f"{float(f'{x:.3g}'):g}"
    if m < 0.01:
        return f"{m * 1000:.1f} mm"
    if m < 1:
        return f"{sig(m * 100)} cm"
    if m < 1000:
        return f"{sig(m)} m"
    km = m / 1000
    return f"{sig(km)} km" if km < 100 else f"{float(f'{km:.3g}'):,.0f} km"


def maths():
    H = T.H
    check(H(41) < T.MOON < H(42), f"fold 41 = {H(41) / KM:,.0f} km < Moon {T.MOON / KM:,.0f} km < fold 42 = {H(42) / KM:,.0f} km")
    check(abs(H(42) / KM - 439_805) < 1 and fmt_len(H(42)) == "440,000 km", f"payoff: 0.1 mm x 2^42 = {H(42) / KM:,.1f} km, shown as {fmt_len(H(42))}")

    first = lambda lim: next(n for n in range(60) if H(n) > lim)
    above_street = lambda lim: lim - T.GROUND           # landmarks measured from the street; the stack from the desk
    lm = {"ceiling (2.25 m above the desk)": (2.25, 15), "Eiffel Tower (330 m)": (above_street(330.0), 22),
          "cloud deck top (2.8 km)": (T.CLOUD_TOP, 25), "jets (11 km)": (11e3, 27), "100 km (space)": (100e3, 30),
          "Space Station (~420 km)": (420e3, 32), "Earth's width (12,742 km)": (2 * T.R_EARTH, 37)}
    for name, (h, n) in lm.items():
        check(first(h) == n, f"fold {n} is the first past the {name}: {fmt_len(H(n - 1))} -> {fmt_len(H(n))}")
    for n, h in T.CROSS.items():
        t = T.FOLD_T[n - 1]
        check(abs(T.height(t) - h) / h < 1e-6, f"fold {n} crosses {fmt_len(h)} exactly on its beat at {t:.2f} s")

    shown = {n: fmt_len(H(n)) for n in (1, 7, 10, 14, 15, 22, 25, 27, 30, 32, 36, 37, 41, 42)}
    expect = {1: "0.2 mm", 7: "1.28 cm", 10: "10.2 cm", 14: "1.64 m", 15: "3.28 m", 22: "419 m", 25: "3.36 km", 27: "13.4 km",
              30: "107 km", 32: "429 km", 36: "6,870 km", 37: "13,700 km", 41: "220,000 km", 42: "440,000 km"}
    check(shown == expect, "counter readouts: " + ", ".join(f"{n}: {v}" for n, v in shown.items()))
    pct = {n: round(100 * H(n) / T.MOON) for n in (38, 39, 40, 41)}
    check(pct == {38: 7, 39: 14, 40: 29, 41: 57}, f"'% of the way to the Moon' (centre to centre): {pct}")

    # the 3D world (paper_fold_reel_world.tsx): Earth's centre at (0, -GROUND - R, 0), the Moon at (-(R_moon + 600 km),
    # MOON - R - GROUND, 0); the stack is the line x = z = 0 from y = 0 to y = H
    ec = (0.0, -T.GROUND - T.R_EARTH)
    mc = (-(T.R_MOON + 600e3), T.MOON - T.R_EARTH - T.GROUND)
    d = math.hypot(mc[0] - ec[0], mc[1] - ec[1])
    gap = abs(mc[0]) - T.R_MOON
    check(abs(d - T.MOON) / T.MOON < 0.002 and abs(gap - 600e3) < 1, f"3D: Moon centre {d / KM:,.0f} km from Earth's centre"
          f" ({(d - T.MOON) / KM:+,.0f} km: set back 2,337 km from the column), column passes {gap / KM:,.0f} km from its limb")
    check(H(42) > mc[1] + T.R_MOON and H(41) < mc[1] - T.R_MOON,
          f"3D: fold 41's top is {(mc[1] - H(41)) / KM:,.0f} km below the Moon's centre, fold 42's {(H(42) - mc[1]) / KM:,.0f} km above it")


def timing():
    f = T.FOLD_T
    check(len(f) == 42 and all(b > a for a, b in zip(f, f[1:])) and 0 < f[0] and f[-1] < T.DUR,
          f"42 folds, increasing, {f[0]} s -> {f[-1]} s inside the {T.DUR:.0f} s loop")
    check(all(abs(t / (T.BEAT / 2) - round(t / (T.BEAT / 2))) < 1e-9 for t in f), "every fold lands on the 120 BPM grid (8th notes)")
    check(fmt_len(T.height(0.0)) == "0.1 mm" and T.step_window(1)[0] < 0 < T.step_window(1)[1] and T.height(T.TL["dive"][0]) == T.H(42),
          f"the loop restarts on fold 1 mid-air (readout {fmt_len(T.height(0.0))} at 0:00) after the dive from fold 42")
    tl = json.loads((T.SHOT_DATA).read_text(encoding="utf-8"))
    check(tl == json.loads(json.dumps(T.tl_json())), "the picture's timeline (three/src/shots/data/paper_fold_reel_tl.json) = timeline.py")


def kit(vid):
    cuts = json.loads((HERE / "cuts.json").read_text())
    check([round(t, 4) for t, _, _ in T.events()] == cuts["cuts"], f"{len(cuts['cuts'])} beat events = cuts.json")
    a = HERE / "build/audio_a.wav"
    if a.exists():
        # the sound loops, and the cut at 0:00 sits on the file's first sample, where the analysis window can't see it:
        # check a copy rotated by half a second (same sound, every cut shifted by the same amount)
        import numpy as np
        import soundfile as sf
        x, sr = sf.read(a)
        sh = int(0.5 * sr)
        rot = HERE / "build/audio_a_rot.wav"
        sf.write(rot, np.roll(x, sh, axis=0), sr, subtype="FLOAT")
        check_onsets(rot, sorted((c + 0.5) % T.DUR for c in cuts["cuts"]))
    if vid.exists():
        check_loop(vid)
        print("     frame 0 at feed size:", thumb(vid, HERE / "build/thumb_200.png"))
    for name, lufs in (("paper_fold_reel.mp4", -14), ("paper_fold_reel_trendsync.mp4", -24)):
        if (HERE / name).exists():
            check_format(HERE / name, lo=15, hi=30)
            check_loudness(HERE / name, lufs)


def main():
    vid = Path(sys.argv[1]) if len(sys.argv) > 1 else (HERE / "paper_fold_reel.mp4" if (HERE / "paper_fold_reel.mp4").exists()
                                                       else HERE / "build/preview_480p.mp4")
    maths()
    timing()
    kit(vid)
    summary()


if __name__ == "__main__":
    main()
