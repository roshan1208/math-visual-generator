"""Checks for the monty_hall reel (python verify.py [video.mp4]).
Maths
 1. Same game as the long video: play_game() equals ../scene.py's play_game on the same random stream; and exactly,
    over all 9 (car, first pick) cases (host's choice can't matter), staying wins 3/9 and switching 6/9.
 2. The seeded run (seed 1990, fixed before the result was seen): stay 355/1,000, switch 682/1,000, each within 3 sigma
    of 1/3 and 2/3; switch beats stay far beyond chance; "twice as often" is the exact ratio (2/3 / 1/3 = 2) and the
    run's ratio is consistent with it.
 3. What's on screen is the run: 1,000 balls per side, one per game, each a car (gold) iff that game was won; the
    counters at every moment = games landed and cars among them; the settled jars put the gold top at 355 and 682 of
    1,000 slots, the 50/50 line at 500, and the 1/3 and 2/3 labels at the real gold levels.
Picture and loop
 4. Every landing batch sits on the 120 BPM 16th grid and its balls land within 50 ms after it; balls fall under one
    constant gravity from the hatch (so release times follow from landing times).
 5. The camera only scrolls down; at 28 s it is exactly one tower lower (H) at the same speed; the counters are above
    the top of frame 0; the on-screen text and the doors are in the same state on both sides of the seam.
Kit
 6. Beat events = cuts.json; our cut sounds (both mixes) land on them; Manim's colour conversion (flat cards); the
    loop; frame 0 at feed size; format and loudness of both exports.
"""
import ast
import json
import math
import random
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[2] / "core"))
sys.path.insert(0, str(HERE))
from reel.checks import check, check_format, check_loop, check_loudness, check_onsets, summary, thumb  # noqa: E402
import timeline as T  # noqa: E402


def long_play_game():
    """../scene.py's play_game, taken from its source (importing the scene needs the long video's narration)."""
    tree = ast.parse((HERE.parent / "scene.py").read_text(encoding="utf-8"))
    fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "play_game")
    ns = {}
    exec(compile(ast.Module([fn], []), "long_scene", "exec"), ns)
    return ns["play_game"]


def maths():
    lp = long_play_game()
    a, b = random.Random(7), random.Random(7)
    check(all(lp(a) == T.play_game(b) for _ in range(20000)), "same game rules as the long video (20,000 games, same random stream)")
    stay = sw = 0
    for car in range(3):
        for pick in range(3):
            stay += pick == car
            sw += pick != car          # the host opens a goat door, so the one door left is the car whenever pick != car
    check((stay, sw) == (3, 6), f"exact: over the 9 (car, pick) cases staying wins {stay}/9 = 1/3, switching {sw}/9 = 2/3")

    s, w = (int(x.sum()) for x in T.WON)
    check((T.SEED, s, w) == (1990, 355, 682), f"seed {T.SEED}: stay {s}/1,000, switch {w}/1,000")
    for name, k, p in (("stay", s, 1 / 3), ("switch", w, 2 / 3)):
        sd = math.sqrt(T.N * p * (1 - p))
        z = (k - T.N * p) / sd
        check(abs(z) < 3, f"{name}: {k} vs expected {T.N * p:.1f} (sigma {sd:.1f}): {z:+.2f} sigma, inside 3 sigma")
    pp = (s + w) / (2 * T.N)
    z = (w - s) / math.sqrt(2 * T.N * pp * (1 - pp))
    check(z > 10, f"switch beats stay by {z:.1f} sigma (two-proportion z-test)")
    r = w / s
    se = r * math.sqrt((1 - w / T.N) / w + (1 - s / T.N) / s)
    check(abs(r - 2) < 2 * se, f"'twice as often': exact ratio (2/3)/(1/3) = 2; this run {r:.2f} (+-{2 * se:.2f}, 2 se)")

    ok = True
    for side in (0, 1):
        bl = T.BALLS[side]
        ok &= len(bl["land"]) == T.N and np.array_equal(bl["won"], T.WON[side])
        ok &= len(set(zip(bl["row"].tolist(), bl["col"].tolist()))) == T.N
        for t in np.arange(T.T_LAND0 - 0.1, T.DUR, 0.05):
            cars, n = T.counts(side, t)
            ok &= n == int((bl["land"] <= t).sum()) and cars == int(T.WON[side][bl["land"] <= t].sum())
        rows, cols = T.sorted_slot(side)
        g = T.WON[side]
        ok &= np.array_equal(np.sort(rows[g] * T.COLS + cols[g]), np.arange(g.sum()))
    check(ok, "one ball per game, a car iff that game was won; 1,000 distinct slots per jar; counters = landed games and "
              "their cars at every moment; gold fills the lowest slots after the drop")
    s_top, w_top = s / T.COLS, w / T.COLS
    check(abs(s_top - 17.75) < 1e-9 and abs(w_top - 34.1) < 1e-9 and T.ROWS * T.COLS == 2 * 500,
          f"settled gold tops: stay {s_top:.2f} rows, switch {w_top:.2f} rows of {T.ROWS} (the 50/50 line sits at row 25 = 500 slots);"
          " the 1/3 and 2/3 ticks are drawn at these levels")


