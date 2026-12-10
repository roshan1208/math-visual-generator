"""FFmpeg audio mixing, side-chain ducking and loudness mastering."""
from __future__ import annotations

import json
import math
import shutil
import subprocess
import zlib
from pathlib import Path
from typing import Any

from reel_generator.provenance import add_asset, sha256_file

MUSIC_EXTENSIONS = {".mp3", ".wav", ".m4a", ".ogg", ".flac"}


def build_mastered_video(
    visual_video_path: Path,
    voice_path: Path,
    sfx_path: Path,
    output_path: Path,
    *,
    config: dict,
    run_id: str,
    total_duration: float,
) -> tuple[Path, dict[str, Any]]:
    run_dir = output_path.parent
    premaster_path = run_dir / "audio_premaster.wav"
    music = select_music_track(config, run_id, run_dir)
    _build_premaster_mix(
        voice_path,
        sfx_path,
        music,
        premaster_path,
        config,
        total_duration,
    )
    measurement = measure_loudness(premaster_path, config)
    _mux_mastered_audio(
        visual_video_path,
        premaster_path,
        output_path,
        config,
        total_duration,
        measurement,
    )
    add_asset(
        run_dir,
        {
            "kind": "procedural-audio",
            "provider": "procedural-sfx",
            "local_path": str(sfx_path.relative_to(run_dir)),
            "license_name": "Project-generated asset",
            "sha256": sha256_file(sfx_path),
        },
    )
    if not config["pipeline"].get("keep_intermediates", False):
        premaster_path.unlink(missing_ok=True)
        visual_video_path.unlink(missing_ok=True)
    return output_path, measurement


def select_music_track(config: dict, run_id: str, run_dir: Path) -> Path | None:
    music_dir = Path(config["pipeline"].get("music_dir", "assets/music"))
    if not music_dir.is_dir():
        return None
    candidates = sorted(
        path for path in music_dir.iterdir() if path.is_file() and path.suffix.lower() in MUSIC_EXTENSIONS
    )
    if not candidates:
        return None

    require_sidecar = bool(config.get("rights", {}).get("require_music_sidecar", True))
    licensed: list[tuple[Path, dict]] = []
    for track in candidates:
        metadata = _load_music_license(track)
        if metadata is None:
            if require_sidecar:
                print(f"  rights warning: skipping music without license sidecar: {track.name}")
                continue
            metadata = {"license_name": None}
        licensed.append((track, metadata))
    if not licensed:
        print("  rights warning: no licensed music track is available; rendering voice + SFX only")
        return None

    selected_track, metadata = licensed[zlib.crc32(run_id.encode("utf-8")) % len(licensed)]
    add_asset(
        run_dir,
        {
            "kind": "music",
            "provider": "local-music",
            "local_path": str(selected_track),
            "source_url": metadata.get("source_url"),
            "creator": metadata.get("creator"),
            "creator_url": metadata.get("creator_url"),
            "license_name": metadata.get("license_name"),
            "license_url": metadata.get("license_url"),
            "sha256": sha256_file(selected_track),
            "metadata": {key: value for key, value in metadata.items() if key not in {"source_url", "creator", "creator_url", "license_name", "license_url"}},
        },
    )
    print(f"  music: {selected_track.name} ({metadata.get('license_name', 'license not named')})")
    return selected_track


