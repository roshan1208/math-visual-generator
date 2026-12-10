"""Director v2: a whole-video visual treatment, per-section shot lists over the studio scene catalogue, then a
deterministic variety pass so no look repeats back-to-back and every section feels different.

Output (cached in work/directing2.json): {"treatment": {...}, "beats": {"<gi>": {"transition": "...", "shots": [...]}}}
"""
from __future__ import annotations

import hashlib
import json
import random
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlparse

from reel_generator import lf_look as LK, longform

CATALOG = r"""SCENE TYPES (16:9 documentary; on-screen text short; every number/name/date must come from the narration or SOURCES)
- media    real footage/photo: {"type":"media","frame":"full|letterbox|monitor|polaroid|window|split","move":"push|pull|panL|panR|rise",
            "tag":"2-4 WORD KEY PHRASE","sub":"optional short line","stamp":"PLACE · YEAR (only if factual)",
            "annotate":{"type":"circle|arrow","at":[x,y],"label":"2-3 words"} (optional, only when pointing at something specific),
            "media":{"q":"literal search 2-5 words","source":"nasa|wikimedia|pexels","kind":"photo|video"},
            "media2":{...},"label":"","label2":"" (split only)}
            frames: full=default; letterbox=cinematic hero; monitor=archival video (1960s-90s); polaroid=historic photo; window=focus on a
            photo; split=two things side by side.
- montage  3-4 rapid media cuts in one shot (cold open, "again and again"): {"type":"montage","items":[{"q":"","source":"","kind":""}],"tag":""}
- kinetic  typography: {"type":"kinetic","style":"stack|reveal|mask|marker|type|question","lines":["SHORT","LINES"],"text":"sentence",
            "accentWords":["word"],"kicker":"tiny label","media":{...}}
            stack=1-3 punchy lines; reveal=the narrated sentence lights up word by word (the key sentence of a section); marker=highlighter
            on paper (a key claim); type=terminal/log lines (telemetry, data, code, commands); question=open-loop question; mask=1-2 giant
            words filled with footage (hero only, needs media).
- stat     {"type":"stat","style":"giant|media|ring|compare","value":number,"prefix":"","suffix":"","decimals":0,"label":"what it counts",
            "context":"source or comparison","max":100,"compare":{"value":number,"prefix":"","suffix":"","label":""},"media":{...}}
            media=number over footage; ring=percent of a whole; compare=then vs now / A vs B.
- chart    {"type":"chart","kind":"line|area|bar","title":"","unit":"","points":[{"x":"label","y":number}],"highlight":index,
            "threshold":{"y":number,"label":""},"source":"","note":"callout"}   only real numbers.
- scale    log-scale fly-through of magnitudes: {"type":"scale","title":"","unit":"","items":[{"label":"","value":number,"display":"human"}]}
            3-6 items ascending, same unit.
- document a real source on screen: {"type":"document","src":<SOURCES index>,"style":"web|news|journal|memo|paper",
            "highlight":"one key sentence it supports (neutral wording)","stamp":"optional 1 word","note":"optional callout"}
- quote    {"type":"quote","text":"exact words quoted in the narration","who":"","role":"","style":"center|side","img":{media request}}
- timeline {"type":"timeline","title":"","events":[{"when":"1977","what":"short","img":{media request}}]}   2-5 chronological events
- diagram  {"type":"diagram","style":"flow|cycle|hub","title":"","nodes":[{"label":"","icon":""}],"center":{"label":"","icon":""}}
- compare  {"type":"compare","left":{"title":"","sub":"","value":"","media":{...}},"right":{...},"verdict":""}
- list     {"type":"list","style":"check|number|icon","title":"","items":[{"label":"","icon":""}]}   2-5 items
- map      {"type":"map","style":"globe|flat","focus":[lon,lat],"pins":[{"lon":0,"lat":0,"label":""}],"arcs":[[0,1]],"highlight":["Country"],"title":""}
- space    {"type":"space","style":"system|warp","probe":{"label":""},"boundary":{"label":"","r":0.78},"text":"warp: 1-3 words","title":""}
ICONS (lucide): satellite, radio, radio-tower, antenna, signal, rocket, orbit, globe, sun, moon, star, clock, hourglass, timer, cpu, memory-stick,
battery-low, battery, zap, thermometer, gauge, wifi-off, wifi, message-square, mail, disc-3, music, users, user, brain, heart-pulse, eye,
shield, lock, bug, code, terminal, server, database, chart-line, trending-up, trending-down, scale, book-open, file-text, newspaper, flag,
map-pin, compass, telescope, atom, flask-conical, microscope, triangle-alert, check, x, circle-help, power, plug, wrench, settings, camera,
image, film, mic, volume-2, ruler, infinity, sparkles, flame, snowflake, mountain, waves, landmark, building-2, earth"""

