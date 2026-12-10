"""One haiku vision call per contact sheet: describe every candidate (stored in the library for reuse) and pick the best.

Previews are tiny (thumbnails from the source API, or a frame grabbed from a library file), so judging 8 options
costs one call and almost no bandwidth; only the winner is downloaded at full size.
"""
from __future__ import annotations

import io
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from reel_generator import broll
from reel_generator import library as L
from reel_generator import procedural as P

TW, TH = 480, 270

PICK_ASK = """The image {path} is a contact sheet of {n} numbered candidate shots (numbers in the yellow boxes, left-to-right, top-to-bottom).
A documentary narrator is saying: {text!r}
Search used: {query!r}
For EACH candidate report: desc (<=18 words, literally what is visible), tags (5-8 lowercase keywords), faces (true if a person's face
is clearly visible and prominent), text (true if readable text/logos/watermarks dominate), quality (1-10: sharp, well lit, professional,
cinematic), fit (0-10: how literally it SHOWS what the narrator is saying; generic mood filler like sky/bokeh/abstract light scores <=3
unless the narration is about it).
Hard rules for fit: an identifiable real person who is NOT the person the narration names -> fit<=2; a different spacecraft,
mission, place or event than the one narrated (e.g. another probe, another rocket, another city) -> fit<=2; readable on-screen text
that contradicts the narration -> fit<=2; CGI/fiction spacecraft for a real mission -> fit<=3.
Then pick the best candidate number for this moment (needs fit>=6 and quality>=6), or 0 if none qualifies.
Reply with ONLY JSON: {{"items": [{{"n": 1, "desc": "...", "tags": ["..."], "faces": false, "text": false, "quality": 7, "fit": 8}}], "pick": 1}}"""

DESCRIBE_ASK = """The image {path} is a contact sheet of {n} numbered stock shots (numbers in the yellow boxes, left-to-right, top-to-bottom).
For EACH report: desc (<=18 words, literally what is visible), tags (5-8 lowercase keywords: subject, setting, action, mood, colour),
faces (true if a face is clearly visible and prominent), text (true if readable text/logos dominate), quality (1-10: sharp, well lit,
professional, cinematic). Reply with ONLY JSON: {{"items": [{{"n": 1, "desc": "...", "tags": ["..."], "faces": false, "text": false, "quality": 7}}]}}"""


def _claude(prompt: str, add_dir: Path, timeout: int = 300) -> str:
    from reel_generator import longform
    return longform.run_claude(prompt, "vision", ("Read",), add_dir=add_dir, timeout=timeout, retries=2)


def _json(s: str):
    m = re.search(r"\{.*\}", s, re.S)
    return json.loads(m.group(0)) if m else None