def measure_loudness(audio_path: Path, config: dict) -> dict[str, Any]:
    ffmpeg = _require_binary("ffmpeg")
    audio = config["audio"]
    filter_value = (
        f"loudnorm=I={audio['target_lufs']}:TP={audio['true_peak_db']}:"
        f"LRA={audio['loudness_range']}:print_format=json"
    )
    result = subprocess.run(
        [ffmpeg, "-hide_banner", "-nostats", "-i", str(audio_path), "-af", filter_value, "-f", "null", "-"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(f"FFmpeg loudness analysis failed: {result.stderr[-1200:]}")
    payload = _extract_last_json(result.stderr)
    measurement = {
        "input_i": _number(payload.get("input_i")),
        "input_tp": _number(payload.get("input_tp")),
        "input_lra": _number(payload.get("input_lra")),
        "input_thresh": _number(payload.get("input_thresh")),
        "target_offset": _number(payload.get("target_offset")),
        "target_lufs": float(audio["target_lufs"]),
        "target_true_peak_db": float(audio["true_peak_db"]),
        "target_lra": float(audio["loudness_range"]),
    }
    return measurement


def _build_premaster_mix(
    voice_path: Path,
    sfx_path: Path,
    music_path: Path | None,
    output_path: Path,
    config: dict,
    total_duration: float,
) -> None:
    ffmpeg = _require_binary("ffmpeg")
    audio = config["audio"]
    duration_text = f"{total_duration:.6f}"
    fade = min(max(0.0, float(audio.get("end_fade_seconds", 0.08))), total_duration / 2)
    fade_start = max(0.0, total_duration - fade)

    command = [
        ffmpeg,
        "-y",
        "-hide_banner",
        "-loglevel",
        "error",
        "-i",
        str(voice_path),
        "-i",
        str(sfx_path),
    ]
    if music_path is not None:
        command.extend(["-stream_loop", "-1", "-i", str(music_path)])

    filters = [
        f"[0:a]aresample=48000,atrim=0:{duration_text},asetpts=N/SR/TB[voice]",
        f"[1:a]aresample=48000,atrim=0:{duration_text},asetpts=N/SR/TB,volume={float(audio['sfx_volume']):.4f}[sfx]",
    ]
    if music_path is not None:
        filters.extend(
            [
                f"[2:a]aresample=48000,atrim=0:{duration_text},asetpts=N/SR/TB,volume={float(audio['music_volume']):.4f}[music]",
                "[music][voice]sidechaincompress="
                f"threshold={float(audio['sidechain_threshold']):.6f}:"
                f"ratio={float(audio['sidechain_ratio']):.3f}:"
                f"attack={int(audio['sidechain_attack_ms'])}:"
                f"release={int(audio['sidechain_release_ms'])}:makeup=1[ducked]",
                "[voice][sfx][ducked]amix=inputs=3:duration=longest:dropout_transition=0:normalize=0[mixed]",
            ]
        )
    else:
        filters.append("[voice][sfx]amix=inputs=2:duration=longest:dropout_transition=0:normalize=0[mixed]")
    tail = f"[mixed]atrim=0:{duration_text}"
    if fade > 0:
        tail += f",afade=t=out:st={fade_start:.6f}:d={fade:.6f}"
    tail += "[out]"
    filters.append(tail)

    command.extend(
        [
            "-filter_complex",
            ";".join(filters),
            "-map",
            "[out]",
            "-c:a",
            "pcm_s24le",
            "-ar",
            "48000",
            "-ac",
            "2",
            str(output_path),
        ]
    )
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        raise RuntimeError(f"FFmpeg audio mix failed: {result.stderr[-1600:]}")


def _mux_mastered_audio(
    visual_video_path: Path,
    premaster_path: Path,
    output_path: Path,
    config: dict,
    total_duration: float,
    measurement: dict[str, Any],
) -> None:
    ffmpeg = _require_binary("ffmpeg")
    audio = config["audio"]
    loudnorm = (
        f"loudnorm=I={audio['target_lufs']}:TP={audio['true_peak_db']}:"
        f"LRA={audio['loudness_range']}"
    )
    required = ("input_i", "input_tp", "input_lra", "input_thresh", "target_offset")
    if all(_finite(measurement.get(key)) for key in required):
        loudnorm += (
            f":measured_I={measurement['input_i']}:measured_TP={measurement['input_tp']}"
            f":measured_LRA={measurement['input_lra']}:measured_thresh={measurement['input_thresh']}"
            f":offset={measurement['target_offset']}:linear=true"
        )
    loudnorm += ":print_format=summary"
    duration_text = f"{total_duration:.6f}"
    filter_value = f"{loudnorm},atrim=0:{duration_text},asetpts=N/SR/TB[aout]"
    command = [
        ffmpeg,
        "-y",
        "-hide_banner",
        "-loglevel",
        "error",
        "-i",
        str(visual_video_path),
        "-i",
        str(premaster_path),
        "-filter_complex",
        filter_value,
        "-map",
        "0:v:0",
        "-map",
        "[aout]",
        "-c:v",
        "copy",
        "-c:a",
        "aac",
        "-b:a",
        str(audio["audio_bitrate"]),
        "-ar",
        "48000",
        "-ac",
        "2",
        "-t",
        duration_text,
        "-movflags",
        "+faststart",
        str(output_path),
    ]
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        raise RuntimeError(f"FFmpeg final master failed: {result.stderr[-1600:]}")


def _load_music_license(track: Path) -> dict | None:
    candidates = [
        track.with_name(track.name + ".license.json"),
        track.with_suffix(".license.json"),
    ]
    for candidate in candidates:
        if not candidate.is_file():
            continue
        try:
            payload = json.loads(candidate.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            print(f"  rights warning: invalid music sidecar {candidate.name}: {exc}")
            return None
        if not isinstance(payload, dict) or not payload.get("license_name"):
            print(f"  rights warning: {candidate.name} must contain license_name")
            return None
        return payload
    return None


def _extract_last_json(text: str) -> dict:
    decoder = json.JSONDecoder()
    candidates: list[dict] = []
    for index, character in enumerate(text):
        if character != "{":
            continue
        try:
            payload, _ = decoder.raw_decode(text[index:])
        except json.JSONDecodeError:
            continue
        if isinstance(payload, dict):
            candidates.append(payload)
    if not candidates:
        raise RuntimeError("FFmpeg did not return loudnorm JSON")
    return candidates[-1]


def _number(value: Any) -> float | None:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def _finite(value: Any) -> bool:
    return isinstance(value, (int, float)) and math.isfinite(float(value))


def _require_binary(name: str) -> str:
    path = shutil.which(name)
    if path is None:
        raise RuntimeError(f"{name} is required but was not found on PATH")
    return path
