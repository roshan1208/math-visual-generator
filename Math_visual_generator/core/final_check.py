"""Check a FINISHED video file (after shot3d splicing and finish.py), which qa.py can't: qa.py runs on the 2D
render, so it misses everything inside 3D shots and everything finish.py does to the sound.

  python core/final_check.py videos/<name>/<name>.mp4      # prints FAIL/WARN lines, exit 1 on any FAIL

FAIL: wrong format (854x480 drafts only WARN), loudness off -14 LUFS by > 1, true peak above 0 dBTP (clipped), dead air (true silence,
music included) of >= 1.5 s in the first 45 s.
WARN: a peak above -1 dBFS, dead air >= 2.5 s later, a frozen picture >= 4 s, more than 20% of 3 s windows with almost no visible change,
more than 2 s of near-black frames. Decide each one: fix it, or say in the wrap-up why it is intended.
"""
import re
import subprocess
import sys

import imageio_ffmpeg
import numpy as np

FF = imageio_ffmpeg.get_ffmpeg_exe()
W, H, FPS = 320, 180, 4


def main(path):
    info = subprocess.run([FF, "-i", path], capture_output=True, text=True).stderr
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", info)
    dur = int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3])
    v = re.search(r"Video: .*?(\d{3,4})x(\d{3,4})[ ,].*?([\d.]+) fps", info)
    fails, warns = [], []
    if v and (v[1], v[2]) == ("854", "480") and float(v[3]) >= 29:
        warns.append("format: 854x480 draft (fine for the draft preflight; the final must be 1920x1080 or 3840x2160)")
    elif not v or (v[1], v[2]) not in (("1920", "1080"), ("3840", "2160")) or float(v[3]) < 29:
        fails.append(f"format: {v[1] + 'x' + v[2] + ' ' + v[3] + ' fps' if v else 'no video stream'} (want 1920x1080 or 3840x2160)")
    if "Audio:" not in info:
        fails.append("no audio stream")
    a = subprocess.run([FF, "-nostats", "-i", path, "-vn", "-af",
                        "ebur128=peak=true,silencedetect=noise=-45dB:d=1.5", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    lufs = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", a)[-1])
    peak = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", a)[-1])
    if abs(lufs + 14) > 1:
        fails.append(f"loudness {lufs} LUFS (want -14)")
    if peak > 0.0:
        fails.append(f"true peak {peak} dBTP: clipped; re-run finish.py (it now limits after loudnorm)")
    elif peak > -1.0:
        warns.append(f"true peak {peak} dBTP (target <= -1; finish.py now limits to about -1.5)")
    for s, e in zip(re.findall(r"silence_start: ([\d.]+)", a), re.findall(r"silence_end: ([\d.]+)", a)):
        s, d = float(s), float(e) - float(s)
        if s < 45:
            fails.append(f"dead air {d:.1f}s at {s:.1f}s (opening: keep a music/room bed under pauses, <= 1.5 s)")
        elif d >= 2.5:
            warns.append(f"dead air {d:.1f}s at {s:.1f}s (true silence loses viewers; keep a bed under it)")
    p = subprocess.Popen([FF, "-v", "error", "-i", path, "-vf", f"fps={FPS},scale={W}:{H}", "-f", "rawvideo",
                          "-pix_fmt", "gray", "-"], stdout=subprocess.PIPE)
    prev, diffs, lum = None, [], []
    while True:
        b = p.stdout.read(W * H)
        if len(b) < W * H:
            break
        g = np.frombuffer(b, np.uint8).astype(np.float32)
        lum.append(g.mean())
        if prev is not None:
            diffs.append(np.abs(g - prev).mean())
        prev = g
    p.wait()
    d = np.array(diffs)
    run, start = 0, 0
    for i, x in enumerate(d):
        if x < 0.35:
            run += 1
            if run == 1:
                start = i
        else:
            if run / FPS >= 4:
                warns.append(f"frozen picture {run / FPS:.1f}s at {start / FPS:.1f}s")
            run = 0
    k = 3 * FPS
    if len(d) > k:
        slow = (np.convolve(d, np.ones(k) / k, "valid") < 0.6).mean() * 100
        if slow > 20:
            warns.append(f"{slow:.0f}% of 3 s windows barely change (pacing: give those stretches motion or cut them)")
    black = (np.array(lum) < 6).sum() / FPS
    if black > 2:
        warns.append(f"{black:.1f}s of near-black frames (intended? a dark frame needs a big lit subject)")
    print(f"{path}: {dur:.1f}s, {lufs} LUFS, peak {peak} dBFS")
    for f in fails:
        print("FAIL ", f)
    for w in warns:
        print("WARN ", w)
    print("PASS" if not fails else "FAIL", f"({len(fails)} fail, {len(warns)} warn)")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main(sys.argv[1])
