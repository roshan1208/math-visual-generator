from __future__ import annotations

import hashlib
import math
import os
import random
import subprocess
import textwrap
from functools import lru_cache
from pathlib import Path
from typing import Iterable

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from .config import StudioConfig
from .models import CameraMove, OverlaySpec, Shot, VisualSource
from .utils import PipelineError, ensure_dir, run, which


PALETTES = {
    "cool_tech": ((7, 12, 27), (25, 58, 104), (73, 230, 255), (248, 252, 255), (133, 92, 255)),
    "warm_human": ((19, 12, 18), (102, 46, 49), (255, 170, 85), (255, 247, 232), (238, 85, 112)),
    "high_contrast": ((5, 5, 7), (40, 40, 48), (255, 225, 60), (255, 255, 255), (255, 75, 75)),
    "documentary": ((16, 18, 20), (57, 62, 68), (207, 178, 126), (246, 242, 232), (105, 149, 165)),
    "cinematic": ((8, 12, 22), (30, 48, 70), (60, 205, 190), (244, 246, 240), (244, 132, 78)),
    "clean": ((236, 240, 245), (194, 206, 220), (18, 97, 170), (13, 20, 32), (225, 77, 70)),
}


@lru_cache(maxsize=16)
def resolve_font(bold: bool = True) -> str:
    env = os.getenv("REEL_FONT_BOLD" if bold else "REEL_FONT_REGULAR")
    candidates = [env] if env else []
    if os.name == "nt":
        root = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
        names = [
            "seguisb.ttf", "segoeuib.ttf", "aptos-bold.ttf", "bahnschrift.ttf",
            "arialbd.ttf", "segoeui.ttf", "aptos.ttf", "arial.ttf",
        ] if bold else ["segoeui.ttf", "aptos.ttf", "arial.ttf"]
        candidates.extend(str(root / n) for n in names)
    else:
        candidates.extend([
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
        ])
    for candidate in candidates:
        if candidate and Path(candidate).exists():
            return str(Path(candidate))
    raise PipelineError("No suitable system font was found. Set REEL_FONT_BOLD and REEL_FONT_REGULAR.")


def font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(resolve_font(bold), max(8, int(size)))


