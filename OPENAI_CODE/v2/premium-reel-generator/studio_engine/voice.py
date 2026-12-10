from __future__ import annotations

import asyncio
import importlib.util
import math
import os
import wave
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

import numpy as np
import soundfile as sf

from .config import StudioConfig
from .models import Emotion, NarrationBeat, StoryBlueprint
from .utils import PipelineError, QualityGateError, atomic_json, ensure_dir, inject_truststore, media_duration, run, which


@dataclass(slots=True)
class VoiceRenderResult:
    path: Path
    provider: str
    duration: float
    timings: list[dict]
    emotion_variance: float


class VoiceProvider(Protocol):
    name: str
    expressive: bool

    def render(self, beat: NarrationBeat, target: Path, config: StudioConfig) -> None: ...


def _edge_percent(value: float, scale: float, limit: int) -> str:
    amount = int(max(-limit, min(limit, round(value * scale))))
    return f"{amount:+d}%"


def _edge_hz(semitones: float, limit: int = 36) -> str:
    """Format a pitch shift for edge_tts.

    edge_tts validates rate and volume as percentages but pitch as an absolute
    Hertz offset (``^[+-]\\d+Hz$``), so pitch cannot share _edge_percent. Around
    typical speech F0 a semitone is roughly 12 Hz; the limit keeps the shift
    within the +-3 semitones the percentage form used to allow.
    """
    amount = int(max(-limit, min(limit, round(semitones * 12))))
    return f"{amount:+d}Hz"


def _emotion_modifiers(beat: NarrationBeat) -> tuple[float, float, float]:
    # rate delta, pitch semitones, gain dB
    profiles = {
        Emotion.curious: (0.02, 0.45, -0.2),
        Emotion.intimate: (-0.08, -0.35, -0.8),
        Emotion.urgent: (0.10, 0.25, 0.8),
        Emotion.surprised: (0.04, 0.9, 0.3),
        Emotion.concerned: (-0.05, -0.45, -0.2),
        Emotion.confident: (-0.02, -0.15, 0.5),
        Emotion.playful: (0.06, 0.75, 0.1),
        Emotion.inspiring: (-0.01, 0.45, 0.5),
        Emotion.reflective: (-0.10, -0.55, -0.6),
        Emotion.authoritative: (-0.04, -0.45, 0.8),
    }
    rate, pitch, gain = profiles[beat.emotion]
    strength = 0.35 + beat.intensity * 0.65
    return rate * strength, pitch * strength, gain * strength


class EdgeProvider:
    name = "edge_tts"
    expressive = True

    async def _render_async(self, beat: NarrationBeat, target: Path, config: StudioConfig) -> None:
        import edge_tts  # type: ignore

        inject_truststore()
        rate_delta, pitch_delta, gain_delta = _emotion_modifiers(beat)
        rate = _edge_percent((beat.pace - 1.0) + rate_delta, 100, 45)
        pitch = _edge_hz(beat.pitch_semitones + pitch_delta)
        volume = _edge_percent((beat.volume_db + gain_delta) / 12.0, 100, 20)
        communication = edge_tts.Communicate(
            beat.text,
            config.voice.edge_voice,
            rate=rate,
            pitch=pitch,
            volume=volume,
        )
        await communication.save(str(target))

    def render(self, beat: NarrationBeat, target: Path, config: StudioConfig) -> None:
        asyncio.run(self._render_async(beat, target, config))


class ChatterboxProvider:
    name = "chatterbox"
    expressive = True

    def __init__(self) -> None:
        self.model = None

    def render(self, beat: NarrationBeat, target: Path, config: StudioConfig) -> None:
        try:
            import torch  # type: ignore
            from chatterbox.tts import ChatterboxTTS  # type: ignore
        except Exception as exc:
            raise PipelineError(f"Chatterbox is not available: {exc}") from exc
        if self.model is None:
            device = "cuda" if torch.cuda.is_available() else "cpu"
            self.model = ChatterboxTTS.from_pretrained(device=device)
        exaggeration = 0.25 + beat.intensity * 0.65
        cfg_weight = 0.55 if beat.emotion in {Emotion.intimate, Emotion.reflective} else 0.35
        kwargs = {"exaggeration": exaggeration, "cfg_weight": cfg_weight}
        ref = config.voice.chatterbox_reference
        if ref and Path(ref).exists():
            kwargs["audio_prompt_path"] = ref
        wav = self.model.generate(beat.text, **kwargs)
        data = wav.detach().cpu().numpy().squeeze()
        sf.write(target, data, int(getattr(self.model, "sr", 24000)))


