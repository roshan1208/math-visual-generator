"""Per-episode look: the series brand stays fixed (name, layout, voice, end screen); colour, type, texture, motion, chapter
cards, HUD, title sting, transitions, shot emphasis, cold-open format and music bed change from episode to episode.

The choice is seeded by the episode id (re-renders reproduce it) and steered away from the last few episodes' looks via a
shared history (library/looks.json), so consecutive uploads never wear the same template.
"""
from __future__ import annotations

import hashlib
import json
import random
import subprocess
import threading
from datetime import datetime
from pathlib import Path

from reel_generator import library as L

AXES = {
    "palette": ["classic", "ember", "glacier", "signal", "aurora", "solar", "radar"],
    "fonts": ["classic", "grotesk", "condensed", "archivo", "jakarta"],
    "bg": ["nebula", "blueprint", "topo", "scan", "film"],
    "text": ["rise", "slam", "clip", "track"],
    "chapter": ["numeral", "band", "slate", "side"],
    "hud": ["panel", "bracket", "line", "pill"],
    "title": ["sweep", "type", "split", "iris"],
    "trans": ["classic", "glide", "punch", "archival", "data"],
    "lean": ["archive", "data", "maps", "story", "mechanism"],
    "cold": ["mid_scene", "startling_fact", "ticking_clock", "what_if", "contradiction"],
}
CLASSIC = {"palette": "classic", "fonts": "classic", "bg": "nebula", "text": "rise", "chapter": "numeral", "hud": "panel",
           "title": "sweep", "trans": "classic"}

# director transition vocabulary -> this episode's vocabulary (cut always stays a cut)
TRANS_PACKS = {
    "classic": {},
    "glide": {"whip": "blur", "wipe": "iris", "flash": "dip"},
    "punch": {"fade": "slide", "blur": "whip", "wipe": "slide"},
    "archival": {"whip": "burn", "flash": "burn", "wipe": "fade", "blur": "fade", "zoom": "dip"},
    "data": {"whip": "glitch", "flash": "glitch", "blur": "slide", "dip": "wipe"},
}

LEANS = {
    "archive": "document, quote, timeline, media monitor, media polaroid",
    "data": "chart, scale, stat compare, stat giant, compare",
    "maps": "map, timeline, media window, space",
    "story": "kinetic reveal, quote, media letterbox, montage",
    "mechanism": "diagram, list, kinetic type, compare",
}

COLD_OPENS = {
    "mid_scene": "drop the viewer into the most dramatic real moment of the story, present tense, as if it is happening now",
    "startling_fact": "open on the single most startling verified number or fact, then immediately complicate it",
    "ticking_clock": "open on a deadline or countdown from the real story (time, distance, power, fuel running out)",
    "what_if": "open on the concrete consequence that almost happened (a verified near-miss), then reveal it was real",
    "contradiction": "open on two true facts that seem impossible together, and promise to resolve the contradiction",
}

HISTORY = L.ROOT / "looks.json"
_LOCK = threading.Lock()
# finished episodes rendered before looks existed: recorded so new episodes steer away from the classic template
_SEED_CLASSIC = ["voyager-1-and-the-one-light-day-milestone-how-a-spacecraft", "the-only-antenna-on-earth-that-can-talk-to-voyager-2"]


def _history() -> list[dict]:
    if HISTORY.exists():
        try:
            return json.loads(HISTORY.read_text(encoding="utf-8"))
        except Exception:
            pass
    return [{"video": v, "look": dict(CLASSIC), "at": "2026-12-05"} for v in _SEED_CLASSIC]


def _save_history(h: list[dict]):
    HISTORY.parent.mkdir(parents=True, exist_ok=True)
    HISTORY.write_text(json.dumps(h, indent=1), encoding="utf-8")


