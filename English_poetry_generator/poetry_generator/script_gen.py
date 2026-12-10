"""Script schema and load/save/validate helpers for output/<run_id>/script.json.

The Script is the hand-off artifact between script generation and the rest of
the pipeline (voice, captions, visuals). Downstream modules should only ever
consume a validated Script instance, not raw JSON.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import List

from pydantic import BaseModel, Field, ValidationError, model_validator

MIN_SCENE_SECONDS = 2
MAX_SCENE_SECONDS = 6
MIN_TOTAL_SECONDS = 45
MAX_TOTAL_SECONDS = 55


class SceneAnimation(BaseModel):
    """A pick from the animation template kit in pipeline/animations.py.
    Scenes without one fall back to a static image + Ken Burns."""

    template: str
    params: dict = Field(default_factory=dict)


class ScriptStyle(BaseModel):
    """Per-video identity so consecutive videos don't look/sound identical.
    Every field optional — missing values fall back to config.yaml."""

    accent_primary: str | None = None    # hex; replaces palette primary + caption highlight
    accent_secondary: str | None = None  # hex; replaces palette secondary
    voice_id: str | None = None          # kokoro voice for this video's narrator
    speaking_rate: float | None = Field(default=None, ge=0.8, le=1.05)


class Scene(BaseModel):
    narration_text: str
    visual_prompt: str
    duration_seconds: float = Field(ge=MIN_SCENE_SECONDS, le=MAX_SCENE_SECONDS)
    animation: SceneAnimation | None = None
    # Optional stock-photo search query. Used only in live mode when
    # PEXELS_API_KEY is set; otherwise the scene renders its animation/image
    # as usual. Photos get Ken Burns motion at assembly.
    photo_query: str | None = None
    # Optional bespoke Manim code for this scene (a `class Custom(Scene)`),
    # written by the script LLM for the video's hero moments. Render order:
    # photo > custom_manim > animation template > static image; a failed
    # custom render falls back to the template, so it can never break a video.
    custom_manim: str | None = None


class Script(BaseModel):
    title: str
    hook_text: str
    scenes: List[Scene]
    youtube_title: str
    youtube_description: str
    hashtags: List[str]
    style: ScriptStyle | None = None

    @model_validator(mode="after")
    def _check_total_duration(self) -> "Script":
        total = sum(scene.duration_seconds for scene in self.scenes)
        if not (MIN_TOTAL_SECONDS <= total <= MAX_TOTAL_SECONDS):
            raise ValueError(
                f"total scene duration is {total}s; must be between "
                f"{MIN_TOTAL_SECONDS} and {MAX_TOTAL_SECONDS} seconds"
            )
        return self

    @property
    def total_duration_seconds(self) -> float:
        return sum(scene.duration_seconds for scene in self.scenes)


def script_path(run_id: str, output_dir: str | Path = "output") -> Path:
    return Path(output_dir) / run_id / "script.json"


def save_script(script: Script, run_id: str, output_dir: str | Path = "output") -> Path:
    """Write a validated Script to output/<run_id>/script.json."""
    path = script_path(run_id, output_dir)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(script.model_dump_json(indent=2), encoding="utf-8")
    return path


def load_script(path: str | Path) -> Script:
    """Load and validate a script.json file, raising if it fails the schema."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return Script.model_validate(data)


def load_run_script(run_id: str, output_dir: str | Path = "output") -> Script:
    """Load and validate output/<run_id>/script.json."""
    return load_script(script_path(run_id, output_dir))


def slugify(text: str, max_length: int = 60) -> str:
    # Keep Devanagari (and other word characters) — Hindi titles must not
    # collapse to "untitled". Windows folder names handle Devanagari fine.
    slug = re.sub(r"[^\w]+", "-", text.lower(), flags=re.UNICODE).strip("-")
    if len(slug) > max_length:
        slug = slug[:max_length].rsplit("-", 1)[0]
    return slug or "untitled"


