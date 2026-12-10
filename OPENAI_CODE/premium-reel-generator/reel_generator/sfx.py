"""Deterministic procedural sound design with exact timeline length."""
from __future__ import annotations

import json
from pathlib import Path

SAMPLE_RATE = 24000
RISER_GAIN = 0.18
WHOOSH_GAIN = 0.22
THUMP_GAIN = 0.25
TICK_GAIN = 0.07
CHIME_GAIN = 0.28
REVEAL_GAIN = 0.22


def build_sfx_track(timing_path: Path, captions_path: Path, out_path: Path) -> Path:
    import numpy as np
    import soundfile as sf

    timing = json.loads(Path(timing_path).read_text(encoding="utf-8"))
    captions = json.loads(Path(captions_path).read_text(encoding="utf-8"))
    total = float(timing["total_duration_seconds"])
    # No padding: the SFX track must end on the exact authoritative timeline.
    track = np.zeros(max(1, int(round(total * SAMPLE_RATE))), dtype=np.float64)

    _add(track, 0.0, _riser() * RISER_GAIN)
    for scene in timing["scenes"][1:]:
        start = float(scene["start_seconds"])
        beat = str(scene.get("beat", "context"))
        if beat in {"reveal", "comparison", "consequence"}:
            _add(track, max(0.0, start - 0.34), _whoosh(0.56) * WHOOSH_GAIN)
            _add(track, start, _thump() * THUMP_GAIN)
        elif beat == "cta":
            _add(track, max(0.0, start - 0.25), _whoosh(0.42) * (WHOOSH_GAIN * 0.75))
        else:
            _add(track, max(0.0, start - 0.22), _whoosh(0.38) * (WHOOSH_GAIN * 0.62))

        if beat == "reveal":
            _add(track, start + 0.08, _reveal_ping() * REVEAL_GAIN)
        if beat == "cta":
            _add(track, start + 0.05, _chime() * CHIME_GAIN)

    previous_tick = -10.0
    for line in captions.get("lines", []):
        start = float(line["start"])
        if start - previous_tick >= 0.22:
            _add(track, start, _tick() * TICK_GAIN)
            previous_tick = start

    peak = float(np.abs(track).max())
    if peak > 0.92:
        track *= 0.92 / peak
    # Micro fade avoids an encoder-edge click without adding duration.
    fade_samples = min(len(track), int(0.025 * SAMPLE_RATE))
    if fade_samples > 1:
        track[-fade_samples:] *= np.linspace(1.0, 0.0, fade_samples)

    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(out_path), track.astype(np.float32), SAMPLE_RATE, subtype="PCM_16")
    return out_path


def _add(track, at_seconds: float, clip) -> None:
    start = max(0, int(round(at_seconds * SAMPLE_RATE)))
    end = min(start + len(clip), len(track))
    if start < len(track) and end > start:
        track[start:end] += clip[: end - start]


def _normalized(signal):
    import numpy as np

    peak = float(np.abs(signal).max())
    return signal / peak if peak > 0 else signal


def _riser(duration: float = 0.68):
    import numpy as np

    count = int(duration * SAMPLE_RATE)
    t = np.arange(count) / SAMPLE_RATE
    rng = np.random.default_rng(4)
    noise = _smooth(rng.standard_normal(count), 70)
    phase = 2 * np.pi * np.cumsum(115 + 310 * (t / duration) ** 2) / SAMPLE_RATE
    sweep = np.sin(phase)
    envelope = (t / duration) ** 2.5
    return _normalized(0.76 * noise + 0.24 * sweep) * envelope


def _whoosh(duration: float = 0.48):
    import numpy as np

    count = int(duration * SAMPLE_RATE)
    t = np.arange(count) / SAMPLE_RATE
    rng = np.random.default_rng(9)
    raw = rng.standard_normal(count)
    dark = _smooth(raw, 105)
    mid = _smooth(raw, 36) - _smooth(raw, 150)
    progress = t / duration
    body = dark + 0.4 * mid * progress**1.4
    envelope = np.where(
        progress < 0.72,
        np.sin(np.pi * progress / 1.44) ** 2,
        np.cos(np.pi * (progress - 0.72) / 0.56) ** 2,
    )
    return _normalized(body) * envelope


def _thump(duration: float = 0.15):
    import numpy as np

    count = int(duration * SAMPLE_RATE)
    t = np.arange(count) / SAMPLE_RATE
    frequency = 128 * np.exp(-t * 18) + 48
    phase = 2 * np.pi * np.cumsum(frequency) / SAMPLE_RATE
    attack = np.minimum(t / 0.004, 1.0)
    return _normalized(np.sin(phase) * np.exp(-t * 25)) * attack


def _tick(duration: float = 0.042):
    import numpy as np

    count = int(duration * SAMPLE_RATE)
    t = np.arange(count) / SAMPLE_RATE
    rng = np.random.default_rng(2)
    tone = np.sin(2 * np.pi * 790 * t) * np.exp(-t * 125)
    knock = _smooth(rng.standard_normal(count), 13) * np.exp(-t * 175)
    return _normalized(0.58 * tone + 0.42 * knock)


def _chime(duration: float = 0.88):
    import numpy as np

    count = int(duration * SAMPLE_RATE)
    t = np.arange(count) / SAMPLE_RATE
    output = np.zeros(count)
    for index, frequency in enumerate((880.0, 1318.5, 1760.0)):
        delay = 0.09 * index
        active = t >= delay
        shifted = t[active] - delay
        output[active] += np.sin(2 * np.pi * frequency * shifted) * np.exp(-shifted * 5.2) / (index + 1)
    return _normalized(output)


def _reveal_ping(duration: float = 0.62):
    import numpy as np

    count = int(duration * SAMPLE_RATE)
    t = np.arange(count) / SAMPLE_RATE
    base = np.sin(2 * np.pi * 523.25 * t) * np.exp(-t * 6.5)
    upper = 0.55 * np.sin(2 * np.pi * 1046.5 * t) * np.exp(-t * 9.0)
    return _normalized(base + upper)


def _smooth(signal, window: int):
    import numpy as np

    window = max(1, int(window))
    kernel = np.ones(window) / window
    return np.convolve(signal, kernel, mode="same")
