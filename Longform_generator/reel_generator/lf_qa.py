"""QA for a studio render: per-scene contact sheets + pacing/variety/authenticity numbers.

  python -m reel_generator.lf_qa output/<run>            (uses final.mp4 + timeline.json + work/media2.json)
"""
from __future__ import annotations

import json
import statistics
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

from reel_generator import broll
from reel_generator import procedural as P


def report(run: Path) -> dict:
    tl = json.loads((run / "timeline.json").read_text(encoding="utf-8"))
    media = json.loads((run / "work" / "media2.json").read_text(encoding="utf-8")) if (run / "work" / "media2.json").exists() else {}
    fps = tl["fps"]
    sc = tl["scenes"]
    durs = [s["dur"] / fps for s in sc]
    kinds = [s["type"] + ":" + str(s["props"].get("style") or s["props"].get("frame") or s["props"].get("kind") or "") for s in sc]
    runs, best, cur = [], 1, 1
    for a, b in zip(kinds, kinds[1:]):
        cur = cur + 1 if a == b else 1
        best = max(best, cur)
    mix: dict = {}
    for k in kinds:
        mix[k] = mix.get(k, 0) + 1
    real = sum(d for s, d in zip(sc, durs) if s["type"] in ("media", "montage"))
    src: dict = {}
    for v in media.values():
        if v:
            src[v["source"]] = src.get(v["source"], 0) + 1
    trans: dict = {}
    for s in sc:
        trans[s.get("transition", "cut")] = trans.get(s.get("transition", "cut"), 0) + 1
    total = tl["durationInFrames"] / fps
    return {"minutes": round(total / 60, 2), "scenes": len(sc), "avg_shot_s": round(statistics.mean(durs), 2),
            "median_shot_s": round(statistics.median(durs), 2), "longest_shot_s": round(max(durs), 2),
            "shots_over_6s": sum(1 for d in durs if d > 6), "max_same_look_in_a_row": best, "distinct_looks": len(mix),
            "real_media_time_pct": round(100 * real / total, 1), "media_by_source": src, "transitions": trans,
            "mix": dict(sorted(mix.items(), key=lambda kv: -kv[1]))}


def sheets(run: Path, out_dir: Path, per: int = 30, cols: int = 5, video: str = "final.mp4") -> list[Path]:
    tl = json.loads((run / "timeline.json").read_text(encoding="utf-8"))
    fps = tl["fps"]
    out_dir.mkdir(parents=True, exist_ok=True)
    tiles = []
    for i, s in enumerate(tl["scenes"]):
        t = (s["from"] + s["dur"] * 0.72) / fps
        p = out_dir / f"qa_{i:04d}.jpg"
        if not p.exists():
            subprocess.run([broll._ffmpeg(), "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", str(run / video), "-frames:v", "1", "-vf", "scale=384:216",
                            str(p)], check=False)
        if p.exists():
            tiles.append((i, s, p))
    paths = []
    for k in range(0, len(tiles), per):
        chunk = tiles[k:k + per]
        rows = (len(chunk) + cols - 1) // cols
        img = Image.new("RGB", (cols * 384, rows * 216))
        d = ImageDraw.Draw(img)
        for j, (i, s, p) in enumerate(chunk):
            x, y = (j % cols) * 384, (j // cols) * 216
            img.paste(Image.open(p), (x, y))
            lab = f"{i} {s['type']}:{s['props'].get('style') or s['props'].get('frame') or ''} {s['from'] / fps:.0f}s"
            d.rectangle((x, y, x + 8 + 7 * len(lab), y + 18), fill=(0, 0, 0))
            d.text((x + 4, y + 3), lab, font=P.font(13, "body"), fill=(255, 230, 0))
        out = out_dir / f"sheet_{k // per:02d}.jpg"
        img.save(out, quality=88)
        paths.append(out)
    return paths


def chunk_sheet(run: Path, chunks: list[int], out_dir: Path, chunk: int = 2700, cols: int = 4) -> Path:
    """Contact sheet for rendered chunk files (review a render while the rest is still rendering)."""
    tl = json.loads((run / "timeline.json").read_text(encoding="utf-8"))
    out_dir.mkdir(parents=True, exist_ok=True)
    tiles = []
    for c in chunks:
        parts = [p for p in sorted((run / "work" / "chunks").glob(f"c{c:03d}_*.mp4")) if ".part" not in p.name]
        if not parts:
            continue
        a, b = c * chunk, c * chunk + chunk - 1
        for i, s in enumerate(tl["scenes"]):
            mid = s["from"] + int(s["dur"] * 0.72)
            if not a <= mid <= b:
                continue
            p = out_dir / f"c{i:04d}.jpg"
            subprocess.run([broll._ffmpeg(), "-v", "error", "-y", "-ss", f"{(mid - a) / tl['fps']:.3f}", "-i", str(parts[-1]), "-frames:v", "1",
                            "-vf", "scale=480:270", str(p)], check=False)
            if p.exists():
                tiles.append((i, s, p))
    rows = max(1, (len(tiles) + cols - 1) // cols)
    img = Image.new("RGB", (cols * 480, rows * 270))
    d = ImageDraw.Draw(img)
    for j, (i, s, p) in enumerate(tiles):
        x, y = (j % cols) * 480, (j // cols) * 270
        img.paste(Image.open(p), (x, y))
        lab = f"{i} {s['type']}:{s['props'].get('style') or s['props'].get('frame') or ''} {s['from'] / tl['fps']:.0f}s"
        d.rectangle((x, y, x + 10 + 8 * len(lab), y + 20), fill=(0, 0, 0))
        d.text((x + 4, y + 3), lab, font=P.font(15, "body"), fill=(255, 230, 0))
    out = out_dir / f"chunks_{'_'.join(map(str, chunks))}.jpg"
    img.save(out, quality=86)
    return out


if __name__ == "__main__":
    run = Path(sys.argv[1])
    print(json.dumps(report(run), indent=1))
    for p in sheets(run, run / "qa", video=sys.argv[2] if len(sys.argv) > 2 else "final.mp4"):
        print(p)
