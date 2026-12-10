"""Render-and-inspect: grab frames at given times into one labelled grid.
Usage: python contact_sheet.py <video> <out.png> t1 t2 ...  (default: key beats)"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

KEY_TIMES = [2.5, 8.9, 12.5, 17.0, 22.5, 28.5, 32.6, 42.0, 47.9, 52.0, 56.5, 59.5, 61.0, 63.9, 66.4, 70.2, 72.3, 76.2, 77.9, 83.3, 85.5, 88.0]


def grab(video: str, t: float, width: int) -> Image.Image:
    import imageio_ffmpeg

    raw = subprocess.run(
        [imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-ss", f"{t:.3f}", "-i", video, "-frames:v", "1",
         "-vf", f"scale={width}:-2", "-f", "image2pipe", "-vcodec", "png", "-"],
        capture_output=True, check=True,
    ).stdout
    from io import BytesIO

    return Image.open(BytesIO(raw)).convert("RGB")


def main():
    video, out = sys.argv[1], sys.argv[2]
    times = [float(x) for x in sys.argv[3:]] or KEY_TIMES
    w, cols = 480, 4
    frames = [grab(video, t, w) for t in times]
    h = frames[0].height
    sheet = Image.new("RGB", (cols * w, -(-len(frames) // cols) * h), "black")
    for i, (t, f) in enumerate(zip(times, frames)):
        d = ImageDraw.Draw(f)
        d.rectangle([0, 0, 64, 18], fill="black")
        d.text((4, 3), f"{t:5.1f}s", fill="yellow")
        sheet.paste(f, ((i % cols) * w, (i // cols) * h))
    sheet.save(out)
    print("wrote", out, Path(out).stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