def generate_script(config: dict, run_id: str | None = None) -> tuple[Script, str]:
    """Generate, validate and save a Script; returns (script, run_id).

    Dry-run reuses the slug folder on every run for easy iteration; live mode
    suffixes -2, -3, ... instead of clobbering an existing (possibly already
    published) run.
    """
    mode = config["pipeline"]["mode"]
    output_dir = config["pipeline"]["output_dir"]
    if mode == "dry-run":
        script = _template_script(config)
    else:
        script = _generate_script_live(config)

    resolved = run_id or slugify(script.title)
    if run_id is None and mode == "live":
        resolved = _resolve_collision(resolved, config)
    save_script(script, resolved, output_dir)
    return script, resolved


def _template_script(config: dict) -> Script:
    """Deterministic placeholder script so dry-run works with no API keys."""
    niche = config["niche"]
    style = config["visual_style"]
    topic = niche["topic"]
    aspect = style["aspect_ratio"]
    style_suffix = f"{style['description'].strip()} {aspect} vertical."

    beats = [
        ("What does hope actually feel like?", 3,
         "A single candle glowing in darkness; slow push-in; warm cinematic light",
         "theme_hook", {"text": "what does hope\nfeel like?"}),
        ("Emily Dickinson answered it in four lines.", 6,
         "An old handwritten manuscript page in candlelight; slow pan",
         "poet_card", {"poet": "Emily Dickinson", "era": "1830 — 1886"}),
        ("Hope is the thing with feathers,\nthat perches in the soul.", 6,
         "A small bird perched on a bare winter branch; soft dawn light",
         "verse_reveal", {"lines": ["Hope is the thing with feathers,", "that perches in the soul,"], "poet": "Emily Dickinson", "meaning": "hope lives in us like a small bird"}),
        ("And sings the tune without the words,\nand never stops at all.", 6,
         "Morning light through a frosted window; dust motes drifting",
         "verse_reveal", {"lines": ["and sings the tune without the words,", "and never stops — at all."], "poet": "Emily Dickinson", "meaning": "it keeps singing, even wordless"}),
        ("Hope. The song that never stops.", 6,
         "A glowing word floating in warm darkness; slow zoom",
         "word_soul", {"word": "hope", "meaning": "the song that never stops"}),
        ("It asks nothing of us. It just sings.", 6,
         "A candle flame flickering steadily in the dark; macro shot",
         "candle_glow", {"label": "it asks nothing of us"}),
        ("Even on the strangest sea, it stays.", 6,
         "A crescent moon over a calm midnight sea",
         "moon_night", {"label": "even on the strangest sea"}),
        ("Read it once more. Slowly, this time.", 5,
         "Ink pen resting on an open journal; slow reveal",
         "ink_reveal", {"text": "read it once more"}),
        ("Follow for one poem a day.", 4,
         "A follow button glowing warmly; leaves drifting",
         "cta_follow", {"text": "one poem a day"}),
    ]
    scenes = [
        Scene(
            narration_text=text,
            visual_prompt=f"{shot}; {style_suffix}",
            duration_seconds=dur,
            animation=SceneAnimation(template=template, params=params),
        )
        for text, dur, shot, template, params in beats
    ]
    title = "[DRY-RUN] Hope Is the Thing with Feathers"
    return Script(
        title=title,
        hook_text=scenes[0].narration_text,
        scenes=scenes,
        youtube_title="The 4 Lines That Define Hope — Emily Dickinson #Shorts",
        youtube_description=(
            "Hope is the thing with feathers... Dickinson's most loved poem, "
            "recited slowly by candlelight. Follow for one poem a day. "
            "#Poetry #EmilyDickinson #DarkAcademia"
        ),
        hashtags=["#Poetry", "#EmilyDickinson", "#DarkAcademia", "#PoemADay", "#Shorts"],
    )


