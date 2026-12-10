"""Persistent, cross-video media library (shorts-factory/library/).

Every clip/photo the pipeline ever downloads is stored once, with what we learned about it:
source metadata (title, credit, licence), a vision description + tags, flags (faces / on-screen text),
a 1-10 quality score and its usage history. Later videos search here first, so repeated topics skip
downloads and vision calls, proven high-quality shots get reused, and recently used shots are avoided.

Files live in library/media/<source>/...; the index is library/library.db (SQLite + FTS5).
"""
from __future__ import annotations

import json
import os
import re
import shutil
import sqlite3
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "library"
_LOCK = threading.RLock()

SCHEMA = """
CREATE TABLE IF NOT EXISTS assets(
  id TEXT PRIMARY KEY, kind TEXT, source TEXT, path TEXT, url TEXT, page_url TEXT, license TEXT, credit TEXT,
  width INT, height INT, duration REAL, luma REAL, title TEXT, desc TEXT, tags TEXT, queries TEXT,
  faces INT, text INT, quality REAL, added REAL, last_used REAL, uses INT DEFAULT 0, rejected INT DEFAULT 0);
CREATE VIRTUAL TABLE IF NOT EXISTS assets_fts USING fts5(id UNINDEXED, title, desc, tags, queries, tokenize='porter');
CREATE TABLE IF NOT EXISTS usage(asset_id TEXT, video TEXT, at REAL, note TEXT);
CREATE TABLE IF NOT EXISTS searches(source TEXT, kind TEXT, query TEXT, at REAL, ids TEXT, PRIMARY KEY(source, kind, query));
"""


def _conn() -> sqlite3.Connection:
    ROOT.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(str(ROOT / "library.db"), timeout=30, check_same_thread=False)
    c.row_factory = sqlite3.Row
    c.executescript(SCHEMA)
    return c


_DB: sqlite3.Connection | None = None


def db() -> sqlite3.Connection:
    global _DB
    with _LOCK:
        if _DB is None:
            _DB = _conn()
        return _DB


def media_dir(source: str) -> Path:
    d = ROOT / "media" / source
    d.mkdir(parents=True, exist_ok=True)
    return d


def _fts_sync(c, aid: str):
    r = c.execute("SELECT title, desc, tags, queries FROM assets WHERE id=?", (aid,)).fetchone()
    c.execute("DELETE FROM assets_fts WHERE id=?", (aid,))
    if r:
        c.execute("INSERT INTO assets_fts(id, title, desc, tags, queries) VALUES (?,?,?,?,?)",
                  (aid, r["title"] or "", r["desc"] or "", r["tags"] or "", r["queries"] or ""))


def get(aid: str) -> dict | None:
    with _LOCK:
        r = db().execute("SELECT * FROM assets WHERE id=?", (aid,)).fetchone()
    return dict(r) if r else None


def add(asset: dict, query: str = "") -> dict:
    """Insert or merge an asset. `asset` needs id, kind, source, path; everything else optional."""
    with _LOCK:
        c = db()
        old = c.execute("SELECT * FROM assets WHERE id=?", (asset["id"],)).fetchone()
        if old:
            q = set(filter(None, (old["queries"] or "").split("|"))) | ({query} if query else set())
            sets = {k: v for k, v in asset.items() if v not in (None, "") and k in old.keys() and not old[k]}
            sets["queries"] = "|".join(sorted(q))
            if not Path(old["path"] or "").exists() and asset.get("path"):
                sets["path"] = asset["path"]
            c.execute(f"UPDATE assets SET {', '.join(f'{k}=?' for k in sets)} WHERE id=?", (*sets.values(), asset["id"]))
        else:
            row = {"added": time.time(), "queries": query, **asset}
            cols = [k for k in row if k in {"id", "kind", "source", "path", "url", "page_url", "license", "credit", "width", "height",
                                            "duration", "luma", "title", "desc", "tags", "queries", "faces", "text", "quality", "added"}]
            c.execute(f"INSERT INTO assets({','.join(cols)}) VALUES ({','.join('?' * len(cols))})", [row[k] for k in cols])
        _fts_sync(c, asset["id"])
        c.commit()
    return get(asset["id"])


def update_vision(aid: str, desc: str = None, tags=None, faces=None, text=None, quality=None, rejected=None):
    with _LOCK:
        c = db()
        sets = {}
        if desc:
            sets["desc"] = desc[:400]
        if tags:
            sets["tags"] = ", ".join(tags) if isinstance(tags, (list, tuple)) else str(tags)
        for k, v in (("faces", faces), ("text", text), ("quality", quality), ("rejected", rejected)):
            if v is not None:
                sets[k] = int(v) if k in ("faces", "text", "rejected") else float(v)
        if not sets:
            return
        c.execute(f"UPDATE assets SET {', '.join(f'{k}=?' for k in sets)} WHERE id=?", (*sets.values(), aid))
        _fts_sync(c, aid)
        c.commit()


