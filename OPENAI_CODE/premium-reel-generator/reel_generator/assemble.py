"""Composite scene visuals and captions, then create a mastered vertical MP4.

The authoritative voice timeline controls every duration.  A single-pass frame
compositor is deliberately used instead of stacking one MoviePy clip per word:
at any instant it evaluates one scene, at most one transition accent, and one
small pre-rendered caption overlay.  This keeps 1080x1920 renders practical as
caption density grows.
"""
from __future__ import annotations

from bisect import bisect_right
from dataclasses import dataclass
import json
import math
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw

from reel_generator.audio_master import build_mastered_video
from reel_generator.captions import load_font
from reel_generator.script_gen import Script
from reel_generator.sfx import build_sfx_track
from reel_generator.visuals import scene_image_filename, scene_video_filename
from reel_generator.voice import voice_timing_path

VIGNETTE_STRENGTH = 0.38


@dataclass(frozen=True)
class CaptionCue:
    start: float
    end: float
    rgba: np.ndarray
    x: int
    y: int


@dataclass(frozen=True)
class SceneTrack:
    start: float
    end: float
    duration: float
    beat: str
    clip: Any


def assemble_video(
    script: Script,
    voice_path: Path,
    captions_path: Path,
    visuals_dir: Path,
    config: dict,
    run_id: str,
) -> Path:
    """Render a visual-only intermediate and mux a mastered final MP4."""
    from moviepy import VideoClip

    run_dir = Path(config["pipeline"]["output_dir"]) / run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    timing_file = voice_timing_path(run_id, config["pipeline"]["output_dir"])
    timing = json.loads(timing_file.read_text(encoding="utf-8"))
    captions = json.loads(Path(captions_path).read_text(encoding="utf-8"))
    total_duration = float(timing["total_duration_seconds"])
    width, height = map(int, config["video"]["resolution"])
    frame_size = (width, height)
    fps = int(config["video"].get("fps", 30))

    open_clips: list[Any] = []
    scene_tracks: list[SceneTrack] = []
    for item in timing["scenes"]:
        index = int(item["scene_index"])
        beat = str(item.get("beat") or script.scenes[index].beat)
        clip = _scene_clip(item, visuals_dir, frame_size, open_clips, beat=beat)
        open_clips.append(clip)
        scene_tracks.append(
            SceneTrack(
                start=float(item["start_seconds"]),
                end=float(item["end_seconds"]),
                duration=float(item["duration_seconds"]),
                beat=beat,
                clip=clip,
            )
        )

    if not scene_tracks:
        raise RuntimeError("cannot assemble a video with no scenes")

    scene_starts = [track.start for track in scene_tracks]
    caption_cues = _build_caption_schedule(captions, frame_size, config)
    caption_starts = [cue.start for cue in caption_cues]
    transitions = _transition_schedule(timing, fps)
    vignette_alpha = _build_vignette_alpha(frame_size)

    def make_frame(t: float) -> np.ndarray:
        scene_index = min(
            len(scene_tracks) - 1,
            max(0, bisect_right(scene_starts, float(t)) - 1),
        )
        track = scene_tracks[scene_index]
        # Some decoders reject an exact request at clip.duration.
        local_t = min(
            max(0.0, float(t) - track.start),
            max(0.0, track.duration - 1.0 / max(fps, 1)),
        )
        frame = _normalise_frame(track.clip.get_frame(local_t), frame_size)
        _apply_vignette(frame, vignette_alpha)

        transition = _transition_overlay_at(float(t), transitions, frame_size, config, fps)
        if transition is not None:
            _alpha_blend(frame, transition, 0, 0)

        cue = _caption_cue_at(float(t), caption_cues, caption_starts)
        if cue is not None:
            _alpha_blend(frame, cue.rgba, cue.x, cue.y)
        return frame

    visual_path = run_dir / "visual_master.mp4"
    composite = VideoClip(make_frame, duration=total_duration)
    open_clips.append(composite)
    try:
        composite.write_videofile(
            str(visual_path),
            fps=fps,
            codec="libx264",
            audio=False,
            bitrate=str(config["video"].get("bitrate", "8M")),
            preset=str(config["video"].get("preset", "medium")),
            ffmpeg_params=[
                "-pix_fmt",
                "yuv420p",
                "-movflags",
                "+faststart",
                "-g",
                str(max(fps, fps * 2)),
            ],
            logger=None,
        )
    finally:
        for clip in reversed(open_clips):
            try:
                clip.close()
            except Exception:
                pass

    sfx_path = build_sfx_track(timing_file, Path(captions_path), run_dir / "sfx.wav")
    final_path = run_dir / "final.mp4"
    build_mastered_video(
        visual_path,
        Path(voice_path),
        sfx_path,
        final_path,
        config=config,
        run_id=run_id,
        total_duration=total_duration,
    )
    return final_path


