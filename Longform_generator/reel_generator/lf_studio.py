"""Long-form engine v2: script.json -> premium 16:9 video through the Remotion studio (Longform_generator/studio).

  voice + word timing -> Director v2 (treatment, shots, variety) -> media from the library / NASA / Wikimedia / Pexels
  (one vision vote per shot) -> timeline.json (scenes cut on spoken words, title sting, chapter cards, motif HUD, end screen)
  -> procedural SFX + music only where it helps -> Remotion render -> final.mp4 + captions.srt + youtube.json + thumbnails.

Everything expensive is cached under <run>/work, so re-running after a tweak only redoes what changed.
"""
from __future__ import annotations

import json
import math
import os
import re
import shutil
import subprocess
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

from reel_generator import broll, lf_director as D, lf_look as LK, lf_render as R, lf_sfx, library as L, longform, sources as S, vision as V

FPS = 30
STUDIO = Path(__file__).resolve().parents[1] / "studio"
NODE = Path(os.environ.get("USERPROFILE", "")) / "tools" / "node-v24.23.0-win-x64"
PAUSE_BEAT, PAUSE_SECTION = 0.22, 0.5
TITLE_GAP, CHAPTER_GAP, END_DUR = 3.4, 2.6, 16.0
_LOCK = threading.Lock()

NEXT_ASK = """A YouTube documentary channel just finished this episode: {title!r} ({topic}).
Propose the NEXT episode that this exact audience would click immediately: related but a different story, factual, evergreen,
monetisation-safe. Reply with ONLY JSON: {{"title": "<= 60 chars", "hook": "<= 110 chars, one curiosity line for the end screen",
"topic": "one-line research brief for the next video"}}"""


# ------------------------------------------------------------------ helpers
def probe_duration(path: str) -> float:
    r = subprocess.run([broll._ffmpeg(), "-i", path], capture_output=True, text=True, errors="replace")
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", r.stderr)
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) if m else 0.0


def _req_key(gi: int, k: int, sub: str = "") -> str:
    return f"{gi}:{k}{(':' + sub) if sub else ''}"


def _media_requests(plan: dict) -> list[tuple[str, dict, int]]:
    """Every media request in the plan as (key, request, beat index)."""
    out = []
    for gi_s, e in plan["beats"].items():
        gi = int(gi_s)
        for k, s in enumerate(e["shots"]):
            t = s.get("type")
            if t == "media":
                if isinstance(s.get("media"), dict):
                    out.append((_req_key(gi, k), s["media"], gi))
                if s.get("frame") == "split" and isinstance(s.get("media2"), dict):
                    out.append((_req_key(gi, k, "b"), s["media2"], gi))
            elif t == "montage":
                for j, it in enumerate((s.get("items") or [])[:4]):
                    if isinstance(it, dict):
                        out.append((_req_key(gi, k, f"m{j}"), it, gi))
            elif t in ("stat", "kinetic") and isinstance(s.get("media"), dict):
                out.append((_req_key(gi, k), s["media"], gi))
            elif t == "quote" and isinstance(s.get("img"), dict):
                out.append((_req_key(gi, k), s["img"], gi))
            elif t == "timeline":
                for j, ev in enumerate((s.get("events") or [])[:5]):
                    if isinstance(ev, dict) and isinstance(ev.get("img"), dict):
                        out.append((_req_key(gi, k, f"e{j}"), ev["img"], gi))
            elif t == "compare":
                for side in ("left", "right"):
                    sd = s.get(side) or {}
                    if isinstance(sd.get("media"), dict):
                        out.append((_req_key(gi, k, side), sd["media"], gi))
    return out


def resolve_request(req: dict, text: str, work: Path, tag: str, used: set, video: str, log=print) -> dict | None:
    q = (req.get("q") or req.get("query") or "").strip()
    if not q:
        return None
    kind = "video" if req.get("kind") == "video" else "photo"
    src = req.get("source") or "pexels"
    order = {"nasa": ["nasa", "wikimedia", "pexels"], "wikimedia": ["wikimedia", "nasa", "pexels"]}.get(src, ["pexels"])
    for k2 in (kind, "photo" if kind == "video" else "video"):
        cands, seen = [], set()
        authentic = src in ("nasa", "wikimedia")
        for row in L.search(q, kind=k2, k=3, exclude=used, video=video, min_quality=6):
            if row.get("desc") and (not authentic or row["source"] in ("nasa", "wikimedia")):
                cands.append({**row, "preview": None})
                seen.add(row["id"])
        for s in order:
            if len(cands) >= 8 or (authentic and s == "pexels" and cands):
                break
            for c in S.search(s, q, k2, 6):
                if c["id"] in used or c["id"] in seen:
                    continue
                lib = L.get(c["id"])
                if lib and (lib.get("rejected") or (lib.get("quality") is not None and lib["quality"] < 5)):
                    continue
                if lib and Path(lib.get("path") or "").exists():
                    c["path"], c["duration"] = lib["path"], lib.get("duration") or c.get("duration")
                cands.append(c)
                seen.add(c["id"])
                if len(cands) >= 8:
                    break
        if not cands:
            continue
        chosen, _ = V.pick(cands, text, q, work, re.sub(r"[^0-9a-z_]", "_", tag.lower()) + k2[0], log)
        if not chosen:
            continue
        with _LOCK:
            if chosen["id"] in used:
                continue
            used.add(chosen["id"])
        row = L.get(chosen["id"]) if (chosen.get("path") and Path(chosen["path"]).exists() and L.get(chosen["id"])) else S.download(chosen, q)
        if not row:
            continue
        if row["kind"] == "video" and not row.get("duration"):
            d = probe_duration(row["path"])
            L.add({"id": row["id"], "kind": row["kind"], "source": row["source"], "path": row["path"], "duration": d})
            row = L.get(row["id"])
        L.mark_used(row["id"], video, text[:80])
        row = dict(row)
        if row["kind"] == "video" and float(row.get("duration") or 0) > 30:
            row["start_hint"] = V.best_start(row["path"], float(row["duration"]), text, work, re.sub(r"[^0-9a-z_]", "_", tag.lower()), 8.0)
        return row
    return None


