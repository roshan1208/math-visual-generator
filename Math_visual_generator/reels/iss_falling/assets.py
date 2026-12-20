"""iss_falling: prepare the reel's files in three/public (prefix if_). Sources and licences: credits.json.

- if_photo.jpg       NASA ISS038-E-029068 (an apple floating at the Cupola window), unaltered, full size
- if_lawn.jpg        Pexels 16630713 (Martin Banov), downsized to 2000x3000
- if_modis.jpg       NASA MODIS true colour, 21 Mar 2023, 12-38 N, 94-60 W: Terra, with Aqua filling Terra's swath gaps
- if_modis_mask.png  where the patch has data (feathered), so the globe map shows through the remaining gaps and edges
- if_apple/          Poly Haven food_apple_01 glTF (textures downsized to 2k)
- if_iss.glb         NASA 3D Resources "International Space Station (ISS) (B)"
"""
import json
import shutil
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

Image.MAX_IMAGE_PIXELS = None
HERE = Path(__file__).parent
SRC, REAL = HERE / 'assets' / 'src', HERE / 'real'
PUB = HERE.parents[1] / 'three' / 'public'


def modis():
    t = np.asarray(Image.open(SRC / 'modis_Terra_20230321.jpg').convert('RGB')).astype(np.float32)
    a = np.asarray(Image.open(SRC / 'modis_Aqua_20230321.jpg').convert('RGB')).astype(np.float32)
    gap_t = t.sum(axis=2) < 12
    gap_a = a.sum(axis=2) < 12
    # Terra's gap: Aqua (2.5 h later) where it has data; a soft seam so the two passes' clouds don't cut hard
    wt = Image.fromarray((~gap_t * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(9)).filter(ImageFilter.GaussianBlur(14))
    wt = np.asarray(wt).astype(np.float32)[..., None] / 255
    out = t * wt + a * (1 - wt)
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(PUB / 'if_modis.jpg', quality=93)
    have = ~(gap_t & gap_a)
    m = Image.fromarray((have * 255).astype(np.uint8)).resize((1020, 780), Image.BILINEAR)
    m = m.filter(ImageFilter.MinFilter(5))
    # fade to zero over the outer ~4% so the patch melts into the globe map
    mm = np.asarray(m).astype(np.float32) / 255
    h, w = mm.shape
    yy, xx = np.mgrid[0:h, 0:w]
    edge = np.minimum.reduce([xx, w - 1 - xx, yy, h - 1 - yy]).astype(np.float32)
    mm *= np.clip(edge / 40.0, 0, 1)
    Image.fromarray((mm * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3)).save(PUB / 'if_modis_mask.png')


def apple():
    d = PUB / 'if_apple'
    (d / 'textures').mkdir(parents=True, exist_ok=True)
    g = json.loads((SRC / 'apple' / 'food_apple_01_4k.gltf').read_text())
    for im in g['images']:
        src = SRC / 'apple' / im['uri']
        name = Path(im['uri']).name.replace('_4k', '_2k')
        Image.open(src).resize((2048, 2048), Image.LANCZOS).save(d / 'textures' / name, quality=92)
        im['uri'] = f'textures/{name}'
    shutil.copy(SRC / 'apple' / 'food_apple_01.bin', d / 'food_apple_01.bin')
    (d / 'apple.gltf').write_text(json.dumps(g))


def main():
    shutil.copy(REAL / 'iss038e029068.jpg', PUB / 'if_photo.jpg')
    Image.open(REAL / 'lawn_16630713.jpg').convert('RGB').resize((2000, 3000), Image.LANCZOS).save(PUB / 'if_lawn.jpg', quality=92)
    shutil.copy(SRC / 'iss_B.glb', PUB / 'if_iss.glb')
    modis()
    apple()
    print('ok')


if __name__ == '__main__':
    main()