def _scene_clip(
    scene: dict,
    visuals_dir: Path,
    frame_size: tuple[int, int],
    open_clips: list[Any],
    *,
    beat: str,
):
    """Return one exact-duration scene from a video or branded still."""
    from moviepy import ImageClip, VideoFileClip, concatenate_videoclips

    index = int(scene["scene_index"])
    duration = float(scene["duration_seconds"])
    width, height = frame_size
    video_path = Path(visuals_dir) / scene_video_filename(index)
    if video_path.is_file():
        source = VideoFileClip(str(video_path), audio=False)
        open_clips.append(source)
        clip = source
        if clip.w != width or clip.h != height:
            clip = clip.resized((width, height))
        if clip.duration > duration + 0.015:
            return clip.subclipped(0, duration)
        if clip.duration < duration - 0.015:
            last_time = max(0.0, min(clip.duration - 1 / 30, clip.duration - 0.001))
            freeze = ImageClip(clip.get_frame(last_time), duration=duration - clip.duration)
            open_clips.append(freeze)
            return concatenate_videoclips([clip, freeze], method="compose").with_duration(duration)
        return clip.with_duration(duration)

    image_path = Path(visuals_dir) / scene_image_filename(index)
    if not image_path.is_file():
        raise FileNotFoundError(f"scene {index} has no video or image visual")
    return _living_photo_clip(image_path, duration, frame_size, index, beat)


def _living_photo_clip(
    image_path: Path,
    duration: float,
    frame_size: tuple[int, int],
    index: int,
    beat: str,
):
    """Create deterministic motion and beat-specific energy for a static image."""
    import random

    from moviepy import VideoClip

    width, height = frame_size
    source = Image.open(image_path).convert("RGB")
    cover = max(width / source.width, height / source.height)
    source = source.resize(
        (math.ceil(source.width * cover), math.ceil(source.height * cover)),
        Image.Resampling.LANCZOS,
    )

    rng = random.Random(index * 71 + 13)
    pan_x = rng.uniform(-0.035, 0.035) * source.width
    pan_y = rng.uniform(-0.020, 0.020) * source.height
    reverse = bool(index % 2)
    particles = [
        {
            "x": rng.uniform(0, width),
            "y": rng.uniform(0, height),
            "r": rng.uniform(max(0.8, width / 600), max(2.0, width / 190)),
            "speed": rng.uniform(height * 0.010, height * 0.030),
            "phase": rng.uniform(0, math.tau),
            "alpha": rng.uniform(25, 80),
        }
        for _ in range(10)
    ]

    def make_frame(t: float) -> np.ndarray:
        progress = min(1.0, max(0.0, t / max(duration, 0.001)))
        eased = 0.5 - 0.5 * math.cos(progress * math.pi)
        if reverse:
            eased = 1.0 - eased
        zoom = 1.035 + 0.055 * eased + _beat_zoom(beat, t, duration)
        crop_w = min(source.width, max(width, int(source.width / zoom)))
        crop_h = min(source.height, max(height, int(source.height / zoom)))
        center_x = source.width / 2 + pan_x * (progress - 0.5)
        center_y = source.height / 2 + pan_y * (progress - 0.5)
        left = int(min(max(center_x - crop_w / 2, 0), source.width - crop_w))
        top = int(min(max(center_y - crop_h / 2, 0), source.height - crop_h))
        frame = source.crop((left, top, left + crop_w, top + crop_h)).resize(
            (width, height), Image.Resampling.LANCZOS
        )

        overlay = Image.new("RGBA", frame_size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)
        for particle in particles:
            y = (particle["y"] - particle["speed"] * t) % (height + 30) - 15
            alpha = int(
                particle["alpha"]
                * (0.55 + 0.45 * math.sin(t * 1.7 + particle["phase"]))
            )
            draw.ellipse(
                (
                    particle["x"] - particle["r"],
                    y - particle["r"],
                    particle["x"] + particle["r"],
                    y + particle["r"],
                ),
                fill=(255, 255, 255, max(0, alpha)),
            )
        return np.asarray(Image.alpha_composite(frame.convert("RGBA"), overlay).convert("RGB"))

    return VideoClip(make_frame, duration=duration)


