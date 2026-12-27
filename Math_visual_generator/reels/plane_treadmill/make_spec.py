"""plane_treadmill reel (REELS_PLANS #67, standalone): "Can planes take off on treadmills?"
A generic light high-wing plane on a giant belt that runs backwards at the plane's own ground speed; bake.py's take-off
roll is played back in real time (reel t = roll t - T_SHIFT), lift-off at 13.0 s.

Writes, from bake.py's table (so motion, counter, dial and sound can't drift apart):
  frame.json    the signature frame: header (bet -> answer), the AIRSPEED counter (mph)
  shots.json    the spec: events on the 120 BPM grid, the hero, the sound score
Run: python bake.py && python assets.py && python make_spec.py"""
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
PHYS = json.loads((ROOT / 'three/src/shots/data/plane_treadmill.json').read_text(encoding='utf-8'))
MPH = 0.44704
DUR = PHYS['dur']
# lift-off itself is at PHYS['lof_at'] (13.0 s); the answer lands one beat-pair later (14.0 s), when the plane is a clear
# metre above the belt and its wheel shadows have slid back off the wheels (a decisive payoff frame)
EV = {'bet': 0.0, 'setup': 0.5, 'wash': 2.5, 'wheels': 3.5, 'side': 5.5, 'wheel_close': 8.0, 'half': 10.0, 'rotate': 12.0,
      'liftoff': PHYS['lof_at'], 'payoff': PHYS['lof_at'] + 1.0, 'why': 16.5}
LIME = '#A6F04D'


def table():
    tb = np.array(PHYS['table'])
    return {c: tb[:, i] for i, c in enumerate(PHYS['cols'])}


def mph_at(T, t):
    return float(np.interp(t, T['t'], T['v'])) / MPH


def counter_keys(T):
    keys, last, last_t = [], None, -1.0
    for t, v in zip(T['t'], T['v']):
        txt = f"{round(v / MPH):d}"
        if txt != last and (t - last_t >= 1 / 15 - 1e-6 or t == 0):
            keys.append([round(float(t), 3), int(txt)]); last, last_t = txt, t
    return keys


