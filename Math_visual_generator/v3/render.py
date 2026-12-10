"""Parallel render: Manim is single-threaded, so split the scene's play()
calls into ranges (-n a,b), render each range in its own process, and
concatenate. Skipped plays still advance time and run updaters, so every
chunk starts from the exact state the full render would have.

Usage: python render.py [--quality h|l] [--jobs 10]
Then:  python mix_audio.py out/silent.mp4 out/euler_final.mp4
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
OUT = HERE / "build" / "render"
QUALITY = {"h": ["-r", "1920,1080", "--fps", "60"], "l": ["-r", "854,480", "--fps", "30"]}


def manim(args: list[str], log: Path) -> int:
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    with open(log, "w", encoding="utf-8") as fh:
        return subprocess.call(
            [sys.executable, "-m", "manim", *args, "--disable_caching", "scene.py", "Euler2"],
            cwd=HERE, stdout=fh, stderr=subprocess.STDOUT, env=env,
        )


def count_plays(q: list[str]) -> list[float]:
    """Dry pass (-s: last frame only) logging each play's run time."""
    log = OUT / "count.log"
    env_log = OUT / "plays.txt"
    env_log.unlink(missing_ok=True)  # the scene appends
    os.environ["EULER_PLAY_LOG"] = str(env_log)
    rc = manim([*q, "-s", "--media_dir", str(OUT / "media_count")], log)
    del os.environ["EULER_PLAY_LOG"]
    if rc != 0:
        sys.exit(f"count pass failed, see {log}")
    for line in log.read_text(encoding="utf-8", errors="replace").splitlines():
        if "OVERRUN" in line:
            print("  !", line.strip(), flush=True)
    return [float(x) for x in env_log.read_text().split()]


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


def ffmpeg() -> str:
    import imageio_ffmpeg

    return imageio_ffmpeg.get_ffmpeg_exe()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quality", default="h", choices=QUALITY)
    ap.add_argument("--jobs", type=int, default=10)
    a = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    import shutil

    for old in OUT.glob("media_*"):
        shutil.rmtree(old, ignore_errors=True)
    q = QUALITY[a.quality]

    durs = count_plays(q)
    ranges = split(durs, a.jobs)
    print(f"{len(durs)} plays, {sum(durs):.2f}s → {len(ranges)} chunks: {ranges}", flush=True)

    t0 = time.time()

    def job(k_range):
        k, (s, e) = k_range
        media = OUT / f"media_{k:02d}"
        # Manim's -n end is inclusive.
        rc = manim([*q, "-n", f"{s},{e - 1}", "--media_dir", str(media), "-o", f"chunk_{k:02d}"], OUT / f"chunk_{k:02d}.log")
        found = list(media.rglob(f"chunk_{k:02d}.mp4"))
        print(f"  chunk {k} plays {s}-{e - 1}: rc={rc} {time.time() - t0:.0f}s", flush=True)
        return rc, found[0] if found else None

    with ThreadPoolExecutor(a.jobs) as ex:
        results = list(ex.map(job, enumerate(ranges)))
    if any(rc != 0 or f is None for rc, f in results):
        sys.exit("a chunk failed; see out/chunk_*.log")

    listing = OUT / "concat.txt"
    listing.write_text("".join(f"file '{f.as_posix()}'\n" for _, f in results), encoding="utf-8")
    silent = OUT / "silent.mp4"
    subprocess.run([ffmpeg(), "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(listing), "-c", "copy", str(silent)], check=True)
    print(f"wrote {silent} in {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
