"""Vertical 1080x1920 trailer (a YouTube Short that sends viewers to the full video).

Layout, top to bottom:
- the hook title in big type (the Shorts UI covers the top ~200 px, so the title sits below that);
- the landscape video, full width, graded like the final;
- big word-timed captions below it;
- a blurred, darkened copy of the video filling the background.
The last ~2 s add a "full video" card. The audio is the final mix (voice, music, SFX) for the same stretch.

script.json (optional):
  "trailer": {"start": 0, "end": 52.3, "title": "Why do wheels spin *backwards*?"}
Without it, the trailer runs from 0 to the first question asked between 25 and 58 s (a cliffhanger), or else to the
last sentence end before 58 s, and the title is script.json's "title".

Layouts (script.json "trailer": {"layout": ...}, set by identity.py; default "stack", the layout above):
"poster" puts the video in an accent frame on its own palette and grid; "under" puts the video at the top with the
title and captions below it. The end card's words differ per layout.

Usage: python core/trailer.py videos/<name> [--layout stack|poster|under] [--out path.mp4]
       ->  videos/<name>/<name>_vertical.mp4 (or --out, for previews that mustn't replace a finished trailer)
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
from narrate import is_number  # noqa: E402

W, H = 1080, 1920
VID_H = 608                     # 1920x1080 scaled to 1080 wide
FONT = "C:/Windows/Fonts/seguibl.ttf"
# Layouts rotate per video (identity.py assigns script.json "trailer.layout") so the channel's Shorts don't all look
# alike. Safe zones: the Shorts UI covers the top ~200 px, the bottom ~380 px and the right-hand buttons (x > ~950
# from y ~1000 down). vid_y: top of the video; title: box (x0, y0, x1, y1); cap_y: caption centre.
LAYOUTS = {
    "stack": {"vid_y": 700, "title": (70, 250, 1010, 650), "cap_y": 1480, "bg": "blur", "end": "FULL VIDEO"},
    "poster": {"vid_y": 760, "title": (70, 250, 1010, 690), "cap_y": 1490, "bg": "palette", "end": "WATCH IT ALL"},
    "under": {"vid_y": 250, "title": (70, 930, 930, 1250), "cap_y": 1390, "bg": "blur", "end": "FULL STORY"},
}


def ffmpeg() -> str:
    import imageio_ffmpeg

    return imageio_ffmpeg.get_ffmpeg_exe()


def words_of(narr: dict) -> list[dict]:
    """Narration words, with the script's punctuation put back (cards break on it, the cut ends on a question)."""
    out = []
    for p in narr["phrases"]:
        toks = re.sub(r"\[\d*\.?\d+\]", "", p.get("text", "")).replace("*", "").split()
        same = len(toks) == len(p["words"])
        for i, w in enumerate(p["words"]):
            out.append(dict(w, text=toks[i] if same else w["text"]))
    return out


def pick_range(words: list[dict], total: float) -> tuple[float, float]:
    qs = [w["end"] for w in words if w["text"].rstrip().endswith("?") and 25 <= w["end"] <= 58]
    if qs:
        return 0.0, qs[0] + 0.6  # the hook's big question: a cliffhanger
    ends = [w["end"] for w in words if re.search(r"[.!?]$", w["text"].rstrip()) and w["end"] <= min(58, total)]
    return 0.0, (ends[-1] + 0.6) if ends else min(55.0, total)


def bgr(hex_: str) -> str:
    h = hex_.lstrip("#")
    return f"{h[4:6]}{h[2:4]}{h[0:2]}".upper()


def ass_time(t: float) -> str:
    t = max(t, 0)
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


BOLD_FILES = {"verdana": "verdanab.ttf", "segoe ui semibold": "seguisb.ttf", "segoe ui": "segoeuib.ttf",
              "arial": "arialbd.ttf", "tahoma": "tahomabd.ttf", "trebuchet ms": "trebucbd.ttf"}


def card_width(text: str, font: str) -> float:
    """Approximate rendered width at size 88 (bold, plus outline), measured with the font's bold file."""
    path = Path("C:/Windows/Fonts") / BOLD_FILES.get(font.lower(), "")
    f = ImageFont.truetype(str(path) if path.is_file() else FONT, 88)
    return ImageDraw.Draw(Image.new("L", (1, 1))).textlength(text, font=f) + 10