ACCENT_DUOS = [
    ("#D4B483", "#8A9B6E"),  # antique gold / sage
    ("#C9A9A6", "#8E6A6A"),  # dusty rose / mauve
    ("#9BB0C1", "#5E7A9B"),  # moonlight blue / slate
    ("#EFE6D0", "#B9A05C"),  # parchment / brass
    ("#7D5A5A", "#B08968"),  # burgundy / leather
]
# Edge neural English voices (kokoro af_* are the offline fallback).
FEMALE_VOICES = ["af_nicole"]  # single channel voice, user-locked


def _last_video_style(config: dict) -> dict:
    for base in {config["pipeline"]["output_dir"], "output", "videos"}:
        base_path = Path(base)
        if not base_path.is_dir():
            continue
        for path in sorted(base_path.glob("*/script.json"),
                           key=lambda p: p.stat().st_mtime, reverse=True):
            try:
                style = json.loads(path.read_text(encoding="utf-8")).get("style")
                if style:
                    return style
            except (json.JSONDecodeError, OSError):
                continue
    return {}


def _enforce_style_rotation(script: Script, config: dict) -> Script:
    """The prompt asks the LLM to differ from recent videos, but prompts
    suggest — code enforces. If the accent duo or voice repeats the most
    recent video's, rotate to the next option deterministically."""
    if script.style is None:
        return script
    last = _last_video_style(config)
    if script.style.accent_primary and script.style.accent_primary == last.get("accent_primary"):
        primaries = [duo[0] for duo in ACCENT_DUOS]
        idx = (primaries.index(script.style.accent_primary) + 1) % len(ACCENT_DUOS) \
            if script.style.accent_primary in primaries else 0
        script.style.accent_primary, script.style.accent_secondary = ACCENT_DUOS[idx]
        print(f"style rotation: accent repeated last video's — rotated to {ACCENT_DUOS[idx][0]}")
    if script.style.voice_id and script.style.voice_id not in FEMALE_VOICES:
        replacement = next((v for v in FEMALE_VOICES if v != last.get("voice_id")),
                           FEMALE_VOICES[0])
        print(f"style rotation: {script.style.voice_id!r} not in approved voices — "
              f"using {replacement}")
        script.style.voice_id = replacement
    if (len(FEMALE_VOICES) > 1 and script.style.voice_id
            and script.style.voice_id == last.get("voice_id")):
        idx = (FEMALE_VOICES.index(script.style.voice_id) + 1) % len(FEMALE_VOICES) \
            if script.style.voice_id in FEMALE_VOICES else 0
        script.style.voice_id = FEMALE_VOICES[idx]
        print(f"style rotation: voice repeated last video's — rotated to {FEMALE_VOICES[idx]}")
    return script


def generate_script_from_idea(
    idea: str, config: dict, run_id: str | None = None
) -> tuple[Script, str]:
    """Generate a Script for a one-line video idea using the Claude Code CLI
    (headless `claude -p`) — free for anyone already signed into Claude Code,
    no API key required. Returns (script, run_id) like generate_script."""
    script = _generate_with(_call_claude_code, config, idea=idea)
    script = _enforce_style_rotation(script, config)
    resolved = run_id or _resolve_collision(slugify(script.title), config)
    save_script(script, resolved, config["pipeline"]["output_dir"])
    return script, resolved


def _resolve_collision(run_id: str, config: dict) -> str:
    candidate, n = run_id, 2
    while (Path(config["pipeline"]["output_dir"]) / candidate).exists():
        candidate = f"{run_id}-{n}"
        n += 1
    return candidate


def _generate_script_live(config: dict) -> Script:
    return _generate_with(lambda prompt: _call_fal_llm(prompt, config), config)


