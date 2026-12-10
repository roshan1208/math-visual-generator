from __future__ import annotations

import math
import os
from collections import Counter
from pathlib import Path

from .config import StudioConfig
from .models import (
    CameraMove,
    EditPlan,
    NarrationBeat,
    OverlaySpec,
    Shot,
    StoryBlueprint,
    Transition,
    VisualSource,
)
from .utils import QualityGateError, atomic_json


def available_sources(config: StudioConfig, *, dry_run: bool = False) -> list[VisualSource]:
    sources = [
        VisualSource.motion_graphics,
        VisualSource.kinetic_type,
        VisualSource.ui_mockup,
        VisualSource.split_screen,
        VisualSource.manim,
    ]
    if os.getenv("PEXELS_API_KEY"):
        sources.insert(0, VisualSource.pexels_video)
        if config.assets.allow_photos:
            sources.append(VisualSource.pexels_photo)
    if config.assets.allow_generated:
        workflow_image = Path(config.assets.comfyui_image_workflow)
        workflow_video = Path(config.assets.comfyui_video_workflow)
        if workflow_image.exists():
            sources.append(VisualSource.generated_image)
        if workflow_video.exists():
            sources.append(VisualSource.generated_video)
    if dry_run:
        return [
            VisualSource.motion_graphics,
            VisualSource.kinetic_type,
            VisualSource.ui_mockup,
            VisualSource.split_screen,
        ]
    return sources


def _nearest_beat(value: float, beats: list[float], tolerance: float) -> float:
    if not beats:
        return value
    candidate = min(beats, key=lambda x: abs(x - value))
    return candidate if abs(candidate - value) <= tolerance else value


def snap_plan_to_beats(plan: EditPlan, beats: list[float], config: StudioConfig) -> EditPlan:
    shots = [shot.model_copy(deep=True) for shot in plan.shots]
    for index in range(1, len(shots)):
        original = shots[index].start
        snapped = _nearest_beat(original, beats, config.edit.beat_snap_tolerance)
        previous = shots[index - 1]
        min_boundary = previous.start + config.edit.min_shot_seconds
        max_boundary = shots[index].end - config.edit.min_shot_seconds
        if min_boundary <= snapped <= max_boundary:
            previous.end = round(snapped, 4)
            shots[index].start = round(snapped, 4)
    return EditPlan(
        duration=plan.duration,
        bpm=plan.bpm,
        opening_pattern_interrupt=plan.opening_pattern_interrupt,
        shots=shots,
    )


def deterministic_edit_plan(
    story: StoryBlueprint,
    beats: list[float],
    duration: float,
    config: StudioConfig,
) -> EditPlan:
    sources = [
        VisualSource.kinetic_type,
        VisualSource.motion_graphics,
        VisualSource.ui_mockup,
        VisualSource.split_screen,
        VisualSource.motion_graphics,
    ]
    purposes = ["hook", "explain", "demonstrate", "reveal", "payoff"]
    cameras = [
        CameraMove.push_in,
        CameraMove.pan_right,
        CameraMove.parallax,
        CameraMove.pull_out,
        CameraMove.orbit,
    ]
    transitions = [
        Transition.cut,
        Transition.match_cut,
        Transition.push,
        Transition.cut,
        Transition.zoom,
    ]
    shots: list[Shot] = []
    serial = 0
    for beat_idx, narration in enumerate(story.narration):
        start = float(narration.start or 0)
        if beat_idx + 1 < len(story.narration):
            next_start = story.narration[beat_idx + 1].start
            end = float(next_start if next_start is not None else (narration.end or start + 3.0))
        else:
            end = float(duration)
        beat_duration = max(0.8, end - start)
        count = max(2, min(4, int(round(beat_duration / config.edit.target_average_shot_seconds))))
        if beat_idx == 0:
            count = max(3, count)
        boundaries = [start + beat_duration * i / count for i in range(count + 1)]
        for local in range(count):
            serial += 1
            source = sources[(serial - 1) % len(sources)]
            purpose = purposes[min(beat_idx, len(purposes) - 1)]
            if beat_idx == 2 and local == 0:
                purpose = "pattern_interrupt"
            if local == count - 1 and beat_idx == len(story.narration) - 1:
                purpose = "cta"
            key_words = narration.emphasis or narration.text.split()[:3]
            overlay_kind = "kinetic_word" if local == 0 and key_words else "particles"
            if source == VisualSource.ui_mockup:
                overlay_kind = "callout"
            elif source == VisualSource.kinetic_type and overlay_kind == "kinetic_word":
                # A kinetic type shot already sets this phrase as its headline; a
                # centred word on top of it would collide with the headline panel.
                # Particles rather than a light sweep: shape fills do not honour
                # their alpha (see _draw_overlay), so a sweep lands as a hard band
                # straight across the headline.
                overlay_kind = "particles"
            shots.append(Shot(
                id=f"shot-{serial:02d}",
                narration_id=narration.id,
                start=round(boundaries[local], 4),
                end=round(boundaries[local + 1], 4),
                purpose=purpose,  # type: ignore[arg-type]
                source=source,
                query=f"{story.topic}: {narration.text}",
                prompt=(
                    f"Vertical editorial visual for {narration.text}. Concrete, cinematic, "
                    "high contrast, no logos, no embedded text."
                ),
                template="dynamic-grammar",
                composition="Preserve the lower caption zone and keep the focal subject above center.",
                camera=cameras[(serial - 1) % len(cameras)],
                transition_in=Transition.cut if serial == 1 else transitions[(serial - 1) % len(transitions)],
                transition_duration=0.10 if serial > 1 else 0.0,
                grade="cool_tech" if beat_idx < 2 else "warm_human",
                overlays=[OverlaySpec(
                    kind=overlay_kind,  # type: ignore[arg-type]
                    text=" ".join(key_words[:3]),
                    anchor="center" if local == 0 else "top",
                    intensity=0.45 + narration.intensity * 0.35,
                )],
                sound_cue="impact" if serial == 1 else ("whoosh" if local == 0 and beat_idx % 2 == 0 else "none"),
                critical=serial == 1,
            ))
    # Ensure final timeline covers pauses after the last spoken beat.
    if shots:
        shots[-1].end = round(duration, 4)
    plan = EditPlan(
        duration=round(duration, 4),
        bpm=config.music.default_bpm,
        opening_pattern_interrupt="A polished answer fractures to reveal an empty evidence layer.",
        shots=shots,
    )
    return snap_plan_to_beats(plan, beats, config)


