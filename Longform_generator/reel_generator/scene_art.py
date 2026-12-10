"""Art director: Claude designs and codes a bespoke scene for every line of narration.

Why: fixed templates can't illustrate arbitrary topics, which is what made the
output feel generic. The reference film that looked right was hand-built: one
purpose-made visual metaphor per narration line. This module automates that —
one `claude -p` call per scene writes `def draw(K, t, u)` against the drawing
kit in scene_kit.py, the code is validated by rendering frames, errors are fed
back for repair, and only if that fails does the caller fall back to a template.
Generated code is saved to output/<run>/scenes/scene_XX.py so it can be
inspected, hand-edited, and reused (delete a file to regenerate that scene).
"""
from __future__ import annotations

import re
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from reel_generator import scene_kit
from reel_generator.procedural import resolve_palette
from reel_generator.script_gen import Script, _call_claude_code
from reel_generator.scene_parts import PARTS_DOC
from reel_generator.scene_templates import TEMPLATE_DOC, TEMPLATE_NAMES

MAX_REPAIRS = 2

KIT_DOC = '''
You write ONE Python function: `def draw(K, t, u):` (helper functions at top level are fine).
t = seconds into the scene, u = t / scene_duration (0..1). It is called for every frame onto a
1080x1920 portrait canvas that already has a navy background and faint drifting dots. No imports
(math, random, np are available). Everything must be a pure function of t/u (no state between frames).

COORDINATES: pixels, origin top-left. K.W=1080, K.H=1920, K.CX=540, K.CY=780 (hero centre).
SAFE ZONE: keep the hero between y=300 and y=1280. A label pill sits at y~190 above; burned-in
captions occupy y~1300-1500; bottom 250px and right 130px edge (y>1100) are covered by app UI.

COLOURS (names or RGB tuples): 'accent' (warm amber, THE one highlight), 'blue', 'text' (cream), 'dim'
(muted), 'bg', 'panel', 'border'. K.mix(c1, c2, f) blends two RGB colours; K.accent/K.blue/K.cream/K.dim/K.bg are RGB tuples.

MATH: K.ease(x) smoothstep, K.ease_out(x), K.ease_back(x) (overshoot pop), K.clamp(x,a,b), K.lerp(a,b,f),
K.step(u, a, b) -> eased 0..1 between u=a and u=b (use for staggered entrances), K.pulse(t, hz) -> 0..1 sine,
K.rng(salt) -> seeded random.Random.

DRAW (every call takes alpha=0..1 for fades):
K.rect(x0,y0,x1,y1, fill=, outline=, width=, radius=, alpha=)      K.circle(x,y,r, fill=, outline=, width=, alpha=)
K.line(x0,y0,x1,y1, color=, width=, alpha=)   K.arrow(x0,y0,x1,y1, color=, width=, alpha=)   K.poly(points, fill=, outline=, alpha=)
K.glow(x,y,radius, color='accent', alpha=0.5)   K.sphere(x,y,r)  (glowing orb)
K.gradient_rect(x0,y0,x1,y1, top_colour, bottom_colour, radius=24, alpha=1)  glossy dimensional card (use instead of flat fills)
K.card(cx,cy,w,h, title=None, alpha=1) -> (x0,y0,x1,y1)   (rounded panel centred at cx,cy)
K.text(s, x, y, size=56, color=None, alpha=1, anchor='mm', bold=True, mono=False)   `*word*` inside s is drawn in accent
K.paragraph(s, x, y, size, max_w=900, alpha=1)  wrapped centred block      K.pill(s, x, y, size=34)  outlined label
K.typed(s, x, y, start=0.0, cps=14, size=72)    letters appear one by one, newest glows (the signature motif)
K.icon(name, x, y, size=160, color='text', alpha=1, fill=None) with name in: person chat doc search gear lock heart star
    check cross bolt globe book database chip clock cloud phone eye
''' + PARTS_DOC