def _generate_with(llm_call, config: dict, idea: str | None = None) -> Script:
    prompt = _build_script_prompt(config, idea=idea)
    last_error = ""
    for _ in range(3):
        raw = llm_call(prompt + last_error)
        try:
            script = Script.model_validate(json.loads(_strip_code_fences(raw)))
        except (json.JSONDecodeError, ValidationError) as exc:
            last_error = (
                "\n\nYour previous attempt was rejected with this error; "
                f"fix it and return only corrected JSON:\n{exc}"
            )
            continue
        # Hard word budget: spoken narration runs ~35% longer than the nominal
        # durations, so wordy scripts blow past Reels' 90s limit.
        total_words = sum(len(s.narration_text.split()) for s in script.scenes)
        if total_words > 110:
            last_error = (
                f"\n\nYour previous attempt had {total_words} narration words total; "
                "the hard limit is 135 (spoken audio must stay under ~60 seconds). "
                "Tighten every scene's narration and return only corrected JSON."
            )
            continue
        return script
    raise RuntimeError(f"script generation failed validation after 3 attempts: {last_error}")


def _recent_video_summary(config: dict, limit: int = 8) -> str:
    """What the channel's latest videos used (templates, colors, voice, hook),
    so the LLM can deliberately differ. Scans output/ and videos/."""
    rows = []
    seen = set()
    candidates = []
    for base in {config["pipeline"]["output_dir"], "output", "videos"}:
        base_path = Path(base)
        if base_path.is_dir():
            candidates.extend(base_path.glob("*/script.json"))
    for path in sorted(candidates, key=lambda p: p.stat().st_mtime, reverse=True):
        if path.parent.name in seen:
            continue
        seen.add(path.parent.name)
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            templates = [
                (s.get("animation") or {}).get("template", "photo/none")
                for s in data.get("scenes", [])
            ]
            style = data.get("style") or {}
            rows.append(
                f"- \"{data.get('title', path.parent.name)}\": hook={templates[0] if templates else '?'}, "
                f"templates={','.join(dict.fromkeys(templates))}, "
                f"accent={style.get('accent_primary', 'default-cyan')}, "
                f"voice={style.get('voice_id', 'default')}"
            )
        except (json.JSONDecodeError, OSError):
            continue
        if len(rows) >= limit:
            break
    return "\n".join(rows)


