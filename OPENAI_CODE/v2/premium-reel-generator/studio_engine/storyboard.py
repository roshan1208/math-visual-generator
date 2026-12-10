from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .assets import AssetBundle
from .config import StudioConfig
from .models import EditPlan, VisualSource
from .utils import PipelineError, atomic_json, ensure_dir, run, which
from .visuals import font, render_dynamic_frame


def _extract_frame(source: Path, target: Path, timestamp: float, width: int, height: int) -> None:
    ffmpeg = which("ffmpeg")
    if not ffmpeg:
        raise PipelineError("ffmpeg is required")
    run([
        ffmpeg, "-y", "-ss", f"{max(0, timestamp):.3f}", "-i", str(source),
        "-frames:v", "1",
        "-vf", f"scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height}",
        str(target),
    ])


def render_storyboard(
    plan: EditPlan,
    assets: AssetBundle,
    output_dir: Path,
    config: StudioConfig,
) -> tuple[Path, Path, Path]:
    root = ensure_dir(output_dir / "storyboard")
    thumb_w, thumb_h = 270, 480
    frames: list[tuple[str, Image.Image]] = []
    metrics: list[dict] = []
    for shot in plan.shots:
        target = root / f"{shot.id}.jpg"
        record = assets.by_shot.get(shot.id)
        if record:
            source = Path(record.local_path)
            if source.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}:
                with Image.open(source) as image:
                    image = image.convert("RGB")
                    ratio = max(thumb_w / image.width, thumb_h / image.height)
                    resized = image.resize((int(image.width * ratio), int(image.height * ratio)), Image.Resampling.LANCZOS)
                    x = (resized.width - thumb_w) // 2
                    y = (resized.height - thumb_h) // 2
                    frame = resized.crop((x, y, x + thumb_w, y + thumb_h))
            else:
                _extract_frame(source, target, min(record.duration * 0.45, max(0.1, record.duration - 0.1)), thumb_w, thumb_h)
                frame = Image.open(target).convert("RGB")
        else:
            frame = render_dynamic_frame(shot, thumb_w, thumb_h, 0.52)
        frame.save(target, quality=92)
        frames.append((shot.id, frame.copy()))
        metrics.append({
            "shot_id": shot.id,
            "start": shot.start,
            "end": shot.end,
            "source": shot.source.value,
            "purpose": shot.purpose,
            "query": shot.query,
            "transition": shot.transition_in.value,
            "asset": record.model_dump(mode="json") if record else None,
        })
    columns = 4
    rows = math.ceil(len(frames) / columns)
    gutter, label_h = 16, 44
    sheet_w = columns * thumb_w + (columns + 1) * gutter
    sheet_h = rows * (thumb_h + label_h) + (rows + 1) * gutter
    sheet = Image.new("RGB", (sheet_w, sheet_h), (8, 10, 14))
    draw = ImageDraw.Draw(sheet)
    label_font = font(22, True)
    for idx, (shot_id, frame) in enumerate(frames):
        row, col = divmod(idx, columns)
        x = gutter + col * (thumb_w + gutter)
        y = gutter + row * (thumb_h + label_h + gutter)
        sheet.paste(frame, (x, y))
        draw.text((x + 8, y + thumb_h + 8), shot_id, font=label_font, fill=(235, 240, 247))
    annotated = root / "storyboard_contact_sheet.jpg"
    sheet.save(annotated, quality=94)
    # Clean contact sheet has no labels inside its image cells, suitable for visual review.
    clean_h = rows * thumb_h + (rows + 1) * gutter
    clean = Image.new("RGB", (sheet_w, clean_h), (8, 10, 14))
    for idx, (_, frame) in enumerate(frames):
        row, col = divmod(idx, columns)
        x = gutter + col * (thumb_w + gutter)
        y = gutter + row * (thumb_h + gutter)
        clean.paste(frame, (x, y))
    clean_path = root / "storyboard_clean.jpg"
    clean.save(clean_path, quality=94)
    metrics_path = root / "storyboard_metrics.json"
    atomic_json(metrics_path, {"ordered_shots": metrics, "columns": columns})
    return annotated, clean_path, metrics_path