def thumb(c: dict) -> Image.Image | None:
    """Small preview of a candidate: remote thumbnail, else a frame/scale of the local file."""
    try:
        path = c.get("path")
        if path and Path(path).exists():
            if c.get("kind") == "video":
                dur = float(c.get("duration") or 0) or 6.0
                r = subprocess.run([broll._ffmpeg(), "-loglevel", "error", "-ss", f"{dur * 0.4:.2f}", "-i", path, "-frames:v", "1",
                                    "-vf", f"scale={TW}:{TH}:force_original_aspect_ratio=increase,crop={TW}:{TH}", "-f", "image2pipe",
                                    "-vcodec", "png", "-"], capture_output=True, timeout=60)
                return Image.open(io.BytesIO(r.stdout)).convert("RGB")
            im = Image.open(path).convert("RGB")
        elif c.get("preview"):
            rr = broll._http().get(c["preview"], timeout=30, headers={"User-Agent": "shorts-factory-research/1.0"})
            rr.raise_for_status()
            im = Image.open(io.BytesIO(rr.content)).convert("RGB")
        else:
            return None
        r = max(TW / im.width, TH / im.height)
        im = im.resize((max(TW, int(im.width * r)), max(TH, int(im.height * r))))
        return im.crop(((im.width - TW) // 2, (im.height - TH) // 2, (im.width - TW) // 2 + TW, (im.height - TH) // 2 + TH))
    except Exception:
        return None


def sheet(cands: list[dict], out: Path) -> list[dict]:
    """Contact sheet (4 per row). Returns the candidates that actually got a tile, in tile order."""
    tiles = []
    for c in cands:
        t = thumb(c)
        if t is not None:
            tiles.append((c, t))
    if not tiles:
        return []
    cols = min(4, len(tiles))
    rows = (len(tiles) + cols - 1) // cols
    img = Image.new("RGB", (cols * TW, rows * TH), (0, 0, 0))
    d = ImageDraw.Draw(img)
    for i, (_, t) in enumerate(tiles):
        x, y = (i % cols) * TW, (i // cols) * TH
        img.paste(t, (x, y))
        d.rectangle((x, y, x + 58, y + 50), fill=(255, 214, 0))
        d.text((x + 12, y + 2), str(i + 1), font=P.font(42, "bold"), fill=(0, 0, 0))
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, quality=86)
    return [c for c, _ in tiles]


def _store(c: dict, it: dict):
    if L.get(c["id"]):
        L.update_vision(c["id"], it.get("desc"), it.get("tags"), it.get("faces"), it.get("text"), it.get("quality"))


def pick(cands: list[dict], text: str, query: str, work: Path, tag: str, log=print) -> tuple[dict | None, list[dict]]:
    """Returns (chosen candidate or None, annotated candidates). Candidate dicts gain desc/quality/fit/faces/text."""
    if not cands:
        return None, []
    vdir = work / "vet"
    jpg = vdir / f"{tag}.jpg"
    shown = sheet(cands[:8], jpg)
    if not shown:
        return None, []
    js = {}
    for attempt in (1, 2):                        # a failed vote must not silently approve an unchecked picture
        try:
            titles = "\n".join(f"{k}: {(c.get('title') or '')[:140]}" for k, c in enumerate(shown, 1) if c.get("title"))
            ask = PICK_ASK.format(path=jpg, n=len(shown), text=text, query=query)
            if titles:                                # pixels can't tell Cassini from Voyager; the archive caption can
                ask += "\nArchive captions of the candidates (trust these for WHICH mission/person/place it is):\n" + titles
            js = _json(_claude(ask, vdir)) or {}
            if js:
                break
        except Exception as exc:
            log(f"    vision failed {tag} (attempt {attempt}): {str(exc)[:60]}")
    items = {int(i.get("n", 0)): i for i in js.get("items", []) if isinstance(i, dict)}
    for k, c in enumerate(shown, 1):
        it = items.get(k, {})
        c.update({x: it.get(x) for x in ("desc", "faces", "text", "quality", "fit")})
        _store(c, it)
    if not js:                                   # vision unavailable twice: no unchecked picture; the shot becomes a designed card
        return None, shown

    def score(c):
        s = (c.get("fit") or 0) * 0.62 + (c.get("quality") or 0) * 0.38
        if c.get("faces") and c["source"] == "pexels":
            s -= 2.5                             # anonymous stock actors break the documentary feel
        if c.get("text"):
            s -= 2.0
        return s

    ok = [c for c in shown if (c.get("fit") or 0) >= 6 and (c.get("quality") or 0) >= 6]
    p = int(js.get("pick") or 0)
    chosen = shown[p - 1] if 1 <= p <= len(shown) and shown[p - 1] in ok else (max(ok, key=score) if ok else None)
    return chosen, shown


def describe_batch(assets: list[dict], work: Path, tag: str) -> int:
    """Backfill descriptions for library assets (no narration context)."""
    jpg = work / f"{tag}.jpg"
    shown = sheet(assets[:8], jpg)
    if not shown:
        return 0
    js = _json(_claude(DESCRIBE_ASK.format(path=jpg, n=len(shown)), work)) or {}
    items = {int(i.get("n", 0)): i for i in js.get("items", []) if isinstance(i, dict)}
    for k, c in enumerate(shown, 1):
        if k in items:
            _store(c, items[k])
    return len(items)


def backfill(limit: int = 1000, workers: int = 3, log=print) -> int:
    """Describe every library asset that has no description yet (run in the background)."""
    from concurrent.futures import ThreadPoolExecutor

    with L._LOCK:
        rows = [dict(r) for r in L.db().execute("SELECT * FROM assets WHERE desc IS NULL OR desc = '' LIMIT ?", (limit,))]
    work = Path(tempfile.gettempdir()) / "lib_describe"
    work.mkdir(parents=True, exist_ok=True)
    batches = [rows[i:i + 8] for i in range(0, len(rows), 8)]

    def run(ib):
        i, b = ib
        try:
            return describe_batch(b, work, f"d{i}")
        except Exception as exc:
            log(f"  batch {i} failed: {str(exc)[:60]}")
            return 0

    done = 0
    with ThreadPoolExecutor(max_workers=workers) as ex:
        for k, n in enumerate(ex.map(run, enumerate(batches))):
            done += n
            if k % 10 == 0:
                log(f"  described {done}/{len(rows)}")
    return done


def luma(c: dict) -> float:
    t = thumb(c)
    return float(np.asarray(t.convert("L"), np.float32).mean()) if t is not None else 255.0


START_ASK = """The image {path} shows {n} numbered frames sampled from ONE video (left-to-right, top-to-bottom). The narrator is saying:
{text!r}. Which frame is the best moment to start the shot: it must show real footage (NOT a title slate, caption card, countdown,
black/blank frame or logo) and fit the narration as well as possible? Reply with ONLY the number."""


def best_start(path: str, duration: float, text: str, work: Path, tag: str, need: float) -> float | None:
    """For long clips (NASA b-roll reels mix many shots + slates): pick the start point from 8 sampled frames."""
    if duration <= need + 2:
        return None
    hi = max(0.0, duration - need - 0.5)
    pos = [hi * k / 7 for k in range(8)]
    frames = []
    for t in pos:
        r = subprocess.run([broll._ffmpeg(), "-loglevel", "error", "-ss", f"{t + 0.3:.2f}", "-i", path, "-frames:v", "1", "-vf",
                            f"scale={TW}:{TH}:force_original_aspect_ratio=increase,crop={TW}:{TH}", "-f", "image2pipe", "-vcodec", "png", "-"],
                           capture_output=True, timeout=60)
        try:
            frames.append(Image.open(io.BytesIO(r.stdout)).convert("RGB"))
        except Exception:
            frames.append(Image.new("RGB", (TW, TH)))
    img = Image.new("RGB", (4 * TW, 2 * TH))
    d = ImageDraw.Draw(img)
    for i, fr in enumerate(frames):
        x, y = (i % 4) * TW, (i // 4) * TH
        img.paste(fr, (x, y))
        d.rectangle((x, y, x + 58, y + 50), fill=(255, 214, 0))
        d.text((x + 12, y + 2), str(i + 1), font=P.font(42, "bold"), fill=(0, 0, 0))
    jpg = work / "vet" / f"{tag}_start.jpg"
    jpg.parent.mkdir(parents=True, exist_ok=True)
    img.save(jpg, quality=85)
    try:
        out = _claude(START_ASK.format(path=jpg, n=8, text=text), jpg.parent, timeout=200)
        m = re.search(r"[1-8]", out)
        if m:
            return round(pos[int(m.group(0)) - 1] + 0.3, 2)
    except Exception:
        pass
    return None
