"""plane_treadmill: PEEK_SHEET.jpg (the stop stills) and FEED_ROW.jpg (frame 0 beside every finished reel's frame 0).
Source: the export if it exists, else the draft, else the 4 fps overview (STOP 1)."""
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

VID = next(p for p in (HERE / 'plane_treadmill_reel.mp4', B / 'preview_480p.mp4', B / 'overview.mp4') if p.exists())
LAST = 19.75 if VID.name == 'overview.mp4' else 19.983


def grab(t, out):
    subprocess.run([FF, '-v', 'error', '-y', '-ss', f'{t:.3f}', '-i', str(VID), '-frames:v', '1', str(out)], check=True)
    return Image.open(out).convert('RGB')


def peek():
    shots = [(0.0, 'frame 0'), (0.5, '0.5 s setup'), (1.5, '1.5 s'), (3.0, '3 s wash'), (4.5, '4.5 s dial'), (6.5, 'alongside'),
             (8.5, 'wheel pass'), (10.0, '50% (10 s) rear'), (13.0, 'lift-off'), (14.5, 'PAYOFF (+0.5 s)'), (15.0, 'hold'),
             (17.0, 'why'), (18.75, 'hold'), (LAST, 'last frame'), (0.0, 'seam: frame 0')]
    w, h = 270, 480
    sheet = Image.new('RGB', (w * 8 + 9 * 10 + 200, 2 * (h + 40) + 30), (24, 24, 28))
    d = ImageDraw.Draw(sheet)
    f0 = grab(0.0, B / 'p_0.png')
    sheet.paste(f0.resize((113, 200), Image.LANCZOS), (20, 60)); d.text((20, 20), 'feed size', font=F, fill=(230, 230, 230))
    for i, (t, lab) in enumerate(shots):
        x, y = 200 + 10 + (i % 8) * (w + 10), 10 + (i // 8) * (h + 40)
        sheet.paste(grab(t, B / f'p_{i}.png').resize((w, h), Image.LANCZOS), (x, y + 30))
        d.text((x, y + 4), lab, font=F, fill=(255, 210, 120) if 'PAYOFF' in lab else (230, 230, 230))
    sheet.save(B / 'PEEK_SHEET.jpg', quality=90)


def feed_row():
    reels = sorted(p for g in ('videos/*/reel*/*_reel.mp4', 'reels/*/*_reel.mp4') for p in ROOT.glob(g)
                   if '_v1' not in p.name and 'plane_treadmill' not in p.name)
    tiles = [('plane_treadmill (new)', grab(0.0, B / 'feed_new.png'))]
    for p in reels:
        png = B / f'feed_{p.stem}.png'
        if not png.exists():
            subprocess.run([FF, '-v', 'error', '-y', '-i', str(p), '-frames:v', '1', str(png)])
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


if __name__ == '__main__':
    peek(); feed_row()
