"""penny_double: PEEK_SHEET.jpg (the stop stills + frame 0 at feed size) and FEED_ROW.jpg (frame 0 beside every finished
reel's). Before the draft the stills come from build/peek/<t>.png (core/reel/render.py peek); after it, from the video.
   python sheets.py [peek | feed | both]   (default both)"""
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

VID = HERE / 'penny_double_reel.mp4'
if not VID.exists():
    VID = B / 'preview_480p.mp4'
STOPS = [(0.0, 'frame 0'), (0.5, '0.5 s'), (1.5, '1.5 s'), (3.0, '3 s'), (4.2, 'day 8: one stack'), (7.2, 'day 15: block'),
         (8.6, 'day 20: $5,242'), (10.0, '50% (10 s) spill'), (11.6, 'day 25'), (12.8, 'day 27: full, loses'), (13.9, 'day 28 burst'),
         (15.0, 'PAYOFF 15.0 s'), (15.8, 'ride up'), (17.0, 'hold: orbit'), (17.8, 'why line'), (19.98, 'last frame')]


def grab(t, out):
    png = B / 'peek' / f'{t:05.2f}.png'
    if png.exists() and not VID.exists():
        return Image.open(png).convert('RGB')
    subprocess.run([FF, '-v', 'error', '-y', '-ss', f'{t:.3f}', '-i', str(VID), '-frames:v', '1', str(out)], check=True)
    return Image.open(out).convert('RGB')


def peek():
    w, h = 270, 480
    cols = 8
    rows = (len(STOPS) + 1 + cols - 1) // cols
    sheet = Image.new('RGB', (cols * (w + 10) + 10 + 390, rows * (h + 40) + 20), (24, 24, 28))
    d = ImageDraw.Draw(sheet)
    f0 = grab(0.0, B / 'p_0.png')
    sheet.paste(f0.resize((360, 640), Image.LANCZOS), (cols * (w + 10) + 20, 40))
    d.text((cols * (w + 10) + 20, 10), 'frame 0 at 360x640 (mute/text test)', font=F, fill=(230, 230, 230))
    sheet.paste(f0.resize((113, 200), Image.LANCZOS), (cols * (w + 10) + 20, 720))
    d.text((cols * (w + 10) + 140, 720), 'feed size', font=F, fill=(230, 230, 230))
    for i, (t, lab) in enumerate(STOPS + [(0.0, 'seam: frame 0 again')]):
        x, y = 10 + (i % cols) * (w + 10), 10 + (i // cols) * (h + 40)
        sheet.paste(grab(t, B / f'p_{i}.png').resize((w, h), Image.LANCZOS), (x, y + 30))
        d.text((x, y + 4), lab, font=F, fill=(255, 210, 120) if 'PAYOFF' in lab else (230, 230, 230))
    sheet.save(B / 'PEEK_SHEET.jpg', quality=90)


def feed_row():
    reels = sorted(p for g in ('videos/*/reel*/*_reel.mp4', 'reels/*/*_reel.mp4') for p in ROOT.glob(g)
                   if '_v1' not in p.name and 'penny_double' not in p.name)
    tiles = [('penny_double (new)', grab(0.0, B / 'feed_new.png'))]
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


def draft_sheet():
    """16 frames from the muxed draft (frame 0, the build, the payoff, the hold, the last frame) -> DRAFT_SHEET.jpg"""
    ts = [0.0, 1.0, 2.0, 3.5, 4.5, 6.0, 7.5, 8.6, 10.0, 11.5, 12.8, 13.9, 15.0, 15.8, 17.6, 19.98]
    w, h, cols = 270, 480, 8
    sheet = Image.new('RGB', (cols * (w + 10) + 10, 2 * (h + 40) + 10), (24, 24, 28))
    d = ImageDraw.Draw(sheet)
    for i, t in enumerate(ts):
        x, y = 10 + (i % cols) * (w + 10), 10 + (i // cols) * (h + 40)
        out = B / f'd_{i}.png'
        subprocess.run([FF, '-v', 'error', '-y', '-ss', f'{t:.3f}', '-i', str(VID), '-frames:v', '1', str(out)], check=True)
        sheet.paste(Image.open(out).convert('RGB').resize((w, h), Image.LANCZOS), (x, y + 30))
        d.text((x, y + 4), f'{t:.2f} s' + ('  PAYOFF' if t == 15.0 else ''), font=F, fill=(255, 210, 120) if t == 15.0 else (230, 230, 230))
        out.unlink()
    sheet.save(B / 'DRAFT_SHEET.jpg', quality=90)


if __name__ == '__main__':
    what = sys.argv[1] if len(sys.argv) > 1 else 'both'
    if what in ('peek', 'both'):
        peek()
    if what in ('feed', 'both'):
        feed_row()
    if what == 'draft':
        draft_sheet()
