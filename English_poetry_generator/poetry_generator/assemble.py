"""Composite voiceover + captions + visuals (+ music) into the final short.

Mode-agnostic by design: this module never checks pipeline.mode — it simply
composites whatever assets (placeholder or real) the earlier steps produced,
using voice_timing.json as the authoritative timeline.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from poetry_generator.script_gen import Script
from poetry_generator.sfx import build_sfx_track
from poetry_generator.visuals import scene_image_filename, scene_video_filename
from poetry_generator.voice import voice_timing_path

FPS = 30
WORDS_PER_LINE = 4
MUSIC_VOLUME = 0.12
MUSIC_EXTENSIONS = {".mp3", ".wav", ".m4a", ".ogg"}
CAPTION_FONT_SIZE = 84
ACTIVE_WORD_SCALE = 1.22  # the highlighted word pops in size, not just color
# Caption baseline sits at 72% of frame height — clear of both the hook zone
# and YouTube/Instagram UI overlays at the bottom.
CAPTION_Y_FRACTION = 0.72
FLASH_DURATION = 0.12
FLASH_OPACITY = 0.06  # poetry cuts are soft breaths, not edit punches
VIGNETTE_STRENGTH = 0.45


def assemble_video(
    script: Script,
    voice_path: Path,
    captions_path: Path,
    visuals_dir: Path,
    config: dict,
    run_id: str,
) -> Path:
    from moviepy import (
        AudioFileClip,
        CompositeAudioClip,
        CompositeVideoClip,
        ImageClip,
        concatenate_videoclips,
    )

    output_dir = config["pipeline"]["output_dir"]
    width, height = config["video"]["resolution"]
    timing = json.loads(voice_timing_path(run_id, output_dir).read_text(encoding="utf-8"))
    captions = json.loads(Path(captions_path).read_text(encoding="utf-8"))
    total_duration = timing["total_duration_seconds"]

    open_clips = []
    try:
        scene_clips = []
        for scene in timing["scenes"]:
            clip = _scene_clip(scene, visuals_dir, (width, height), open_clips)
            if scene["scene_index"] > 0:
                clip = _with_settle_zoom(clip, (width, height))
            scene_clips.append(clip)
            open_clips.append(clip)
        visual_track = concatenate_videoclips(scene_clips, method="compose")
        open_clips.append(visual_track)

        caption_clips = _build_caption_clips(captions, (width, height), ImageClip)
        open_clips.extend(caption_clips)

        flash_clips = _build_flash_clips(timing, (width, height), ImageClip)
        open_clips.extend(flash_clips)
        vignette = _build_vignette((width, height), total_duration, ImageClip)
        open_clips.append(vignette)

        sfx_path = build_sfx_track(
            voice_timing_path(run_id, output_dir),
            Path(captions_path),
            Path(output_dir) / run_id / "sfx.wav",
            WORDS_PER_LINE,
        )
        voice_clip = AudioFileClip(str(voice_path))
        sfx_clip = AudioFileClip(str(sfx_path))
        open_clips.extend([voice_clip, sfx_clip])
        audio = _mix_audio([voice_clip, sfx_clip], config, total_duration,
                           AudioFileClip, CompositeAudioClip, open_clips, run_id)

        final = (
            CompositeVideoClip(
                [visual_track, vignette, *caption_clips, *flash_clips],
                size=(width, height),
            )
            .with_duration(total_duration)
            .with_audio(audio)
        )
        open_clips.append(final)

        final_path = Path(output_dir) / run_id / "final.mp4"
        # temp_audiofile must live inside THIS run's folder: moviepy's default
        # temp name is shared cwd-wide, so two overlapping runs clobber each
        # other's audio — the cause of "sound is not complete" clips.
        final.write_videofile(
            str(final_path), fps=FPS, codec="libx264", audio_codec="aac", logger=None,
            temp_audiofile=str(Path(output_dir) / run_id / "temp_audio.m4a"),
        )
        return final_path
    finally:
        for clip in open_clips:
            clip.close()


def _scene_clip(scene: dict, visuals_dir: Path, frame_size: tuple[int, int], open_clips: list):
    """An animated scene mp4 if the visuals stage produced one, else the
    static image with Ken Burns motion. Pads/trims to the exact scene duration."""
    from moviepy import ImageClip, VideoFileClip, concatenate_videoclips

    index = scene["scene_index"]
    duration = scene["duration_seconds"]
    width, height = frame_size

    video_path = visuals_dir / scene_video_filename(index)
    if video_path.exists():
        clip = VideoFileClip(str(video_path))
        open_clips.append(clip)
        if clip.w != width or clip.h != height:
            clip = clip.resized((width, height))
        if clip.duration >= duration + 0.05:
            return clip.subclipped(0, duration)
        if clip.duration < duration - 0.05:
            # Freeze the last frame to cover encoder rounding shortfalls.
            freeze = ImageClip(clip.get_frame(max(0.0, clip.duration - 0.1)))
            freeze = freeze.with_duration(duration - clip.duration)
            return concatenate_videoclips([clip, freeze])
        return clip.with_duration(duration)

    return _living_photo_clip(
        visuals_dir / scene_image_filename(index), duration, frame_size, index
    )


def _with_settle_zoom(clip, frame_size: tuple[int, int], punch: float = 0.07,
                      settle: float = 0.35):
    """Each cut lands 7% punched-in and eases out — physical editing energy
    that a flash alone doesn't give."""
    from moviepy import CompositeVideoClip

    zoomed = clip.resized(
        lambda t: 1.0 + punch * max(0.0, 1.0 - t / settle) ** 2
    ).with_position("center")
    return CompositeVideoClip([zoomed], size=frame_size).with_duration(clip.duration)


