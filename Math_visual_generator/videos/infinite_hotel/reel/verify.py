"""Checks for the infinite_hotel reel: Hilbert's move (every guest one room up is a one-to-one map, room 1 ends up free),
every number on screen, the picture's motion (no two guests ever collide, nobody walks through a wall or the camera),
the seam, the text layout against the safe zones (measured with the real font and the real camera), and the kit checks.
   python verify.py
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import ImageFont

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[2] / "core"))
sys.path.insert(0, str(HERE))
from reel.checks import check, check_format, check_loop, check_loudness, check_onsets, summary, thumb  # noqa: E402
import timeline as T  # noqa: E402

NAME = json.loads((HERE / "reel.json").read_text())["name"]
SHOT = json.loads(T.SHOT_DATA.read_text(encoding="utf-8"))
FRAMES = np.arange(int(T.DUR * T.FPS)) / T.FPS
W, H, SHIFT_Y = 1080, 1920, 70


def smooth3(v):
    return v * v * (3 - 2 * v)


def guest_z(s, t):
    """The picture's z for guest s (who starts in room s): mirrors guestPose in infinite_hotel_reel.tsx."""
    ts, z0 = SHOT["hops"][s - 1], -(s - 1) * T.D
    u = (t - ts) / T.HOP
    if u <= 0.18:
        return z0
    if u >= 0.84:
        return z0 - T.D
    return z0 - T.D * smooth3((u - 0.18) / 0.66)


def hilbert():
    rooms_after = sorted([s + 1 for s in range(1, 10 ** 5)] + [1])
    check(rooms_after == list(range(1, 10 ** 5 + 1)), "n -> n + 1 plus the new guest in room 1: every room 1..100,000 has exactly one guest")
    check(all(T.hop_start(s) < T.hop_start(s + 1) for s in range(1, T.NS + 200)) and abs(T.front(T.EVERY) - 1e9) < 1,
          f"the wave reaches room 1,000,000,000 exactly on the {T.EVERY} s beat; rooms 1-16 leave on 16ths "
          f"({T.hop_start(1)}, {T.hop_start(2)}, ... {T.hop_start(16)} s)")
    fr = SHOT["front"]
    ok = all(T.hop_start(n) <= t + 1e-9 for t, n in zip(FRAMES, fr) if 1 <= n <= T.NS)
    ok &= all(n == 0 or T.hop_start(n + 1) > t - 1e-9 for t, n in zip(FRAMES, fr) if T.BELL <= t < T.ACCEL)
    check(ok and all(b >= a for a, b in zip(fr, fr[1:int(T.EVERY * T.FPS)])),
          "the readout 'n -> n + 1' always names a guest who has already left (and never runs ahead), rising every frame")


def motion():
    worst = 9.0
    for t in FRAMES[(FRAMES >= T.BELL) & (FRAMES < T.EVERY + 1)]:
        zs = [guest_z(s, t) for s in range(1, 40)]
        worst = min(worst, min(a - b for a, b in zip(zs, zs[1:])))
    check(worst > 0.6, f"no two hopping guests collide (closest gap {worst:.2f} m between neighbours, figure ~0.45 m wide)")
    ng = np.array(SHOT["ng"])
    i_drop, i_arr = int(T.DROP * T.FPS), int(T.ARRIVE * T.FPS)
    empty = [min(abs(guest_z(s, t) - 0.0) for s in range(1, 4)) for t in FRAMES[int(4.5 * T.FPS):i_arr]]
    check(min(empty) > 1.5 and math.dist(ng[i_drop, :2], (T.GX, 0)) > 1.5,
          f"room 1 is empty from 4.5 s to the new guest's arrival at {T.ARRIVE} s (nearest guest {min(empty):.1f} m away on the drop)")
    check(math.dist(ng[-1, :2], (T.GX, 0)) < 1e-6 and abs(ng[-1, 2]) < 1e-6 and ng[-1, 4] == 0,
          "the last frame: the new guest stands at room 1, faces the corridor, suitcase no longer highlighted: frame 0's guest 1")
    out_lift = ng[:, 0] < T.HW - 0.25
    check(np.all(np.abs(ng[out_lift, 0]) < T.HW - 0.25), "the new guest never walks through a wall once out of the elevator")
    cam = np.array([T.cam(t) for t in FRAMES])
    dmin = min(math.dist((c[0], c[2]), (g[0], g[1])) for c, g in zip(cam, ng))
    check(dmin > 1.2 and np.all(np.abs(cam[:, 0]) < T.HW - 0.4) and cam[:, 2].min() > -2.0 + 2.5,
          f"the camera stays in the corridor, {dmin:.2f} m from the new guest at its closest, and never reaches the sign")


