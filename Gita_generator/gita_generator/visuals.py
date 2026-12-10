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

from gita_generator.script_gen import Script
from gita_generator.voice import voice_timing_path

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
    archival_credits: list[str] = []
    book_page_used = False
    for scene, entry, duration in zip(script.scenes, prompts, durations):
        index = entry["scene_index"]
        image_path = visuals_dir / scene_image_filename(index)
        video_path = visuals_dir / scene_video_filename(index)
        template = scene.animation.template if scene.animation else None
        params = scene.animation.params if scene.animation else {}

        # Classic Krishna/Gita painting for the source card (live mode only).
        if template in ("poet_card", "gita_card") and mode == "live":
            from gita_generator.archival import fetch_book_page

            art = fetch_book_page([
                "Raja Ravi Varma Krishna painting",
                "Krishna Arjuna chariot painting",
                "Krishna painting 19th century",
            ])
            if art is not None:
                _save_branded_portrait(art, image_path, config,
                                       params.get("poet", "भगवद्गीता"),
                                       params.get("era", ""),
                                       params.get("kicker"))
                video_path.unlink(missing_ok=True)
                archival_credits.append("Classic Krishna painting")
                print(f"  scene {index}: classic Krishna painting")
                continue

        # One authentic Gita manuscript per video, behind the shloka scene.
        if (template in ("shloka_reveal", "verse_reveal") and mode == "live"
                and not book_page_used):
            from gita_generator.archival import fetch_book_page

            ref = params.get("ref", "")
            queries = [q for q in (
                f"Bhagavad Gita manuscript {ref}" if ref else None,
                "Bhagavad Gita manuscript Devanagari",
                "Bhagavad Gita palm leaf manuscript",
                "Bhagavad Gita illustrated 19th century",
            ) if q]
            page = fetch_book_page(queries)
            if page is not None and params.get("sanskrit_lines"):
                kicker = params.get("kicker") or "THE SHLOKA"
                _save_shloka_on_page(page, image_path, config, kicker,
                                     params.get("sanskrit_lines", []),
                                     params.get("transliteration", ""),
                                     params.get("ref", ""))
                video_path.unlink(missing_ok=True)
                book_page_used = True
                archival_credits.append("Ancient Gita manuscript page")
                print(f"  scene {index}: shloka over ancient Gita manuscript")
                continue

        # Real stock photo, only when opted in (live mode + PEXELS_API_KEY).
        # Any photo failure (no result, network, SSL) falls through to the
        # animation — it must never break the video.
        if scene.photo_query and mode == "live" and os.environ.get("PEXELS_API_KEY"):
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

        # Bespoke LLM-written animation for hero scenes; template as fallback.
        if scene.custom_manim:
            try:
                from gita_generator.animations import render_custom_animation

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
                from gita_generator.animations import render_animation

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

    credits_file = out_dir / "archival_credits.txt"
    if archival_credits:
        credits_file.write_text(
            "\n".join(archival_credits) +
            "\nSource: Wikimedia Commons (public domain)\n", encoding="utf-8")
    else:
        credits_file.unlink(missing_ok=True)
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
                        kicker: str | None, archival: bool = False) -> None:
    """Cover-crop to frame, tint toward the brand navy so photos don't clash
    with the motion-graphic scenes, and bake in the kicker pill the animation
    would otherwise have carried. archival=True uses a much lighter grade so
    manuscript ink and page texture stay readable."""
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

    target_lum = 150.0 if archival else 110.0
    blend = 0.12 if archival else 0.25
    mean_lum = float(np.asarray(img.convert("L")).mean())
    factor = min(1.0, max(0.55, target_lum / max(mean_lum, 1.0)))
    img = ImageEnhance.Color(img).enhance(0.85 if archival else 0.75)
    img = ImageEnhance.Brightness(img).enhance(factor)
    img = Image.blend(img, Image.new("RGB", img.size, navy), blend)

    # Bottom gradient so captions always sit on a readable surface.
    gradient = Image.new("L", (1, height))
    for y in range(height):
        rel = (y / height - 0.55) / 0.45
        gradient.putpixel((0, y), int(120 * min(max(rel, 0.0), 1.0)))
    shade = Image.new("RGB", img.size, navy)
    img = Image.composite(shade, img, gradient.resize(img.size))

    if kicker:
        draw = ImageDraw.Draw(img, "RGBA")
        bundled = sorted(Path("assets/fonts").glob("*.ttf"))
        font = (ImageFont.truetype(str(bundled[0]), 40) if bundled
                else ImageFont.load_default(40))
        text = kicker.upper()
        text_w = draw.textlength(text, font=font)
        pad_x, pad_y = 34, 20
        cx, cy = width // 2, int(height * 0.045)
        box = (cx - text_w / 2 - pad_x, cy, cx + text_w / 2 + pad_x, cy + 40 + 2 * pad_y)
        draw.rounded_rectangle(box, radius=34, fill=(10, 15, 40, 220), outline=cyan, width=3)
        draw.text((cx, cy + pad_y + 20), text, font=font, fill=cyan, anchor="mm")

    img.save(path)


