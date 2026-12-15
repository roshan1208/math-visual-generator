"""Every video in the series must look, sound and move differently. This assigns each new video a unique identity
from curated menus, avoiding what earlier videos used, and checks a finished script.json against the others.

  python core/identity.py assign videos/<name>     # writes videos/<name>/identity.json (the brief + a script patch)
  python core/identity.py apply videos/<name>      # merges the patch into script.json (keeps sections etc.)
  python core/identity.py check videos/<name>      # fails if the video is too close to any registered one
  python core/identity.py register videos/<name>   # records the finished video in videos/identities.json

For each axis it picks among the least-used options, never the option the previous video used, so the series
stays varied without anyone keeping track by hand.
"""
from __future__ import annotations

import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "videos" / "identities.json"

# ---------------- menus ----------------
PALETTES = {  # BG, INK, DIM, GRID, AXIS, accent (AMBER slot), ICE, ROSE, LIME, gradient inner/outer, light?
    "midnight": ("#0B0E14", "#ECE8E1", "#6F7889", "#1A2230", "#3A4558", "#FFB13B", "#7FD8FF", "#FF5D73", "#B5E86A", [22, 27, 38], [6, 7, 11], False),
    "felt": ("#0A2219", "#F4EBDD", "#86A898", "#123528", "#2E5A47", "#E9C46A", "#8FD3C1", "#D9534F", "#A7D676", [24, 78, 57], [4, 20, 14], False),
    "navy_cyan": ("#0B1220", "#E8ECF4", "#7F8BA3", "#16213A", "#2A3A5C", "#4FD1FF", "#9FB7FF", "#FF6B8B", "#B5F06A", [20, 32, 58], [5, 8, 16], False),
    "ember": ("#120C0A", "#F3E9E1", "#9C8578", "#241812", "#4A3226", "#FF8A3D", "#FFD08A", "#E2483D", "#C9D66B", [40, 23, 16], [8, 5, 4], False),
    "plum": ("#160C1C", "#F2E8F5", "#9A87A6", "#26162F", "#4A2E5A", "#FF5FA8", "#B49BFF", "#FF8E6B", "#8CE7C4", [42, 20, 54], [9, 4, 12], False),
    "mono_red": ("#0A0A0A", "#F5F5F5", "#8A8A8A", "#1A1A1A", "#333333", "#FF3B30", "#D9D9D9", "#FF3B30", "#FFFFFF", [28, 28, 28], [4, 4, 4], False),
    "slate_lime": ("#101418", "#E6EAED", "#7D8A94", "#1B2229", "#33404B", "#C6F432", "#6FD3FF", "#FF6B5B", "#C6F432", [30, 38, 46], [7, 9, 11], False),
    "indigo": ("#0B0A1F", "#ECEBFF", "#8C89B8", "#17153A", "#2E2A66", "#FFC857", "#7FE7FF", "#FF5D8F", "#9BF6B0", [28, 24, 74], [5, 4, 14], False),
    "paper": ("#EDE6D8", "#1E1B16", "#7A7163", "#DCD3C2", "#B9AE99", "#C2410C", "#0F766E", "#B91C1C", "#4D7C0F", [246, 240, 228], [212, 202, 184], True),
}
TEXTURES = ["plain", "felt", "mottled", "paper", "grid", "lines", "stars"]
FONT_PAIRS = [  # (math/title font, number font): installed Windows families
    ("Cambria", "Consolas"), ("Palatino Linotype", "Bahnschrift"), ("Georgia", "Segoe UI Semibold"),
    ("Century Gothic", "Century Gothic"), ("Rockwell", "Consolas"), ("Garamond", "Gill Sans MT"),
    ("Constantia", "Corbel"), ("Bodoni MT", "Franklin Gothic Medium"), ("Book Antiqua", "Lucida Sans Unicode"),
    ("Candara", "Candara"), ("Baskerville Old Face", "Tahoma"),
]
CAPTIONS = {  # name: (captions dict, font files in C:/Windows/Fonts); sizes ≥ 46 for phone viewing (2026-12-14)
    "segoe": ({"font": "Segoe UI Semibold", "size": 52, "pop": 112}, ["seguisb.ttf"]),
    "trebuchet_caps": ({"font": "Trebuchet MS", "bold": -1, "size": 50, "upper": True, "spacing": 1.5, "pop": 112}, ["trebucbd.ttf", "trebuc.ttf"]),
    "calibri_box": ({"font": "Calibri", "bold": -1, "size": 50, "box": True, "pop": 108, "rise": 18, "outline_w": 6}, ["calibrib.ttf", "calibri.ttf"]),
    "impact_punch": ({"font": "Impact", "size": 60, "upper": True, "spacing": 1.0, "pop": 125, "pop_ms": 120, "outline_w": 4.2}, ["impact.ttf"]),
    "georgia_soft": ({"font": "Georgia", "size": 50, "pop": 105, "fade_in": 160, "rise": 12, "shadow": 2.2}, ["georgia.ttf", "georgiab.ttf"]),
    "gothic_wide": ({"font": "Century Gothic", "bold": -1, "size": 50, "upper": True, "spacing": 2.5, "pop": 110}, ["GOTHICB.TTF", "GOTHIC.TTF"]),
    "franklin": ({"font": "Franklin Gothic Medium", "size": 56, "pop": 118, "rise": 10}, ["framd.ttf"]),
    "inkfree_hand": ({"font": "Ink Free", "size": 58, "pop": 115, "fade_in": 120}, ["Inkfree.ttf"]),
    "verdana_box_caps": ({"font": "Verdana", "bold": -1, "size": 46, "upper": True, "box": True, "pop": 106, "outline_w": 7}, ["verdanab.ttf"]),
    "rockwell_caps": ({"font": "Rockwell", "bold": -1, "size": 50, "upper": True, "spacing": 1.0, "pop": 114}, ["ROCKB.TTF", "ROCK.TTF"]),
}
TRANSITIONS = ["wipe", "wipe_up", "shutter", "iris", "dip", "none"]
CAMERA = {
    "locked": "Composed, mostly still frames like an editorial illustration: drift 0, a move only at act changes, "
              "cuts instead of glides. Let the objects do the moving.",
    "breathing": "Slow handheld life: drift 1.0, gentle creeps toward what is named, wide when the layout grows.",
    "kinetic": "Energetic: drift 0.6, quick push-ins (dur 0.4-0.6) on every new idea, punches on hits.",
    "travelling": "Lay the story out on one wide canvas and let the camera travel across it from idea to idea "
                  "(long lateral pans); each section is a place you arrive at.",
    "scale_journey": "One continuous zoom through scale (micro to cosmic or back); the zoom IS the explanation.",
}
DRIFT = {"locked": 0.0, "breathing": 1.0, "kinetic": 0.6, "travelling": 0.5, "scale_journey": 0.4}
HITS = {
    "sparks": "hit(): flash + ring + sparks + punch on the drop/hit words.",
    "light": "hit(sparks=False): a soft flash and ring only; calm and premium.",
    "ring": "hit(sparks=False, flash=False): crisp shockwave rings only, plus punch.",
    "flash": "hit(sparks=False, ring=False): a bloom of light and a shake; no geometry.",
}
STRUCTURE = ["classic", "classic_cold_open", "steady"]
OPENINGS = [
    "Payoff-first cold open: show the impossible end image for 2 s, then snap back to the start.",
    "A question typed on screen word by word, then answered by an object appearing.",
    "An object already in motion at frame 0 (falling, spinning, racing); the narration catches up.",
    "An extreme close-up of a detail that pulls out to reveal what it is.",
    "A counter racing upward from frame 0, stopping on the shocking number.",
    "The common wrong answer shown first and stamped wrong, then the real one.",
]
ENDINGS = [
    "Seamless loop: the last frame is the first frame.",
    "Pull out to reveal the whole picture the video was built on, then hold.",
    "Callback: the opening object returns, transformed by what we learned.",
    "Freeze on the payoff number/image with a one-line title card that fades to the background.",
]
GRADES = [
    {"bloom": 0.55, "threshold": 0.38, "vignette": 0.5, "grain": 4, "eq": ""},
    {"bloom": 0.22, "threshold": 0.62, "vignette": 0.62, "grain": 6, "eq": "eq=saturation=1.06"},
    {"bloom": 0.35, "threshold": 0.5, "vignette": 0.35, "grain": 2, "eq": "eq=contrast=1.05"},
    {"bloom": 0.7, "threshold": 0.32, "vignette": 0.7, "grain": 3, "eq": "eq=saturation=1.12"},
    {"bloom": 0.15, "threshold": 0.7, "vignette": 0.25, "grain": 8, "eq": "eq=saturation=0.9"},
]
VOICES = ["kokoro:am_michael", "kokoro:af_heart"]  # the user's choice: the channel's two narrators, alternating
STORY = ["scale_ladder", "escalating_challenge", "mystery", "myth_buster", "guess_first", "thought_experiment", "race"]
NARRATION = ["awe", "curious_friend", "deadpan", "storyteller", "coach"]  # see videos/cards/SCRIPT_CARD.md
TRAILERS = ["stack", "poster", "under"]  # vertical trailer layouts, see core/trailer.py
AXES = ["palette", "texture", "fonts", "captions", "transition", "camera", "hits", "structure", "opening", "ending",
        "grade", "story", "narration", "voice", "music", "trailer"]