def _living_photo_clip(image_path: Path, duration: float,
                       frame_size: tuple[int, int], index: int):
    """Photos breathe like the animated scenes: slow zoom + directional pan
    plus drifting accent particles over the image — instead of a flat Ken
    Burns that makes photo scenes feel dead next to the animations."""
    import random

    from moviepy import VideoClip

    width, height = frame_size
    img = Image.open(image_path).convert("RGB")
    if img.size != (width, height):
        cover = max(width / img.width, height / img.height)
        img = img.resize((round(img.width * cover), round(img.height * cover)))

    rng = random.Random(index * 31 + 7)
    zoom_in = index % 2 == 0
    pan_total = rng.choice([-60, 0, 60])  # px of horizontal drift over the scene
    particles = [
        {
            "x": rng.uniform(0, width),
            "y": rng.uniform(0, height),
            "r": rng.uniform(3, 7),
            "speed": rng.uniform(25, 70),      # px/s upward
            "alpha": rng.uniform(60, 140),
            "phase": rng.uniform(0, 6.283),
            "color": (0, 229, 255) if rng.random() < 0.6 else (255, 255, 255),
        }
        for _ in range(14)
    ]

    def make_frame(t):
        progress = t / duration
        zoom = 1.04 + 0.06 * (progress if zoom_in else 1 - progress)
        crop_w, crop_h = int(img.width / zoom), int(img.height / zoom)
        cx = img.width / 2 + pan_total * (progress - 0.5)
        left = int(min(max(cx - crop_w / 2, 0), img.width - crop_w))
        top = int((img.height - crop_h) / 2)
        frame = img.crop((left, top, left + crop_w, top + crop_h)).resize(
            (width, height), Image.Resampling.LANCZOS
        )

        overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)
        for p in particles:
            y = (p["y"] - p["speed"] * t) % (height + 40) - 20
            alpha = int(p["alpha"] * (0.55 + 0.45 * np.sin(t * 2.2 + p["phase"])))
            draw.ellipse(
                (p["x"] - p["r"], y - p["r"], p["x"] + p["r"], y + p["r"]),
                fill=(*p["color"], max(alpha, 0)),
            )
        frame = Image.alpha_composite(frame.convert("RGBA"), overlay)
        return np.array(frame.convert("RGB"))

    return VideoClip(make_frame, duration=duration)


def _caption_display_token(word: str) -> str:
    """Standard shorts caption style: ALL CAPS, no trailing periods/commas
    (emphatic ? and ! stay). Hides whisper's casing/punctuation noise."""
    token = word.strip().upper()
    while token and token[-1] in ".,;:":
        token = token[:-1]
    return token or word.strip().upper()


def _group_caption_lines(words: list[dict]) -> list[list[dict]]:
    """Caption lines never straddle a scene or a sentence — a line like
    'text. Like a chef' (end of one thought glued to the next) reads broken."""
    groups, current = [], []
    for word in words:
        if current and (
            word.get("scene_index") != current[-1].get("scene_index")
            or len(current) >= WORDS_PER_LINE
        ):
            groups.append(current)
            current = []
        current.append(word)
        if word["word"].rstrip('"\'').endswith((".", "!", "?")):
            groups.append(current)
            current = []
    if current:
        groups.append(current)
    return groups