TREAT_ASK = """You are the creative director of a premium faceless YouTube documentary channel (Vox / ColdFusion / Johnny Harris level).
VIDEO: {title}
TOPIC: {topic}
SECTIONS:
{sections}

Design the visual treatment. Reply with ONLY JSON:
{{"motif": {{"label": "<=4 words, uppercase readout label", "value": number, "rate": number_per_second, "unit": "", "decimals": 0,
             "sections": [section indexes where it shows], "why": "one line"}} or null,
  "sections": [{{"index": 0, "bg": "ink|paper|light|grid|space", "grade": "natural|cool|warm|archival|space", "look": "one line visual idea"}}],
  "hero": [{{"section": 0, "idea": "premium moment"}}]}}
Rules: the motif is ONE recurring element that ties the video together (e.g. a live distance/time readout); its numbers must be factual
from the narration. Alternate backgrounds between sections so the eye feels progression (paper/light for evidence & history, space/ink for
wonder, grid for mechanisms). 4-8 hero moments spread across the video, the first in the cold open."""

SECTION_ASK = """You are the editor of a premium faceless YouTube documentary (Vox / ColdFusion / Johnny Harris level). Cut ONE section into shots.

VIDEO: {title}
SECTION {index}: "{stitle}"   look: {look}   background: {bg}   grade: {grade}
FAVOUR in this section (variety across the video): {favour}
BEATS (global index, spoken seconds, words numbered from 0):
{beats}

SOURCES you may show as documents (use the index):
{sources}

{catalog}

RULES
- Every beat gets 1 shot, or 2-3 when it lasts more than 6 s (a new shot every 3-5 s). Give each shot "w": the word index where it starts
  (0 for the first shot) so the cut lands on the word it illustrates.
- Variety: never the same type+style twice in a row; use at least 4 different types in this section; media shots about half of all shots.
- Prefer authentic sources for real subjects: "nasa" for missions, spacecraft, planets, mission control, launches, NASA people; "wikimedia"
  for historic photos, documents, famous people, places; "pexels" only for generic real-world b-roll (hands, desks, cities, nature).
- Every media shot gets a "tag" (2-4 word on-screen key phrase) except montage.
- Graphics must explain: numbers -> stat/chart/scale; processes -> diagram/timeline; claims from sources -> document; quotes -> quote;
  contrasts -> compare; lists -> list; places -> map.
- Media queries are literal and specific ("Voyager golden record", "Deep Space Network antenna", "Jupiter Great Red Spot", "mission control
  1977", "radio telescope night"). No children, no logos/brands.
- "transition" (entering the beat's first shot): cut (default, at least 60% of beats), fade, zoom (going deeper), whip (contrast/jump),
  wipe (reveal), blur, dip (big tonal shift), flash (at most once per section).
Reply with ONLY JSON: [{{"beat": <global index>, "transition": "cut", "shots": [{{...}}, ...]}}, ...]"""

FAVOURS = [
    "montage, media letterbox, kinetic question, stat media",
    "timeline, document, media polaroid, kinetic reveal",
    "diagram, stat giant, media window, kinetic type",
    "scale, map, media full, kinetic marker",
    "chart, compare, media monitor, kinetic stack",
    "space, list, media split, quote",
    "document, stat ring, media letterbox, diagram",
    "map, timeline, kinetic reveal, media window",
]

KINETIC_STYLES = ["stack", "question", "reveal", "marker", "type"]
FRAMES = ["full", "window", "letterbox", "full", "polaroid", "full"]
TRANSITIONS = ["cut", "fade", "zoom", "whip", "flash", "wipe", "dip", "blur"]


def _domain(url: str) -> str:
    try:
        d = urlparse(url).netloc.replace("www.", "")
        return d
    except Exception:
        return ""