COMPARED = [a for a in AXES if a != "voice"]  # two narrators by design: sharing a voice isn't sameness
TOO_CLOSE = 4  # sharing more than this many compared axes with any earlier video fails the check

# Channel-level gates (YouTube judges a whole channel for "generic or repetitive" content, so sameness is
# measured across the series, not just video to video).
VISIBLE = ["palette", "fonts", "captions", "story", "opening", "ending", "narration", "music", "trailer"]
MUSIC_GAP = 10      # a track returns only after this many other videos
SHARED_5GRAMS = 5   # this many identical 5-word phrases with one earlier script = reused wording (fails)
STOCK_IN = 2        # a 4-word phrase already in this many earlier scripts = a catchphrase forming (warns)


def load_registry() -> dict:
    return json.loads(REGISTRY.read_text(encoding="utf-8")) if REGISTRY.exists() else {}


def options(axis: str) -> list:
    return {
        "palette": list(PALETTES), "texture": TEXTURES, "fonts": [f"{a} / {b}" for a, b in FONT_PAIRS],
        "captions": list(CAPTIONS), "transition": TRANSITIONS, "camera": list(CAMERA), "hits": list(HITS),
        "structure": STRUCTURE, "opening": list(range(len(OPENINGS))), "ending": list(range(len(ENDINGS))),
        "grade": list(range(len(GRADES))), "voice": VOICES, "story": STORY, "narration": NARRATION,
        "trailer": TRAILERS,
        "music": sorted(p.name for p in (ROOT / "music").iterdir() if p.suffix.lower() in (".mp3", ".wav", ".m4a")),
    }[axis]


