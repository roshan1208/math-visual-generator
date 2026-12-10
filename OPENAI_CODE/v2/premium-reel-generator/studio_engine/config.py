from __future__ import annotations

import os
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

import yaml


@dataclass(slots=True)
class VideoConfig:
    width: int = 1080
    height: int = 1920
    fps: int = 30
    video_bitrate: str = "12M"
    max_duration: float = 65.0
    min_duration: float = 20.0
    min_source_height: int = 1080
    max_upscale: float = 1.30
    contact_sheet_samples: int = 18


@dataclass(slots=True)
class EditConfig:
    min_shot_seconds: float = 0.55
    max_shot_seconds: float = 3.25
    hook_max_shot_seconds: float = 1.8
    target_average_shot_seconds: float = 1.45
    min_shots_per_narration_beat: int = 2
    max_shots_per_narration_beat: int = 5
    beat_snap_tolerance: float = 0.16
    max_same_source_consecutive: int = 2
    max_same_transition_consecutive: int = 2
    max_stock_ratio: float = 0.68
    min_visual_source_types: int = 3


@dataclass(slots=True)
class VoiceConfig:
    provider: str = "auto"
    edge_voice: str = "en-US-AvaMultilingualNeural"
    kokoro_voice: str = "af_heart"
    chatterbox_reference: str = ""
    target_lufs: float = -14.0
    true_peak_db: float = -1.2
    max_silence_seconds: float = 0.65
    min_emotion_variance: float = 0.10
    require_expressive_provider_in_studio: bool = True
    studio_allowed_providers: list[str] = field(default_factory=lambda: ["chatterbox"])


@dataclass(slots=True)
class AssetConfig:
    pexels_candidates: int = 24
    cache_dir: str = "cache/assets"
    allow_photos: bool = True
    allow_generated: bool = True
    comfyui_url: str = "http://127.0.0.1:8188"
    comfyui_image_workflow: str = "assets/workflows/image_api.json"
    comfyui_video_workflow: str = "assets/workflows/video_api.json"
    require_license_metadata: bool = True
    avoid_reuse_days: int = 30
    semantic_model: str = "google/siglip2-base-patch16-384"
    require_semantic_ranker_in_studio: bool = True


@dataclass(slots=True)
class QualityConfig:
    fail_closed: bool = True
    minimum_claude_visual_score: float = 8.5
    minimum_motion_score: float = 0.018
    maximum_duplicate_frame_ratio: float = 0.16
    minimum_mean_luma: float = 26.0
    maximum_mean_luma: float = 232.0
    minimum_edge_density: float = 0.018
    minimum_beat_alignment: float = 0.68
    minimum_asset_technical_score: float = 0.74
    minimum_caption_font_px: int = 54
    maximum_caption_coverage: float = 0.24
    require_human_approval: bool = True


@dataclass(slots=True)
class MusicConfig:
    mode: str = "licensed"
    directory: str = "assets/music"
    sidecar_suffix: str = ".license.json"
    default_bpm: float = 112.0
    music_gain_db: float = -18.0
    ducking_db: float = 8.0
    allow_procedural_in_preview: bool = True


@dataclass(slots=True)
class ClaudeConfig:
    enabled: bool = True
    model: str = ""
    max_turns: int = 3
    timeout_seconds: int = 900
    # Claim research runs WebSearch/WebFetch over every claim, so it takes far
    # longer than the planning calls that share timeout_seconds.
    research_timeout_seconds: int = 1500
    # Retries when a reply is well-typed but breaks a cross-field model rule.
    validation_retries: int = 2
    storyboard_review: bool = True
    final_review: bool = True
    max_revision_rounds: int = 2


@dataclass(slots=True)
class StudioConfig:
    mode: str = "studio"
    output_dir: str = "output"
    video: VideoConfig = field(default_factory=VideoConfig)
    edit: EditConfig = field(default_factory=EditConfig)
    voice: VoiceConfig = field(default_factory=VoiceConfig)
    assets: AssetConfig = field(default_factory=AssetConfig)
    quality: QualityConfig = field(default_factory=QualityConfig)
    music: MusicConfig = field(default_factory=MusicConfig)
    claude: ClaudeConfig = field(default_factory=ClaudeConfig)

    @property
    def studio_mode(self) -> bool:
        return self.mode.lower() == "studio"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _merge_dataclass(instance: Any, values: dict[str, Any]) -> Any:
    for key, value in values.items():
        if not hasattr(instance, key):
            continue
        current = getattr(instance, key)
        if hasattr(current, "__dataclass_fields__") and isinstance(value, dict):
            _merge_dataclass(current, value)
        else:
            setattr(instance, key, value)
    return instance


def load_config(path: str | Path | None = None, mode: str | None = None) -> StudioConfig:
    cfg = StudioConfig()
    candidates = []
    if path:
        candidates.append(Path(path))
    candidates.extend([Path("config.studio.yaml"), Path("config.yaml")])
    for candidate in candidates:
        if candidate.exists():
            raw = yaml.safe_load(candidate.read_text(encoding="utf-8")) or {}
            # Only consume the studio section from legacy config files.
            if "studio" in raw and isinstance(raw["studio"], dict):
                raw = raw["studio"]
            _merge_dataclass(cfg, raw)
            break
    if mode:
        cfg.mode = mode
    cfg.output_dir = os.getenv("REEL_OUTPUT_DIR", cfg.output_dir)
    cfg.assets.comfyui_url = os.getenv("COMFYUI_URL", cfg.assets.comfyui_url)
    cfg.voice.chatterbox_reference = os.getenv(
        "CHATTERBOX_REFERENCE", cfg.voice.chatterbox_reference
    )
    return cfg
