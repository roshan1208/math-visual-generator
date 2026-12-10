"""Narration: one Edge TTS clip per musical phrase (natural prosody within a
phrase), placed on the phrase grid from script.json. Word timestamps from
Edge's WordBoundary events become absolute cue times the scene animates to.

Writes build/narration.wav and build/narration.json; fails loudly if any
clip would spill into the next phrase.
"""
from __future__ import annotations

import asyncio
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).parent
BUILD = HERE / "build"
SR = 48000
TICKS = 1e7  # Edge offsets are in 100 ns units


def ffmpeg() -> str:
    import imageio_ffmpeg

    return imageio_ffmpeg.get_ffmpeg_exe()


async def synth(text: str, voice: str, rate: str, mp3: Path) -> list[dict]:
    import edge_tts

    words, audio = [], bytearray()
    comm = edge_tts.Communicate(text, voice=voice, rate=rate, boundary="WordBoundary")
    async for chunk in comm.stream():
        if chunk["type"] == "audio":
            audio += chunk["data"]
        elif chunk["type"] == "WordBoundary":
            s = chunk["offset"] / TICKS
            words.append({"text": chunk["text"], "start": s, "end": s + chunk["duration"] / TICKS})
    mp3.write_bytes(bytes(audio))
    return words


def decode(mp3: Path) -> np.ndarray:
    raw = subprocess.run(
        [ffmpeg(), "-v", "error", "-i", str(mp3), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
        capture_output=True, check=True,
    ).stdout
    return np.frombuffer(raw, np.float32).copy()


def main():
    import truststore  # corporate TLS interception: trust the OS store

    truststore.inject_into_ssl()
    sys.stdout.reconfigure(encoding="utf-8")
    BUILD.mkdir(exist_ok=True)
    cfg = json.loads((HERE / "script.json").read_text(encoding="utf-8"))
    phrases = cfg["phrases"]
    track = np.zeros(int((cfg["end"] + 1) * SR), np.float32)
    out, problems = [], []

    for i, ph in enumerate(phrases):
        mp3 = BUILD / f"vo_{ph['id']}.mp3"
        words = asyncio.run(synth(ph["text"], cfg["voice"], cfg["rate"], mp3))
        clip = decode(mp3)
        if "align" in ph:
            w = next(w for w in words if w["text"] == ph["align"]["word"])
            at = ph["align"]["at"] - w["start"]
        else:
            at = ph["start"] + ph["lead"]
        speech_end = at + words[-1]["end"]
        limit = phrases[i + 1]["start"] - 0.25 if i + 1 < len(phrases) else cfg["end"] - 1.0
        # The line before an aligned reveal must clear the aligned clip's own lead-in.
        if i + 1 < len(phrases) and "align" in phrases[i + 1]:
            limit = phrases[i + 1]["align"]["at"] - 0.45
        status = "ok" if speech_end <= limit and at >= ph["start"] - 0.3 else "OVERFLOW"
        if status != "ok":
            problems.append(ph["id"])
        print(f"{ph['id']:9s} {len(words):3d} words  voice {at:7.2f} → {speech_end:7.2f}  (limit {limit:7.2f})  {status}")

        s = int(at * SR)
        track[s : s + len(clip)] += clip[: len(track) - s]
        out.append({
            "id": ph["id"], "start": ph["start"], "voice_at": at,
            "words": [{"text": w["text"], "start": round(at + w["start"], 3), "end": round(at + w["end"], 3)} for w in words],
        })

    sf.write(BUILD / "narration.wav", track[: int(cfg["end"] * SR)], SR)
    (BUILD / "narration.json").write_text(json.dumps({"end": cfg["end"], "phrases": out}, indent=1, ensure_ascii=False), encoding="utf-8")
    if problems:
        sys.exit(f"overflow in: {problems} — shorten text or raise rate")
    print("narration ok")


if __name__ == "__main__":
    main()