def pending(reg: dict, name: str) -> dict:
    """Identities assigned to other videos that aren't registered yet (built in parallel chats)."""
    out = {}
    for ij in sorted((ROOT / "videos").glob("*/identity.json"), key=lambda p: p.stat().st_mtime):
        v = ij.parent.name
        if v != name and v not in reg:
            out[v] = json.loads(ij.read_text(encoding="utf-8"))["identity"]
    return out


def pick(axis: str, reg: dict, name: str, rng: random.Random):
    used = [v.get(axis) for k, v in reg.items() if k != name]
    last = used[-1] if used else None
    opts = options(axis)
    if not opts:
        return None
    counts = {o: used.count(o) for o in opts}
    pool = [o for o in opts if o != last] or opts
    if axis == "music":  # prefer a track not heard in the last MUSIC_GAP videos
        pool = [o for o in pool if o not in used[-MUSIC_GAP:]] or pool
    low = min(counts[o] for o in pool)
    return rng.choice([o for o in pool if counts[o] == low])


def assign(video: Path):
    reg, name = load_registry(), video.name
    reg = {k: v for k, v in reg.items() if k != name} | pending(reg, name)  # registered + in progress elsewhere
    rng = random.Random(name)
    ident = {a: pick(a, reg, name, rng) for a in AXES}
    if PALETTES[ident["palette"]][11] and ident["texture"] not in ("paper", "grid", "plain"):
        ident["texture"] = rng.choice(["paper", "grid", "plain"])  # felt/mottled/lines look dirty on a light ground
    if ident["music"] is not None and ident["music"] in [v.get("music") for v in reg.values()][-MUSIC_GAP:]:
        print(f"WARNING: every track in music/ was heard in the last {MUSIC_GAP} videos; add new tracks "
              "(YouTube Studio > Audio Library is monetization-safe).")
    pal = PALETTES[ident["palette"]]
    keys = ["BG", "INK", "DIM", "GRID", "AXIS", "AMBER", "ICE", "ROSE", "LIME"]
    math_font, mono_font = ident["fonts"].split(" / ")
    cap, files = CAPTIONS[ident["captions"]]
    cap = dict(cap)
    light = pal[11]
    cap.setdefault("highlight", pal[5])
    cap.setdefault("color", "#FFFFFF" if light else pal[1])
    cap.setdefault("outline", "#111111" if light else pal[0])
    if rng.random() < 0.5:
        cap["num_color"] = pal[6]
    style = {"palette": dict(zip(keys, pal[:9])), "math_font": math_font, "mono_font": mono_font,
             "bg_texture": ident["texture"], "bg_inner": pal[9], "bg_outer": pal[10],
             "bg_center": [round(rng.uniform(0.4, 0.6), 2), round(rng.uniform(0.38, 0.5), 2)],
             "bg_spread": round(rng.uniform(0.7, 0.95), 2), "dust": ident["texture"] in ("plain", "mottled") and not light,
             "camera_drift": DRIFT[ident["camera"]],
             "bg_grid": [max(4, int(pal[3][i:i + 2], 16) - int(pal[0][i:i + 2], 16)) * (-1 if light else 1) for i in (1, 3, 5)]}
    if ident["transition"] != "none":
        style["transition"] = ident["transition"]
    patch = {"voice": ident["voice"], "style": style, "grade": GRADES[ident["grade"]], "captions": cap,
             "caption_font_files": [f"C:/Windows/Fonts/{f}" for f in files]}
    if ident["music"]:
        patch["music"] = f"../../music/{ident['music']}"
    if ident["structure"] == "steady":
        patch["structure"] = "steady"
    patch["trailer"] = {"layout": ident["trailer"]}
    brief = {
        "camera": CAMERA[ident["camera"]], "hits": HITS[ident["hits"]],
        "transitions": "Hard cuts only, motivated by motion (match cuts)." if ident["transition"] == "none"
        else f"Default transition: {ident['transition']} (2-4 per video).",
        "structure": {"classic": "Classic solver: pre-drop → drop → suspense → reveal → finale.",
                      "classic_cold_open": "Classic solver with song.cold_open: the voice alone until the anchor word.",
                      "steady": 'Steady solver ("structure": "steady"): hit words land on bar cuts.'}[ident["structure"]],
        "opening": OPENINGS[ident["opening"]], "ending": ENDINGS[ident["ending"]],
        "story": f"Story shape: {ident['story']}. Narration style: {ident['narration']}. Both are defined in "
                 "videos/cards/SCRIPT_CARD.md; apply them on top of the guide's spine, and pass its script gate.",
        "light_palette": "Light background: shadows read well, glow is weak, so use lit() sparingly and dark text."
        if light else "",
        "also": "Invent a central visual device unique to this topic; check SERIES.md and the earlier scene.py files "
                "so no device repeats.",
    }
    out = {"identity": ident, "brief": brief, "script_patch": patch}
    (video / "identity.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({"identity": ident, "brief": brief}, indent=1, ensure_ascii=False))
    print(f"wrote {video / 'identity.json'}  (next: write script.json, then `identity.py apply`)")


def apply(video: Path):
    ident = json.loads((video / "identity.json").read_text(encoding="utf-8"))
    sp = video / "script.json"
    script = json.loads(sp.read_text(encoding="utf-8")) if sp.exists() else {}
    for k, v in ident["script_patch"].items():
        if isinstance(v, dict) and isinstance(script.get(k), dict):
            script[k] = {**script[k], **v}
        else:
            script[k] = v
    sp.write_text(json.dumps(script, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"applied identity to {sp}")


def describe(video: Path) -> dict:
    """The identity a video actually has, read from its script.json (+ identity.json for the non-script axes)."""
    s = json.loads((video / "script.json").read_text(encoding="utf-8"))
    st = s.get("style", {})
    pal = st.get("palette", {})
    pal_name = next((k for k, v in PALETTES.items() if v[0].lower() == pal.get("BG", "#0B0E14").lower()), pal.get("BG", "midnight"))
    d = {"palette": pal_name, "texture": st.get("bg_texture", "plain"),
         "fonts": f"{st.get('math_font', 'Cambria')} / {st.get('mono_font', 'Consolas')}",
         "captions": s.get("captions", {}).get("font", "Segoe UI Semibold"),
         "transition": st.get("transition", "none"),
         "structure": s.get("structure", "classic_cold_open" if s.get("song", {}).get("cold_open") else "classic"),
         "grade": next((i for i, g in enumerate(GRADES) if g == s.get("grade", GRADES[0])), json.dumps(s.get("grade"))),
         "voice": s.get("voice"),
         "music": Path(s.get("music", "")).name,
         "trailer": s.get("trailer", {}).get("layout")}
    ij = video / "identity.json"
    if ij.exists():
        for a in ("camera", "hits", "opening", "ending", "story", "narration"):
            d[a] = json.loads(ij.read_text(encoding="utf-8"))["identity"].get(a)
    if d["captions"]:  # compare caption presets by font
        d["captions"] = next((k for k, (c, _) in CAPTIONS.items() if c["font"] == d["captions"]), d["captions"])
    return d


def check(video: Path) -> bool:
    reg, me = load_registry(), describe(video)
    ok = True
    for name, other in reg.items():
        if name == video.name:
            continue
        same = [a for a in COMPARED if me.get(a) is not None and me.get(a) == other.get(a)]
        flag = "TOO CLOSE" if len(same) > TOO_CLOSE else "ok"
        ok &= flag == "ok"
        print(f"{flag:9s} vs {name:16s} shares {len(same):2d}: {', '.join(same)}")
    ok &= series(video, reg, me)
    print("IDENTITY OK" if ok else "IDENTITY TOO SIMILAR: fix the lines above (see identity.json)")
    return ok


def script_words(video: Path) -> list[str]:
    s = json.loads((video / "script.json").read_text(encoding="utf-8"))
    t = " ".join(x.get("text", "") for x in s.get("sections", []))
    return re.findall(r"[a-z0-9']+", re.sub(r"\[\d*\.?\d+\]", " ", t).replace("*", "").lower())


def grams(ws: list[str], n: int) -> set:
    return {tuple(ws[i:i + n]) for i in range(len(ws) - n + 1)}


def series(video: Path, reg: dict, me: dict) -> bool:
    """Sameness across the channel: three in a row, a recent track, reused wording, catchphrases.

    Run it right after `apply`, when a fix costs a few words or one axis. Once the video is rendered, problems are
    only reported (as notes for the next video): re-rendering a finished video to dodge a repeat would trade quality
    for variety, and quality comes first."""
    rendered = (video / "build" / "render" / "silent.mp4").exists()
    bad = "NOTE    " if rendered else "FAIL    "
    ok = True
    order = [n for n in reg if n != video.name]
    for a in VISIBLE:
        if me.get(a) is not None and len(order) >= 2 and all(reg[n].get(a) == me[a] for n in order[-2:]):
            print(f"{bad} {a} '{me[a]}' would be the third video in a row with it")
            ok = rendered and ok
    if me.get("structure") and len(order) >= 2 and all(reg[n].get("structure") == me["structure"] for n in order[-2:]):
        print(f"NOTE     structure '{me['structure']}' is the third in a row: fine if the topic needs it")
    recent = [n for n in order[-MUSIC_GAP:] if reg[n].get("music") == me.get("music")]
    if me.get("music") and recent:  # never fails: the menu is the user's to grow, and a good track beats a new one
        print(f"WARNING  music '{me['music']}' was used by {recent[-1]} (within the last {MUSIC_GAP} videos); "
              "add new tracks to music/ (YouTube Studio > Audio Library is monetization-safe)")
    if not (video / "script.json").exists():
        return ok
    mine = script_words(video)
    m5, edges, stock = grams(mine, 5), grams(mine[:80], 5) | grams(mine[-80:], 5), {}
    for n in order:
        if not (ROOT / "videos" / n / "script.json").exists():
            continue
        ws = script_words(ROOT / "videos" / n)
        g5 = grams(ws, 5)
        shared = m5 & g5
        if len(shared) >= SHARED_5GRAMS:
            print(f"{bad} wording reused from {n}: " + "; ".join(" ".join(g) for g in list(shared)[:5]))
            ok = rendered and ok
        for g in edges & g5:  # openings and closings are where a template shows
            stock.setdefault(g, []).append(n)
    for g, ns in stock.items():
        if len(ns) >= STOCK_IN:
            print(f"WARNING  catchphrase forming in the opening/closing: '{' '.join(g)}' (also in {', '.join(ns)}); "
                  "reword it if it costs nothing")
    return ok


def register(video: Path):
    reg = load_registry()
    reg.pop(video.name, None)  # a rebuild moves to the end: "the previous video" is the latest one finished
    reg[video.name] = describe(video)
    REGISTRY.write_text(json.dumps(reg, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"registered {video.name}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    cmd, path = sys.argv[1], Path(sys.argv[2]).resolve()
    if cmd == "check":
        sys.exit(0 if check(path) else 1)
    {"assign": assign, "apply": apply, "register": register}[cmd](path)