def mark_used(aid: str, video: str, note: str = ""):
    with _LOCK:
        c = db()
        c.execute("INSERT INTO usage VALUES (?,?,?,?)", (aid, video, time.time(), note[:200]))
        c.execute("UPDATE assets SET uses=uses+1, last_used=? WHERE id=?", (time.time(), aid))
        c.commit()


def used_in(video: str) -> set:
    with _LOCK:
        return {r[0] for r in db().execute("SELECT asset_id FROM usage WHERE video=?", (video,))}


def _fts_query(text: str) -> str:
    words = [w for w in re.findall(r"[a-z0-9]+", text.lower()) if len(w) > 2 and w not in STOP]
    return " OR ".join(f'"{w}"' for w in words[:12])


STOP = {"the", "and", "with", "for", "from", "that", "this", "into", "over", "under", "shot", "footage", "photo", "video", "stock",
        "close", "closeup", "view", "background", "image", "cinematic"}


def search(text: str, kind: str | None = None, k: int = 12, exclude: set | None = None, video: str | None = None,
           min_quality: float = 0.0, fresh_days: float = 21.0) -> list[dict]:
    """Best library matches for `text`. Penalises assets used in the last `fresh_days` (viewers notice repeats)."""
    q = _fts_query(text)
    if not q:
        return []
    exclude = set(exclude or ())
    if video:
        exclude |= used_in(video)
    with _LOCK:
        rows = db().execute(
            "SELECT a.*, bm25(assets_fts, 0, 1.0, 1.4, 1.2, 0.8) AS score FROM assets_fts JOIN assets a ON a.id = assets_fts.id "
            "WHERE assets_fts MATCH ? AND a.rejected = 0 ORDER BY score LIMIT 80", (q,)).fetchall()
    now = time.time()
    out = []
    for r in rows:
        d = dict(r)
        if d["id"] in exclude or (kind and d["kind"] != kind) or not Path(d["path"] or "").exists():
            continue
        if d["quality"] is not None and d["quality"] < min_quality:
            continue
        if d["faces"] == 1 and d["source"] == "pexels" and d["kind"] == "video":
            continue
        rank = -d["score"] * (0.6 + 0.08 * (d["quality"] or 6))
        if d["last_used"] and now - d["last_used"] < fresh_days * 86400:
            rank *= 0.45
        d["rank"] = rank
        out.append(d)
    out.sort(key=lambda x: -x["rank"])
    return out[:k]


def cached_search(source: str, kind: str, query: str, max_age_days: float = 60) -> list[str] | None:
    with _LOCK:
        r = db().execute("SELECT ids, at FROM searches WHERE source=? AND kind=? AND query=?", (source, kind, query.lower())).fetchone()
    if r and time.time() - r["at"] < max_age_days * 86400:
        return json.loads(r["ids"])
    return None


def save_search(source: str, kind: str, query: str, ids: list[str]):
    with _LOCK:
        c = db()
        c.execute("INSERT OR REPLACE INTO searches VALUES (?,?,?,?,?)", (source, kind, query.lower(), time.time(), json.dumps(ids)))
        c.commit()


def link_into(path: str | Path, dst: Path) -> Path:
    """Hard-link (fallback copy) a library file into a render's public dir: no duplicate gigabytes."""
    dst.parent.mkdir(parents=True, exist_ok=True)
    if not dst.exists():
        try:
            os.link(str(path), str(dst))
        except OSError:
            shutil.copy2(str(path), str(dst))
    return dst


def ingest_pexels_cache(folder: Path) -> int:
    """Adopt files downloaded by earlier runs (L<id>.mp4 / P<id>.jpg) into the library."""
    n = 0
    for p in Path(folder).glob("*"):
        m = re.match(r"^(L|P)(\d+)\.(mp4|jpg)$", p.name)
        if not m or p.stat().st_size < 30_000:
            continue
        kind = "video" if m.group(1) == "L" else "photo"
        aid = f"pexels-{kind}:{m.group(2)}"
        if get(aid):
            continue
        dst = media_dir("pexels") / p.name
        link_into(p, dst)
        add({"id": aid, "kind": kind, "source": "pexels", "path": str(dst), "license": "Pexels License", "credit": "Pexels",
             "page_url": f"https://www.pexels.com/{'video' if kind == 'video' else 'photo'}/{m.group(2)}/"})
        n += 1
    return n


def stats() -> dict:
    with _LOCK:
        c = db()
        return {"assets": c.execute("SELECT COUNT(*) FROM assets").fetchone()[0],
                "described": c.execute("SELECT COUNT(*) FROM assets WHERE desc IS NOT NULL AND desc != ''").fetchone()[0],
                "by_source": {r[0]: r[1] for r in c.execute("SELECT source, COUNT(*) FROM assets GROUP BY source")},
                "uses": c.execute("SELECT COUNT(*) FROM usage").fetchone()[0]}
