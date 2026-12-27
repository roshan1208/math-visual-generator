"""betelgeuse_suns reel (REELS_PLANS #63, standalone winner sibling of orange_stack):
"Put Betelgeuse where the Sun is: does it swallow Earth?"
Orion in a real night sky; Betelgeuse flies down into the Sun's place in a true-scale inner solar system and grows on
the beats to its measured size (Joyce et al. 2020: 764 solar radii), swallowing Mercury, Venus, Earth (the payoff) and
Mars, and stopping short of Jupiter. The counter is the star's volume in Suns (R^3), labelled "by volume" (the
orange_stack honesty choice: solid balls would leave gaps).

Writes, from one timeline (so the star, camera, counter, header and sound can't drift apart):
  three/src/shots/data/betelgeuse_suns_tl.json   radius table (60 fps), camera scale keys, orbits, sky catalogue
  shots.json, frame.json, cuts.json, reel.json  (cuts.json + reel.json via core/spec.py timeline)
Run: python make_spec.py && python ../../core/spec.py . timeline"""
import json
import math
from pathlib import Path

import numpy as np
from scipy.interpolate import PchipInterpolator

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
OUT = ROOT / 'three/src/shots/data/betelgeuse_suns_tl.json'
FPS, DUR = 60, 20.0

AU_KM, RSUN_KM = 149_597_870.7, 695_700.0          # IAU 2012 au; IAU 2015 nominal solar radius
AU_RSUN = AU_KM / RSUN_KM                          # 215.032 solar radii per au
R_BETEL = 764.0                                    # Joyce et al. 2020 (ApJ 902, 63): 764 +116/-62 R_sun
R_RANGE = (640.0, 900.0)                           # the spread of published estimates the plan quotes
# semi-major axes (au, JPL approximate elements) and eccentricities: orbits drawn as circles at a
ORBITS = {'mercury': (0.387098, 0.205630), 'venus': (0.723332, 0.006772), 'earth': (1.000003, 0.016709),
          'mars': (1.523679, 0.093394), 'jupiter': (5.202887, 0.048386)}
# where each planet sits on its orbit (deg in the ecliptic plane; a composition choice, every one stays readable)
PHASE = {'mercury': 200.0, 'venus': 35.0, 'earth': 300.0, 'mars': 140.0, 'jupiter': 235.0}

EV = {'bet': 0.0, 'flare': 0.5, 'tilt': 2.0, 'swap': 4.0, 'mercury': 6.0, 'venus': 8.0, 'near': 10.0,
      'earth': 12.0, 'full': 13.5, 'pullout': 16.0, 'jupiter': 17.0}
PAYOFF = 'earth'

# star radius (R_sun) keys: each swallow lands exactly on its beat; a slow creep toward Earth (10-12 s), then the surge
R_KEYS = [(EV['swap'], 1.0), (EV['mercury'], ORBITS['mercury'][0] * AU_RSUN), (EV['venus'], ORBITS['venus'][0] * AU_RSUN),
          (EV['near'], 188.0), (EV['earth'], ORBITS['earth'][0] * AU_RSUN), (EV['full'], R_BETEL)]
# camera scale: design px per au at the star (a steady log pull-out; the orrery is framed so Mars fits at the swap,
# the full star fills ~78% of the width at the hold, Jupiter's orbit fits after the pull-out)
S_KEYS = [(0.0, 300.0), (EV['swap'], 300.0), (EV['earth'], 282.0), (EV['earth'] + 0.15, 272.0), (EV['full'] + 0.1, 118.0),
          (EV['pullout'], 112.0), (EV['jupiter'] + 0.5, 80.0), (DUR, 76.0)]

