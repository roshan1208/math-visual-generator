"""moon_orbit_sun: PEEK_SHEET.jpg (the stop stills with frame 0 at feed size), FEED_360.jpg (the same stills at 360x640,
where the mute / text tests are judged) and FEED_ROW.jpg (frame 0 beside every finished reel's).
Stills come from build/peek/<t>.png (core/reel/render.py peek), else from build/overview.mp4 (render.py overview 4,
nearest quarter second), or with --video from the export.
   python sheets.py [--video | --draft]"""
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

VID = HERE / 'moon_orbit_sun_reel.mp4'
SHOTS = [(0.0, 'frame 0'), (0.5, '0.5 s wall surges'), (1.5, '1.5 s near miss'), (3.0, '3 s contact'), (5.0, '5 s chase'),
         (7.75, '7.5 s Earth under'), (10.0, '50% (10 s)'), (11.5, 'caught?'), (12.25, 'PAYOFF 12.0 s'), (13.5, 'crane-out'),
         (15.5, 'room to spare'), (17.0, 'hold'), (19.98, 'last frame'), (0.0, 'seam: frame 0')]


def still(t):
    if '--video' in sys.argv:
        out = B / f'v_{t:05.2f}.png'
        subprocess.run([FF, '-v', 'error', '-y', '-ss', f'{t:.3f}', '-i', str(VID), '-frames:v', '1', str(out)], check=True)
        return Image.open(out).convert('RGB')
    pk = B / 'peek' / f'{t:05.2f}.png'
    if pk.exists():
        return Image.open(pk).convert('RGB')
    ov = B / 'overview.mp4'
    q = min(round(t * 4) / 4, 19.75)
    out = B / 'ov' / f'{q:05.2f}.png'
    out.parent.mkdir(exist_ok=True)
    if not out.exists():
        subprocess.run([FF, '-v', 'error', '-y', '-i', str(ov), '-vf', f'select=eq(n\\,{int(round(q * 4))})', '-vsync', '0',
                        '-frames:v', '1', str(out)], check=True)
    return Image.open(out).convert('RGB')


def peek():
    w, h, cols = 270, 480, 7
    rows = (len(SHOTS) + cols - 1) // cols
    sheet = Image.new('RGB', (200 + cols * (w + 10) + 10, rows * (h + 40) + 20), (24, 24, 28))
    d = ImageDraw.Draw(sheet)
    f0 = still(0.0)
    sheet.paste(f0.resize((113, 200), Image.LANCZOS), (40, 60)); d.text((20, 20), 'feed size', font=F, fill=(230, 230, 230))
    for i, (t, lab) in enumerate(SHOTS):
        x, y = 200 + 10 + (i % cols) * (w + 10), 10 + (i // cols) * (h + 40)
        sheet.paste(still(t).resize((w, h), Image.LANCZOS), (x, y + 30))
        d.text((x, y + 4), lab, font=F, fill=(255, 210, 120) if 'PAYOFF' in lab else (230, 230, 230))
    sheet.save(B / 'PEEK_SHEET.jpg', quality=90)
    small = Image.new('RGB', (cols * 370 + 10, rows * 680 + 10), (24, 24, 28))
    for i, (t, lab) in enumerate(SHOTS):
        small.paste(still(t).resize((360, 640), Image.LANCZOS), (10 + (i % cols) * 370, 10 + (i // cols) * 680))
    small.save(B / 'FEED_360.jpg', quality=88)


def feed_row():
    reels = sorted(p for g in ('videos/*/reel*/*_reel.mp4', 'reels/*/*_reel.mp4') for p in ROOT.glob(g)
                   if '_v1' not in p.name and 'moon_orbit_sun' not in p.name)
    tiles = [('moon_orbit_sun (new)', still(0.0))]
    for p in reels:
        png = B / f'feed_{p.stem}.png'
        if not png.exists():
            subprocess.run([FF, '-v', 'error', '-y', '-i', str(p), '-frames:v', '1', str(png)])
        if png.exists():
            tiles.append((p.stem.replace('_reel', ''), Image.open(png).convert('RGB')))
    w, h, cols = 113, 200, 11
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * (w + 12) + 12, rows * (h + 34) + 12), (24, 24, 28))
    d = ImageDraw.Draw(sheet)
    small = ImageFont.truetype('C:/Windows/Fonts/ARLRDBD.TTF', 13)
    for i, (lab, im) in enumerate(tiles):
        x, y = 12 + (i % cols) * (w + 12), 12 + (i // cols) * (h + 34)
        sheet.paste(im.resize((w, h), Image.LANCZOS), (x, y))
        d.text((x, y + h + 4), lab[:18], font=small, fill=(255, 210, 120) if i == 0 else (220, 220, 220))
    sheet.save(B / 'FEED_ROW.jpg', quality=90)


DRAFT = [0.0, 0.5, 1.5, 2.5, 3.5, 5.0, 6.5, 7.5, 9.0, 10.0, 11.5, 12.15, 13.5, 15.5, 17.5, 19.98]


def draft():
    """DRAFT_SHEET.jpg: 16 frames of the 480p draft (with sound muxed), frame 0 to the last frame"""
    vid = B / 'preview_480p.mp4'
    w, h, cols = 270, 480, 8
    sheet = Image.new('RGB', (cols * (w + 10) + 10, 2 * (h + 40) + 10), (24, 24, 28))
    d = ImageDraw.Draw(sheet)
    for i, t in enumerate(DRAFT):
        out = B / f'd_{t:05.2f}.png'
        subprocess.run([FF, '-v', 'error', '-y', '-ss', f'{t:.3f}', '-i', str(vid), '-frames:v', '1', str(out)], check=True)
        x, y = 10 + (i % cols) * (w + 10), 10 + (i // cols) * (h + 40)
        sheet.paste(Image.open(out).convert('RGB').resize((w, h), Image.LANCZOS), (x, y + 30))
        lab = f'{t:.2f} s' + (' PAYOFF' if abs(t - 12.15) < 0.01 else ' frame 0' if t == 0 else ' last' if t > 19.9 else '')
        d.text((x, y + 4), lab, font=F, fill=(255, 210, 120) if 'PAYOFF' in lab else (230, 230, 230))
        out.unlink()
    sheet.save(B / 'DRAFT_SHEET.jpg', quality=90)


if __name__ == '__main__':
    if '--draft' in sys.argv:
        draft()
    else:
        peek(); feed_row()