def _beat_zoom(beat: str, t: float, duration: float) -> float:
    """Fold restrained narrative energy into a still's existing Ken Burns move."""
    if beat in {"hook", "reveal"}:
        punch = 0.075 if beat == "reveal" else 0.060
        settle = min(duration, 0.46 if beat == "reveal" else 0.38)
        return punch * max(0.0, 1.0 - t / max(settle, 0.05)) ** 2
    if beat == "consequence":
        return 0.035 * max(0.0, 1.0 - t / min(duration, 0.32)) ** 2
    if beat == "cta":
        return 0.030 * min(1.0, t / max(min(duration, 0.8), 0.05))
    return 0.0


def _build_caption_schedule(
    captions: dict,
    frame_size: tuple[int, int],
    config: dict,
) -> list[CaptionCue]:
    words = {int(word["index"]): word for word in captions.get("words", [])}
    cues: list[CaptionCue] = []
    for line in captions.get("lines", []):
        indices = [int(value) for value in line.get("word_indices", []) if int(value) in words]
        if not indices:
            continue
        tokens = [_caption_token(str(words[index]["word"])) for index in indices]
        for position, word_index in enumerate(indices):
            word = words[word_index]
            start = float(word["start"])
            if position + 1 < len(indices):
                end = float(words[indices[position + 1]]["start"])
            else:
                end = max(float(word["end"]), float(line.get("end", word["end"])))
            rgba, x, y = _render_caption_overlay(tokens, position, line, config, frame_size)
            cues.append(
                CaptionCue(
                    start=start,
                    end=max(start + 0.025, end),
                    rgba=rgba,
                    x=x,
                    y=y,
                )
            )
    return sorted(cues, key=lambda cue: (cue.start, cue.end))


def _caption_cue_at(
    t: float,
    cues: list[CaptionCue],
    starts: list[float],
) -> CaptionCue | None:
    if not cues:
        return None
    index = bisect_right(starts, t + 1e-9) - 1
    if index < 0:
        return None
    cue = cues[index]
    return cue if t < cue.end - 1e-9 else None


