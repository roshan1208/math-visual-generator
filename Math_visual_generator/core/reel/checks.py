"""Checks every reel runs (each reel's verify.py adds its own maths and imports these).
   check_onsets   our cut sounds land on the cut times
   check_loop     position: last frame = frame 0; motion: the step last -> 0 is no bigger than the steps either side
                  of it, so a seamless loop doesn't stutter or freeze at the seam
   check_format   1080x1920, 60 fps, 15-30 s, colour tags
   check_loudness integrated LUFS of an export
   thumb          frame 0 at feed size (200 px tall) for the thumbnail check
"""
import json
import re
import subprocess
from pathlib import Path

import imageio_ffmpeg
import numpy as np
import soundfile as sf
from scipy.signal import stft

FF = imageio_ffmpeg.get_ffmpeg_exe()
_ok = [True]


def check(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    _ok[0] &= bool(cond)
    return bool(cond)


def summary():
    print("ALL PASS" if _ok[0] else "SOME CHECKS FAILED")
    return _ok[0]


def check_onsets(wav, cuts, band=2500, window=0.02, max_err=0.006, roll=0.0):
    """roll > 0 (seamless-loop audio only): rotate the loop by roll seconds first, so a cut at 0:00 can be measured
    (an STFT can't see an onset on the very first sample)."""
    x, sr = sf.read(wav)
    if x.ndim > 1:
        x = x.mean(1)
    if roll:
        x = np.roll(x, int(round(roll * sr)))
        cuts = [(c + roll) % (len(x) / sr) for c in cuts]
    hop = int(sr * 0.001)
    f, t, Z = stft(x, sr, nperseg=256, noverlap=256 - hop, boundary=None)
    d = np.maximum(0, np.diff(np.log1p(500 * np.abs(Z[f > band])), axis=1)).sum(0)
    err = []
    for c in cuts:
        m = (t[1:] > c - window) & (t[1:] < c + window)
        err.append(abs(t[1:][m][np.argmax(d[m])] - c))
    return check(np.max(err) < max_err, f"our cut sounds land on the cut times (mean {np.mean(err) * 1000:.1f} ms, max {np.max(err) * 1000:.1f} ms)")


def _frames(vid, args, n, w=270, h=480):
    raw = subprocess.run([FF, "-v", "error", *args, "-i", str(vid), "-frames:v", str(n), "-vf", f"scale={w}:{h}", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3).astype(float)


def check_loop(vid, pos_tol=2.0, motion_factor=1.6):
    """Position FAILs if the seam is a jump: the last frame must equal frame 0 (static seam) or sit one normal motion
    step before it (moving seam). Motion only WARNs, because a deliberate reset (a kept rewind) may change direction."""
    head = _frames(vid, [], 3)
    tail = _frames(vid, ["-sseof", "-0.1"], 30)[-3:]
    mad = lambda a, b: float(np.abs(a - b).mean())
    seam = mad(tail[-1], head[0])
    check(seam < pos_tol or seam <= motion_factor * max(mad(tail[-2], tail[-1]), mad(head[0], head[1])) + pos_tol,
          f"loop position: last frame -> frame 0 differs by {seam:.2f}/255 [{Path(vid).name}]")
    steps = [mad(tail[0], tail[1]), mad(tail[1], tail[2]), mad(head[0], head[1]), mad(head[1], head[2])]
    ref = max(np.median(steps), 0.05)
    smooth = seam <= motion_factor * ref + 0.5
    print(("PASS " if smooth else "WARN ") + f"loop motion: seam step {seam:.2f} vs neighbouring steps {np.round(steps, 2).tolist()}"
          + ("" if smooth else " (a visible jump at the seam: fine only for a deliberate reset)"))
    return smooth


def probe(vid):
    r = subprocess.run([FF, "-hide_banner", "-i", str(vid)], capture_output=True, text=True).stderr
    v = re.search(r"Video: .*?, (\d+)x(\d+).*?, ([\d.]+) fps", r)
    tags = re.search(r"Video: \w+ [^,]*, (\w+)\(([^)]*)\)", r)
    d = re.search(r"Duration: (\d+):(\d+):([\d.]+)", r)
    return {"w": int(v[1]), "h": int(v[2]), "fps": float(v[3]), "dur": int(d[1]) * 3600 + int(d[2]) * 60 + float(d[3]),
            "pix": tags[1] if tags else "?", "color": tags[2] if tags else "?"}


def check_format(vid, w=1080, h=1920, fps=60, lo=15.0, hi=30.0):
    p = probe(vid)
    check((p["w"], p["h"]) == (w, h) and abs(p["fps"] - fps) < 0.01 and lo <= p["dur"] <= hi,
          f"format {p['w']}x{p['h']} @ {p['fps']:g} fps, {p['dur']:.2f} s [{Path(vid).name}]")
    print(f"     colour: {p['pix']} ({p['color']})")
    return p


def check_loudness(vid, target, tol=1.0):
    r = subprocess.run([FF, "-hide_banner", "-i", str(vid), "-af", "loudnorm=print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    m = json.loads(re.findall(r"\{[^{}]*\}", r)[-1])
    i = float(m["input_i"])
    return check(abs(i - target) <= tol, f"loudness {i:.1f} LUFS (target {target}) [{Path(vid).name}]")


def check_safe(vid, step=0.25, limit=70, scenery=(), floor=()):
    """Generic Shorts safe-zone check (from black_hole/reel/verify.py): nothing sharp and bright in the top 220 px,
    the bottom 420 px or the right 140 px of a 1080x1920 frame, every `step` s. A 7x7 minimum filter drops point
    stars/glints, subtracting the 81-px local mean drops soft glows: what is left is text or a hard-edged subject.
    scenery: (y0, y1) bands of the right strip to skip (scenery meant to run off the edge, e.g. a disk).
    floor: (t0, t1) windows where the top/bottom bands hold only ground or sky scenery (terrain, boulders running off the
    frame, e.g. jump_space's asteroid surface); the hero and text are still checked by eye on the peek frames."""
    from scipy.ndimage import minimum_filter, uniform_filter
    p = probe(vid)
    worst = {"top": 0.0, "bottom": 0.0, "right": 0.0}
    for t in np.arange(0, p["dur"] - 0.05, step):
        raw = subprocess.run([FF, "-v", "error", "-ss", f"{t:.3f}", "-i", str(vid), "-frames:v", "1", "-vf", "scale=1080:1920",
                              "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
        f = np.frombuffer(raw, np.uint8)[:1080 * 1920].reshape(1920, 1080).astype(float)
        g = minimum_filter(f, 7) - uniform_filter(f, 81)
        if not any(a <= t < b for a, b in floor):
            worst["top"] = max(worst["top"], g[:220].max())
            worst["bottom"] = max(worst["bottom"], g[1500:].max())
        right = g[220:1500, 940:].copy()
        for y0, y1 in scenery:
            right[max(0, y0 - 220):max(0, y1 - 220)] = 0
        worst["right"] = max(worst["right"], right.max())
    return check(max(worst.values()) < limit, f"safe zones clear every {step} s (sharpest patch above surroundings: top "
                 f"{worst['top']:.0f}, bottom {worst['bottom']:.0f}, right {worst['right']:.0f} /255, limit {limit})")


def thumb(vid, out, h=200):
    """Frame 0 at feed size: look at it, it must read as one striking image without the answer."""
    subprocess.run([FF, "-v", "error", "-y", "-i", str(vid), "-frames:v", "1", "-vf", f"scale=-2:{h}", str(out)], check=True)
    return out
