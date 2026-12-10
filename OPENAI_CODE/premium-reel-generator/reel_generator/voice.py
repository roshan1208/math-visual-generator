"""Voice synthesis and authoritative scene timing.

All providers synthesize one chunk per scene. The module then inserts a
consistent configured pause, writes one combined narration file, and records
both spoken and timeline durations in ``voice_timing.json``.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import wave
from pathlib import Path

from reel_generator.script_gen import Script

SAMPLE_RATE = 24000
FAL_TTS_ENDPOINT = "fal-ai/minimax/speech-2.5-hd"
KOKORO_MODEL_URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.int8.onnx"
KOKORO_VOICES_URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin"
KOKORO_MODELS_DIR = Path("models/kokoro")


def voice_timing_path(run_id: str, output_dir: str | Path = "output") -> Path:
    return Path(output_dir) / run_id / "voice_timing.json"


def generate_voiceover(script: Script, config: dict, run_id: str) -> Path:
    mode = config["pipeline"]["mode"]
    provider = str(config["voice"]["provider"]).lower()
    out_dir = Path(config["pipeline"]["output_dir"]) / run_id
    out_dir.mkdir(parents=True, exist_ok=True)
    pause_seconds = max(0.0, float(config["voice"].get("scene_pause_seconds", 0.18)))

    if mode == "dry-run":
        audio_path, speech_durations = _silent_placeholder(script, out_dir, pause_seconds)
    elif provider == "edge":
        try:
            audio_path, speech_durations = _generate_voiceover_edge(script, config, out_dir, pause_seconds)
        except Exception as exc:
            print(f"  warning: edge-tts failed ({exc}); falling back to Kokoro")
            audio_path, speech_durations = _generate_voiceover_kokoro(script, config, out_dir, pause_seconds)
    elif provider == "kokoro":
        try:
            audio_path, speech_durations = _generate_voiceover_kokoro(script, config, out_dir, pause_seconds)
        except Exception as exc:
            raise RuntimeError(f"Kokoro synthesis failed: {exc}") from exc
    elif provider == "fal":
        audio_path, speech_durations = _generate_voiceover_fal(script, config, out_dir, pause_seconds)
    else:
        raise ValueError(f"unsupported voice provider: {provider}")

    _write_timing(
        script,
        speech_durations,
        pause_seconds,
        voice_timing_path(run_id, config["pipeline"]["output_dir"]),
        provider=provider if mode == "live" else "dry-run-silence",
    )
    return audio_path


def load_voice_timing(run_id: str, output_dir: str | Path = "output") -> dict:
    return json.loads(voice_timing_path(run_id, output_dir).read_text(encoding="utf-8"))


def _silent_placeholder(
    script: Script,
    out_dir: Path,
    pause_seconds: float,
) -> tuple[Path, list[float]]:
    # Preserve the nominal total rather than adding pauses on top of it.
    speech_durations = [
        max(0.25, scene.duration_seconds - (pause_seconds if index < len(script.scenes) - 1 else 0.0))
        for index, scene in enumerate(script.scenes)
    ]
    total = sum(speech_durations) + pause_seconds * max(0, len(script.scenes) - 1)
    audio_path = out_dir / "voice.wav"
    with wave.open(str(audio_path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(SAMPLE_RATE)
        wav.writeframes(b"\x00\x00" * int(round(total * SAMPLE_RATE)))
    return audio_path, speech_durations


def _write_timing(
    script: Script,
    speech_durations: list[float],
    pause_seconds: float,
    path: Path,
    *,
    provider: str,
) -> None:
    if len(speech_durations) != len(script.scenes):
        raise ValueError("voice provider returned a duration count that does not match the script")
    scenes: list[dict] = []
    cursor = 0.0
    for index, (scene, speech_duration) in enumerate(zip(script.scenes, speech_durations)):
        pause_after = pause_seconds if index < len(script.scenes) - 1 else 0.0
        timeline_duration = float(speech_duration) + pause_after
        word_count = len(scene.narration_text.split())
        scenes.append(
            {
                "scene_index": index,
                "beat": scene.beat,
                "narration_text": scene.narration_text,
                "word_count": word_count,
                "speech_duration_seconds": round(float(speech_duration), 6),
                "pause_after_seconds": round(pause_after, 6),
                "duration_seconds": round(timeline_duration, 6),
                "start_seconds": round(cursor, 6),
                "speech_end_seconds": round(cursor + float(speech_duration), 6),
                "end_seconds": round(cursor + timeline_duration, 6),
                "words_per_second": round(word_count / max(float(speech_duration), 0.001), 3),
            }
        )
        cursor += timeline_duration
    path.write_text(
        json.dumps(
            {
                "provider": provider,
                "sample_rate": SAMPLE_RATE,
                "total_duration_seconds": round(cursor, 6),
                "scenes": scenes,
            },
            indent=2,
        ),
        encoding="utf-8",
    )


# ---- Edge TTS ---------------------------------------------------------------


def _generate_voiceover_edge(
    script: Script,
    config: dict,
    out_dir: Path,
    pause_seconds: float,
) -> tuple[Path, list[float]]:
    import asyncio

    _inject_truststore()
    import edge_tts

    voice_cfg = config["voice"]
    rate_percent = int(round((float(voice_cfg["speaking_rate"]) - 1.0) * 100))
    rate = f"{rate_percent:+d}%"
    chunk_dir = out_dir / "voice_chunks"
    chunk_dir.mkdir(exist_ok=True)

    async def synthesize_all() -> None:
        for index, scene in enumerate(script.scenes):
            target = chunk_dir / f"scene_{index:02d}.mp3"
            communication = edge_tts.Communicate(
                scene.narration_text,
                voice=voice_cfg["voice_id"],
                rate=rate,
            )
            await communication.save(str(target))

    asyncio.run(synthesize_all())
    paths = [chunk_dir / f"scene_{index:02d}.mp3" for index in range(len(script.scenes))]
    return _combine_audio_chunks(paths, out_dir / "voice.wav", pause_seconds)


# ---- Kokoro -----------------------------------------------------------------


def _ensure_kokoro_model() -> tuple[Path, Path]:
    import requests

    _inject_truststore()
    KOKORO_MODELS_DIR.mkdir(parents=True, exist_ok=True)
    model_path = KOKORO_MODELS_DIR / "kokoro-v1.0.int8.onnx"
    voices_path = KOKORO_MODELS_DIR / "voices-v1.0.bin"
    for url, path in ((KOKORO_MODEL_URL, model_path), (KOKORO_VOICES_URL, voices_path)):
        if path.is_file() and path.stat().st_size > 1024:
            continue
        print(f"  downloading Kokoro model asset {path.name} (one-time)")
        response = requests.get(url, stream=True, timeout=180)
        response.raise_for_status()
        temporary = path.with_suffix(path.suffix + ".partial")
        with temporary.open("wb") as handle:
            for chunk in response.iter_content(chunk_size=1024 * 1024):
                if chunk:
                    handle.write(chunk)
        temporary.replace(path)
    return model_path, voices_path


def _generate_voiceover_kokoro(
    script: Script,
    config: dict,
    out_dir: Path,
    pause_seconds: float,
) -> tuple[Path, list[float]]:
    import numpy as np
    import soundfile as sf
    from kokoro_onnx import Kokoro

    model_path, voices_path = _ensure_kokoro_model()
    model = Kokoro(str(model_path), str(voices_path))
    voice_cfg = config["voice"]
    chunks: list = []
    speech_durations: list[float] = []
    sample_rate = SAMPLE_RATE
    chunk_dir = out_dir / "voice_chunks"
    chunk_dir.mkdir(exist_ok=True)

    for index, scene in enumerate(script.scenes):
        samples, sample_rate = model.create(
            scene.narration_text,
            voice=voice_cfg["voice_id"],
            speed=float(voice_cfg["speaking_rate"]),
            lang=str(voice_cfg["language"]).lower(),
            trim=False,
        )
        samples = np.asarray(samples, dtype=np.float32).reshape(-1)
        if samples.size == 0:
            raise RuntimeError(f"Kokoro returned empty audio for scene {index}")
        invalid = ~np.isfinite(samples)
        if invalid.any():
            print(f"  warning: scene {index}: repaired {int(invalid.sum())} invalid TTS samples")
            samples = np.nan_to_num(samples, nan=0.0, posinf=1.0, neginf=-1.0)
        peak = float(np.max(np.abs(samples)))
        if peak > 1.0:
            samples = samples / peak
        speech_durations.append(samples.size / sample_rate)
        sf.write(str(chunk_dir / f"scene_{index:02d}.wav"), samples, sample_rate)
        chunks.append(samples)
        if index < len(script.scenes) - 1 and pause_seconds > 0:
            chunks.append(np.zeros(int(round(pause_seconds * sample_rate)), dtype=np.float32))

    audio = np.concatenate(chunks)
    peak = float(np.max(np.abs(audio))) if audio.size else 0.0
    if peak > 0:
        audio *= 0.92 / peak
    audio_path = out_dir / "voice.wav"
    sf.write(str(audio_path), audio, sample_rate, subtype="PCM_16")
    return audio_path, speech_durations


# ---- FAL --------------------------------------------------------------------


def _generate_voiceover_fal(
    script: Script,
    config: dict,
    out_dir: Path,
    pause_seconds: float,
) -> tuple[Path, list[float]]:
    if not os.environ.get("FAL_KEY"):
        raise RuntimeError("voice provider fal requires FAL_KEY")
    chunk_dir = out_dir / "voice_chunks"
    chunk_dir.mkdir(exist_ok=True)
    paths: list[Path] = []
    for index, scene in enumerate(script.scenes):
        path = chunk_dir / f"scene_{index:02d}.mp3"
        path.write_bytes(_call_fal_tts(scene.narration_text, config))
        paths.append(path)
    return _combine_audio_chunks(paths, out_dir / "voice.wav", pause_seconds)


def _call_fal_tts(text: str, config: dict) -> bytes:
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


# ---- Shared audio helpers ----------------------------------------------------


def _combine_audio_chunks(
    paths: list[Path],
    output_path: Path,
    pause_seconds: float,
) -> tuple[Path, list[float]]:
    import numpy as np
    from moviepy import AudioFileClip, concatenate_audioclips
    from moviepy.audio.AudioClip import AudioArrayClip

    clips = []
    speech_durations: list[float] = []
    try:
        for index, path in enumerate(paths):
            clip = AudioFileClip(str(path))
            clips.append(clip)
            speech_durations.append(float(clip.duration))
            if index < len(paths) - 1 and pause_seconds > 0:
                pause_samples = np.zeros((int(round(pause_seconds * SAMPLE_RATE)), 2), dtype=np.float32)
                clips.append(AudioArrayClip(pause_samples, fps=SAMPLE_RATE))
        combined = concatenate_audioclips(clips)
        try:
            combined.write_audiofile(
                str(output_path),
                fps=SAMPLE_RATE,
                codec="pcm_s16le",
                logger=None,
            )
        finally:
            combined.close()
    finally:
        for clip in clips:
            try:
                clip.close()
            except Exception:
                pass
    return output_path, speech_durations


def probe_audio_duration(path: str | Path) -> float:
    ffprobe = shutil.which("ffprobe")
    if ffprobe is None:
        raise RuntimeError("ffprobe is required to inspect audio")
    result = subprocess.run(
        [
            ffprobe,
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return float(result.stdout.strip())


def _inject_truststore() -> None:
    try:
        import truststore

        truststore.inject_into_ssl()
    except ImportError:
        pass
