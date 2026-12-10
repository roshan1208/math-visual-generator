from __future__ import annotations

from enum import Enum
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", validate_assignment=True)


class Emotion(str, Enum):
    curious = "curious"
    intimate = "intimate"
    urgent = "urgent"
    surprised = "surprised"
    concerned = "concerned"
    confident = "confident"
    playful = "playful"
    inspiring = "inspiring"
    reflective = "reflective"
    authoritative = "authoritative"


class VisualSource(str, Enum):
    pexels_video = "pexels_video"
    pexels_photo = "pexels_photo"
    generated_video = "generated_video"
    generated_image = "generated_image"
    motion_graphics = "motion_graphics"
    manim = "manim"
    kinetic_type = "kinetic_type"
    ui_mockup = "ui_mockup"
    split_screen = "split_screen"


class Transition(str, Enum):
    cut = "cut"
    match_cut = "match_cut"
    push = "push"
    whip = "whip"
    zoom = "zoom"
    flash = "flash"
    blur = "blur"
    luma = "luma"
    dissolve = "dissolve"


class CameraMove(str, Enum):
    static = "static"
    push_in = "push_in"
    pull_out = "pull_out"
    pan_left = "pan_left"
    pan_right = "pan_right"
    tilt_up = "tilt_up"
    tilt_down = "tilt_down"
    orbit = "orbit"
    handheld = "handheld"
    parallax = "parallax"


class NarrationBeat(StrictModel):
    id: str = Field(min_length=1, max_length=40)
    text: str = Field(min_length=1, max_length=500)
    emotion: Emotion
    intensity: float = Field(ge=0.0, le=1.0)
    pace: float = Field(default=1.0, ge=0.72, le=1.35)
    pitch_semitones: float = Field(default=0.0, ge=-3.0, le=3.0)
    volume_db: float = Field(default=0.0, ge=-6.0, le=4.0)
    pause_before_ms: int = Field(default=0, ge=0, le=1200)
    pause_after_ms: int = Field(default=120, ge=0, le=1400)
    emphasis: list[str] = Field(default_factory=list, max_length=8)
    delivery_note: str = Field(default="", max_length=240)
    start: float | None = Field(default=None, ge=0)
    end: float | None = Field(default=None, ge=0)

    @model_validator(mode="after")
    def timing_order(self) -> "NarrationBeat":
        if self.start is not None and self.end is not None and self.end <= self.start:
            raise ValueError("Narration beat end must be after start")
        return self


class Claim(StrictModel):
    text: str = Field(min_length=1, max_length=500)
    support_query: str = Field(min_length=1, max_length=300)
    needs_verification: bool = True
    source_urls: list[str] = Field(default_factory=list)


class ResearchedClaim(StrictModel):
    claim_text: str = Field(min_length=1, max_length=500)
    source_urls: list[str] = Field(min_length=1, max_length=6)
    source_titles: list[str] = Field(default_factory=list, max_length=6)
    source_types: list[str] = Field(default_factory=list, max_length=6)
    confidence: float = Field(ge=0, le=1)
    notes: str = Field(default="", max_length=500)


class ClaimResearchBundle(StrictModel):
    claims: list[ResearchedClaim] = Field(default_factory=list, max_length=16)
    # Blocking: a claim that could not be sourced, or that a source refutes.
    unresolved_claims: list[str] = Field(default_factory=list, max_length=16)
    # Non-blocking editorial notes (freshness, phrasing, context). Without this
    # channel the researcher files such notes as unresolved claims and halts a run
    # over commentary that is not a claim at all.
    advisories: list[str] = Field(default_factory=list, max_length=16)


class StoryBlueprint(StrictModel):
    topic: str = Field(min_length=1, max_length=240)
    title: str = Field(min_length=1, max_length=100)
    audience: str = Field(min_length=1, max_length=160)
    promise: str = Field(min_length=1, max_length=240)
    hook_type: Literal["contradiction", "curiosity_gap", "high_stakes", "visual_surprise", "story", "challenge"]
    visual_motif: str = Field(min_length=1, max_length=180)
    palette_mood: str = Field(min_length=1, max_length=120)
    narration: list[NarrationBeat] = Field(min_length=3, max_length=18)
    claims: list[Claim] = Field(default_factory=list, max_length=12)
    cta: str = Field(min_length=1, max_length=160)

    @field_validator("narration")
    @classmethod
    def unique_ids(cls, beats: list[NarrationBeat]) -> list[NarrationBeat]:
        ids = [b.id for b in beats]
        if len(ids) != len(set(ids)):
            raise ValueError("Narration beat IDs must be unique")
        return beats


