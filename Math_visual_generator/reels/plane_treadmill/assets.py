"""plane_treadmill assets -> three/public/pt_*:
  pt_env.hdr        Poly Haven 'Noon Grass' (Greg Zaal, CC0) 2k HDR: image-based light and reflections
  pt_sky.jpg        the same panorama's tonemapped 8k JPG: the sky, the tree line and the far field behind the 3D set
  pt_belt_c.png     conveyor rubber albedo (procedural): 1.4 m of belt along u, its full 7 m width along v; chevron cleats
  pt_belt_n.png     its normal map (cleats raised 15 mm, transverse ribs, rubber grain); pt_belt_r.png roughness (G)
  pt_tread_n.png    tyre tread normal map (procedural)
  pt_hangar_n.png   corrugated sheet normal map (procedural)
Sources are recorded in credits.json. Run: python assets.py"""
import shutil
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).parent
PUB = HERE.parents[1] / 'three' / 'public'
REAL = HERE / 'real'
BELT_W, BELT_P = 7.0, 1.4            # m: belt width, texture period along the belt (two chevrons of 0.7 m)


def noise(shape, seed, scales=((1, 0.5), (4, 0.3), (16, 0.2))):
    r = np.random.default_rng(seed)
    out = np.zeros(shape)
    for s, a in scales:
        g = r.normal(0, 1, (max(2, shape[0] // s), max(2, shape[1] // s)))
        out += a * np.array(Image.fromarray(g.astype(np.float32)).resize((shape[1], shape[0]), Image.BICUBIC))
    return out


def belt():
    """Black ribbed conveyor rubber: dense raised V cleats (15 mm) whose apex leads down-belt (-x), fine transverse ribs
    between them, worn shinier cleat tops (roughness map), dusty margins."""
    nu, nv = 512, 2560                                     # u: along the belt (x), v: across (z)
    x = (np.arange(nu) + 0.5) / nu * BELT_P
    z = ((np.arange(nv) + 0.5) / nv - 0.5) * BELT_W
    X, Z = np.meshgrid(x, z, indexing='xy')                # (nv, nu)
    az = np.abs(Z)
    pitch = 0.35
    ph = np.mod(X - 0.32 * az, pitch)
    d = np.minimum(ph, pitch - ph)
    inside = (az < 3.05) * np.clip((3.05 - az) / 0.04, 0, 1)
    cleat = np.clip(1 - (d / 0.03) ** 2, 0, 1) ** 0.6 * inside
    rib = (0.5 + 0.5 * np.cos(2 * np.pi * X / 0.035)) ** 4 * inside * (1 - cleat)
    grain = noise((nv, nu), 3, ((2, 0.4), (8, 0.35), (32, 0.25)))
    height = 15e-3 * cleat + 1.2e-3 * rib + 0.25e-3 * grain
    edge = np.clip((az - 3.15) / 0.1, 0, 1)
    wear = noise((nv, nu), 7, ((4, 0.6), (64, 0.4)))
    alb = 0.024 + 0.006 * grain + 0.022 * cleat * (0.6 + 0.4 * wear) + 0.035 * edge + 0.006 * wear
    rgb = np.stack([alb * 1.0, alb * 1.0, alb * 1.02], -1)
    Image.fromarray((np.clip(rgb, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).save(PUB / 'pt_belt_c.png')
    rough = np.clip(0.93 - 0.42 * cleat * (0.7 + 0.3 * wear) - 0.1 * rib - 0.1 * edge, 0.3, 1)
    Image.fromarray((np.stack([np.ones_like(rough), rough, np.zeros_like(rough)], -1) * 255).astype(np.uint8)).save(PUB / 'pt_belt_r.png')
    du, dv = BELT_P / nu, BELT_W / nv
    gx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) / (2 * du)
    gz = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) / (2 * dv)
    n = np.stack([-gx, -gz, np.ones_like(gx)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    Image.fromarray(((n * 0.5 + 0.5) * 255).astype(np.uint8)).save(PUB / 'pt_belt_n.png')


def tread():
    """Tyre normal map for a TorusGeometry (u around the wheel, v around the tube; v = 0 / 1 is the tread crown):
    three circumferential grooves and 56 transverse sipes on the crown, a smooth sidewall with one moulded ring."""
    nu, nv = 2048, 256
    u = np.arange(nu) / nu
    v = np.arange(nv) / nv
    U, V = np.meshgrid(u, v, indexing='xy')
    cv = np.minimum(V, 1 - V)                              # distance from the crown (in tube turns)
    crown = cv < 0.13
    grooves = sum(np.exp(-((cv - c) / 0.008) ** 2) for c in (0.0, 0.055, 0.105))
    sipe = (np.abs(np.mod(U * 56 + cv * 3, 1) - 0.5) < 0.06) * (cv > 0.012) * crown
    ring = np.exp(-((cv - 0.21) / 0.006) ** 2)
    h = -1.0 * grooves * crown - 0.7 * sipe + 0.4 * ring
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 6
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 6
    nn = np.stack([-gx, -gy, np.ones_like(gx)], -1)
    nn /= np.linalg.norm(nn, axis=-1, keepdims=True)
    Image.fromarray(((nn * 0.5 + 0.5) * 255).astype(np.uint8)).save(PUB / 'pt_tread_n.png')


def hangar():
    n = 512
    x = np.arange(n) / n
    h = 0.5 + 0.5 * np.sin(x * 2 * np.pi * 16)            # 16 corrugations per tile
    g = np.gradient(h) * 6
    nn = np.stack([-g, np.zeros_like(g), np.ones_like(g)], -1)
    nn /= np.linalg.norm(nn, axis=-1, keepdims=True)
    img = np.repeat(nn[None], n, 0)
    Image.fromarray(((img * 0.5 + 0.5) * 255).astype(np.uint8)).save(PUB / 'pt_hangar_n.png')


def main():
    shutil.copy(REAL / 'noon_grass_2k.hdr', PUB / 'pt_env.hdr')
    Image.MAX_IMAGE_PIXELS = None
    Image.open(REAL / 'noon_grass_tonemapped.jpg').convert('RGB').save(PUB / 'pt_sky.jpg', quality=93)
    belt()
    tread()
    hangar()
    for f in ('pt_env.hdr', 'pt_sky.jpg', 'pt_belt_c.png', 'pt_belt_n.png', 'pt_belt_r.png', 'pt_tread_n.png', 'pt_hangar_n.png'):
        print(f, (PUB / f).stat().st_size // 1024, 'kB')


if __name__ == '__main__':
    main()