# Orion and neighbours, J2000 (Yale Bright Star Catalogue / SIMBAD): name, RA deg, Dec deg, V mag, B-V
SKY = [
    ('Betelgeuse', 88.7929, 7.4071, 0.50, 1.85), ('Rigel', 78.6345, -8.2016, 0.13, -0.03), ('Bellatrix', 81.2828, 6.3497, 1.64, -0.22),
    ('Mintaka', 83.0017, -0.2991, 2.23, -0.22), ('Alnilam', 84.0534, -1.2019, 1.69, -0.18), ('Alnitak', 85.1897, -1.9426, 1.77, -0.21),
    ('Saiph', 86.9391, -9.6696, 2.09, -0.17), ('Meissa', 83.7845, 9.9342, 3.33, -0.16), ('Hatysa', 83.8583, -5.9099, 2.77, -0.24),
    ('Eta Ori', 81.1192, -2.3971, 3.36, -0.17), ('Pi3 Ori', 72.4600, 6.9613, 3.19, 0.45), ('Pi4 Ori', 72.8015, 5.6051, 3.69, -0.17),
    ('Pi5 Ori', 73.5629, 2.4407, 3.72, -0.18), ('Pi2 Ori', 72.6530, 8.9002, 4.35, 0.01), ('Pi1 Ori', 73.7239, 10.1508, 4.65, 0.08),
    ('Pi6 Ori', 74.6371, 1.7140, 4.47, 1.40), ('Mu Ori', 90.5958, 9.6473, 4.12, 0.16), ('Nu Ori', 91.8930, 14.7685, 4.42, -0.17),
    ('Xi Ori', 92.9850, 14.2088, 4.48, -0.18), ('Chi1 Ori', 88.5958, 20.2762, 4.41, 0.59), ('Chi2 Ori', 90.9800, 20.1385, 4.63, 0.28),
    ('Phi1 Ori', 83.7052, 9.4896, 4.41, -0.16), ('Phi2 Ori', 84.2266, 9.2907, 4.09, 0.95), ('Sigma Ori', 84.6865, -2.6000, 3.81, -0.24),
    ('Tau Ori', 79.4017, -6.8444, 3.60, -0.11), ('Theta1 Ori', 83.8186, -5.3897, 5.13, 0.02), ('Omega Ori', 84.7965, 4.1214, 4.57, -0.10),
    ('Aldebaran', 68.9802, 16.5093, 0.86, 1.54), ('Sirius', 101.2872, -16.7161, -1.46, 0.00), ('Procyon', 114.8255, 5.2250, 0.34, 0.42),
    ('Lambda Lep', 79.8939, -13.1768, 4.29, -0.26),
]
FIGURE = [('Betelgeuse', 'Bellatrix'), ('Betelgeuse', 'Alnitak'), ('Bellatrix', 'Mintaka'), ('Mintaka', 'Alnilam'), ('Alnilam', 'Alnitak'),
          ('Alnitak', 'Saiph'), ('Mintaka', 'Rigel'), ('Betelgeuse', 'Meissa'), ('Meissa', 'Bellatrix'), ('Betelgeuse', 'Mu Ori'),
          ('Mu Ori', 'Xi Ori'), ('Xi Ori', 'Chi1 Ori'), ('Bellatrix', 'Pi3 Ori'), ('Pi3 Ori', 'Pi2 Ori'), ('Pi2 Ori', 'Pi1 Ori'),
          ('Pi3 Ori', 'Pi4 Ori'), ('Pi4 Ori', 'Pi5 Ori'), ('Pi5 Ori', 'Pi6 Ori')]


def radius_fn():
    kt = np.array([k[0] for k in R_KEYS]); kv = np.log(np.array([k[1] for k in R_KEYS]))
    f = PchipInterpolator(kt, kv)
    return lambda t: np.exp(f(np.clip(t, kt[0], kt[-1])))


def scale_fn():
    kt = np.array([k[0] for k in S_KEYS]); kv = np.log(np.array([k[1] for k in S_KEYS]))
    f = PchipInterpolator(kt, kv)
    return lambda t: np.exp(f(np.clip(t, kt[0], kt[-1])))


def fmt_suns(v):
    """the counter's text for a volume of v Suns"""
    if v < 1e6:
        return f'{int(round(v)):,}'
    if v < 1e7:
        return f'{v / 1e6:.2f} MILLION'
    if v < 1e8:
        return f'{v / 1e6:.1f} MILLION'
    return f'{v / 1e6:.0f} MILLION'


def crossing(Rf, a_rsun, lo, hi):
    """reel time the surface reaches radius a (bisection; R(t) is monotone)"""
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if Rf(mid) < a_rsun else (lo, mid)
    return (lo + hi) / 2