def captions(words, t0, t1, cap: dict, path: Path, cap_y: int):
    """Big 1-3 word cards, the spoken word highlighted, numbers in num_color."""
    font = cap.get("font", "Segoe UI Semibold")
    color, hi = cap.get("color", "#FFFFFF"), cap.get("highlight", "#FFB13B")
    numc = cap.get("num_color", hi)
    head = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\n\n[V4+ Styles]\n"
            "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
            "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, "
            "MarginR, MarginV, Encoding\n"
            f"Style: Cap,{font},88,&H00{bgr(color)},&H00{bgr(color)},&H00101014,&H80000000,1,0,0,0,100,100,0,0,1,5,2,"
            f"5,60,60,0,1\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
    ws = [w for w in words if t0 <= w["start"] < t1]
    cards, cur = [], []
    for w in ws:  # break on 3 words, a long gap, or a sentence end
        if cur and (len(cur) == 3 or w["start"] - cur[-1]["end"] > 0.45):
            cards.append(cur)
            cur = []
        cur.append(w)
        if re.search(r"[.!?,]$", w["text"]):
            cards.append(cur)
            cur = []
    if cur:
        cards.append(cur)
    lines = []
    for i, card in enumerate(cards):
        end_card = cards[i + 1][0]["start"] if i + 1 < len(cards) else card[-1]["end"] + 0.4
        for j, w in enumerate(card):
            a = w["start"]
            b = card[j + 1]["start"] if j + 1 < len(card) else end_card
            parts = []
            for k, x in enumerate(card):
                txt = x["text"].upper()
                c = numc if is_number(x["text"]) else (hi if k == j else color)
                parts.append(f"{{\\c&H{bgr(c)}&}}{txt}")
            # WrapStyle 2 never wraps: shrink a card that would overflow (wide Verdana caps). libass draws ~0.8x PIL width.
            fs = min(88, int(88 * 1180 / max(1.0, card_width(" ".join(x["text"].upper() for x in card), font))))
            pos = f"{{\\an5\\pos(540,{cap_y})\\fs{fs}}}"
            lines.append(f"Dialogue: 0,{ass_time(a - t0)},{ass_time(min(b, t1) - t0)},Cap,,0,0,0,,{pos}{' '.join(parts)}")
    path.write_text(head + "\n".join(lines) + "\n", encoding="utf-8")