class OverlaySpec(StrictModel):
    kind: Literal[
        "none", "kinetic_word", "counter", "arrow", "spotlight", "glass_card",
        "diagram", "progress", "callout", "particles", "light_sweep", "screen_label"
    ] = "none"
    text: str = Field(default="", max_length=120)
    anchor: Literal["top", "center", "bottom", "left", "right", "subject"] = "center"
    intensity: float = Field(default=0.5, ge=0, le=1)
    start_offset: float = Field(default=0.0, ge=0)
    end_offset: float | None = Field(default=None, ge=0)


class Shot(StrictModel):
    id: str = Field(min_length=1, max_length=60)
    narration_id: str = Field(min_length=1, max_length=40)
    start: float = Field(ge=0)
    end: float = Field(gt=0)
    purpose: Literal[
        "hook", "establish", "demonstrate", "explain", "compare", "prove",
        "escalate", "reveal", "emotion", "pattern_interrupt", "payoff", "cta"
    ]
    source: VisualSource
    query: str = Field(default="", max_length=300)
    prompt: str = Field(default="", max_length=1200)
    template: str = Field(default="", max_length=80)
    composition: str = Field(default="", max_length=300)
    camera: CameraMove = CameraMove.push_in
    transition_in: Transition = Transition.cut
    transition_duration: float = Field(default=0.12, ge=0.0, le=0.65)
    grade: Literal["clean", "cinematic", "cool_tech", "warm_human", "high_contrast", "documentary"] = "cinematic"
    speed: float = Field(default=1.0, ge=0.55, le=2.2)
    overlays: list[OverlaySpec] = Field(default_factory=list, max_length=6)
    sound_cue: Literal["none", "tick", "whoosh", "impact", "riser", "shimmer", "sub_drop", "glitch"] = "none"
    critical: bool = False
    asset_id: str | None = None

    @model_validator(mode="after")
    def valid_duration(self) -> "Shot":
        d = self.end - self.start
        if d < 0.35:
            raise ValueError(f"Shot {self.id} is shorter than 0.35 seconds")
        if d > 5.5:
            raise ValueError(f"Shot {self.id} is longer than 5.5 seconds")
        if self.transition_duration > d * 0.45:
            raise ValueError(f"Transition is too long for shot {self.id}")
        return self


class EditPlan(StrictModel):
    duration: float = Field(gt=0, le=180)
    bpm: float = Field(default=112, ge=55, le=190)
    opening_pattern_interrupt: str = Field(min_length=1, max_length=300)
    shots: list[Shot] = Field(min_length=4, max_length=120)

    @model_validator(mode="after")
    def validate_timeline(self) -> "EditPlan":
        ordered = sorted(self.shots, key=lambda x: x.start)
        if ordered != self.shots:
            raise ValueError("Shots must be ordered by start time")
        if ordered[0].start > 0.08:
            raise ValueError("First shot must begin at zero")
        last = 0.0
        for shot in ordered:
            if shot.start > last + 0.08:
                raise ValueError(f"Timeline gap before {shot.id}")
            if shot.start < last - 0.08:
                raise ValueError(f"Excessive overlap before {shot.id}")
            last = max(last, shot.end)
        if abs(last - self.duration) > 0.35:
            raise ValueError("Edit plan duration does not match final shot")
        return self


class AssetRecord(StrictModel):
    id: str
    source: VisualSource
    local_path: str
    source_url: str = ""
    creator: str = ""
    license_name: str = ""
    license_url: str = ""
    width: int = 0
    height: int = 0
    duration: float = 0.0
    fps: float = 0.0
    semantic_score: float = Field(default=0.0, ge=0, le=1)
    technical_score: float = Field(default=0.0, ge=0, le=1)
    focal_x: float = Field(default=0.5, ge=0, le=1)
    focal_y: float = Field(default=0.5, ge=0, le=1)
    selected_for: list[str] = Field(default_factory=list)
    sha256: str = ""


class ClaudeVisualReview(StrictModel):
    overall_score: float = Field(ge=0, le=10)
    hook_score: float = Field(ge=0, le=10)
    visual_specificity_score: float = Field(ge=0, le=10)
    edit_rhythm_score: float = Field(ge=0, le=10)
    caption_score: float = Field(ge=0, le=10)
    premium_score: float = Field(ge=0, le=10)
    repetitive_shots: list[str] = Field(default_factory=list)
    weak_shots: list[str] = Field(default_factory=list)
    blocking_issues: list[str] = Field(default_factory=list)
    revision_instructions: list[str] = Field(default_factory=list)
    verdict: Literal["pass", "revise", "reject"]


class MetricResult(StrictModel):
    name: str
    value: float | int | str | bool
    threshold: str = ""
    passed: bool
    detail: str = ""


class QCReport(StrictModel):
    passed: bool
    studio_mode: bool
    metrics: list[MetricResult]
    blockers: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    claude_review: ClaudeVisualReview | None = None