EXAMPLE = '''
# Narration: "You ask a chatbot something. It answers instantly, with total confidence. But is it true?"
# Metaphor: a phone chat where a confident accent reply lands, then a FALSE stamp slams over it.
def draw(K, t, u):
    K.rays(K.CX, K.CY, t=t)                                   # layer 1: cinematic backdrop
    sx0, sy0, sx1, sy1 = K.phone(K.CX, K.CY, w=520, glow=K.step(u, 0.0, 0.2))   # layer 2: hero device
    K.bubble(K.CX + 60, K.CY - 170, 340, 110, "Is it true?", side="right", p=K.step(u, 0.08, 0.26))
    K.bubble(K.CX - 40, K.CY + 10, 400, 130, "Absolutely!", side="left", hot=True, p=K.step(u, 0.30, 0.48))
    K.tag("100% sure", K.CX, K.CY + 140, hot=False, p=K.step(u, 0.42, 0.58))
    K.node(170, 420, "AI", "chip", r=80, hot=True, p=K.step(u, 0.15, 0.35))   # layer 3: supporting objects
    K.doc(900, 1040, 250, 330, angle=8, mark="flag", seed=2, alpha=K.step(u, 0.5, 0.65))
    K.stamp("FALSE", K.CX, K.CY + 320, angle=-12, size=110, p=K.step(u, 0.70, 0.82))   # payoff beat
'''

RULES = '''
ART DIRECTION (the difference between "template" and "crafted"):
0. BUILD WITH THE POLISHED PARTS (phone, window, bubble, doc, stamp, bars, network, node, link, crowd, magnifier,
   tag, rays...) — they are hand-designed and look professional. Use raw rect/circle only for glue. Compose 5-10 parts.
1. Pick ONE concrete visual METAPHOR that a viewer SEES while hearing this line — an object, a diagram, a scene
   (a phone, a stack of documents, a scale tipping, a funnel, a map, a conveyor, a crowd of icons, a clock, a
   brain of nodes...). Make it specific to the narration, not a generic abstract. Write it as a 2-line comment first.
2. BIG and bold: the visual must span >=60% of the screen width AND >=45% of the hero zone's height (it is
   validated and rejected otherwise). Icons 200-340px, cards 700px+ wide, text 52px+ (smaller is auto-enlarged), strokes 6px+.
   Never leave the middle empty; never draw tiny scattered details as the main event.
3. MOTION on three layers: (a) soft background glow/orbiting particles, (b) hero elements entering on STAGGERED
   beats timed to the narration order using K.step / K.ease_back, (c) constant idle life (pulse, drift, orbit,
   shimmer) so no frame is static. Something must already be visible at u=0.
4. ONE accent focal point: use 'accent' only for the single key idea; everything else cream/blue/dim.
5. Words on screen: at most ~6, as *accent*-marked key phrases or a typed line; the narration is spoken and
   captioned elsewhere — do NOT transcribe it. Prefer icons/shapes/diagrams over text.
6. Keep elements inside x=60..1020. Respect the safe zone. Loops over <= ~150 elements (speed matters).
7. Layered depth: draw back-to-front (glow, shapes, then text). Use alpha for fades; ease everything.
8. DEPTH & POLISH: avoid flat dark fills. Put a K.glow behind the hero, use K.gradient_rect for cards/objects, give
   the accent element a glow, layer 2-3 depths. Soft drop shadows and a cinematic bloom are added automatically.
9. Use K.rng(salt) for randomness (deterministic); never use time-dependent or global state.
10. RICHNESS: 12-40 purposeful elements across 3 depth layers (supporting objects, connecting lines/arrows, small
    icons, labels on objects), filling the full hero zone top-to-bottom. One big hero + 2-3 supporting objects that
    enter on later beats, ending on a payoff frame different from the opening (a flip, reveal, break or transformation).
'''


def build_prompt(script: Script, idx: int, duration: float, role: str) -> str:
    scene = script.scenes[idx]
    prev_n = script.scenes[idx - 1].narration_text if idx > 0 else "(none — this is the first scene)"
    next_n = script.scenes[idx + 1].narration_text if idx + 1 < len(script.scenes) else "(none — last scene)"
    hint = scene.animation.template if scene.animation else ""
    return (
        "You are the motion-graphics art director for a viral vertical short. Design and code ONE scene.\n\n"
        f"VIDEO TITLE: {script.title}\n"
        f"SCENE {idx + 1} of {len(script.scenes)} — role: {role} — duration: {duration:.1f}s\n"
        f"NARRATION FOR THIS SCENE (spoken while the scene plays): {scene.narration_text!r}\n"
        f"Previous scene narration: {prev_n!r}\nNext scene narration: {next_n!r}\n"
        f"Scene idea from the script writer (optional inspiration): {scene.visual_prompt[:200]!r} {('template hint: ' + hint) if hint else ''}\n\n"
        f"{KIT_DOC}\n{RULES}\nEXAMPLE of the quality and style expected:\n```python{EXAMPLE}```\n\n"
        "Reply with ONLY one ```python code block defining `def draw(K, t, u):`. No prose."
    )


