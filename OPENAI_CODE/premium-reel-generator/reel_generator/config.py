"""Configuration loading, defaults and validation."""
from __future__ import annotations

import copy
import shutil
from pathlib import Path
from typing import Any

import yaml

DEFAULTS: dict[str, Any] = {
    "claude": {
        "enabled": True,
        "model": "sonnet",
        "timeout_seconds": 600,
        "retries": 3,
        "max_turns": 1,
        "structured_output": True,
        "editorial_pass": True,
        "timing_rewrite": True,
        "max_timing_rewrites": 1,
    },
    "model": {
        "script_provider": "claude",
        "fallback_script_provider": "none",
        "ollama_url": "http://127.0.0.1:11434",
        "ollama_model": "qwen3:8b",
        "image_provider": "fal",
        "image_model": "fal-ai/flux/schnell",
    },
    "editorial": {
        "target_duration_seconds": [45.0, 55.0],
        "max_hook_seconds": 4.0,
        "max_scene_seconds": 7.5,
        "max_total_words": 125,
        "max_scene_words": 18,
        "max_hook_words": 11,
        "fail_on_pacing": True,
        "minimum_editorial_score": 7.0,
    },
    "captions": {
        "base_color": "#FFFFFF",
        "highlight_color": "#00E5FF",
        "font_weight": "bold",
        "font_path": "assets/fonts/Montserrat-Bold.ttf",
        "font_size": 84,
        "min_font_size": 62,
        "active_word_scale": 1.18,
        "max_words_per_line": 5,
        "max_width_fraction": 0.88,
        "y_fraction": 0.72,
        "alignment_provider": "faster-whisper",
        "whisper_model": "base",
        "language": "en",
    },
    "voice": {
        "provider": "kokoro",
        "voice_id": "af_heart",
        "speaking_rate": 1.05,
        "language": "en-us",
        "scene_pause_seconds": 0.18,
    },
    "audio": {
        "music_volume": 0.13,
        "sfx_volume": 0.85,
        "target_lufs": -14.0,
        "true_peak_db": -1.5,
        "loudness_range": 11.0,
        "audio_bitrate": "192k",
        "sidechain_threshold": 0.018,
        "sidechain_ratio": 8.0,
        "sidechain_attack_ms": 18,
        "sidechain_release_ms": 260,
        "end_fade_seconds": 0.08,
    },
    "video": {
        "aspect_ratio": "9:16",
        "resolution": [1080, 1920],
        "duration_seconds": [45, 55],
        "scene_duration_seconds": [2, 7.5],
        "fps": 30,
        "bitrate": "8M",
        "preset": "medium",
    },
    "visuals": {
        "max_hero_scenes": 2,
        "stock_candidate_count": 24,
        "stock_ranking": "heuristic",
        "smart_crop": True,
        "transition_intensity": 0.7,
    },
    "rights": {
        "require_music_sidecar": True,
        "require_external_asset_metadata": True,
    },
    "publish": {
        "privacy_status": "private",
        "category_id": "28",
        "require_approval_for_non_private": True,
        "require_qc_pass": True,
    },
    "qc": {
        "enabled": True,
        "fail_pipeline_on_blocking": True,
        "duration_tolerance_seconds": 0.12,
        "minimum_video_bitrate_mbps": 3.0,
        "loudness_tolerance_lu": 1.5,
        "true_peak_tolerance_db": 0.3,
    },
    "pipeline": {
        "mode": "dry-run",
        "output_dir": "output",
        "music_dir": "assets/music",
        "queue_dir": "videos",
        "keep_intermediates": False,
    },
}


def load_config(path: str | Path) -> dict:
    source = Path(path)
    raw = yaml.safe_load(source.read_text(encoding="utf-8")) or {}
    config = _deep_merge(copy.deepcopy(DEFAULTS), raw)
    validate_config(config)
    return config