def ease_out_cubic(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def ease_in_out(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def _seed(shot: Shot) -> int:
    return int(hashlib.sha256(f"{shot.id}|{shot.query}|{shot.prompt}".encode()).hexdigest()[:8], 16)


def _wrap(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.FreeTypeFont, max_width: int, max_lines: int = 4) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        bbox = draw.textbbox((0, 0), candidate, font=fnt)
        if bbox[2] - bbox[0] <= max_width or not current:
            current = candidate
        else:
            lines.append(current)
            current = word
            if len(lines) >= max_lines - 1:
                break
    if current and len(lines) < max_lines:
        lines.append(current)
    used = " ".join(lines)
    if len(used) < len(text.strip()) and lines:
        lines[-1] = lines[-1].rstrip(".,;:!?") + "…"
    return lines


def _gradient_background(width: int, height: int, colors: tuple, t: float, seed: int) -> Image.Image:
    bg, mid, accent, _, secondary = colors
    yy, xx = np.mgrid[0:height, 0:width]
    vertical = yy / max(1, height - 1)
    arr = np.zeros((height, width, 3), dtype=np.float32)
    for c in range(3):
        arr[..., c] = bg[c] * (1 - vertical * 0.62) + mid[c] * vertical * 0.62
    rng = random.Random(seed)
    centers = [
        (0.18 + 0.08 * math.sin(t * 0.7), 0.18, 0.32, accent),
        (0.78 + 0.06 * math.cos(t * 0.5), 0.63, 0.38, secondary),
    ]
    for cx, cy, radius, color in centers:
        dx = xx / width - cx
        dy = yy / height - cy
        glow = np.exp(-(dx * dx + dy * dy) / max(0.01, radius * radius)) * 0.34
        for c in range(3):
            arr[..., c] += glow * color[c]
    # Fine deterministic grain avoids large flat digital surfaces.
    noise_rng = np.random.default_rng(seed + int(t * 60))
    noise = noise_rng.normal(0, 1.8, (height, width, 1))
    arr += noise
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB").convert("RGBA")


def _draw_grid(draw: ImageDraw.ImageDraw, width: int, height: int, color: tuple, t: float, alpha: int = 22) -> None:
    spacing = max(72, width // 12)
    offset = int((t * 22) % spacing)
    for x in range(-spacing + offset, width + spacing, spacing):
        draw.line((x, 0, x, height), fill=(*color, alpha), width=1)
    for y in range(-spacing + offset, height + spacing, spacing):
        draw.line((0, y, width, y), fill=(*color, alpha), width=1)


def _draw_particles(draw: ImageDraw.ImageDraw, width: int, height: int, color: tuple, t: float, seed: int, count: int = 34) -> None:
    rng = random.Random(seed)
    for idx in range(count):
        x0 = rng.random() * width
        y0 = rng.random() * height
        speed = 18 + rng.random() * 48
        x = (x0 + math.sin(idx * 1.7 + t) * 22) % width
        y = (y0 - t * speed) % height
        r = 1 + rng.random() * 3
        alpha = int(30 + rng.random() * 90)
        draw.ellipse((x - r, y - r, x + r, y + r), fill=(*color, alpha))


def _centered_multiline(
    draw: ImageDraw.ImageDraw,
    text: str,
    center: tuple[int, int],
    max_width: int,
    size: int,
    fill: tuple,
    *,
    stroke: tuple | None = None,
    max_lines: int = 4,
    spacing: int = 10,
) -> None:
    fnt = font(size, True)
    lines = _wrap(draw, text, fnt, max_width, max_lines=max_lines)
    heights = []
    for line in lines:
        box = draw.textbbox((0, 0), line, font=fnt, stroke_width=2 if stroke else 0)
        heights.append(box[3] - box[1])
    total = sum(heights) + spacing * max(0, len(lines) - 1)
    y = center[1] - total // 2
    for line, line_h in zip(lines, heights):
        box = draw.textbbox((0, 0), line, font=fnt, stroke_width=2 if stroke else 0)
        x = center[0] - (box[2] - box[0]) // 2
        draw.text(
            (x, y), line, font=fnt, fill=fill,
            stroke_width=2 if stroke else 0, stroke_fill=stroke or fill,
        )
        y += line_h + spacing


TEXT_DRAWING_OVERLAYS = {"callout", "glass_card", "screen_label", "kinetic_word", "counter"}

# Captions are burned in bottom-anchored with MarginV=340, so a two-line phrase
# owns roughly the bottom quarter of the frame. Everything the visual layer draws
# has to stay above this line, which is what each shot's `composition` field asks
# for ("Preserve the lower caption zone").
CAPTION_SAFE_TOP = 0.70
# A two-line label at the sizes used below is ~0.08 of frame height, so centring it
# here keeps its lowest pixel clear of the caption band.
LABEL_CENTER_Y = 0.62


def _label_from_shot(shot: Shot) -> str:
    # An overlay that renders its own text must not also supply the base label,
    # or the same string is drawn twice in one frame.
    for overlay in shot.overlays:
        if overlay.text.strip() and overlay.kind not in TEXT_DRAWING_OVERLAYS:
            return overlay.text.strip()
    if shot.query:
        words = [w.strip(".,:;!?()") for w in shot.query.split() if len(w) > 2]
        return " ".join(words[:6])
    return shot.purpose.replace("_", " ")


def _secondary_label(shot: Shot) -> str:
    """Strap line for shots whose main graphic is not the text itself.

    Always empty: the burned-in captions already speak this shot's words, and a
    second paraphrase of them competes with both the captions and the emphasis
    punch for the one band of the frame that is not occupied by the graphic.
    Kept as a seam so a future design can reintroduce a strap line deliberately.
    """
    return ""


def _draw_kinetic_type(canvas: Image.Image, shot: Shot, progress: float, colors: tuple) -> None:
    draw = ImageDraw.Draw(canvas, "RGBA")
    width, height = canvas.size
    label = _label_from_shot(shot).upper()
    entrance = ease_out_cubic(min(1, progress * 3.2))
    size = int((84 + 36 * entrance) * width / 1080)
    max_width = int(width * 0.84)
    # A centred text overlay lands on the middle of the frame, so the headline sits
    # higher to leave it room. The planner avoids this pairing, but the lab and any
    # Claude storyboard revision can still produce it.
    centred_text_overlay = any(
        o.text.strip() and o.kind in TEXT_DRAWING_OVERLAYS and o.anchor == "center"
        for o in shot.overlays
    )
    base_y = 0.27 if centred_text_overlay else 0.39
    y = int(height * (base_y + 0.035 * (1 - entrance)))
    # Mask-like panel animates behind the words.
    panel_w = int(max_width * entrance)
    panel_h = int(height * 0.20)
    x0 = (width - panel_w) // 2
    draw.rounded_rectangle(
        (x0, y - panel_h // 2, x0 + panel_w, y + panel_h // 2),
        radius=int(34 * width / 1080), fill=(*colors[1], 175), outline=(*colors[2], 110), width=max(2, width // 360)
    )
    _centered_multiline(draw, label, (width // 2, y), max_width, size, colors[3], stroke=colors[0], max_lines=3)
    underline = int(max_width * min(1, max(0, progress - 0.12) * 2.3))
    draw.rounded_rectangle(
        (width // 2 - underline // 2, y + panel_h // 2 + int(20 * height / 1920),
         width // 2 + underline // 2, y + panel_h // 2 + int(28 * height / 1920)),
        radius=6, fill=(*colors[2], 220)
    )
    # A single oversized index creates editorial hierarchy.
    index_text = shot.id.split("-")[-1]
    big = font(int(260 * width / 1080), True)
    draw.text((int(width * 0.05), int(height * 0.10)), index_text, font=big, fill=(*colors[3], 18))


def _draw_ui_mockup(canvas: Image.Image, shot: Shot, progress: float, colors: tuple) -> None:
    draw = ImageDraw.Draw(canvas, "RGBA")
    width, height = canvas.size
    entrance = ease_out_cubic(min(1, progress * 2.6))
    # Every fixed offset below is authored against a 1080-wide frame, so it has to
    # scale with the canvas; contact-sheet thumbnails are far narrower than that.
    s = lambda value: int(round(value * width / 1080))
    # Sized and seated so the handset bottom clears the label line, which in turn
    # clears the caption band.
    phone_w, phone_h = int(width * 0.72), int(height * 0.50)
    cx, cy = width // 2, int(height * (0.33 + 0.05 * (1 - entrance)))
    x0, y0 = cx - phone_w // 2, cy - phone_h // 2
    shadow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow, "RGBA")
    sd.rounded_rectangle((x0 + s(18), y0 + s(28), x0 + phone_w + s(18), y0 + phone_h + s(28)), radius=s(58), fill=(0, 0, 0, 125))
    canvas.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(max(1, s(24)))))
    draw = ImageDraw.Draw(canvas, "RGBA")
    draw.rounded_rectangle((x0, y0, x0 + phone_w, y0 + phone_h), radius=s(58), fill=(14, 18, 28, 242), outline=(*colors[3], 85), width=max(1, s(3)))
    draw.rounded_rectangle((cx - phone_w * 0.16, y0 + s(18), cx + phone_w * 0.16, y0 + s(40)), radius=s(12), fill=(2, 4, 8, 220))
    header_h = int(phone_h * 0.12)
    draw.rounded_rectangle((x0 + s(30), y0 + s(60), x0 + phone_w - s(30), y0 + s(60) + header_h), radius=s(24), fill=(*colors[1], 175))
    draw.ellipse((x0 + s(54), y0 + s(84), x0 + s(106), y0 + s(136)), fill=(*colors[2], 230))
    draw.rounded_rectangle((x0 + s(130), y0 + s(88), x0 + phone_w - s(70), y0 + s(110)), radius=s(10), fill=(*colors[3], 170))
    draw.rounded_rectangle((x0 + s(130), y0 + s(122), x0 + phone_w - s(180), y0 + s(140)), radius=s(9), fill=(*colors[3], 60))
    # Cards enter with stagger and show a clear information flow.
    for idx in range(3):
        local = ease_out_cubic(max(0, min(1, progress * 3 - idx * 0.32)))
        card_y = y0 + int(phone_h * (0.27 + idx * 0.19))
        card_x = x0 + s(36) + int((1 - local) * width * (0.25 if idx % 2 == 0 else -0.25))
        card_right = x0 + phone_w - s(36)
        draw.rounded_rectangle((min(card_x, card_right), card_y, max(card_x, card_right), card_y + int(phone_h * 0.14)), radius=s(25), fill=(255, 255, 255, 20 + int(local * 25)), outline=(*colors[3], 38 + int(local * 45)), width=max(1, s(2)))
        meter_w = max(0, int((card_right - card_x - s(60)) * (0.40 + idx * 0.18) * local))
        draw.rounded_rectangle((card_x + s(30), card_y + s(32), card_x + s(30) + meter_w, card_y + s(48)), radius=s(8), fill=(*colors[2 if idx != 1 else 4], 220))
        if card_right - s(70) > card_x + s(30):
            draw.rounded_rectangle((card_x + s(30), card_y + s(72), card_right - s(70), card_y + s(88)), radius=s(8), fill=(*colors[3], 55))
    label = _secondary_label(shot)
    if label:
        _centered_multiline(draw, label, (width // 2, int(height * LABEL_CENTER_Y)), int(width * 0.82), int(58 * width / 1080), colors[3], stroke=colors[0], max_lines=2)


def _draw_split_screen(canvas: Image.Image, shot: Shot, progress: float, colors: tuple) -> None:
    draw = ImageDraw.Draw(canvas, "RGBA")
    width, height = canvas.size
    split = int(width * (0.5 + math.sin(progress * math.pi) * 0.035))
    draw.rectangle((0, 0, split, height), fill=(*colors[1], 92))
    draw.rectangle((split, 0, width, height), fill=(*colors[4], 48))
    draw.line((split, 0, split, height), fill=(*colors[2], 190), width=max(3, width // 220))
    # Left: polished confidence. Right: evidence check.
    left_y = int(height * 0.34)
    right_y = int(height * 0.34)
    pulse = 1 + 0.05 * math.sin(progress * math.pi * 4)
    left_r = int(width * 0.13 * pulse)
    draw.ellipse((split // 2 - left_r, left_y - left_r, split // 2 + left_r, left_y + left_r), fill=(*colors[2], 45), outline=(*colors[2], 220), width=5)
    check_x = split + (width - split) // 2
    box = int(width * 0.22)
    draw.rounded_rectangle((check_x - box // 2, right_y - box // 2, check_x + box // 2, right_y + box // 2), radius=28, fill=(255, 255, 255, 20), outline=(*colors[3], 120), width=3)
    p = ease_out_cubic(min(1, progress * 2.4))
    draw.line((check_x - box * 0.25, right_y, check_x - box * 0.04, right_y + box * 0.20), fill=(*colors[2], 255), width=12)
    draw.line((check_x - box * 0.04, right_y + box * 0.20, check_x + box * 0.30 * p, right_y - box * 0.25 * p), fill=(*colors[2], 255), width=12)
    _centered_multiline(draw, "SOUNDS RIGHT", (split // 2, int(height * 0.54)), int(split * 0.80), int(48 * width / 1080), colors[3], max_lines=2)
    _centered_multiline(draw, "CHECKS OUT", (check_x, int(height * 0.54)), int((width - split) * 0.80), int(48 * width / 1080), colors[3], max_lines=2)
    label = _secondary_label(shot)
    if label:
        _centered_multiline(draw, label, (width // 2, int(height * LABEL_CENTER_Y)), int(width * 0.82), int(62 * width / 1080), colors[3], stroke=colors[0], max_lines=2)


def _draw_dynamic_diagram(canvas: Image.Image, shot: Shot, progress: float, colors: tuple, seed: int) -> None:
    draw = ImageDraw.Draw(canvas, "RGBA")
    width, height = canvas.size
    # Fixed offsets are authored against a 1080-wide frame; scale them to the canvas.
    s = lambda value: int(round(value * width / 1080))
    variant = seed % 5
    label = _secondary_label(shot)
    if variant == 0 or shot.purpose in {"explain", "demonstrate"}:
        # Process path: nodes animate in and a signal travels between them.
        xs = [int(width * p) for p in (0.18, 0.50, 0.82)]
        y = int(height * 0.42)
        for i in range(2):
            draw.line((xs[i], y, xs[i + 1], y), fill=(*colors[3], 55), width=5)
        travel = progress * 2.0
        for i, x in enumerate(xs):
            local = ease_out_cubic(max(0, min(1, progress * 3 - i * 0.35)))
            r = int(width * 0.075 * local)
            draw.ellipse((x - r, y - r, x + r, y + r), fill=(*colors[1], 210), outline=(*colors[2 if i != 1 else 4], 235), width=5)
            if r > 15:
                _centered_multiline(draw, str(i + 1), (x, y), r * 1.4, int(44 * width / 1080), colors[3], max_lines=1)
        segment = min(1, int(travel))
        local = travel - int(travel)
        if segment < 2:
            sx, ex = xs[segment], xs[segment + 1]
            px = sx + (ex - sx) * local
            draw.ellipse((px - 13, y - 13, px + 13, y + 13), fill=(*colors[2], 255))
    elif variant == 1 or shot.purpose == "compare":
        # Diverging bars make abstract comparisons instantly legible.
        baseline = int(height * 0.56)
        for i, value in enumerate((0.42, 0.70, 0.92)):
            x = int(width * (0.20 + i * 0.27))
            h = int(height * 0.30 * value * ease_out_cubic(progress * 1.8))
            draw.rounded_rectangle((x - 55, baseline - h, x + 55, baseline), radius=24, fill=(*colors[2 if i == 2 else 1], 210), outline=(*colors[3], 55), width=2)
        draw.line((int(width * 0.10), baseline, int(width * 0.90), baseline), fill=(*colors[3], 85), width=3)
    elif variant == 2 or shot.purpose in {"prove", "reveal"}:
        # Evidence card emerges from beneath a glossy answer card.
        card_w, card_h = int(width * 0.76), int(height * 0.15)
        cx = width // 2
        top_y = int(height * 0.22)
        reveal = ease_in_out(progress)
        # Travel is bounded so the revealed card settles above the label line.
        evidence_y = int(top_y + card_h * (0.55 + reveal * 0.85))
        draw.rounded_rectangle((cx-card_w//2, evidence_y, cx+card_w//2, evidence_y+card_h), radius=34, fill=(*colors[4], 80), outline=(*colors[2], 210), width=4)
        draw.rounded_rectangle((cx-card_w//2, top_y, cx+card_w//2, top_y+card_h), radius=34, fill=(*colors[1], 235), outline=(*colors[3], 80), width=3)
        for i in range(3):
            yy = top_y + s(48) + i * s(42)
            draw.rounded_rectangle((cx-card_w//2+s(54), yy, cx+card_w//2-s(80+i*55), yy+s(16)), radius=s(8), fill=(*colors[3], 75 if i else 170))
        _centered_multiline(draw, "EVIDENCE", (cx, evidence_y + card_h//2), int(card_w*0.7), int(54*width/1080), colors[3], max_lines=1)
    elif variant == 3:
        # Network with one highlighted causal route, not random decorative nodes.
        rng = random.Random(seed)
        nodes = [(int(width*(0.14+rng.random()*0.72)), int(height*(0.18+rng.random()*0.34))) for _ in range(10)]
        for i in range(len(nodes)-1):
            if i % 2 == 0 or i < 4:
                alpha = 55 if i > 3 else 175
                draw.line((*nodes[i], *nodes[i+1]), fill=(*colors[2 if i<4 else 3], alpha), width=4 if i<4 else 2)
        for i,(x,y) in enumerate(nodes):
            local=ease_out_cubic(max(0,min(1,progress*3-i*0.08)))
            r=int((12 if i>3 else 20)*local)
            draw.ellipse((x-r,y-r,x+r,y+r), fill=(*colors[2 if i<4 else 3],210 if i<4 else 80))
    else:
        # Counter / scale visualization.
        value = int(ease_out_cubic(progress) * 97)
        f = font(int(230 * width / 1080), True)
        txt = f"{value}%"
        box = draw.textbbox((0,0), txt, font=f)
        draw.text(((width-(box[2]-box[0]))/2, int(height*0.29)), txt, font=f, fill=(*colors[3],245), stroke_width=3, stroke_fill=(*colors[0],255))
        ring_r=int(width*0.27)
        bbox=(width//2-ring_r,int(height*0.42)-ring_r,width//2+ring_r,int(height*0.42)+ring_r)
        draw.arc(bbox, -90, -90+int(360*progress), fill=(*colors[2],230), width=18)
    if label:
        _centered_multiline(draw, label, (width // 2, int(height * LABEL_CENTER_Y)), int(width * 0.82), int(62 * width / 1080), colors[3], stroke=colors[0], max_lines=2)


def _draw_overlay(draw: ImageDraw.ImageDraw, canvas: Image.Image, overlay: OverlaySpec, progress: float, colors: tuple, seed: int) -> None:
    if overlay.kind == "none":
        return
    width, height = canvas.size
    start = overlay.start_offset
    end = overlay.end_offset if overlay.end_offset is not None else 1.0
    local = ease_out_cubic(max(0, min(1, (progress - start) / max(0.05, end - start))))
    if local <= 0:
        return
    anchor_map = {
        "top": (width // 2, int(height * 0.17)),
        "center": (width // 2, int(height * 0.47)),
        "bottom": (width // 2, int(height * LABEL_CENTER_Y)),
        "left": (int(width * 0.25), int(height * 0.48)),
        "right": (int(width * 0.75), int(height * 0.48)),
        "subject": (int(width * 0.58), int(height * 0.38)),
    }
    cx, cy = anchor_map[overlay.anchor]
    if overlay.kind == "light_sweep":
        x = int(-width * 0.3 + progress * width * 1.6)
        draw.polygon([(x-120,0),(x+70,0),(x+300,height),(x+100,height)], fill=(*colors[3], int(18*overlay.intensity)))
    elif overlay.kind == "spotlight":
        r = int(width * (0.11 + 0.04 * math.sin(progress * math.pi)))
        draw.ellipse((cx-r,cy-r,cx+r,cy+r), outline=(*colors[2],int(180*local)), width=7)
    elif overlay.kind == "arrow":
        length = int(width * 0.23 * local)
        draw.line((cx-length//2,cy,cx+length//2,cy), fill=(*colors[2],230), width=8)
        draw.polygon([(cx+length//2,cy),(cx+length//2-30,cy-22),(cx+length//2-30,cy+22)], fill=(*colors[2],230))
    elif overlay.kind in {"callout", "glass_card", "screen_label"} and overlay.text:
        f = font(int(42*width/1080), True)
        lines = _wrap(draw, overlay.text, f, int(width*0.54), max_lines=2)
        text_h = len(lines)*int(55*height/1920)
        panel=(cx-int(width*0.30),cy-text_h//2-30,cx+int(width*0.30),cy+text_h//2+30)
        draw.rounded_rectangle(panel,radius=28,fill=(8,12,20,int(165*local)),outline=(*colors[2],int(130*local)),width=3)
        _centered_multiline(draw,overlay.text,(cx,cy),int(width*0.54),int(42*width/1080),colors[3],max_lines=2)
    elif overlay.kind == "kinetic_word" and overlay.text:
        scale = 0.86 + 0.14 * ease_out_cubic(local)
        size = int(92 * width / 1080 * scale)
        words = overlay.text.upper()
        # Without fitting, a multi-word phrase renders wider than the frame. Wrapping
        # to two lines keeps the type large; shrinking is the last resort so a single
        # very long word still lands inside the frame.
        usable = int(width * 0.86)
        f = font(size, True)
        lines = _wrap(draw, words, f, usable, max_lines=2)
        while max(draw.textbbox((0,0),ln,font=f,stroke_width=3)[2] for ln in lines) > usable and size > 12:
            widest = max(draw.textbbox((0,0),ln,font=f,stroke_width=3)[2] for ln in lines)
            size = max(12, int(size * min(0.92, usable / max(1, widest))))
            f = font(size, True)
            lines = _wrap(draw, words, f, usable, max_lines=2)
        boxes = [draw.textbbox((0,0),ln,font=f,stroke_width=3) for ln in lines]
        line_h = max(b[3]-b[1] for b in boxes)
        tw = max(b[2]-b[0] for b in boxes)
        th = line_h*len(lines) + 10*(len(lines)-1)
        px, py = cx - tw//2, cy - th//2
        draw.rounded_rectangle((px-28, py-18, px+tw+28, py+th+24), radius=22, fill=(5,8,14,int(125*local)))
        for idx, ln in enumerate(lines):
            ly = cy - th//2 + line_h//2 + idx*(line_h+10)
            draw.text((cx,ly),ln,font=f,anchor="mm",fill=(*colors[3],int(255*local)),stroke_width=3,stroke_fill=(*colors[0],230))
        line_w=int(tw*local)
        draw.rounded_rectangle((cx-line_w//2,cy+th//2+18,cx+line_w//2,cy+th//2+26),radius=4,fill=(*colors[2],230))
    elif overlay.kind == "diagram":
        r=int(width*0.055)
        nodes=[(cx-int(width*0.18),cy),(cx,cy-int(height*0.06)),(cx+int(width*0.18),cy)]
        for i in range(2):
            ex=nodes[i][0]+(nodes[i+1][0]-nodes[i][0])*local
            ey=nodes[i][1]+(nodes[i+1][1]-nodes[i][1])*local
            draw.line((*nodes[i],ex,ey),fill=(*colors[2],190),width=5)
        for i,(x,y) in enumerate(nodes):
            reveal=ease_out_cubic(max(0,min(1,local*2-i*0.25)))
            rr=int(r*reveal)
            draw.ellipse((x-rr,y-rr,x+rr,y+rr),fill=(*colors[1],220),outline=(*colors[2],220),width=4)
    elif overlay.kind == "progress":
        w=int(width*0.54); h=max(8,int(height*0.007)); x0=cx-w//2
        draw.rounded_rectangle((x0,cy,x0+w,cy+h),radius=h//2,fill=(*colors[3],45))
        draw.rounded_rectangle((x0,cy,x0+int(w*local),cy+h),radius=h//2,fill=(*colors[2],230))
    elif overlay.kind == "counter" and overlay.text:
        size=int(72*width/1080); usable=int(width*0.86)
        f=font(size,True); box=draw.textbbox((0,0),overlay.text,font=f,stroke_width=2)
        while box[2]-box[0] > usable and size > 12:
            size=max(12,int(size*min(0.92,usable/max(1,box[2]-box[0]))))
            f=font(size,True); box=draw.textbbox((0,0),overlay.text,font=f,stroke_width=2)
        draw.text((cx,cy),overlay.text,font=f,anchor="mm",fill=(*colors[3],int(245*local)),stroke_width=2,stroke_fill=(*colors[0],220))
    elif overlay.kind == "particles":
        _draw_particles(draw,width,height,colors[2],progress*2.2,seed+71,count=int(8+overlay.intensity*22))


def render_dynamic_frame(shot: Shot, width: int, height: int, progress: float) -> Image.Image:
    progress = max(0.0, min(1.0, progress))
    colors = PALETTES.get(shot.grade, PALETTES["cinematic"])
    seed = _seed(shot)
    canvas = _gradient_background(width, height, colors, progress * 5, seed)
    draw = ImageDraw.Draw(canvas, "RGBA")
    _draw_grid(draw, width, height, colors[3], progress, alpha=18)
    _draw_particles(draw, width, height, colors[2], progress * 2.0, seed, count=24)
    if shot.source == VisualSource.kinetic_type:
        _draw_kinetic_type(canvas, shot, progress, colors)
    elif shot.source == VisualSource.ui_mockup:
        _draw_ui_mockup(canvas, shot, progress, colors)
    elif shot.source == VisualSource.split_screen:
        _draw_split_screen(canvas, shot, progress, colors)
    else:
        _draw_dynamic_diagram(canvas, shot, progress, colors, seed)
    draw = ImageDraw.Draw(canvas, "RGBA")
    for overlay in shot.overlays:
        _draw_overlay(draw, canvas, overlay, progress, colors, seed)
    # Restrained vignette, applied after all layers.
    yy, xx = np.mgrid[0:height, 0:width]
    dx = (xx - width / 2) / (width / 2)
    dy = (yy - height / 2) / (height / 2)
    vignette = np.clip((dx * dx + dy * dy - 0.35) * 45, 0, 50).astype(np.uint8)
    alpha = Image.fromarray(vignette, "L")
    black = Image.new("RGBA", (width, height), (0, 0, 0, 100))
    canvas = Image.composite(black, canvas, alpha)
    return canvas.convert("RGB")


def render_procedural_clip(shot: Shot, target: Path, duration: float, config: StudioConfig, *, proxy: bool = False) -> None:
    ffmpeg = which("ffmpeg")
    if not ffmpeg:
        raise PipelineError("ffmpeg is required")
    width = config.video.width if not proxy else min(config.video.width, 540)
    height = config.video.height if not proxy else min(config.video.height, 960)
    fps = config.video.fps if not proxy else min(config.video.fps, 24)
    ensure_dir(target.parent)
    command = [
        ffmpeg, "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{width}x{height}", "-r", str(fps), "-i", "-",
        "-an", "-c:v", "libx264", "-preset", "medium" if not proxy else "veryfast",
        "-crf", "16" if not proxy else "20", "-pix_fmt", "yuv420p",
        "-movflags", "+faststart", str(target),
    ]
    process = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    assert process.stdin is not None
    frames = max(1, int(math.ceil(duration * fps)))
    try:
        for index in range(frames):
            progress = index / max(1, frames - 1)
            image = render_dynamic_frame(shot, width, height, progress)
            process.stdin.write(np.asarray(image, dtype=np.uint8).tobytes())
        process.stdin.close()
        stderr = process.stderr.read().decode("utf-8", "replace") if process.stderr else ""
        code = process.wait()
        if code != 0:
            raise PipelineError(f"Procedural render failed for {shot.id}: {stderr[-4000:]}")
    finally:
        if process.poll() is None:
            process.kill()


def render_overlay_frame(shot: Shot, width: int, height: int, progress: float) -> Image.Image:
    """Transparent, composable editorial overlays for live footage and photos."""
    canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    colors = PALETTES.get(shot.grade, PALETTES["cinematic"])
    draw = ImageDraw.Draw(canvas, "RGBA")
    seed = _seed(shot)
    for overlay in shot.overlays:
        _draw_overlay(draw, canvas, overlay, progress, colors, seed)
    # First-frame pattern interrupt: one restrained edge-light sweep on critical shots.
    if shot.critical and progress < 0.35:
        x = int((-0.30 + progress * 3.4) * width)
        draw.polygon([(x-150,0),(x+20,0),(x+280,height),(x+90,height)], fill=(*colors[3],22))
    return canvas


def render_overlay_clip(shot: Shot, target: Path, duration: float, config: StudioConfig, *, proxy: bool = False) -> None:
    ffmpeg = which("ffmpeg")
    if not ffmpeg:
        raise PipelineError("ffmpeg is required")
    width = config.video.width if not proxy else min(config.video.width, 540)
    height = config.video.height if not proxy else min(config.video.height, 960)
    fps = config.video.fps if not proxy else min(config.video.fps, 24)
    ensure_dir(target.parent)
    command = [
        ffmpeg, "-y", "-f", "rawvideo", "-pix_fmt", "rgba",
        "-s", f"{width}x{height}", "-r", str(fps), "-i", "-",
        "-an", "-c:v", "qtrle", "-pix_fmt", "argb", str(target),
    ]
    process = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    assert process.stdin is not None
    frames = max(1, int(math.ceil(duration * fps)))
    try:
        for index in range(frames):
            progress = index / max(1, frames - 1)
            frame = render_overlay_frame(shot, width, height, progress)
            process.stdin.write(np.asarray(frame, dtype=np.uint8).tobytes())
        process.stdin.close()
        stderr = process.stderr.read().decode("utf-8", "replace") if process.stderr else ""
        code = process.wait()
        if code != 0:
            raise PipelineError(f"Overlay render failed for {shot.id}: {stderr[-4000:]}")
    finally:
        if process.poll() is None:
            process.kill()