def _extract_code(reply: str) -> str:
    m = re.search(r"```(?:python)?\n(.*?)```", reply, re.S)
    code = (m.group(1) if m else reply).strip()
    # `math` is provided by the sandbox; reject accidental attribute hacks early
    return code.replace("K.math.", "math.")


STORYBOARD_ASK = '''
Before any code, write a short STORYBOARD for this scene (plain text, no code), 6-9 lines:
- METAPHOR: the single concrete object/diagram the viewer sees, and why it fits the narration.
- LAYERS: background (glow/particles), midground (2-3 supporting objects that fill the whole hero zone y=300..1280),
  hero (the one big accent object).
- BEATS: 3-4 timed beats as fractions of u (e.g. 0.00 hero appears, 0.25 second object enters, 0.6 payoff/accent flip).
- PAYOFF: the visual 'aha' moment that lands exactly on the key word of the narration.
- COMPOSITION: where each object sits so the zone is filled with no empty band (top, middle, bottom of the zone).
Reply with the storyboard only.
'''


def _contact_sheet(code: str, palette: dict, duration: float, seed: int, out: Path) -> Path:
    """Render 4 frames side by side so the critic can SEE the scene."""
    from PIL import Image

    frame = scene_kit.make_frame_fn(code, palette, duration, seed)
    tiles = [frame(duration * u).resize((405, 720)) for u in (0.08, 0.35, 0.65, 0.95)]
    sheet = Image.new("RGB", (405 * 4 + 30, 720), (0, 0, 0))
    for i, tile in enumerate(tiles):
        sheet.paste(tile, (i * 415, 0))
    sheet.save(out)
    return out


def _call_claude_vision(prompt: str, image: Path) -> str:
    """claude -p with the Read tool allowed on the image's folder so the model can look at it."""
    import shutil
    import subprocess

    exe = shutil.which("claude") or shutil.which("claude.cmd")
    result = subprocess.run(
        [exe, "-p", prompt, "--allowedTools", "Read", "--add-dir", str(image.parent)],
        capture_output=True, timeout=600)
    if result.returncode != 0:
        raise RuntimeError((result.stderr or result.stdout).decode("utf-8", "replace")[:300])
    return result.stdout.decode("utf-8", "replace")


CRITIQUE_ASK = '''
You are a ruthless motion-design reviewer. The image {path} is a contact sheet of 4 frames (early to late) of a scene
you wrote for a vertical short. Read/view that image file now. Narration: {narr!r}.
Judge like a creative director: Does it clearly illustrate the narration? Is the 300..1280px hero zone FILLED (no empty
bands)? Is there depth/layering, a clear single accent focal point, and visible progression between frames? Anything
cluttered, overlapping, clipped, tiny, or generic?
If it is already excellent, reply with exactly: APPROVED
Otherwise reply with the COMPLETE improved code block (```python ... ```) defining draw(K, t, u) that fixes the issues
and adds richness, keeping what already works. Current code:
```python
{code}
```
'''


DIRECTIONS = [
    "Direction: the most LITERAL, instantly readable physical object/scene for this line.",
    "Direction: a DIAGRAM / flow - connected nodes, arrows, lanes or a pipeline that shows the mechanism.",
    "Direction: a dramatic CONTRAST or transformation - scale, before/after, break/reveal, crowd vs one.",
]


def _candidate(idx, duration, palette, seed, direction, base):
    """One independent design attempt: storyboard -> validated code. Returns (code, prompt, score) or None."""
    head = base.rsplit("Reply with ONLY", 1)[0]
    try:
        board = _call_claude_code(head + direction + "\n" + STORYBOARD_ASK).strip()
        extra = f"{direction}\nAPPROVED STORYBOARD (implement faithfully):\n{board}\n\n"
    except Exception as exc:
        print(f"    scene {idx}: storyboard skipped ({str(exc)[:80]})")
        extra = direction + "\n"
    prompt = base.replace("Reply with ONLY", extra + "Reply with ONLY")
    try:
        code = _author_validated(prompt, idx, palette, duration, seed)
        return code, prompt, scene_kit.score_scene(code, palette, duration, seed)
    except Exception as exc:
        print(f"    scene {idx}: candidate failed ({str(exc)[:100]})")
        return None


