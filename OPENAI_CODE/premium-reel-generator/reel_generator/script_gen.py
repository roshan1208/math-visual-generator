"""Validated editorial schema and model-driven script generation.

Claude Code is the preferred provider. It produces only JSON that conforms to
this module's Pydantic models. The former ``custom_manim`` Python-code path is
accepted only for migration and is discarded; no model output is executed.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Annotated, Any, Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    ValidationError,
    field_validator,
    model_validator,
)

from reel_generator.claude_cli import ClaudeCodeError, call_claude, claude_available

MIN_SCHEMA_TOTAL_SECONDS = 20.0
MAX_SCHEMA_TOTAL_SECONDS = 90.0
ALLOWED_TEMPLATES = {
    "hook_text",
    "word_chain",
    "neural_net",
    "particle_flow",
    "chat_typing",
    "split_compare",
    "counter_scale",
    "orb_field",
    "web_connect",
    "icon_orbit",
    "probability_bars",
    "cta_follow",
}
BeatType = Literal[
    "hook",
    "context",
    "analogy",
    "mechanism",
    "evidence",
    "comparison",
    "reveal",
    "consequence",
    "takeaway",
    "cta",
]
ColorRole = Literal["primary", "secondary", "text", "dim", "background", "white", "black"]


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class SceneAnimation(StrictModel):
    template: str
    params: dict[str, Any] = Field(default_factory=dict)

    @field_validator("template")
    @classmethod
    def _known_template(cls, value: str) -> str:
        if value not in ALLOWED_TEMPLATES:
            raise ValueError(f"unknown animation template {value!r}")
        return value


class ScriptStyle(StrictModel):
    accent_primary: str | None = None
    accent_secondary: str | None = None
    voice_id: str | None = None
    speaking_rate: float | None = Field(default=None, ge=0.90, le=1.20)

    @field_validator("accent_primary", "accent_secondary")
    @classmethod
    def _valid_hex(cls, value: str | None) -> str | None:
        if value is not None and not re.fullmatch(r"#[0-9A-Fa-f]{6}", value):
            raise ValueError("accent colors must be six-digit hex values")
        return value.upper() if value else value


class Claim(StrictModel):
    statement: str = Field(min_length=3, max_length=260)
    verification_query: str = Field(min_length=3, max_length=220)
    risk: Literal["low", "medium", "high"] = "medium"
    source_url: str | None = Field(default=None, max_length=500)
    source_title: str | None = Field(default=None, max_length=240)


class HeroElement(StrictModel):
    id: str = Field(pattern=r"^[a-z][a-z0-9_]{0,31}$")
    type: Literal["text", "circle", "dot", "line", "arrow", "rounded_rect", "bar"]
    text: str | None = Field(default=None, max_length=64)
    x: float = Field(default=0.0, ge=-3.9, le=3.9)
    y: float = Field(default=0.0, ge=-2.4, le=5.2)
    x2: float | None = Field(default=None, ge=-3.9, le=3.9)
    y2: float | None = Field(default=None, ge=-2.4, le=5.2)
    width: float = Field(default=1.4, ge=0.08, le=7.6)
    height: float = Field(default=0.8, ge=0.08, le=6.0)
    radius: float = Field(default=0.3, ge=0.03, le=3.2)
    font_scale: float = Field(default=0.65, ge=0.20, le=1.45)
    color: ColorRole = "primary"
    fill_color: ColorRole | None = None
    stroke_color: ColorRole | None = None
    fill_opacity: float = Field(default=0.15, ge=0.0, le=1.0)
    stroke_opacity: float = Field(default=1.0, ge=0.0, le=1.0)
    stroke_width: float = Field(default=3.0, ge=0.0, le=12.0)
    rotation_degrees: float = Field(default=0.0, ge=-360.0, le=360.0)
    z_index: int = Field(default=0, ge=-10, le=20)

    @model_validator(mode="after")
    def _type_requirements(self) -> "HeroElement":
        if self.type == "text" and not self.text:
            raise ValueError("text hero elements require text")
        if self.type in {"line", "arrow"} and (self.x2 is None or self.y2 is None):
            raise ValueError(f"{self.type} hero elements require x2 and y2")
        return self


class HeroAction(StrictModel):
    type: Literal[
        "fade_in",
        "fade_out",
        "create",
        "write",
        "grow",
        "move",
        "scale",
        "rotate",
        "pulse",
        "flash",
        "set_color",
        "wait",
    ]
    targets: list[str] = Field(default_factory=list, max_length=12)
    duration: float = Field(default=0.6, ge=0.05, le=3.5)
    lag_ratio: float = Field(default=0.08, ge=0.0, le=1.0)
    x: float | None = Field(default=None, ge=-3.9, le=3.9)
    y: float | None = Field(default=None, ge=-2.4, le=5.2)
    scale: float | None = Field(default=None, ge=0.1, le=4.0)
    angle_degrees: float | None = Field(default=None, ge=-720.0, le=720.0)
    color: ColorRole | None = None

    @model_validator(mode="after")
    def _action_requirements(self) -> "HeroAction":
        if self.type != "wait" and not self.targets:
            raise ValueError(f"{self.type} action requires at least one target")
        if self.type == "move" and (self.x is None or self.y is None):
            raise ValueError("move action requires x and y")
        if self.type in {"scale", "pulse"} and self.scale is None:
            raise ValueError(f"{self.type} action requires scale")
        if self.type == "rotate" and self.angle_degrees is None:
            raise ValueError("rotate action requires angle_degrees")
        if self.type == "set_color" and self.color is None:
            raise ValueError("set_color action requires color")
        return self


class HeroScene(StrictModel):
    kicker: str | None = Field(default=None, max_length=28)
    elements: list[HeroElement] = Field(min_length=1, max_length=24)
    actions: list[HeroAction] = Field(min_length=1, max_length=36)

    @model_validator(mode="after")
    def _references_exist(self) -> "HeroScene":
        ids = [element.id for element in self.elements]
        if len(ids) != len(set(ids)):
            raise ValueError("hero element ids must be unique")
        known = set(ids)
        for action in self.actions:
            unknown = set(action.targets) - known
            if unknown:
                raise ValueError(f"hero action references unknown target(s): {sorted(unknown)}")
        if sum(action.duration for action in self.actions) > 28:
            raise ValueError("hero action durations are unreasonably long")
        return self


class Scene(StrictModel):
    beat: BeatType = "context"
    narration_text: str = Field(min_length=1, max_length=260)
    visual_prompt: str = Field(min_length=3, max_length=900)
    duration_seconds: float = Field(ge=1.5, le=10.0)
    animation: SceneAnimation | None = None
    hero_scene: HeroScene | None = None
    photo_query: str | None = Field(default=None, max_length=120)
    # Migration-only field. It is deliberately discarded and is never rendered.
    custom_manim: str | None = Field(default=None, exclude=True, repr=False)

    @field_validator("custom_manim")
    @classmethod
    def _discard_legacy_code(cls, value: str | None) -> None:
        return None

    @model_validator(mode="after")
    def _has_fallback(self) -> "Scene":
        if self.hero_scene is not None and self.animation is None:
            raise ValueError("hero_scene requires an animation template fallback")
        return self


class Script(StrictModel):
    title: str = Field(min_length=3, max_length=160)
    video_format: Literal[
        "concept-explainer",
        "myth-vs-fact",
        "top-3-countdown",
        "this-vs-that",
        "quiz-reveal",
        "term-of-the-day",
    ] = "concept-explainer"
    hook_text: str = Field(min_length=1, max_length=260)
    scenes: list[Scene] = Field(min_length=5, max_length=14)
    claims: list[Claim] = Field(default_factory=list, max_length=12)
    youtube_title: str = Field(min_length=3, max_length=100)
    youtube_description: str = Field(min_length=3, max_length=5000)
    hashtags: list[str] = Field(min_length=3, max_length=15)
    style: ScriptStyle | None = None

    @field_validator("hashtags")
    @classmethod
    def _normalise_hashtags(cls, values: list[str]) -> list[str]:
        normalised: list[str] = []
        for value in values:
            token = re.sub(r"[^A-Za-z0-9_]", "", value.lstrip("#"))
            if token and f"#{token}".lower() not in {item.lower() for item in normalised}:
                normalised.append(f"#{token}")
        if len(normalised) < 3:
            raise ValueError("at least three valid hashtags are required")
        return normalised

    @model_validator(mode="after")
    def _script_invariants(self) -> "Script":
        total = self.total_duration_seconds
        if not (MIN_SCHEMA_TOTAL_SECONDS <= total <= MAX_SCHEMA_TOTAL_SECONDS):
            raise ValueError(
                f"total nominal scene duration is {total:.2f}s; schema permits "
                f"{MIN_SCHEMA_TOTAL_SECONDS:.0f}-{MAX_SCHEMA_TOTAL_SECONDS:.0f}s"
            )
        if self.scenes[0].beat != "hook":
            raise ValueError("the first scene beat must be hook")
        if self.scenes[-1].beat != "cta":
            raise ValueError("the final scene beat must be cta")
        if _normalise_words(self.hook_text) != _normalise_words(self.scenes[0].narration_text):
            raise ValueError("hook_text must match the first scene narration_text")
        return self

    @property
    def total_duration_seconds(self) -> float:
        return sum(scene.duration_seconds for scene in self.scenes)

    @property
    def total_words(self) -> int:
        return sum(len(scene.narration_text.split()) for scene in self.scenes)


class EditorialFinding(StrictModel):
    severity: Literal["high", "medium", "low"]
    issue: str = Field(min_length=2, max_length=500)
    fix: str = Field(min_length=2, max_length=500)


class EditorialReview(StrictModel):
    score: float = Field(ge=0.0, le=10.0)
    verdict: str = Field(min_length=2, max_length=500)
    issues: list[EditorialFinding] = Field(default_factory=list, max_length=24)
    changes_made: list[str] = Field(default_factory=list, max_length=30)
    corrected_script: Script


@dataclass(frozen=True)
class QualityIssue:
    code: str
    message: str
    blocking: bool = True


def script_path(run_id: str, output_dir: str | Path = "output") -> Path:
    return Path(output_dir) / run_id / "script.json"


def save_script(script: Script, run_id: str, output_dir: str | Path = "output") -> Path:
    path = script_path(run_id, output_dir)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(script.model_dump_json(indent=2, exclude={"scenes": {"__all__": {"custom_manim"}}}), encoding="utf-8")
    return path


def load_script(path: str | Path) -> Script:
    source = Path(path)
    data = json.loads(source.read_text(encoding="utf-8"))
    if any(scene.get("custom_manim") for scene in data.get("scenes", [])):
        print(f"warning: {source} contains legacy custom_manim code; it was discarded safely")
    return Script.model_validate(data)


def load_run_script(run_id: str, output_dir: str | Path = "output") -> Script:
    return load_script(script_path(run_id, output_dir))


def slugify(text: str, max_length: int = 60) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    if len(slug) > max_length:
        slug = slug[:max_length].rsplit("-", 1)[0]
    return slug or "untitled"


def generate_script(config: dict, run_id: str | None = None) -> tuple[Script, str]:
    """Generate the configured niche's next script or a deterministic dry run."""
    if config["pipeline"]["mode"] == "dry-run":
        script = _template_script(config)
    else:
        script = _generate_script_live(config, idea=None, audit_dir=None)
    resolved = run_id or slugify(script.title)
    if run_id is None and config["pipeline"]["mode"] == "live":
        resolved = _resolve_collision(resolved, config)
    save_script(script, resolved, config["pipeline"]["output_dir"])
    return script, resolved


