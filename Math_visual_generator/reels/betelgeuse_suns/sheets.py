"""betelgeuse_suns: PEEK_SHEET.jpg (the stop stills, with frame 0 at feed size) and FEED_ROW.jpg (frame 0 beside every
finished reel's). Before the draft the stills come from build/peek/*.png (core/reel/render.py peek); after the export
pass --mp4 to grab them from the reel itself. Also writes build/feed360/*.png: the stop stills at 360x640 (mute and
text tests are judged at feed size)."""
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

VID = HERE / 'betelgeuse_suns_reel.mp4'
SHOTS = [(0.0, 'frame 0'), (0.5, '0.5 s flare'), (1.5, '1.5 s BETELGEUSE'), (3.0, '3 s the Sun'), (6.0, '6 s Mercury'), (8.0, '8 s Venus'),
         (10.0, '50% (10 s) near Earth'), (12.0, 'PAYOFF 12.0 s'), (12.6, 'payoff +0.6'), (14.5, 'hold 446 M'), (17.6, 'Jupiter outside'),
         (19.98, 'last frame'), (0.0, 'seam: frame 0')]


def grab(t, out):
    if '--mp4' in sys.argv:
        subprocess.run([FF, '-v', 'error', '-y', '-ss', f'{t:.3f}', '-i', str(VID), '-frames:v', '1', str(out)], check=True)
        return Image.open(out).convert('RGB')
    return Image.open(B / 'peek' / f'{t:05.2f}.png').convert('RGB')


def peek():
    w, h = 270, 480
    cols = 7
    rows = (len(SHOTS) + cols - 1) // cols
    sheet = Image.new('RGB', (w * cols + (cols + 1) * 10 + 200, rows * (h + 40) + 30), (24, 24, 28))
    d = ImageDraw.Draw(sheet)
    f0 = grab(0.0, B / 'p_0.png')
    sheet.paste(f0.resize((113, 200), Image.LANCZOS), (20, 60)); d.text((20, 20), 'feed size', font=F, fill=(230, 230, 230))
    (B / 'feed360').mkdir(exist_ok=True)
    for i, (t, lab) in enumerate(SHOTS):
        x, y = 200 + 10 + (i % cols) * (w + 10), 10 + (i // cols) * (h + 40)
        im = grab(t, B / f'p_{i}.png')
        im.resize((360, 640), Image.LANCZOS).save(B / 'feed360' / f'{t:05.2f}.png')
        sheet.paste(im.resize((w, h), Image.LANCZOS), (x, y + 30))
        d.text((x, y + 4), lab, font=F, fill=(255, 210, 120) if 'PAYOFF' in lab else (230, 230, 230))
    sheet.save(B / 'PEEK_SHEET.jpg', quality=90)


def feed_row():
    reels = sorted(p for g in ('videos/*/reel*/*_reel.mp4', 'reels/*/*_reel.mp4') for p in ROOT.glob(g)
                   if '_v1' not in p.name and 'betelgeuse_suns' not in p.name)
    tiles = [('betelgeuse_suns (new)', grab(0.0, B / 'feed_new.png'))]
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


DRAFT = [(0.0, 'frame 0'), (0.5, '0.5 flare'), (1.5, '1.5 label'), (2.5, '2.5 tilt + flight'), (3.2, '3.2 the Sun'), (4.05, '4.0 swap'),
         (5.0, '5.0 growing'), (6.0, '6.0 Mercury'), (8.0, '8.0 Venus'), (10.0, '10.0 (50%) near Earth'), (11.5, '11.5 creep'),
         (12.05, 'PAYOFF 12.0 s'), (12.7, '12.7 Mars + surge'), (14.5, '14.5 hold'), (17.5, '17.5 Jupiter'), (19.98, 'last frame')]


def draft_sheet():
    """build/DRAFT_SHEET.jpg: 16 frames of the 480p draft with sound (preview_480p.mp4)"""
    vid = B / 'preview_480p.mp4'
    w, h, cols = 270, 480, 8
    sheet = Image.new('RGB', (cols * (w + 10) + 10, 2 * (h + 40) + 10), (24, 24, 28))
    d = ImageDraw.Draw(sheet)
    for i, (t, lab) in enumerate(DRAFT):
        out = B / f'd_{i}.png'
        subprocess.run([FF, '-v', 'error', '-y', '-ss', f'{t:.3f}', '-i', str(vid), '-frames:v', '1', str(out)], check=True)
        x, y = 10 + (i % cols) * (w + 10), 10 + (i // cols) * (h + 40)
        sheet.paste(Image.open(out).convert('RGB').resize((w, h), Image.LANCZOS), (x, y + 30))
        d.text((x, y + 4), lab, font=F, fill=(255, 210, 120) if 'PAYOFF' in lab else (230, 230, 230))
        out.unlink()
    sheet.save(B / 'DRAFT_SHEET.jpg', quality=90)


if __name__ == '__main__':
    if '--draft' in sys.argv:
        draft_sheet()
    else:
        peek(); feed_row()