def validate_edit_quality(plan: EditPlan, config: StudioConfig) -> list[str]:
    issues: list[str] = []
    shots = plan.shots
    if not shots:
        return ["Edit plan has no shots"]
    avg = sum(s.end - s.start for s in shots) / len(shots)
    if avg > config.edit.target_average_shot_seconds * 1.35:
        issues.append(f"Average shot duration is too slow ({avg:.2f}s)")
    if shots[0].end - shots[0].start > config.edit.hook_max_shot_seconds:
        issues.append("Opening shot is too long for the hook")
    source_types = {s.source for s in shots}
    if len(source_types) < min(config.edit.min_visual_source_types, len(shots)):
        issues.append("Visual source diversity is too low")
    for idx in range(2, len(shots)):
        if shots[idx].source == shots[idx - 1].source == shots[idx - 2].source:
            issues.append(f"Three consecutive shots use {shots[idx].source.value} near {shots[idx].id}")
        if (
            shots[idx].transition_in
            == shots[idx - 1].transition_in
            == shots[idx - 2].transition_in
            and shots[idx].transition_in != Transition.cut
        ):
            issues.append(f"Repeated transition near {shots[idx].id}")
    opening=[s for s in shots if s.start < 3.0]
    if len(opening) < 2:
        issues.append("The first three seconds contain fewer than two visual beats")
    decorative=sum(s.source == VisualSource.kinetic_type for s in shots) / max(1,len(shots))
    if decorative > 0.28:
        issues.append("Kinetic typography is being used as a visual substitute too often")
    transition_heavy=sum(s.transition_in not in {Transition.cut,Transition.match_cut} for s in shots[1:]) / max(1,len(shots)-1)
    if transition_heavy > 0.42:
        issues.append("Too many stylized transitions; the edit risks feeling preset-driven")
    cue_ratio=sum(s.sound_cue != "none" for s in shots) / max(1,len(shots))
    if cue_ratio > 0.42:
        issues.append("Too many sound cues; emphasis is no longer selective")
    interruption_times=[0.0]+[s.start for s in shots if s.purpose in {"pattern_interrupt","compare","reveal","payoff"}]+[plan.duration]
    for left,right in zip(interruption_times,interruption_times[1:]):
        if right-left > 9.0:
            issues.append(f"No meaningful pattern interruption for {right-left:.1f}s near {left:.1f}s")
    for idx,left in enumerate(shots):
        a={w.lower().strip(".,:;!?") for w in left.query.split() if len(w)>3}
        for right in shots[max(0,idx-2):idx]:
            b={w.lower().strip(".,:;!?") for w in right.query.split() if len(w)>3}
            if a and b and len(a & b)/max(1,len(a | b)) > .86 and left.source == right.source:
                issues.append(f"Near-duplicate visual brief at {left.id} and {right.id}")
    # Require meaningful multi-shot coverage for each spoken beat.
    counts = Counter(s.narration_id for s in shots)
    for narration_id, count in counts.items():
        if count < config.edit.min_shots_per_narration_beat:
            issues.append(f"Narration beat {narration_id} has only {count} shot")
    return sorted(set(issues))


def beat_alignment_score(plan: EditPlan, beats: list[float], tolerance: float) -> float:
    boundaries = [s.start for s in plan.shots[1:]]
    if not boundaries or not beats:
        return 0.0
    aligned = 0
    for boundary in boundaries:
        if min(abs(boundary - b) for b in beats) <= tolerance:
            aligned += 1
    return aligned / len(boundaries)
