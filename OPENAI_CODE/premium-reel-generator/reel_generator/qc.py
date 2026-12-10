"""Automated technical, editorial and rights quality-control gates."""
from __future__ import annotations

import json
import math
import shutil
import subprocess
from datetime import datetime, timezone
from fractions import Fraction
from pathlib import Path
from typing import Any

from reel_generator.audio_master import measure_loudness
from reel_generator.provenance import validate_external_asset_rights
from reel_generator.script_gen import Script
from reel_generator.voice import voice_timing_path


def run_qc(
    video_path: str | Path,
    script: Script,
    captions_path: str | Path,
    config: dict,
    run_id: str,
) -> dict[str, Any]:
    """Run deterministic release checks and write ``qc_report.json``."""
    video_path = Path(video_path)
    run_dir = video_path.parent
    checks: list[dict[str, Any]] = []
    probe = probe_media(video_path)
    video_stream = next((stream for stream in probe["streams"] if stream.get("codec_type") == "video"), {})
    audio_stream = next((stream for stream in probe["streams"] if stream.get("codec_type") == "audio"), {})
    format_info = probe.get("format", {})

    expected_width, expected_height = map(int, config["video"]["resolution"])
    expected_fps = float(config["video"].get("fps", 30))
    width = _int(video_stream.get("width"))
    height = _int(video_stream.get("height"))
    fps = _fraction(video_stream.get("avg_frame_rate") or video_stream.get("r_frame_rate"))
    duration = _duration(format_info, video_stream, audio_stream)
    video_duration = _float(video_stream.get("duration"), duration)
    audio_duration = _float(audio_stream.get("duration"), duration)
    bitrate_mbps = _effective_bitrate_mbps(video_path, duration, video_stream, format_info)

    _check(checks, "video_exists", video_path.is_file() and video_path.stat().st_size > 0, "Final video exists and is non-empty.")
    _check(
        checks,
        "portrait_resolution",
        width == expected_width and height == expected_height,
        f"Resolution is {width}x{height}; expected {expected_width}x{expected_height}.",
    )
    _check(
        checks,
        "frame_rate",
        abs(fps - expected_fps) <= 0.05,
        f"Frame rate is {fps:.3f} fps; expected {expected_fps:.3f} fps.",
    )
    _check(
        checks,
        "video_codec",
        str(video_stream.get("codec_name", "")).lower() == "h264",
        f"Video codec is {video_stream.get('codec_name')}; expected H.264.",
    )
    _check(
        checks,
        "pixel_format",
        str(video_stream.get("pix_fmt", "")).lower() == "yuv420p",
        f"Pixel format is {video_stream.get('pix_fmt')}; expected yuv420p.",
    )
    _check(
        checks,
        "audio_codec",
        str(audio_stream.get("codec_name", "")).lower() == "aac",
        f"Audio codec is {audio_stream.get('codec_name')}; expected AAC.",
    )
    _check(
        checks,
        "audio_sample_rate",
        _int(audio_stream.get("sample_rate")) == 48000,
        f"Audio sample rate is {audio_stream.get('sample_rate')} Hz; expected 48000 Hz.",
    )
    _check(
        checks,
        "stereo_audio",
        _int(audio_stream.get("channels")) == 2,
        f"Audio has {audio_stream.get('channels')} channel(s); expected stereo.",
        severity="warning",
    )

    timing_file = voice_timing_path(run_id, config["pipeline"]["output_dir"])
    timing = json.loads(timing_file.read_text(encoding="utf-8"))
    expected_duration = float(timing["total_duration_seconds"])
    tolerance = max(
        float(config["qc"].get("duration_tolerance_seconds", 0.12)),
        1.0 / max(expected_fps, 1.0),
    )
    _check(
        checks,
        "timeline_duration",
        abs(duration - expected_duration) <= tolerance,
        f"Master is {duration:.3f}s; authoritative timeline is {expected_duration:.3f}s (tolerance {tolerance:.3f}s).",
    )
    _check(
        checks,
        "audio_video_sync",
        abs(audio_duration - video_duration) <= max(tolerance, 1.0 / max(expected_fps, 1.0)),
        f"Audio/video duration difference is {abs(audio_duration - video_duration):.3f}s.",
    )
    _check(
        checks,
        "delivery_bitrate",
        bitrate_mbps >= float(config["qc"].get("minimum_video_bitrate_mbps", 3.0)),
        f"Effective delivery bitrate is {bitrate_mbps:.2f} Mb/s; minimum is {config['qc'].get('minimum_video_bitrate_mbps', 3.0):.2f} Mb/s.",
        severity="warning" if config["pipeline"].get("mode") == "dry-run" else "blocking",
    )

    loudness: dict[str, Any] | None = None
    try:
        loudness = measure_loudness(video_path, config)
        target_lufs = float(config["audio"]["target_lufs"])
        target_peak = float(config["audio"]["true_peak_db"])
        measured_lufs = loudness.get("input_i")
        measured_peak = loudness.get("input_tp")
        lufs_ok = _finite(measured_lufs) and abs(float(measured_lufs) - target_lufs) <= float(
            config["qc"].get("loudness_tolerance_lu", 1.5)
        )
        peak_ok = _finite(measured_peak) and float(measured_peak) <= target_peak + float(
            config["qc"].get("true_peak_tolerance_db", 0.3)
        )
        _check(
            checks,
            "integrated_loudness",
            lufs_ok,
            f"Integrated loudness is {measured_lufs} LUFS; target is {target_lufs} LUFS.",
            # A dry-run deliberately contains silent narration, so its sparse
            # procedural SFX cannot represent a production loudness result.
            severity="warning" if config["pipeline"].get("mode") == "dry-run" else "blocking",
        )
        _check(
            checks,
            "true_peak",
            peak_ok,
            f"True peak is {measured_peak} dBTP; ceiling is {target_peak} dBTP.",
        )
    except Exception as exc:
        _check(
            checks,
            "loudness_analysis",
            False,
            f"Could not measure final loudness: {exc}",
            severity="warning" if config["pipeline"].get("mode") == "dry-run" else "blocking",
        )

    _check(
        checks,
        "youtube_title_length",
        len(script.youtube_title) <= 100,
        f"YouTube title has {len(script.youtube_title)} characters; maximum is 100.",
    )
    _check(
        checks,
        "hook_metadata_match",
        script.hook_text.strip() == script.scenes[0].narration_text.strip(),
        "hook_text matches the first narration scene.",
    )

    captions = json.loads(Path(captions_path).read_text(encoding="utf-8"))
    authoritative_words = [token for scene in script.scenes for token in scene.narration_text.split()]
    caption_words = [str(item.get("word", "")) for item in captions.get("words", [])]
    _check(
        checks,
        "caption_word_integrity",
        len(authoritative_words) == len(caption_words),
        f"Captions contain {len(caption_words)} words; script contains {len(authoritative_words)} words.",
    )
    minimum_font = int(config["captions"].get("min_font_size", 62))
    actual_minimum_font = min(
        (int(line.get("font_size", 0)) for line in captions.get("lines", [])),
        default=0,
    )
    _check(
        checks,
        "caption_minimum_size",
        actual_minimum_font >= minimum_font,
        f"Smallest caption font is {actual_minimum_font}px; configured minimum is {minimum_font}px.",
    )
    line_scene_integrity = _caption_lines_stay_in_scene(captions)
    _check(
        checks,
        "caption_scene_boundaries",
        line_scene_integrity,
        "Every caption line stays inside a single scene.",
    )

    rights_problems = validate_external_asset_rights(run_dir)
    _check(
        checks,
        "asset_rights",
        not rights_problems,
        "All external assets have required source/license metadata."
        if not rights_problems
        else "Rights metadata issues: " + "; ".join(rights_problems),
    )
    unverified_claims = [claim.statement for claim in script.claims if not claim.source_url]
    _check(
        checks,
        "claim_review_required",
        not unverified_claims,
        "All factual claims include a recorded source URL."
        if not unverified_claims
        else f"{len(unverified_claims)} claim(s) still require human source verification before public release.",
        severity="warning",
    )

    blocking_failures = [item for item in checks if item["severity"] == "blocking" and not item["passed"]]
    warnings = [item for item in checks if item["severity"] == "warning" and not item["passed"]]
    report: dict[str, Any] = {
        "schema_version": 1,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "run_id": run_id,
        "video_path": str(video_path),
        "status": "pass" if not blocking_failures else "fail",
        "blocking_failure_count": len(blocking_failures),
        "warning_count": len(warnings),
        "media": {
            "width": width,
            "height": height,
            "fps": round(fps, 4),
            "duration_seconds": round(duration, 6),
            "video_duration_seconds": round(video_duration, 6),
            "audio_duration_seconds": round(audio_duration, 6),
            "effective_bitrate_mbps": round(bitrate_mbps, 4),
            "video_codec": video_stream.get("codec_name"),
            "pixel_format": video_stream.get("pix_fmt"),
            "audio_codec": audio_stream.get("codec_name"),
            "audio_sample_rate": _int(audio_stream.get("sample_rate")),
            "audio_channels": _int(audio_stream.get("channels")),
        },
        "loudness": loudness,
        "checks": checks,
    }
    report_path = run_dir / "qc_report.json"
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    write_approval_template(run_dir, script, report)

    if blocking_failures and bool(config["qc"].get("fail_pipeline_on_blocking", True)):
        summary = "; ".join(item["message"] for item in blocking_failures[:6])
        raise RuntimeError(f"QC failed with {len(blocking_failures)} blocking issue(s): {summary}")
    return report