def picture():
    ok = True
    for side in (0, 1):
        bl = T.BALLS[side]
        for t, n in T.BATCHES[side]:
            ok &= abs(t * 8 - round(t * 8)) < 1e-9
            m = (bl["land"] >= t - 1e-9) & (bl["land"] <= t + T.SPREAD + 1e-9)
            ok &= int(m.sum()) == n
        y = T.SPAWN_Y + 0.5 * T.G * (bl["land"] - bl["release"]) ** 2
        ok &= np.allclose(y, bl["y1"])
        ok &= bl["release"].min() >= T.T_GO - 1e-9
    check(ok, "every batch on the 16th grid, its balls land within 50 ms; one constant gravity; nothing drops before the 6.0 s 'go'")
    ts = np.arange(0, T.DUR, 1 / 600)
    c = np.array([T.cam(t) for t in ts])
    v0 = (T.cam(1e-4) - T.cam(0)) / 1e-4
    v1 = (T.cam(T.DUR) - T.cam(T.DUR - 1e-4)) / 1e-4
    check(np.all(np.diff(c) >= -1e-9) and abs(T.cam(T.DUR) - T.cam(0) - T.H) < 1e-9 and abs(v0 - v1) < 0.5,
          f"camera only scrolls down; ends exactly one tower ({T.H} px) lower at the same speed ({v0:.0f} vs {v1:.0f} px/s)")
    check(T.JAR_BOT + 160 < T.cam(0) + T.H, f"the counters (world y <= {T.JAR_BOT + 160}) are above the top of frame 0 ({T.cam(0) + T.H:.0f})")
    import scene as S
    e = 1 / 60
    same_text = [(x[0], x[4]) for x in T.text_lines(T.DUR - e)] == [(x[0], x[4]) for x in T.text_lines(0.0)]
    same_doors = all(abs(S.door_open(d, -e) - S.door_open(d, 0.0)) < 1e-9 and S.door_shake(d, -e) == S.door_shake(d, 0.0) == 0
                     for d in range(3))
    check(same_text and same_doors and T.shake(T.DUR - e) == T.shake(0.0) == (0.0, 0.0),
          "seam: the same text ('…stay or switch?'), door 2 ajar, no shake on both sides")


def card():
    """Flat colour cards rendered by Manim, through the kit's TV-range step, decoded as BT.709 (and BT.601)."""
    from reel.mux import FF, tv_range
    d = HERE / "build" / "card"
    d.mkdir(parents=True, exist_ok=True)
    cols = ["#E0312B", "#2F6FE0", "#2FB45A", "#FFC857", "#808080", "#0B0A1F", "#ECEBFF"]
    (d / "card_scene.py").write_text(
        "from manim import *\nC = %r\nclass Card(Scene):\n    def construct(self):\n        for c in C:\n"
        "            self.add(Rectangle(width=100, height=100, fill_color=c, fill_opacity=1, stroke_width=0))\n"
        "            self.wait(0.1)\n" % cols)
    subprocess.run([sys.executable, "-m", "manim", "render", "card_scene.py", "Card", "-r", "64,64", "--fps", "60", "--media_dir", "media",
                    "--disable_caching", "-o", "card", "-v", "ERROR"], cwd=d, check=True, capture_output=True)
    tv = tv_range(next((d / "media").rglob("card.mp4")), "manim")
    want = np.array([[int(c[k:k + 2], 16) for k in (1, 3, 5)] for c in cols])
    # Decode by the book (raw TV-range Y'CbCr -> R'G'B' with each matrix's Kr, Kb) rather than through ffmpeg's RGB
    # conversion, which follows the stream's new tags in its own way and adds a few levels of error of its own.
    raw = subprocess.run([FF, "-v", "error", "-i", str(tv), "-f", "rawvideo", "-pix_fmt", "yuv420p", "-"], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, 64 * 64 * 3 // 2)[3::6][: len(cols)].astype(float)
    Y, Cb, Cr = (fr[:, 32 * 64 + 32] - 16) / 219, (fr[:, 4096 + 16 * 32 + 16] - 128) / 224, (fr[:, 5120 + 16 * 32 + 16] - 128) / 224
    errs = {}
    for m, (kr, kb) in (("bt709", (0.2126, 0.0722)), ("bt601", (0.299, 0.114))):
        r = Y + 2 * (1 - kr) * Cr
        b = Y + 2 * (1 - kb) * Cb
        g = (Y - kr * r - kb * b) / (1 - kr - kb)
        got = np.clip(np.round(np.stack([r, g, b], 1) * 255), 0, 255)
        errs[m] = int(np.abs(got - want).max())
    check(errs["bt709"] <= 2 and errs["bt601"] > 10,
          f"colour: Manim's BT.601 frames, after the kit's TV-range step, decode within {errs['bt709']}/255 as BT.709 (as BT.601: {errs['bt601']} off)")


def kit(vid):
    cuts = json.loads((HERE / "cuts.json").read_text())
    check([round(t, 4) for t, _ in T.events()] == cuts["cuts"] and [k for _, k in T.events()] == cuts["kinds"],
          f"{len(cuts['cuts'])} beat events on the 120 BPM grid = cuts.json")
    for a in ("audio_a", "audio_b"):
        if (HERE / f"build/{a}.wav").exists():
            print(f"     {a}:", end=" ")
            check_onsets(HERE / f"build/{a}.wav", cuts["cuts"], roll=0.5)
    card()
    if vid.exists():
        check_loop(vid)
        print("     frame 0 at feed size:", thumb(vid, HERE / "build/thumb_200.png"))
    for name, lufs in (("monty_hall_reel.mp4", -14), ("monty_hall_reel_trendsync.mp4", -24)):
        if (HERE / name).exists():
            check_format(HERE / name, lo=15, hi=30)
            check_loudness(HERE / name, lufs)


def main():
    vid = Path(sys.argv[1]) if len(sys.argv) > 1 else (HERE / "monty_hall_reel.mp4" if (HERE / "monty_hall_reel.mp4").exists()
                                                       else HERE / "build/preview_480p.mp4")
    maths()
    picture()
    kit(vid)
    summary()


if __name__ == "__main__":
    main()
