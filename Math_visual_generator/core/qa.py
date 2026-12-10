"""Automatic quality check of a rendered video: flags the problems a viewer would notice, and writes labelled
contact sheets at every section start and hit word, so the frames get looked at before anything ships.

Checks (on frames sampled at 4 fps, compared with the scene's background image):
  OVERRUN  a word cue reached late (from render's count.log)
  STILL    nothing moves for too long
  EMPTY    the frame is (almost) bare background
  SPARSE   a small subject lost in empty space for too long (reads as a slide, not a designed frame)
  HOOK     the first second is static or sparse (viewers decide here)
  CLIP     text cut by the frame edge (exact: logged per text mobject during the render)
  CAPTION  text in the bottom band while narration plays (captions are burned there), or a busy band for long
  EDGE     (old renders without text logs only) content touching the frame border
  HIT      a hit word lands with no visible change on screen

Usage: python core/qa.py <video_dir> [--video path.mp4]
Writes build/qa/report.txt and build/qa/sheet_XX.png.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

FPS, W, H = 4, 320, 180
STILL_S = 3.0          # longest acceptable stretch with no motion
EMPTY_S = 1.5          # longest acceptable near-empty stretch
SPARSE_S = 4.0         # longest acceptable stretch with under 3% of the frame filled
EDGE_S = 1.0           # content may cross the border briefly (things flying in/out)
CAPTION_BAND = 0.11    # bottom fraction of the frame owned by captions (y < -3 of 8 units ≈ 12.5%)
OVERRUN_OK = 0.2       # seconds


def ffmpeg() -> str:
    import imageio_ffmpeg

    return imageio_ffmpeg.get_ffmpeg_exe()


def read_frames(video: Path) -> np.ndarray:
    raw = subprocess.run([ffmpeg(), "-v", "error", "-i", str(video), "-vf", f"fps={FPS},scale={W}:{H}",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3).astype(np.int16)


def background(build: Path, frames: np.ndarray) -> np.ndarray:
    # the newest background is the one the last render used (old palettes/textures can linger in build/)
    pngs = sorted(build.glob("bg_*.png"), key=lambda p: p.stat().st_mtime)
    if pngs:
        return np.asarray(Image.open(pngs[-1]).convert("RGB").resize((W, H)), np.int16)
    return np.median(frames[:: max(1, len(frames) // 60)], axis=0).astype(np.int16)


def runs(mask: np.ndarray, min_len: float) -> list[tuple[float, float]]:
    """(start, end) seconds of True stretches lasting at least min_len."""
    out, start = [], None
    for i, m in enumerate(list(mask) + [False]):
        if m and start is None:
            start = i
        elif not m and start is not None:
            if (i - start) / FPS >= min_len:
                out.append((start / FPS, i / FPS))
            start = None
    return out


def word_key(s: str) -> str:
    return re.sub(r"[^\w-]", "", s).lower()


def find_word(phrases: list, section: str, word: str) -> float | None:
    for p in phrases:
        if p["id"] == section:
            for w in p["words"]:
                if word_key(w["text"]) == word_key(word):
                    return w["start"]
    return None


def sheet(video: Path, marks: list[tuple[float, str]], out: Path, cols=4, w=480):
    from contact_sheet import grab

    frames = []
    for t, label in marks:
        f = grab(str(video), t, w)
        d = ImageDraw.Draw(f)
        text = f"{t:6.2f}s  {label}"
        d.rectangle([0, 0, 8 + 6 * len(text), 14], fill="black")
        d.text((3, 1), text, fill="yellow")
        frames.append(f)
    h = frames[0].height
    img = Image.new("RGB", (cols * w, -(-len(frames) // cols) * h), "black")
    for i, f in enumerate(frames):
        img.paste(f, ((i % cols) * w, (i // cols) * h))
    img.save(out)


def run(video_dir: Path, video: Path | None = None) -> int:
    build = video_dir / "build"
    video = video or build / "render" / "silent.mp4"
    script = json.loads((video_dir / "script.json").read_text(encoding="utf-8"))
    narr = json.loads((build / "narration.json").read_text(encoding="utf-8"))
    phrases = narr["phrases"]
    qa = build / "qa"
    qa.mkdir(exist_ok=True)
    for old in qa.glob("sheet_*.png"):
        old.unlink()
    issues: list[str] = []

    log = build / "render" / "count.log"
    if log.exists():
        for m in re.finditer(r"OVERRUN till ([\d.]+) reached at ([\d.]+)", log.read_text(encoding="utf-8", errors="replace")):
            late = float(m[2]) - float(m[1])
            if late > OVERRUN_OK:
                issues.append(f"OVERRUN  {float(m[1]):6.2f}s  cue reached {late:.2f}s late")

    frames = read_frames(video)
    n = len(frames)
    t = np.arange(n) / FPS
    bg = background(build, frames)
    content = np.abs(frames - bg).max(axis=3) > 40                     # pixel differs clearly from the background
    fill = content.mean(axis=(1, 2))
    gray = frames.mean(axis=3)
    motion = np.r_[np.inf, np.abs(np.diff(gray, axis=0)).mean(axis=(1, 2))]
    speaking = np.zeros(n, bool)
    for p in phrases:
        if p["words"]:
            speaking |= (t >= p["words"][0]["start"]) & (t <= p["words"][-1]["end"])
    body = (t > 0.5) & (t < t[-1] - 0.5)

    for a, b in runs((motion < 0.25) & body, STILL_S):
        issues.append(f"STILL    {a:6.2f}s  nothing moves for {b - a:.1f}s")
    for a, b in runs((fill < 0.004) & body, EMPTY_S):
        issues.append(f"EMPTY    {a:6.2f}s  near-empty frame for {b - a:.1f}s")
    for a, b in runs((fill >= 0.004) & (fill < 0.03) & body, SPARSE_S):
        issues.append(f"SPARSE   {a:6.2f}s  small subject in empty space for {b - a:.1f}s (fill {fill[int(a * FPS):int(b * FPS)].mean():.1%})")
    first = slice(0, FPS)
    if motion[1:FPS].mean() < 1.0 or fill[first].mean() < 0.03:
        issues.append(f"HOOK       0.00s  first second is weak (motion {motion[1:FPS].mean():.1f}, fill {fill[first].mean():.1%}): open on motion and a big subject")
    text_logs = sorted((build / "render").glob("text_*.log"))
    if text_logs:
        # Worlds may run past the frame (a corridor, a floor): only text being cut is a defect.
        hits: dict[tuple[str, str], list[float]] = {}
        for lg in text_logs:
            for line in lg.read_text(encoding="utf-8", errors="replace").splitlines():
                kind, ts, *name = line.split(" ")
                hits.setdefault((kind, " ".join(name)), []).append(float(ts))
        found = []  # (kind, start, end, name)
        for (kind, name), ts in hits.items():
            ts.sort()
            start = ts[0]
            for x, y in zip(ts, ts[1:] + [1e9]):
                if y - x > 0.6:
                    a, b = start, x + 0.25
                    if (kind == "CLIP" and b - a >= 0.75) or                             (kind == "BAND" and b - a >= 0.5 and speaking[int(a * FPS):int(b * FPS) + 1].any()):
                        found.append((kind, a, b, name))
                    start = y
        found.sort(key=lambda f: (f[0], f[1]))
        merged = []  # one line per moment: the texts cut together (a ledger's digits) share it
        for kind, a, b, name in found:
            if merged and merged[-1][0] == kind and a - merged[-1][1] < 0.5:
                k, a0, b0, names = merged[-1]
                merged[-1] = (k, a0, max(b0, b), names + ([name] if name not in names else []))
            else:
                merged.append((kind, a, b, [name]))
        for kind, a, b, names in merged:
            shown = ", ".join(f"'{x}'" for x in names[:4]) + (f" +{len(names) - 4} more" if len(names) > 4 else "")
            what = "cut by the frame edge" if kind == "CLIP" else "under the captions"
            issues.append(f"{'CLIP' if kind == 'CLIP' else 'CAPTION':8} {a:6.2f}s  text {shown} {what} for {b - a:.1f}s")
        band = content[:, int(H * (1 - CAPTION_BAND)):, :].mean(axis=(1, 2))
        for a, b in runs((band > 0.25) & speaking, 3.0):
            issues.append(f"CAPTION  {a:6.2f}s  busy caption band for {b - a:.1f}s (are the captions readable?)")
    else:
        m = 3
        border = np.concatenate([content[:, :m, :].reshape(n, -1), content[:, -m:, :].reshape(n, -1),
                                 content[:, :, :m].reshape(n, -1), content[:, :, -m:].reshape(n, -1)], axis=1)
        for a, b in runs((border.mean(axis=1) > 0.01) & body, EDGE_S):
            issues.append(f"EDGE     {a:6.2f}s  content touches the frame border for {b - a:.1f}s (clipped?)")
        band = content[:, int(H * (1 - CAPTION_BAND)):, :].mean(axis=(1, 2))
        for a, b in runs((band > 0.02) & speaking, 1.0):
            issues.append(f"CAPTION  {a:6.2f}s  content in the caption band for {b - a:.1f}s")

    marks: list[tuple[float, str]] = []
    for sec in script["sections"]:
        p = next((p for p in phrases if p["id"] == sec["id"]), None)
        if p and p["words"]:
            marks.append((p["words"][0]["start"] + 0.8, sec["id"]))
        if sec.get("hit"):
            ht = find_word(phrases, sec["id"], sec["hit"])
            if ht is None:
                issues.append(f"HIT      {sec['id']}: hit word '{sec['hit']}' not found")
                continue
            i0, i1 = int((ht - 0.25) * FPS), min(n - 1, int((ht + 0.75) * FPS))
            change = max(np.abs(gray[j] - gray[max(0, i0)]).mean() for j in range(max(0, i0) + 1, i1 + 1))
            if change < 2.0:
                issues.append(f"HIT      {ht:6.2f}s  '{sec['hit']}' lands with little visible change ({change:.1f})")
            marks += [(ht + 0.05, f"HIT {sec['hit']}"), (ht + 0.6, f"HIT {sec['hit']} +0.6")]
    # fill gaps so no stretch longer than ~6 s goes unseen
    times = sorted(m[0] for m in marks) + [t[-1]]
    prev = 0.0
    for x in times:
        k = int((x - prev) // 6)
        marks += [(prev + (x - prev) * (j + 1) / (k + 1), "") for j in range(k)]
        prev = x
    marks.sort()
    for i in range(0, len(marks), 16):
        sheet(video, marks[i:i + 16], qa / f"sheet_{i // 16 + 1:02d}.png")

    report = [f"QA {video_dir.name}: {len(issues)} issue(s), {len(marks)} frames on {-(-len(marks) // 16)} sheet(s) in {qa}"]
    report += ["  " + s for s in sorted(issues, key=lambda s: float(re.search(r"([\d.]+)s", s)[1]) if re.search(r"([\d.]+)s", s) else 0)]
    report.append("Look at every sheet: one focal point per frame, no overlaps or ghosts, no text-slide frames.")
    (qa / "report.txt").write_text("\n".join(report) + "\n", encoding="utf-8")
    print("\n".join(report), flush=True)
    return len(issues)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("video_dir")
    ap.add_argument("--video")
    a = ap.parse_args()
    run(Path(a.video_dir).resolve(), Path(a.video).resolve() if a.video else None)


if __name__ == "__main__":
    main()
