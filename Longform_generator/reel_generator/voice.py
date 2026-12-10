"""Voiceover generation.

Providers (config voice.provider):
  - "kokoro": Kokoro-82M via kokoro-onnx — free, local, no API key. Used in
    BOTH modes; model files (~115MB) auto-download once from GitHub Releases.
    If kokoro isn't installed/downloadable, dry-run falls back to the silent
    placeholder (keeps the zero-setup contract) while live mode raises.
  - "fal": hosted TTS via FAL_KEY, live mode only; dry-run writes silence.

Besides the audio file, this module writes voice_timing.json — the single
authoritative source of per-scene timing for captions and assembly. Measured
TTS chunk durations replace the script's nominal estimates, so downstream
sync never drifts from the real audio.
"""
from __future__ import annotations

import json
import os
import wave
from pathlib import Path

from reel_generator.script_gen import Script

SAMPLE_RATE = 24000
FAL_TTS_ENDPOINT = "fal-ai/minimax/speech-2.5-hd"
SCENE_PAUSE_SECONDS = 0.25

# Kokoro model files are hosted on GitHub Releases rather than HuggingFace —
# HF is blocked on some managed networks where GitHub isn't.
KOKORO_MODEL_URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.int8.onnx"
KOKORO_VOICES_URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin"
KOKORO_MODELS_DIR = Path("models/kokoro")


def voice_timing_path(run_id: str, output_dir: str | Path = "output") -> Path:
    return Path(output_dir) / run_id / "voice_timing.json"


def generate_voiceover(script: Script, config: dict, run_id: str) -> Path:
    mode = config["pipeline"]["mode"]
    provider = config["voice"]["provider"]
    out_dir = Path(config["pipeline"]["output_dir"]) / run_id
    out_dir.mkdir(parents=True, exist_ok=True)

    if provider == "edge":
        try:
            audio_path, durations = _generate_voiceover_edge(script, config, out_dir)
        except Exception as exc:
            if mode == "live":
                print(f"warning: edge-tts failed ({exc}); falling back to kokoro")
                audio_path, durations = _generate_voiceover_kokoro(script, config, out_dir)
            else:
                print(f"[dry-run] edge-tts unavailable ({exc}); using silent placeholder")
                audio_path, durations = _silent_placeholder(script, out_dir)
    elif provider == "kokoro":
        try:
            audio_path, durations = _generate_voiceover_kokoro(script, config, out_dir)
        except Exception as exc:
            if mode == "live":
                raise
            print(f"[dry-run] kokoro unavailable ({exc}); using silent placeholder")
            audio_path, durations = _silent_placeholder(script, out_dir)
    elif mode == "dry-run":
        audio_path, durations = _silent_placeholder(script, out_dir)
    else:
        audio_path, durations = _generate_voiceover_fal(script, config, out_dir)

    _write_timing(script, durations, voice_timing_path(run_id, config["pipeline"]["output_dir"]))
    return audio_path