def resolve_all(plan: dict, flat: list, work: Path, video: str, log=print) -> dict:
    path = work / "media2.json"
    have = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    used = set(L.used_in(video)) | {v["id"] for v in have.values() if v}
    todo = [(k, r, gi) for k, r, gi in _media_requests(plan) if k not in have]
    log(f"  media: {len(todo)} to resolve ({len(have)} cached)")

    def one(item):
        k, r, gi = item
        try:
            row = resolve_request(r, flat[gi]["text"], work, f"b{k}", used, video, log)
        except Exception as exc:
            log(f"    media {k} failed: {str(exc)[:90]}")
            row = None
        return k, ({x: row.get(x) for x in ("id", "kind", "source", "path", "duration", "credit", "license", "page_url", "title", "desc",
                                            "start_hint")}
                   if row else None)

    done = 0
    with ThreadPoolExecutor(max_workers=6) as ex:
        for k, row in ex.map(one, todo):
            have[k] = row
            done += 1
            if done % 10 == 0:
                path.write_text(json.dumps(have, indent=1), encoding="utf-8")
                log(f"    resolved {done}/{len(todo)}")
    path.write_text(json.dumps(have, indent=1), encoding="utf-8")
    miss = sum(1 for v in have.values() if not v)
    log(f"  media resolved: {len(have) - miss} ok, {miss} fell back to graphics")
    return have


AUDIT_ASK = """You are the picture researcher of a factual documentary. For each numbered shot you get the narration being spoken,
the on-screen tag, and the catalogue title/description of the image or clip chosen for it.
Flag ONLY shots where the chosen asset would mislead or embarrass the channel:
 - it shows an identifiable real person who is not the person the moment is about (or the tag implies they are someone else);
 - it is a stock clip of an unnamed person/object under a tag or narration naming a specific real person, mission or spacecraft;
 - it shows a different spacecraft / mission / rocket / place / event than the one narrated, presented as if it were that one;
 - its visible text contradicts the narration; or it is fiction/CGI standing in for a real object.
Generic, clearly illustrative b-roll (hands, dishes, skies, offices) is fine. Be strict but do not flag reasonable illustrations.
SHOTS:
{items}
Reply with ONLY JSON: [{{"key": "<shot key>", "why": "<10 words>", "q": "<better literal search>", "source": "nasa|wikimedia|pexels"}}]  ([] if none)"""


def audit_media(plan: dict, media: dict, flat: list, work: Path, video: str, log=print, only: set | None = None, rounds: int = 2) -> dict:
    """Text-only fact check of every picture choice; flagged shots are re-picked, and re-picks are audited again
    (cached: work/audit.json)."""
    path = work / "audit.json"
    if path.exists() and only is None:
        return media
    rows = []
    for key, req, gi in _media_requests(plan):
        v = media.get(key)
        if not v or (only is not None and key not in only):
            continue
        gi_s, k = key.split(":")[0], int(key.split(":")[1])
        sh = plan["beats"][gi_s]["shots"][k]
        tag = sh.get("tag") or sh.get("label") or sh.get("caption") or sh.get("type")
        what = ((v.get("title") or "") + " " + (v.get("desc") or "")).strip()
        if not what:                                          # stock clips carry no title: their page slug is the only description
            what = "stock clip: " + re.sub(r"-\d+$", "", (v.get("page_url") or "").rstrip("/").rsplit("/", 1)[-1]).replace("-", " ")
        rows.append((key, f"[{key}] narration: {flat[gi]['text'][:160]!r} | tag: {tag!r} | asset ({v['source']}): {what[:200]!r}"))
    flagged = []
    for i in range(0, len(rows), 60):
        try:
            res = longform._ask_json(AUDIT_ASK.format(items="\n".join(r for _, r in rows[i:i + 60])), tier="structure")
            flagged += [x for x in res if isinstance(x, dict) and x.get("key") in media]
        except Exception as exc:
            log(f"  audit batch failed: {str(exc)[:80]}")
    log(f"  audit: {len(flagged)} of {len(rows)} picks flagged")
    used = {v["id"] for v in media.values() if v}
    fixed = 0
    for fl in flagged:
        key = fl["key"]
        gi = int(key.split(":")[0])
        bad = media.get(key) or {}
        with _LOCK:
            used.add(bad.get("id", ""))
        if bad.get("id"):
            L.update_vision(bad["id"], rejected=None)
        req = {"q": fl.get("q") or "", "source": fl.get("source") or "nasa", "kind": "photo"}
        row = None
        if not (only is not None and rounds <= 1):     # rejected on a re-check: a designed card beats a third guess
            try:
                row = resolve_request(req, flat[gi]["text"], work, f"audit{key}", used, video, log)
            except Exception:
                row = None
        media[key] = ({x: row.get(x) for x in ("id", "kind", "source", "path", "duration", "credit", "license", "page_url", "title", "desc",
                                               "start_hint")} if row else None)
        fixed += 1 if row else 0
        log(f"    {key}: {fl.get('why', '')[:60]} -> {row['id'] if row else 'designed card'}")
    (work / "media2.json").write_text(json.dumps(media, indent=1), encoding="utf-8")
    prev = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
    path.write_text(json.dumps(prev + flagged, indent=1), encoding="utf-8")
    log(f"  audit: re-picked {fixed}, {len(flagged) - fixed} fell back to designed cards")
    again = {fl["key"] for fl in flagged if media.get(fl["key"])}
    if again and rounds > 1:
        return audit_media(plan, media, flat, work, video, log, only=again, rounds=rounds - 1)
    return media


