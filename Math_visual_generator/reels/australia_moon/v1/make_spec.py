"""australia_moon reel (REELS_PLANS #62, standalone): "Is the Moon wider than Australia?"
A true-scale Moon is lowered onto a true-scale globe, country by country: the UK (swamped), India (the Moon is wider),
then Australia (Australia is wider: room to spare on both sides).

Writes, from one timeline (so camera, Moon, counter, header and sound can't drift apart):
  three/src/shots/data/australia_moon_tl.json   per-frame camera site / roll / zoom and the Moon's height, sweeps, constants
  shots.json, frame.json                          the spec and the signature frame
Run: python bake.py && python make_spec.py"""
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
GEO = json.loads((ROOT / 'three/src/shots/data/australia_moon.json').read_text())
OUT = ROOT / 'three/src/shots/data/australia_moon_tl.json'
FPS, DUR = 60, 20.0
R, RM = GEO['R'], GEO['moon_km'] / 2
# camera: a long lens far above the site, so the Moon's height barely changes its size (verify.py measures it)
D = 300_000.0            # km from the ground site to the camera
S0 = 0.2                 # px per km on the ground at zoom 1 (design px, 1080 wide)
AIM_X = 495.0            # the site (the W-E line's middle) on screen: the middle of the safe band
AIM_TEST, Z_TEST = 1250.0, 0.80   # tests: the line low in the band, the Moon hanging above-north of it
AIM_PAY, Z_PAY = 1080.0, 1.10     # the payoff: pushed in, the Moon resting on the line
G_UK, AIM_UK, Z_UK, SIDE_UK = 600.0, 1130.0, 0.95, 5_200.0   # the UK test: a closer camera; the Moon skids in low from the east
G_IN, SIDE_IN, AIM_IN = 3_000.0, 4_600.0, 1215.0   # (the line a little higher: the resting Moon clears the bottom band)            # India: hung west, off the frame's left edge, then swung in
G_HIGH = 5_900.0         # km the Moon hangs back along the sunbeam from its resting place (it slides down the beam into its own shadow)

EV = {'bet': 0.0, 'measure': 0.5, 'uk': 2.0, 'uk_drop': 2.5, 'uk_land': 3.0, 'india': 5.0, 'india_drop': 5.5, 'india_land': 6.0,
      'aus': 8.0, 'lower': 9.5, 'payoff': 12.0, 'spare': 14.5, 'lift': 17.0, 'retract': 18.5}
SWEEP = {'moon1': (0.5, 1.3), 'uk': (2.0, 2.5), 'india': (5.0, 5.5), 'australia': (8.0, 9.0), 'moon2': (14.5, 15.3)}
POSTS = {'moon1': (0.5, 1.9), 'uk': (2.0, 4.3), 'india': (5.0, 7.3), 'australia': (8.0, EV['retract']), 'moon2': (14.5, EV['retract'])}
LABEL = {'uk': 'THE UK', 'india': 'INDIA', 'australia': 'AUSTRALIA'}


def unit(lat, lon):
    la, lo = math.radians(lat), math.radians(lon)
    return np.array([math.cos(la) * math.cos(lo), math.sin(la), -math.cos(la) * math.sin(lo)])


def frame_at(m):
    """local east and north tangents at site m"""
    north = np.array([0.0, 1.0, 0.0]) - m * m[1]; north /= np.linalg.norm(north)
    east = np.cross(north, m)
    return east, north


def view(key):
    c = GEO['countries'][key]
    m = unit(*c['site'])
    east, north = frame_at(m)
    d = unit(*c['east']) - unit(*c['west'])
    return m, math.atan2(d @ north, d @ east)          # roll: the W-E line runs level across the screen


def slerp(a, b, u):
    w = math.acos(max(-1.0, min(1.0, float(a @ b))))
    if w < 1e-9:
        return a
    return (math.sin((1 - u) * w) * a + math.sin(u * w) * b) / math.sin(w)


ease = lambda x: (lambda t: t * t * (3 - 2 * t))(min(1.0, max(0.0, x)))
ease5 = lambda x: (lambda t: t * t * t * (t * (6 * t - 15) + 10))(min(1.0, max(0.0, x)))


