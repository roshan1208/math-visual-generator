"""16:9 YouTube thumbnails (1280x720) for a long-form script: real stock photo + big high-contrast text.

Two variants (A/B) so the channel can test click-through. Photo choice is one vision vote over a contact sheet.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from reel_generator import broll, longform
from reel_generator import lf_render as R
from reel_generator import procedural as P

TW, TH = 1280, 720

IDEA_ASK = """You design YouTube thumbnails. Video title: {title!r}. Promise: {promise}
Thumbnail concept already drafted: {concept}
Reply with ONLY JSON: {{"photo_queries": ["3 literal 2-5 word image searches (NASA / Wikimedia / stock) for the single most striking REAL image of this story: the actual object, place or famous photo; one clear subject, no text"],
"text_a": "<=3 words ALL CAPS, the number/shock hook (e.g. 100 BPM)", "text_b": "<=4 words ALL CAPS, a curiosity question or claim",
"badge": "<=2 words ALL CAPS small label or empty string"}}
Never promise something the video does not deliver (no misleading clickbait); every word must be literally true of the video.
Never use a real, identifiable person's face."""

PICK = """Image {path} is a contact sheet of {n} candidate thumbnail backgrounds (numbered 1..{n}, left to right).
Pick the one with the strongest emotion/contrast and a calm area on the left third where big text can sit; no readable text/logos,
and NO identifiable real person (a real face on a thumbnail implies they endorse the video).
Reply with ONLY the number, or NONE."""


def _pick(cands, work: Path) -> dict | None:
    """One vision vote over previews (no full downloads); the winner is fetched into the library."""
    from reel_generator import sources as S
    from reel_generator import vision as V

    if not cands:
        return None
    jpg = work / "thumb_sheet.jpg"
    shown = V.sheet(cands[:8], jpg)
    if not shown:
        return None
    pick = 1
    try:
        exe = shutil.which("claude") or shutil.which("claude.cmd")
        r = subprocess.run([exe, "-p", PICK.format(path=jpg, n=len(shown)), "--model", "haiku", "--allowedTools", "Read",
                            "--add-dir", str(work)], capture_output=True, timeout=240)
        m = re.search(r"[1-9]", r.stdout.decode("utf-8", "replace"))
        if m and int(m.group(0)) <= len(shown):
            pick = int(m.group(0))
    except Exception:
        pass
    order = [shown[pick - 1]] + [c for c in shown if c is not shown[pick - 1]]
    for c in order:
        row = S.download(c, "thumbnail")
        if row:
            return {"path": row["path"], "id": row["id"], "_rest": [x for x in order if x is not c]}
    return None


def _fit_text(d, text, maxw, maxh, kind="bold"):
    for size in range(190, 60, -6):
        f = P.font(size, kind)
        words, lines, cur = text.split(), [], ""
        for w in words:
            t = (cur + " " + w).strip()
            if d.textlength(t, font=f) <= maxw or not cur:
                cur = t
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
        if len(lines) * size * 1.0 <= maxh and all(d.textlength(x, font=f) <= maxw for x in lines):
            return f, lines, size
    return P.font(60, kind), [text], 60


def compose(photo: str, text: str, badge: str, palette: dict, out: Path):
    acc = P._hex(palette["primary"])
    im = Image.open(photo).convert("RGB")
    r = max(TW / im.width, TH / im.height)
    im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    im = im.crop(((im.width - TW) // 2, (im.height - TH) // 2, (im.width - TW) // 2 + TW, (im.height - TH) // 2 + TH))
    a = np.asarray(im, np.float32)
    a = np.clip((a - 128) * 1.18 + 128 + 6, 0, 255)                                   # punch contrast
    gray = a.mean(axis=2, keepdims=True)
    a = np.clip(gray + (a - gray) * 1.2, 0, 255)                                      # saturation
    g = np.linspace(1, 0, TW, dtype=np.float32)[None, :, None]
    a = a * (1 - 0.72 * g ** 1.3)                                                      # dark ramp on the text side
    im = Image.fromarray(a.astype(np.uint8))
    d = ImageDraw.Draw(im)
    f, lines, size = _fit_text(d, text.upper(), 700, 440)
    y = TH / 2 - len(lines) * size * 0.5 + size * 0.08
    for i, ln in enumerate(lines):
        col = acc if i == len(lines) - 1 else (255, 255, 255)
        for ox, oy in [(-5, -5), (5, -5), (-5, 5), (5, 5), (0, 8), (0, -6), (7, 0), (-7, 0)]:
            d.text((70 + ox, y + i * size + oy), ln, font=f, fill=(0, 0, 0), anchor="lt")
        d.text((70, y + i * size), ln, font=f, fill=col, anchor="lt")
    if badge:
        bf = P.font(40, "bold")
        w = d.textlength(badge.upper(), font=bf)
        d.rounded_rectangle((60, 54, 60 + w + 52, 54 + 70), 35, fill=acc)
        d.text((86, 89), badge.upper(), font=bf, fill=(14, 16, 28), anchor="lm")
    im.save(out, quality=92)


def make_thumbnails(script: dict, palette: dict, run_dir: Path, log=print) -> list[str]:
    work = run_dir / "work"
    thumbs = [run_dir / "thumbnail_A.jpg", run_dir / "thumbnail_B.jpg"]
    if all(t.exists() for t in thumbs):
        return [str(t) for t in thumbs]
    th = script.get("thumbnail") or {}
    try:
        idea = longform._ask_json(IDEA_ASK.format(title=script["title"], promise=script.get("promise", ""), concept=th.get("concept", "")), tier="structure")
    except Exception as exc:
        log(f"  thumbnail brief failed: {str(exc)[:80]}")
        idea = {}
    from reel_generator import sources as S

    queries = idea.get("photo_queries") or [th.get("concept", script["title"])[:40]]
    cands, seen = [], set()
    for q in queries[:3]:
        for src in ("nasa", "wikimedia", "pexels"):
            for c in S.search(src, q, "photo", 3):
                if c["id"] not in seen:
                    seen.add(c["id"])
                    cands.append(c)
    cands = cands[:8]
    best = _pick(cands, work)
    if not best:
        log("  no thumbnail photo found")
        return []
    ta = (idea.get("text_a") or th.get("text") or script["title"][:20])
    tb = (idea.get("text_b") or th.get("text") or ta)
    badge = ""                                  # badges tend to overclaim; keep thumbnails honest
    compose(best["path"], ta, badge, palette, thumbs[0])
    alt_path = best["path"]
    for c in best.get("_rest", [])[:3]:
        row = S.download(c, "thumbnail")
        if row:
            alt_path = row["path"]
            break
    compose(alt_path, tb, "", palette, thumbs[1])
    (run_dir / "thumbnail.json").write_text(json.dumps({"A": ta, "B": tb, "badge": badge, "queries": queries}, indent=1), encoding="utf-8")
    log(f"  thumbnails: {thumbs[0].name} / {thumbs[1].name}")
    return [str(t) for t in thumbs]
