"""Broadcast-style final mix: music ducks under narration (sidechain), SFX sit
on top, and the result is loudness-normalised to the Shorts/streaming target.

One ffmpeg pass keeps this deterministic and fast; the old moviepy volume mix
left music flat under the voice and levels uneven between videos.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

TARGET_LUFS = -14.0
TRUE_PEAK_DB = -1.5
MUSIC_GAIN = 0.35        # pre-duck level; ducking brings it ~12 dB lower under speech
SFX_GAIN = 1.0
# Voice polish so synthetic narration sits like a recorded voice: cut rumble, tame boxiness, add presence,
# even out dynamics, and a very short room tail so it is not dry/"in the computer".
VOICE_CHAIN = ("highpass=f=85,equalizer=f=220:t=q:w=1:g=-1.5,equalizer=f=3800:t=q:w=1.2:g=2.5,"
               "equalizer=f=9000:t=q:w=1:g=-1.5,"
               "acompressor=threshold=0.09:ratio=3:attack=8:release=140:makeup=2,"
               "aecho=0.85:0.9:28|55:0.10|0.05")


def _ffmpeg() -> str:
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        return "ffmpeg"


def mix_master(voice: Path, sfx: Path, music: Path | None, duration: float, out: Path) -> Path:
    """Write the mastered mix to `out` (wav, 44.1 kHz stereo)."""
    inputs = ["-i", str(voice), "-i", str(sfx)]
    if music:
        inputs += ["-stream_loop", "-1", "-i", str(music)]
        graph = (
            f"[0:a]aresample=44100,{VOICE_CHAIN},asplit=2[v1][v2];"
            f"[2:a]aresample=44100,volume={MUSIC_GAIN},afade=t=in:d=1.0[m];"
            "[m][v2]sidechaincompress=threshold=0.02:ratio=10:attack=15:release=450:makeup=1[md];"
            f"[1:a]aresample=44100,volume={SFX_GAIN}[s];"
            "[v1][md][s]amix=inputs=3:duration=first:normalize=0[mix];"
        )
    else:
        graph = (
            f"[0:a]aresample=44100,{VOICE_CHAIN}[v];"
            f"[1:a]aresample=44100,volume={SFX_GAIN}[s];"
            "[v][s]amix=inputs=2:duration=first:normalize=0[mix];"
        )
    graph += (
        f"[mix]atrim=0:{duration:.3f},afade=t=out:st={max(duration - 0.8, 0):.3f}:d=0.8,"
        f"loudnorm=I={TARGET_LUFS}:TP={TRUE_PEAK_DB}:LRA=9,aresample=44100[out]"
    )
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = [_ffmpeg(), "-y", "-loglevel", "error", *inputs,
           "-filter_complex", graph, "-map", "[out]", "-ac", "2", str(out)]
    subprocess.run(cmd, check=True)
    return out