def _build_script_prompt(config: dict, idea: str | None = None) -> str:
    niche = config["niche"]
    style = config["visual_style"]
    schema_example = {
        "title": "string",
        "hook_text": "string",
        "scenes": [
            {
                "narration_text": "string",
                "visual_prompt": "string",
                "duration_seconds": 5,
                "animation": {"template": "verse_reveal", "params": {"lines": ["..."], "poet": "Emily Dickinson", "meaning": "..."}},
                "custom_manim": "class Custom(Scene):\n    def construct(self):\n        ...",
            }
        ],
        "youtube_title": "string",
        "youtube_description": "string",
        "hashtags": ["#Example"],
        "style": {
            "accent_primary": "#D4B483",
            "accent_secondary": "#8A9B6E",
            "voice_id": "af_nicole",
            "speaking_rate": 0.92,
        },
    }
    variety_rules = (
        "PER-VIDEO IDENTITY — every video must have its own look and voice so the "
        "channel never feels repetitive. Include a \"style\" object:\n"
        "- Accent color duos (pick ONE matching the poem's mood; backgrounds stay "
        "dark charcoal-sepia):\n"
        '  gold-sage {"accent_primary": "#D4B483", "accent_secondary": "#8A9B6E"} — nature, hope, wisdom\n'
        '  rose-mauve {"accent_primary": "#C9A9A6", "accent_secondary": "#8E6A6A"} — love, longing\n'
        '  moonlight-slate {"accent_primary": "#9BB0C1", "accent_secondary": "#5E7A9B"} — night, grief, Poe\n'
        '  parchment-brass {"accent_primary": "#EFE6D0", "accent_secondary": "#B9A05C"} — stillness, memory\n'
        '  burgundy-leather {"accent_primary": "#B08968", "accent_secondary": "#7D5A5A"} — passion, defiance\n'
        "- voice_id is ALWAYS \"af_nicole\" (the channel voice). Vary only "
        "speaking_rate: 0.9 (meditative) to 1.0 (gentle); never faster.\n"
        "VARIETY RULES (hard requirements):\n"
        "- Do not use any animation template more than once in this video "
        "(verse_reveal may appear up to three times for multiple couplets).\n"
        "- The hook scene must NOT always be theme_hook — rotate hook devices across "
        "videos (theme_hook question, candle_glow stillness open, moon_night, word_soul...).\n"
        "- Differ from the recent videos listed below in: accent duo, voice, hook "
        "device, and at least half the templates.\n"
    )
    recent = _recent_video_summary(config)
    recent_block = (
        f"RECENT VIDEOS ON THIS CHANNEL (deliberately differ from these):\n{recent}\n\n"
        if recent
        else ""
    )
    animation_menu = (
        "Each scene SHOULD include an \"animation\" chosen from this template menu "
        "(these are branded motion-graphic primitives; pick the one that best "
        "illustrates the narration; params shown with example values):\n"
        '- hook_text {"text": "big\\npunchy words"} — kinetic headline reveal, use for the hook\n'
        '- word_chain {"words": ["The", "cat", "sat", "?"]} — autocomplete-style chain of word bubbles\n'
        '- neural_net {"layers": [3, 4, 4, 2]} — network of nodes lighting up in waves\n'
        '- particle_flow {"label": "training data"} — particles streaming into a glowing core\n'
        '- chat_typing {"text": "How does AI work?"} — chat bubble typing out a message\n'
        '- split_compare {"left_label": "smooth", "right_label": "glitchy"} — side-by-side smooth vs glitch panels\n'
        '- counter_scale {"end_value": 5000, "label": "guesses per second"} — number counting up dramatically\n'
        '- orb_field {"label": "best guesser"} — one bright orb, zoom out to a vast field of dim orbs\n'
        '- web_connect {"label": "patterns"} — a web of connections self-assembling\n'
        '- icon_orbit {"center_text": "you"} — a labeled core with orbiting satellites\n'
        '- probability_bars {"words": ["dog", "cat", "car"], "weights": [0.2, 0.7, 0.1]} — candidate words race, one wins\n'
        '- cta_follow {"text": "one idea a day"} — follow button pulse, use for the final CTA\n'
        "Every template also accepts an optional \"kicker\" param — a 2-4 word editorial "
        'label pinned to the top of the scene (e.g. {"kicker": "THE TRAINING"}). Use it '
        "on most scenes for information density.\n"
        "A scene may also set a top-level \"photo_query\" (short stock-photo search, e.g. "
        '"data center server room") when a real photo would explain better than an '
        "abstract animation; the animation is used as fallback.\n"
    )
    bespoke_rules = (
        "BESPOKE HERO ANIMATIONS — this is what makes each video visually unique. "
        "For EXACTLY TWO scenes (the hook, and the single most important explanation "
        "beat), ALSO include \"custom_manim\": a Python code string with a completely "
        "custom Manim animation choreographed for that exact narration — something no "
        "template can do. Rules for the code:\n"
        "- Must define exactly `class Custom(Scene):` with a `construct(self)` method. "
        "Assume `from manim import *`, `numpy as np`, `random` are already imported; "
        "a dict `PALETTE` with keys background/primary/secondary/text/dim is available.\n"
        "- Manim Community v0.21 API only (Create, FadeIn, Transform, LaggedStart, "
        "ValueTracker, always_redraw, MoveAlongPath, Rotate, updaters...).\n"
        "- FORBIDDEN (will crash): MathTex, Tex, DecimalNumber, SVGMobject, ImageMobject, "
        "ThreeDScene, external files, network, `import` statements.\n"
        '- Text via `Text("...", font="Libre Baskerville", weight=BOLD, '
        'color=PALETTE["text"])` — always this font.\n'
        "- Frame is 9 units wide x 16 tall (portrait), origin center. Keep content "
        "inside x in [-3.8, 3.8] and y in [-2.4, 5.2] (captions live below, a label "
        "pill above). Do not draw backgrounds — one is added automatically.\n"
        "- Choreograph roughly the scene's duration_seconds of animation (sum of "
        "run_times); it is auto-padded/trimmed to exact length.\n"
        "- Use seeded randomness only: rng = random.Random(7).\n"
        "- Make it SPECIFIC to the narration (if narration says 'two chunks', show the "
        "word splitting into two glowing chunks) — bold, layered, continuously moving.\n"
        "Those two scenes still include their \"animation\" template as fallback.\n"
    )
    format_menu = (
        "Pick ONE format for this video — vary across videos:\n"
        "- poem-moment: one famous short poem/stanza, held and savored -> hook question -> "
        "poet_card -> the verses (verse_reveal) -> word_soul on its key word -> takeaway -> CTA\n"
        "- theme-journey: 2-3 authentic stanzas on one theme (hope, grief, love, time, "
        "wildness) from one or two poets\n"
        "- poet-spotlight: who was this poet + their 2 most loved verses\n"
        "- life-question: open with a modern feeling (theme_hook), answer it with a "
        "classic verse -> meaning -> reflection\n\n"
    )
    animation_menu = (
        "Each scene SHOULD include an \"animation\" from this poetry template menu "
        "(params shown with example values):\n"
        '- theme_hook {"text": "what does hope\\nfeel like?"} — title-page opening line/question\n'
        '- poet_card {"poet": "Emily Dickinson", "era": "1830 — 1886"} — poet name card, use once early\n'
        '- verse_reveal {"lines": ["Hope is the thing with feathers,", "that perches in the soul,"], '
        '"poet": "Emily Dickinson", "meaning": "one-line plain-English essence"} '
        "— THE core template: the lines appear one by one as recited. Use for every verse.\n"
        '- word_soul {"word": "hope", "meaning": "the song that never stops"} — one weighty word held on screen\n'
        '- candle_glow {"label": "it asks nothing of us"} — a breathing candle flame, stillness\n'
        '- petal_fall {"label": "love"} — drifting petals/leaves over a word\n'
        '- moon_night {"label": "the night knows"} — crescent moon sky\n'
        '- ink_reveal {"text": "read it once more"} — ink stroke + words, good for takeaways\n'
        '- cta_follow {"text": "one poem a day"} — closing follow beat\n'
        "Every template also accepts an optional \"kicker\" param — a 2-3 word "
        'label pinned to the top (e.g. {"kicker": "STANZA ONE"}).\n'
        "A scene may also set a top-level \"photo_query\" (2-3 scenes) — CONCRETE "
        "imagery for stock search: \"candle flame dark room\", \"rain on window night\", "
        "\"bird on bare winter branch\", \"old book open candlelight\", \"fog over "
        "moor sunrise\". The animation is the fallback.\n"
    )
    idea_line = (
        f"THIS VIDEO'S IDEA (write the script specifically about this): {idea}\n\n"
        if idea
        else ""
    )
    return (
        "You are an English poetry curator and short-form video scriptwriter. Create "
        "a YouTube Short/Reel that presents CLASSIC PUBLIC-DOMAIN English poetry "
        "(Emily Dickinson, Edgar Allan Poe, John Keats, Percy Shelley, William Blake, "
        "Walt Whitman, William Wordsworth, W.B. Yeats — or classic Victorian "
        "translations of Rumi).\n"
        "AUTHENTICITY IS SACRED: use only genuinely famous, well-documented poems, "
        "quoted accurately, attributed to the correct poet. If unsure of exact "
        "wording, pick a more famous poem you are certain of. Never invent verse and "
        "attribute it to a real poet. Do NOT use any poet who died after 1940.\n"
        "THIS IS A LIVE RECITATION (a candlelit reading), NOT AN EXPLAINER: at least "
        "60-70% of the narration must be the verses themselves, recited one after "
        "another. Do NOT explain each stanza. Allow at most ONE short takeaway beat "
        "in the whole video. Ideal shape: one-line hook -> verse -> verse -> verse -> "
        "one takeaway line -> soft CTA. For verse scenes, narration_text is EXACTLY "
        "the poem lines (nothing else), with a line break (\\n) between lines — the "
        "reciter pauses there.\n\n"
        f"{idea_line}"
        f"{recent_block}"
        f"{format_menu}"
        f"{variety_rules}"
        f"{bespoke_rules}\n"
        f"Topic/niche: {niche['topic']}\n"
        f"Audience: {niche['audience']}\n"
        f"Desired feeling: {niche['vibe']}\n"
        f"Tone: {niche['tone']}\n"
        f"Style rules: {'; '.join(niche['style_rules'])}\n\n"
        "Constraints:\n"
        f"- Total duration of all scenes MUST be between {MIN_TOTAL_SECONDS} and {MAX_TOTAL_SECONDS} seconds.\n"
        f"- Each scene duration_seconds MUST be between {MIN_SCENE_SECONDS} and {MAX_SCENE_SECONDS}.\n"
        "- Scene 1 is a scroll-stopping hook. Last scene is a short follow CTA.\n"
        "- narration_text is spoken voiceover; keep it punchy and conversational, and "
        "at most ~16 words per scene (spoken audio runs longer than the nominal "
        "durations — wordy scenes push the video past 60 seconds).\n"
        "- Give 2-3 scenes a photo_query where real-world imagery beats abstraction. "
        "Photo queries must name CONCRETE PHYSICAL OBJECTS tied to the verse (a candle, "
        "a bare winter branch, rain on a window, an open book by candlelight) — never "
        "abstract moods.\n"
        "- Each visual_prompt describes ONE cinematic shot for an image model, ending with: "
        f"'{style['description'].strip()} {style['aspect_ratio']} vertical.'\n\n"
        f"{animation_menu}\n"
        "Return ONLY a JSON object with exactly this shape (no markdown, no commentary):\n"
        f"{json.dumps(schema_example, indent=2)}"
    )


