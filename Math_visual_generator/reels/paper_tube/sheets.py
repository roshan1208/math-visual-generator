"""paper_tube: PEEK_SHEET.jpg (the stop stills) and FEED_ROW.jpg (frame 0 beside every finished reel's).
Before the draft exists the stills come from build/peek/*.png (core/reel/render.py peek); after it, from the export.
   python sheets.py [peek|draft|hd]"""
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
B = HERE / 'build'
F = ImageFont.truetype('C:/Windows/Fonts/ARLRDBD.TTF', 22)
sys.path.insert(0, str(ROOT / 'core'))
from reel.checks import FF  # noqa: E402

SRC = sys.argv[1] if len(sys.argv) > 1 else 'peek'
VID = {'draft': B / 'preview_480p.mp4', 'hd': HERE / 'paper_tube_reel.mp4'}.get(SRC)
SHOTS = [(0.0, 'frame 0'), (0.5, '0.5 s turn'), (1.5, '1.5 s rolling'), (3.0, '3 s sleeve'), (5.0, '5.0 pour'), (7.75, '7.75 FULL'),
         (8.75, '8.75 lift (50%)'), (9.75, 'PAYOFF 9.75'), (10.5, '10.5 77%'), (12.25, '12.25 beside'), (15.25, 'last (4-fps overview)'), (0.0, 'seam: frame 0')]


def grab(t, out):
    if VID is None:
        png = B / 'peek' / f'{float(t):05.2f}.png'
        if not png.exists() and (B / 'overview.mp4').exists():   # stills pulled from the 4-fps overview (multi-still peek on angle can hang)
            png.parent.mkdir(exist_ok=True)
            subprocess.run([FF, '-v', 'error', '-y', '-i', str(B / 'overview.mp4'), '-vf', f"select='eq(n\\,{int(round(t * 4))})'",
                            '-frames:v', '1', str(png)], check=True)
        return Image.open(png).convert('RGB')
    subprocess.run([FF, '-v', 'error', '-y', '-ss', f'{t:.3f}', '-i', str(VID), '-frames:v', '1', str(out)], check=True)
    return Image.open(out).convert('RGB')


def peek():
    w, h = 270, 480
    cols = 7
    rows = (len(SHOTS) + cols - 1) // cols
    sheet = Image.new('RGB', (w * cols + (cols + 1) * 10 + 200, rows * (h + 40) + 30), (24, 24, 28))
    d = ImageDraw.Draw(sheet)
    f0 = grab(0.0, B / 'p_0.png')
    sheet.paste(f0.resize((113, 200), Image.LANCZOS), (20, 60)); d.text((20, 20), 'feed size', font=F, fill=(230, 230, 230))
    sheet.paste(f0.resize((180, 320), Image.LANCZOS), (10, 300)); d.text((10, 270), '360x640 /2', font=F, fill=(160, 160, 160))
    for i, (t, lab) in enumerate(SHOTS):
        x, y = 200 + 10 + (i % cols) * (w + 10), 10 + (i // cols) * (h + 40)
        sheet.paste(grab(t, B / f'p_{i}.png').resize((w, h), Image.LANCZOS), (x, y + 30))
        d.text((x, y + 4), lab, font=F, fill=(255, 210, 120) if 'PAYOFF' in lab else (230, 230, 230))
    sheet.save(B / 'PEEK_SHEET.jpg', quality=90)


def feed_row():
    reels = sorted(p for g in ('videos/*/reel*/*_reel.mp4', 'reels/*/*_reel.mp4') for p in ROOT.glob(g)
                   if '_v1' not in p.name and 'paper_tube' not in p.name)
    tiles = [('paper_tube (new)', grab(0.0, B / 'feed_new.png'))]
    for p in reels:
        png = B / f'feed_{p.stem}.png'
        if not png.exists():
            subprocess.run([FF, '-v', 'error', '-y', '-i', str(p), '-frames:v', '1', str(png)])
        if png.exists():
            tiles.append((p.stem.replace('_reel', ''), Image.open(png).convert('RGB')))
    w, h, cols = 113, 200, 10
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * (w + 12) + 12, rows * (h + 34) + 12), (24, 24, 28))
    d = ImageDraw.Draw(sheet)
    small = ImageFont.truetype('C:/Windows/Fonts/ARLRDBD.TTF', 13)
    for i, (lab, im) in enumerate(tiles):
        x, y = 12 + (i % cols) * (w + 12), 12 + (i // cols) * (h + 34)
        sheet.paste(im.resize((w, h), Image.LANCZOS), (x, y))
        d.text((x, y + h + 4), lab[:18], font=small, fill=(255, 210, 120) if i == 0 else (220, 220, 220))
    sheet.save(B / 'FEED_ROW.jpg', quality=90)


DRAFT = [(0.0, 'frame 0'), (0.5, '0.5'), (1.0, '1.0 roll'), (2.0, '2.0 tags'), (3.25, '3.25 sleeve'), (4.5, '4.5 pour'), (6.0, '6.0'),
         (7.5, '7.5 full'), (8.5, '8.5 lift'), (9.25, '9.25 slump'), (9.75, 'PAYOFF 9.75'), (10.5, '10.5'), (11.75, '11.75 place'),
         (13.0, '13.0'), (14.5, '14.5'), (15.45, 'last frame')]


def draft_sheet():
    w, h, cols = 270, 480, 8
    rows = (len(DRAFT) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * (w + 10) + 10, rows * (h + 40) + 10), (24, 24, 28))
    d = ImageDraw.Draw(sheet)
    for i, (t, lab) in enumerate(DRAFT):
        x, y = 10 + (i % cols) * (w + 10), 10 + (i // cols) * (h + 40)
        sheet.paste(grab(t, B / f'd_{i}.png').resize((w, h), Image.LANCZOS), (x, y + 30))
        d.text((x, y + 4), lab, font=F, fill=(255, 210, 120) if 'PAYOFF' in lab else (230, 230, 230))
    sheet.save(B / 'DRAFT_SHEET.jpg', quality=90)


if __name__ == '__main__':
    peek(); feed_row()
    if VID is not None:
        draft_sheet()