def _build_caption_clips(captions: dict, frame_size: tuple[int, int], image_clip_cls) -> list:
    """One RGBA frame per word: the full line with only the active word highlighted."""
    style = captions["style"]
    words = captions["words"]
    fonts = (
        _load_font(CAPTION_FONT_SIZE),
        _load_font(int(CAPTION_FONT_SIZE * ACTIVE_WORD_SCALE)),
    )
    width, height = frame_size

    clips = []
    flat_index = 0
    for line in _group_caption_lines(words):
        for active_i, word in enumerate(line):
            frame = _render_caption_frame(
                [_caption_display_token(w["word"]) for w in line],
                active_i, style, fonts, width,
            )
            # Hold each frame until the next word starts (kills flicker), but
            # never bridge a real pause: during recitation silences the last
            # word must not stay highlighted — that reads as out-of-sync.
            is_last = flat_index + active_i == len(words) - 1
            next_start = word["end"] if is_last else words[flat_index + active_i + 1]["start"]
            end = next_start if (next_start - word["end"]) < 0.35 else word["end"]
            duration = max(end - word["start"], 1 / FPS)
            clip = (
                image_clip_cls(np.array(frame))
                .with_start(word["start"])
                .with_duration(duration)
                .with_position(("center", int(height * CAPTION_Y_FRACTION)))
            )
            clips.append(clip)
        flat_index += len(line)
    return clips


def _render_caption_frame(
    line_words: list[str], active_index: int, style: dict, fonts, frame_width: int
) -> Image.Image:
    """The active word is both recolored AND enlarged. Slot widths are sized
    for the enlarged font so the layout stays stable across a line's frames."""
    base_font, active_font = fonts
    gap = 26
    measurer = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    slots = [measurer.textlength(w, font=active_font) for w in line_words]
    line_height = int(CAPTION_FONT_SIZE * ACTIVE_WORD_SCALE) + 44
    total_width = int(sum(slots) + gap * (len(line_words) - 1))

    image = Image.new("RGBA", (max(total_width, 1), line_height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    x = 0
    for i, (word, slot) in enumerate(zip(line_words, slots)):
        active = i == active_index
        draw.text(
            (x + slot / 2, line_height // 2),
            word,
            font=active_font if active else base_font,
            fill=style["highlight_color"] if active else style["base_color"],
            anchor="mm",
            stroke_width=5 if active else 4,
            stroke_fill=(0, 0, 0, 220),
        )
        x += slot + gap

    if total_width > frame_width - 80:
        ratio = (frame_width - 80) / total_width
        image = image.resize((frame_width - 80, int(line_height * ratio)))
    return image


def _load_font(size: int):
    fonts_dir = Path("assets/fonts")
    bundled = sorted(fonts_dir.glob("*.ttf")) if fonts_dir.exists() else []
    if bundled:
        return ImageFont.truetype(str(bundled[0]), size)
    windows_bold = Path("C:/Windows/Fonts/arialbd.ttf")
    if windows_bold.exists():
        return ImageFont.truetype(str(windows_bold), size)
    return ImageFont.load_default(size)


def _build_flash_clips(timing: dict, frame_size: tuple[int, int], image_clip_cls) -> list:
    """A brief glow flash on every scene cut — editing energy without a
    full transition effect."""
    frame = np.full((frame_size[1], frame_size[0], 3), (190, 240, 255), dtype=np.uint8)
    clips = []
    for scene in timing["scenes"][1:]:
        for delay, opacity in ((0.0, FLASH_OPACITY), (FLASH_DURATION, FLASH_OPACITY / 3)):
            clips.append(
                image_clip_cls(frame)
                .with_opacity(opacity)
                .with_start(max(0.0, scene["start_seconds"] + delay - FLASH_DURATION / 2))
                .with_duration(FLASH_DURATION)
            )
    return clips


def _build_vignette(frame_size: tuple[int, int], duration: float, image_clip_cls):
    """Subtle darkened edges pull the eye to the center — cheap cinema."""
    width, height = frame_size
    yy, xx = np.mgrid[0:height, 0:width]
    cx, cy = width / 2, height / 2
    dist = np.sqrt(((xx - cx) / cx) ** 2 + ((yy - cy) / cy) ** 2)
    alpha = np.clip((dist - 0.75) / 0.65, 0.0, 1.0) * VIGNETTE_STRENGTH
    black = np.zeros((height, width, 3), dtype=np.uint8)
    mask = image_clip_cls(alpha, is_mask=True).with_duration(duration)
    return image_clip_cls(black).with_mask(mask).with_duration(duration)


def _mix_audio(base_clips, config, total_duration, audio_file_clip_cls,
               composite_audio_cls, open_clips, run_id=""):
    music_dir = Path(config["pipeline"]["music_dir"])
    tracks = (
        sorted(p for p in music_dir.iterdir() if p.suffix.lower() in MUSIC_EXTENSIONS)
        if music_dir.exists()
        else []
    )
    mix = list(base_clips)
    if tracks:
        import zlib

        from moviepy.audio.fx import AudioLoop

        # Rotate deterministically per video so a multi-track library doesn't
        # play the same song on every upload.
        music = audio_file_clip_cls(str(tracks[zlib.crc32(run_id.encode()) % len(tracks)]))
        open_clips.append(music)
        mix.append(
            music.with_effects([AudioLoop(duration=total_duration)]).with_volume_scaled(
                MUSIC_VOLUME
            )
        )
    return composite_audio_cls(mix)