def author_scene(script: Script, idx: int, duration: float, config: dict, seed: int = 5) -> str:
    """Best-of-N: N independent designs are authored in parallel and scored objectively (hero-zone fill, overlap,
    clipping, motion, payoff); the winner gets one visual critique pass, kept only if its score does not drop."""
    n = len(script.scenes)
    role = "HOOK (stop the scroll in 1 second)" if idx == 0 else (
        "CALL TO ACTION (short, warm, 'follow')" if idx == n - 1 else "EXPLAINER BEAT")
    palette = resolve_palette(config)
    cfg = config.get("scene_art", {})
    n_cand = max(1, min(int(cfg.get("candidates", 3)), len(DIRECTIONS)))
    base = build_prompt(script, idx, duration, role)
    with ThreadPoolExecutor(max_workers=n_cand) as pool:
        results = [r for r in pool.map(
            lambda d: _candidate(idx, duration, palette, seed, d, base), DIRECTIONS[:n_cand]) if r]
    if not results:
        raise RuntimeError(f"scene {idx}: no candidate survived validation")
    results.sort(key=lambda r: r[2]["score"], reverse=True)
    code, prompt, info = results[0]
    print(f"    scene {idx}: scores {[r[2]['score'] for r in results]} -> best {info}")
    for _ in range(int(cfg.get("critique_rounds", 1))):
        try:
            path = _contact_sheet(code, palette, duration, seed,
                                  Path(tempfile.gettempdir()) / f"sa_{id(code)}_{idx}.png")
            reply = _call_claude_vision(CRITIQUE_ASK.format(
                path=path, narr=script.scenes[idx].narration_text, code=code), path)
            if "APPROVED" in reply[:40] and "```" not in reply:
                break
            better = _extract_code(reply)
            try:
                scene_kit.validate_scene(better, palette, duration, seed)
            except Exception:
                better = _author_validated(
                    f"{prompt}\n\nIMPROVED DRAFT (keep its design, fix only what fails):\n```python\n{better}\n```",
                    idx, palette, duration, seed)
            new = scene_kit.score_scene(better, palette, duration, seed)
            if new["score"] >= info["score"]:
                code, info = better, new
                print(f"    scene {idx}: critique accepted -> {info}")
            else:
                print(f"    scene {idx}: critique rejected ({new['score']} < {info['score']})")
        except Exception as exc:        # critique is a bonus: never lose a valid scene
            print(f"    scene {idx}: critique skipped ({str(exc)[:100]})")
            break
    return code


def _author_validated(prompt: str, idx: int, palette: dict, duration: float, seed: int) -> str:
    code, error = "", ""
    for attempt in range(MAX_REPAIRS + 1):
        ask = prompt if attempt == 0 else (
            f"{prompt}\n\nYOUR PREVIOUS CODE FAILED VALIDATION:\n```python\n{code}\n```\nERROR: {error}\n"
            "Fix it and return the complete corrected code block only.")
        code = _extract_code(_call_claude_code(ask))
        try:
            scene_kit.validate_scene(code, palette, duration, seed)
            return code
        except Exception as exc:  # crashes, empty/static scenes and slow scenes all go back to the model
            error = f"{type(exc).__name__}: {exc}"
            print(f"    scene {idx}: attempt {attempt + 1} rejected ({error[:140]})")
    raise RuntimeError(f"scene {idx} could not be authored: {error}")


PLAN_ASK = """You are the art director of a viral vertical short. For EACH scene below choose the ONE template whose
visual best illustrates what is being said, and fill its params. Use ONLY the templates listed.

VIDEO TITLE: {title}
SCENES (index, duration, narration):
{scenes}

{docs}
RULES:
- Scene 0 is the HOOK (prefer bigword, chat_reply, stat or doc_check). The last scene must be cta.
- Never use the same template in two consecutive scenes; use any template at most twice in the video.
- Params must come from the narration: keep strings SHORT, concrete, punchy; do not paste the whole sentence.
- Use `stat` ONLY when the narration contains a real number; never invent statistics. Prefer other templates otherwise.
- In `predict` and `chat_reply`, use examples that illustrate the idea literally (e.g. a real question and the wrong-but-confident answer).
- For bigword, wrap the key phrase of one line in *stars*.
Reply with ONLY a JSON array, one object per scene in order: [{{"template": "...", "params": {{...}}}}, ...]
"""