def _src_label(s: dict) -> str:
    d = _domain(s.get("url", ""))
    names = {"nasa.gov": "NASA", "jpl.nasa.gov": "NASA JPL", "science.nasa.gov": "NASA Science", "en.wikipedia.org": "Wikipedia",
             "space.com": "Space.com", "nytimes.com": "The New York Times", "theguardian.com": "The Guardian", "bbc.com": "BBC",
             "bbc.co.uk": "BBC", "scientificamerican.com": "Scientific American", "smithsonianmag.com": "Smithsonian Magazine",
             "npr.org": "NPR", "reuters.com": "Reuters", "apnews.com": "AP News", "nature.com": "Nature", "science.org": "Science"}
    return names.get(d) or names.get(".".join(d.split(".")[-2:])) or (s.get("source") or d or "Source").split(",")[0][:40]


def treatment(script: dict) -> dict:
    secs = "\n".join(f"{i}: {s['title']} :: " + " ".join(b["text"] for b in s["beats"])[:420] for i, s in enumerate(script["sections"]))
    try:
        t = longform._ask_json(TREAT_ASK.format(title=script["title"], topic=script.get("topic", ""), sections=secs), tier="structure")
        return t if isinstance(t, dict) else {}
    except Exception as exc:
        print(f"  treatment failed: {str(exc)[:80]}")
        return {}


def _section_shots(script, si, gi0, treat, est, look=None):
    sec = script["sections"][si]
    ep_look = look
    off = int(hashlib.md5(str((ep_look or {}).get("id", "")).encode()).hexdigest()[:4], 16) % len(FAVOURS) if ep_look else 0
    look = next((x for x in treat.get("sections", []) if x.get("index") == si), {}) if treat else {}
    beats = []
    for bi, b in enumerate(sec["beats"]):
        words = b["text"].split()
        beats.append(f"{gi0 + bi} ({est[gi0 + bi]:.1f}s): " + " ".join(f"{w}[{k}]" for k, w in enumerate(words)))
    sources = "\n".join(f"[{i}] {_src_label(s)} | {s.get('source', '')[:90]} | {s.get('url', '')} | supports: {s.get('claim', '')[:140]}"
                        for i, s in enumerate(script.get("sources", [])[:24]))
    ask = SECTION_ASK.format(title=script["title"], index=si, stitle=sec["title"], look=look.get("look", ""), bg=look.get("bg", "ink"),
                             grade=look.get("grade", "natural"), favour=FAVOURS[(si + off) % len(FAVOURS)] + LK.favour_hint(ep_look), beats="\n".join(beats),
                             sources=sources or "(none)", catalog=CATALOG)
    for attempt in range(2):
        try:
            rows = longform._ask_json(ask, tier="structure")
            if isinstance(rows, list):
                return si, rows
        except Exception as exc:
            print(f"  director section {si} attempt {attempt + 1} failed: {str(exc)[:80]}")
    return si, []


def direct(script: dict, est_seconds: list[float], work: Path, log=print, look: dict | None = None) -> dict:
    path = work / "directing2.json"
    if path.exists():
        plan = enforce_variety(lock_3d(json.loads(path.read_text(encoding="utf-8")), script), script)
        path.write_text(json.dumps(plan, indent=1, ensure_ascii=False), encoding="utf-8")
        return plan
    log("  treatment...")
    treat = treatment(script)
    starts, g = [], 0
    for s in script["sections"]:
        starts.append(g)
        g += len(s["beats"])
    beats: dict = {}
    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = [ex.submit(_section_shots, script, si, starts[si], treat, est_seconds, look) for si in range(len(script["sections"]))]
        for fu in futs:
            si, rows = fu.result()
            n = 0
            for r in rows:
                if isinstance(r, dict) and isinstance(r.get("beat"), int):
                    beats[str(r["beat"])] = {"transition": r.get("transition", "cut"),
                                             "shots": [s for s in r.get("shots", []) if isinstance(s, dict)][:3]}
                    n += 1
            log(f"  directed section {si}: {n} beats")
    plan = {"treatment": treat, "beats": beats}
    plan = enforce_variety(lock_3d(plan, script), script)
    path.write_text(json.dumps(plan, indent=1, ensure_ascii=False), encoding="utf-8")
    return plan


