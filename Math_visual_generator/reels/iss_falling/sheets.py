"""iss_falling: PEEK_SHEET.jpg (stills for the user's stop) and FEED_ROW.jpg (frame 0 beside every finished reel's)."""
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

def peek():
    shots = [('00.00', 'frame 0'), ('00.50', '0.5 s thud'), ('01.50', '1.5 s chips'), ('03.00', '3 s cut'), ('03.60', '3.6 s climb'),
             ('08.00', '8 s'), ('11.00', '50% (11 s)'), ('12.40', 'arrives 12.4 s'), ('13.00', 'PAYOFF 13.0 s'), ('14.20', 'hold 14.2 s'),
             ('16.20', 'pull-out 16.2 s'), ('18.20', 'why 18.2 s'), ('19.60', 'push-in 19.6 s'), ('20.30', 'ISS 20.3 s'), ('21.98', 'last frame'), ('00.00', 'seam: frame 0')]
    w, h = 270, 480
    sheet = Image.new('RGB', (w * 8 + 9 * 10 + 200, 2 * (h + 40) + 30), (24, 24, 28))
    d = ImageDraw.Draw(sheet)
    feed = Image.open(B / 'peek' / '00.00.png').convert('RGB').resize((113, 200), Image.LANCZOS)
    sheet.paste(feed, (20, 60)); d.text((20, 20), 'feed size', font=F, fill=(230, 230, 230))
    for i, (n, lab) in enumerate(shots):
        x, y = 200 + 10 + (i % 8) * (w + 10), 10 + (i // 8) * (h + 40)
        sheet.paste(Image.open(B / 'peek' / f'{n}.png').convert('RGB').resize((w, h), Image.LANCZOS), (x, y + 30))
        d.text((x, y + 4), lab, font=F, fill=(255, 210, 120) if 'PAYOFF' in lab else (230, 230, 230))
    sheet.save(B / 'PEEK_SHEET.jpg', quality=90)

def feed_row():
    reels = sorted(p for g in ('videos/*/reel*/*_reel.mp4', 'reels/*/*_reel.mp4') for p in ROOT.glob(g)
                   if '_v1' not in p.name and 'iss_falling' not in p.name)
    tiles = [('iss_falling (new)', Image.open(B / 'peek' / '00.00.png').convert('RGB'))]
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
