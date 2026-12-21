"""Parallel render of a video's scene.py: Manim is single-threaded, so the
scene's play() calls are split into ranges (-n a,b), each range renders in
its own process, and the chunks are concatenated. Skipped plays still
advance time and run updaters, so every chunk starts from the exact state a
full render would have.

Usage: python core/render.py <video_dir> [--quality k|h|l] [--jobs N] [--plays a,b]
  k = native 4K (3840x2160/60, the final for long videos), h = HD 1920x1080/60, l = 480p/30 draft.
  --plays a,b renders only plays a..b-1 into build/render_test_<q>/ (the 4K-vs-HD test; silent.mp4 is untouched).
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

CORE = Path(__file__).parent
QUALITY = {"k": ["-r", "3840,2160", "--fps", "60"], "h": ["-r", "1920,1080", "--fps", "60"], "l": ["-r", "854,480", "--fps", "30"]}


def ffmpeg() -> str:
    import imageio_ffmpeg

    return imageio_ffmpeg.get_ffmpeg_exe()


def split(durations: list[float], jobs: int) -> list[tuple[int, int]]:
    """Contiguous ranges of roughly equal screen time (cost ≈ frames)."""
    total = sum(durations)
    ranges, start, acc = [], 0, 0.0
    for i, d in enumerate(durations):
        acc += d
        if acc >= total / jobs and len(ranges) < jobs - 1:
            ranges.append((start, i + 1))
            start, acc = i + 1, 0.0
    ranges.append((start, len(durations)))
    return [r for r in ranges if r[1] > r[0]]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--quality", default="h", choices=QUALITY)
    ap.add_argument("--jobs", type=int, help="parallel Manim processes (default 12; 4 at 4K, where 10+ ran out of RAM)")
    ap.add_argument("--plays", help="a,b: render only plays a..b-1 (test slice)")
    a = ap.parse_args()
    a.jobs = a.jobs or (4 if a.quality == "k" else 12)
    video = Path(a.video).resolve()
    cls = json.loads((video / "script.json").read_text(encoding="utf-8"))["scene_class"]
    out = video / "build" / (f"render_test_{a.quality}" if a.plays else "render")
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("media_*"):
        shutil.rmtree(old, ignore_errors=True)
    q = QUALITY[a.quality]
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONPATH=str(CORE) + os.pathsep + os.environ.get("PYTHONPATH", ""))

    def manim(args: list[str], log: Path, extra_env=None) -> int:
        with open(log, "w", encoding="utf-8") as fh:
            return subprocess.call([sys.executable, "-m", "manim", *args, "--disable_caching", "scene.py", cls],
                                   cwd=video, stdout=fh, stderr=subprocess.STDOUT, env=dict(env, **(extra_env or {})))

    # Dry pass (-s: last frame only) logging each play's run time.
    plays = out / "plays.txt"
    plays.unlink(missing_ok=True)  # the scene appends
    log = out / "count.log"
    if manim([*q, "-s", "--media_dir", str(out / "media_count")], log, {"EULER_PLAY_LOG": str(plays)}) != 0:
        sys.exit(f"count pass failed, see {log}")
    for line in log.read_text(encoding="utf-8", errors="replace").splitlines():
        if "OVERRUN" in line:
            print("  !", line.strip(), flush=True)
    durs = [float(x) for x in plays.read_text().split()]
    if a.plays:
        s, e = map(int, a.plays.split(","))
        ranges = split(durs[s:e], a.jobs)
        ranges = [(s + r0, s + r1) for r0, r1 in ranges]
    else:
        ranges = split(durs, a.jobs)
    print(f"{len(durs)} plays, {sum(durs):.2f}s → {len(ranges)} chunks", flush=True)

    t0 = time.time()

    for old in out.glob("text_*.log"):
        old.unlink()

    def job(k_range):
        k, (s, e) = k_range
        media = out / f"media_{k:02d}"
        rc = manim([*q, "-n", f"{s},{e - 1}", "--media_dir", str(media), "-o", f"chunk_{k:02d}"], out / f"chunk_{k:02d}.log",
                   {"EULER_TEXT_LOG": str(out / f"text_{k:02d}.log")})  # -n end is inclusive; text log → qa
        found = list(media.rglob(f"chunk_{k:02d}.mp4"))
        return rc, found[0] if found else None

    with ThreadPoolExecutor(a.jobs) as ex:
        results = list(ex.map(job, enumerate(ranges)))
    if any(rc != 0 or f is None for rc, f in results):
        sys.exit(f"a chunk failed; see {out}/chunk_*.log")
    listing = out / "concat.txt"
    listing.write_text("".join(f"file '{f.as_posix()}'\n" for _, f in results), encoding="utf-8")
    silent = out / "silent.mp4"
    subprocess.run([ffmpeg(), "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(listing), "-c", "copy", str(silent)], check=True)
    print(f"wrote {silent} in {time.time() - t0:.0f}s")
    if a.plays:
        return  # a test slice: no QA, nothing downstream reads it
    from qa import run as qa  # every render ends with the quality check and contact sheets
    qa(video, silent)


if __name__ == "__main__":
    main()
