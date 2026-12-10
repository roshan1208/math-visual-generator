from __future__ import annotations

import json
import traceback
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from .alignment import align_words
from .assets import AssetBundle, acquire_assets
from .audio_master import mix_audio, mux_final
from .captions import burn_captions, create_ass
from .claude_director import ClaudeDirector
from .config import StudioConfig
from .models import ClaudeVisualReview, EditPlan, StoryBlueprint, VisualSource
from .music import MusicResult, select_music
from .planner import available_sources, deterministic_edit_plan, snap_plan_to_beats, validate_edit_quality
from .qc import run_qc
from .renderer import render_picture
from .sound_design import create_sfx_track
from .story import deterministic_story
from .storyboard import render_storyboard
from .utils import PipelineError, QualityGateError, atomic_json, ensure_dir, slugify
from .voice import VoiceRenderResult, render_voice


@dataclass(slots=True)
class PipelineResult:
    output_dir: Path
    final_video: Path
    qc_report: Path
    contact_sheet: Path
    passed: bool


def _same_claim(researched: str, original: str) -> bool:
    """Match a researched claim back to its source claim.

    Compared on collapsed whitespace and without trailing punctuation: the
    researcher is asked to echo the text verbatim, but a stray period would
    otherwise drop a fully-sourced claim into the blocking set.
    """
    def norm(value: str) -> str:
        return " ".join(value.split()).strip().strip(".,;:!?\"'").lower()
    return norm(researched) == norm(original)


def _save_state(root: Path, stage: str, status: str = "running", detail: str = "") -> None:
    atomic_json(root / "run_state.json", {
        "stage": stage,
        "status": status,
        "detail": detail,
        "updated_at": datetime.now(timezone.utc).isoformat(),
    })


def _write_approval_template(root: Path, qc_passed: bool) -> None:
    atomic_json(root / "approval.template.json", {
        "approved": False,
        "reviewer": "",
        "reviewed_at": "",
        "qc_passed": qc_passed,
        "visuals_approved": False,
        "audio_approved": False,
        "factual_claims_verified": False,
        "asset_rights_verified": False,
        "notes": "",
    })


def _review_passes(review: ClaudeVisualReview, config: StudioConfig) -> bool:
    return (
        review.verdict == "pass"
        and review.overall_score >= config.quality.minimum_claude_visual_score
        and not review.blocking_issues
    )


def _sources_allowed(plan: EditPlan, sources: list[VisualSource]) -> list[str]:
    allowed = set(sources)
    return [shot.id for shot in plan.shots if shot.source not in allowed]