def lock_3d(plan: dict, script: dict) -> dict:
    """Beats whose script visual is kind '3d' get one hand-placed studio 'three' shot: the scene is authored, not directed."""
    gi = 0
    for sec in script["sections"]:
        for b in sec["beats"]:
            v = b.get("visual") or {}
            if v.get("kind") == "3d" and v.get("scene"):
                sh = {"type": "three", "scene": v["scene"], "tag": v.get("tag", ""), "lock": True, "w": 0}
                if v.get("mode"):
                    sh["mode"] = v["mode"]
                plan["beats"].setdefault(str(gi), {"transition": "cut", "shots": []})["shots"] = [sh]
            gi += 1
    return plan


# ------------------------------------------------------------------ deterministic variety pass
def _key(s: dict) -> str:
    t = s.get("type", "?")
    if t == "media":
        return f"media:{s.get('frame', 'full')}"
    if t in ("kinetic", "stat", "diagram", "document", "list", "map", "space", "quote", "chart"):
        return f"{t}:{s.get('style') or s.get('kind') or ''}"
    return t


def _fallback_text(text: str) -> dict:
    words = [w.strip(".,;:!?'\"").upper() for w in text.split() if len(w.strip(".,;:!?'\"")) > 3][:4]
    return {"type": "kinetic", "style": "stack", "lines": [" ".join(words[:2]), " ".join(words[2:4])] if len(words) > 2 else [" ".join(words) or "LISTEN"]}


