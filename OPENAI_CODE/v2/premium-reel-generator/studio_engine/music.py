from __future__ import annotations

import json
import math
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import soundfile as sf

from .config import StudioConfig
from .utils import PipelineError, QualityGateError, atomic_json, ensure_dir, media_duration, run, sha256, which


@dataclass(slots=True)
class MusicResult:
    path: Path
    bpm: float
    beats: list[float]
    source: str
    license: dict


def _convert_to_wav(source: Path, target: Path) -> None:
    ffmpeg = which("ffmpeg")
    if not ffmpeg:
        raise PipelineError("ffmpeg is required")
    run([ffmpeg, "-y", "-i", str(source), "-ar", "48000", "-ac", "2", str(target)])


def _spectral_flux(audio: np.ndarray, sr: int, hop: int = 512, frame: int = 2048) -> np.ndarray:
    if audio.ndim > 1:
        audio = audio.mean(axis=1)
    if len(audio) < frame:
        return np.zeros(1, dtype=np.float32)
    window = np.hanning(frame)
    mags = []
    for start in range(0, len(audio) - frame, hop):
        spectrum = np.abs(np.fft.rfft(audio[start:start + frame] * window))
        mags.append(spectrum)
    matrix = np.asarray(mags)
    diff = np.maximum(0, np.diff(matrix, axis=0))
    flux = np.sqrt((diff * diff).sum(axis=1))
    if flux.size:
        flux = flux / (np.percentile(flux, 95) + 1e-9)
    return flux.astype(np.float32)


def analyze_beats(path: Path, fallback_bpm: float = 112.0) -> tuple[float, list[float]]:
    audio, sr = sf.read(path, always_2d=True)
    hop = 512
    flux = _spectral_flux(audio, sr, hop=hop)
    if len(flux) < 8 or float(np.max(flux)) < 0.02:
        duration = len(audio) / sr
        interval = 60.0 / fallback_bpm
        return fallback_bpm, list(np.arange(0, duration + interval, interval))
    # Adaptive local threshold.
    radius = 8
    padded = np.pad(flux, (radius, radius), mode="edge")
    local = np.array([
        np.mean(padded[i:i + 2 * radius + 1]) for i in range(len(flux))
    ])
    candidates = np.where((flux > local * 1.35) & (flux > 0.12))[0]
    times = candidates * hop / sr
    if len(times) >= 4:
        intervals = np.diff(times)
        intervals = intervals[(intervals > 0.25) & (intervals < 1.2)]
        if len(intervals):
            median = float(np.median(intervals))
            bpm = 60.0 / median
            while bpm < 70:
                bpm *= 2
            while bpm > 175:
                bpm /= 2
        else:
            bpm = fallback_bpm
    else:
        bpm = fallback_bpm
    # Build a stable beat grid anchored to the strongest onset. It edits better than
    # directly using every noisy onset candidate.
    anchor_idx = int(np.argmax(flux))
    anchor = anchor_idx * hop / sr
    interval = 60.0 / bpm
    duration = len(audio) / sr
    start = anchor
    while start - interval >= 0:
        start -= interval
    grid = list(np.arange(start, duration + interval, interval))
    return float(bpm), [float(v) for v in grid if v >= 0]


def generate_procedural_music(target: Path, duration: float, bpm: float = 112.0) -> None:
    """Rights-clean preview bed. Studio mode deliberately requires licensed music."""
    sr = 48000
    n = int((duration + 0.5) * sr)
    t = np.arange(n) / sr
    audio = np.zeros(n, dtype=np.float64)
    beat = 60.0 / bpm
    rng = np.random.default_rng(20260822)
    # Warm pad with movement.
    for frequency, gain in ((55, 0.035), (82.5, 0.026), (110, 0.015), (165, 0.009)):
        phase = rng.uniform(0, 2 * np.pi)
        audio += gain * np.sin(2 * np.pi * frequency * t + phase) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.07 * t))
    # Subtle kick, snap, and shimmer patterns.
    for idx, when in enumerate(np.arange(0, duration + beat, beat)):
        start = int(when * sr)
        length = min(int(0.24 * sr), n - start)
        if length <= 0:
            continue
        x = np.arange(length) / sr
        kick = np.sin(2 * np.pi * (70 * np.exp(-x * 13) + 38) * x) * np.exp(-x * 18)
        audio[start:start + length] += 0.12 * kick
        if idx % 2 == 1:
            snap_len = min(int(0.10 * sr), n - start)
            noise = rng.normal(0, 1, snap_len) * np.exp(-np.arange(snap_len) / sr * 35)
            audio[start:start + snap_len] += 0.018 * noise
        if idx % 4 == 3:
            sh_len = min(int(0.35 * sr), n - start)
            x2 = np.arange(sh_len) / sr
            shimmer = np.sin(2 * np.pi * 880 * x2) * np.exp(-x2 * 8)
            audio[start:start + sh_len] += 0.012 * shimmer
    # Intro ramp and ending resolve.
    fade = min(int(0.6 * sr), n // 4)
    audio[:fade] *= np.linspace(0, 1, fade)
    audio[-fade:] *= np.linspace(1, 0, fade)
    peak = max(1e-9, float(np.max(np.abs(audio))))
    audio = np.clip(audio / peak * 0.72, -1, 1)
    sf.write(target, np.column_stack([audio, audio]).astype(np.float32), sr)


def select_music(
    output_dir: Path,
    duration: float,
    config: StudioConfig,
    *,
    dry_run: bool = False,
) -> MusicResult:
    ensure_dir(output_dir)
    music_dir = Path(config.music.directory)
    extensions = {".wav", ".mp3", ".m4a", ".flac", ".aac", ".ogg"}
    candidates = [p for p in music_dir.glob("**/*") if p.suffix.lower() in extensions]
    selected: Path | None = None
    sidecar: dict = {}
    for candidate in sorted(candidates):
        license_path = candidate.with_suffix(candidate.suffix + config.music.sidecar_suffix)
        alternate = candidate.with_suffix(config.music.sidecar_suffix)
        actual = license_path if license_path.exists() else alternate
        if actual.exists():
            try:
                metadata = json.loads(actual.read_text(encoding="utf-8"))
            except Exception:
                continue
            required = {"source", "license", "retrieved_at"}
            if required.issubset(metadata):
                selected, sidecar = candidate, metadata
                break
    target = output_dir / "music.wav"
    if selected:
        _convert_to_wav(selected, target)
        source = str(selected)
        sidecar["file_sha256"] = sha256(selected)
    elif dry_run or (not config.studio_mode and config.music.allow_procedural_in_preview):
        generate_procedural_music(target, duration, config.music.default_bpm)
        source = "procedural_preview"
        sidecar = {
            "source": "generated by the project at runtime",
            "license": "original procedural synthesis",
            "retrieved_at": "runtime",
            "commercial_use": True,
        }
    else:
        raise QualityGateError(
            "Studio mode requires a licensed music file and matching .license.json sidecar "
            f"in {music_dir}. Preview mode may use procedural music."
        )
    bpm, beats = analyze_beats(target, config.music.default_bpm)
    result = MusicResult(path=target, bpm=bpm, beats=beats, source=source, license=sidecar)
    atomic_json(output_dir / "music_report.json", {
        "path": str(target), "source": source, "license": sidecar,
        "bpm": bpm, "beats": beats, "duration": media_duration(target),
    })
    return result
