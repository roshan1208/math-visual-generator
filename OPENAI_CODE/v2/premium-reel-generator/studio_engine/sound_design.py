from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import soundfile as sf

from .models import EditPlan
from .utils import atomic_json


SAMPLE_RATE = 48000


def _envelope(length: int, attack: float = 0.02, release: float = 0.18) -> np.ndarray:
    env = np.ones(length, dtype=np.float64)
    a = min(length, int(SAMPLE_RATE * attack))
    r = min(length, int(SAMPLE_RATE * release))
    if a:
        env[:a] = np.linspace(0, 1, a)
    if r:
        env[-r:] = np.linspace(1, 0, r)
    return env


def _whoosh(duration: float, rng: np.random.Generator) -> np.ndarray:
    n = max(1, int(duration * SAMPLE_RATE))
    t = np.arange(n) / SAMPLE_RATE
    noise = rng.normal(0, 1, n)
    # Moving-frequency illusion from modulated noise and a rising sine.
    mod = np.sin(2 * np.pi * (140 + 980 * (t / max(duration, 1e-6)) ** 1.7) * t)
    shape = np.sin(np.pi * np.clip(t / duration, 0, 1)) ** 1.5
    return (0.11 * noise + 0.07 * mod) * shape * _envelope(n, 0.03, 0.06)


def _impact(duration: float, rng: np.random.Generator) -> np.ndarray:
    n = max(1, int(duration * SAMPLE_RATE))
    t = np.arange(n) / SAMPLE_RATE
    sub = np.sin(2 * np.pi * (62 * np.exp(-t * 6) + 32) * t) * np.exp(-t * 8)
    click = rng.normal(0, 1, n) * np.exp(-t * 45)
    return (0.30 * sub + 0.055 * click) * _envelope(n, 0.003, 0.20)


def _riser(duration: float, rng: np.random.Generator) -> np.ndarray:
    n = max(1, int(duration * SAMPLE_RATE))
    t = np.arange(n) / SAMPLE_RATE
    phase = 2 * np.pi * (120 * t + 820 * (t ** 2) / max(2 * duration, 1e-6))
    noise = rng.normal(0, 1, n)
    shape = np.clip(t / max(duration, 1e-6), 0, 1) ** 1.8
    return (0.045 * np.sin(phase) + 0.025 * noise) * shape * _envelope(n, 0.06, 0.03)


def _shimmer(duration: float, rng: np.random.Generator) -> np.ndarray:
    n = max(1, int(duration * SAMPLE_RATE))
    t = np.arange(n) / SAMPLE_RATE
    signal = sum(np.sin(2 * np.pi * f * t + rng.uniform(0, 6.28)) for f in (660, 990, 1320, 1760))
    return 0.024 * signal * np.exp(-t * 3.2) * _envelope(n, 0.008, 0.20)


def _tick(duration: float, rng: np.random.Generator) -> np.ndarray:
    n = max(1, int(duration * SAMPLE_RATE))
    t = np.arange(n) / SAMPLE_RATE
    return 0.08 * (np.sin(2 * np.pi * 1500 * t) + 0.4 * rng.normal(0, 1, n)) * np.exp(-t * 48)


def _glitch(duration: float, rng: np.random.Generator) -> np.ndarray:
    n = max(1, int(duration * SAMPLE_RATE))
    t = np.arange(n) / SAMPLE_RATE
    gate = (np.sin(2 * np.pi * 31 * t) > 0.25).astype(float)
    signal = np.sin(2 * np.pi * (210 + 120 * np.sign(np.sin(2 * np.pi * 7 * t))) * t)
    return 0.06 * signal * gate * _envelope(n, 0.005, 0.05)


def create_sfx_track(plan: EditPlan, target: Path) -> Path:
    total = plan.duration
    n = max(1, int(total * SAMPLE_RATE))
    track = np.zeros(n, dtype=np.float64)
    rng = np.random.default_rng(404040)
    cue_report = []
    factories = {
        "tick": (_tick, 0.11, 0.55),
        "whoosh": (_whoosh, 0.34, 0.70),
        "impact": (_impact, 0.45, 0.76),
        "riser": (_riser, 0.82, 0.58),
        "shimmer": (_shimmer, 0.65, 0.62),
        "sub_drop": (_impact, 0.70, 0.88),
        "glitch": (_glitch, 0.28, 0.52),
    }
    last_cue = -10.0
    for shot in plan.shots:
        cue = shot.sound_cue
        if cue == "none" or cue not in factories:
            continue
        # Prevent the common amateur mistake of stacking an effect on every fast cut.
        if shot.start - last_cue < 0.38 and cue not in {"impact", "sub_drop"}:
            continue
        factory, duration, gain = factories[cue]
        sound = factory(duration, rng) * gain
        start_time = shot.start
        if cue == "riser":
            start_time = max(0.0, shot.start - duration * 0.72)
        start = int(start_time * SAMPLE_RATE)
        end = min(n, start + len(sound))
        if end > start:
            track[start:end] += sound[:end-start]
            cue_report.append({"shot_id": shot.id, "cue": cue, "time": start_time, "gain": gain})
            last_cue = shot.start
    peak = float(np.max(np.abs(track))) if len(track) else 0.0
    if peak > 0.92:
        track *= 0.92 / peak
    stereo = np.column_stack([track, track]).astype(np.float32)
    sf.write(target, stereo, SAMPLE_RATE)
    atomic_json(target.with_suffix(".json"), {"cues": cue_report, "duration": total, "peak": peak})
    return target
