"""Contact sheet of chosen instants from a render (dev aid): python sheet.py <video> <out.png> t1 t2 ... [--w 270]"""
import subprocess
import sys
from pathlib import Path

import imageio_ffmpeg
from PIL import Image, ImageDraw

FF = imageio_ffmpeg.get_ffmpeg_exe()


def grab(vid, t, w):
    h = w * 16 // 9
    raw = subprocess.run([FF, "-v", "error", "-ss", f"{t:.3f}", "-i", str(vid), "-frames:v", "1", "-vf", f"scale={w}:{h}", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return Image.frombytes("RGB", (w, h), raw)


def main():
    args = sys.argv[1:]
    w = 270
    if "--w" in args:
        i = args.index("--w"); w = int(args[i + 1]); del args[i:i + 2]
    vid, out, ts = args[0], args[1], [float(x) for x in args[2:]]
    cols = min(6, len(ts))
    h = w * 16 // 9
    s = Image.new("RGB", (w * cols, (h + 18) * -(-len(ts) // cols)), (30, 30, 30))
    for i, t in enumerate(ts):
        x, y = w * (i % cols), (h + 18) * (i // cols)
        s.paste(grab(vid, t, w), (x, y + 18))
        ImageDraw.Draw(s).text((x + 4, y + 3), f"{t:.2f}s", fill=(255, 220, 80))
    s.save(out)
    print(out)


if __name__ == "__main__":
    main()