def main():
    T = table()
    frame = {
        'header': [[0.0, 'CAN PLANES TAKE OFF\nON TREADMILLS?'], [EV['payoff'], 'YES, PLANES\n*TAKE OFF*!']],
        'counter': {'label': 'AIRSPEED', 'unit': ' mph', 'decimals': 0, 'in': -1, 'out': DUR + 1, 'keys': counter_keys(T)},
        'type': {'font': "Stencil, 'Stencil Std', Impact, sans-serif", 'weight': 400, 'color': '#FFFDF5', 'accent': LIME,
                 'spacing': -2, 'plate': 'rgba(14,30,58,0.5)', 'entrance': 'rise'},
        'mark': True,
    }
    (HERE / 'frame.json').write_text(json.dumps(frame, indent=1), encoding='utf-8')

    E = EV
    # belt speed (m/s) for the roller rumble: the real table up to lift-off, then it recedes as the camera climbs away
    st = [round(float(x), 2) for x in np.arange(0, DUR + 0.01, 0.5)]
    sv = [round(float(np.interp(x, T['t'], T['v'])) * (1.0 if x <= E['liftoff'] else float(np.exp(-(x - E['liftoff']) / 1.6))), 2) for x in st]
    sound = {
        'tail': 0.3,
        'cuts': {
            'bet': [['tick(70, 1.4)', 0.22], ['logo_sting()', 0.9], ['whoosh(0.5, 71, False)', 0.25]],
            'setup': [['tick(72, 1.3)', 0.25]],
            'wash': [['tick(73, 1.3)', 0.25], ['whoosh(0.9, 73, True)', 0.35]],
            'wheels': [['tick(74, 1.5)', 0.3], ['pluck(hz(70), 0.4, 1.4)', 0.12]],
            'side': [['tick(75, 1.3)', 0.25], ['whoosh(1.1, 75, True)', 0.38]],
            'wheel_close': [['whoosh(0.4, 76, False)', 0.45], ['kick(77, 0.7)', 0.35]],
            'half': [['whoosh(0.4, 78, False)', 0.45], ['kick(79, 0.7)', 0.35]],
            'rotate': [['tick(80, 1.4)', 0.25]],
            'liftoff': [['tick(86, 1.5)', 0.3], ['whoosh(0.8, 85, True)', 0.4], ['kick(87, 0.6)', 0.3]],
            'payoff': [['logo_chime()', 0.85], ['brass([46, 58, 62, 65, 70], 4.5, 0.02, 1.1, 3)', 0.6], ['pt_crash(81)', 0.5],
                       ['sub_drop(3.0)', 0.45], ['kick(82, 1.0)', 0.5]],
            'why': [['tick(83, 1.3)', 0.22], ['bell(hz(77), 3.0)', 0.12]],
            '*': [],
        },
        'bed': [
            # the plane: full power from frame 0, the prop unloads (rpm rises) as airspeed builds
            {'sound': f"pt_engine(LONG, [0, {E['rotate']}, {E['liftoff']}, DUR], [2330, 2470, 2520, 2580], 5)", 'at': 0, 'gain': 0.30},
            {'sound': f"pt_belt(LONG, {st}, {sv}, 6)", 'at': 0, 'gain': 0.34},
            # airshow march, Bb: bass drum on 1 and 3, snare on 2 and 4, an oom-pah tuba; a snare roll into the lift-off
            {'sound': 'kick(300 + i, 0.55)', 'every': ['0.0', f"{E['rotate'] - 1.0}", '1.0'], 'gain': 0.24, 'avoid_cuts': 0.05},
            {'sound': 'snare(400 + i, 0.25)', 'every': ['0.5', f"{E['rotate'] - 1.0}", '1.0'], 'gain': 0.16},
            {'sound': 'pt_tuba(hz([34, 41, 34, 41, 39, 41, 34, 29][i % 8]), 0.32)', 'every': ['0.0', f"{E['rotate'] - 1.0}", '0.5'], 'gain': 0.2},
            {'sound': f"pt_snare_roll({E['payoff'] - E['rotate'] + 1.0}, 7)", 'at': E['rotate'] - 1.0, 'gain': 0.2},
            {'sound': f"riser({E['payoff'] - E['rotate'] + 1.0}, 8, 0.8)", 'at': E['rotate'] - 1.0, 'gain': 0.16},
            # after lift-off: the march again, brighter, with brass on every bar; it ends on a held Bb chord
            {'sound': 'kick(500 + i, 0.5)', 'every': [f"{E['payoff'] + 2.0}", 'DUR - 1.6', '1.0'], 'gain': 0.18},
            {'sound': 'snare(600 + i, 0.22)', 'every': [f"{E['payoff'] + 2.5}", 'DUR - 1.6', '1.0'], 'gain': 0.12},
            {'sound': 'pt_tuba(hz([34, 41, 39, 41][i % 4]), 0.3)', 'every': [f"{E['payoff'] + 2.0}", 'DUR - 1.6', '0.5'], 'gain': 0.16},
            {'sound': 'brass([[58, 62, 65], [60, 63, 67], [58, 62, 65]][i % 3], 1.2, 0.03, 0.9, 10 + i)', 'every': [f"{E['payoff'] + 2.0}", 'DUR - 2.0', '2.0'], 'gain': 0.2},
            {'sound': 'brass([46, 58, 62, 65, 70], 2.2, 0.03, 1.0, 20)', 'at': 'DUR - 1.5', 'gain': 0.42},
            {'sound': 'pt_crash(84, 2.0)', 'at': 'DUR - 1.5', 'gain': 0.25},
        ],
        'master': {'b_reverb': [1.8, 0.16]},
    }
    events = sorted([[v, k] for k, v in EV.items()])
    spec = {
        'name': 'plane_treadmill_reel', 'kind': 'reel', 'look': 'grass_strip',
        'about': "Can planes take off on treadmills? A generic 1,000 kg high-wing plane on a belt that runs backwards at its "
                 "ground speed: the propeller pushes the air, the wheels just spin twice as fast, lift-off at 55 kt after "
                 f"{PHYS['belt']['x_lof']:.0f} m (1% longer than on a runway). Physics: bake.py. REELS_PLANS #67, standalone.",
        'dur': DUR, 'bpm': 120.0, 'design': [1080, 1920], 'bg': '#9CC0E8',
        'beat_source': 'own 120 BPM grid (no trend sound)',
        'events': events, 'payoff': 'payoff', 'ranges': {}, 'vars': {}, 'hero_props': {},
        'remotion_flags': {'concurrency': '2', 'scale': '2', 'gl': 'angle'},
        'safe_floor': [[0.0, 20.0]],
        'shots': [{'template': 'hero:plane_treadmill_reel', 'custom': 'three/src/shots/plane_treadmill_reel.tsx',
                   'note': 'generic light plane on a giant backward belt, grass airfield, prop-wash streaks, WHEELS dial', 'params': {}}],
        'sound': sound,
    }
    (HERE / 'shots.json').write_text(json.dumps(spec, indent=1), encoding='utf-8')
    print(f"wrote frame.json ({len(frame['counter']['keys'])} counter keys: {frame['counter']['keys'][0][1]} -> "
          f"{mph_at(T, EV['payoff']):.1f} mph at lift-off -> {frame['counter']['keys'][-1][1]} mph), shots.json")


if __name__ == '__main__':
    main()
