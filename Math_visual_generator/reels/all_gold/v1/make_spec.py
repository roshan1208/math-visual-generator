"""all_gold reel (REELS_PLANS #29, standalone winner sibling of water_ball): "All mined gold: fill a stadium?"
One gold bar drops into an empty floodlit stadium at night; then every tonne ever mined lands on the centre spot, era by
era (before 1848 -> by 1950 -> today), as a solid cube at true scale. It stops at 22.6 m: it covers just the centre
circle. Then the camera dives through it, and the pitch, to Earth's core, where (estimated) over 99% of Earth's gold is.

Writes, from one timeline (so motion, counter, header and sound can't drift apart):
  three/src/shots/data/all_gold_tl.json   events, the falling bar, the cube side at 60 fps
  shots.json, frame.json, cuts.json       the spec, the signature frame, the beat events
Run: python make_spec.py"""
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
OUT = ROOT / 'three/src/shots/data/all_gold_tl.json'
FPS, DUR = 60, 21.0

# ---- facts (sources in UPLOAD.md; checked in verify.py) ----
TOTAL_T = 224_200.0          # World Gold Council, total above-ground stock, end-Q3 2026 (goldhub "How much gold", 3 Nov 2026)
SINCE_1950 = 2 / 3           # WGC: "around two-thirds has been mined since 1950"
BEFORE_1848_T = 10_000.0     # estimate: "scarcely 10,000 t" before the 1848 California rush (rough; shown as an era estimate)
RHO = 19_320.0               # kg/m^3, pure gold at room temperature (19.32 g/cm^3)
BAR_KG = 12.441              # one London Good Delivery bar, ~400 troy oz (400 x 31.1035 g)
G = 9.81
BAR_V0 = 38.0                # m/s: the bar is already falling (dropped from above the frame); lands on the centre spot at 'land'

EV = {'bet': 0.0, 'land': 1.5, 'rain': 2.0, 'rush': 4.5, 'arrive': 6.5, 'surge': 8.5, 'storeys': 10.5,
      'payoff': 12.5, 'glint': 14.5, 'dive': 15.5, 'core': 17.5, 'coda': 19.5}
T_1848 = BEFORE_1848_T
T_1950 = TOTAL_T * (1 - SINCE_1950)


def smooth(u):
    u = np.clip(u, 0, 1)
    return u * u * (3 - 2 * u)


def tonnes(t):
    """cumulative tonnes on the pitch at reel time t: three eras, each eased in and out (it pauses on each era's beat)"""
    t = np.asarray(t, float)
    e1 = T_1848 * smooth((t - EV['rain']) / (EV['rush'] - EV['rain']))
    e2 = (T_1950 - T_1848) * smooth((t - EV['rush']) / (EV['surge'] - EV['rush']))
    e3 = (TOTAL_T - T_1950) * smooth((t - EV['surge']) / (EV['payoff'] - EV['surge'])) ** 1.5   # the surge: slow start, firm stop
    return e1 + e2 + e3


def side_m(tn):
    return np.cbrt(np.asarray(tn, float) * 1000.0 / RHO)


def bar_h(t):
    """height of the first bar's bottom above the pitch (m); h0 chosen so it lands exactly at 'land'"""
    tl = EV['land']
    h0 = BAR_V0 * tl + 0.5 * G * tl * tl
    return np.maximum(0.0, h0 - BAR_V0 * t - 0.5 * G * t * t), h0


def era_label(t):
    return 'ONE BAR' if t < EV['rain'] else 'BEFORE 1848' if t < EV['rush'] else 'BY 1950' if t < EV['surge'] else 'TODAY'


def fmt_t(t, tn):
    if t < EV['rain']:
        return f'{BAR_KG:.0f} kg'
    if t < EV['surge']:
        return f'{round(tn, -3):,.0f} t'        # era estimates: to the nearest 1,000 t
    if t >= EV['payoff'] - 1e-9:
        return f'{TOTAL_T:,.0f} t'
    return f'{max(round(tn, -2), round(T_1950, -3)):,.0f} t'   # never below the 1950 figure already shown


def counter_keys():
    keys, last, last_t = [], None, -1.0
    for f in range(int(DUR * FPS) + 1):
        t = f / FPS
        tn = float(tonnes(t))
        txt, lab = fmt_t(t, tn), era_label(t)
        on_beat = any(abs(t - EV[e]) < 1e-9 for e in ('rain', 'rush', 'surge', 'payoff'))
        if (txt, lab) != last and (t - last_t >= 1 / 15 - 1e-6 or on_beat):
            keys.append([round(t, 3), txt, lab]); last, last_t = (txt, lab), t
    return keys


