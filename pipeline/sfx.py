"""Procedural sound design, synthesized with numpy — no asset packs.

Because the pipeline knows every scene boundary and every caption word's
timestamp, SFX are placed sample-accurately:
  - a riser into the opening hook,
  - a whoosh + soft pop on every scene change,
  - a gentle tick when each caption line appears (not every word — that
    would machine-gun at 3 words/sec),
  - a chime on the CTA scene.

Everything is synthesized locally, so this runs identically in dry-run and
live mode and each video's SFX track is generated fresh from its timing.
"""
from __future__ import annotations

import json
from pathlib import Path

SAMPLE_RATE = 24000

# Every primitive below is peak-normalized before these gains apply, so the
# mix balance is exactly what these numbers say.
RISER_GAIN = 0.2
WHOOSH_GAIN = 0.26
THUMP_GAIN = 0.3
TICK_GAIN = 0.09
CHIME_GAIN = 0.3


def build_sfx_track(
    timing_path: Path, captions_path: Path, out_path: Path, words_per_line: int
) -> Path:
    import numpy as np

    timing = json.loads(Path(timing_path).read_text(encoding="utf-8"))
    captions = json.loads(Path(captions_path).read_text(encoding="utf-8"))

    total = float(timing["total_duration_seconds"])
    track = np.zeros(int((total + 0.5) * SAMPLE_RATE), dtype=np.float64)

    _add(track, 0.0, _riser() * RISER_GAIN)

    scenes = timing["scenes"]
    for scene in scenes[1:]:
        start = scene["start_seconds"]
        _add(track, max(0.0, start - 0.3), _whoosh() * WHOOSH_GAIN)
        _add(track, start, _thump() * THUMP_GAIN)

    if len(scenes) > 1:
        _add(track, scenes[-1]["start_seconds"], _chime() * CHIME_GAIN)

    words = captions["words"]
    for line_start in range(0, len(words), words_per_line):
        _add(track, words[line_start]["start"], _tick() * TICK_GAIN)

    peak = np.abs(track).max()
    if peak > 0.9:
        track *= 0.9 / peak

    import soundfile as sf

    out_path = Path(out_path)
    sf.write(str(out_path), track.astype(np.float32), SAMPLE_RATE)
    return out_path


def _add(track, at_seconds: float, clip) -> None:
    start = int(at_seconds * SAMPLE_RATE)
    end = min(start + len(clip), len(track))
    if start < len(track):
        track[start:end] += clip[: end - start]


def _normalized(signal):
    import numpy as np

    peak = np.abs(signal).max()
    return signal / peak if peak > 0 else signal


def _riser(duration: float = 0.7):
    """Dark noise swell with a rising tone buried underneath."""
    import numpy as np

    n = int(duration * SAMPLE_RATE)
    t = np.arange(n) / SAMPLE_RATE
    rng = np.random.default_rng(4)
    noise = _smooth(rng.standard_normal(n), 70)
    sweep = np.sin(2 * np.pi * (120 + 280 * (t / duration) ** 2) * t)
    envelope = (t / duration) ** 2.4
    return _normalized(0.75 * noise + 0.25 * sweep) * envelope


def _whoosh(duration: float = 0.5):
    """Cinematic air swoosh: heavily lowpassed noise that swells slowly,
    brightens slightly toward the peak, and releases fast."""
    import numpy as np

    n = int(duration * SAMPLE_RATE)
    t = np.arange(n) / SAMPLE_RATE
    rng = np.random.default_rng(9)
    raw = rng.standard_normal(n)
    dark = _smooth(raw, 110)
    mid = _smooth(raw, 40) - _smooth(raw, 160)
    brightness = (t / duration) ** 1.5
    body = dark + 0.4 * mid * brightness
    progress = t / duration
    envelope = np.where(
        progress < 0.7,
        np.sin(np.pi * progress / 1.4) ** 2,      # slow swell
        np.cos(np.pi * (progress - 0.7) / 0.6) ** 2,  # fast release
    )
    return _normalized(body) * envelope


def _thump(duration: float = 0.14):
    """A soft, low landing — felt more than heard."""
    import numpy as np

    n = int(duration * SAMPLE_RATE)
    t = np.arange(n) / SAMPLE_RATE
    freq = 120 * np.exp(-t * 18) + 52
    phase = 2 * np.pi * np.cumsum(freq) / SAMPLE_RATE
    body = np.sin(phase) * np.exp(-t * 26)
    attack = np.minimum(t / 0.004, 1.0)  # de-click
    return _normalized(body) * attack


def _tick(duration: float = 0.045):
    """Muted woody tap, not a beep."""
    import numpy as np

    n = int(duration * SAMPLE_RATE)
    t = np.arange(n) / SAMPLE_RATE
    rng = np.random.default_rng(2)
    tone = np.sin(2 * np.pi * 820 * t) * np.exp(-t * 130)
    knock = _smooth(rng.standard_normal(n), 14) * np.exp(-t * 180)
    return _normalized(0.6 * tone + 0.4 * knock)


def _chime(duration: float = 0.9):
    """Three staggered harmonics — small victory bell for the CTA."""
    import numpy as np

    n = int(duration * SAMPLE_RATE)
    t = np.arange(n) / SAMPLE_RATE
    out = np.zeros(n)
    for i, freq in enumerate((880.0, 1318.5, 1760.0)):
        delay = 0.09 * i
        active = t >= delay
        shifted = t[active] - delay
        out[active] += np.sin(2 * np.pi * freq * shifted) * np.exp(-shifted * 5) / (i + 1)
    return _normalized(out)


def _smooth(signal, window: int):
    """Cheap moving-average lowpass."""
    import numpy as np

    kernel = np.ones(window) / window
    return np.convolve(signal, kernel, mode="same")