def _silent_placeholder(script: Script, out_dir: Path) -> tuple[Path, list[float]]:
    audio_path = out_dir / "voice.wav"
    with wave.open(str(audio_path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(SAMPLE_RATE)
        wav.writeframes(b"\x00\x00" * int(script.total_duration_seconds * SAMPLE_RATE))
    return audio_path, [scene.duration_seconds for scene in script.scenes]


def _write_timing(script: Script, durations: list[float], path: Path) -> None:
    scenes = []
    cursor = 0.0
    for i, (scene, dur) in enumerate(zip(script.scenes, durations)):
        scenes.append(
            {
                "scene_index": i,
                "narration_text": scene.narration_text,
                "duration_seconds": dur,
                "start_seconds": cursor,
                "end_seconds": cursor + dur,
            }
        )
        cursor += dur
    path.write_text(
        json.dumps({"total_duration_seconds": cursor, "scenes": scenes}, indent=2),
        encoding="utf-8",
    )


# --- edge-tts (free Microsoft neural voices — most human English) ------------


def _generate_voiceover_edge(
    script: Script, config: dict, out_dir: Path
) -> tuple[Path, list[float]]:
    """Microsoft Edge neural TTS (free, no key; needs network). Noticeably
    more human than kokoro; kokoro remains the offline fallback."""
    import asyncio

    try:
        import truststore

        truststore.inject_into_ssl()
    except ImportError:
        pass

    import edge_tts
    import numpy as np
    from moviepy import AudioFileClip, concatenate_audioclips
    from moviepy.audio.AudioClip import AudioArrayClip

    voice_cfg = config["voice"]
    rate_pct = int(round((float(voice_cfg["speaking_rate"]) - 1.0) * 100))
    rate_str = f"{rate_pct:+d}%"

    chunk_dir = out_dir / "voice_chunks"
    chunk_dir.mkdir(exist_ok=True)

    async def synth(text: str, path: Path) -> None:
        await edge_tts.Communicate(text, voice=voice_cfg["voice_id"],
                                   rate=rate_str).save(str(path))

    pause = AudioArrayClip(np.zeros((int(SCENE_PAUSE_SECONDS * 24000), 2)), fps=24000)
    clips, durations = [], []
    try:
        for i, scene in enumerate(script.scenes):
            chunk_path = chunk_dir / f"scene_{i:02d}.mp3"
            asyncio.run(synth(scene.narration_text, chunk_path))
            clip = AudioFileClip(str(chunk_path))
            clips.append(clip)
            scene_duration = clip.duration
            if i < len(script.scenes) - 1:
                clips.append(pause)
                scene_duration += SCENE_PAUSE_SECONDS
            durations.append(scene_duration)

        audio_path = out_dir / "voice.mp3"
        combined = concatenate_audioclips(clips)
        try:
            combined.write_audiofile(str(audio_path), logger=None)
        finally:
            combined.close()
    finally:
        for clip in clips:
            clip.close()
    return audio_path, durations


# --- kokoro (local, free) ---------------------------------------------------


def _ensure_kokoro_model() -> tuple[Path, Path]:
    import requests

    try:
        import truststore  # OS cert store — fixes TLS interception on managed networks

        truststore.inject_into_ssl()
    except ImportError:
        pass

    KOKORO_MODELS_DIR.mkdir(parents=True, exist_ok=True)
    model_path = KOKORO_MODELS_DIR / "kokoro-v1.0.int8.onnx"
    voices_path = KOKORO_MODELS_DIR / "voices-v1.0.bin"
    for url, path, size in (
        (KOKORO_MODEL_URL, model_path, "88MB"),
        (KOKORO_VOICES_URL, voices_path, "27MB"),
    ):
        if path.is_file():
            continue
        print(f"downloading kokoro {path.name} (one-time, ~{size})...")
        resp = requests.get(url, stream=True, timeout=120)
        resp.raise_for_status()
        tmp = path.with_suffix(path.suffix + ".partial")
        with open(tmp, "wb") as f:
            for chunk in resp.iter_content(chunk_size=1024 * 1024):
                f.write(chunk)
        tmp.replace(path)
    return model_path, voices_path


def _generate_voiceover_kokoro(
    script: Script, config: dict, out_dir: Path
) -> tuple[Path, list[float]]:
    import numpy as np
    import soundfile as sf
    from kokoro_onnx import Kokoro

    model_path, voices_path = _ensure_kokoro_model()
    model = Kokoro(str(model_path), str(voices_path))
    voice_cfg = config["voice"]

    chunks, durations = [], []
    sample_rate = SAMPLE_RATE
    for i, scene in enumerate(script.scenes):
        # Whole-scene synthesis: kokoro's prosody is best with full context.
        # (Sentence-splitting was tried and sounded choppier, not more human.)
        # trim=False: kokoro-onnx's silence-trimming can silently return an
        # EMPTY array for certain text (numeric overflow in its energy calc).
        samples, sample_rate = model.create(
            scene.narration_text,
            voice=voice_cfg["voice_id"],
            speed=float(voice_cfg["speaking_rate"]),
            lang=voice_cfg["language"].lower(),
            trim=False,
        )
        if len(samples) == 0:
            raise RuntimeError(f"kokoro returned empty audio for scene {i}")

        # The int8 model can emit NaN/Inf for short all-caps acronyms ("AI" is
        # a confirmed trigger — and this channel's niche is AI). Repair with
        # silence instead of letting a glitch reach the final narration.
        bad = np.isnan(samples) | np.isinf(samples)
        if bad.any():
            print(
                f"  warning: scene {i}: repaired {int(bad.sum())} invalid kokoro "
                "sample(s) with silence — listen to this scene before publishing"
            )
            samples = np.nan_to_num(samples, nan=0.0, posinf=1.0, neginf=-1.0)

        if i < len(script.scenes) - 1:
            samples = np.concatenate(
                [samples, np.zeros(int(SCENE_PAUSE_SECONDS * sample_rate), dtype=samples.dtype)]
            )
        chunks.append(samples)
        durations.append(len(samples) / sample_rate)

    audio = np.concatenate(chunks)
    peak = np.abs(audio).max()
    if peak > 0:
        audio = audio * (0.9 / peak)

    audio_path = out_dir / "voice.wav"
    sf.write(str(audio_path), audio, sample_rate)
    return audio_path, durations


# --- fal (hosted, live mode only) --------------------------------------------


def _generate_voiceover_fal(
    script: Script, config: dict, out_dir: Path
) -> tuple[Path, list[float]]:
    if not os.environ.get("FAL_KEY"):
        raise RuntimeError("voice.provider 'fal' requires FAL_KEY in the environment")

    from moviepy import AudioFileClip, concatenate_audioclips

    chunk_dir = out_dir / "voice_chunks"
    chunk_dir.mkdir(exist_ok=True)

    clips, durations = [], []
    try:
        for i, scene in enumerate(script.scenes):
            chunk_path = chunk_dir / f"scene_{i:02d}.mp3"
            chunk_path.write_bytes(_call_fal_tts(scene.narration_text, config))
            clip = AudioFileClip(str(chunk_path))
            clips.append(clip)
            durations.append(clip.duration)

        audio_path = out_dir / "voice.mp3"
        combined = concatenate_audioclips(clips)
        try:
            combined.write_audiofile(str(audio_path), logger=None)
        finally:
            combined.close()
    finally:
        for clip in clips:
            clip.close()
    return audio_path, durations


def _call_fal_tts(text: str, config: dict) -> bytes:
    """The only network API call in this module (fal provider, live mode)."""
    import fal_client
    import requests

    voice_cfg = config["voice"]
    result = fal_client.subscribe(
        FAL_TTS_ENDPOINT,
        arguments={
            "text": text,
            "voice_setting": {
                "voice_id": voice_cfg["voice_id"],
                "speed": voice_cfg["speaking_rate"],
            },
        },
    )
    response = requests.get(result["audio"]["url"], timeout=120)
    response.raise_for_status()
    return response.content
