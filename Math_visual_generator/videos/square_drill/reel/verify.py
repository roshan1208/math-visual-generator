"""Checks for the square_drill reel (v2): the drill's maths (constant width, the bit touching all four sides of the guide
at every angle, the swept area = 98.8% of the square, as the description says), the machine's motion (the plank never
moves while the bit is in the wood, the head never touches the plank), the v2 shape (the fill is exactly one 120-degree
step ending on the payoff, the payoff is the loudest moment, the held ending stays up and ends on a hit, few big words),
the text layout against the safe zones (measured with the real font), and the kit checks. The loop is a deliberate hard
cut (the held answer -> frame 0's bet), so the seamless-loop check only reports.
   python verify.py [--maths]
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[2] / "core"))
sys.path.insert(0, str(HERE))
import soundfile as sf  # noqa: E402
from reel.checks import check, check_format, check_loudness, check_onsets, summary, thumb  # noqa: E402
import timeline as T  # noqa: E402

NAME = json.loads((HERE / "reel.json").read_text())["name"]
SHOT = json.loads(T.SHOT_DATA.read_text(encoding="utf-8"))
FRAMES = np.arange(int(T.DUR * T.FPS)) / T.FPS
W, H = 1080, 1920
RC = 1 / math.sqrt(3)
HOUSE_Y = 0.64                     # housing bottom above the tip (square_drill_reel.tsx: CUT + 0.02)


def verts(th):
    return [(RC * math.cos(th + math.pi / 2 + k * 2 * math.pi / 3), RC * math.sin(th + math.pi / 2 + k * 2 * math.pi / 3)) for k in range(3)]


def boundary(th, n=200):
    vs, out = verts(th), []
    for k in range(3):
        c, a = vs[k], vs[(k + 1) % 3]
        t0 = math.atan2(a[1] - c[1], a[0] - c[0])
        out += [(c[0] + math.cos(t0 + math.pi / 3 * i / n), c[1] + math.sin(t0 + math.pi / 3 * i / n)) for i in range(n)]
    return np.array(out)


def maths():
    worst_w, worst_touch = 0.0, 0.0
    for th in np.linspace(0, 2 * math.pi / 3, 241):
        P = boundary(th)
        for a in np.linspace(0, math.pi, 90):
            s = P @ (math.cos(a), math.sin(a))
            worst_w = max(worst_w, abs(s.max() - s.min() - 1))
        # placed flush with the left and bottom walls, it must also touch the right and top walls (the guide is 1 x 1)
        Q = P - (P[:, 0].min() + 0.5, P[:, 1].min() + 0.5)
        worst_touch = max(worst_touch, abs(Q[:, 0].max() - 0.5), abs(Q[:, 1].max() - 0.5))
    check(worst_w < 2e-4, f"the bit is a curve of constant width 1 (every direction within {worst_w:.1e})")
    check(worst_touch < 2e-4, f"at every angle the bit touches all four sides of the 1 x 1 guide (worst gap {worst_touch:.1e})")
    # swept area: rasterise one 120-degree step of the bit in its guide
    N = 2400
    img = Image.new("1", (N, N), 0)
    d = ImageDraw.Draw(img)
    for th in np.linspace(0, 2 * math.pi / 3, 1441):
        P = boundary(th, 120)
        Q = P - (P[:, 0].min() + 0.5, P[:, 1].min() + 0.5)
        d.polygon([((x + 0.5) * N, (0.5 - y) * N) for x, y in Q], fill=1)
    frac = np.asarray(img).mean()
    exact = 2 * math.sqrt(3) + math.pi / 6 - 3
    check(abs(frac - exact) < 1.5e-3 and abs(round(exact * 100, 1) - 98.8) < 1e-9,
          f"swept area {frac * 100:.2f}% of the square (exact 2*sqrt(3) + pi/6 - 3 = {exact * 100:.3f}%): '98.8%' in the description is right")


def motion():
    y = np.array([T.bit_y(t) for t in FRAMES])
    moving = []
    for a, b in T.SLIDES:
        moving += [i for i, t in enumerate(FRAMES) if a <= t < b]
    check(max(y[moving]) > 0 and min(y[moving]) > 0.3, f"the plank only feeds while the bit is clear of the wood (bit tip >= {min(y[moving]):.2f} above it)")
    check(min(y + HOUSE_Y) > 0.2 and min(y) >= -T.D - 1e-9, f"the bit bores to {T.D} and the housing never comes within {min(y + HOUSE_Y):.2f} of the plank")
    s = [T.scroll(t)[0] for t in FRAMES]
    check(all(b2 >= a2 - 1e-9 for a2, b2 in zip(s, s[1:])), "the plank only ever feeds one way")
    cur = np.array(SHOT["cur"])
    boring = np.array([any(k <= t < e for a, b, k, e in T.CYCLES) for t in FRAMES])
    check(np.all(cur <= T.D + 1e-9) and np.all(cur[y < 0] >= np.minimum(T.D, -y[y < 0]) - 2e-3)
          and np.all(np.abs(cur[boring] - np.clip(-y[boring], 0, T.D)) < 2e-3),
          "the hole being bored is exactly as deep as the bit has gone, and the bit never sits deeper than its hole")


def shape():
    step = (T.theta(T.PAINT[0]) - T.theta(T.PAINT[1])) / (2 * math.pi / 3)
    check(abs(step - 1) < 1e-6, f"the trail is exactly one 120-degree step ({step:.6f}), from {T.PAINT[0]} s to the payoff at {T.PAYOFF} s")
    check(T.PAYOFF < T.XRAY[1] and T.E_X < T.FEED[0] and T.FEED[1] <= T.LAND and T.DUR - T.LAND >= 2.0,
          f"payoff {T.PAYOFF} s ({T.PAYOFF / T.DUR:.0%}), the fresh hole lands at {T.LAND} s and is held {T.DUR - T.LAND:.1f} s to the end")
    check(abs(T.bit_y(0) - 0.263) < 0.002 and T.scroll(0)[:2] == (0, 0.0), "frame 0 (the feed thumbnail) is v1's: same bit height, same plank")
    x, sr = sf.read(HERE / "build/audio_b.wav")
    x = x.mean(1)
    db = lambda a, b: 20 * math.log10(math.sqrt(float((x[int(a * sr):int(b * sr)] ** 2).mean())) + 1e-12)
    pay, drop = db(T.PAYOFF, T.PAYOFF + 1), db(T.DROP, T.DROP + 1)
    loudest = max(db(t, t + 1) for t in range(int(T.DUR)))
    check(abs(pay - loudest) < 1e-9 and pay > drop + 2, f"the payoff second is the loudest ({pay:.1f} dB, the drop {drop:.1f} dB)")
    tail = [db(t, t + 1) for t in range(int(T.LAND), int(T.DUR))]
    check(min(tail) > -20, f"the held ending stays up (every second from {T.LAND:.0f} s: {min(tail):.1f} dB or louder, no fade)")
    check(any(k == "final" and T.DUR - t <= 1.5 for t, k in T.events()), "the reel ends on a hit (a last knock in the final 1.5 s)")
    tx = T.TEXT
    for t in np.arange(0, T.DUR, 0.05):
        on = [k for k, (a, b) in tx.items() if a <= t < b]
        if len(on) > 3:
            break
    check(len(on) <= 3, "at most 3 text items on screen at once")
    check(all(len(T.WORDS[k]) <= 5 for k in ("open2", "caption", "real", "full")), "the bet, the payoff caption and the answer are 5 words or fewer each")


def layout():
    """No text in the top 220 px, the bottom 420 px or the right 140 px: every main line measured in Candara Bold at its
    size and position in the tsx (centred on x = 470; "Real." at its pop's largest; the label at its highest).
    Every line is at least 42 px."""
    f = lambda s, b=True: ImageFont.truetype(r"C:\Windows\Fonts\candarab.ttf" if b else r"C:\Windows\Fonts\candara.ttf", s)
    X = 470
    lines = [("Square holes.", 96, 320), ("Fake or real?", 96, 435), ("A triangle cuts the square.", 76, 300),
             ("Real.", 150 * 1.22, 465), ("Full story → full video", 46, 1440, False), ("a triangle", 52, 520)]
    bad = []
    for txt, size, yy, *b in lines:
        l, tp, rr, bt = f(size, *b).getbbox(txt)
        w, h = (rr - l) * 1.06, bt - tp        # word gaps are 0.26 em in the tsx, a touch wider than the font's space
        if X - w / 2 < 0 or X + w / 2 > W - 140 or yy - h / 2 < 220 or yy + h / 2 > H - 420:
            bad.append((txt, round(X - w / 2), round(X + w / 2)))
    check(not bad, "every main line clears the safe zones" + (f"; outside: {bad}" if bad else ""))
    check(min(ln[1] for ln in lines) >= 42, f"no text under 42 px (smallest {min(ln[1] for ln in lines)} px)")


def kit():
    cuts = json.loads((HERE / "cuts.json").read_text())
    check(cuts["cuts"] == [t for t, _ in T.events()], f"cuts.json = the timeline's {len(cuts['cuts'])} beat events")
    off = [t for t in cuts["cuts"] if abs(t / (T.BEAT / 4) - round(t / (T.BEAT / 4))) > 1e-9]
    check(not off, "every cut sits on the 120 BPM grid (16ths)")
    check_onsets(HERE / "build/audio_a.wav", cuts["cuts"], roll=0.25)
    check_onsets(HERE / "build/audio_b.wav", cuts["cuts"], roll=0.25)
    for fl, lufs in ((HERE / f"{NAME}.mp4", -14), (HERE / f"{NAME}_trendsync.mp4", -24)):
        check_format(fl)
        check_loudness(fl, lufs)
    print("INFO loop: a deliberate hard cut (the held answer -> frame 0's bet), so the kit's seamless-loop check is skipped")
    print("     frame 0 at feed size:", thumb(HERE / f"{NAME}.mp4", HERE / "build/thumb_200.png"))


if __name__ == "__main__":
    maths()
    motion()
    shape()
    layout()
    if "--maths" not in sys.argv:
        kit()
    sys.exit(0 if summary() else 1)
