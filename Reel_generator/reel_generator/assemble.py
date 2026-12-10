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

from reel_generator.script_gen import Script
from reel_generator.sfx import build_sfx_track
from reel_generator.visuals import scene_image_filename, scene_video_filename
from reel_generator.voice import voice_timing_path

FPS = 30
WORDS_PER_LINE = 4
MUSIC_EXTENSIONS = {".mp3", ".wav", ".m4a", ".ogg"}
CAPTION_FONT_SIZE = 84
ACTIVE_WORD_SCALE = 1.22  # the highlighted word pops in size, not just color
# Caption baseline sits at 72% of frame height — clear of both the hook zone
# and YouTube/Instagram UI overlays at the bottom.
CAPTION_Y_FRACTION = 0.72
CAPTION_SIDE_MARGIN = 200  # total px kept clear of the left+right edges (phone UI rounds corners)
FLASH_DURATION = 0.1
FLASH_OPACITY = 0.16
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
        scene_clips, prev_last = [], None
        for scene in timing["scenes"]:
            clip = _scene_clip(scene, visuals_dir, (width, height), open_clips)
            raw_last = clip.get_frame(max(0.0, clip.duration - 0.05))
            clip = _with_camera(clip, (width, height), prev_last, scene["scene_index"])
            prev_last = raw_last
            scene_clips.append(clip)
            open_clips.append(clip)
        visual_track = concatenate_videoclips(scene_clips, method="compose")
        open_clips.append(visual_track)

        caption_clips = _build_caption_clips(captions, (width, height), ImageClip)
        open_clips.extend(caption_clips)

        flash_clips = _build_flash_clips(timing, (width, height), ImageClip)
        open_clips.extend(flash_clips)

        sfx_path = build_sfx_track(
            voice_timing_path(run_id, output_dir),
            Path(captions_path),
            Path(output_dir) / run_id / "sfx.wav",
            WORDS_PER_LINE,
        )
        audio = _mix_audio(voice_path, sfx_path, config, total_duration, AudioFileClip,
                           open_clips, Path(output_dir) / run_id / "mix.wav", run_id)

        final = (
            CompositeVideoClip(
                [visual_track, *caption_clips, *flash_clips],
                size=(width, height),
            )
            .with_duration(total_duration)
            .with_audio(audio)
        )
        from reel_generator.finish import make_finisher

        finish_cfg = config.get("finish", {})
        enabled = finish_cfg.get("enabled", True)
        final = final.transform(make_finisher(
            (width, height), FPS,
            finish_cfg.get("grade", "cinematic") if enabled else "clean",
            finish_cfg.get("grain", 0.035) if enabled else 0.0,
            VIGNETTE_STRENGTH))
        open_clips.append(final)

        final_path = Path(output_dir) / run_id / "final.mp4"
        final.write_videofile(
            str(final_path), fps=FPS, codec="libx264", audio_codec="aac", logger=None,
            audio_bitrate="192k", preset="medium",
            # Film grain is incompressible noise; without a cap libx264 spends
            # ~20 Mbps on it (170 MB per short). CRF + maxrate keeps it ~8-10 Mbps.
            ffmpeg_params=["-crf", "21", "-maxrate", "9M", "-bufsize", "18M",
                           "-pix_fmt", "yuv420p", "-movflags", "+faststart"],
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


TRANSITION_SECONDS = 0.32
PUSH_PER_SCENE = 0.045    # slow camera push-in across each scene


def _with_camera(clip, frame_size: tuple[int, int], prev_last, index: int,
                 punch: float = 0.06, settle: float = 0.35):
    """Camera work on a finished scene clip, done as one direct pass per frame:
    a slow push-in over the whole scene (alternating direction for rhythm), a punch-in that settles after
    each cut, and a push transition: the previous scene's last frame slides away while this one slides
    in and dissolves. Timing is untouched, so narration sync is preserved."""
    width, height = frame_size
    dur = max(clip.duration, 0.1)
    direction = 1 if index % 2 == 0 else -1
    shift = int(height * 0.16)

    def cam(get_frame, t):
        frame = get_frame(t)
        u = t / dur
        scale = 1.0 + PUSH_PER_SCENE * (u if direction > 0 else 1 - u)
        if index > 0:
            scale += punch * max(0.0, 1.0 - t / settle) ** 2
        if scale > 1.0005:
            big_w, big_h = round(width * scale), round(height * scale)
            big = np.asarray(Image.fromarray(frame).resize((big_w, big_h), Image.BILINEAR))
            left, top = (big_w - width) // 2, (big_h - height) // 2
            frame = big[top:top + height, left:left + width]
        if prev_last is not None and t < TRANSITION_SECONDS:
            e = t / TRANSITION_SECONDS
            e = e * e * (3 - 2 * e)
            new = np.roll(frame, int((1 - e) * shift), axis=0)         # new scene rises into place
            old = np.roll(prev_last, -int(e * shift), axis=0)          # old scene lifts away
            frame = (old.astype(np.float32) * (1 - e) + new.astype(np.float32) * e).astype(np.uint8)
        return frame

    return clip.transform(cam)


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
    token = word.strip().upper().lstrip("-–—\"'")
    while token and token[-1] in ".,;:-–—":
        token = token[:-1]
    return token or word.strip().upper()


def _group_caption_lines(words: list[dict], max_width: float | None = None, measure=None) -> list[list[dict]]:
    """Caption lines never straddle a scene or a sentence — a line like
    'text. Like a chef' (end of one thought glued to the next) reads broken."""
    groups, current = [], []
    for word in words:
        if current and (
            word.get("scene_index") != current[-1].get("scene_index")
            or len(current) >= WORDS_PER_LINE
            or (max_width and measure and
                measure([*current, word]) > max_width)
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
    """One RGBA frame per word: the full line with only the active word highlighted.
    Lines are split by measured pixel width so the type size never shrinks per line, and
    each active word pops in (overshoot then settle)."""
    style = captions["style"]
    words = captions["words"]
    fonts = (
        _load_font(CAPTION_FONT_SIZE),
        _load_font(int(CAPTION_FONT_SIZE * ACTIVE_WORD_SCALE)),
        _load_font(int(CAPTION_FONT_SIZE * ACTIVE_WORD_SCALE * 1.16)),
    )
    width, height = frame_size
    meas = ImageDraw.Draw(Image.new("RGBA", (1, 1)))

    def line_width(ws):
        return sum(meas.textlength(_caption_display_token(w["word"]), font=fonts[2]) for w in ws) + 26 * (len(ws) - 1)

    clips = []
    flat_index = 0
    pop = 0.09
    for line in _group_caption_lines(words, width - CAPTION_SIDE_MARGIN, line_width):
        tokens = [_caption_display_token(w["word"]) for w in line]
        for active_i, word in enumerate(line):
            is_last = flat_index + active_i == len(words) - 1
            end = word["end"] if is_last else words[flat_index + active_i + 1]["start"]
            duration = max(end - word["start"], 1 / FPS)
            steps = [(0.0, min(pop, duration * 0.5), True), (min(pop, duration * 0.5), duration, False)]
            for t0, t1, popped in steps:
                if t1 - t0 <= 0:
                    continue
                frame = _render_caption_frame(tokens, active_i, style, fonts, width, popped)
                clips.append(
                    image_clip_cls(np.array(frame))
                    .with_start(word["start"] + t0)
                    .with_duration(t1 - t0)
                    .with_position(("center", int(height * CAPTION_Y_FRACTION)))
                )
        flat_index += len(line)
    return clips


def _render_caption_frame(
    line_words: list[str], active_index: int, style: dict, fonts, frame_width: int, popped: bool = False
) -> Image.Image:
    """Active word is recoloured and enlarged (slightly more during its pop-in). Slot widths use the
    settled active font so the layout stays stable across a line's frames."""
    base_font, active_font, pop_font = fonts
    gap = 26
    measurer = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    slots = [measurer.textlength(w, font=pop_font) for w in line_words]
    line_height = int(CAPTION_FONT_SIZE * ACTIVE_WORD_SCALE * 1.16) + 52
    total_width = int(sum(slots) + gap * (len(line_words) - 1))

    image = Image.new("RGBA", (max(total_width + 40, 1), line_height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    x = 20
    for i, (word, slot) in enumerate(zip(line_words, slots)):
        active = i == active_index
        font = (pop_font if popped else active_font) if active else base_font
        cx, cy = x + slot / 2, line_height // 2
        draw.text((cx + 4, cy + 6), word, font=font, fill=(0, 0, 0, 120), anchor="mm",
                  stroke_width=6, stroke_fill=(0, 0, 0, 120))          # soft drop shadow
        draw.text((cx, cy), word, font=font,
                  fill=style["highlight_color"] if active else style["base_color"], anchor="mm",
                  stroke_width=5 if active else 4, stroke_fill=(8, 10, 20, 235))
        x += slot + gap

    if image.width > frame_width - CAPTION_SIDE_MARGIN:      # safety net only (single very long word)
        ratio = (frame_width - CAPTION_SIDE_MARGIN) / image.width
        image = image.resize((frame_width - CAPTION_SIDE_MARGIN, int(line_height * ratio)))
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


def _mix_audio(voice_path, sfx_path, config, total_duration, audio_file_clip_cls,
               open_clips, out_path, run_id=""):
    import zlib

    from reel_generator.audio_mix import mix_master

    music_dir = Path(config["pipeline"]["music_dir"])
    tracks = (
        sorted(p for p in music_dir.iterdir() if p.suffix.lower() in MUSIC_EXTENSIONS)
        if music_dir.exists()
        else []
    )
    # Rotate deterministically per video so a multi-track library doesn't
    # play the same song on every upload.
    music = tracks[zlib.crc32(run_id.encode()) % len(tracks)] if tracks else None
    mixed = mix_master(Path(voice_path), Path(sfx_path), music, total_duration, out_path)
    clip = audio_file_clip_cls(str(mixed))
    open_clips.append(clip)
    return clip
