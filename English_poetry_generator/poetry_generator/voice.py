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

from poetry_generator.script_gen import Script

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

    segments = None
    if provider == "edge":
        try:
            audio_path, durations, segments = _generate_voiceover_edge(script, config, out_dir)
        except Exception as exc:
            if mode == "live":
                print(f"warning: edge-tts failed ({exc}); falling back to kokoro")
                audio_path, durations, segments = _generate_voiceover_kokoro(script, config, out_dir)
            else:
                print(f"[dry-run] edge-tts unavailable ({exc}); using silent placeholder")
                audio_path, durations = _silent_placeholder(script, out_dir)
    elif provider == "kokoro":
        try:
            audio_path, durations, segments = _generate_voiceover_kokoro(script, config, out_dir)
        except Exception as exc:
            if mode == "live":
                raise
            print(f"[dry-run] kokoro unavailable ({exc}); using silent placeholder")
            audio_path, durations = _silent_placeholder(script, out_dir)
    elif mode == "dry-run":
        audio_path, durations = _silent_placeholder(script, out_dir)
    else:
        audio_path, durations = _generate_voiceover_fal(script, config, out_dir)

    _write_timing(script, durations,
                  voice_timing_path(run_id, config["pipeline"]["output_dir"]),
                  segments)
    return audio_path


