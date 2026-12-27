"""jump_space: PEEK_SHEET.jpg (the stop stills, from the export) and FEED_ROW.jpg (frame 0 beside every finished reel's)."""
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

VID = HERE / 'jump_space_reel.mp4'


def grab(t, out):
    subprocess.run([FF, '-v', 'error', '-y', '-ss', f'{t:.3f}', '-i', str(VID), '-frames:v', '1', str(out)], check=True)
    return Image.open(out).convert('RGB')


def peek():
    shots = [(0.0, 'frame 0'), (0.5, '0.5 s take-off'), (1.5, '1.5 s Moon 2.8 m'), (3.0, '3 s Ceres'), (4.2, 'Ceres 16 m'), (5.8, 'Deimos + Mars'),
             (7.8, 'ESCAPED? 2.4 km'), (9.0, 'falling back'), (10.0, '50% (10 s) Bennu'), (12.5, 'Bennu below'), (14.1, 'PAYOFF 14.0 s'),
             (15.5, 'hold'), (17.5, 'why'), (19.98, 'last frame'), (0.0, 'seam: frame 0')]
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
                   if '_v1' not in p.name and 'jump_space' not in p.name)
    tiles = [('jump_space (new)', grab(0.0, B / 'feed_new.png'))]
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
