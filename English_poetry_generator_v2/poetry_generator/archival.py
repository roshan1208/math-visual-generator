"""Public-domain archival imagery: real poet portraits and original
manuscript/book pages, fetched from Wikimedia (no API key).

- Portraits come from Wikidata's canonical image (property P18) — reliable
  and deterministic per poet.
- Book pages come from a Wikimedia Commons search with a fallback chain
  (poem manuscript -> poet manuscript -> first-edition title page); coverage
  varies by poem, so callers must treat None as a normal outcome.

Everything is cached under assets/archival/ so each poet/poem downloads once.
All items are public domain (the poets died 80+ years ago; PD-Art applies to
reproductions), but we still credit Commons in the social caption.
"""
from __future__ import annotations

import re
from pathlib import Path

CACHE_DIR = Path("assets/archival")
HEADERS = {"User-Agent": "shorts-factory-poetry/1.0 (personal educational project)"}
MIN_WIDTH = 600


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:60] or "item"


def _session():
    try:
        import truststore

        truststore.inject_into_ssl()
    except ImportError:
        pass
    import requests

    return requests


def fetch_poet_portrait(poet: str) -> Path | None:
    """The poet's canonical portrait via Wikidata P18. None if unavailable."""
    cache = CACHE_DIR / f"portrait_{_slug(poet)}.jpg"
    if cache.exists():
        return cache
    requests = _session()
    try:
        r = requests.get("https://www.wikidata.org/w/api.php", params={
            "action": "wbsearchentities", "search": poet, "language": "en",
            "format": "json", "type": "item", "limit": 1,
        }, headers=HEADERS, timeout=30)
        results = r.json().get("search", [])
        if not results:
            return None
        qid = results[0]["id"]
        r = requests.get("https://www.wikidata.org/w/api.php", params={
            "action": "wbgetclaims", "entity": qid, "property": "P18", "format": "json",
        }, headers=HEADERS, timeout=30)
        claims = r.json().get("claims", {}).get("P18", [])
        if not claims:
            return None
        filename = claims[0]["mainsnak"]["datavalue"]["value"]
        url = ("https://commons.wikimedia.org/wiki/Special:FilePath/"
               f"{filename.replace(' ', '_')}?width=1600")
        image = requests.get(url, headers=HEADERS, timeout=60)
        image.raise_for_status()
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        cache.write_bytes(image.content)
        return cache
    except Exception as exc:
        print(f"  archival: portrait fetch failed for {poet!r} ({exc})")
        return None


def fetch_book_page(queries: list[str]) -> Path | None:
    """First good manuscript/book-page hit across the fallback queries."""
    cache = CACHE_DIR / f"page_{_slug(queries[0])}.jpg"
    if cache.exists():
        return cache
    requests = _session()
    for query in queries:
        try:
            r = requests.get("https://commons.wikimedia.org/w/api.php", params={
                "action": "query", "generator": "search", "gsrsearch": query,
                "gsrlimit": 5, "gsrnamespace": 6, "prop": "imageinfo",
                "iiprop": "url|size|mime", "iiurlwidth": 1600, "format": "json",
            }, headers=HEADERS, timeout=30)
            pages = (r.json().get("query") or {}).get("pages", {})
            candidates = []
            for page in pages.values():
                info = page.get("imageinfo", [{}])[0]
                if (info.get("mime") in ("image/jpeg", "image/png")
                        and info.get("width", 0) >= MIN_WIDTH):
                    candidates.append((page.get("index", 99), info))
            if not candidates:
                continue
            info = sorted(candidates, key=lambda c: c[0])[0][1]
            image = requests.get(info.get("thumburl") or info["url"],
                                 headers=HEADERS, timeout=60)
            image.raise_for_status()
            CACHE_DIR.mkdir(parents=True, exist_ok=True)
            cache.write_bytes(image.content)
            return cache
        except Exception as exc:
            print(f"  archival: page search failed for {query!r} ({exc})")
    return None