def validate_config(config: dict) -> None:
    errors: list[str] = []
    resolution = config.get("video", {}).get("resolution")
    if not (
        isinstance(resolution, list)
        and len(resolution) == 2
        and all(isinstance(value, int) and value > 0 for value in resolution)
    ):
        errors.append("video.resolution must be [positive_width, positive_height]")
    elif resolution[0] >= resolution[1]:
        errors.append("video.resolution must be portrait (width < height)")

    visual_resolution = config.get("visual_style", {}).get("resolution")
    if visual_resolution is not None and list(visual_resolution) != list(resolution or []):
        errors.append("visual_style.resolution and video.resolution must match")

    duration = config.get("editorial", {}).get("target_duration_seconds")
    if not _valid_range(duration, minimum=1.0):
        errors.append("editorial.target_duration_seconds must be [min, max]")

    fps = config.get("video", {}).get("fps")
    if not isinstance(fps, int) or not (12 <= fps <= 120):
        errors.append("video.fps must be an integer from 12 to 120")

    provider = str(config.get("model", {}).get("script_provider", "")).lower()
    if provider not in {"claude", "ollama", "fal"}:
        errors.append("model.script_provider must be claude, ollama, or fal")

    privacy = str(config.get("publish", {}).get("privacy_status", "")).lower()
    if privacy not in {"private", "unlisted", "public"}:
        errors.append("publish.privacy_status must be private, unlisted, or public")

    captions = config.get("captions", {})
    if int(captions.get("min_font_size", 0)) > int(captions.get("font_size", 0)):
        errors.append("captions.min_font_size cannot exceed captions.font_size")

    if errors:
        raise ValueError("invalid config:\n- " + "\n- ".join(errors))


def doctor(config: dict) -> list[dict[str, str | bool]]:
    """Return dependency/readiness checks for ``reel.py --doctor``."""
    checks: list[dict[str, str | bool]] = []
    for binary in ("ffmpeg", "ffprobe"):
        path = shutil.which(binary)
        checks.append(
            {
                "name": binary,
                "ok": bool(path),
                "required": True,
                "detail": path or "not found on PATH",
            }
        )

    claude_required = (
        config["pipeline"].get("mode") == "live"
        and config["model"]["script_provider"] == "claude"
    )
    try:
        from reel_generator.claude_cli import claude_auth_status

        claude_ok, claude_detail = claude_auth_status()
    except Exception as exc:  # pragma: no cover - depends on host CLI
        claude_ok, claude_detail = False, f"readiness check failed: {exc}"
    checks.append(
        {
            "name": "claude",
            "ok": claude_ok,
            "required": claude_required,
            "detail": claude_detail,
        }
    )

    import_checks = {
        "pydantic": True,
        "yaml": True,
        "moviepy": True,
        "PIL": True,
        "soundfile": True,
        "manim": False,
        "kokoro_onnx": False,
        "faster_whisper": False,
        "edge_tts": False,
    }
    for module, always_required in import_checks.items():
        try:
            __import__(module)
            ok, detail = True, "installed"
        except Exception as exc:  # pragma: no cover - depends on host
            ok, detail = False, str(exc).splitlines()[0][:160]
        mode_is_live = config["pipeline"].get("mode") == "live"
        required = always_required
        # Dry-run intentionally performs no provider/model/network calls. Keep its
        # readiness check limited to the core renderer and FFmpeg toolchain.
        if module == "manim":
            required = False  # trusted templates fall back to deterministic placeholders
        if module == "kokoro_onnx":
            required = mode_is_live and config["voice"]["provider"] == "kokoro"
        if module == "edge_tts":
            required = mode_is_live and config["voice"]["provider"] == "edge"
        if module == "faster_whisper":
            required = (
                mode_is_live
                and config["captions"]["alignment_provider"] == "faster-whisper"
            )
        checks.append({"name": module, "ok": ok, "required": required, "detail": detail})
    return checks


def _deep_merge(base: dict, override: dict) -> dict:
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(base.get(key), dict):
            base[key] = _deep_merge(base[key], value)
        else:
            base[key] = value
    return base


def _valid_range(value: Any, *, minimum: float) -> bool:
    return (
        isinstance(value, list)
        and len(value) == 2
        and all(isinstance(item, (int, float)) for item in value)
        and minimum <= float(value[0]) <= float(value[1])
    )