def _music_tracks(music_dir: Path) -> list[str]:
    """Calm, narration-friendly beds only (spectral centroid < 1800 Hz); profiled once and cached."""
    cache = L.ROOT / "music_profile.json"
    prof = json.loads(cache.read_text(encoding="utf-8")) if cache.exists() else {}
    tracks = sorted(p for p in music_dir.glob("*") if p.suffix.lower() in (".mp3", ".wav", ".m4a")) if music_dir.exists() else []
    changed = False
    for p in tracks:
        if p.name in prof:
            continue
        try:
            import numpy as np

            from reel_generator import broll
            r = subprocess.run([broll._ffmpeg(), "-loglevel", "error", "-ss", "20", "-t", "60", "-i", str(p), "-ac", "1", "-ar", "22050",
                                "-f", "f32le", "-"], capture_output=True, timeout=120)
            x = np.frombuffer(r.stdout, np.float32)
            fr = x[: len(x) // 2048 * 2048].reshape(-1, 2048)
            S = np.abs(np.fft.rfft(fr * np.hanning(2048), axis=1))
            prof[p.name] = float((S * np.fft.rfftfreq(2048, 1 / 22050)).sum() / S.sum())
        except Exception:
            prof[p.name] = 9999.0
        changed = True
    if changed:
        cache.write_text(json.dumps(prof, indent=1), encoding="utf-8")
    return [p.name for p in tracks if prof.get(p.name, 9999) < 1800]


def choose(video_id: str, work: Path, music_dir: Path | None = None, log=print) -> dict:
    """The episode's look (cached in work/look.json; recorded in the shared history)."""
    path = work / "look.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    with _LOCK:
        hist = [h for h in _history() if h.get("video") != video_id]
        recent = [h["look"] for h in hist[-3:]]
        rng = random.Random(int(hashlib.md5(video_id.encode()).hexdigest()[:8], 16))
        look: dict = {"id": video_id}
        for axis, opts in AXES.items():
            avoid = {r.get(axis) for r in (recent if len(opts) >= 5 else recent[-2:])}
            order = rng.sample(opts, len(opts))
            look[axis] = next((o for o in order if o not in avoid), order[0])
        if music_dir is not None:
            tracks = _music_tracks(music_dir)
            if tracks:
                last = recent[-1].get("music") if recent else None
                order = rng.sample(tracks, len(tracks))
                look["music"] = next((t for t in order if t != last), order[0])
        look["wash"] = 0.0 if look["palette"] == "classic" else 0.09
        look["grain"] = {"film": 0.085, "scan": 0.05}.get(look["bg"], 0.055)
        hist.append({"video": video_id, "look": look, "at": datetime.now().isoformat(timespec="seconds")})
        _save_history(hist)
    work.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(look, indent=1), encoding="utf-8")
    log(f"  look: {', '.join(f'{k}={v}' for k, v in look.items() if k not in ('id', 'wash', 'grain'))}")
    return look


def studio_look(look: dict | None) -> dict | None:
    """The part of the look the Remotion studio reads (timeline.json 'look')."""
    if not look:
        return None
    return {k: look[k] for k in ("id", "palette", "fonts", "bg", "text", "chapter", "hud", "title", "wash", "grain") if k in look}


def remap(tr: str, look: dict | None) -> str:
    if not look or not tr or tr == "cut":
        return tr
    return TRANS_PACKS.get(look.get("trans", "classic"), {}).get(tr, tr)


def favour_hint(look: dict | None) -> str:
    return f"; this episode leans on: {LEANS[look['lean']]}" if look and look.get("lean") in LEANS else ""


def cold_open_hint(topic: str) -> str:
    """Cold-open format for a new script: seeded by topic, never the same as the previous episode's."""
    hist = _history()
    last = hist[-1]["look"].get("cold") if hist else None
    rng = random.Random(int(hashlib.md5(topic.encode()).hexdigest()[:8], 16))
    order = rng.sample(list(COLD_OPENS), len(COLD_OPENS))
    k = next((o for o in order if o != last), order[0])
    return COLD_OPENS[k]