def main():
    t = np.arange(int(DUR * FPS) + 1) / FPS
    tn = tonnes(t)
    s = side_m(tn)
    bh, h0 = bar_h(t)
    tl = {'ev': EV, 'dur': DUR, 'fps': FPS, 'rho': RHO, 'total_t': TOTAL_T, 'side_final': float(side_m(TOTAL_T)),
          'bar': {'h0': h0, 'v0': BAR_V0, 'g': G}, 'side': [round(float(x), 5) for x in s],
          'tonnes': [round(float(x), 4) for x in tn]}
    OUT.write_text(json.dumps(tl, separators=(',', ':')))
    print('wrote', OUT.name, f'side 1848 {side_m(T_1848):.2f} m, 1950 {side_m(T_1950):.2f} m, today {side_m(TOTAL_T):.3f} m; bar h0 {h0:.2f} m')

    keys = counter_keys()
    frame = {
        'kicker': {'text': 'FAMOUS CLAIMS, TESTED', 'out': EV['payoff']},
        'header': [[0.0, 'ALL MINED GOLD:\nFILL A STADIUM?'], [EV['payoff'], 'IT FILLS JUST\n*THE CENTRE!*'],
                   [EV['core'], 'MOST GOLD IS\n*IN THE CORE*']],
        'counter': {'label': 'ONE BAR', 'in': -1, 'out': EV['core'] - 0.2, 'keys': keys},
        'type': {'font': "'AG Copperplate', 'Copperplate Gothic', serif", 'weight': 400, 'color': '#F6D58A', 'accent': '#FFD54A',
                 'spacing': 1, 'plate': 'rgba(0,0,0,0.50)', 'entrance': 'stamp'},
        'mark': True,
    }
    (HERE / 'frame.json').write_text(json.dumps(frame, indent=1))

    E = EV
    sound = {
        'tail': 0.8,
        'cuts': {
            'bet': [['tick(58, 1.5)', 0.3], ['logo_sting()', 0.9], ['whoosh(1.5, 1, False)', 0.45], ['bar_glint(2)', 0.3]],
            'land': [['bar_clink(3, 1.0, 1.0)', 0.95], ['kick(4, 0.6)', 0.4], ['stomp(5, 0.6)', 0.25]],
            'rain': [['stomp(6, 0.8)', 0.6], ['bar_clink(7, 1.06, 0.8)', 0.5]],
            'rush': [['stomp(8, 0.9)', 0.65], ['bar_clink(9, 1.12, 0.9)', 0.55], ['whoosh(0.8, 10, True)', 0.3]],
            'arrive': [['tick(11, 1.3)', 0.3], ['bar_clink(12, 1.19, 0.8)', 0.45], ['arena_clap(13)', 0.45]],
            'surge': [['kick(14, 1.0)', 0.7], ['stomp(15, 1.1)', 0.7], ['bar_clink(16, 1.26, 1.0)', 0.55]],
            'storeys': [['stomp(17, 1.1)', 0.7], ['bar_clink(18, 1.33, 1.0)', 0.55], ['arena_clap(19)', 0.5]],
            'payoff': [['logo_chime()', 0.85], ['gong_thunk(hz(31), 7.0)', 1.0], ['sub_drop(3.5)', 0.55], ['bar_clink(20, 0.8, 1.2)', 0.6]],
            'glint': [['tick(26, 1.4)', 0.3], ['bar_clink(27, 1.5, 0.6)', 0.35], ['bar_glint(21)', 0.35], ['glass_tone(hz(79), 2.2, 0.02)', 0.16]],
            'dive': [['whoosh(1.1, 22, False)', 0.6], ['rumble(1.8, 23)', 0.5], ['tick(24, 1.2)', 0.3]],
            'core': [['sub_drop(2.5)', 0.35], ['bell(hz(67), 3.5)', 0.22], ['glass_tone(hz(74), 3.0, 0.05)', 0.18], ['bar_glint(25)', 0.25]],
            'coda': [['bell(hz(74), 3.5)', 0.18], ['glass_tone(hz(83), 2.4, 0.05)', 0.12]],
            '*': [],
        },
        'bed': [
            # arena: stomp-stomp-clap under a huge hall, from the first pile to the cube
            {'sound': 'stomp(100 + i, 0.8)', 'every': ['rain', 'payoff - 0.01', '1.0'], 'offsets': [[0.0, 0.42], [0.25, 0.38]],
             'gain': 'g * (0.65 + 0.35 * (h >= surge))', 'avoid_cuts': 0.03},
            {'sound': 'arena_clap(300 + i)', 'every': ['rain', 'payoff - 0.01', '1.0'], 'offsets': [[0.5, 0.42]],
             'gain': 'g * (0.65 + 0.35 * (h >= surge))'},
            # metal clinks on every beat, rising in pitch as the cube grows
            {'sound': 'bar_clink(500 + i, 1.0 + 0.45 * (b - rain) / (payoff - rain), 0.55)', 'every': ['rain + 0.5', 'payoff - 0.01', '0.5'],
             'gain': 0.16, 'pan': '0.35 * ((i % 2) * 2 - 1)', 'avoid_cuts': 0.1},
            # heavy pours (denser per era)
            {'sound': 'pour_hiss(rush - rain, 30, 0.45)', 'at': 'rain', 'gain': 0.22},
            {'sound': 'pour_hiss(surge - rush, 31, 0.7)', 'at': 'rush', 'gain': 0.28},
            {'sound': 'pour_hiss(payoff - surge, 32, 1.0)', 'at': 'surge', 'gain': 0.36},
            # G minor (bowed metal + pad), choir from the surge, a riser into the thunk
            {'sound': 'bowed_metal(hz(43), payoff + 0.4, 40)', 'at': 0, 'gain': 0.5},
            {'sound': 'pad([43, 50, 55, 58], 0, payoff, payoff + 0.6, 800, 0.028)', 'at': 0, 'gain': 1.0},
            {'sound': 'choir([55, 58, 62], payoff - surge + 0.4, 1.6, 0.05)', 'at': 'surge', 'gain': 0.8},
            {'sound': 'riser(payoff - surge, 41, 0.8)', 'at': 'surge', 'gain': 0.32},
            # G major from the thunk to the end (held: no fade)
            {'sound': 'choir([43, 55, 59, 62, 67], DUR - payoff + 0.8, 0.12, 0.06)', 'at': 'payoff', 'gain': 1.0},
            {'sound': 'bowed_metal(hz(55), DUR - payoff + 0.8, 42)', 'at': 'payoff', 'gain': 0.45},
            {'sound': 'bowed_metal(hz(59), DUR - payoff + 0.8, 43)', 'at': 'payoff + 0.05', 'gain': 0.3},
            {'sound': 'pad([43, 50, 55, 59, 62], payoff, LONG, LONG, 1600, 0.045)', 'at': 0, 'gain': 1.0},
            {'sound': 'glass_tone(hz([79, 83, 86, 91][i % 4]), 2.2, 0.08)', 'every': ['core + 0.5', 'DUR - 0.6', '1.0'], 'gain': 0.08,
             'pan': '0.35 * ((i % 2) * 2 - 1)'},
        ],
        'master': {'a_reverb': [1.6, 0.12], 'b_reverb': [3.6, 0.3], 'a_drive': 1.15, 'b_drive': 1.2},
    }
    events = sorted([[v, k] for k, v in EV.items()])
    spec = {
        'name': 'all_gold_reel', 'kind': 'reel', 'look': 'night_stadium',
        'about': f'All mined gold: fill a stadium? {TOTAL_T:,.0f} t (World Gold Council, end-Q3 2026) as one gold cube on the centre spot of '
                 f'an empty floodlit stadium, era by era (before 1848 ~10,000 t est., by 1950 ~one third, today). It stops at '
                 f'{side_m(TOTAL_T):.1f} m: it covers just the centre circle. Then a dive to the core (estimated > 99% of Earth\'s gold). '
                 'REELS_PLANS #29, standalone winner sibling of water_ball.',
        'dur': DUR, 'bpm': 120.0, 'design': [1080, 1920], 'bg': '#050913',
        'beat_source': 'own 120 BPM grid (no trend sound)',
        'events': events, 'payoff': 'payoff', 'ranges': {}, 'vars': {}, 'hero_props': {},
        'remotion_flags': {'concurrency': '2', 'scale': '2', 'gl': 'angle'},
        'shots': [{'template': 'hero:all_gold_reel', 'custom': 'three/src/shots/all_gold_reel.tsx',
                   'note': 'night stadium (procedural, real pitch size), the first bar, the gold cube at true scale per era, the dive to the core', 'params': {}}],
        'sound': sound,
    }
    (HERE / 'shots.json').write_text(json.dumps(spec, indent=1))
    (HERE / 'reel.json').write_text(json.dumps({'name': 'all_gold_reel', 'engine': 'remotion', 'comp': 'spec-shot', 'dur': DUR, 'spec': 'shots.json',
                                                'props': {}, 'remotion_flags': {'concurrency': '2', 'scale': '2', 'gl': 'angle'},
                                                # stadium scenery runs off every edge by design: stands, roof lights and floodlight glare
                                                # in the top band and the right strip, pitch lines and seats in the bottom band, the
                                                # Earth's limb at the end; every caption, the counter and the bracket sit inside x 50-930,
                                                # y 236-1480 (checked on the peek and draft sheets)
                                                'safe_scenery': [[220, 1500]], 'safe_floor': [[0.0, DUR]]}, indent=1))
    (HERE / 'cuts.json').write_text(json.dumps({'source': 'own 120 BPM grid (no trend sound)', 'bpm': 120.0,
                                                'kinds': [k for _, k in events], 'cuts': [t_ for t_, _ in events]}, indent=1))
    print('wrote shots.json, frame.json, reel.json, cuts.json;', len(keys), 'counter keys')


if __name__ == '__main__':
    main()