# ------------------------------------------------------------------ staging
def _stage(row: dict, pub: Path) -> str:
    """Hard-link the asset into the render's public dir (photos are downscaled once: big NASA originals choke the browser)."""
    import hashlib
    ext = Path(row["path"]).suffix.lower() or ".bin"
    short = f"{row['source']}_{hashlib.md5(row['id'].encode()).hexdigest()[:12]}"      # Windows MAX_PATH: keep staged names short
    rel = f"m/{short}{'.jpg' if row['kind'] == 'photo' else ext}"
    dst = pub / rel
    if dst.exists():
        return rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    if row["kind"] == "photo":
        try:
            im = Image.open(row["path"]).convert("RGB")
            if im.width > 2600:
                im = im.resize((2560, int(im.height * 2560 / im.width)), Image.LANCZOS)
            im.save(dst, quality=90)
            return rel
        except Exception:
            pass
    L.link_into(row["path"], dst)
    return rel


def ensure_fx(pub: Path):
    src = STUDIO.parent / "output" / "_gallery" / "public" / "fx"
    dst = pub / "fx"
    if not (dst / "stars.png").exists():
        dst.mkdir(parents=True, exist_ok=True)
        for f in src.glob("*.png"):
            shutil.copy2(f, dst / f.name)


# ------------------------------------------------------------------ timeline
def _trim(row: dict, start: float, need: float, pub: Path) -> str:
    """Cut exactly the needed segment (short GOP, <=1080p): Remotion seeks instantly and the public dir stays small."""
    import hashlib
    rel = f"m/{row['source']}_{hashlib.md5(row['id'].encode()).hexdigest()[:12]}_{int(start * 100)}_{int(need * 10)}.mp4"
    dst = pub / rel
    if dst.exists() and dst.stat().st_size > 10_000:
        return rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    vf = "scale='min(1920,iw)':-2,fps=30,format=yuv420p"
    base = [broll._ffmpeg(), "-y", "-loglevel", "error", "-ss", f"{start:.2f}", "-t", f"{need:.2f}", "-i", row["path"], "-an", "-vf", vf]
    for enc in (["-c:v", "h264_nvenc", "-preset", "p4", "-cq", "19", "-g", "15", "-bf", "0"],
                ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-g", "15", "-bf", "0"]):
        r = subprocess.run(base + enc + [str(dst)], capture_output=True)
        if r.returncode == 0 and dst.exists() and dst.stat().st_size > 10_000:
            return rel
    return _stage(row, pub)


def _mref(row: dict | None, pub: Path, need_s: float, req: dict | None = None) -> dict | None:
    if not row:
        return None
    if row["kind"] != "video":
        return {"src": _stage(row, pub), "kind": "photo", "credit": row.get("credit") or ""}
    dur = float(row.get("duration") or 0) or probe_duration(row["path"])
    need = need_s + 1.2
    hint = row.get("start_hint")
    rate = 1.0
    if isinstance(hint, (int, float)) and 0 <= hint <= dur - need:
        start = float(hint)
    elif dur >= need:
        start = min(dur * 0.35, dur - need) if dur > 40 else min(max(0.4, dur * 0.12), dur - need)
    else:
        start, rate = 0.0, max(0.5, dur / need)
    seg = min(dur - start, need * rate + 0.4) if dur else need
    m = {"src": _trim(row, max(0.0, start), max(1.0, seg), pub), "kind": "video", "credit": row.get("credit") or "", "start": 0,
         "rate": round(rate, 3)}
    return m


def _cut_times(shots: list, wst: list[float], beat_dur: float) -> list[float]:
    n = len(shots)
    if n <= 1:
        return [0.0]
    out = [0.0]
    for k in range(1, n):
        w = shots[k].get("w")
        t = wst[w] if isinstance(w, int) and 0 < w < len(wst) else beat_dur * k / n
        t = max(t, out[-1] + 1.5)
        if t > beat_dur - 1.4:
            break
        out.append(t)
    return out


def build_timeline(script, plan, media, flat, durations, wst, voices, pub: Path, series: str, nxt: dict, log=print, look: dict | None = None):
    treat = plan.get("treatment") or {}
    look = {x.get("index"): x for x in treat.get("sections", []) if isinstance(x, dict)}
    sources = script.get("sources", [])
    chapters = [s["title"] for s in script["sections"][1:] if s["title"].strip()]      # an untitled closing section is not a chapter
    scenes, events, voice_at, chap_marks = [], [], [], []
    # title sting: the authentic asset that best matches the episode title (not merely the first clip resolved)
    words = set(re.findall(r"[a-z]{4,}", f"{script['title']} {script.get('topic', '')}".lower()))

    def _hero_score(mm):
        txt = f"{mm.get('title') or ''} {mm.get('desc') or ''}".lower()
        return (len(words & set(re.findall(r"[a-z]{4,}", txt))), mm["kind"] == "video")

    authentic = [mm for mm in media.values() if mm and mm.get("source") in ("nasa", "wikimedia")]
    hero_media = (max(authentic, key=_hero_score) if authentic else None) or         next((mm for mm in media.values() if mm and mm["kind"] == "video"), None) or next((mm for mm in media.values() if mm), None)
    t = 0.0
    gi = 0
    sec_ranges = []

    def add(typ, start, dur, props, bg="ink", tr="cut", bgm=None):
        tr = LK.remap(tr, look)
        sc = {"id": f"s{len(scenes):04d}", "type": typ, "from": int(round(start * FPS)), "dur": max(2, int(round(dur * FPS))),
              "transition": tr, "bg": bg, "props": props}
        if bgm:
            sc["bgMedia"] = bgm
        scenes.append(sc)
        if tr in ("zoom", "whip", "wipe", "blur", "slide", "iris", "burn"):
            events.append((start, "whoosh", 0))
        elif tr == "glitch":
            events.append((start, "blip", 0))
        elif tr == "flash":
            events.append((start, "whoosh", 0))
            events.append((start, "hit", 0))
        return sc

    for si, sec in enumerate(script["sections"]):
        lk = look.get(si, {})
        bg = lk.get("bg") if lk.get("bg") in ("ink", "paper", "light", "grid", "space") else ["ink", "space", "grid", "paper", "ink", "light"][si % 6]
        grade = lk.get("grade") if lk.get("grade") in ("natural", "cool", "warm", "archival", "space") else "natural"
        if si == 1:
            events.append((t, "riser", 2.2))
            events.append((t, "hit", 0))
            add("title", t, TITLE_GAP, {"series": series, "title": script["title"],
                                        "media": _mref(hero_media, pub, TITLE_GAP) if hero_media else None}, "space", "flash")
            t += TITLE_GAP
        if si >= 2 and sec["title"].strip():
            events.append((t, "hit", 0))
            chap_marks.append((t, sec["title"]))
            add("chapter", t, CHAPTER_GAP, {"number": si, "title": sec["title"], "chapters": chapters, "kicker": "Chapter"},
                bg if bg not in ("space",) else "ink", "dip" if si % 2 else "zoom")
            t += CHAPTER_GAP
        elif si == 1:
            chap_marks.append((t, sec["title"]))
        s0 = t
        for bi, b in enumerate(sec["beats"]):
            e = plan["beats"].get(str(gi), {"shots": [D._fallback_text(b["text"])], "transition": "cut"})
            shots = e["shots"] or [D._fallback_text(b["text"])]
            bd = durations[gi]
            cuts = _cut_times(shots, wst[gi], voices[gi][1])
            shots = shots[:len(cuts)]
            voice_at.append((t, gi))
            words = b["text"].split()
            for k, sh in enumerate(shots):
                st = cuts[k]
                en = cuts[k + 1] if k + 1 < len(cuts) else bd
                start, dur = t + st, en - st
                tr = (e.get("transition") or "cut") if k == 0 else "cut"
                if si >= 1 and bi == 0 and k == 0:
                    tr = "fade"                        # chapter card / title already made the big move
                typ = sh.get("type")
                props = {kk: vv for kk, vv in sh.items() if kk not in ("type", "w", "bg")}
                key = _req_key(gi, k)
                sbg = sh.get("bg") if sh.get("bg") in ("ink", "paper", "light", "grid", "space") else bg
                if typ == "media":
                    m = _mref(media.get(key), pub, dur)
                    if not m:
                        sh2 = D._fallback_text(sh.get("tag") or b["text"])
                        add("kinetic", start, dur, {kk: vv for kk, vv in sh2.items() if kk != "type"}, sbg, tr)
                        continue
                    props["media"] = m
                    props.setdefault("grade", grade)
                    if sh.get("frame") == "split":
                        m2 = _mref(media.get(_req_key(gi, k, "b")), pub, dur)
                        if m2:
                            props["media2"] = m2
                        else:
                            props["frame"] = "window"
                    if props.get("frame") == "polaroid":
                        props.setdefault("caption", sh.get("tag"))
                        events.append((start + 0.1, "shutter", 0))
                    if props.get("frame") == "monitor":
                        props["caption"] = "" if (sh.get("tag") or sh.get("stamp")) else (sh.get("caption") or "")
                    props.pop("media_request", None)
                    add("media", start, dur, props, sbg, tr)
                elif typ == "montage":
                    items = [_mref(media.get(_req_key(gi, k, f"m{j}")), pub, dur / 3) for j in range(4)]
                    items = [x for x in items if x]
                    if len(items) < 2:
                        if items:
                            add("media", start, dur, {"media": items[0], "frame": "letterbox", "tag": sh.get("tag"), "grade": grade}, sbg, tr)
                        else:
                            add("kinetic", start, dur, {kk: vv for kk, vv in D._fallback_text(b["text"]).items() if kk != "type"}, sbg, tr)
                        continue
                    n_items = max(2, min(len(items), int(dur / 0.9)))
                    for j in range(1, n_items):
                        events.append((start + j * dur / n_items, "tick", 0))
                    add("montage", start, dur, {"items": items[:n_items], "tag": sh.get("tag"), "grade": grade}, sbg, tr)
                elif typ == "document":
                    events.append((start + 0.05, "paper", 0))
                    if not (sh.get("highlight") or "").strip():
                        first = re.split(r"(?<=[.!?])\s+", b["text"])[0]
                        sh = {**sh, "highlight": first[:150]}
                    doc = D.resolve_document(sh, sources)
                    if doc.get("type") == "kinetic":
                        add("kinetic", start, dur, {kk: vv for kk, vv in doc.items() if kk != "type"}, "paper", tr)
                        continue
                    if doc.get("stamp"):
                        events.append((start + dur * 0.62, "hit", 0))
                    add("document", start, dur, {kk: vv for kk, vv in doc.items() if kk not in ("type", "src", "w")}, sbg, tr)
                else:
                    if typ == "kinetic":
                        style = sh.get("style", "stack")
                        if style == "reveal":
                            w0 = sh.get("w") if isinstance(sh.get("w"), int) else 0
                            w1 = shots[k + 1].get("w") if k + 1 < len(shots) and isinstance(shots[k + 1].get("w"), int) else len(words)
                            seg = list(range(max(0, w0), max(w0 + 1, min(len(words), w1))))
                            props["words"] = [{"w": words[i], "t": round(max(0.0, wst[gi][i] - st), 3)} for i in seg if i < len(wst[gi])]
                            props.pop("text", None)
                        if style == "mask":
                            m = _mref(media.get(key), pub, dur)
                            if m:
                                props["media"] = m
                            else:
                                props["style"] = "stack"
                        if style == "type":
                            props["lines"] = [re.sub(r"^[>\s]+", "", str(x)) for x in (sh.get("lines") or [])][:6]
                            events.append((start + 0.2, "typing", min(2.4, dur * 0.65)))
                        if style in ("stack", "question"):
                            events.append((start + 0.06, "pop", 0))
                    elif typ == "stat":
                        events.append((start + 0.08, "pop", 0))
                        if sh.get("style") == "media":
                            m = _mref(media.get(key), pub, dur)
                            if m:
                                props["media"] = m
                            else:
                                props["style"] = "giant"
                    elif typ == "quote" and isinstance(sh.get("img"), dict):
                        m = _mref(media.get(key), pub, dur)
                        if m:
                            props["img"] = m
                        else:
                            props.pop("img", None)
                            props["style"] = "center"
                    elif typ == "timeline":
                        evs = []
                        for j, ev in enumerate((sh.get("events") or [])[:5]):
                            ev = dict(ev)
                            if isinstance(ev.get("img"), dict):
                                m = _mref(media.get(_req_key(gi, k, f"e{j}")), pub, dur)
                                if m:
                                    ev["img"] = m
                                else:
                                    ev.pop("img", None)
                            evs.append(ev)
                        props["events"] = evs
                    elif typ == "compare":
                        for side in ("left", "right"):
                            sd = dict(sh.get(side) or {})
                            if isinstance(sd.get("media"), dict):
                                m = _mref(media.get(_req_key(gi, k, side)), pub, dur)
                                if m:
                                    sd["media"] = m
                                else:
                                    sd.pop("media", None)
                            props[side] = sd
                    elif typ in ("list", "diagram"):
                        n = len(sh.get("items") or sh.get("nodes") or [])
                        for j in range(n):
                            events.append((start + (6 + j * (dur * FPS * 0.7 / max(1, n))) / FPS, "tick" if typ == "list" else "pop", 0))
                    if typ not in D.__dict__.get("KNOWN", ()) and typ not in ("kinetic", "stat", "chart", "scale", "quote", "timeline",
                                                                              "diagram", "compare", "list", "map", "space", "three"):
                        typ, props = "kinetic", {kk: vv for kk, vv in D._fallback_text(b["text"]).items() if kk != "type"}
                    if typ == "three":                     # back-to-back shots of one 3D scene keep its clock running (no jump at the cut)
                        props.pop("lock", None)
                        pv = scenes[-1] if scenes else None
                        contiguous = bool(pv and pv["type"] == "three" and pv["props"].get("scene") == props.get("scene")
                                          and abs(pv["from"] + pv["dur"] - int(round(start * FPS))) <= 1)
                        props["t0"] = round(pv["props"].get("t0", 0) + pv["dur"] / FPS, 3) if contiguous else 0
                    add(typ, start, dur, props, sbg, tr)
            t += bd
            gi += 1
        sec_ranges.append((s0, t))
    end_start = t
    events.append((end_start, "hit", 0))
    # the end screen sells the NEXT episode: use a calm still that matches it, not this episode's busiest clip
    end_media = None
    if nxt.get("title"):
        hits = [r for r in L.search(f"{nxt.get('title', '')} {nxt.get('topic', '')}"[:200], kind="photo", k=6)
                if r["source"] in ("nasa", "wikimedia") and not r.get("faces")]
        end_media = hits[0] if hits else None
    end_media = end_media or hero_media
    add("end", end_start, END_DUR, {"series": series, "nextTitle": nxt.get("title"), "nextHook": nxt.get("hook"),
                                     "media": _mref(end_media, pub, END_DUR) if end_media else None}, "space", "dip")
    total = end_start + END_DUR
    counters = []
    motif = treat.get("motif") if isinstance(treat.get("motif"), dict) else None
    if motif and isinstance(motif.get("value"), (int, float)) and float(motif.get("rate") or 0) != 0:
        quiet = [(sc["from"], sc["from"] + sc["dur"]) for sc in scenes
                 if sc["type"] in ("title", "chapter", "end", "document", "quote", "map", "space") or sc["props"].get("style") == "mask"]
        secs = [i for i in motif.get("sections", []) if isinstance(i, int) and 0 <= i < len(sec_ranges)]
        for i in secs:
            a, b2 = int(sec_ranges[i][0] * FPS), int(sec_ranges[i][1] * FPS)
            spans, cur = [], a
            for qa, qb in sorted(quiet):
                if qb <= cur or qa >= b2:
                    continue
                if qa > cur:
                    spans.append((cur, qa))
                cur = max(cur, qb)
            if cur < b2:
                spans.append((cur, b2))
            for x0, x1 in spans:
                if x1 - x0 < 3 * FPS:
                    continue
                counters.append({"label": str(motif.get("label", ""))[:34], "value": float(motif["value"]) + float(motif.get("rate") or 0) * x0 / FPS,
                                 "rate": float(motif.get("rate") or 0), "unit": str(motif.get("unit") or ""),
                                 "decimals": int(motif.get("decimals") or 0), "from": x0 + 10, "to": x1, "pos": "tr"})
        if counters:
            events.append((counters[0]["from"] / FPS + 0.2, "blip", 0))
    tl = {"fps": FPS, "width": 1920, "height": 1080, "durationInFrames": int(math.ceil(total * FPS)), "scenes": scenes,
          "counters": counters, "grain": 0.055}
    if look:
        tl["look"] = LK.studio_look(look)
        tl["grain"] = look.get("grain", 0.055)
    return tl, events, voice_at, end_start, total, chap_marks


# ------------------------------------------------------------------ audio
def build_audio(voices, voice_at, end_wav, end_start, total, events, chap_marks, title_end, work: Path, config: dict, track: str | None = None):
    import soundfile as sf

    from reel_generator import audio_mix

    sr = 24000
    vox = np.zeros(int(total * sr) + sr, np.float32)
    for t0, gi in voice_at:
        x, _ = sf.read(str(voices[gi][0]), dtype="float32")
        i = int(t0 * sr)
        vox[i:i + len(x)] += x[: len(vox) - i]
    if end_wav and Path(end_wav).exists():
        x, _ = sf.read(str(end_wav), dtype="float32")
        i = int((end_start + 0.8) * sr)
        vox[i:i + len(x)] += x[: len(vox) - i]
    vox = vox[: int(total * sr)]
    vox *= 0.9 / (float(np.abs(vox).max()) or 1.0)
    vpath = work / "voice_v2.wav"
    sf.write(str(vpath), vox, sr)
    sfx = lf_sfx.build(events, total)
    spath = work / "sfx_v2.wav"
    sf.write(str(spath), sfx, lf_sfx.SR)
    music = _music(work, total, title_end, chap_marks, end_start, config, track)
    master = work / "master_v2.wav"
    audio_mix.mix_master(vpath, spath, music, total, master)
    return master


def _music(work: Path, total: float, title_end: float, chap_marks, end_start: float, config: dict, track: str | None = None):
    import soundfile as sf

    lf = config.get("longform") or {}
    mdir = Path(config["pipeline"].get("music_dir", "assets/music"))
    tracks = sorted(p for p in mdir.glob("*") if p.suffix.lower() in (".mp3", ".wav", ".m4a")) if mdir.exists() else []
    want = track or lf.get("music")
    pick = next((p for p in tracks if want and want.lower() in p.name.lower()), tracks[0] if tracks else None)
    if not pick:
        return None
    sr = 44100
    raw = work / "music_raw_v2.wav"
    subprocess.run([broll._ffmpeg(), "-y", "-loglevel", "error", "-stream_loop", "-1", "-i", str(pick), "-t", f"{total:.2f}", "-ar", str(sr),
                    "-ac", "1", str(raw)], check=True)
    x, _ = sf.read(str(raw), dtype="float32")
    t = np.arange(len(x)) / sr
    env = np.zeros(len(x), np.float32)
    env[t < title_end + 0.6] = 1.0                                   # cold open + title sting
    for c, _ in chap_marks:
        env[(t > c - 1.6) & (t < c + CHAPTER_GAP + 0.8)] = 0.9        # chapter bridges
    env[t > end_start - 1.2] = 1.0                                    # end screen
    k = int(sr * 1.2)
    env = np.convolve(env, np.ones(k, np.float32) / k, mode="same")
    out = work / "music_bed_v2.wav"
    sf.write(str(out), x * env, sr)
    return out


# ------------------------------------------------------------------ captions + metadata
def write_srt(script, wst, voice_at, voices, path: Path):
    cues, flat = [], [b for s in script["sections"] for b in s["beats"]]
    for t0, gi in voice_at:
        words = flat[gi]["text"].split()
        chunks = R.split_caption(flat[gi]["text"], 42)
        n = 0
        for ch in chunks:
            a = t0 + wst[gi][n] if n < len(wst[gi]) else t0
            n += len(ch)
            b = t0 + (wst[gi][n] if n < len(wst[gi]) else voices[gi][1])
            cues.append((a, max(a + 0.6, b), " ".join(ch)))
        del words

    def ts(x):
        h, r = divmod(x, 3600)
        m, s = divmod(r, 60)
        return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int((s - int(s)) * 1000):03d}"

    path.write_text("\n".join(f"{i + 1}\n{ts(a)} --> {ts(b)}\n{txt}\n" for i, (a, b, txt) in enumerate(cues)), encoding="utf-8")


