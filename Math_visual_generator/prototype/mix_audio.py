"""Builds the soundtrack: music bed + procedural SFX placed from events.json,
then muxes it onto the rendered (silent) video.

Usage: python mix_audio.py <video.mp4> <out.mp4>
SFX notes are drawn from F minor pentatonic: the track is in F minor
(chroma/Krumhansl estimate), so chimes sit inside the music, not on top of it.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).parent
MUSIC = HERE.parents[1] / "Longform_generator" / "assets" / "music" / "Patrick Patrikios - Crazy.mp3"
SR = 48000
FADE_START, END = 86.4, 90.0

NOTE_HZ = {
    "C5": 523.25, "F5": 698.46, "Ab5": 830.61, "Bb5": 932.33,
    "C6": 1046.50, "Eb6": 1244.51, "F6": 1396.91,
}


def ffmpeg() -> str:
    import imageio_ffmpeg

    return imageio_ffmpeg.get_ffmpeg_exe()


def env(n, attack, decay):
    t = np.arange(n) / SR
    return np.minimum(t / attack, 1.0) * np.exp(-t / decay)


def lowpass(x, w):
    return np.convolve(x, np.ones(w) / w, mode="same")


def norm(x):
    p = np.abs(x).max()
    return x / p if p > 0 else x


def tick(note="F5", soft=False):
    """Soft mallet pluck on a scale note: pitched, short, woody."""
    n = int(0.35 * SR)
    t = np.arange(n) / SR
    f = NOTE_HZ[note]
    tone = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 30)
    knock = lowpass(np.random.default_rng(3).standard_normal(n), 12) * np.exp(-t * 220)
    out = norm(tone * env(n, 0.002, 0.09) + 0.25 * knock)
    return out * (0.10 if soft else 0.16)


def pop():
    n = int(0.25 * SR)
    t = np.arange(n) / SR
    freq = 180 * np.exp(-t * 22) + 60
    body = np.sin(2 * np.pi * np.cumsum(freq) / SR) * env(n, 0.003, 0.06)
    return norm(body) * 0.28


def whoosh(dur=0.7):
    n = int(dur * SR)
    t = np.arange(n) / SR
    raw = np.random.default_rng(9).standard_normal(n)
    body = lowpass(raw, 220) + 0.35 * (lowpass(raw, 60) - lowpass(raw, 300)) * (t / dur)
    p = t / dur
    e = np.where(p < 0.65, np.sin(np.pi * p / 1.3) ** 2, np.cos(np.pi * (p - 0.65) / 0.7) ** 2)
    return norm(body) * e * 0.22


def riser(dur=2.4):
    n = int(dur * SR)
    t = np.arange(n) / SR
    noise = lowpass(np.random.default_rng(4).standard_normal(n), 90)
    # Rising F-root sweep (F3 → F5) so the tension resolves into the reveal.
    f = 174.6 * 4 ** ((t / dur) ** 2)
    sweep = np.sin(2 * np.pi * np.cumsum(f) / SR)
    return norm(0.6 * noise + 0.4 * sweep) * (t / dur) ** 2.2 * 0.24


def impact(big=False):
    n = int((1.8 if big else 0.9) * SR)
    t = np.arange(n) / SR
    sub = np.sin(2 * np.pi * np.cumsum(55 + 60 * np.exp(-t * 14)) / SR) * env(n, 0.002, 0.35 if big else 0.2)
    shimmer = sum(np.sin(2 * np.pi * NOTE_HZ[k] * t) / (i + 1) for i, k in enumerate(("F5", "C6", "F6")))
    shimmer *= env(n, 0.01, 0.6 if big else 0.25)
    out = norm(sub) + (0.35 if big else 0.18) * norm(shimmer)
    return norm(out) * (0.42 if big else 0.3)


def chime(note="C6"):
    n = int(1.4 * SR)
    t = np.arange(n) / SR
    f = NOTE_HZ[note]
    out = sum(np.sin(2 * np.pi * f * m * t) * np.exp(-t * (3 + 2.5 * m)) / m for m in (1, 2, 3))
    return norm(out) * env(n, 0.003, 10) * 0.2


def build_sfx(events: list[dict], total: float) -> np.ndarray:
    track = np.zeros(int((total + 2) * SR))
    for ev in events:
        k = ev["kind"]
        if k == "tick":
            clip = tick(ev.get("note", "F5"), ev.get("soft", False))
        elif k == "pop":
            clip = pop()
        elif k == "whoosh":
            clip = whoosh()
        elif k == "riser":
            clip = riser(ev.get("dur", 2.4))
        elif k == "impact":
            clip = impact(ev.get("big", False))
        elif k == "chime":
            clip = chime(ev.get("note", "C6"))
        else:
            raise ValueError(k)
        # Whooshes peak at their end; place them so the peak hits the event.
        at = ev["t"] - (0.45 if k == "whoosh" else 0.0)
        s = max(0, int(at * SR))
        e = min(len(track), s + len(clip))
        track[s:e] += clip[: e - s]
    return track[: int(total * SR)]


def main(video: Path, out: Path):
    data = json.loads((HERE / "events.json").read_text(encoding="utf-8"))
    sfx = build_sfx(data["events"], END)
    sfx_path = out.with_suffix(".sfx.wav")
    sf.write(sfx_path, np.stack([sfx, sfx], 1).astype(np.float32), SR)

    fc = (
        f"[1:a]atrim=0:{END},asetpts=PTS-STARTPTS,afade=t=out:st={FADE_START}:d={END - FADE_START},volume=0.85[m];"
        "[2:a]volume=1.0[s];"
        "[m][s]amix=inputs=2:normalize=0,alimiter=limit=0.95,loudnorm=I=-14:TP=-1.5:LRA=11[a]"
    )
    cmd = [
        ffmpeg(), "-y", "-v", "error", "-i", str(video), "-i", str(MUSIC), "-i", str(sfx_path),
        "-filter_complex", fc, "-map", "0:v", "-map", "[a]",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", str(SR), "-t", str(END), str(out),
    ]
    subprocess.run(cmd, check=True)
    print("wrote", out)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
