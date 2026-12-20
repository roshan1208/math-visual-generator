"""4K upload master: upscale the finished HD video for YouTube.

    python core/master4k.py videos/<name> [input.mp4]

YouTube gives 4K uploads a better codec and bitrate even for 1080p viewers (less banding in dark scenes, sharper
text on TVs). This is a Lanczos upscale of the finished file, not a re-render: no animation work, local only.
Default input is videos/<name>/<script.json "output">. Writes <stem>_4k.mp4 beside it (mp4s are git-ignored);
upload that file and keep the HD one as the master.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import time
from pathlib import Path

import imageio_ffmpeg

FF = imageio_ffmpeg.get_ffmpeg_exe()


def size(video: Path) -> tuple[int, int]:
    err = subprocess.run([FF, "-hide_banner", "-i", str(video)], capture_output=True, text=True).stderr
    m = re.search(r"Video:.*?(\d{3,5})x(\d{3,5})", err)
    if not m:
        sys.exit(f"could not read the video size of {video}")
    return int(m.group(1)), int(m.group(2))


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    vdir = Path(sys.argv[1]).resolve()
    if len(sys.argv) > 2:
        src = Path(sys.argv[2]).resolve()
    else:
        src = vdir / json.loads((vdir / "script.json").read_text(encoding="utf-8"))["output"]
    if not src.exists():
        sys.exit(f"missing {src}: finish the HD video first")
    w, h = size(src)
    if min(w, h) >= 2160:
        sys.exit(f"{src.name} is already {w}x{h}")
    tw, th = (3840, 2160) if w >= h else (2160, 3840)
    out = src.with_name(f"{src.stem}_4k.mp4")
    t0 = time.time()
    subprocess.run([FF, "-y", "-v", "error", "-i", str(src),
                    "-vf", f"scale={tw}:{th}:flags=lanczos", "-c:v", "libx264", "-preset", "medium", "-crf", "16",
                    "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", str(out)], check=True)
    mb = out.stat().st_size / 1e6
    print(f"4K MASTER OK  {out}  {tw}x{th}  {mb:.0f} MB  ({time.time() - t0:.0f} s)  upload this file")


if __name__ == "__main__":
    main()