def write_youtube(script, chap_marks, run_dir: Path, media: dict, series: str, nxt: dict):
    def ts(sec):
        m, s = divmod(int(sec), 60)
        return f"{m}:{s:02d}"

    # Channel authenticity rules (Math_visual_generator/videos/AUTHENTICITY.md): the hook is the episode's own opening
    # words (not the "By the end you'll know" promise), the first chapter has a real name, credits and the music are
    # listed, the disclosure is first person, and the pinned comment is written by hand for each episode.
    beats = [b for b in (script.get("sections") or [{}])[0].get("beats", []) if b.get("text")]
    hook = " ".join(b["text"] for b in beats[:2])[:320] or script.get("promise", "")
    first = (beats[0].get("visual") or {}).get("tag") if beats else None
    chapters = [f"0:00 {first or script['title']}"] + [f"{ts(t)} {title}" for t, title in chap_marks]
    srcs = [f"- {s.get('source', '')}: {s['url']}" for s in script.get("sources", []) if s.get("url")][:15]
    credits = sorted({(m.get("credit") or "").strip() for m in media.values() if m and m.get("source") in ("nasa", "wikimedia")} - {""})
    pex = any(m and m.get("source") == "pexels" for m in media.values())
    look = run_dir / "work" / "look.json"
    track = json.loads(look.read_text(encoding="utf-8")).get("music") if look.exists() else None
    music = f"\n\nMusic: {Path(track).stem.replace(' - ', ' – ', 1)}" if track else ""
    photos = ("; photos are real space imagery, credited above" if credits else "") + ("; some stock clips from Pexels" if pex else "")
    how = ("HOW THIS VIDEO WAS MADE\n"
           "• My part: I choose the topic, check every claim against the sources above, review and approve the script, "
           "and review every scene before it goes out.\n"
           f"• Visuals: the 3D scenes and charts are made by me for this video{photos}. No AI-generated images or video.\n"
           "• Where AI helps: drafting the script and assisting with production, all reviewed by me. The narration is a synthetic voice.")
    desc = (f"{hook}\n\nCHAPTERS\n" + "\n".join(chapters) + "\n\nSOURCES\n" + "\n".join(srcs) +
            "\n\nIMAGE & FOOTAGE CREDITS\n" + "\n".join(f"- {c}" for c in credits[:25]) + ("\n- Stock footage: Pexels" if pex else "") +
            "\n- 3D animations and charts: made by me" +
            ("\n\nNASA imagery is used for information purposes and does not imply NASA endorsement." if credits else "") +
            "\n\n" + how + music)
    pin = script.get("pinned_question") or ("WRITE BY HAND: one question only this episode can ask, first person, no template "
                                            "(see Math_visual_generator/videos/AUTHENTICITY.md)")
    (run_dir / "youtube.json").write_text(json.dumps({
        "title": script["title"], "title_options": script.get("title_options"), "series": series, "next_episode": nxt,
        "description": desc, "altered_or_synthetic_content": False, "captions_file": "captions.srt",
        "end_screen": "Last 16 s: place the NEXT EPISODE video element over the left frame, a playlist over the right frame, add Subscribe.",
        "pinned_comment": pin,
        "note": "Set 'Altered or synthetic content' = No (see Math_visual_generator/videos/AUTHENTICITY.md). Upload captions.srt as English subtitles."},
        indent=1, ensure_ascii=False), encoding="utf-8")