def main():
    Rf, Sf = radius_fn(), scale_fn()
    t = np.arange(int(round(EV['swap'] * FPS)), int(round(DUR * FPS)) + 1) / FPS
    R = np.round(Rf(t), 4)                         # the radius the hero draws (the counter counts the same numbers)
    t_mars = crossing(Rf, ORBITS['mars'][0] * AU_RSUN, EV['earth'], EV['full'])
    tl = {'ev': EV, 'dur': DUR, 'au_rsun': AU_RSUN, 'r_final': R_BETEL, 't_mars': round(t_mars, 4),
          'radius': [[round(a, 4), round(float(b), 4)] for a, b in zip(t, R)],
          's_keys': S_KEYS,
          'scale': [[round(a, 4), round(float(Sf(a)), 3)] for a in np.arange(0, int(DUR * FPS) + 1) / FPS],
          'orbits': {k: {'a': a, 'e': e, 'phase': PHASE[k]} for k, (a, e) in ORBITS.items()},
          'sky': [{'n': n, 'ra': ra, 'dec': de, 'v': v, 'bv': bv} for n, ra, de, v, bv in SKY],
          'figure': FIGURE}
    OUT.write_text(json.dumps(tl, separators=(',', ':')))
    print('wrote', OUT.name, OUT.stat().st_size // 1024, 'kB; Mars swallowed at', round(t_mars, 2), 's')

    # counter: the star's volume in Suns, ~15 updates a second while it grows, exact on each beat
    keys, last, last_t = [], None, -1.0
    beats = {EV[k] for k in ('swap', 'mercury', 'venus', 'near', 'earth', 'full')}
    for ti, ri in zip(t, R):
        txt = fmt_suns(ri ** 3)
        on_beat = any(abs(ti - b) < 1e-6 for b in beats)
        if txt != last and (ti - last_t >= 1 / 15 - 1e-6 or on_beat):
            keys.append([round(float(ti), 3), txt]); last, last_t = txt, ti
        elif on_beat and txt == last:
            keys.append([round(float(ti), 3), txt]); last_t = ti
    dedup = []
    for k in keys:
        if dedup and abs(dedup[-1][0] - k[0]) < 1e-6:
            dedup.pop()
        dedup.append(k)
    frame = {
        'header': [[0.0, 'PUT *BETELGEUSE*\nWHERE THE SUN IS?'], [EV['swap'], 'DOES IT\nSWALLOW *EARTH*?'],
                   [EV[PAYOFF], 'IT SWALLOWS\n*EARTH*!']],
        'counter': {'label': 'SUNS INSIDE', 'in': -1, 'out': DUR + 1, 'placeholder': '?', 'keys': dedup},
        'type': {'font': "'Agency FB', 'Bahnschrift Condensed', sans-serif", 'weight': 700, 'color': '#FFF1E6', 'accent': '#FF5A36',
                 'spacing': 4, 'plate': 'rgba(24,4,2,0.40)', 'entrance': 'drift'},
        'mark': True,
    }
    (HERE / 'frame.json').write_text(json.dumps(frame, indent=1))

    E = EV
    sound = {
        'tail': 0.8,
        'cuts': {
            'bet': [['logo_sting()', 0.9], ['tick(70, 1.3)', 0.22], ['bg_timpani(hz(35), 0.8)', 0.55], ['bg_cello(hz(47), 1.0)', 0.35]],
            'flare': [['tick(71, 1.4)', 0.24], ['glass_tone(hz(83), 2.0, 0.01)', 0.16], ['bg_red_flare(1)', 0.5]],
            'tilt': [['tick(72, 1.3)', 0.22], ['whoosh(2.0, 3, True)', 0.42], ['bg_timpani(hz(42), 0.6)', 0.4]],
            'swap': [['tick(73, 1.5)', 0.3], ['bg_timpani(hz(35), 1.1)', 0.8], ['bg_swallow(4, 1.3, 0.7)', 0.55], ['bg_red_flare(5)', 0.45]],
            'mercury': [['tick(74, 1.4)', 0.26], ['bg_timpani(hz(40), 0.9)', 0.6], ['bg_swallow(6, 1.15, 0.75)', 0.6]],
            'venus': [['tick(75, 1.4)', 0.26], ['bg_timpani(hz(38), 1.0)', 0.66], ['bg_swallow(7, 1.0, 0.85)', 0.66]],
            'near': [['tick(76, 1.4)', 0.26], ['held_breath(1.8, 8)', 0.42], ['bg_timpani(hz(35), 0.6)', 0.4]],
            'earth': [['tick(77, 1.5)', 0.3], ['logo_chime()', 0.85], ['drop_hit()', 0.8], ['bg_swallow(9, 0.8, 1.1)', 0.8], ['bg_timpani(hz(35), 1.4)', 0.9],
                      ['sub_drop(3.5)', 0.5], ['bell(hz(59), 4.0)', 0.26], ['bell(hz(63), 4.0)', 0.22, -0.2], ['bell(hz(66), 4.0)', 0.2, 0.2]],
            'full': [['tick(78, 1.3)', 0.22], ['bg_timpani(hz(47), 0.7)', 0.42], ['rumble(1.4, 10)', 0.3]],
            'pullout': [['tick(79, 1.3)', 0.22], ['whoosh(1.4, 11, False)', 0.36]],
            'jupiter': [['tick(80, 1.4)', 0.24], ['bell(hz(71), 3.0)', 0.2], ['glass_tone(hz(78), 2.4, 0.03)', 0.14]],
            '*': [],
        },
        'bed': [
            # red giant: a bowed low ostinato in B minor (quarters), turning to B major at the payoff
            {'sound': 'bg_cello(hz([47, 42, 47, 50, 47, 42, 45, 42][i % 8]), 0.62, 0.9)', 'every': ['0.0', f"{E['earth']} - 0.01", '0.5'],
             'gain': '0.20 + 0.10 * min(1, h / 12)', 'avoid_cuts': 0.03},
            {'sound': 'bg_cello(hz([35, 35, 42, 42][i % 4]), 2.1, 0.7)', 'every': ['0.0', f"{E['earth']} - 0.01", '2.0'], 'gain': 0.22},
            {'sound': 'bg_cello(hz([47, 51, 54, 51][i % 4]), 0.9, 0.9)', 'every': [f"{E['earth']} + 1.0", 'DUR + 0.2', '0.5'], 'gain': 0.24},
            {'sound': 'bg_cello(hz(35), 3.2, 0.7)', 'every': [f"{E['earth']} + 0.5", 'DUR + 0.2', '3.0'], 'gain': 0.3},
            {'sound': f"pad([47, 54, 59, 63, 66], {E['earth']}, LONG, LONG, 1400, 0.05)", 'at': 0, 'gain': 1.0},
            {'sound': f"bg_choir([59, 62, 66], {E['tilt']}, {E['earth']}, LONG, 0.05)", 'at': 0, 'gain': 1.0},
            {'sound': f"bg_choir([47, 59, 63, 66, 71], {E['earth']}, LONG, LONG, 0.12)", 'at': 0, 'gain': 1.0},
            {'add': f"drone(0, {E['earth']}, 35, None, LONG)"},
            {'sound': f"bg_timp_roll({E['earth'] - E['near']}, hz(35), 11)", 'at': E['near'], 'gain': 0.5},
            {'sound': f"riser({E['earth'] - E['near']}, 12, 0.7)", 'at': E['near'], 'gain': 0.28},
            {'sound': 'bg_swallow(13, 0.9, 0.6)', 'at': round(t_mars, 3), 'gain': 0.4},
            {'sound': 'bg_red_flare(14)', 'at': f"{E['earth']} + 0.6", 'gain': 0.3},
            {'sound': 'glass_tone(hz([71, 75, 78, 83][i % 4]), 2.2, 0.08)', 'every': [f"{E['full']} + 0.5", 'DUR - 0.6', '1.0'],
             'gain': 0.09, 'pan': '0.35 * ((i % 2) * 2 - 1)'},
        ],
        'master': {'a_reverb': [1.6, 0.14], 'b_reverb': [2.8, 0.24], 'a_drive': 1.15, 'b_drive': 1.2},
    }
    events = sorted([[v, k] for k, v in EV.items()])
    spec = {
        'name': 'betelgeuse_suns_reel', 'kind': 'reel', 'look': 'red_giant',
        'about': 'Put Betelgeuse where the Sun is: does it swallow Earth? Orion in the real night sky; Betelgeuse flies into the '
                 "Sun's place in a true-scale inner solar system and grows to 764 solar radii (Joyce et al. 2020; estimates vary), "
                 'swallowing Mercury, Venus, Earth (payoff) and Mars, stopping short of Jupiter. Counter = volume in Suns (R^3). '
                 'REELS_PLANS #63, standalone.',
        'dur': DUR, 'bpm': 120.0, 'design': [1080, 1920], 'bg': '#070102',
        'beat_source': 'own 120 BPM grid (no trend sound)',
        'events': events, 'payoff': PAYOFF, 'ranges': {}, 'vars': {}, 'hero_props': {},
        'remotion_flags': {'concurrency': '2', 'scale': '2', 'gl': 'angle'},
        'shots': [{'template': 'hero:betelgeuse_suns_reel', 'custom': 'three/src/shots/betelgeuse_suns_reel.tsx',
                   'note': 'Orion sky (real positions) -> Betelgeuse flies into the Sun\'s place -> grows on the beats over true-scale orbits; '
                           'boiling convection-cell shader, limb darkening; planets enlarged and labelled', 'params': {}}],
        'sound': sound,
    }
    (HERE / 'shots.json').write_text(json.dumps(spec, indent=1))
    # reel.json + cuts.json (core/spec.py timeline), then the safe-zone exemptions preflight reads from reel.json:
    # right strip 700-1500 px: the star's corona and Jupiter's orbit run off the edge while the star is big (scenery);
    # 0-2.5 s: Orion's legs (Rigel with its spikes, Saiph) sit in the bottom band (sky scenery, no text)
    import sys
    sys.path.insert(0, str(ROOT / 'core'))
    import spec as kitspec
    kitspec.timeline(HERE)
    rc = json.loads((HERE / 'reel.json').read_text())
    rc.update(safe_scenery=[[700, 1500]], safe_floor=[[0.0, 2.5]])
    (HERE / 'reel.json').write_text(json.dumps(rc, indent=1) + '\n')
    print('wrote shots.json, frame.json;', len(dedup), 'counter keys; final', dedup[-1])


if __name__ == '__main__':
    main()