def background_png(pal: dict, path: Path):
    """The poster layout's ground: the video's own background colour, its grid, and a soft vignette."""
    bg = pal.get("BG", "#0B0E14")
    img = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(img)
    for x in range(30, W, 90):
        d.line([(x, 0), (x, H)], fill=pal.get("GRID", bg), width=2)
    for y in range(0, H, 90):
        d.line([(0, y), (W, y)], fill=pal.get("GRID", bg), width=2)
    shade = Image.new("L", (W, H), 0)
    ImageDraw.Draw(shade).ellipse([-W * 0.4, -H * 0.15, W * 1.4, H * 1.15], fill=255)
    from PIL import ImageFilter
    shade = shade.filter(ImageFilter.GaussianBlur(160))
    img = Image.composite(img, Image.new("RGB", (W, H), "#000000"), shade.point(lambda v: 90 + v * 165 // 255))
    img.save(path)


def overlay_png(title: str, accent: str, path: Path, L: dict, end_card: bool = False):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    vid_y = L["vid_y"]
    if end_card:
        f = ImageFont.truetype(FONT, 78)
        msg = L["end"]
        tri = 56  # the play triangle is drawn: the font has no ▶ glyph
        tw = d.textlength(msg, font=f) + 30 + tri
        x, y = (W - tw) / 2, vid_y + VID_H / 2 - 50
        d.rounded_rectangle([x - 40, y - 20, x + tw + 40, y + 110], radius=30, fill=(10, 10, 14, 215))
        d.text((x, y), msg, font=f, fill=accent)
        tx, ty = x + tw - tri, y + 18
        d.polygon([(tx, ty), (tx, ty + tri), (tx + tri * 0.87, ty + tri / 2)], fill=accent)
        img.save(path)
        return
    if "*" not in title:  # no accent marked: highlight the numbers, the thing the viewer can't believe
        title = " ".join(f"*{w}*" if re.search(r"\d", w) else w for w in title.split())
    words = re.findall(r"\*[^*]+\*|\S+", title)
    if L["bg"] == "palette":  # a thin accent frame: the video sits on the page like a print
        d.rectangle([0, vid_y - 6, W - 1, vid_y + VID_H + 5], outline=accent, width=6)
    x0, y0, x1, y1 = L["title"]
    for size in range(124, 40, -4):
        f = ImageFont.truetype(FONT, size)
        lines, line = [], []
        for w in words:  # greedy wrap
            test = " ".join(x.strip("*") for x in line + [w])
            if line and d.textlength(test, font=f) > x1 - x0:
                lines.append(line)
                line = [w]
            else:
                line.append(w)
        lines.append(line)
        lh = size * 1.12
        if len(lines) * lh <= y1 - y0:
            break
    top = y0 + (y1 - y0 - len(lines) * lh) / 2
    for i, line in enumerate(lines):
        tw = d.textlength(" ".join(x.strip("*") for x in line), font=f)
        x = x0 + (x1 - x0 - tw) / 2
        for w in line:
            txt = w.strip("*") + " "
            col = accent if w.startswith("*") else "#FFFFFF"
            d.text((x, top + i * lh), txt, font=f, fill=col, stroke_width=max(2, size // 22), stroke_fill=(10, 10, 14))
            x += d.textlength(txt, font=f)
    img.save(path)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    args = sys.argv[1:]
    opt = {k: args[args.index(k) + 1] for k in ("--layout", "--out") if k in args}
    vd = Path(args[0]).resolve()
    build = vd / "build"
    script = json.loads((vd / "script.json").read_text(encoding="utf-8"))
    narr = json.loads((build / "narration.json").read_text(encoding="utf-8"))
    words = words_of(narr)
    tr = script.get("trailer", {})
    t0, t1 = (tr["start"], tr["end"]) if "end" in tr else pick_range(words, narr["end"])
    t0 = tr.get("start", t0)
    dur = t1 - t0
    title = tr.get("title", script.get("title", vd.name))
    cap = script.get("captions", {})
    accent = cap.get("highlight", script.get("style", {}).get("palette", {}).get("AMBER", "#FFB13B"))
    final = vd / script["output"]
    silent = build / "render" / "silent.mp4"
    tmp = build / "trailer"
    tmp.mkdir(exist_ok=True)
    L = LAYOUTS[opt.get("--layout", tr.get("layout", "stack"))]
    vid_y = L["vid_y"]
    captions(words, t0, t1, cap, tmp / "captions_v.ass", L["cap_y"])
    overlay_png(title, accent, tmp / "title.png", L)
    overlay_png(title, accent, tmp / "end.png", L, end_card=True)
    background_png(script.get("style", {}).get("palette", {}), tmp / "bg.png")
    gr = {"bloom": 0.55, "threshold": 0.38, "vignette": 0.5, "grain": 4, "eq": ""}
    gr.update(script.get("grade", {}))
    eq = f"{gr['eq']}," if gr["eq"] else ""
    fonts_dir = "../fonts"
    fc = (
        "[0:v]format=gbrp,split=3[base][hi][bgsrc];"
        f"[hi]curves=all='0/0 {gr['threshold']}/0 1/1',scale=480:270,gblur=sigma=7,scale=1920:1080[glow];"
        f"[base][glow]blend=all_mode=screen:all_opacity={gr['bloom']},vignette=angle={gr['vignette']},{eq}"
        f"format=yuv420p,scale={W}:{VID_H}[fg];"
        + (f"[bgsrc]format=yuv420p,scale=-2:{H},crop={W}:{H},gblur=sigma=40,eq=brightness=-0.22:saturation=0.8[bg];"
           if L["bg"] == "blur" else "[bgsrc]nullsink;[4:v]format=yuv420p[bg];")
        + f"[bg][fg]overlay=0:{vid_y}:shortest=1[v1];"
        "[v1][2:v]overlay=0:0[v2];"
        f"[v2][3:v]overlay=0:0:enable='gte(t,{dur - 2.2:.2f})'[v3];"
        f"[v3]subtitles=captions_v.ass:fontsdir={fonts_dir},format=yuv420p[vout];"
        f"[1:a]afade=t=in:d=0.05,afade=t=out:st={dur - 0.7:.2f}:d=0.7[a]"
    )
    out = Path(opt["--out"]).resolve() if "--out" in opt else vd / f"{vd.name}_vertical.mp4"
    cmd = [ffmpeg(), "-y", "-v", "error",
           "-ss", f"{t0:.3f}", "-t", f"{dur:.3f}", "-i", str(silent),
           "-ss", f"{t0:.3f}", "-t", f"{dur:.3f}", "-i", str(final),
           # -framerate: a looped image defaults to 25 fps, and as the overlay's main input it sets the output rate
           "-i", "title.png", "-i", "end.png", "-loop", "1", "-framerate", "60", "-i", "bg.png",
           "-filter_complex", fc, "-map", "[vout]", "-map", "[a]",
           "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-t", f"{dur:.3f}", "-movflags", "+faststart", str(out)]
    subprocess.run(cmd, check=True, cwd=tmp)  # subtitles= wants a relative path on Windows
    print(f"wrote {out.name}: {t0:.1f}–{t1:.1f}s ({dur:.0f}s), title '{title}'")


if __name__ == "__main__":
    main()