def write_upload_md(run_dir: Path):
    """Human checklist for publishing (YouTube Studio), built from youtube.json + thumbnail.json."""
    yt = json.loads((run_dir / "youtube.json").read_text(encoding="utf-8"))
    th = json.loads((run_dir / "thumbnail.json").read_text(encoding="utf-8")) if (run_dir / "thumbnail.json").exists() else {}
    nxt = yt.get("next_episode") or {}
    opts = "\n".join(f"   - {t}" for t in (yt.get("title_options") or [yt["title"]]))
    md = f"""# Upload checklist: {yt['title']}

1. **Video file**: `final.mp4` (1920x1080, 30 fps, AAC 192k, -14 LUFS).
2. **Title**: `{yt['title']}`
   Alternatives (A/B in YouTube "Test & compare" for titles, or rotate after 48 h if CTR < 4%):
{opts}
3. **Thumbnails**: upload `thumbnail_A.jpg` ({th.get('A', '')}) and `thumbnail_B.jpg` ({th.get('B', '')}) in **Test & compare**.
4. **Description**: paste from `youtube.json` -> `description` (chapters, sources, credits, disclosure are already in it).
5. **Altered or synthetic content**: **No** (animated graphics and real space photos, not realistic people or events; the synthetic voice is stated in the description). Rule: Math_visual_generator/videos/AUTHENTICITY.md.
6. **Subtitles**: upload `captions.srt` as English (exact script text, word-timed).
7. **End screen** (last 16 s): put the NEXT EPISODE video element over the left frame, a playlist/series element over the right frame, add Subscribe.
   Next episode planned: **{nxt.get('title', '')}** - {nxt.get('hook', '')}
8. **Playlist**: add to the series playlist `{yt.get('series', '')}`.
9. **Pinned comment**: `{yt.get('pinned_comment', '')}`
10. **Audience**: not made for kids. Category: Science & Technology. Language: English.
11. **After 24-48 h**: check retention graph; note any drop > 8% within 10 s and the scene at that time (`timeline.json`).
"""
    (run_dir / "UPLOAD.md").write_text(md, encoding="utf-8")