def plan_templates(script: Script, durations: list[float]) -> list[dict | None]:
    """One Claude call picks and fills a template for every scene (cohesive, varied). Bad entries become None."""
    import json

    scenes = chr(10).join(f"{i}: {durations[i]:.1f}s - {sc.narration_text!r}" for i, sc in enumerate(script.scenes))
    reply = _call_claude_code(PLAN_ASK.format(title=script.title, scenes=scenes, docs=TEMPLATE_DOC))
    m = re.search(r"\[.*\]", reply, re.S)
    plan = json.loads(m.group(0)) if m else []
    out: list[dict | None] = []
    for i in range(len(script.scenes)):
        item = plan[i] if i < len(plan) and isinstance(plan[i], dict) else None
        ok = item and item.get("template") in TEMPLATE_NAMES and isinstance(item.get("params", {}), dict)
        out.append(item if ok else None)
    return out


def template_code(item: dict) -> str:
    name, params = item["template"], item.get("params") or {}
    return f"# template: {name}{chr(10)}def draw(K, t, u):{chr(10)}    K.tpl_{name}(t, u, {params!r}){chr(10)}"


SHOT_PLAN_ASK = """You are the film editor and art director of a viral vertical short (9:16). The edit must NOT feel like one
long animation: cut each scene into SHOTS that alternate between REAL FOOTAGE (stock b-roll) and GRAPHIC beats.

VIDEO TITLE: {title}
SCENES (index, duration, narration):
{scenes}

SHOT TYPES
 - {{"kind": "broll", "query": "<2-4 word stock-footage search>", "tag": "<optional <=3 word overlay>", "weight": <relative length>}}
 - {{"kind": "template", "template": "<name>", "params": {{...}}, "weight": <relative length>}}

{docs}
EDITING RULES
- Each scene has 2 shots (3 if it lasts 7s or more). The final scene (call to action) has 1 shot: template cta.
- About half of all shots in the video are real footage. Open scene 0 with footage (a cold open) or bigword.
- Within a scene alternate kinds (footage then graphic, or graphic then footage). Never use the same template twice in a row.
- Footage must be literal and filmable, cinematic and generic: e.g. "person typing laptop night", "library shelves",
  "city crowd walking", "gavel courtroom", "rain window", "server room lights", "hands scrolling phone". NO text on
  screen, logos, brands, or recognisable people; no abstract concepts ("AI", "truth") as queries - show an image of a place or action.
- Use the footage when the narration is about the real world or a feeling; use a graphic when it explains a mechanism,
  compares, counts, or shows what the AI does.
- Use `stat` only when the narration contains a real number. Strings in params stay SHORT and come from the narration.
- Footage 'tag' (optional) is the one key phrase of that moment, 1-3 words.
Reply with ONLY a JSON array with one object per scene in order: [{{"shots": [...]}}, ...]
"""


def plan_shots(script: Script, durations: list[float]) -> list[list[dict]]:
    """One Claude call plans the shot list of every scene (cohesive, varied, footage/graphic rhythm)."""
    import json

    scenes = chr(10).join(f"{i}: {durations[i]:.1f}s - {sc.narration_text!r}" for i, sc in enumerate(script.scenes))
    reply = _call_claude_code(SHOT_PLAN_ASK.format(title=script.title, scenes=scenes, docs=TEMPLATE_DOC))
    m = re.search(r"\[.*\]", reply, re.S)
    plan = json.loads(m.group(0)) if m else []
    out: list[list[dict]] = []
    for i in range(len(script.scenes)):
        item = plan[i] if i < len(plan) and isinstance(plan[i], dict) else {}
        shots = [s for s in item.get("shots", []) if isinstance(s, dict)]
        out.append(shots[:3])
    return out