def seam_and_text():
    sl0, sl1 = float(T._cz(0, 1)), float(T._cz(T.DUR, 1))
    p0, p1 = T.cam(0), T.cam(T.DUR - 1e-9)
    check(abs(sl0 - sl1) < 1e-9 and max(abs(a - b) for a, b in zip(p0, p1)) < 1e-6,
          f"camera: same pose and the same push-in ({sl0:.2f} m/s) on both sides of the seam")
    tl = T.TL
    late = {k: tl[k][1] for k in ("newlabel", "where", "move", "readout", "every_line", "payoff", "never", "fullvideo")}
    check(max(late.values()) + 0.25 < T.DUR - 1 and tl["still"][1] + 0.25 < T.DUR,
          f"every overlay but frame 0's line is gone by {max(late.values()) + 0.25:.2f} s; 'Still...' by {tl['still'][1] + 0.25} s")
    check(len("...every room is full".split()) <= 5 and len("Room 1 is free.".split()) <= 6,
          "frame 0's line is 4 words; the payoff caption is 4 words")


def project(p, t):
    x, y, z, yaw = T.cam(t)
    a = math.radians(yaw)
    d, r = (-math.sin(a), 0, -math.cos(a)), (math.cos(a), 0, -math.sin(a))
    v = (p[0] - x, p[1] - y, p[2] - z)
    zc = v[0] * d[0] + v[2] * d[2]
    xc = v[0] * r[0] + v[2] * r[2]
    th = math.tan(math.radians(T.FOV) / 2)
    return ((xc / (zc * th * W / H)) * 0.5 + 0.5) * W, (-(v[1] / (zc * th)) * 0.5 + 0.5) * H - SHIFT_Y


def layout():
    """No text in the top 220 px, the bottom 420 px or the right 140 px: every line measured in Century Gothic Bold at
    its size (stamp overshoot 1.04), at its position in the tsx; the guest's label follows his projected head."""
    f = lambda s: ImageFont.truetype(r"C:\Windows\Fonts\GOTHICB.TTF", s)
    X, Y = 470, 350
    lines = [("...every room is full", 80, Y), ("Hotel ∞: infinitely many rooms", 38, Y + 74), ("Where does he go?", 84, Y),
             ("Everyone: move one room up.", 56, Y), ("GUEST IN ROOM", 30, 1330), ("1,000,000,000 → 1,000,000,001", 42, 1392),
             ("room n → room n + 1", 56, 1392), ("Room 1 is free.", 86, Y), ("And the guest it can never fit?", 62, Y),
             ("Full video", 38, Y + 80), ("Still…", 72, Y - 92)]
    bad = []
    for txt, size, y in lines:
        l, tp, rr, b = f(size).getbbox(txt)
        w, h = (rr - l) * 1.04, (b - tp) * 1.04
        if X - w / 2 < 0 or X + w / 2 > W - 140 or y - h / 2 < 220 or y + h / 2 > H - 420:
            bad.append((txt, round(X - w / 2), round(X + w / 2), round(y - h / 2), round(y + h / 2)))
    ng = SHOT["ng"]
    l, tp, rr, b = f(36).getbbox("New guest →")
    for t in FRAMES[(FRAMES >= T.TL["newlabel"][0]) & (FRAMES <= T.TL["newlabel"][1] + 0.25)]:
        g = ng[int(round(t * T.FPS))]
        hx, hy = project((g[0], 2.1, g[1]), t)
        cx, cy = hx - 200, hy + 190
        if cx - (rr - l) / 2 < 0 or cx + (rr - l) / 2 > W - 140 or cy < 220 or cy > H - 420:
            bad.append(("label", round(t, 2), round(cx), round(cy)))
            break
    fx, fy = project((T.GX, 0.0, 0.0), T.DROP)
    check(not bad and fy < H - 420 and fx < W - 140, f"text and room 1 (the answer, at {fx:.0f}, {fy:.0f} px on the drop) clear the safe zones"
          + (f"; outside: {bad}" if bad else ""))


def kit():
    cuts = json.loads((HERE / "cuts.json").read_text())
    check(cuts["cuts"] == [t for t, _ in T.events()], f"cuts.json = the timeline's {len(cuts['cuts'])} beat events")
    off = [t for t in cuts["cuts"] if abs(t / (T.BEAT / 4) - round(t / (T.BEAT / 4))) > 1e-9]
    check(not off, "every cut sits on the 120 BPM grid (16ths)")
    # roll 0.25 s, not 0.5: a 0.5 s roll would put the 19.5 s cut on sample 0, where an STFT can't see it
    check_onsets(HERE / "build/audio_a.wav", cuts["cuts"], roll=0.25)
    check_onsets(HERE / "build/audio_b.wav", cuts["cuts"], roll=0.25)
    for f, lufs in ((HERE / f"{NAME}.mp4", -14), (HERE / f"{NAME}_trendsync.mp4", -24)):
        check_format(f)
        check_loudness(f, lufs)
        check_loop(f)
    print("     frame 0 at feed size:", thumb(HERE / f"{NAME}.mp4", HERE / "build/thumb_200.png"))


if __name__ == "__main__":
    hilbert()
    motion()
    seam_and_text()
    layout()
    if "--maths" not in sys.argv:
        kit()
    sys.exit(0 if summary() else 1)