def generate_script_from_idea(
    idea: str,
    config: dict,
    run_id: str | None = None,
    *,
    use_editorial_pass: bool = True,
) -> tuple[Script, str]:
    resolved_hint = run_id or slugify(idea)
    audit_dir = Path(config["pipeline"]["output_dir"]) / resolved_hint
    script = _generate_script_live(config, idea=idea, audit_dir=audit_dir)
    script = _enforce_style_rotation(script, config)
    if (
        use_editorial_pass
        and config.get("claude", {}).get("editorial_pass", True)
        and config.get("claude", {}).get("enabled", True)
        and claude_available()
    ):
        script = run_claude_editorial_pass(script, config, audit_dir=audit_dir)
    assert_script_quality(script, config)
    resolved = run_id or _resolve_collision(slugify(script.title), config)
    final_dir = Path(config["pipeline"]["output_dir"]) / resolved
    if audit_dir != final_dir and audit_dir.exists():
        final_dir.mkdir(parents=True, exist_ok=True)
        for name in ("model_audit.jsonl", "editorial_review.json"):
            candidate = audit_dir / name
            if candidate.exists():
                candidate.replace(final_dir / name)
        try:
            audit_dir.rmdir()
        except OSError:
            pass
    save_script(script, resolved, config["pipeline"]["output_dir"])
    return script, resolved