def run_pipeline(
    topic: str,
    config: StudioConfig,
    *,
    target_seconds: float = 36.0,
    dry_run: bool = False,
    use_claude: bool = True,
    plan_only: bool = False,
    skip_final_review: bool = False,
) -> PipelineResult:
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    root = ensure_dir(Path(config.output_dir) / f"{slugify(topic)}-{timestamp}")
    _save_state(root, "initializing")
    atomic_json(root / "effective_config.json", config.to_dict())
    director = ClaudeDirector(config)
    if use_claude and config.claude.enabled and config.studio_mode and not director.available:
        raise QualityGateError("Studio mode requires authenticated Claude Code for editorial direction")

    try:
        _save_state(root, "story")
        if dry_run or not use_claude or not director.available:
            story = deterministic_story(topic, target_seconds)
        else:
            story = director.create_story(topic, target_seconds)
        atomic_json(root / "story.initial.json", story)
        if not dry_run and director.available and story.claims:
            _save_state(root, "claim_research")
            research=director.research_claims(story)
            atomic_json(root / "claim_research.json",research)
            for note in research.advisories:
                print(f"  research advisory: {note}")
            unresolved=set(research.unresolved_claims)
            for claim in story.claims:
                match=next((item for item in research.claims if _same_claim(item.claim_text,claim.text)),None)
                if match:
                    claim.source_urls=list(match.source_urls)
                elif claim.needs_verification:
                    unresolved.add(claim.text)
            if config.studio_mode and unresolved:
                raise QualityGateError("Unresolved factual claims: "+" | ".join(sorted(unresolved)))
        elif config.studio_mode:
            unresolved=[claim.text for claim in story.claims if claim.needs_verification and not claim.source_urls]
            if unresolved:
                raise QualityGateError("Factual claims require source research: "+" | ".join(unresolved))

        _save_state(root, "voice")
        voice = render_voice(story, root / "voice", config, dry_run=dry_run)
        # One evidence-based duration correction, using the actual synthesized voice.
        tolerance = max(1.5, target_seconds * 0.10)
        if not dry_run and director.available and abs(voice.duration - target_seconds) > tolerance:
            story = director.retime_story(story, voice.duration, target_seconds)
            atomic_json(root / "story.retimed.json", story)
            voice = render_voice(story, root / "voice-retimed", config, dry_run=False)
        final_duration = round(voice.duration, 4)
        if config.studio_mode and not (config.video.min_duration <= final_duration <= config.video.max_duration):
            raise QualityGateError(
                f"Measured narration duration {final_duration:.2f}s is outside "
                f"{config.video.min_duration:.0f}-{config.video.max_duration:.0f}s"
            )
        atomic_json(root / "story.final.json", story)

        _save_state(root, "music")
        music = select_music(root / "music", final_duration, config, dry_run=dry_run)

        _save_state(root, "edit_plan")
        sources = available_sources(config, dry_run=dry_run)
        if dry_run or not use_claude or not director.available:
            plan = deterministic_edit_plan(story, music.beats, final_duration, config)
            plan.bpm = music.bpm
        else:
            plan = director.create_edit_plan(
                story, music.beats, final_duration, [s.value for s in sources]
            )
            plan = snap_plan_to_beats(plan, music.beats, config)
        issues = validate_edit_quality(plan, config)
        unavailable = _sources_allowed(plan, sources)
        if unavailable:
            issues.append("Unavailable visual sources in shots: " + ", ".join(unavailable))
        if issues and config.studio_mode and director.available:
            synthetic_review = ClaudeVisualReview(
                overall_score=4, hook_score=5, visual_specificity_score=4,
                edit_rhythm_score=4, caption_score=8, premium_score=4,
                repetitive_shots=[], weak_shots=unavailable,
                blocking_issues=issues,
                revision_instructions=issues,
                verdict="revise",
            )
            plan = director.revise_edit_plan(plan, story, synthetic_review, music.beats)
            plan = snap_plan_to_beats(plan, music.beats, config)
            issues = validate_edit_quality(plan, config)
            unavailable = _sources_allowed(plan, sources)
            if unavailable:
                issues.append("Unavailable visual sources in shots: " + ", ".join(unavailable))
        if issues and config.studio_mode:
            raise QualityGateError("Edit plan failed quality gates: " + "; ".join(issues))
        atomic_json(root / "edit_plan.json", plan)
        if plan_only:
            _save_state(root, "planned", "complete")
            placeholder = root / "PLAN_ONLY.txt"
            placeholder.write_text("Plan-only run completed. No video was rendered.\n", encoding="utf-8")
            return PipelineResult(root, placeholder, root / "edit_plan.json", placeholder, True)

        # Storyboard/revision loop happens before the expensive final render.
        review: ClaudeVisualReview | None = None
        assets: AssetBundle | None = None
        storyboard_clean: Path | None = None
        for revision in range(max(1, config.claude.max_revision_rounds + 1)):
            _save_state(root, f"assets_round_{revision}")
            assets = acquire_assets(plan, root, config, dry_run=dry_run)
            atomic_json(root / "edit_plan.json", plan)
            annotated, storyboard_clean, storyboard_metrics = render_storyboard(plan, assets, root, config)
            if dry_run or not use_claude or not director.available or not config.claude.storyboard_review:
                break
            review = director.review_visuals(
                storyboard_clean, root / "edit_plan.json", storyboard_metrics, "pre-render storyboard"
            )
            atomic_json(root / f"storyboard_review_round_{revision}.json", review)
            if _review_passes(review, config):
                break
            if revision >= config.claude.max_revision_rounds:
                summary = (
                    f"{review.overall_score:.1f}/10, verdict={review.verdict}"
                    + (f", blocking: {'; '.join(review.blocking_issues)}" if review.blocking_issues else "")
                )
                # Studio fails closed here; preview renders anyway so the operator can
                # see what the director objected to. The final QC gate below already
                # draws this same distinction.
                if config.studio_mode:
                    raise QualityGateError(
                        f"Storyboard did not reach the studio threshold after {revision + 1} reviews: {summary}"
                    )
                print(f"  storyboard warning: below threshold after {revision + 1} reviews ({summary}); rendering anyway")
                break
            plan = director.revise_edit_plan(plan, story, review, music.beats)
            plan = snap_plan_to_beats(plan, music.beats, config)
            issues = validate_edit_quality(plan, config)
            if issues:
                # Mirror the pre-loop repair: hand the rule violations straight back
                # once. Revising for creative notes routinely trips a numeric edit
                # rule, and that alone should not end a run.
                print(f"  revised plan needs repair: {'; '.join(issues)}")
                repair_review = ClaudeVisualReview(
                    overall_score=4, hook_score=5, visual_specificity_score=4,
                    edit_rhythm_score=4, caption_score=8, premium_score=4,
                    repetitive_shots=[], weak_shots=[],
                    blocking_issues=issues,
                    revision_instructions=issues,
                    verdict="revise",
                )
                plan = director.revise_edit_plan(plan, story, repair_review, music.beats)
                plan = snap_plan_to_beats(plan, music.beats, config)
                issues = validate_edit_quality(plan, config)
            if issues:
                if config.studio_mode:
                    raise QualityGateError("Revised storyboard plan is invalid: " + "; ".join(issues))
                print(f"  edit-plan warning: {'; '.join(issues)}; rendering anyway")
        assert assets is not None

        _save_state(root, "render_picture")
        picture = render_picture(plan, assets, root, config)

        _save_state(root, "captions")
        words = align_words(story, voice.path, use_whisper=not dry_run)
        ass_path, phrases = create_ass(story, words, root / "captions.ass", config)
        captioned = burn_captions(picture, ass_path, root / "picture-captioned.mp4", config)

        _save_state(root, "sound_design")
        sfx = create_sfx_track(plan, root / "sfx.wav")
        master = mix_audio(voice.path, music.path, sfx, root / "master.wav", final_duration, config)
        final = mux_final(captioned, master, root / "final.mp4", final_duration, config)

        _save_state(root, "automated_qc")
        manifest = [record.model_dump(mode="json") for record in assets.records]
        report, contact, report_path = run_qc(
            final, plan, music.beats, phrases, manifest, root, config,
            voice_provider=voice.provider, emotion_variance=voice.emotion_variance,
        )

        final_review: ClaudeVisualReview | None = None
        if (
            not dry_run and use_claude and director.available and
            config.claude.final_review and not skip_final_review
        ):
            _save_state(root, "final_claude_review")
            final_review = director.review_visuals(contact, root / "edit_plan.json", report_path, "final rendered reel")
            atomic_json(root / "final_claude_review.json", final_review)
            report, contact, report_path = run_qc(
                final, plan, music.beats, phrases, manifest, root, config,
                voice_provider=voice.provider, emotion_variance=voice.emotion_variance,
                claude_review=final_review,
            )

        _write_approval_template(root, report.passed)
        if config.studio_mode and config.quality.fail_closed and not report.passed:
            _save_state(root, "quality_gate", "blocked", "; ".join(report.blockers))
            raise QualityGateError(
                "Final reel was rendered but blocked by studio QC. Review " + str(report_path)
            )
        _save_state(root, "complete", "complete")
        return PipelineResult(root, final, report_path, contact, report.passed)
    except Exception as exc:
        _save_state(root, "failed", "failed", str(exc))
        (root / "error.txt").write_text(
            "".join(traceback.format_exception(type(exc), exc, exc.__traceback__)),
            encoding="utf-8",
        )
        raise
