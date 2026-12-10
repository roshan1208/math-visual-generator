"""Media sources beyond stock: Pexels (video/photo), NASA Image & Video Library (public domain), Wikimedia Commons
(public domain / CC0 / CC BY only). Every search returns light-weight candidates with a small preview URL, so the
vision pick looks at thumbnails and only the chosen file is downloaded into the library.
"""
from __future__ import annotations

import html
import os
import re
from pathlib import Path

from reel_generator import broll
from reel_generator import library as L

UA = {"User-Agent": "shorts-factory-research/1.0 (educational documentary tool)"}
OK_LICENSES = re.compile(r"^(public domain|pd|cc0|cc[- ]by[- ]?(1\.0|2\.0|2\.5|3\.0|4\.0)?)$", re.I)


def _req():
    return broll._http()


def _strip(s: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", s or "")).strip()


# ------------------------------------------------------------------ pexels
def pexels(query: str, kind: str = "video", n: int = 8) -> list[dict]:
    key = os.environ.get("PEXELS_API_KEY")
    if not key:
        return []
    url = "https://api.pexels.com/videos/search" if kind == "video" else "https://api.pexels.com/v1/search"
    try:
        r = _req().get(url, timeout=30, headers={"Authorization": key},
                       params={"query": query, "orientation": "landscape", "per_page": 20, "size": "large"})
        r.raise_for_status()
        js = r.json()
    except Exception as exc:
        print(f"    pexels {kind} search failed {query!r}: {str(exc)[:80]}")
        return []
    out = []
    if kind == "video":
        for v in js.get("videos", []):
            files = [f for f in v.get("video_files", []) if f.get("file_type") == "video/mp4" and (f.get("width") or 0) > (f.get("height") or 1)
                     and 1280 <= (f.get("width") or 0) <= 2600]
            if not files or v.get("duration", 0) < 4:
                continue
            pick = min(files, key=lambda f: abs(f["width"] - 1920))
            out.append({"id": f"pexels-video:{v['id']}", "kind": "video", "source": "pexels", "download": pick["link"], "preview": v.get("image"),
                        "width": pick["width"], "height": pick["height"], "duration": float(v.get("duration", 0)), "page_url": v.get("url"),
                        "credit": f"Pexels / {(v.get('user') or {}).get('name', '')}".strip(" /"), "license": "Pexels License", "title": "",
                        "ext": "mp4"})
    else:
        for p in js.get("photos", []):
            if p.get("width", 0) < 2000:
                continue
            out.append({"id": f"pexels-photo:{p['id']}", "kind": "photo", "source": "pexels",
                        "download": p["src"]["original"] + "?auto=compress&cs=tinysrgb&w=2560", "preview": p["src"].get("medium"),
                        "width": p["width"], "height": p["height"], "page_url": p.get("url"), "credit": f"Pexels / {p.get('photographer', '')}",
                        "license": "Pexels License", "title": p.get("alt") or "", "ext": "jpg"})
    return out[:n]


# ------------------------------------------------------------------ NASA (public domain; credit the centre)
def nasa(query: str, kind: str = "photo", n: int = 8) -> list[dict]:
    try:
        r = _req().get("https://images-api.nasa.gov/search", timeout=30, headers=UA,
                       params={"q": query, "media_type": "video" if kind == "video" else "image", "page_size": 30})
        r.raise_for_status()
        items = r.json().get("collection", {}).get("items", [])
    except Exception as exc:
        print(f"    nasa search failed {query!r}: {str(exc)[:80]}")
        return []
    out = []
    for it in items:
        d = (it.get("data") or [{}])[0]
        nid = d.get("nasa_id")
        if not nid:
            continue
        prev = next((l.get("href") for l in it.get("links", []) if l.get("rel") == "preview" or "thumb" in (l.get("href") or "")), None)
        center = d.get("center") or "NASA"
        credit = "NASA/JPL-Caltech" if center == "JPL" else f"NASA ({center})" if center != "NASA" else "NASA"
        out.append({"id": f"nasa:{nid}", "kind": "video" if kind == "video" else "photo", "source": "nasa", "manifest": it.get("href"),
                    "preview": prev, "title": f"{d.get('title', '')}. {_strip(d.get('description', ''))[:300]}", "credit": credit,
                    "license": "Public domain (NASA)", "page_url": f"https://images.nasa.gov/details/{nid}",
                    "date": (d.get("date_created") or "")[:10], "keywords": ", ".join(d.get("keywords") or [])[:200],
                    "ext": "mp4" if kind == "video" else "jpg"})
    return out[:n]


def _nasa_file(c: dict) -> str | None:
    try:
        urls = _req().get(c["manifest"], timeout=30, headers=UA).json()
    except Exception:
        return None
    urls = [u.replace("http://", "https://").replace(" ", "%20") for u in urls if isinstance(u, str)]
    if c["kind"] == "video":
        for tag in ("~large.mp4", "~medium.mp4", "~orig.mp4", "~mobile.mp4"):
            hit = next((u for u in urls if u.endswith(tag)), None)
            if not hit:
                continue
            try:                                   # NASA b-roll reels can be gigabytes: skip renditions over ~450 MB
                size = int(_req().head(hit, timeout=30, headers=UA, allow_redirects=True).headers.get("Content-Length") or 0)
            except Exception:
                size = 0
            if size == 0 or size < 450_000_000:
                return hit
        return None
    for tag in ("~orig.jpg", "~large.jpg", "~orig.png", "~medium.jpg"):
        hit = next((u for u in urls if u.lower().endswith(tag)), None)
        if hit:
            return hit
    return None


# ------------------------------------------------------------------ Wikimedia Commons (PD / CC0 / CC BY only)
def wikimedia(query: str, kind: str = "photo", n: int = 8) -> list[dict]:
    if kind == "video":
        return []
    try:
        r = _req().get("https://commons.wikimedia.org/w/api.php", timeout=30, headers=UA, params={
            "action": "query", "format": "json", "generator": "search", "gsrsearch": f"{query} filetype:bitmap", "gsrnamespace": 6,
            "gsrlimit": 30, "prop": "imageinfo", "iiprop": "url|size|extmetadata|mime", "iiurlwidth": 2400})
        r.raise_for_status()
        pages = (r.json().get("query") or {}).get("pages", {})
    except Exception as exc:
        print(f"    wikimedia search failed {query!r}: {str(exc)[:80]}")
        return []
    out = []
    for pg in sorted(pages.values(), key=lambda p: p.get("index", 99)):
        ii = (pg.get("imageinfo") or [{}])[0]
        meta = ii.get("extmetadata") or {}
        lic = _strip((meta.get("LicenseShortName") or {}).get("value", ""))
        if not OK_LICENSES.match(lic.strip()) or ii.get("mime") not in ("image/jpeg", "image/png") or (ii.get("width") or 0) < 1600:
            continue
        artist = _strip((meta.get("Artist") or {}).get("value", ""))[:80] or "Wikimedia Commons"
        thumb = ii.get("thumburl") or ii.get("url")
        out.append({"id": f"wikimedia:{pg['pageid']}", "kind": "photo", "source": "wikimedia", "download": thumb,
                    "preview": re.sub(r"/\d+px-", "/480px-", thumb), "width": ii.get("thumbwidth") or ii.get("width"),
                    "height": ii.get("thumbheight") or ii.get("height"), "page_url": ii.get("descriptionurl"),
                    "title": f"{pg.get('title', '').replace('File:', '')}. {_strip((meta.get('ImageDescription') or {}).get('value', ''))[:250]}",
                    "credit": f"{artist} / {lic}" if not lic.lower().startswith(("public", "pd", "cc0")) else f"{artist} (public domain)",
                    "license": lic, "ext": "png" if ii.get("mime") == "image/png" else "jpg"})
    return out[:n]


SEARCH = {"pexels": pexels, "nasa": nasa, "wikimedia": wikimedia}


def search(source: str, query: str, kind: str, n: int = 8) -> list[dict]:
    return SEARCH[source](query, kind, n) if source in SEARCH else []


def download(c: dict, query: str = "") -> dict | None:
    """Fetch a chosen candidate into the library (idempotent) and return its library row."""
    have = L.get(c["id"])
    if have and Path(have["path"] or "").exists():
        L.add({**{k: v for k, v in c.items() if k in ("title", "credit", "license", "page_url")}, "id": c["id"], "kind": have["kind"],
               "source": have["source"], "path": have["path"]}, query)
        return L.get(c["id"])
    url = c.get("download") or (_nasa_file(c) if c["source"] == "nasa" else None)
    if not url:
        return None
    safe = re.sub(r"[^A-Za-z0-9_.-]", "_", c["id"].split(":", 1)[1])[:90]
    dst = L.media_dir(c["source"]) / f"{safe}.{c.get('ext', 'bin')}"
    try:
        if not dst.exists() or dst.stat().st_size < 20_000:
            with _req().get(url, stream=True, timeout=120, headers=UA) as rr:
                rr.raise_for_status()
                tmp = dst.with_suffix(".part")
                with open(tmp, "wb") as fh:
                    for ch in rr.iter_content(1 << 20):
                        fh.write(ch)
                tmp.replace(dst)
    except Exception as exc:
        print(f"    download failed {c['id']}: {str(exc)[:80]}")
        return None
    row = {k: c.get(k) for k in ("id", "kind", "source", "page_url", "license", "credit", "width", "height", "duration", "title")}
    row["path"] = str(dst)
    row["url"] = url
    if c.get("keywords"):
        row["tags"] = c["keywords"]
    return L.add(row, query)