def _strip_code_fences(text: str) -> str:
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```[a-zA-Z]*\n", "", text)
        text = re.sub(r"\n```$", "", text.strip())
    return text


def _call_claude_code(prompt: str) -> str:
    """Headless Claude Code CLI (`claude -p`) — uses the user's existing
    Claude Code sign-in, so script generation needs no API key at all."""
    import shutil
    import subprocess

    exe = shutil.which("claude") or shutil.which("claude.cmd")
    if exe is None:
        raise RuntimeError(
            "Claude Code CLI not found on PATH — --idea needs Claude Code installed "
            "(https://claude.com/claude-code), or use --script / live-mode fal instead"
        )
    import time

    last_detail = ""
    for attempt in range(3):
        try:
            result = subprocess.run(
                [exe, "-p", prompt],
                capture_output=True,
                timeout=600,
            )
        except subprocess.TimeoutExpired:
            last_detail = "timed out after 600s"
            if attempt < 2:
                print(f"  claude -p attempt {attempt + 1} timed out; retrying...")
            continue
        if result.returncode == 0:
            # The CLI's stdout encoding varies on Windows (utf-8 vs cp1252) —
            # decode tolerantly so em-dashes never become U+FFFD in narration.
            try:
                return result.stdout.decode("utf-8")
            except UnicodeDecodeError:
                return result.stdout.decode("cp1252", errors="replace")
        last_detail = (result.stderr or result.stdout).decode("utf-8", "replace").strip()[:500]
        if attempt < 2:
            print(f"  claude -p attempt {attempt + 1} failed "
                  f"({last_detail or 'no error output'}); retrying...")
            time.sleep(10)
    raise RuntimeError(f"claude -p failed after 3 attempts: {last_detail or 'no error output'}")


def _call_fal_llm(prompt: str, config: dict) -> str:
    """The only network call in this module (live mode only)."""
    import fal_client

    result = fal_client.subscribe(
        "fal-ai/any-llm",
        arguments={
            "model": config["model"]["script_model"],
            "prompt": prompt,
        },
    )
    return result["output"]