def drift(m, phi, a_deg):
    """a slow pan of the site along the screen's horizontal (the globe turning under the lens)"""
    east, north = frame_at(m)
    right = math.cos(phi) * east + math.sin(phi) * north
    a = math.radians(a_deg)
    m2 = m * math.cos(a) + right * math.sin(a)
    return m2 / np.linalg.norm(m2)


V = {k: view(k) for k in ('uk', 'india', 'australia')}
TRAVEL = [(1.3, 2.0, 'australia', 'uk'), (4.3, 5.0, 'uk', 'india'), (7.3, 8.0, 'india', 'australia')]


def zoom_aim(t):
    """zoom and the site's screen height per phase: the UK close and pushing in (a low camera), India high and pulling back"""
    L = lambda x, y, u: x + (y - x) * u
    if t < 1.3:
        return Z_TEST, AIM_TEST
    if t < 2.0:
        u = ease5((t - 1.3) / 0.7); return L(Z_TEST, Z_UK, u), L(AIM_TEST, AIM_UK, u)
    if t < 4.3:
        return Z_UK + 0.10 * ease((t - 2.0) / 2.3), AIM_UK
    if t < 5.0:
        u = ease5((t - 4.3) / 0.7); return L(Z_UK + 0.10, Z_TEST, u), L(AIM_UK, AIM_IN, u)
    if t < 7.3:
        return Z_TEST - 0.06 * ease((t - 5.0) / 2.3), AIM_IN
    if t < 8.0:
        u = ease5((t - 7.3) / 0.7); return L(Z_TEST - 0.06, Z_TEST, u), L(AIM_IN, AIM_TEST, u)
    u = ease5((t - EV['lower']) / (EV['payoff'] - EV['lower'])) - ease5((t - EV['lift']) / (19.5 - EV['lift']))
    return Z_TEST + (Z_PAY - Z_TEST) * u, AIM_TEST + (AIM_PAY - AIM_TEST) * u


def cam_at(t):
    """(site unit vector, roll, zoom, the site's screen height) at reel time t"""
    z, ay = zoom_aim(t)
    for a, b, f, g in TRAVEL:
        if a <= t < b:
            u = ease5((t - a) / (b - a))
            (m0, p0), (m1, p1) = state_hold(f, a), state_hold(g, b)
            return slerp(m0, m1, u), p0 + (p1 - p0) * u, z - 0.05 * math.sin(math.pi * u), ay
    key = 'australia' if t < 1.3 or t >= 8.0 else 'uk' if t < 4.3 else 'india'
    return (*state_hold(key, t), z, ay)


def state_hold(key, t):
    """a held country view with its slow drift; Australia's drift returns to zero at the end (frame 0 = last frame)"""
    m, phi = V[key]
    if key == 'australia':
        if t < 1.3:
            a = -0.35 * ease(t / 1.3)
        elif t < EV['lift']:
            a = 0.35 - 0.7 * ease((t - 8.0) / 9.0)
        else:
            a = -0.35 + 0.35 * ease((t - EV['lift']) / (DUR - EV['lift']))
        if t >= 1.3 and t < 2.0:
            a = -0.35
        return drift(m, phi, a), phi
    a = 0.25 * ease((t - {'uk': 2.0, 'india': 5.0}[key]) / 2.3) - 0.12
    return drift(m, phi, a), phi


