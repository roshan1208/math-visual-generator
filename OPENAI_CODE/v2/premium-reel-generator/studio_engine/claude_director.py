from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any, TypeVar

from pydantic import BaseModel, ValidationError

from .config import StudioConfig
from .models import ClaimResearchBundle, ClaudeVisualReview, EditPlan, StoryBlueprint
from .utils import PipelineError, atomic_json, read_json, run, safe_env, temp_directory, which

T = TypeVar("T", bound=BaseModel)


def _error_digest(exc: ValidationError, limit: int = 12) -> str:
    lines = []
    for err in exc.errors()[:limit]:
        location = ".".join(str(part) for part in err.get("loc", ()))
        lines.append(f"- {location}: {err.get('msg', '')}")
    return "\n".join(lines) or "- unspecified validation failure"


def _first_error(exc: ValidationError | None) -> str:
    if exc is None:
        return "unknown validation failure"
    errors = exc.errors()
    if not errors:
        return "unknown validation failure"
    location = ".".join(str(part) for part in errors[0].get("loc", ()))
    return f"{location}: {errors[0].get('msg', '')}"


class ClaudeDirector:
    """Use Claude Code as an editorial director with constrained structured output.

    Normal planning runs with all tools disabled. Visual review runs in a temporary
    directory containing only review artifacts and grants the Read tool only.
    """

    def __init__(self, config: StudioConfig):
        self.config = config
        self.executable = which("claude")
        self._help = ""
        if self.executable:
            try:
                self._help = (run([self.executable, "--help"], timeout=20).stdout or "")
            except Exception:
                self._help = ""

    @property
    def available(self) -> bool:
        return bool(self.executable and self.config.claude.enabled)

    def _supports(self, flag: str) -> bool:
        return flag in self._help

    @staticmethod
    def _extract_json(text: str) -> Any:
        text = text.strip()
        try:
            payload = json.loads(text)
        except json.JSONDecodeError:
            match = re.search(r"\{.*\}", text, flags=re.DOTALL)
            if not match:
                raise PipelineError("Claude did not return JSON")
            payload = json.loads(match.group(0))
        if isinstance(payload, dict):
            for key in ("structured_output", "result", "content", "output"):
                value = payload.get(key)
                if isinstance(value, dict):
                    return value
                if isinstance(value, str):
                    try:
                        return json.loads(value)
                    except json.JSONDecodeError:
                        pass
        return payload

    def _invoke(
        self,
        prompt: str,
        model_type: type[T],
        *,
        cwd: Path | None = None,
        allow_read: bool = False,
        allow_web: bool = False,
    ) -> T:
        if not self.available or not self.executable:
            raise PipelineError("Claude Code is not available or is disabled")
        schema = model_type.model_json_schema()
        # The prompt goes over stdin, not argv: an edit plan or story serialised into
        # the command line blows past the ~32k character CreateProcess limit on
        # Windows and fails with "The filename or extension is too long".
        command = [self.executable, "-p"]
        if self._supports("--output-format"):
            command += ["--output-format", "json"]
        if self._supports("--json-schema"):
            command += ["--json-schema", json.dumps(schema, separators=(",", ":"))]
        if self._supports("--max-turns"):
            command += ["--max-turns", str(self.config.claude.max_turns)]
        if self.config.claude.model and self._supports("--model"):
            command += ["--model", self.config.claude.model]
        if self._supports("--no-session-persistence"):
            command += ["--no-session-persistence"]
        if self._supports("--dangerously-skip-permissions"):
            # Never add this flag. Presence is explicitly checked to avoid a future
            # refactor accidentally enabling it.
            pass
        allowed=[]
        if allow_read:
            allowed.append("Read")
        if allow_web:
            allowed.extend(["WebSearch","WebFetch"])
        if allowed and self._supports("--allowedTools"):
            command += ["--allowedTools", ",".join(allowed)]
        elif allowed and self._supports("--allowed-tools"):
            command += ["--allowed-tools", ",".join(allowed)]
        blocked_tools=["Bash","Write","Edit","MultiEdit","NotebookEdit"]
        if not allow_web:
            blocked_tools.extend(["WebFetch","WebSearch"])
        if self._supports("--disallowedTools"):
            command += ["--disallowedTools", ",".join(blocked_tools)]
        elif self._supports("--disallowed-tools"):
            command += ["--disallowed-tools", ",".join(blocked_tools)]

        # Web research fans out a search and several fetches per claim, so it gets
        # its own budget rather than the one sized for a single planning call.
        timeout = (
            self.config.claude.research_timeout_seconds
            if allow_web
            else self.config.claude.timeout_seconds
        )
        # JSON Schema pins types but cannot express the cross-field rules the models
        # enforce (shot length, transition length, timing order). When one trips,
        # hand the validator's own message back and let Claude repair it rather than
        # discarding a run that already holds research, voice and a rendered plan.
        attempt_prompt = prompt
        last_error: ValidationError | None = None
        for attempt in range(1 + max(0, self.config.claude.validation_retries)):
            with temp_directory("claude-director-") as default_tmp:
                work = cwd or Path(default_tmp)
                try:
                    proc = run(
                        command,
                        cwd=work,
                        env=safe_env(keep_auth=True),
                        timeout=timeout,
                        input=attempt_prompt,
                    )
                except subprocess.TimeoutExpired as exc:
                    knob = "claude.research_timeout_seconds" if allow_web else "claude.timeout_seconds"
                    raise PipelineError(
                        f"Claude did not finish {model_type.__name__} within {timeout}s. "
                        f"Raise {knob} in the config, or re-run with --no-claude to skip "
                        "Claude planning entirely."
                    ) from exc
            payload = self._extract_json(proc.stdout or "")
            try:
                return model_type.model_validate(payload)
            except ValidationError as exc:
                last_error = exc
                print(
                    f"  {model_type.__name__} failed validation "
                    f"(attempt {attempt + 1}): {_first_error(exc)}"
                )
                attempt_prompt = (
                    f"{prompt}\n\nYour previous response was rejected by the schema's "
                    f"semantic validators:\n{_error_digest(exc)}\n"
                    "Return the complete corrected object. Change only what is needed to "
                    "satisfy these rules and keep every other value identical."
                )
        raise PipelineError(
            f"Claude returned an invalid {model_type.__name__} after "
            f"{1 + max(0, self.config.claude.validation_retries)} attempts: {_first_error(last_error)}"
        )

    def create_story(self, topic: str, target_seconds: float) -> StoryBlueprint:
        prompt = f"""
You are the senior story editor and voice director for a premium vertical-video studio.
Create a {target_seconds:.0f}-second reel about: {topic!r}.

Non-negotiable editorial rules:
- The first spoken sentence must create a specific curiosity gap in under 3 seconds.
- Every sentence must advance the idea; no generic filler, greetings, or repeated claims.
- Build an emotional arc: curiosity -> tension/stakes -> clarity/reveal -> satisfying payoff.
- Write for natural speech, not an article. Use varied sentence length and deliberate pauses.
- Break narration into delivery beats. Give each beat an emotion, intensity, pace, pitch,
  pauses, exact emphasis words, and an actionable delivery note for the voice engine.
- Prefer concrete, visually depictable language. Avoid visuals that would only show a
  generic glowing brain, random nodes, code rain, or decorative AI imagery.
- Flag factual claims for verification. Do not invent citations.
- Title must be at most 100 characters.
- End with a topic-specific CTA, not simply 'follow for more'.

Return only data matching the supplied JSON Schema.
These edit-rhythm limits are checked programmatically and reject the plan:
- at most 42% of shots may carry a sound_cue other than "none"
- at most 42% of shots after the first may use a transition_in other than cut/match_cut
- at most 28% of shots may use kinetic_type
- never three consecutive shots with the same source, nor three consecutive
  identical non-cut transitions
- the opening shot must be shorter than the hook limit, and at least two shots
  must start within the first 3 seconds
- a pattern_interrupt/compare/reveal/payoff shot must occur at least every 9 seconds
These rules are enforced after the schema and are not expressible in it:
- every shot must satisfy 0.35 <= (end - start) <= 5.5 seconds
- transition_duration must be <= 0.45 * (end - start) for that same shot
- shots must be contiguous and ordered, and end must be greater than start
""".strip()
        return self._invoke(prompt, StoryBlueprint)

    def research_claims(self, story: StoryBlueprint) -> ClaimResearchBundle:
        claims=[claim.model_dump(mode="json") for claim in story.claims if claim.needs_verification]
        if not claims:
            return ClaimResearchBundle()
        prompt=f"""
You are the fact-checking researcher for a premium media reel. Research only the claims below.
Use WebSearch and WebFetch. Prefer primary sources, peer-reviewed papers, official documentation,
government data, or highly reputable institutions. Do not fabricate URLs or source titles.
Separate unresolved claims instead of stretching a weak source. A URL must directly support the
claim, not merely discuss the general topic. Return concise research data only.

Use exactly three channels, and put each finding in only one:
- claims: supported. Repeat the claim text VERBATIM as given below, with directly-supporting URLs.
- unresolved_claims: you could not source it, or a source contradicts it. These STOP the
  production run, so use this only for a claim that must not air as written. Quote the claim and
  say briefly why, including a recommended rewrite when a source contradicts it.
- advisories: everything else worth telling the editor - figures that will go stale, phrasing
  risks, missing context. These do NOT stop the run. Anything that is not itself a claim from
  the list below belongs here, never in unresolved_claims.

CLAIMS: {json.dumps(claims,ensure_ascii=False)}
""".strip()
        return self._invoke(prompt,ClaimResearchBundle,allow_web=True)

    def retime_story(
        self, story: StoryBlueprint, actual_seconds: float, target_seconds: float
    ) -> StoryBlueprint:
        prompt = f"""
You are the senior voice editor for a premium vertical reel. The approved story below was
spoken in {actual_seconds:.2f} seconds, but the intended duration is {target_seconds:.2f}
seconds. Rewrite only as much as necessary to land within 5 percent of the target. Preserve
the central facts, emotional arc, strongest hook, concrete visual language, and topic-specific
CTA. Remove filler before removing useful information. If lengthening, add insight rather than
repetition. Reset all start/end timing fields to null because speech will be synthesized again.
Keep delivery direction expressive and varied.

STORY: {json.dumps(story.model_dump(mode='json'), ensure_ascii=False)}

Return only data matching the supplied JSON Schema.
These edit-rhythm limits are checked programmatically and reject the plan:
- at most 42% of shots may carry a sound_cue other than "none"
- at most 42% of shots after the first may use a transition_in other than cut/match_cut
- at most 28% of shots may use kinetic_type
- never three consecutive shots with the same source, nor three consecutive
  identical non-cut transitions
- the opening shot must be shorter than the hook limit, and at least two shots
  must start within the first 3 seconds
- a pattern_interrupt/compare/reveal/payoff shot must occur at least every 9 seconds
These rules are enforced after the schema and are not expressible in it:
- every shot must satisfy 0.35 <= (end - start) <= 5.5 seconds
- transition_duration must be <= 0.45 * (end - start) for that same shot
- shots must be contiguous and ordered, and end must be greater than start
""".strip()
        result = self._invoke(prompt, StoryBlueprint)
        for beat in result.narration:
            beat.start = None
            beat.end = None
        return result

    def create_edit_plan(
        self,
        story: StoryBlueprint,
        beat_times: list[float],
        duration: float,
        available_sources: list[str],
    ) -> EditPlan:
        timing = [
            {
                "id": beat.id,
                "text": beat.text,
                "start": beat.start,
                "end": beat.end,
                "emotion": beat.emotion.value,
                "intensity": beat.intensity,
                "emphasis": beat.emphasis,
            }
            for beat in story.narration
        ]
        prompt = f"""
You are the lead editor of a premium, fast-paced vertical documentary reel.
Design the complete shot-level edit after narration timing and music beats are known.

STORY:
{json.dumps(story.model_dump(mode='json'), ensure_ascii=False)}

EXACT NARRATION TIMING:
{json.dumps(timing, ensure_ascii=False)}

MUSIC BEATS (seconds):
{json.dumps([round(v, 3) for v in beat_times[:300]])}

FINAL DURATION: {duration:.3f} seconds
AVAILABLE VISUAL SOURCES: {json.dumps(available_sources)}

Rules:
- Use 2-5 shots per narration beat, normally 0.55-3.25 seconds each.
- In the first 3 seconds, use at least two visually different shots or one exceptional
  continuous reveal. Make the first frame immediately understandable without audio.
- Cut on meaningful words, musical beats, motion, gaze, or graphic matches—not randomly.
- Each shot must explain, prove, demonstrate, emotionally reinforce, or interrupt a pattern.
- Use real moving footage when reality is the point; use motion graphics or diagrams when
  explanation is the point; use kinetic type only for a few high-value words.
- Avoid three consecutive shots from the same source family or with the same composition.
- Do not use generic stock search queries. Specify subject, action, setting, framing, light,
  and emotion. Generated prompts must describe a single controllable shot, not a collage.
- Transitions must be motivated and restrained. Most edits should be clean cuts or match cuts.
- Include sound cues only where they create emphasis. Do not add a whoosh to every cut.
- Preserve lower-screen caption safety and important faces/objects.
- Cover the timeline continuously from 0 to {duration:.3f} seconds.

Return only data matching the supplied JSON Schema.
These edit-rhythm limits are checked programmatically and reject the plan:
- at most 42% of shots may carry a sound_cue other than "none"
- at most 42% of shots after the first may use a transition_in other than cut/match_cut
- at most 28% of shots may use kinetic_type
- never three consecutive shots with the same source, nor three consecutive
  identical non-cut transitions
- the opening shot must be shorter than the hook limit, and at least two shots
  must start within the first 3 seconds
- a pattern_interrupt/compare/reveal/payoff shot must occur at least every 9 seconds
These rules are enforced after the schema and are not expressible in it:
- every shot must satisfy 0.35 <= (end - start) <= 5.5 seconds
- transition_duration must be <= 0.45 * (end - start) for that same shot
- shots must be contiguous and ordered, and end must be greater than start
""".strip()
        return self._invoke(prompt, EditPlan)

    def revise_edit_plan(
        self,
        plan: EditPlan,
        story: StoryBlueprint,
        review: ClaudeVisualReview,
        beat_times: list[float],
    ) -> EditPlan:
        prompt = f"""
You are revising a premium vertical-video edit after a strict storyboard review.
Do not rewrite narration or alter total duration. Correct every blocking issue and weak shot.
Keep strong decisions. Increase visual specificity, continuity, source diversity, and hook
clarity without adding visual clutter.

STORY: {json.dumps(story.model_dump(mode='json'), ensure_ascii=False)}
CURRENT PLAN: {json.dumps(plan.model_dump(mode='json'), ensure_ascii=False)}
REVIEW: {json.dumps(review.model_dump(mode='json'), ensure_ascii=False)}
MUSIC BEATS: {json.dumps([round(v, 3) for v in beat_times[:300]])}

Return only a complete revised edit plan matching the supplied JSON Schema.
These edit-rhythm limits are checked programmatically and reject the plan:
- at most 42% of shots may carry a sound_cue other than "none"
- at most 42% of shots after the first may use a transition_in other than cut/match_cut
- at most 28% of shots may use kinetic_type
- never three consecutive shots with the same source, nor three consecutive
  identical non-cut transitions
- the opening shot must be shorter than the hook limit, and at least two shots
  must start within the first 3 seconds
- a pattern_interrupt/compare/reveal/payoff shot must occur at least every 9 seconds
These rules are enforced after the schema and are not expressible in it:
- every shot must satisfy 0.35 <= (end - start) <= 5.5 seconds
- transition_duration must be <= 0.45 * (end - start) for that same shot
- shots must be contiguous and ordered, and end must be greater than start
""".strip()
        return self._invoke(prompt, EditPlan)

    def review_visuals(
        self,
        contact_sheet: Path,
        plan_path: Path,
        metrics_path: Path,
        phase: str,
    ) -> ClaudeVisualReview:
        if not self.available:
            raise PipelineError("Claude visual review requested but Claude is unavailable")
        with temp_directory("claude-visual-review-") as tmp:
            root = Path(tmp)
            image_target = root / contact_sheet.name
            plan_target = root / "edit_plan.json"
            metrics_target = root / "metrics.json"
            shutil.copy2(contact_sheet, image_target)
            shutil.copy2(plan_path, plan_target)
            shutil.copy2(metrics_path, metrics_target)
            prompt = f"""
Act as an unforgiving creative director reviewing the {phase} of a premium 9:16 reel.
Use the Read tool to inspect {image_target.name}, edit_plan.json, and metrics.json.
Judge what is actually visible, not what the plan claims.

Score these separately: first-frame/hook power, visual specificity, edit rhythm inferred from
frame progression, caption readability, and premium finish. Look for template repetition,
generic AI imagery, weak framing, inconsistent typography, empty areas, low-information
shots, accidental crops, visually repeated shots, or decorative motion that fails to explain.
A score of 8.5 means publishable by a demanding premium media brand. Do not inflate scores.
List exact shot IDs that need work and concrete revisions. Any legal/provenance warning,
unreadable caption, blank frame, or obvious low-resolution asset is blocking.
Return only data matching the supplied JSON Schema.
These edit-rhythm limits are checked programmatically and reject the plan:
- at most 42% of shots may carry a sound_cue other than "none"
- at most 42% of shots after the first may use a transition_in other than cut/match_cut
- at most 28% of shots may use kinetic_type
- never three consecutive shots with the same source, nor three consecutive
  identical non-cut transitions
- the opening shot must be shorter than the hook limit, and at least two shots
  must start within the first 3 seconds
- a pattern_interrupt/compare/reveal/payoff shot must occur at least every 9 seconds
These rules are enforced after the schema and are not expressible in it:
- every shot must satisfy 0.35 <= (end - start) <= 5.5 seconds
- transition_duration must be <= 0.45 * (end - start) for that same shot
- shots must be contiguous and ordered, and end must be greater than start
""".strip()
            return self._invoke(prompt, ClaudeVisualReview, cwd=root, allow_read=True)