class KokoroProvider:
    name = "kokoro_onnx"
    expressive = False

    def __init__(self) -> None:
        self.model = None

    def render(self, beat: NarrationBeat, target: Path, config: StudioConfig) -> None:
        try:
            from kokoro_onnx import Kokoro  # type: ignore
        except Exception as exc:
            raise PipelineError(f"kokoro_onnx is unavailable: {exc}") from exc
        if self.model is None:
            model_path = os.getenv("KOKORO_MODEL", "kokoro-v1.0.onnx")
            voices_path = os.getenv("KOKORO_VOICES", "voices-v1.0.bin")
            if not Path(model_path).exists() or not Path(voices_path).exists():
                raise PipelineError(
                    "Kokoro model files are missing. Set KOKORO_MODEL and KOKORO_VOICES."
                )
            self.model = Kokoro(model_path, voices_path)
        speed = max(0.72, min(1.28, beat.pace))
        samples, sample_rate = self.model.create(
            beat.text,
            voice=config.voice.kokoro_voice,
            speed=speed,
            lang="en-us",
        )
        sf.write(target, samples, sample_rate)


class DiagnosticToneProvider:
    """Offline timing provider for --dry-run only; never accepted in studio mode."""

    name = "diagnostic_tone"
    expressive = False

    def render(self, beat: NarrationBeat, target: Path, config: StudioConfig) -> None:
        words = max(1, len(beat.text.split()))
        duration = max(0.8, words / (2.8 * beat.pace))
        sr = 24000
        t = np.arange(int(duration * sr)) / sr
        base = 150 + 35 * beat.intensity
        syllable = 0.45 + 0.35 * np.sin(2 * np.pi * 3.7 * t)
        carrier = np.sin(2 * np.pi * (base + 18 * np.sin(2 * np.pi * 0.8 * t)) * t)
        audio = 0.07 * carrier * np.clip(syllable, 0, 1)
        fade = min(int(sr * 0.05), len(audio) // 4)
        if fade:
            audio[:fade] *= np.linspace(0, 1, fade)
            audio[-fade:] *= np.linspace(1, 0, fade)
        sf.write(target, audio.astype(np.float32), sr)


def available_voice_providers() -> dict[str, bool]:
    return {
        "chatterbox": importlib.util.find_spec("chatterbox") is not None,
        "edge_tts": importlib.util.find_spec("edge_tts") is not None,
        "kokoro_onnx": importlib.util.find_spec("kokoro_onnx") is not None,
    }


def choose_provider(config: StudioConfig, dry_run: bool = False) -> VoiceProvider:
    if dry_run:
        return DiagnosticToneProvider()
    requested = config.voice.provider.lower()
    available = available_voice_providers()
    if requested == "auto":
        if available["chatterbox"]:
            return ChatterboxProvider()
        if available["edge_tts"]:
            return EdgeProvider()
        if available["kokoro_onnx"]:
            return KokoroProvider()
    elif requested == "chatterbox" and available["chatterbox"]:
        return ChatterboxProvider()
    elif requested == "edge_tts" and available["edge_tts"]:
        return EdgeProvider()
    elif requested == "kokoro_onnx" and available["kokoro_onnx"]:
        return KokoroProvider()
    raise PipelineError(f"Requested voice provider {requested!r} is unavailable")


def _silence(path: Path, milliseconds: int, sample_rate: int = 48000) -> None:
    samples = np.zeros(max(1, int(sample_rate * milliseconds / 1000)), dtype=np.float32)
    sf.write(path, samples, sample_rate)


def render_voice(
    story: StoryBlueprint,
    output_dir: Path,
    config: StudioConfig,
    *,
    dry_run: bool = False,
) -> VoiceRenderResult:
    ensure_dir(output_dir)
    provider = choose_provider(config, dry_run=dry_run)
    if config.studio_mode and config.voice.require_expressive_provider_in_studio and not provider.expressive:
        raise QualityGateError(
            f"Studio mode requires an expressive provider; selected {provider.name}."
        )
    if config.studio_mode and config.voice.studio_allowed_providers and provider.name not in config.voice.studio_allowed_providers:
        raise QualityGateError(
            f"Studio mode allows {config.voice.studio_allowed_providers}, but selected {provider.name}. "
            "Install the approved expressive provider or explicitly change the studio allowlist after a listening review."
        )
    ffmpeg = which("ffmpeg")
    if not ffmpeg:
        raise PipelineError("ffmpeg is required for voice assembly")

    concat_entries: list[str] = []
    cursor = 0.0
    timings: list[dict] = []
    emotion_values: list[float] = []
    for index, beat in enumerate(story.narration):
        if beat.pause_before_ms:
            p = output_dir / f"{index:03d}_pre.wav"
            _silence(p, beat.pause_before_ms)
            concat_entries.append(f"file '{p.resolve().as_posix()}'")
            cursor += beat.pause_before_ms / 1000
        raw = output_dir / f"{index:03d}_{beat.id}.wav"
        provider.render(beat, raw, config)
        normalized = output_dir / f"{index:03d}_{beat.id}_48k.wav"
        post_filters = ["highpass=f=65", "lowpass=f=15500"]
        if provider.name == "chatterbox":
            _, emotion_pitch, emotion_gain = _emotion_modifiers(beat)
            semitones = max(-3.0, min(3.0, beat.pitch_semitones + emotion_pitch))
            pitch_ratio = 2 ** (semitones / 12.0)
            post_filters.extend([
                f"asetrate=48000*{pitch_ratio:.8f}", "aresample=48000",
                f"atempo={max(0.72,min(1.35,beat.pace/pitch_ratio)):.8f}",
                f"volume={beat.volume_db + emotion_gain:.2f}dB",
            ])
        post_filters.append("acompressor=threshold=-18dB:ratio=1.7:attack=12:release=120:makeup=1.2")
        run([
            ffmpeg, "-y", "-i", str(raw), "-ar", "48000", "-ac", "1",
            "-af", ",".join(post_filters), str(normalized),
        ])
        duration = media_duration(normalized)
        # NarrationBeat validates start/end as a pair on every assignment, so a
        # stale end from an earlier pass would reject the new start before end
        # catches up. Clear it first and the window is never briefly inverted.
        beat.end = None
        beat.start = round(cursor, 4)
        beat.end = round(cursor + duration, 4)
        timings.append({
            "id": beat.id,
            "text": beat.text,
            "start": beat.start,
            "end": beat.end,
            "emotion": beat.emotion.value,
            "intensity": beat.intensity,
            "pace": beat.pace,
            "emphasis": beat.emphasis,
            "provider": provider.name,
        })
        emotion_values.append(beat.intensity)
        concat_entries.append(f"file '{normalized.resolve().as_posix()}'")
        cursor += duration
        if beat.pause_after_ms:
            p = output_dir / f"{index:03d}_post.wav"
            _silence(p, beat.pause_after_ms)
            concat_entries.append(f"file '{p.resolve().as_posix()}'")
            cursor += beat.pause_after_ms / 1000

    concat_file = output_dir / "voice_concat.txt"
    concat_file.write_text("\n".join(concat_entries), encoding="utf-8")
    assembled = output_dir / "narration.wav"
    run([
        ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", str(concat_file),
        "-ar", "48000", "-ac", "1", "-c:a", "pcm_s24le", str(assembled),
    ])
    variance = float(max(emotion_values) - min(emotion_values)) if len(emotion_values) > 1 else 0.0
    report = {
        "provider": provider.name,
        "expressive": provider.expressive,
        "duration": media_duration(assembled),
        "emotion_variance": variance,
        "timings": timings,
    }
    atomic_json(output_dir / "voice_report.json", report)
    return VoiceRenderResult(
        path=assembled,
        provider=provider.name,
        duration=float(report["duration"]),
        timings=timings,
        emotion_variance=variance,
    )