def _silent_placeholder(script: Script, out_dir: Path) -> tuple[Path, list[float]]:
    audio_path = out_dir / "voice.wav"
    with wave.open(str(audio_path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(SAMPLE_RATE)
        wav.writeframes(b"\x00\x00" * int(script.total_duration_seconds * SAMPLE_RATE))
    return audio_path, [scene.duration_seconds for scene in script.scenes]


def _write_timing(script: Script, durations: list[float], path: Path,
                  segments: list[list[dict]] | None = None) -> None:
    scenes = []
    cursor = 0.0
    for i, (scene, dur) in enumerate(zip(script.scenes, durations)):
        entry = {
            "scene_index": i,
            "narration_text": scene.narration_text,
            "duration_seconds": dur,
            "start_seconds": cursor,
            "end_seconds": cursor + dur,
        }
        if segments is not None and i < len(segments):
            # Per recited line, in absolute time — captions sync to each line.
            entry["segments"] = [
                {"text": seg["text"], "start_seconds": cursor + seg["start"],
                 "end_seconds": cursor + seg["end"]}
                for seg in segments[i]
            ]
        scenes.append(entry)
        cursor += dur
    path.write_text(
        json.dumps({"total_duration_seconds": cursor, "scenes": scenes}, indent=2),
        encoding="utf-8",
    )


# --- edge-tts (free Microsoft neural voices — best Hindi quality) ------------


VERSE_LINE_PAUSE_SECONDS = 0.6   # the silence between misras — where poetry lives
VERSE_RATE_EXTRA = -6            # verse lines recited slower than connective lines
VERSE_PITCH = "-6Hz"             # and a touch lower/warmer


def _split_recitation_lines(text: str) -> list[str]:
    """Split narration into recitation lines at danda/newline/sentence ends."""
    import re

    parts = re.split(r"(?<=[।!?॥])\s+|\n+", text.strip())
    return [p.strip() for p in parts if p.strip()] or [text.strip()]


def _generate_voiceover_edge(
    script: Script, config: dict, out_dir: Path
) -> tuple[Path, list[float], list[list[dict]]]:
    """Microsoft Edge neural TTS, recited like a mehfil: verse scenes are
    synthesized line by line with real silences between misras, slightly
    slower and lower than connective narration. Returns per-scene segment
    timings so captions can sync to each recited line exactly."""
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
    base_pct = int(round((float(voice_cfg["speaking_rate"]) - 1.0) * 100))

    chunk_dir = out_dir / "voice_chunks"
    chunk_dir.mkdir(exist_ok=True)

    async def synth(text: str, path: Path, rate_pct: int, pitch: str) -> None:
        await edge_tts.Communicate(text, voice=voice_cfg["voice_id"],
                                   rate=f"{rate_pct:+d}%", pitch=pitch).save(str(path))

    def silence(seconds: float):
        return AudioArrayClip(np.zeros((int(seconds * 24000), 2)), fps=24000)

    clips, durations, all_segments = [], [], []
    try:
        for i, scene in enumerate(script.scenes):
            is_verse = bool(scene.animation and scene.animation.template == "verse_reveal")
            lines = _split_recitation_lines(scene.narration_text)
            rate_pct = base_pct + (VERSE_RATE_EXTRA if is_verse else 0)
            pitch = VERSE_PITCH if is_verse else "+0Hz"
            line_pause = VERSE_LINE_PAUSE_SECONDS if is_verse else 0.35

            cursor = 0.0
            segments = []
            for j, line in enumerate(lines):
                chunk_path = chunk_dir / f"scene_{i:02d}_line_{j}.mp3"
                asyncio.run(synth(line, chunk_path, rate_pct, pitch))
                clip = AudioFileClip(str(chunk_path))
                clips.append(clip)
                segments.append({"text": line, "start": cursor,
                                 "end": cursor + clip.duration})
                cursor += clip.duration
                if j < len(lines) - 1:
                    clips.append(silence(line_pause))
                    cursor += line_pause
            if i < len(script.scenes) - 1:
                clips.append(silence(SCENE_PAUSE_SECONDS))
                cursor += SCENE_PAUSE_SECONDS
            durations.append(cursor)
            all_segments.append(segments)

        audio_path = out_dir / "voice.mp3"
        combined = concatenate_audioclips(clips)
        try:
            combined.write_audiofile(str(audio_path), logger=None)
        finally:
            combined.close()
    finally:
        for clip in clips:
            clip.close()
    return audio_path, durations, all_segments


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
) -> tuple[Path, list[float], list[list[dict]]]:
    """Kokoro, recited like a reading: verse scenes are synthesized line by
    line with real silences between lines (poem lines are natural breath
    boundaries, unlike prose sentences). Returns per-scene segment timings
    like the edge path, so captions sync to each recited line."""
    import numpy as np
    import soundfile as sf
    from kokoro_onnx import Kokoro

    model_path, voices_path = _ensure_kokoro_model()
    model = Kokoro(str(model_path), str(voices_path))
    voice_cfg = config["voice"]
    base_speed = float(voice_cfg["speaking_rate"])
    lang = "en-us" if voice_cfg["language"].lower().startswith("en") else voice_cfg["language"].lower()

    chunks, durations, all_segments = [], [], []
    sample_rate = SAMPLE_RATE
    for i, scene in enumerate(script.scenes):
        is_verse = bool(scene.animation and scene.animation.template == "verse_reveal")
        lines = _split_recitation_lines(scene.narration_text)
        speed = base_speed * (0.96 if is_verse else 1.0)
        line_pause = VERSE_LINE_PAUSE_SECONDS if is_verse else 0.35

        cursor = 0.0
        segments = []
        scene_chunks = []
        for j, line in enumerate(lines):
            # trim=False: kokoro-onnx's silence-trimming can silently return
            # an EMPTY array (numeric overflow in its energy calc).
            samples, sample_rate = model.create(
                line,
                voice=voice_cfg["voice_id"],
                speed=speed,
                lang=lang,
                trim=False,
            )
            if len(samples) == 0:
                raise RuntimeError(f"kokoro returned empty audio for scene {i}: {line!r}")
            bad = np.isnan(samples) | np.isinf(samples)
            if bad.any():
                samples = np.nan_to_num(samples, nan=0.0, posinf=1.0, neginf=-1.0)
            segments.append({"text": line, "start": cursor,
                             "end": cursor + len(samples) / sample_rate})
            cursor += len(samples) / sample_rate
            scene_chunks.append(samples)
            if j < len(lines) - 1:
                gap = np.zeros(int(line_pause * sample_rate), dtype=samples.dtype)
                scene_chunks.append(gap)
                cursor += line_pause

        samples = np.concatenate(scene_chunks)
        if len(samples) == 0:
            raise RuntimeError(f"kokoro returned empty audio for scene {i}")

        if i < len(script.scenes) - 1:
            samples = np.concatenate(
                [samples, np.zeros(int(SCENE_PAUSE_SECONDS * sample_rate), dtype=samples.dtype)]
            )
            cursor += SCENE_PAUSE_SECONDS
        chunks.append(samples)
        durations.append(len(samples) / sample_rate)
        all_segments.append(segments)

    audio = np.concatenate(chunks)
    peak = np.abs(audio).max()
    if peak > 0:
        audio = audio * (0.9 / peak)

    audio_path = out_dir / "voice.wav"
    sf.write(str(audio_path), audio, sample_rate)
    return audio_path, durations, all_segments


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
