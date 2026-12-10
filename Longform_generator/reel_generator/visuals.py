"""Per-scene visuals: Manim animations first, images as fallback.

Scenes with an `animation` field are rendered locally via the template kit in
pipeline/animations.py (free, offline, deterministic — identical in dry-run
and live). Scenes without one (or whose render fails) fall back to a static
image: a Pillow placeholder in dry-run, a fal-generated image in live mode.

Both modes write scene_prompts.json — the audit/hand-off artifact recording,
per scene, the animation template + params used or the image prompt that
was/would be sent to the image model.

Animations render at each scene's REAL duration from voice_timing.json (the
measured narration length), not the script's nominal estimate.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

from reel_generator.script_gen import Script
from reel_generator.voice import voice_timing_path

# Placeholder palette for dry-run fallback frames.
PLACEHOLDER_BG = (10, 15, 40)
PLACEHOLDER_FG = (0, 229, 255)


def scene_image_filename(index: int) -> str:
    return f"scene_{index:02d}.png"


def scene_video_filename(index: int) -> str:
    return f"scene_{index:02d}.mp4"


def generate_visuals(script: Script, config: dict, run_id: str) -> Path:
    mode = config["pipeline"]["mode"]
    out_dir = Path(config["pipeline"]["output_dir"]) / run_id
    visuals_dir = out_dir / "visuals"
    visuals_dir.mkdir(parents=True, exist_ok=True)

    durations = _scene_durations(script, config, run_id)
    prompts = _build_scene_prompts(script, config)
    (out_dir / "scene_prompts.json").write_text(
        json.dumps(
            {
                "aspect_ratio": config["visual_style"]["aspect_ratio"],
                "resolution": config["visual_style"]["resolution"],
                "style_description": config["visual_style"]["description"].strip(),
                "scenes": prompts,
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    resolution = tuple(config["visual_style"]["resolution"])

    # Art director: Claude designs a bespoke scene per narration line. Any scene it
    # can't deliver (CLI missing, validation failed after repairs) uses the templates.
    import zlib

    art_cfg = config.get("scene_art", {})
    scene_code: dict[int, str] = {}
    shot_plans: dict[int, list] = {}
    if art_cfg.get("enabled", True):
        try:
            from reel_generator import scene_art

            seed_ = zlib.crc32(run_id.encode()) & 0xFFFF
            if art_cfg.get("footage", True) and art_cfg.get("mode", "templates") == "templates":
                shot_plans = scene_art.ensure_shot_plans(script, durations, config, out_dir, seed=seed_)
                print(f"  edit: {len(shot_plans)}/{len(script.scenes)} scenes cut into footage + graphic shots")
            scene_code = scene_art.ensure_scene_code(
                script, durations, config, out_dir,
                seed=seed_, workers=int(art_cfg.get("workers", 3)), skip=set(shot_plans))
            print(f"  art director: {len(scene_code)}/{len(script.scenes)} bespoke scenes")
        except Exception as exc:
            print(f"  warning: art director unavailable ({exc}); using templates")

    photos_enabled = bool(config.get("visuals", {}).get("photos", False))
    for scene, entry, duration in zip(script.scenes, prompts, durations):
        index = entry["scene_index"]
        image_path = visuals_dir / scene_image_filename(index)
        video_path = visuals_dir / scene_video_filename(index)

        # Real stock photo, only when opted in (live mode + PEXELS_API_KEY).
        # Any photo failure (no result, network, SSL) falls through to the
        # animation — it must never break the video.
        if photos_enabled and scene.photo_query and mode == "live" and os.environ.get("PEXELS_API_KEY"):
            try:
                photo = _fetch_pexels_photo(scene.photo_query)
            except Exception as exc:
                photo = None
                print(f"  warning: Pexels fetch failed for scene {index} ({exc})")
            if photo is not None:
                kicker = (scene.animation.params.get("kicker")
                          if scene.animation else None)
                _save_branded_photo(photo, image_path, config, kicker)
                video_path.unlink(missing_ok=True)
                continue
            print(f"  warning: no Pexels photo for {scene.photo_query!r}; using animation/image")

        import zlib

        ambient_seed = zlib.crc32(run_id.encode()) & 0xFFFF

        if index in shot_plans:
            try:
                from reel_generator import shots as shots_mod

                shots_mod.render_shots(shot_plans[index], duration, config, video_path, ambient_seed)
                image_path.unlink(missing_ok=True)
                print(f"  scene {index}: {len(shot_plans[index])} shots rendered")
                continue
            except Exception as exc:
                print(f"  warning: shots for scene {index} failed to render ({exc}); single scene")

        if index in scene_code:
            try:
                from reel_generator.scene_kit import render_custom_scene

                render_custom_scene(scene_code[index], duration, config, video_path, ambient_seed)
                image_path.unlink(missing_ok=True)
                print(f"  scene {index}: bespoke scene rendered")
                continue
            except Exception as exc:
                print(f"  warning: bespoke scene {index} failed to render ({exc}); using template")

        # Bespoke LLM-written Manim for hero scenes; template as fallback.
        if scene.custom_manim and not scene_code:
            try:
                from reel_generator.animations import render_custom_animation

                render_custom_animation(
                    scene.custom_manim, duration, config, video_path,
                    ambient_seed=ambient_seed,
                )
                image_path.unlink(missing_ok=True)
                print(f"  scene {index}: bespoke animation rendered")
                continue
            except Exception as exc:
                print(f"  warning: bespoke animation failed for scene {index} "
                      f"({exc}); using template")

        if scene.animation is not None:
            try:
                from reel_generator.animations import render_animation

                render_animation(
                    scene.animation.template,
                    scene.animation.params,
                    duration,
                    config,
                    video_path,
                    ambient_seed=ambient_seed,
                )
                image_path.unlink(missing_ok=True)  # drop stale fallback from prior runs
                continue
            except Exception as exc:
                print(
                    f"  warning: animation '{scene.animation.template}' failed for "
                    f"scene {index} ({exc}); falling back to static image"
                )

        video_path.unlink(missing_ok=True)  # assemble must not pick up a stale animation
        if mode == "dry-run":
            _write_placeholder_image(image_path, entry, resolution)
        else:
            image_path.write_bytes(_call_fal_image(entry["prompt"], config))
    return visuals_dir


def _scene_durations(script: Script, config: dict, run_id: str) -> list[float]:
    """Real narration durations from voice_timing.json, falling back to the
    script's nominal estimates if voice hasn't run."""
    timing_file = voice_timing_path(run_id, config["pipeline"]["output_dir"])
    if timing_file.exists():
        timing = json.loads(timing_file.read_text(encoding="utf-8"))
        return [s["duration_seconds"] for s in timing["scenes"]]
    return [scene.duration_seconds for scene in script.scenes]


def _build_scene_prompts(script: Script, config: dict) -> list[dict]:
    style = config["visual_style"]
    style_modifiers = [line.strip() for line in style["description"].strip().split(",")]
    entries = []
    for i, scene in enumerate(script.scenes):
        entry = {
            "scene_index": i,
            "prompt": scene.visual_prompt,
            "style_modifiers": style_modifiers,
            "aspect_ratio": style["aspect_ratio"],
            "duration_seconds": scene.duration_seconds,
        }
        if scene.photo_query:
            entry["photo_query"] = scene.photo_query
        if scene.animation is not None:
            entry["animation"] = {
                "template": scene.animation.template,
                "params": scene.animation.params,
            }
            entry["visual_path"] = f"visuals/{scene_video_filename(i)}"
        else:
            entry["visual_path"] = f"visuals/{scene_image_filename(i)}"
        entries.append(entry)
    return entries


def _write_placeholder_image(path: Path, entry: dict, resolution: tuple[int, int]) -> None:
    from PIL import Image, ImageDraw

    image = Image.new("RGB", resolution, PLACEHOLDER_BG)
    draw = ImageDraw.Draw(image)
    width, height = resolution
    label = f"[DRY-RUN] scene {entry['scene_index']:02d}"
    snippet = entry["prompt"][:120]

    draw.text((width // 2, height // 2 - 60), label, fill=PLACEHOLDER_FG, anchor="mm")
    line, y = "", height // 2
    for word in snippet.split():
        if len(line) + len(word) > 40:
            draw.text((width // 2, y), line, fill=(180, 190, 210), anchor="mm")
            line, y = word, y + 40
        else:
            line = f"{line} {word}".strip()
    if line:
        draw.text((width // 2, y), line, fill=(180, 190, 210), anchor="mm")
    image.save(path)


def _save_branded_photo(photo_bytes: bytes, path: Path, config: dict,
                        kicker: str | None) -> None:
    """Cover-crop to frame, tint toward the brand navy so photos don't clash
    with the motion-graphic scenes, and bake in the kicker pill the animation
    would otherwise have carried."""
    import io

    from PIL import Image, ImageDraw, ImageEnhance, ImageFont

    width, height = config["visual_style"]["resolution"]
    palette = config["visual_style"].get("palette", {})
    navy = palette.get("background", "#0A0F28")
    cyan = palette.get("primary", "#00E5FF")

    img = Image.open(io.BytesIO(photo_bytes)).convert("RGB")
    scale = max(width / img.width, height / img.height)
    img = img.resize((round(img.width * scale), round(img.height * scale)))
    left = (img.width - width) // 2
    top = (img.height - height) // 2
    img = img.crop((left, top, left + width, top + height))

    # Adaptive grade: pull every photo toward the same target luminance so a
    # bright studio shot and a dim server room both sit on-brand.
    import numpy as np

    mean_lum = float(np.asarray(img.convert("L")).mean())
    factor = min(1.0, max(0.55, 110.0 / max(mean_lum, 1.0)))
    img = ImageEnhance.Color(img).enhance(0.75)
    img = ImageEnhance.Brightness(img).enhance(factor)
    img = Image.blend(img, Image.new("RGB", img.size, navy), 0.25)

    # Bottom gradient so captions always sit on a readable surface.
    gradient = Image.new("L", (1, height))
    for y in range(height):
        rel = (y / height - 0.55) / 0.45
        gradient.putpixel((0, y), int(120 * min(max(rel, 0.0), 1.0)))
    shade = Image.new("RGB", img.size, navy)
    img = Image.composite(shade, img, gradient.resize(img.size))

    if kicker:
        draw = ImageDraw.Draw(img, "RGBA")
        font_file = Path("assets/fonts/Montserrat-Bold.ttf")
        font = (ImageFont.truetype(str(font_file), 40) if font_file.exists()
                else ImageFont.load_default(40))
        text = kicker.upper()
        text_w = draw.textlength(text, font=font)
        pad_x, pad_y = 34, 20
        cx, cy = width // 2, int(height * 0.045)
        box = (cx - text_w / 2 - pad_x, cy, cx + text_w / 2 + pad_x, cy + 40 + 2 * pad_y)
        draw.rounded_rectangle(box, radius=34, fill=(10, 15, 40, 220), outline=cyan, width=3)
        draw.text((cx, cy + pad_y + 20), text, font=font, fill=cyan, anchor="mm")

    img.save(path)


def _fetch_pexels_photo(query: str) -> bytes | None:
    """Free stock photo via Pexels (live mode + PEXELS_API_KEY only).
    Fetches several candidates and picks the darkest/moodiest by average
    color — bright, washed-out photos fight the navy brand."""
    import requests

    try:
        import truststore  # OS cert store — corporate TLS interception

        truststore.inject_into_ssl()
    except ImportError:
        pass

    response = requests.get(
        "https://api.pexels.com/v1/search",
        params={"query": query, "orientation": "portrait", "per_page": 5},
        headers={"Authorization": os.environ["PEXELS_API_KEY"]},
        timeout=30,
    )
    response.raise_for_status()
    photos = response.json().get("photos", [])
    if not photos:
        return None

    def luminance(photo: dict) -> float:
        color = photo.get("avg_color") or "#888888"
        try:
            r, g, b = (int(color[i:i + 2], 16) for i in (1, 3, 5))
        except ValueError:
            return 128.0
        return 0.299 * r + 0.587 * g + 0.114 * b

    best = min(photos, key=luminance)
    image = requests.get(best["src"]["large2x"], timeout=60)
    image.raise_for_status()
    return image.content


def _call_fal_image(prompt: str, config: dict) -> bytes:
    """The only network call in this module (live mode only)."""
    if not os.environ.get("FAL_KEY"):
        raise RuntimeError("live mode requires FAL_KEY in the environment (see .env.example)")

    import fal_client
    import requests

    width, height = config["visual_style"]["resolution"]
    result = fal_client.subscribe(
        config["model"]["image_model"],
        arguments={
            "prompt": prompt,
            "image_size": {"width": width, "height": height},
            "num_images": 1,
        },
    )
    response = requests.get(result["images"][0]["url"], timeout=120)
    response.raise_for_status()
    return response.content