def ensure_shot_plans(script: Script, durations: list[float], config: dict, run_dir: Path,
                      seed: int = 5) -> dict[int, list[dict]]:
    """Build (or load cached, hand-editable `scenes/scene_XX.json`) shot lists with footage fetched and graded.
    Scenes whose plan cannot be realised are simply absent so the caller falls back to single-template scenes."""
    import json

    from reel_generator import broll, shots as shots_mod

    scenes_dir = Path(run_dir) / "scenes"
    scenes_dir.mkdir(parents=True, exist_ok=True)
    results: dict[int, list[dict]] = {}
    palette = resolve_palette(config)
    paths = {i: scenes_dir / f"scene_{i:02d}.json" for i in range(len(script.scenes))}
    plan: list[list[dict]] = [[] for _ in script.scenes]
    if any(not p.exists() for p in paths.values()):
        try:
            plan = plan_shots(script, durations)
        except Exception as exc:
            print(f"  shot plan failed ({str(exc)[:100]})")
    used: set = set()
    for i in range(len(script.scenes)):
        if paths[i].exists():                                   # cache / hand-edited override
            results[i] = json.loads(paths[i].read_text(encoding="utf-8"))
            continue
        specs = plan[i]
        if not specs:
            continue
        durs = shots_mod.normalise_durations([s.get("weight", 1) for s in specs], durations[i])
        built: list[dict] = []
        for spec, dur in zip(specs, durs):
            try:
                if spec.get("kind") == "broll":
                    clip = broll.fetch_clip(str(spec.get("query", "")), dur, used)
                    if not clip:
                        raise ValueError(f"no footage for {spec.get('query')!r}")
                    out = scenes_dir / f"shot_{i:02d}_{len(built)}.mp4"
                    broll.prepare_shot(clip, dur, out, seed)
                    built.append({"kind": "broll", "file": str(out), "tag": spec.get("tag") or "", "dur": dur,
                                  "query": spec.get("query"), "clip_id": clip["id"]})
                elif spec.get("template") in TEMPLATE_NAMES:
                    code = template_code({"template": spec["template"], "params": spec.get("params") or {}})
                    scene_kit.validate_scene(code, palette, max(dur, 2.0), seed)
                    built.append({"kind": "template", "code": code, "dur": dur, "template": spec["template"]})
            except Exception as exc:
                print(f"    scene {i}: shot dropped ({str(exc)[:100]})")
        if built:
            total = sum(b["dur"] for b in built)
            for b in built:                                     # a dropped shot hands its time to the others
                b["dur"] = b["dur"] * durations[i] / total
            paths[i].write_text(json.dumps(built, indent=1), encoding="utf-8")
            results[i] = built
            print(f"  scene {i}: shots " + " + ".join(b.get("template") or "footage:" + str(b.get("query")) for b in built))
    return results


def ensure_scene_code(script: Script, durations: list[float], config: dict, run_dir: Path,
                      seed: int = 5, workers: int = 3, skip=()) -> dict[int, str]:
    """Author (or load cached) code for every scene. Failures are simply absent from the result."""
    scenes_dir = Path(run_dir) / "scenes"
    scenes_dir.mkdir(parents=True, exist_ok=True)
    results: dict[int, str] = {}
    palette = resolve_palette(config)
    mode = config.get("scene_art", {}).get("mode", "templates")
    plan: list[dict | None] = [None] * len(script.scenes)
    if mode == "templates" and any(not (scenes_dir / f"scene_{i:02d}.py").exists()
                                   for i in range(len(script.scenes)) if i not in skip):
        try:
            plan = plan_templates(script, durations)
        except Exception as exc:
            print(f"  template plan failed ({str(exc)[:100]}); free-form scenes")

    def work(i: int):
        path = scenes_dir / f"scene_{i:02d}.py"
        if i in skip:
            return i, None
        if path.exists():                           # cache / hand-edited override
            return i, path.read_text(encoding="utf-8")
        if plan[i]:
            code = template_code(plan[i])
            try:
                scene_kit.validate_scene(code, palette, durations[i], seed)
                path.write_text(code, encoding="utf-8")
                print(f"  scene {i}: template {plan[i]['template']}")
                return i, code
            except Exception as exc:
                print(f"  scene {i}: template {plan[i]['template']} rejected ({str(exc)[:100]}); free-form")
        try:
            code = author_scene(script, i, durations[i], config, seed)
        except Exception as exc:
            print(f"  scene {i}: art director failed ({exc}); template fallback")
            return i, None
        path.write_text(code, encoding="utf-8")
        return i, code

    with ThreadPoolExecutor(max_workers=workers) as pool:
        for i, code in pool.map(work, range(len(script.scenes))):
            if code:
                results[i] = code
    return results
