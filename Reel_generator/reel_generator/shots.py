"""Cut a scene into several shots: graphic template beats and real-footage cutaways.

A shot list is `[{"kind": "template", "code": "<scene code>", "dur": s}, {"kind": "broll", "file": "<prepared mp4>",
"tag": "short overlay text", "dur": s}, ...]` whose durations sum to the scene duration. Frames are produced
in one sequential pass and streamed to ffmpeg, so a scene is still one mp4 for the assembler (which adds the
scene-to-scene push transition and camera moves). Each shot also gets a small punch-in on entry: the hard-cut
energy that stops a sequence of animations from feeling like one long animation.
"""
from __future__ import annotations

import numpy as np
from PIL import Image, ImageDraw

from reel_generator import procedural as P
from reel_generator import scene_kit

MIN_SHOT = 1.4
PUNCH = 0.07          # entry zoom of each shot
PUNCH_SECONDS = 0.30


def normalise_durations(weights: list[float], total: float) -> list[float]:
    """Scale shot weights to `total` seconds, never below MIN_SHOT; drops trailing shots that cannot fit."""
    w = [max(float(x), 0.1) for x in weights]
    while len(w) > 1 and total * min(w) / sum(w) < MIN_SHOT:
        w.pop()
    s = sum(w)
    return [total * x / s for x in w]


def _punch(frame: np.ndarray, t: float) -> np.ndarray:
    scale = 1.0 + PUNCH * max(0.0, 1.0 - t / PUNCH_SECONDS) ** 2
    if scale < 1.002:
        return frame
    h, w = frame.shape[:2]
    bw, bh = round(w * scale), round(h * scale)
    big = np.asarray(Image.fromarray(frame).resize((bw, bh), Image.BILINEAR))
    left, top = (bw - w) // 2, (bh - h) // 2
    return big[top:top + h, left:left + w]


def _legibility(frame: np.ndarray) -> np.ndarray:
    """Darken the top and bottom so overlay text and burned-in captions stay readable on any footage."""
    h = frame.shape[0]
    ramp = np.ones((h, 1, 1), np.float32)
    top = int(h * 0.22)
    bot = int(h * 0.42)
    ramp[:top, 0, 0] = 1 - 0.35 * np.linspace(1, 0, top)
    ramp[h - bot:, 0, 0] = 1 - 0.55 * np.linspace(0, 1, bot) ** 1.3
    return np.clip(frame.astype(np.float32) * ramp, 0, 255).astype(np.uint8)


def render_shots(shots: list[dict], duration: float, config: dict, out_path, seed: int = 5):
    from moviepy import VideoFileClip

    palette = P.resolve_palette(config)
    bounds, t0 = [], 0.0
    for sh in shots:
        bounds.append((t0, t0 + sh["dur"]))
        t0 += sh["dur"]
    clips, frame_fns = {}, {}
    kit = scene_kit.Kit(palette, seed)
    for i, sh in enumerate(shots):
        if sh["kind"] == "template":
            frame_fns[i] = scene_kit.make_frame_fn(sh["code"], palette, sh["dur"], seed + i)
        else:
            clips[i] = VideoFileClip(sh["file"])

    def broll_frame(i, sh, local_t):
        clip = clips[i]
        frame = clip.get_frame(min(local_t, max(clip.duration - 0.05, 0)))
        frame = _legibility(frame)
        tag = sh.get("tag")
        if tag:
            kit.begin_on(frame, local_t, local_t / sh["dur"])
            kit.tag(str(tag), kit.CX, 400, size=50, hot=True, p=kit.step(local_t, 0.25, 0.6))
            frame = np.asarray(kit.img)
        return frame

    def frame_fn(t):
        i = next((k for k, (a, b) in enumerate(bounds) if t < b), len(shots) - 1)
        local = t - bounds[i][0]
        sh = shots[i]
        frame = np.asarray(frame_fns[i](local)) if sh["kind"] == "template" else broll_frame(i, sh, local)
        return _punch(frame, local) if i > 0 or sh["kind"] == "broll" else frame

    try:
        return P.write_video(frame_fn, duration, out_path)
    finally:
        for c in clips.values():
            c.close()