def _save_branded_portrait(portrait_path: Path, out_path: Path, config: dict,
                           poet: str, era: str, kicker: str | None) -> None:
    """A real portrait treated as a gallery piece: gentle grade (the face
    stays natural), thin gold frame, poet name + era engraved above the
    caption zone, kicker pill on top."""
    from PIL import Image, ImageDraw, ImageFont

    _save_branded_photo(portrait_path.read_bytes(), out_path, config, kicker,
                        archival=True)
    img = Image.open(out_path).convert("RGB")
    width, height = img.size
    palette = config["visual_style"].get("palette", {})
    gold = palette.get("primary", "#D4B483")
    ivory = palette.get("text", "#F5EFE2")

    draw = ImageDraw.Draw(img, "RGBA")
    margin = 46
    draw.rectangle((margin, margin, width - margin, height - margin),
                   outline=gold, width=3)

    # Devanagari-capable fonts explicitly — Baskerville renders भगवद्गीता as boxes.
    fonts_dir = Path("assets/fonts")
    rozha = fonts_dir / "RozhaOne-Regular.ttf"
    mukta = fonts_dir / "Mukta-Bold.ttf"
    name_font = (ImageFont.truetype(str(rozha), 92) if rozha.exists()
                 else ImageFont.load_default(60))
    era_font = (ImageFont.truetype(str(mukta), 46) if mukta.exists()
                else ImageFont.load_default(40))

    cx = width // 2
    name_y = int(height * 0.60)
    draw.text((cx, name_y), poet, font=name_font, fill=ivory, anchor="mm",
              stroke_width=4, stroke_fill=(10, 10, 10, 200))
    if era:
        draw.text((cx, name_y + 90), era, font=era_font, fill=gold, anchor="mm",
                  stroke_width=3, stroke_fill=(10, 10, 10, 200))
    img.save(out_path)


def _save_shloka_on_page(page_path: Path, out_path: Path, config: dict,
                         kicker: str | None, sanskrit_lines: list[str],
                         transliteration: str, ref: str) -> None:
    """Ancient manuscript behind, crisp Devanagari shloka in front: the page
    is graded light-archival, a soft dark panel keeps the text readable, then
    the shloka + transliteration + reference are engraved on top."""
    from PIL import Image, ImageDraw, ImageFont

    _save_branded_photo(page_path.read_bytes(), out_path, config, kicker,
                        archival=True)
    img = Image.open(out_path).convert("RGB")
    width, height = img.size
    palette = config["visual_style"].get("palette", {})
    saffron = palette.get("primary", "#F2A143")
    ivory = palette.get("text", "#F5EFE2")

    fonts_dir = Path("assets/fonts")
    rozha = fonts_dir / "RozhaOne-Regular.ttf"
    mukta = fonts_dir / "Mukta-Bold.ttf"

    draw = ImageDraw.Draw(img, "RGBA")
    lines = [l for l in sanskrit_lines if l.strip()][:4]

    # Auto-fit: shrink the shloka font until the longest line fits the panel.
    max_text_width = width - 220
    size = 84
    while size > 40 and rozha.exists():
        candidate = ImageFont.truetype(str(rozha), size)
        if max(draw.textlength(l, font=candidate) for l in lines) <= max_text_width:
            break
        size -= 4
    shloka_font = (ImageFont.truetype(str(rozha), size) if rozha.exists()
                   else ImageFont.load_default(60))
    small_font = (ImageFont.truetype(str(mukta), 42) if mukta.exists()
                  else ImageFont.load_default(42))
    line_gap = int(size * 1.45)
    block_h = len(lines) * line_gap + (150 if transliteration else 0) + (90 if ref else 0)
    top = int(height * 0.30) - block_h // 2

    # soft panel behind the text for readability over busy manuscript ink
    draw.rounded_rectangle(
        (60, top - 70, width - 60, top + block_h + 70),
        radius=40, fill=(10, 14, 26, 165),
    )

    y = top
    cx = width // 2
    for line in lines:
        draw.text((cx, y), line, font=shloka_font, fill=ivory, anchor="ma",
                  stroke_width=3, stroke_fill=(0, 0, 0, 180))
        y += line_gap
    if transliteration:
        y += 26
        draw.text((cx, y), transliteration, font=small_font,
                  fill=(220, 210, 190), anchor="ma")
        y += 84
    if ref:
        draw.text((cx, y), f"— {ref}", font=small_font, fill=saffron, anchor="ma")
    img.save(out_path)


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