def run_claude_editorial_pass(script: Script, config: dict, *, audit_dir: Path) -> Script:
    """Ask Claude to red-team and repair the script before TTS."""
    prompt = _build_editorial_prompt(script, config)
    response = call_claude(
        prompt,
        config,
        purpose="editorial-review",
        audit_dir=audit_dir,
        json_schema=_safe_model_schema(EditorialReview),
    )
    payload = EditorialReview.model_validate(_parse_json_object(response.text))
    corrected = payload.corrected_script
    issues = script_quality_issues(corrected, config)
    if any(issue.blocking for issue in issues):
        raise RuntimeError("Claude editorial correction still fails: " + _issue_text(issues))

    review = {
        **payload.model_dump(exclude={"corrected_script"}),
        "corrected_script_sha256": _sha256(corrected.model_dump_json()),
    }
    audit_dir.mkdir(parents=True, exist_ok=True)
    (audit_dir / "editorial_review.json").write_text(
        json.dumps(review, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(f"  Claude editorial pass: {review.get('score', '?')}/10 — {review.get('verdict', 'revised')}")
    return corrected


def rewrite_script_for_timing(script: Script, timing: dict, config: dict, run_id: str) -> Script:
    """Use Claude to tighten/expand narration after measuring real TTS timing."""
    audit_dir = Path(config["pipeline"]["output_dir"]) / run_id
    prompt = _build_timing_rewrite_prompt(script, timing, config)
    response = call_claude(
        prompt,
        config,
        purpose="timing-rewrite",
        audit_dir=audit_dir,
        json_schema=_safe_model_schema(Script),
    )
    rewritten = Script.model_validate(_parse_json_object(response.text))
    # Visual decisions are expensive. The timing pass may only edit spoken and
    # metadata text, never scene count/order/visual plans.
    if len(rewritten.scenes) != len(script.scenes):
        raise RuntimeError("timing rewrite changed the scene count")
    for old, new in zip(script.scenes, rewritten.scenes):
        new.beat = old.beat
        new.visual_prompt = old.visual_prompt
        new.animation = old.animation
        new.hero_scene = old.hero_scene
        new.photo_query = old.photo_query
        new.duration_seconds = old.duration_seconds
    rewritten.style = script.style
    rewritten.video_format = script.video_format
    rewritten.claims = script.claims
    rewritten.hook_text = rewritten.scenes[0].narration_text
    assert_script_quality(rewritten, config, allow_nominal_duration_warning=True)

    revisions = audit_dir / "revisions"
    revisions.mkdir(parents=True, exist_ok=True)
    existing = sorted(revisions.glob("script_before_timing_*.json"))
    revision = len(existing) + 1
    (revisions / f"script_before_timing_{revision:02d}.json").write_text(
        script.model_dump_json(indent=2), encoding="utf-8"
    )
    save_script(rewritten, run_id, config["pipeline"]["output_dir"])
    return rewritten


def actual_timing_issues(timing: dict, config: dict) -> list[QualityIssue]:
    editorial = config["editorial"]
    minimum, maximum = map(float, editorial["target_duration_seconds"])
    total = float(timing["total_duration_seconds"])
    issues: list[QualityIssue] = []
    if total < minimum:
        issues.append(QualityIssue("actual_too_short", f"actual voice timeline is {total:.2f}s; target starts at {minimum:.2f}s"))
    if total > maximum:
        issues.append(QualityIssue("actual_too_long", f"actual voice timeline is {total:.2f}s; target ends at {maximum:.2f}s"))
    scenes = timing.get("scenes", [])
    if scenes:
        hook = float(scenes[0].get("speech_duration_seconds", scenes[0]["duration_seconds"]))
        if hook > float(editorial["max_hook_seconds"]):
            issues.append(QualityIssue("hook_too_slow", f"spoken hook is {hook:.2f}s; maximum is {editorial['max_hook_seconds']}s"))
    for scene in scenes:
        speech = float(scene.get("speech_duration_seconds", scene["duration_seconds"]))
        if speech > float(editorial["max_scene_seconds"]):
            issues.append(
                QualityIssue(
                    "scene_too_slow",
                    f"scene {scene['scene_index']} speech is {speech:.2f}s; maximum is {editorial['max_scene_seconds']}s",
                )
            )
    return issues


def script_quality_issues(script: Script, config: dict) -> list[QualityIssue]:
    editorial = config["editorial"]
    minimum, maximum = map(float, editorial["target_duration_seconds"])
    issues: list[QualityIssue] = []
    nominal = script.total_duration_seconds
    if nominal < minimum or nominal > maximum:
        issues.append(QualityIssue("nominal_duration", f"nominal scene total is {nominal:.2f}s; target is {minimum:.2f}-{maximum:.2f}s"))
    if script.total_words > int(editorial["max_total_words"]):
        issues.append(QualityIssue("word_budget", f"script has {script.total_words} words; maximum is {editorial['max_total_words']}"))
    hook_words = len(script.scenes[0].narration_text.split())
    if hook_words > int(editorial["max_hook_words"]):
        issues.append(QualityIssue("hook_words", f"hook has {hook_words} words; maximum is {editorial['max_hook_words']}"))
    for index, scene in enumerate(script.scenes):
        count = len(scene.narration_text.split())
        if count > int(editorial["max_scene_words"]):
            issues.append(QualityIssue("scene_words", f"scene {index} has {count} words; maximum is {editorial['max_scene_words']}"))
    hero_count = sum(scene.hero_scene is not None for scene in script.scenes)
    if hero_count > int(config["visuals"]["max_hero_scenes"]):
        issues.append(QualityIssue("hero_count", f"script has {hero_count} hero scenes; maximum is {config['visuals']['max_hero_scenes']}"))
    template_counts: dict[str, int] = {}
    for scene in script.scenes:
        if scene.animation:
            template_counts[scene.animation.template] = template_counts.get(scene.animation.template, 0) + 1
    for template, count in template_counts.items():
        limit = 2 if template == "split_compare" else 1
        if count > limit:
            issues.append(QualityIssue("template_repeat", f"template {template!r} is used {count} times; limit is {limit}", blocking=False))
    if not script.claims:
        issues.append(QualityIssue("claims_missing", "no factual claim checklist was supplied", blocking=False))
    return issues


def assert_script_quality(
    script: Script,
    config: dict,
    *,
    allow_nominal_duration_warning: bool = False,
) -> None:
    issues = script_quality_issues(script, config)
    blocking = [
        issue
        for issue in issues
        if issue.blocking and not (allow_nominal_duration_warning and issue.code == "nominal_duration")
    ]
    if blocking:
        raise ValueError("script quality gate failed: " + _issue_text(blocking))
    for issue in issues:
        if not issue.blocking:
            print(f"  editorial warning: {issue.message}")


ACCENT_DUOS = [
    ("#00E5FF", "#7B2FFF"),
    ("#FFB86C", "#FF5E5E"),
    ("#3DFFC0", "#00B8D9"),
    ("#FF5EA8", "#9D4BFF"),
    ("#FFD166", "#FF9F1C"),
]
FEMALE_VOICES = ["af_bella", "af_nicole"]


def _generate_script_live(config: dict, idea: str | None, audit_dir: Path | None) -> Script:
    provider = str(config["model"]["script_provider"]).lower()
    prompt = _build_script_prompt(config, idea=idea)
    last_error = ""
    for attempt in range(3):
        augmented = prompt + last_error
        try:
            if provider == "claude":
                response = call_claude(
                    augmented,
                    config,
                    purpose="script-generation",
                    audit_dir=audit_dir,
                    json_schema=_safe_model_schema(Script),
                ).text
            elif provider == "ollama":
                response = _call_ollama(augmented, config)
            elif provider == "fal":
                response = _call_fal_llm(augmented, config)
            else:  # validated in config, defensive only
                raise RuntimeError(f"unsupported script provider {provider!r}")
            script = Script.model_validate(_parse_json_object(response))
            issues = script_quality_issues(script, config)
            blocking = [issue for issue in issues if issue.blocking]
            if blocking:
                raise ValueError(_issue_text(blocking))
            return script
        except (ValidationError, ValueError, json.JSONDecodeError) as exc:
            last_error = (
                "\n\nThe previous JSON was rejected. Correct every issue and return the entire "
                f"JSON object again, with no commentary:\n{exc}"
            )
            if attempt == 2:
                raise RuntimeError(f"script generation failed validation: {exc}") from exc
        except ClaudeCodeError:
            fallback = str(config["model"].get("fallback_script_provider", "none")).lower()
            if provider == "claude" and fallback in {"ollama", "fal"}:
                print(f"  Claude Code unavailable; using configured fallback {fallback}")
                config = {**config, "model": {**config["model"], "script_provider": fallback}}
                return _generate_script_live(config, idea, audit_dir)
            raise
    raise RuntimeError("unreachable script generation state")


def _safe_model_schema(model: type[BaseModel]) -> dict[str, Any]:
    """Return a Claude output schema with every legacy code field removed."""
    schema = model.model_json_schema()

    def clean(node: Any) -> None:
        if isinstance(node, dict):
            properties = node.get("properties")
            if isinstance(properties, dict):
                properties.pop("custom_manim", None)
            required = node.get("required")
            if isinstance(required, list) and "custom_manim" in required:
                required.remove("custom_manim")
            for value in node.values():
                clean(value)
        elif isinstance(node, list):
            for value in node:
                clean(value)

    clean(schema)
    return schema



def _build_script_prompt(config: dict, idea: str | None = None) -> str:
    niche = config["niche"]
    style = config["visual_style"]
    editorial = config["editorial"]
    recent = _recent_video_summary(config)
    example = _schema_example()
    idea_line = f"VIDEO IDEA: {idea}\n\n" if idea else "Choose the strongest fresh idea in the configured niche.\n\n"
    recent_line = f"RECENT CHANNEL OUTPUTS TO DIFFER FROM:\n{recent}\n\n" if recent else ""
    return (
        "You are the lead short-form editor and motion-design planner for a premium media house. "
        "Create a factual, highly visual vertical reel. Return ONLY one JSON object.\n\n"
        f"{idea_line}{recent_line}"
        f"NICHE: {niche['topic']}\nAUDIENCE: {niche['audience']}\n"
        f"TONE: {niche['tone']}\nDESIRED FEELING: {niche['vibe']}\n"
        f"STYLE RULES: {'; '.join(niche['style_rules'])}\n"
        f"VISUAL IDENTITY: {style['description'].strip()}\n\n"
        "EDITORIAL RULES:\n"
        f"- Nominal scene durations sum to {editorial['target_duration_seconds'][0]}-"
        f"{editorial['target_duration_seconds'][1]} seconds.\n"
        f"- Hook is {editorial['max_hook_words']} words or fewer and designed to speak in under "
        f"{editorial['max_hook_seconds']} seconds. No greetings or setup.\n"
        f"- Every scene is {editorial['max_scene_words']} narration words or fewer; total narration "
        f"is {editorial['max_total_words']} words or fewer.\n"
        "- Use concrete nouns, proof, contrast and cause/effect. Avoid generic hype.\n"
        "- youtube_title must be 100 characters or fewer.\n"
        "- claims lists every checkable factual statement. source_url may be null; verification_query "
        "must make human verification easy. Never invent a source URL.\n"
        "- Pick a beat for each scene. First beat is hook; final beat is cta.\n"
        "- Use 2-3 photo_query values only for concrete physical subjects.\n"
        "- Every hero_scene also has a normal animation template fallback.\n"
        f"- Use at most {config['visuals']['max_hero_scenes']} hero_scene plans: the hook and the most "
        "important explanation/reveal.\n"
        "- NEVER output Python, JavaScript, shell, imports, expressions, or executable code. "
        "hero_scene is a closed JSON motion language only.\n\n"
        "ANIMATION TEMPLATES (normally do not repeat):\n"
        "hook_text, word_chain, neural_net, particle_flow, chat_typing, split_compare, "
        "counter_scale, orb_field, web_connect, icon_orbit, probability_bars, cta_follow.\n\n"
        "HERO JSON LANGUAGE:\n"
        "- element types: text, circle, dot, line, arrow, rounded_rect, bar.\n"
        "- x is -3.9..3.9; y is -2.4..5.2. Use color roles only: primary, secondary, text, dim, "
        "background, white, black.\n"
        "- action types: fade_in, fade_out, create, write, grow, move, scale, rotate, pulse, "
        "flash, set_color, wait. Actions are sequential; multiple targets animate together.\n"
        "- Keep 4-14 elements and 4-18 actions. Make the objects literally explain the narration.\n\n"
        "Choose one format: concept-explainer, myth-vs-fact, top-3-countdown, this-vs-that, "
        "quiz-reveal, or term-of-the-day. Rotate hook device, composition and color duo.\n\n"
        "Return this exact shape, replacing every example value:\n"
        + json.dumps(example, indent=2, ensure_ascii=False)
    )


def _build_editorial_prompt(script: Script, config: dict) -> str:
    editorial = config["editorial"]
    return (
        "Act as a skeptical senior producer deciding whether this reel is premium-media ready. "
        "Audit the script for hook speed, factual risk, clarity, narrative escalation, visual specificity, "
        "caption-friendly phrasing, repetition, metadata compliance and CTA quality. Then fix it.\n\n"
        "Hard constraints:\n"
        f"- target nominal duration {editorial['target_duration_seconds'][0]}-"
        f"{editorial['target_duration_seconds'][1]}s\n"
        f"- hook <= {editorial['max_hook_words']} words\n"
        f"- scene <= {editorial['max_scene_words']} words\n"
        f"- total <= {editorial['max_total_words']} words\n"
        "- YouTube title <= 100 characters\n"
        "- retain the JSON schema; no executable code; no invented source URLs\n"
        "- retain at most two hero_scene plans and keep each plan valid\n\n"
        "Return ONLY JSON with this shape:\n"
        '{"score": 0.0, "verdict": "string", "issues": [{"severity": "high|medium|low", '
        '"issue": "string", "fix": "string"}], "changes_made": ["string"], '
        '"corrected_script": <complete corrected script object>}\n\n'
        "SCRIPT TO REVIEW:\n"
        + script.model_dump_json(indent=2)
    )


def _build_timing_rewrite_prompt(script: Script, timing: dict, config: dict) -> str:
    editorial = config["editorial"]
    minimum, maximum = editorial["target_duration_seconds"]
    max_hook = float(editorial["max_hook_seconds"])
    max_scene = float(editorial["max_scene_seconds"])
    total = float(timing["total_duration_seconds"])
    rows: list[str] = []
    fixes: list[str] = []
    for item in timing["scenes"]:
        index = item["scene_index"]
        speech = float(item.get("speech_duration_seconds", item["duration_seconds"]))
        words = int(item.get("word_count") or len(str(item.get("narration_text", "")).split()))
        rate = float(item.get("words_per_second") or words / max(speech, 0.001))
        limit = max_hook if index == 0 else max_scene
        # Size every budget from the scene's own measured rate: the same voice
        # reads different lines at very different speeds, so a global
        # words-per-second figure would under- or over-cut individual scenes.
        ceiling = max(3, int(limit * rate * 0.95))
        rows.append(
            f"scene {index}: speech={speech:.2f}s in {words} words at {rate:.2f} words/sec; "
            f"its {limit:.1f}s limit is about {ceiling} words"
        )
        if speech > limit:
            fixes.append(
                f"scene {index} runs {speech:.2f}s against a {limit:.1f}s limit; "
                f"rewrite it in at most {ceiling} words (it currently has {words})"
            )
    aim = (float(minimum) + float(maximum)) / 2
    if total < float(minimum):
        budget_note = (
            f"The timeline is {total:.2f}s, which is SHORT of the {minimum}s minimum. Add roughly "
            f"{aim - total:.1f}s of speech by expanding the scenes with the most spare room, using "
            "their word ceilings above. Do not add a scene."
        )
    elif total > float(maximum):
        budget_note = (
            f"The timeline is {total:.2f}s, which is OVER the {maximum}s maximum. Remove roughly "
            f"{total - aim:.1f}s of speech."
        )
    else:
        budget_note = (
            f"The timeline is {total:.2f}s, already inside {minimum}-{maximum}s. Trimming the scenes "
            "below will pull it down, so grow scenes that have spare room by about as much as you "
            "cut, and keep the total in range."
        )
    budget_note += (
        f" Aim for about {aim:.0f}s overall and leave each line a little under its own ceiling. "
        "Renders drift by a few percent, so anything sized exactly at a limit fails next time."
    )
    return (
        "You are a dialogue editor. Rewrite ONLY narration_text, hook_text, youtube_title, "
        "youtube_description and hashtags so the next TTS render lands inside the target. "
        "Keep scene count/order, beats, durations, all visual_prompt/photo_query/animation/hero_scene "
        "objects, claims, style and video_format unchanged. Preserve factual meaning. Return ONLY the "
        "complete Script JSON object.\n\n"
        f"Every scene must finish inside {max_scene}s of speech, the hook inside {max_hook}s, and the "
        f"whole timeline inside {minimum}-{maximum}s. Both ends of the total are enforced: coming in "
        "under the minimum fails just as hard as running over the maximum.\n\n"
        + budget_note + "\n\n"
        "Spoken length is not word count. Digits and capitalised acronyms are the usual trap: "
        "'2023' is spoken as several words and 'ChatGPT' is spelled out letter by letter. Write "
        "numbers as words and avoid acronyms other than AI. Punctuation costs time too: a comma "
        "adds about half a second in this voice and an em dash more, so do not introduce new "
        "punctuation into a line that is already close to its ceiling.\n\n"
        "Leave any line that is already inside its limit alone unless the budget note above says "
        "the total must move. Rewriting a compliant line usually pushes it out of range.\n\n"
        "Measured render:\n- " + "\n- ".join(rows) + "\n\n"
        + ("MUST FIX:\n- " + "\n- ".join(fixes) + "\n\n" if fixes else "")
        + "CURRENT SCRIPT:\n" + script.model_dump_json(indent=2)
    )


def _schema_example() -> dict:
    """A complete valid example; models must replace every value."""
    return {
        "title": "Why your phone guesses your next word",
        "video_format": "concept-explainer",
        "hook_text": "Your keyboard is gambling on every word.",
        "scenes": [
            {
                "beat": "hook",
                "narration_text": "Your keyboard is gambling on every word.",
                "visual_prompt": "A phone keyboard with three glowing candidate words, cinematic portrait frame.",
                "duration_seconds": 3.5,
                "animation": {
                    "template": "probability_bars",
                    "params": {"words": ["pizza", "home", "later"], "weights": [0.62, 0.25, 0.13], "kicker": "EVERY TAP"},
                },
                "hero_scene": {
                    "kicker": "LIVE PREDICTION",
                    "elements": [
                        {"id": "phone", "type": "rounded_rect", "x": 0, "y": 1.1, "width": 5.6, "height": 3.4, "color": "dim", "fill_color": "background", "fill_opacity": 0.65},
                        {"id": "word_a", "type": "text", "text": "PIZZA", "x": -2.0, "y": 1.1, "color": "primary", "font_scale": 0.6},
                        {"id": "word_b", "type": "text", "text": "HOME", "x": 0, "y": 1.1, "color": "dim", "font_scale": 0.6},
                        {"id": "word_c", "type": "text", "text": "LATER", "x": 2.0, "y": 1.1, "color": "dim", "font_scale": 0.6},
                    ],
                    "actions": [
                        {"type": "create", "targets": ["phone"], "duration": 0.5},
                        {"type": "fade_in", "targets": ["word_a", "word_b", "word_c"], "duration": 0.6, "lag_ratio": 0.12},
                        {"type": "pulse", "targets": ["word_a"], "duration": 0.7, "scale": 1.22},
                        {"type": "flash", "targets": ["word_a"], "duration": 0.5},
                        {"type": "wait", "duration": 0.5},
                    ],
                },
                "photo_query": None,
            },
            {
                "beat": "analogy",
                "narration_text": "Think of autocomplete as a tiny bookmaker inside your phone.",
                "visual_prompt": "A friendly bookmaker-style odds board inside a phone, clearly educational.",
                "duration_seconds": 7.0,
                "animation": {"template": "chat_typing", "params": {"text": "Dinner will be...", "kicker": "THE ANALOGY"}},
                "hero_scene": None,
                "photo_query": None,
            },
            {
                "beat": "mechanism",
                "narration_text": "It scores possible next words from patterns in earlier text.",
                "visual_prompt": "Candidate words flowing into a ranked list with visible scores.",
                "duration_seconds": 7.0,
                "animation": {"template": "word_chain", "params": {"words": ["many", "possible", "next", "words"], "kicker": "THE RANKING"}},
                "hero_scene": None,
                "photo_query": None,
            },
            {
                "beat": "evidence",
                "narration_text": "The highest score wins, then the contest starts again.",
                "visual_prompt": "A ranked candidate counter selecting one word and resetting.",
                "duration_seconds": 7.0,
                "animation": {"template": "counter_scale", "params": {"end_value": 1000, "label": "candidates ranked", "kicker": "EVERY STEP"}},
                "hero_scene": None,
                "photo_query": None,
            },
            {
                "beat": "reveal",
                "narration_text": "Repeat that loop at huge scale and structure appears.",
                "visual_prompt": "A simple loop multiplying into an organized glowing network.",
                "duration_seconds": 7.0,
                "animation": {"template": "particle_flow", "params": {"label": "simple loop, huge scale", "kicker": "THE REVEAL"}},
                "hero_scene": None,
                "photo_query": None,
            },
            {
                "beat": "takeaway",
                "narration_text": "Fluent output is still a prediction, not proof.",
                "visual_prompt": "A clear split between a prediction badge and a verified-proof badge.",
                "duration_seconds": 7.0,
                "animation": {"template": "split_compare", "params": {"left_label": "prediction", "right_label": "proof", "kicker": "REMEMBER"}},
                "hero_scene": None,
                "photo_query": None,
            },
            {
                "beat": "cta",
                "narration_text": "Follow for one useful AI idea a day.",
                "visual_prompt": "A clean follow button with a subtle pulse, portrait frame.",
                "duration_seconds": 7.0,
                "animation": {"template": "cta_follow", "params": {"text": "one useful idea daily"}},
                "hero_scene": None,
                "photo_query": None,
            },
        ],
        "claims": [
            {
                "statement": "Predictive keyboards rank likely next words.",
                "verification_query": "how predictive text ranks next word candidates",
                "risk": "low",
                "source_url": None,
                "source_title": None,
            }
        ],
        "youtube_title": "Your Keyboard Gambles on Every Word #Shorts",
        "youtube_description": "A simple explanation of next-word prediction.",
        "hashtags": ["#Shorts", "#AI", "#Explained"],
        "style": {
            "accent_primary": "#00E5FF",
            "accent_secondary": "#7B2FFF",
            "voice_id": "af_bella",
            "speaking_rate": 1.05,
        },
    }


def _template_script(config: dict) -> Script:
    style_suffix = f"{config['visual_style']['description'].strip()} 9:16 vertical."
    beats = [
        ("hook", "AI does not think ahead. It bets on what comes next.", 3.0, "probability_bars", {"words": ["cat", "car", "cake"], "weights": [0.62, 0.24, 0.14], "kicker": "ONE TOKEN AHEAD"}),
        ("analogy", "Picture autocomplete as a tiny bookmaker inside your keyboard.", 5.5, "chat_typing", {"text": "The meeting starts...", "kicker": "THE ANALOGY"}),
        ("mechanism", "It scores many possible next words from patterns it learned.", 6.0, "word_chain", {"words": ["many", "possible", "next", "words"], "kicker": "THE RANKING"}),
        ("evidence", "The highest score wins, then the whole contest starts again.", 5.5, "counter_scale", {"end_value": 1000, "label": "candidates ranked", "kicker": "EVERY STEP"}),
        ("comparison", "That can look like planning, even though each move is local.", 6.0, "split_compare", {"left_label": "looks planned", "right_label": "chosen now", "kicker": "THE ILLUSION"}),
        ("reveal", "Scale this simple loop billions of times and surprising structure appears.", 6.0, "particle_flow", {"label": "simple loop, huge scale", "kicker": "THE REVEAL"}),
        ("consequence", "It also explains confident mistakes: a likely answer is not always true.", 6.0, "web_connect", {"label": "likely is not verified", "kicker": "THE CATCH"}),
        ("takeaway", "So treat fluent output as a prediction, not proof.", 5.0, "orb_field", {"label": "prediction, not proof", "kicker": "REMEMBER THIS"}),
        ("cta", "Follow for one useful AI idea a day.", 4.0, "cta_follow", {"text": "one useful idea daily"}),
    ]
    scenes = [
        Scene(
            beat=beat,
            narration_text=text,
            visual_prompt=f"Literal editorial visualization of: {text} {style_suffix}",
            duration_seconds=duration,
            animation=SceneAnimation(template=template, params=params),
        )
        for beat, text, duration, template, params in beats
    ]
    return Script(
        title="[DRY RUN] AI predicts one token at a time",
        video_format="concept-explainer",
        hook_text=scenes[0].narration_text,
        scenes=scenes,
        claims=[
            Claim(
                statement="Language models rank possible next tokens from learned patterns.",
                verification_query="language model next token probability explanation",
                risk="low",
            )
        ],
        youtube_title="AI Predicts One Token at a Time #Shorts",
        youtube_description="A dry-run demonstration of the reel pipeline using a simple AI concept.",
        hashtags=["#Shorts", "#AI", "#Explained"],
        style=ScriptStyle(
            accent_primary="#00E5FF",
            accent_secondary="#7B2FFF",
            voice_id="af_bella",
            speaking_rate=1.05,
        ),
    )


def _call_ollama(prompt: str, config: dict) -> str:
    import requests

    base = str(config["model"]["ollama_url"]).rstrip("/")
    response = requests.post(
        f"{base}/api/generate",
        json={
            "model": config["model"]["ollama_model"],
            "prompt": prompt,
            "stream": False,
            "format": "json",
            "options": {"temperature": 0.35, "num_ctx": 32768},
        },
        timeout=600,
    )
    response.raise_for_status()
    payload = response.json()
    return str(payload["response"])


def _call_fal_llm(prompt: str, config: dict) -> str:
    import fal_client

    result = fal_client.subscribe(
        "fal-ai/any-llm",
        arguments={"model": config["model"].get("script_model", "default"), "prompt": prompt},
    )
    return str(result["output"])


def _recent_video_summary(config: dict, limit: int = 8) -> str:
    rows: list[str] = []
    seen: set[str] = set()
    candidates: list[Path] = []
    for base in {config["pipeline"]["output_dir"], config["pipeline"].get("queue_dir", "videos")}:
        path = Path(base)
        if path.is_dir():
            candidates.extend(path.glob("*/script.json"))
    for path in sorted(candidates, key=lambda item: item.stat().st_mtime, reverse=True):
        if path.parent.name in seen:
            continue
        seen.add(path.parent.name)
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            templates = [
                (scene.get("animation") or {}).get("template", "photo/generated")
                for scene in data.get("scenes", [])
            ]
            style = data.get("style") or {}
            rows.append(
                f"- {data.get('title', path.parent.name)!r}: format={data.get('video_format', '?')}, "
                f"hook={templates[0] if templates else '?'}, templates={','.join(dict.fromkeys(templates))}, "
                f"accent={style.get('accent_primary', 'default')}, voice={style.get('voice_id', 'default')}"
            )
        except (OSError, json.JSONDecodeError):
            continue
        if len(rows) >= limit:
            break
    return "\n".join(rows)


def _last_video_style(config: dict) -> dict:
    summary_paths: list[Path] = []
    for base in {config["pipeline"]["output_dir"], config["pipeline"].get("queue_dir", "videos")}:
        path = Path(base)
        if path.is_dir():
            summary_paths.extend(path.glob("*/script.json"))
    for path in sorted(summary_paths, key=lambda item: item.stat().st_mtime, reverse=True):
        try:
            style = json.loads(path.read_text(encoding="utf-8")).get("style")
            if style:
                return style
        except (OSError, json.JSONDecodeError):
            pass
    return {}


def _enforce_style_rotation(script: Script, config: dict) -> Script:
    if script.style is None:
        return script
    last = _last_video_style(config)
    if script.style.accent_primary == last.get("accent_primary"):
        primaries = [duo[0] for duo in ACCENT_DUOS]
        index = (primaries.index(script.style.accent_primary) + 1) % len(ACCENT_DUOS) if script.style.accent_primary in primaries else 0
        script.style.accent_primary, script.style.accent_secondary = ACCENT_DUOS[index]
    if script.style.voice_id not in FEMALE_VOICES:
        script.style.voice_id = next((voice for voice in FEMALE_VOICES if voice != last.get("voice_id")), FEMALE_VOICES[0])
    elif script.style.voice_id == last.get("voice_id"):
        index = (FEMALE_VOICES.index(script.style.voice_id) + 1) % len(FEMALE_VOICES)
        script.style.voice_id = FEMALE_VOICES[index]
    return script


def _resolve_collision(run_id: str, config: dict) -> str:
    candidate, number = run_id, 2
    while (Path(config["pipeline"]["output_dir"]) / candidate).exists():
        candidate = f"{run_id}-{number}"
        number += 1
    return candidate


def _parse_json_object(text: str) -> dict:
    stripped = text.strip()
    if stripped.startswith("```"):
        stripped = re.sub(r"^```(?:json)?\s*", "", stripped, flags=re.IGNORECASE)
        stripped = re.sub(r"\s*```$", "", stripped)
    try:
        payload = json.loads(stripped)
    except json.JSONDecodeError:
        start, end = stripped.find("{"), stripped.rfind("}")
        if start < 0 or end <= start:
            raise
        payload = json.loads(stripped[start : end + 1])
    if not isinstance(payload, dict):
        raise ValueError("model output must be a JSON object")
    return payload


def _issue_text(issues: list[QualityIssue]) -> str:
    return "; ".join(issue.message for issue in issues)


def _normalise_words(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def _sha256(text: str) -> str:
    import hashlib

    return hashlib.sha256(text.encode("utf-8")).hexdigest()