def g_at(t):
    """km the Moon hangs back up the sunbeam from its resting place on the site"""
    bob = 350 * math.sin(2 * math.pi * t / 2.5)              # period divides the reel: seamless at the loop
    if t < 1.3:
        return G_HIGH + bob
    if t < EV['uk']:                                          # carried to the UK, coming down closer
        u = ease5((t - 1.3) / 0.7); return (G_HIGH + bob) * (1 - u) + G_UK * u
    if t < EV['uk_drop']:
        return G_UK
    if t < 4.0:                                               # the UK: a low skid in from the east, a bounce
        u = clamp((t - EV['uk_drop']) / (EV['uk_land'] - EV['uk_drop']))
        return G_UK * (1 - u) + (bounce(t - EV['uk_land'], 90) if t > EV['uk_land'] else 0)
    if t < 4.6:                                               # lifted and swung out west for the trip to India
        return G_IN * ease((t - 4.0) / 0.6)
    if t < EV['india_drop']:
        return G_IN
    if t < 7.0:                                               # India: it arcs in sideways from off-frame left
        u = clamp((t - EV['india_drop']) / (EV['india_land'] - EV['india_drop']))
        return G_IN * (1 - u) ** 2 + (bounce(t - EV['india_land'], 50) if t > EV['india_land'] else 0)
    if t < EV['lower']:
        return (G_HIGH + bob) * ease((t - 7.0) / 0.7)
    if t < 11.0:                                             # the slow lowering: down to 1,400 km
        return 1400 + (G_HIGH + bob - 1400) * (1 - ease5((t - EV['lower']) / 1.5))
    if t < 11.5:                                             # it hesitates just above
        return 1400 - 400 * ease((t - 11.0) / 0.5)
    if t < EV['payoff']:
        u = (t - 11.5) / 0.5
        return 1000 * (1 - u * u)                           # and settles, accelerating into contact on the beat
    if t < EV['lift']:
        return bounce(t - EV['payoff'], 50)
    u = ease5((t - EV['lift']) / (19.5 - EV['lift']))
    return (G_HIGH + bob) * u


def side_at(t):
    """km the Moon sits west (-) of the site along the screen's horizontal: India's sideways entry"""
    if 1.3 <= t < EV['uk']:                                   # carried out east during the trip to the UK
        return SIDE_UK * ease((t - 1.3) / 0.7)
    if EV['uk'] <= t < EV['uk_drop']:
        return SIDE_UK
    if EV['uk_drop'] <= t < EV['uk_land']:
        u = (t - EV['uk_drop']) / (EV['uk_land'] - EV['uk_drop'])
        return SIDE_UK * (1 - u) ** 2                        # a skid that slows as it arrives
    if 4.0 <= t < 4.6:
        return -SIDE_IN * ease((t - 4.0) / 0.6)
    if 4.6 <= t < EV['india_drop']:
        return -SIDE_IN
    if EV['india_drop'] <= t < EV['india_land']:
        u = (t - EV['india_drop']) / (EV['india_land'] - EV['india_drop'])
        return -SIDE_IN * (1 - u) ** 3                       # fast in, easing to rest
    return 0.0


clamp = lambda x: min(1.0, max(0.0, x))


def bounce(q, amp=40.0):
    return amp * abs(math.sin(q * 14)) * math.exp(-q * 9)


def sweep_u(name, t):
    a, b = SWEEP[name]
    return min(1.0, max(0.0, (t - a) / (b - a))) ** 0.85


def km(x):
    return f"{int(x + 0.5):,} km"


