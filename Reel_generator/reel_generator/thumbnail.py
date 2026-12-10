"""Cover image for a finished short: a frame from final.mp4 + the hook text."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from reel_generator.script_gen import Script

FRAME_AT = 2.0  # seconds in; past the intro build, near the first visual peak
PALETTE_ACCENT = "#00E5FF"
FONT_FILE = Path("assets/fonts/Montserrat-Bold.ttf")


def generate_thumbnail(script: Script, final_path: Path, config: dict, run_id: str) -> Path:
    from moviepy import VideoFileClip

    out = Path(config["pipeline"]["output_dir"]) / run_id / "thumbnail.png"
    clip = VideoFileClip(str(final_path))
    try:
        frame = Image.fromarray(clip.get_frame(min(FRAME_AT, clip.duration / 2))).convert("RGB")
    finally:
        clip.close()

    w, h = frame.size
    # Darken the top third so hook text stays legible over any visual.
    shade = Image.new("RGBA", (w, h // 2), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    for y in range(h // 2):
        sd.line([(0, y), (w, y)], fill=(0, 0, 0, int(190 * (1 - y / (h // 2)))))
    frame = frame.convert("RGBA")
    frame.alpha_composite(shade, (0, 0))

    draw = ImageDraw.Draw(frame)
    font = ImageFont.truetype(str(FONT_FILE), 78) if FONT_FILE.exists() else ImageFont.load_default(110)
    lines = _wrap(script.hook_text.upper(), draw, font, int(w * 0.86))
    y = int(h * 0.04)
    for line in lines:
        x = (w - draw.textlength(line, font=font)) / 2
        draw.text((x, y), line, font=font, fill="white", stroke_width=8, stroke_fill="black")
        y += int(font.size * 1.2)
    draw.rectangle([int(w * 0.1), y + 10, int(w * 0.9), y + 22], fill=PALETTE_ACCENT)

    out.parent.mkdir(parents=True, exist_ok=True)
    frame.convert("RGB").save(out)
    return out


def _wrap(text: str, draw, font, max_width: int) -> list[str]:
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if cur and draw.textlength(trial, font=font) > max_width:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    return lines + ([cur] if cur else [])