def enforce_variety(plan: dict, script: dict) -> dict:
    rng = random.Random(7)
    flat = [b for s in script["sections"] for b in s["beats"]]
    order = []
    for gi in range(len(flat)):
        e = plan["beats"].setdefault(str(gi), {"transition": "cut", "shots": []})
        if not e["shots"]:
            e["shots"] = [_fallback_text(flat[gi]["text"])]
        for k, s in enumerate(e["shots"]):
            if isinstance(s.get("scene"), dict) and "type" not in s:   # model sometimes nests the shot as {"w", "scene"}
                s = e["shots"][k] = {**s["scene"], "w": s.get("w", s["scene"].get("w"))}
            order.append((gi, k, s))
    n_shots = len(order)
    caps = {"kinetic:mask": 2, "space:warp": 2, "space:system": 2, "kinetic:question": 4, "kinetic:type": 4, "kinetic:marker": 5,
            "kinetic:reveal": 6, "kinetic:stack": 6, "quote:center": 4, "quote:side": 3, "media:split": 3, "media:monitor": 6,
            "media:polaroid": 5, "media:letterbox": max(6, n_shots // 14), "media:window": max(6, n_shots // 14),
            "stat:giant": 6, "stat:media": 6, "document:web": 4, "map:globe": 2, "map:flat": 2}
    used: dict = {}
    prev = None
    for gi, k, s in order:
        t = s.get("type")
        if s.get("lock"):                                  # hand-placed shot (e.g. a first-images gallery): keep as is
            prev = _key(s)
            used[prev] = used.get(prev, 0) + 1
            continue
        if t == "kinetic" and s.get("style") not in KINETIC_STYLES + ["mask"]:
            s["style"] = "stack"
        if t == "kinetic" and s.get("style") == "mask" and not s.get("media"):
            s["style"] = "stack"
        if t == "media" and s.get("frame") not in FRAMES + ["monitor", "split"]:
            s["frame"] = "full"
        if t == "media" and s.get("frame") == "split" and not s.get("media2"):
            s["frame"] = "window"
        key = _key(s)
        over = used.get(key, 0) >= caps.get(key, 99)
        if key == prev or over:
            if t == "kinetic" and s.get("style") == "type" and key != prev:
                pass                                   # terminal/log content only reads as a terminal: allow it over cap
            elif t == "kinetic":
                for st in rng.sample(KINETIC_STYLES, len(KINETIC_STYLES)):
                    if f"kinetic:{st}" != prev and used.get(f"kinetic:{st}", 0) < caps.get(f"kinetic:{st}", 99):
                        s["style"] = st
                        if st in ("reveal", "marker", "question") and not s.get("text"):
                            s["text"] = " ".join(s.get("lines") or []) or flat[gi]["text"]
                        break
            elif t == "media":
                for fr in ["full", "window", "letterbox", "polaroid"]:
                    if f"media:{fr}" != prev and used.get(f"media:{fr}", 0) < caps.get(f"media:{fr}", 99):
                        s["frame"] = fr
                        break
            elif t == "stat":
                pct = str(s.get("suffix", "")).strip() == "%"           # a ring only ever means "share of a whole"
                if s.get("style") != "ring" and pct:
                    s["style"] = "ring"
                elif s.get("media") and s.get("style") != "media":
                    s["style"] = "media"
                elif s.get("compare") and s.get("style") != "compare":
                    s["style"] = "compare"
                else:
                    s["style"] = "giant"
            elif t == "space":
                if s.get("style") == "warp" and used.get("space:system", 0) < 2:
                    s["style"] = "system"
                else:                                  # one more orbit diagram would repeat: show the real thing instead
                    label = (s.get("probe") or {}).get("label") or s.get("title") or "spacecraft"
                    s.clear()
                    s.update({"type": "media", "frame": "full", "move": "push", "tag": str(label)[:28],
                              "media": {"q": f"{label} spacecraft illustration", "source": "nasa", "kind": "photo"}})
            elif t == "document" and s.get("style") == "web":
                s["style"] = rng.choice(["news", "paper", "journal"])
            elif t == "quote":
                s["style"] = "center"
            key = _key(s)
        used[key] = used.get(key, 0) + 1
        prev = key
    for _, _, s in order:
        if s.get("type") == "compare":                                   # the giant slot is for numbers, not words
            for side in ("left", "right"):
                sd = s.get(side) or {}
                v = str(sd.get("value") or "")
                if len(v) > 8 and not any(ch.isdigit() for ch in v):
                    sd["title"], sd["value"] = f"{v} {sd.get('title', '')}".strip(), ""
        if s.get("type") == "stat" and s.get("style") == "ring" and str(s.get("suffix", "")).strip() != "%" and not s.get("max"):
            s["style"] = "giant"
        if str(s.get("kicker", "")).strip().lower() in ("cold open", "intro", "introduction", "hook", "outro", "section", "chapter"):
            s.pop("kicker", None)
    # transitions: cuts dominate, no repeated flourish, one flash per section max
    gi = 0
    last = "cut"
    for si, sec in enumerate(script["sections"]):
        flashes = 0
        for bi in range(len(sec["beats"])):
            e = plan["beats"][str(gi)]
            tr = e.get("transition") if e.get("transition") in TRANSITIONS else "cut"
            if tr == "flash":
                flashes += 1
                if flashes > 1:
                    tr = "cut"
            if tr != "cut" and tr == last:
                tr = "cut"
            if bi == 0 and si > 0:
                tr = "dip" if si % 2 else "zoom"           # chapter openers (the chapter card follows)
            e["transition"] = tr
            last = tr
            gi += 1
    # cold open must open on real, cinematic imagery
    first = plan["beats"].get("0", {}).get("shots", [])
    if first and first[0].get("type") == "media" and first[0].get("frame") == "full" and not first[0].get("lock"):
        first[0]["frame"] = "letterbox"
    return plan


def stats(plan: dict) -> dict:
    keys: dict = {}
    for e in plan["beats"].values():
        for s in e["shots"]:
            keys[_key(s)] = keys.get(_key(s), 0) + 1
    return dict(sorted(keys.items(), key=lambda kv: -kv[1]))


def resolve_document(s: dict, sources: list[dict]) -> dict:
    """Fill a document shot from the real source list (never invented)."""
    i = s.get("src")
    src = sources[i] if isinstance(i, int) and 0 <= i < len(sources) else None
    if not src:
        return {"type": "kinetic", "style": "marker", "text": s.get("highlight") or "", "accentWords": []}
    url = src.get("url", "")
    title = (src.get("source") or "").split(";")[0].strip()
    title = re.sub(r"^[^,']+,\s*", "", title) if "'" in title or '"' in title else title
    return {**s, "source": _src_label(src), "title": title.strip(" '\"")[:110] or _src_label(src),
            "url": (_domain(url) + urlparse(url).path)[:60] if url else "", "date": s.get("date", ""),
            "highlight": (s.get("highlight") or src.get("claim", ""))[:170]}