# ------------------------------------------------------------------ render
def remotion(tl_path: Path, pub: Path, out: Path, concurrency: int = 10, scale: float = 1.0, frames: str | None = None, log=print):
    env = dict(os.environ, PATH=str(NODE) + os.pathsep + os.environ.get("PATH", ""), NODE_OPTIONS="--use-system-ca")
    tl_path, pub, out = Path(tl_path).resolve(), Path(pub).resolve(), Path(out).resolve()
    cmd = [str(NODE / "npx.cmd"), "remotion", "render", "src/index.ts", "Main", str(out), f"--props={tl_path}", f"--public-dir={pub}",
           f"--concurrency={concurrency}", "--muted", "--crf=18", "--x264-preset=fast", "--gl=angle", "--log=error",
           "--timeout=120000", "--offthreadvideo-cache-size-in-bytes=2000000000"]
    if scale != 1.0:
        cmd.append(f"--scale={scale}")
    if frames:
        cmd.append(f"--frames={frames}")
    log(f"  remotion: {' '.join(cmd[3:6])} ... ({tl_path.name})")
    r = subprocess.run(cmd, cwd=STUDIO, env=env)
    if r.returncode != 0:
        raise RuntimeError("remotion render failed")


def _studio_hash() -> str:
    import hashlib
    h = hashlib.md5()
    for f in sorted((STUDIO / "src").rglob("*.ts*")):
        h.update(f.read_bytes())
    return h.hexdigest()[:8]


