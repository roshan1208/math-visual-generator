from __future__ import annotations

import json
import re
from pathlib import Path

from .config import StudioConfig
from .utils import PipelineError, atomic_json, media_duration, run, which


def _parse_loudnorm(stderr: str) -> dict:
    blocks = re.findall(r"\{\s*\"input_i\".*?\}", stderr, flags=re.DOTALL)
    if not blocks:
        return {}
    try:
        return json.loads(blocks[-1])
    except json.JSONDecodeError:
        return {}


def mix_audio(
    voice: Path,
    music: Path,
    sfx: Path,
    target: Path,
    duration: float,
    config: StudioConfig,
) -> Path:
    ffmpeg = which("ffmpeg")
    if not ffmpeg:
        raise PipelineError("ffmpeg is required")
    premaster = target.with_name("premaster.wav")
    music_gain = config.music.music_gain_db
    filters = (
        f"[0:a]atrim=0:{duration:.4f},asetpts=PTS-STARTPTS,"
        "highpass=f=68,lowpass=f=15500,acompressor=threshold=-20dB:ratio=2.2:attack=18:release=150:makeup=1.5,asplit=2[voice_mix][voice_sc];"
        f"[1:a]atrim=0:{duration:.4f},asetpts=PTS-STARTPTS,volume={music_gain}dB[music];"
        "[music][voice_sc]sidechaincompress=threshold=.018:ratio=10:attack=12:release=360:makeup=1[ducked];"
        f"[2:a]atrim=0:{duration:.4f},asetpts=PTS-STARTPTS,volume=-2dB[sfx];"
        "[voice_mix][ducked][sfx]amix=inputs=3:duration=longest:dropout_transition=0,"
        f"atrim=0:{duration:.4f},afade=t=out:st={max(0,duration-0.18):.4f}:d=0.18[mix]"
    )
    run([
        ffmpeg, "-y", "-i", str(voice), "-stream_loop", "-1", "-i", str(music), "-i", str(sfx),
        "-filter_complex", filters, "-map", "[mix]", "-ar", "48000", "-ac", "2",
        "-c:a", "pcm_s24le", str(premaster),
    ], timeout=max(300, int(duration * 20)))

    # Two-pass EBU R128 normalization preserves the intended dynamics more reliably than
    # a one-pass limiter while still enforcing true peak.
    analysis = run([
        ffmpeg, "-hide_banner", "-nostats", "-i", str(premaster),
        "-af", f"loudnorm=I={config.voice.target_lufs}:TP={config.voice.true_peak_db}:LRA=11:print_format=json",
        "-f", "null", "-",
    ], check=False)
    measured = _parse_loudnorm((analysis.stderr or "") + (analysis.stdout or ""))
    # loudnorm's own TP stage already lands the true peak on the configured ceiling.
    # Chaining alimiter after it raises the peak back toward 0 dBFS instead of holding
    # the ceiling, so the limiter is deliberately not applied here.
    if measured:
        loud_filter = (
            f"loudnorm=I={config.voice.target_lufs}:TP={config.voice.true_peak_db}:LRA=11:"
            f"measured_I={measured.get('input_i')}:measured_LRA={measured.get('input_lra')}:"
            f"measured_TP={measured.get('input_tp')}:measured_thresh={measured.get('input_thresh')}:"
            f"offset={measured.get('target_offset')}:linear=true:print_format=summary"
        )
    else:
        loud_filter = (
            f"loudnorm=I={config.voice.target_lufs}:TP={config.voice.true_peak_db}:LRA=11"
        )
    run([
        ffmpeg, "-y", "-i", str(premaster), "-af", loud_filter,
        "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le", str(target),
    ], timeout=max(300, int(duration * 20)))
    atomic_json(target.with_suffix(".json"), {
        "duration": media_duration(target), "target_lufs": config.voice.target_lufs,
        "true_peak_db": config.voice.true_peak_db, "first_pass": measured,
        "voice": str(voice), "music": str(music), "sfx": str(sfx),
    })
    return target


def mux_final(video: Path, audio: Path, target: Path, duration: float, config: StudioConfig) -> Path:
    ffmpeg = which("ffmpeg")
    if not ffmpeg:
        raise PipelineError("ffmpeg is required")
    run([
        ffmpeg, "-y", "-i", str(video), "-i", str(audio),
        "-map", "0:v:0", "-map", "1:a:0", "-t", f"{duration:.4f}",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
        "-movflags", "+faststart", str(target),
    ], timeout=max(300, int(duration * 12)))
    return target
