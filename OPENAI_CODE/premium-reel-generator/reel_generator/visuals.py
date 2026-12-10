"""Generate scene visuals with provenance and safe fallbacks.

Priority per scene: licensed Pexels photo (when requested) -> safe hero JSON ->
trusted Manim template -> configured image generator/placeholder. Every chosen
asset is recorded in ``asset_manifest.json``.
"""
from __future__ import annotations

import hashlib
import io
import json
import math
import os
import re
import zlib
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from reel_generator.provenance import add_asset, sha256_bytes, sha256_file
from reel_generator.script_gen import Script
from reel_generator.voice import voice_timing_path

PLACEHOLDER_BG = (10, 15, 40)
PLACEHOLDER_FG = (0, 229, 255)
PEXELS_LICENSE_URL = "https://www.pexels.com/license/"


@dataclass(frozen=True)
class PhotoSelection:
    content: bytes
    metadata: dict[str, Any]


def scene_image_filename(index: int) -> str:
    return f"scene_{index:02d}.png"


def scene_video_filename(index: int) -> str:
    return f"scene_{index:02d}.mp4"


def generate_visuals(script: Script, config: dict, run_id: str) -> Path:
    mode = config["pipeline"]["mode"]
    run_dir = Path(config["pipeline"]["output_dir"]) / run_id
    visuals_dir = run_dir / "visuals"
    visuals_dir.mkdir(parents=True, exist_ok=True)

    durations = _scene_durations(script, config, run_id)
    prompts = _build_scene_prompts(script, config, durations)
    (run_dir / "scene_prompts.json").write_text(
        json.dumps(
            {
                "aspect_ratio": config["visual_style"]["aspect_ratio"],
                "resolution": config["visual_style"]["resolution"],
                "style_description": config["visual_style"]["description"].strip(),
                "scenes": prompts,
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    resolution = tuple(config["visual_style"]["resolution"])
    for scene, entry, duration in zip(script.scenes, prompts, durations):
        index = entry["scene_index"]
        image_path = visuals_dir / scene_image_filename(index)
        video_path = visuals_dir / scene_video_filename(index)
        # Include scene index so consecutive scenes do not share an identical
        # ambient field even when they use the same template family.
        ambient_seed = zlib.crc32(f"{run_id}:{index}".encode("utf-8")) & 0xFFFF

        if scene.photo_query and mode == "live" and os.environ.get("PEXELS_API_KEY"):
            try:
                photo = _fetch_pexels_photo(scene.photo_query, config)
            except Exception as exc:
                photo = None
                print(f"  warning: Pexels selection failed for scene {index} ({exc})")
            if photo is not None:
                kicker = scene.animation.params.get("kicker") if scene.animation else None
                _save_branded_photo(photo.content, image_path, config, kicker)
                video_path.unlink(missing_ok=True)
                add_asset(
                    run_dir,
                    {
                        "kind": "stock-photo",
                        "scene_index": index,
                        "provider": "pexels",
                        "local_path": str(image_path.relative_to(run_dir)),
                        "source_url": photo.metadata.get("url"),
                        "creator": photo.metadata.get("photographer"),
                        "creator_url": photo.metadata.get("photographer_url"),
                        "license_name": "Pexels License",
                        "license_url": PEXELS_LICENSE_URL,
                        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
                        "sha256": sha256_file(image_path),
                        "query": scene.photo_query,
                        "metadata": photo.metadata,
                    },
                )
                print(f"  scene {index}: Pexels photo by {photo.metadata.get('photographer', 'unknown')}")
                continue
            print(f"  warning: no usable Pexels photo for {scene.photo_query!r}; using local visual")

        if scene.hero_scene is not None:
            try:
                from reel_generator.hero_renderer import render_hero_scene

                render_hero_scene(
                    scene.hero_scene,
                    duration,
                    config,
                    video_path,
                    ambient_seed=ambient_seed,
                )
                image_path.unlink(missing_ok=True)
                add_asset(
                    run_dir,
                    {
                        "kind": "motion-graphic",
                        "scene_index": index,
                        "provider": "safe-hero-json",
                        "local_path": str(video_path.relative_to(run_dir)),
                        "license_name": "Project-generated asset",
                        "sha256": sha256_file(video_path),
                        "metadata": {"hero_scene": scene.hero_scene.model_dump()},
                    },
                )
                print(f"  scene {index}: safe bespoke hero animation rendered")
                continue
            except Exception as exc:
                print(f"  warning: hero JSON render failed for scene {index} ({exc}); using template")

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
                image_path.unlink(missing_ok=True)
                add_asset(
                    run_dir,
                    {
                        "kind": "motion-graphic",
                        "scene_index": index,
                        "provider": "manim-template",
                        "local_path": str(video_path.relative_to(run_dir)),
                        "license_name": "Project-generated asset",
                        "sha256": sha256_file(video_path),
                        "metadata": {
                            "template": scene.animation.template,
                            "params": scene.animation.params,
                            "ambient_seed": ambient_seed,
                        },
                    },
                )
                continue
            except Exception as exc:
                print(
                    f"  warning: animation {scene.animation.template!r} failed for scene "
                    f"{index} ({exc}); falling back to an image"
                )

        video_path.unlink(missing_ok=True)
        if mode == "dry-run":
            _write_placeholder_image(image_path, entry, resolution, config)
            provider = "generated-placeholder"
            model = None
            license_name = "Project-generated placeholder"
        else:
            image_bytes, provider, model = _generate_image(entry["prompt"], config)
            image_path.write_bytes(image_bytes)
            license_name = config.get("rights", {}).get("generated_image_license")
        add_asset(
            run_dir,
            {
                "kind": "generated-image",
                "scene_index": index,
                "provider": provider,
                "model": model,
                "local_path": str(image_path.relative_to(run_dir)),
                "license_name": license_name,
                "license_url": config.get("rights", {}).get("generated_image_license_url"),
                "sha256": sha256_file(image_path),
                "prompt": entry["prompt"],
            },
        )
    return visuals_dir


def _scene_durations(script: Script, config: dict, run_id: str) -> list[float]:
    timing_file = voice_timing_path(run_id, config["pipeline"]["output_dir"])
    if timing_file.exists():
        timing = json.loads(timing_file.read_text(encoding="utf-8"))
        return [float(scene["duration_seconds"]) for scene in timing["scenes"]]
    return [scene.duration_seconds for scene in script.scenes]


def _build_scene_prompts(script: Script, config: dict, durations: list[float]) -> list[dict]:
    style = config["visual_style"]
    style_modifiers = [line.strip() for line in style["description"].strip().split(",")]
    entries: list[dict] = []
    for index, (scene, actual_duration) in enumerate(zip(script.scenes, durations)):
        entry: dict[str, Any] = {
            "scene_index": index,
            "beat": scene.beat,
            "prompt": scene.visual_prompt,
            "style_modifiers": style_modifiers,
            "aspect_ratio": style["aspect_ratio"],
            "nominal_duration_seconds": scene.duration_seconds,
            "actual_duration_seconds": actual_duration,
        }
        if scene.photo_query:
            entry["photo_query"] = scene.photo_query
        if scene.animation:
            entry["animation"] = scene.animation.model_dump()
        if scene.hero_scene:
            entry["hero_scene"] = scene.hero_scene.model_dump()
        entry["visual_path"] = f"visuals/{scene_video_filename(index)}"
        entries.append(entry)
    return entries


def _write_placeholder_image(
    path: Path,
    entry: dict,
    resolution: tuple[int, int],
    config: dict,
) -> None:
    from PIL import Image, ImageDraw

    image = Image.new("RGB", resolution, PLACEHOLDER_BG)
    draw = ImageDraw.Draw(image)
    width, height = resolution
    font = _load_font(config, max(12, int(width * 0.035)))
    small = _load_font(config, max(10, int(width * 0.024)))
    label = f"DRY RUN · {entry['beat'].upper()} · SCENE {entry['scene_index']:02d}"
    label_lines = _wrap_text(draw, label, font, int(width * 0.82))
    label_y = int(height * 0.39)
    label_step = int(getattr(font, "size", 16) * 1.22)
    for line in label_lines[:2]:
        draw.text(
            (width // 2, label_y),
            line,
            font=font,
            fill=PLACEHOLDER_FG,
            anchor="mm",
        )
        label_y += label_step
    lines = _wrap_text(draw, entry["prompt"][:240], small, int(width * 0.78))
    y = max(int(height * 0.50), label_y + int(getattr(small, "size", 12) * 0.8))
    for line in lines[:5]:
        draw.text((width // 2, y), line, font=small, fill=(190, 202, 225), anchor="mm")
        y += int(small.size * 1.35) if hasattr(small, "size") else 38
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path)


def _save_branded_photo(
    photo_bytes: bytes,
    path: Path,
    config: dict,
    kicker: str | None,
) -> None:
    from PIL import Image, ImageDraw, ImageEnhance

    width, height = config["visual_style"]["resolution"]
    palette = config["visual_style"].get("palette", {})
    navy = palette.get("background", "#0A0F28")
    accent = palette.get("primary", "#00E5FF")

    image = Image.open(io.BytesIO(photo_bytes)).convert("RGB")
    image = _smart_cover_crop(image, (width, height), bool(config["visuals"].get("smart_crop", True)))

    import numpy as np

    mean_luminance = float(np.asarray(image.convert("L")).mean())
    brightness_factor = min(1.05, max(0.55, 112.0 / max(mean_luminance, 1.0)))
    image = ImageEnhance.Color(image).enhance(0.78)
    image = ImageEnhance.Contrast(image).enhance(1.08)
    image = ImageEnhance.Brightness(image).enhance(brightness_factor)
    image = Image.blend(image, Image.new("RGB", image.size, navy), 0.22)

    gradient = Image.new("L", (1, height))
    for y in range(height):
        relative = (y / height - 0.50) / 0.50
        gradient.putpixel((0, y), int(150 * min(max(relative, 0.0), 1.0)))
    image = Image.composite(Image.new("RGB", image.size, navy), image, gradient.resize(image.size))

    if kicker:
        draw = ImageDraw.Draw(image, "RGBA")
        font = _load_font(config, max(26, int(width * 0.037)))
        text = str(kicker).upper()[:28]
        box = draw.textbbox((0, 0), text, font=font)
        text_width = box[2] - box[0]
        text_height = box[3] - box[1]
        pad_x, pad_y = int(width * 0.03), int(height * 0.009)
        center_x, top = width // 2, int(height * 0.042)
        rect = (
            center_x - text_width / 2 - pad_x,
            top,
            center_x + text_width / 2 + pad_x,
            top + text_height + 2 * pad_y,
        )
        draw.rounded_rectangle(
            rect,
            radius=max(12, int(text_height * 0.65)),
            fill=(10, 15, 40, 220),
            outline=accent,
            width=max(2, int(width * 0.003)),
        )
        draw.text(
            (center_x, top + pad_y + text_height / 2),
            text,
            font=font,
            fill=accent,
            anchor="mm",
        )
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, quality=95)


def _fetch_pexels_photo(query: str, config: dict) -> PhotoSelection | None:
    import requests

    _inject_truststore()
    count = min(80, max(8, int(config["visuals"].get("stock_candidate_count", 24))))
    response = requests.get(
        "https://api.pexels.com/v1/search",
        params={"query": query, "orientation": "portrait", "per_page": count},
        headers={"Authorization": os.environ["PEXELS_API_KEY"]},
        timeout=30,
    )
    response.raise_for_status()
    photos = response.json().get("photos", [])
    if not photos:
        return None

    scores = _rank_pexels_candidates(query, photos, config)
    ranked = [photo for _, photo in sorted(zip(scores, photos), key=lambda item: item[0], reverse=True)]
    last_error: Exception | None = None
    for photo in ranked[:5]:
        try:
            image_response = requests.get(photo["src"]["large2x"], timeout=60)
            image_response.raise_for_status()
            metadata = {
                "pexels_id": photo.get("id"),
                "url": photo.get("url"),
                "photographer": photo.get("photographer"),
                "photographer_url": photo.get("photographer_url"),
                "alt": photo.get("alt"),
                "width": photo.get("width"),
                "height": photo.get("height"),
                "avg_color": photo.get("avg_color"),
                "candidate_count": len(photos),
                "ranking": config["visuals"].get("stock_ranking", "heuristic"),
            }
            return PhotoSelection(image_response.content, metadata)
        except Exception as exc:  # try the next ranked result
            last_error = exc
    if last_error:
        raise last_error
    return None


def _rank_pexels_candidates(query: str, photos: list[dict], config: dict) -> list[float]:
    heuristic = [_pexels_heuristic_score(query, photo) for photo in photos]
    if str(config["visuals"].get("stock_ranking", "heuristic")).lower() != "siglip":
        return heuristic
    try:
        semantic = _siglip_scores(query, photos, config)
    except Exception as exc:
        print(f"  warning: SigLIP stock ranking unavailable ({exc}); using heuristic ranking")
        return heuristic
    return [0.68 * sem + 0.32 * base for sem, base in zip(semantic, heuristic)]


def _pexels_heuristic_score(query: str, photo: dict) -> float:
    query_terms = _content_terms(query)
    alt_terms = _content_terms(str(photo.get("alt") or ""))
    overlap = len(query_terms & alt_terms) / max(1, len(query_terms))
    width = max(1, int(photo.get("width") or 1))
    height = max(1, int(photo.get("height") or 1))
    ratio = width / height
    ratio_score = max(0.0, 1.0 - abs(ratio - 9 / 16) / 0.7)
    resolution_score = min(1.0, math.sqrt(width * height) / 2500)
    luminance = _hex_luminance(photo.get("avg_color") or "#777777")
    luminance_score = max(0.0, 1.0 - abs(luminance - 105.0) / 150.0)
    return 0.48 * overlap + 0.22 * ratio_score + 0.18 * resolution_score + 0.12 * luminance_score


def _siglip_scores(query: str, photos: list[dict], config: dict) -> list[float]:
    import requests
    import torch
    from PIL import Image
    from transformers import AutoModel, AutoProcessor

    model_id = config["visuals"].get("siglip_model", "google/siglip2-base-patch16-384")
    images = []
    valid_indices = []
    for index, photo in enumerate(photos):
        try:
            response = requests.get(photo["src"]["medium"], timeout=30)
            response.raise_for_status()
            images.append(Image.open(io.BytesIO(response.content)).convert("RGB"))
            valid_indices.append(index)
        except Exception:
            pass
    if not images:
        raise RuntimeError("no stock thumbnails could be downloaded")
    processor = AutoProcessor.from_pretrained(model_id)
    model = AutoModel.from_pretrained(model_id)
    model.eval()
    inputs = processor(text=[query], images=images, padding="max_length", return_tensors="pt")
    with torch.inference_mode():
        outputs = model(**inputs)
    logits = outputs.logits_per_image[:, 0].float().cpu()
    values = torch.sigmoid(logits).tolist()
    scores = [0.0] * len(photos)
    for index, value in zip(valid_indices, values):
        scores[index] = float(value)
    return scores


def _smart_cover_crop(image, target_size: tuple[int, int], enabled: bool):
    from PIL import Image

    target_width, target_height = target_size
    target_ratio = target_width / target_height
    source_ratio = image.width / image.height
    if source_ratio > target_ratio:
        crop_height = image.height
        crop_width = int(round(crop_height * target_ratio))
    else:
        crop_width = image.width
        crop_height = int(round(crop_width / target_ratio))

    if not enabled or (crop_width == image.width and crop_height == image.height):
        left = max(0, (image.width - crop_width) // 2)
        top = max(0, (image.height - crop_height) // 2)
    else:
        focus = _detect_face_focus(image) or _saliency_focus(image)
        center_x, center_y = focus
        left = int(round(center_x - crop_width / 2))
        top = int(round(center_y - crop_height / 2))
        left = min(max(0, left), image.width - crop_width)
        top = min(max(0, top), image.height - crop_height)
    cropped = image.crop((left, top, left + crop_width, top + crop_height))
    return cropped.resize(target_size, Image.Resampling.LANCZOS)


def _detect_face_focus(image) -> tuple[float, float] | None:
    try:
        import cv2
        import numpy as np

        gray = cv2.cvtColor(np.asarray(image), cv2.COLOR_RGB2GRAY)
        cascade_path = str(Path(cv2.data.haarcascades) / "haarcascade_frontalface_default.xml")
        cascade = cv2.CascadeClassifier(cascade_path)
        faces = cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(40, 40))
        if len(faces) == 0:
            return None
        weighted_x = weighted_y = total = 0.0
        for x, y, width, height in faces:
            weight = float(width * height)
            weighted_x += (x + width / 2) * weight
            weighted_y += (y + height / 2) * weight
            total += weight
        return weighted_x / total, weighted_y / total
    except Exception:
        return None


def _saliency_focus(image) -> tuple[float, float]:
    import numpy as np

    preview = image.copy()
    preview.thumbnail((240, 240))
    array = np.asarray(preview.convert("L"), dtype=np.float32)
    grad_y, grad_x = np.gradient(array)
    energy = np.hypot(grad_x, grad_y) + 1.0
    yy, xx = np.mgrid[0 : array.shape[0], 0 : array.shape[1]]
    center_bias = np.exp(
        -(((xx - array.shape[1] / 2) / max(array.shape[1], 1)) ** 2
          + ((yy - array.shape[0] / 2) / max(array.shape[0], 1)) ** 2)
        / 0.35
    )
    weights = energy * (0.65 + 0.35 * center_bias)
    total = float(weights.sum())
    if total <= 0:
        return image.width / 2, image.height / 2
    focus_x = float((weights * xx).sum() / total) * image.width / array.shape[1]
    focus_y = float((weights * yy).sum() / total) * image.height / array.shape[0]
    return focus_x, focus_y


def _generate_image(prompt: str, config: dict) -> tuple[bytes, str, str | None]:
    provider = str(config["model"].get("image_provider", "fal")).lower()
    if provider == "fal":
        return _call_fal_image(prompt, config), "fal", str(config["model"]["image_model"])
    if provider == "diffusers":
        return _call_diffusers_image(prompt, config), "local-diffusers", str(config["model"]["image_model"])
    raise RuntimeError(
        f"no usable visual was rendered and image provider {provider!r} is unsupported; "
        "use fal, diffusers, or add a trusted animation template"
    )


def _call_fal_image(prompt: str, config: dict) -> bytes:
    if not os.environ.get("FAL_KEY"):
        raise RuntimeError("image_provider fal requires FAL_KEY")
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


_DIFFUSERS_PIPELINE = None


def _call_diffusers_image(prompt: str, config: dict) -> bytes:
    global _DIFFUSERS_PIPELINE
    import torch
    from diffusers import FluxPipeline

    model_id = str(config["model"].get("image_model", "black-forest-labs/FLUX.1-schnell"))
    if _DIFFUSERS_PIPELINE is None:
        dtype = torch.bfloat16 if torch.cuda.is_available() else torch.float32
        _DIFFUSERS_PIPELINE = FluxPipeline.from_pretrained(model_id, torch_dtype=dtype)
        if torch.cuda.is_available():
            _DIFFUSERS_PIPELINE.enable_model_cpu_offload()
        else:
            _DIFFUSERS_PIPELINE.to("cpu")
    width, height = config["visual_style"]["resolution"]
    width = max(256, width - width % 16)
    height = max(256, height - height % 16)
    image = _DIFFUSERS_PIPELINE(
        prompt,
        width=width,
        height=height,
        num_inference_steps=4,
        guidance_scale=0.0,
        generator=torch.Generator("cpu").manual_seed(
            int.from_bytes(hashlib.sha256(prompt.encode("utf-8")).digest()[:4], "big")
        ),
    ).images[0]
    output = io.BytesIO()
    image.save(output, format="PNG")
    return output.getvalue()


def _load_font(config: dict, size: int):
    from PIL import ImageFont

    candidates = [
        Path(config.get("captions", {}).get("font_path", "")),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
        Path("C:/Windows/Fonts/arialbd.ttf"),
        Path("/System/Library/Fonts/Supplemental/Arial Bold.ttf"),
    ]
    for path in candidates:
        if str(path) and path.is_file():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default(size=size)


def _wrap_text(draw, text: str, font, max_width: int) -> list[str]:
    lines: list[str] = []
    current: list[str] = []
    for word in text.split():
        candidate = " ".join([*current, word])
        box = draw.textbbox((0, 0), candidate, font=font)
        if current and box[2] - box[0] > max_width:
            lines.append(" ".join(current))
            current = [word]
        else:
            current.append(word)
    if current:
        lines.append(" ".join(current))
    return lines


def _content_terms(text: str) -> set[str]:
    stop = {"the", "a", "an", "and", "or", "of", "in", "on", "with", "for", "to", "at"}
    return {token for token in re.findall(r"[a-z0-9]+", text.lower()) if token not in stop and len(token) > 1}


def _hex_luminance(value: str) -> float:
    try:
        red, green, blue = (int(value[index : index + 2], 16) for index in (1, 3, 5))
    except (ValueError, TypeError):
        return 128.0
    return 0.299 * red + 0.587 * green + 0.114 * blue


def _inject_truststore() -> None:
    try:
        import truststore

        truststore.inject_into_ssl()
    except ImportError:
        pass