def main():
    ts = np.arange(int(DUR * FPS) + 1) / FPS
    frames = []
    for t in ts:
        m, phi, z, ay = cam_at(float(t))
        east, north = frame_at(m)
        right = math.cos(phi) * east + math.sin(phi) * north
        up = np.cross(m, right)
        frames.append([round(float(t), 4), *[round(float(x), 7) for x in m], *[round(float(x), 7) for x in up], round(z, 5), round(g_at(float(t)), 2), round(ay, 2), round(side_at(float(t)), 2)])
    tl = {'ev': EV, 'dur': DUR, 'fps': FPS, 'R': R, 'RM': RM, 'D': D, 'S0': S0, 'AIM_X': AIM_X, 'G_HIGH': G_HIGH, 'SUN': [0.06, 0.36, 0.93],
          'sweep': SWEEP, 'posts': POSTS, 'frames': frames}
    OUT.write_text(json.dumps(tl, separators=(',', ':')))
    print('wrote', OUT, OUT.stat().st_size // 1024, 'kB')

    # counter: the width climbs as the measuring line sweeps (about 15 changes a second, the exact value at the end)
    widths = {'moon1': GEO['moon_km'], 'moon2': GEO['moon_km'], **{k: GEO['countries'][k]['width_km'] for k in V}}
    names = {'moon1': 'THE MOON', 'moon2': 'THE MOON', **LABEL}
    keys = []
    for s, (a, b) in SWEEP.items():
        for t in np.arange(a, b, 1 / 15):
            keys.append([round(float(t), 3), km(widths[s] * sweep_u(s, float(t))), names[s]])
        keys.append([b, km(widths[s]), names[s]])
    keys.sort(key=lambda k: k[0])
    frame = {
        'header': [[0.0, 'IS THE MOON WIDER\nTHAN AUSTRALIA?'], [EV['payoff'], '*AUSTRALIA*\nIS WIDER!']],
        'counter': {'label': 'THE MOON', 'in': EV['measure'], 'out': EV['retract'], 'keys': keys},
        'chips': {'items': ['THE MOON', 'AUSTRALIA'], 'in': 0.25, 'hide': [[1.9, 11.6]], 'win': 1, 'win_at': EV['payoff'], 'out': EV['retract']},
        'type': {'font': "'Palatino Linotype', 'Book Antiqua', serif", 'weight': 700, 'color': '#FFF6E6', 'accent': '#F2A65A',
                 'spacing': -2, 'plate': 'rgba(8,22,40,0.45)', 'entrance': 'wipe'},
        'mark': True,
    }
    (HERE / 'frame.json').write_text(json.dumps(frame, indent=1), encoding='utf-8')

    E = EV
    # outback bed in D: didgeridoo drone, clapsticks on the beat, a kalimba motif that climbs a step per country
    motif = [62, 65, 69, 67, 65, 62, 60, 62]                  # D minor pentatonic
    sound = {
        'tail': 0.8,
        'cuts': {
            'bet': [['logo_sting()', 0.9], ['clapstick(1, 1.0, 1.2)', 0.5], ['moon_thud(1, 0.5)', 0.35]],
            'measure': [['zipper(0.8, 40, 0.8, 1.7, 2)', 0.45], ['clapstick(2)', 0.3]],
            'uk': [['whoosh(0.7, 3, False)', 0.4], ['zipper(0.5, 22, 0.9, 1.4, 3)', 0.45], ['kalimba(hz(74), 1.2)', 0.35]],
            'uk_drop': [['whoosh(0.5, 4, False)', 0.55, 0.55], ['zipper(0.45, 26, 1.3, 0.8, 4)', 0.3, 0.4], ['clapstick(4)', 0.3]],
            'uk_land': [['moon_thud(5, 0.9)', 0.9], ['kick(5, 0.8)', 0.4], ['clapstick(15, 0.85, 1.0)', 0.4]],
            'india': [['whoosh(0.7, 6, False)', 0.4], ['zipper(0.5, 30, 0.9, 1.6, 6)', 0.45], ['kalimba(hz(76), 1.2)', 0.35]],
            'india_drop': [['whoosh(0.5, 7, False)', 0.55, -0.55], ['clapstick(7)', 0.3]],
            'india_land': [['moon_thud(8, 1.0)', 0.95], ['kick(8, 0.9)', 0.45], ['clapstick(16, 0.8, 1.0)', 0.4]],
            'aus': [['whoosh(0.7, 9, False)', 0.45], ['zipper(1.0, 52, 0.9, 1.9, 9)', 0.5], ['kalimba(hz(78), 1.4)', 0.4]],
            'lower': [['held_breath(2.4, 10)', 0.35], ['clapstick(10, 0.9)', 0.3]],
            'payoff': [['logo_chime()', 0.9], ['moon_thud(11, 1.3)', 0.9], ['drop_hit()', 0.75], ['bell(hz(62), 4.0)', 0.28],
                       ['bell(hz(66), 4.0)', 0.22, -0.2], ['bell(hz(69), 4.0)', 0.22, 0.2]],
            'spare': [['zipper(0.8, 40, 0.8, 1.7, 12)', 0.4], ['kalimba(hz(81), 2.0)', 0.3]],
            'lift': [['whoosh(2.0, 13, True)', 0.35], ['kalimba(hz(74), 2.0)', 0.22]],
            'retract': [['clapstick(14, 1.1)', 0.3], ['kalimba(hz(69), 2.0)', 0.2]],
            '*': [],
        },
        'bed': [
            {'sound': "didge(payoff + 0.4, hz(38), 1, 2.0)", 'at': 0, 'gain': 0.55},
            {'sound': "didge(DUR - payoff + 1.0, hz(38), 2, 1.0, 0.6)", 'at': 'payoff', 'gain': 0.4},
            {'sound': 'clapstick(100 + i, 1.0 + 0.04 * (i % 2), 0.8 + 0.2 * (i % 4 == 0))', 'every': ['0.5', 'payoff - 0.01', '0.5'],
             'gain': 0.2, 'pan': '0.25 * ((i % 2) * 2 - 1)', 'avoid_cuts': 0.03},
            {'sound': 'clapstick(200 + i, 1.05, 0.7)', 'every': ['payoff + 1.0', 'DUR - 0.4', '1.0'], 'gain': 0.12},
            {'sound': f"kalimba(hz({motif}[i % 8] + (0 if h < uk else 2 if h < india else 5 if h < aus else 7)), 0.9, 0.9)",
             'every': ['0.5', 'lower - 0.01', '0.25'], 'gain': '0.05 + 0.025 * (i % 2 == 0)', 'pan': '0.3 * ((i % 2) * 2 - 1)'},
            {'sound': 'kalimba(hz([62, 66, 69, 74, 78, 81, 78, 74][i % 8]), 1.6, 0.8)', 'every': ['payoff + 0.25', 'DUR - 0.5', '0.25'],
             'gain': '0.06 + 0.02 * (i % 4 == 0)', 'pan': '0.35 * np.sin(i * 1.3)'},
            {'sound': 'pad([38, 50, 53, 57], 0.0, payoff, payoff + 0.6, 800, 0.03)', 'at': 0, 'gain': 1.0},
            {'sound': 'pad([38, 50, 54, 57, 62, 66], payoff, LONG, LONG, 1600, 0.06)', 'at': 0, 'gain': 1.0},
            {'sound': 'riser(2.5, 3, 0.9)', 'at': 'payoff - 2.5', 'gain': 0.35},
            {'sound': 'whoosh(0.6, 20, True)', 'at': 4.0, 'gain': 0.3, 'pan': -0.5},
            {'sound': 'sub_drop(3.0)', 'at': 'payoff', 'gain': 0.45},
        ],
        'master': {'a_reverb': [1.2, 0.12], 'b_reverb': [2.2, 0.2], 'a_drive': 1.2, 'b_drive': 1.2},
    }
    events = sorted([[v, k] for k, v in EV.items()])
    spec = {
        'name': 'australia_moon_reel', 'kind': 'reel', 'look': 'outback_orbit',
        'about': 'Is the Moon wider than Australia? A true-scale Moon (3,474.8 km) lowered onto a true-scale globe: the UK (695 km W-E, '
                 'swamped), India (2,963 km, the Moon is wider), Australia (3,995 km Steep Point to Cape Byron: Australia is wider). '
                 'Geography: bake.py. REELS_PLANS #62, standalone (winner sibling of planets_gap).',
        'dur': DUR, 'bpm': 120.0, 'design': [1080, 1920], 'bg': '#0A1A2C',
        'beat_source': 'own 120 BPM grid (no trend sound)',
        'events': events, 'payoff': 'payoff', 'ranges': {}, 'vars': {}, 'hero_props': {},
        'remotion_flags': {'concurrency': '2', 'scale': '2', 'gl': 'angle'},
        # a full-bleed globe: oceans, ice and coasts run into every UI band by design; verify.py overlay_safe() checks that
        # every overlay (posts, lines, gaps, labels, the resting Moon) sits in the safe band on every frame instead
        'safe_scenery': [[220, 1500]], 'safe_floor': [[0.0, DUR]],
        'shots': [{'template': 'hero:australia_moon_reel', 'custom': 'three/src/shots/australia_moon_reel.tsx',
                   'note': 'true-scale sunlit globe (Blue Marble NG) under a long lens; the true-scale Moon lowered over the UK, India, Australia; '
                           'measuring lines and posts; Natural Earth outlines', 'params': {}}],
        'sound': sound,
    }
    (HERE / 'shots.json').write_text(json.dumps(spec, indent=1), encoding='utf-8')
    print('wrote shots.json, frame.json;', len(keys), 'counter keys')
    for name in ('moon1', 'uk', 'india', 'australia', 'moon2'):
        print(f'  {name:9s} -> {km(widths[name])}')


if __name__ == '__main__':
    main()