def render_chunks(tl: dict, tl_path: Path, pub: Path, out: Path, chunk: int = 2700, concurrency: int = 8, scale: float = 1.0, log=print):
    """Render in frame-range chunks. Each chunk is keyed by the scenes it touches + the studio code, so a crash resumes
    where it stopped and fixing one scene re-renders only its chunk."""
    import hashlib

    total = tl["durationInFrames"]
    cdir = out.parent / "chunks"
    cdir.mkdir(parents=True, exist_ok=True)
    code = _studio_hash()
    parts = []
    for i, a in enumerate(range(0, total, chunk)):
        b = min(total, a + chunk) - 1
        near = [sc for sc in tl["scenes"] if sc["from"] - 30 <= b and sc["from"] + sc["dur"] + 30 >= a]
        cnt = [c for c in tl.get("counters", []) if c["from"] <= b and c["to"] >= a]
        parts_key = [near, cnt, tl.get("grain"), scale, code, a, b] + ([tl["look"]] if tl.get("look") else [])
        key = hashlib.md5(json.dumps(parts_key, sort_keys=True).encode()).hexdigest()[:10]
        part = cdir / f"c{i:03d}_{key}.mp4"
        if not part.exists():
            for old in cdir.glob(f"c{i:03d}_*.mp4"):
                old.unlink()
            tmp = cdir / f"c{i:03d}_{key}.part.mp4"
            for attempt in (1, 2, 3):
                try:
                    remotion(tl_path, pub, tmp, concurrency=concurrency if attempt == 1 else max(4, concurrency // 2), scale=scale,
                             frames=f"{a}-{b}", log=log)
                    tmp.replace(part)
                    break
                except Exception as exc:
                    log(f"  chunk {i} attempt {attempt} failed: {str(exc)[:80]}")
                    if attempt == 3:
                        raise
            log(f"  chunk {i + 1}/{(total + chunk - 1) // chunk} rendered (frames {a}-{b})")
        parts.append(part)
    lst = cdir / "concat.txt"
    lst.write_text("\n".join(f"file '{p.resolve().as_posix()}'" for p in parts), encoding="utf-8")
    subprocess.run([broll._ffmpeg(), "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(out)], check=True)


def render(script_path: Path, config: dict, run_dir: Path, log=print, limit: int = 0, concurrency: int = 8, scale: float = 1.0) -> Path:
    import time

    t_start = time.time()
    script = json.loads(Path(script_path).read_text(encoding="utf-8"))
    if limit:
        left = limit
        for sec in script["sections"]:
            sec["beats"] = sec["beats"][:left]
            left -= len(sec["beats"])
        script["sections"] = [s for s in script["sections"] if s["beats"]]
    work = run_dir / "work"
    work.mkdir(parents=True, exist_ok=True)
    video_id = run_dir.name if not limit else f"{run_dir.parent.name}-smoke"
    lf = config.get("longform") or {}
    longform.configure_llm(config)
    series = lf.get("series", "Deep Dive")
    # each episode wears its own look; episodes delivered before looks existed keep their original (classic) render
    look = None
    if lf.get("looks", True) and not limit and not ((run_dir / "final.mp4").exists() and not (work / "look.json").exists()):
        look = LK.choose(video_id, work, Path(config["pipeline"].get("music_dir", "assets/music")), log)

    log("[1/7] narration (background) | [2/7] directing | [3/7] media")
    flat = [b for s in script["sections"] for b in s["beats"]]
    with ThreadPoolExecutor(max_workers=1) as vex:            # TTS is CPU-bound; directing + media are LLM/network-bound
        fv = vex.submit(R.make_voice, script, config, work, log)
        est = [len(b["text"].split()) / 2.6 for b in flat]
        plan = D.direct(script, est, work, log, look=look)
        log(f"  shot mix: {json.dumps(D.stats(plan))[:300]}")
        media = resolve_all(plan, flat, work, video_id, log)
        media = audit_media(plan, media, flat, work, video_id, log)
        voices = fv.result()
    last_in_sec = set()
    g = 0
    for s in script["sections"]:
        g += len(s["beats"])
        last_in_sec.add(g - 1)
    durations = [math.ceil((voices[i][1] + (PAUSE_SECTION if i in last_in_sec else PAUSE_BEAT)) * FPS) / FPS for i in range(len(flat))]
    wst = [R.word_starts(voices[i][0], flat[i]["text"], voices[i][1]) for i in range(len(flat))]

    nxt_path = work / "next.json"
    if nxt_path.exists():
        nxt = json.loads(nxt_path.read_text(encoding="utf-8"))
    else:
        try:
            nxt = longform._ask_json(NEXT_ASK.format(title=script["title"], topic=script.get("topic", "")), tier="structure")
        except Exception:
            nxt = {}
        nxt_path.write_text(json.dumps(nxt, indent=1), encoding="utf-8")

    log("[4/7] timeline")
    pub = run_dir / "studio_public"
    ensure_fx(pub)
    tl, events, voice_at, end_start, total, chap_marks = build_timeline(script, plan, media, flat, durations, wst, voices, pub, series, nxt, log, look=look)
    tl_path = run_dir / "timeline.json"
    tl_path.write_text(json.dumps(tl, indent=1, ensure_ascii=False), encoding="utf-8")
    types: dict = {}
    for sc in tl["scenes"]:
        k = sc["type"] + ":" + str(sc["props"].get("style") or sc["props"].get("frame") or sc["props"].get("kind") or "")
        types[k] = types.get(k, 0) + 1
    log(f"  {len(tl['scenes'])} scenes, {total / 60:.1f} min; mix {json.dumps(dict(sorted(types.items(), key=lambda kv: -kv[1])))[:400]}")

    if os.environ.get("LF_TIMELINE_ONLY"):
        return tl_path
    log("[5/7] audio (voice + sfx + music where it helps)")
    end_wav = None
    if nxt.get("title"):
        end_wav = work / "voice" / "end_tease.wav"
        if not end_wav.exists():
            import soundfile as sf
            from kokoro_onnx import Kokoro

            from reel_generator.voice import _ensure_kokoro_model
            mp, vp = _ensure_kokoro_model()
            vc = config["voice"]
            smp, sr = Kokoro(str(mp), str(vp)).create(f"Next: {nxt['title']}. {nxt.get('hook', '')}", voice=vc["voice_id"],
                                                      speed=float(vc["speaking_rate"]), lang=vc["language"].lower(), trim=False)
            sf.write(str(end_wav), np.nan_to_num(smp), sr)
    title_end = next((sc["from"] + sc["dur"] for sc in tl["scenes"] if sc["type"] == "title"), int(20 * FPS)) / FPS
    master = build_audio(voices, voice_at, end_wav, end_start, total, events, chap_marks, title_end, work, config,
                         (look or {}).get("music"))

    log("[6/7] render (Remotion, cached chunks)")
    video = work / ("video_v2.mp4" if not limit else "video_smoke.mp4")
    render_chunks(tl, tl_path, pub, video, concurrency=concurrency, scale=scale, log=log)

    log("[7/7] mux + captions + metadata")
    final = run_dir / ("final.mp4" if not limit else "final_smoke.mp4")
    # master: Remotion's JPEG frames arrive as full-range BT.601; deliver broadcast-range BT.709 + a true-peak limiter
    subprocess.run([broll._ffmpeg(), "-y", "-loglevel", "error", "-i", str(video), "-i", str(master), "-map", "0:v", "-map", "1:a",
                    "-vf", "scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-profile:v", "high", "-g", "60",
                    "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                    "-af", "alimiter=limit=0.84:attack=2:release=50:level=disabled", "-c:a", "aac", "-b:a", "192k",
                    "-shortest", "-movflags", "+faststart", str(final)], check=True)
    write_srt(script, wst, voice_at, voices, run_dir / "captions.srt")
    write_youtube(script, chap_marks, run_dir, media, series, nxt)
    if not limit:
        try:
            from reel_generator import lf_thumb
            lf_thumb.make_thumbnails(script, config["visual_style"]["palette"], run_dir, log)
        except Exception as exc:
            log(f"  thumbnail step failed: {str(exc)[:100]}")
        try:
            write_upload_md(run_dir)
        except Exception as exc:
            log(f"  upload checklist failed: {str(exc)[:100]}")
    log(f"done: {final} ({total / 60:.1f} min) in {(time.time() - t_start) / 60:.1f} min")
    return final