def probe_media(path: str | Path) -> dict[str, Any]:
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        raise RuntimeError("ffprobe is required for quality control")
    result = subprocess.run(
        [
            ffprobe,
            "-v",
            "error",
            "-show_streams",
            "-show_format",
            "-of",
            "json",
            str(path),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(f"ffprobe failed: {result.stderr[-1200:]}")
    payload = json.loads(result.stdout)
    if not isinstance(payload, dict) or not payload.get("streams"):
        raise RuntimeError("ffprobe returned no media streams")
    return payload


def write_approval_template(run_dir: str | Path, script: Script, qc_report: dict[str, Any]) -> Path:
    path = Path(run_dir) / "approval_template.json"
    template = {
        "approved": False,
        "reviewer": "",
        "reviewed_at_utc": "",
        "release_privacy": "private",
        "facts_verified": False,
        "rights_verified": False,
        "visual_qc_passed": qc_report.get("status") == "pass",
        "audio_qc_passed": qc_report.get("status") == "pass",
        "script_title": script.title,
        "qc_report_status": qc_report.get("status"),
        "notes": "",
    }
    path.write_text(json.dumps(template, indent=2, ensure_ascii=False), encoding="utf-8")
    return path


def load_qc_report(run_dir: str | Path) -> dict[str, Any]:
    path = Path(run_dir) / "qc_report.json"
    if not path.is_file():
        raise FileNotFoundError(f"QC report is missing: {path}")
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError("QC report must be a JSON object")
    return payload


def _caption_lines_stay_in_scene(captions: dict) -> bool:
    words = {int(item["index"]): int(item["scene_index"]) for item in captions.get("words", [])}
    for line in captions.get("lines", []):
        scenes = {words.get(int(index)) for index in line.get("word_indices", [])}
        if None in scenes or len(scenes) > 1:
            return False
        if scenes and int(line.get("scene_index", -1)) not in scenes:
            return False
    return True


def _check(
    checks: list[dict[str, Any]],
    name: str,
    passed: bool,
    message: str,
    *,
    severity: str = "blocking",
) -> None:
    checks.append(
        {
            "name": name,
            "passed": bool(passed),
            "severity": severity,
            "message": message,
        }
    )


def _duration(format_info: dict, video_stream: dict, audio_stream: dict) -> float:
    values = [
        _float(format_info.get("duration"), 0.0),
        _float(video_stream.get("duration"), 0.0),
        _float(audio_stream.get("duration"), 0.0),
    ]
    return max(values)


def _effective_bitrate_mbps(path: Path, duration: float, video_stream: dict, format_info: dict) -> float:
    stream_rate = _float(video_stream.get("bit_rate"), 0.0)
    if stream_rate > 0:
        return stream_rate / 1_000_000
    format_rate = _float(format_info.get("bit_rate"), 0.0)
    if format_rate > 0:
        return format_rate / 1_000_000
    return path.stat().st_size * 8 / max(duration, 0.001) / 1_000_000


def _fraction(value: Any) -> float:
    text = str(value or "0")
    try:
        return float(Fraction(text))
    except (ValueError, ZeroDivisionError):
        return 0.0


def _int(value: Any) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return 0


def _float(value: Any, default: float = 0.0) -> float:
    try:
        converted = float(value)
        return converted if math.isfinite(converted) else default
    except (TypeError, ValueError):
        return default


def _finite(value: Any) -> bool:
    try:
        return math.isfinite(float(value))
    except (TypeError, ValueError):
        return False
