"""Real stock footage (Pexels Videos API) for cutaway shots: fetch, cache, grade and crop to 9:16.

Why: a video made only of animated graphics reads as one long animation. Cutting to real footage between
graphic beats gives the edit rhythm and 'real world' texture of hand-made shorts. Footage is graded toward the
brand palette (cool shadows, warm highlights, slightly desaturated, vignetted) so it sits with the graphics.
Everything here is best-effort: any failure returns None and the caller keeps a graphic shot instead.
"""
from __future__ import annotations

import json
import os
import random
import subprocess
from pathlib import Path

CACHE_DIR = Path("assets/broll_cache")

# cool shadows + warm highlights, a touch desaturated and darker so overlays/captions stay readable
GRADE_VF = ("eq=contrast=1.08:saturation=0.82:brightness=-0.07:gamma=0.96,"
            "colorbalance=rs=-0.05:gs=-0.01:bs=0.07:rm=0.01:bm=0.04:rh=0.07:gh=0.02:bh=-0.05,"
            "vignette=angle=PI/5")


def _ffmpeg() -> str:
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        return "ffmpeg"


def _http():
    import requests
    try:
        import truststore
        truststore.inject_into_ssl()
    except ImportError:
        pass
    return requests


def fetch_clip(query: str, min_duration: float, used: set, cache_dir: Path = CACHE_DIR) -> dict | None:
    """Search Pexels for a portrait clip and download it. Returns {"path", "id", "duration"} or None.
    `used` is a set of already-chosen video ids so one video never repeats the same clip."""
    key = os.environ.get("PEXELS_API_KEY")
    if not key or not query:
        return None
    requests = _http()
    cache_dir.mkdir(parents=True, exist_ok=True)
    try:
        resp = requests.get("https://api.pexels.com/videos/search", timeout=30,
                            params={"query": query, "orientation": "portrait", "per_page": 15, "size": "medium"},
                            headers={"Authorization": key})
        resp.raise_for_status()
        videos = resp.json().get("videos", [])
    except Exception as exc:
        print(f"    b-roll search failed for {query!r}: {str(exc)[:80]}")
        return None
    fresh = [v for v in videos if v["id"] not in used and v.get("duration", 0) >= min(min_duration, 4)]
    if not fresh:
        return None
    # prefer the clip nearest 1080p portrait; Pexels returns relevance-ordered results, so keep order as tiebreak
    for video in fresh[:6]:
        files = [f for f in video["video_files"] if f.get("file_type") == "video/mp4"
                 and f.get("height", 0) > f.get("width", 1) and 720 <= f.get("width", 0) <= 1440]
        if not files:
            continue
        pick = min(files, key=lambda f: abs(f["width"] - 1080))
        path = cache_dir / f"{video['id']}.mp4"
        try:
            if not path.exists() or path.stat().st_size < 50_000:
                with requests.get(pick["link"], stream=True, timeout=60) as r:
                    r.raise_for_status()
                    tmp = path.with_suffix(".part")
                    with open(tmp, "wb") as fh:
                        for chunk in r.iter_content(1 << 20):
                            fh.write(chunk)
                    tmp.replace(path)
        except Exception as exc:
            print(f"    b-roll download failed ({str(exc)[:80]})")
            continue
        used.add(video["id"])
        return {"path": str(path), "id": video["id"], "duration": float(video.get("duration", 8))}
    return None


def prepare_shot(clip: dict, duration: float, out: Path, seed: int = 0) -> Path:
    """Cut `duration` seconds from the clip (random but deterministic start), cover-crop to 1080x1920, 30fps, graded."""
    rng = random.Random(f"{clip['id']}-{seed}")
    slack = max(0.0, clip["duration"] - duration - 0.3)
    start = rng.uniform(0, slack) if slack > 0 else 0.0
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = [_ffmpeg(), "-y", "-loglevel", "error", "-stream_loop", "-1", "-ss", f"{start:.2f}", "-i", clip["path"],
           "-t", f"{duration + 0.1:.2f}", "-an",
           "-vf", f"fps=30,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,{GRADE_VF}",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", str(out)]
    subprocess.run(cmd, check=True)
    return out