def _render_caption_overlay(
    tokens: list[str],
    active_index: int,
    line: dict,
    config: dict,
    frame_size: tuple[int, int],
) -> tuple[np.ndarray, int, int]:
    """Render only the caption box, avoiding a full-frame image per word."""
    width, height = frame_size
    base_size = int(line.get("font_size", config["captions"].get("font_size", 84)))
    active_size = int(
        line.get(
            "active_font_size",
            round(base_size * float(config["captions"].get("active_word_scale", 1.18))),
        )
    )
    base_font = load_font(config, base_size)
    active_font = load_font(config, active_size)
    measure = ImageDraw.Draw(Image.new("L", (4, 4)))

    gap = max(4, int(base_size * 0.24))
    base_widths = [float(measure.textlength(token, font=base_font)) for token in tokens]
    active_widths = [float(measure.textlength(token, font=active_font)) for token in tokens]
    slots = [max(base, active) for base, active in zip(base_widths, active_widths)]
    text_width = int(math.ceil(sum(slots) + gap * max(0, len(tokens) - 1)))
    max_text_height = max(base_size, active_size)
    padding_x = max(6, int(base_size * 0.30))
    padding_y = max(4, int(base_size * 0.19))
    box_width = max(1, text_width + 2 * padding_x)
    box_height = max(1, max_text_height + 2 * padding_y)

    frame = Image.new("RGBA", (box_width, box_height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(frame)
    radius = max(5, int(base_size * 0.28))
    draw.rounded_rectangle(
        (0, 0, box_width - 1, box_height - 1),
        radius=radius,
        fill=(4, 7, 18, 112),
    )

    base_color = _parse_hex(config["captions"].get("base_color", "#FFFFFF"))
    active_color = _parse_hex(config["captions"].get("highlight_color", "#00E5FF"))
    stroke_width = max(1, round(base_size * 0.055))
    cursor = float(padding_x)
    for index, token in enumerate(tokens):
        font = active_font if index == active_index else base_font
        color = active_color if index == active_index else base_color
        token_width = float(draw.textlength(token, font=font))
        text_x = cursor + (slots[index] - token_width) / 2
        bbox = draw.textbbox((0, 0), token, font=font, stroke_width=stroke_width)
        token_height = bbox[3] - bbox[1]
        text_y = padding_y + (max_text_height - token_height) / 2 - bbox[1]
        if index == active_index:
            glow = max(1, round(base_size * 0.07))
            draw.text(
                (text_x, text_y),
                token,
                font=font,
                fill=(*active_color, 90),
                stroke_width=stroke_width + glow,
                stroke_fill=(*active_color, 32),
            )
        draw.text(
            (text_x, text_y),
            token,
            font=font,
            fill=(*color, 255),
            stroke_width=stroke_width,
            stroke_fill=(0, 0, 0, 220),
        )
        cursor += slots[index] + gap

    center_x = width // 2
    baseline_y = int(height * float(config["captions"].get("y_fraction", 0.72)))
    x = int(round(center_x - box_width / 2))
    y = int(round(baseline_y - box_height / 2))
    return np.asarray(frame), x, y


def _transition_schedule(timing: dict, fps: int) -> list[dict[str, Any]]:
    transitions: list[dict[str, Any]] = []
    for scene in timing.get("scenes", [])[1:]:
        beat = str(scene.get("beat", "context"))
        frame_count = 4 if beat in {"reveal", "comparison", "consequence"} else 3
        start = float(scene["start_seconds"])
        transitions.append(
            {
                "start": start,
                "end": start + frame_count / max(fps, 1),
                "beat": beat,
                "frame_count": frame_count,
            }
        )
    return transitions


def _transition_overlay_at(
    t: float,
    transitions: list[dict[str, Any]],
    frame_size: tuple[int, int],
    config: dict,
    fps: int,
) -> np.ndarray | None:
    active = next(
        (
            transition
            for transition in transitions
            if transition["start"] <= t < transition["end"]
        ),
        None,
    )
    if active is None:
        return None

    width, height = frame_size
    primary = _parse_hex(config["visual_style"]["palette"].get("primary", "#00E5FF"))
    secondary = _parse_hex(config["visual_style"]["palette"].get("secondary", "#7B2FFF"))
    intensity = max(0.0, min(1.0, float(config["visuals"].get("transition_intensity", 0.7))))
    frame_index = min(
        int(active["frame_count"]) - 1,
        max(0, int((t - float(active["start"])) * max(fps, 1))),
    )
    progress = frame_index / max(int(active["frame_count"]) - 1, 1)
    opacity = int(255 * intensity * (1.0 - progress) ** 2)
    beat = str(active["beat"])
    color = secondary if beat in {"comparison", "consequence"} else primary
    image = Image.new("RGBA", frame_size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)

    if beat in {"comparison", "mechanism"}:
        edge = int(width * min(1.0, 0.20 + progress * 0.80))
        draw.rectangle((0, 0, edge, height), fill=(*color, int(opacity * 0.54)))
    elif beat == "reveal":
        radius = int(math.hypot(width, height) * (0.16 + progress * 0.52))
        center = (width // 2, int(height * 0.44))
        ring_width = max(2, int(width * 0.018))
        draw.ellipse(
            (center[0] - radius, center[1] - radius, center[0] + radius, center[1] + radius),
            outline=(*color, opacity),
            width=ring_width,
        )
        draw.rectangle((0, 0, width, height), fill=(*color, int(opacity * 0.12)))
    elif beat == "consequence":
        band_height = max(4, int(height * 0.018))
        offset = int(height * (0.25 + progress * 0.5))
        draw.rectangle((0, offset, width, offset + band_height), fill=(*color, opacity))
    else:
        draw.rectangle((0, 0, width, height), fill=(*color, int(opacity * 0.18)))
    return np.asarray(image)


def _build_vignette_alpha(frame_size: tuple[int, int]) -> np.ndarray:
    width, height = frame_size
    y, x = np.ogrid[-1:1:height * 1j, -1:1:width * 1j]
    radius = np.sqrt((x / 1.08) ** 2 + (y / 1.02) ** 2)
    alpha = np.clip((radius - 0.36) / 0.74, 0.0, 1.0) ** 1.7
    return (alpha * VIGNETTE_STRENGTH).astype(np.float32)


def _apply_vignette(frame: np.ndarray, alpha: np.ndarray) -> None:
    result = frame.astype(np.float32)
    result *= 1.0 - alpha[..., None]
    frame[:] = np.clip(result, 0, 255).astype(np.uint8)


def _normalise_frame(frame: Any, frame_size: tuple[int, int]) -> np.ndarray:
    width, height = frame_size
    array = np.asarray(frame)
    if array.ndim == 2:
        array = np.repeat(array[..., None], 3, axis=2)
    if array.shape[2] > 3:
        array = array[..., :3]
    if array.dtype != np.uint8:
        maximum = float(np.nanmax(array)) if array.size else 0.0
        scale = 255.0 if maximum <= 1.0 else 1.0
        array = np.clip(np.nan_to_num(array) * scale, 0, 255).astype(np.uint8)
    if array.shape[1] != width or array.shape[0] != height:
        array = np.asarray(
            Image.fromarray(array).resize((width, height), Image.Resampling.LANCZOS)
        )
    return array.copy()


def _alpha_blend(base: np.ndarray, overlay: np.ndarray, x: int, y: int) -> None:
    """Alpha-blend an RGBA overlay into an RGB base, clipping at the edges."""
    if overlay.ndim != 3 or overlay.shape[2] < 4:
        return
    base_h, base_w = base.shape[:2]
    over_h, over_w = overlay.shape[:2]
    dst_x0 = max(0, x)
    dst_y0 = max(0, y)
    dst_x1 = min(base_w, x + over_w)
    dst_y1 = min(base_h, y + over_h)
    if dst_x0 >= dst_x1 or dst_y0 >= dst_y1:
        return
    src_x0 = dst_x0 - x
    src_y0 = dst_y0 - y
    src_x1 = src_x0 + (dst_x1 - dst_x0)
    src_y1 = src_y0 + (dst_y1 - dst_y0)
    source = overlay[src_y0:src_y1, src_x0:src_x1]
    alpha = source[..., 3:4].astype(np.float32) / 255.0
    destination = base[dst_y0:dst_y1, dst_x0:dst_x1].astype(np.float32)
    blended = source[..., :3].astype(np.float32) * alpha + destination * (1.0 - alpha)
    base[dst_y0:dst_y1, dst_x0:dst_x1] = np.clip(blended, 0, 255).astype(np.uint8)


def _caption_token(value: str) -> str:
    token = value.strip().upper()
    while token and token[-1] in ".,;:":
        token = token[:-1]
    return token or value.strip().upper()


def _parse_hex(value: str) -> tuple[int, int, int]:
    clean = str(value).lstrip("#")
    if len(clean) != 6:
        return (255, 255, 255)
    try:
        return tuple(int(clean[index : index + 2], 16) for index in (0, 2, 4))  # type: ignore[return-value]
    except ValueError:
        return (255, 255, 255)
