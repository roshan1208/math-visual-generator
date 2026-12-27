"""jump_space reel (REELS_PLANS #27, standalone): "Can you jump into space?"
The same standing jump (3 m/s, a 46 cm hop on Earth) on the Moon, Ceres, Deimos and Bennu; the jumper's height comes
from bake.py's integrations, played back with one labelled time-lapse per world (eased in and out so take-off and
landing play near real speed). On Bennu it never comes back.

Writes, from one timeline (so motion, counter, header and sound can't drift apart):
  three/src/shots/data/jump_space_tl.json   per-world tables [reel t, real t, height] at 60 fps + events
  shots.json, frame.json                    the spec and the signature frame
Run: python bake.py && python assets.py && python make_spec.py"""
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
PHYS = json.loads((ROOT / 'three/src/shots/data/jump_space.json').read_text())
OUT = ROOT / 'three/src/shots/data/jump_space_tl.json'
FPS, DUR = 60, 20.0

EV = {'bet': 0.0, 'moon_jump': 0.5, 'ceres': 2.5, 'ceres_jump': 3.0, 'deimos': 5.5, 'deimos_jump': 6.0,
      'peak': 7.5, 'deimos_fall': 8.5, 'bennu': 10.0, 'bennu_jump': 10.5, 'gone': 12.0, 'payoff': 14.0, 'why': 16.0}
# world windows on screen, take-off and landing (reel s)
WORLDS = {
    'moon':   dict(show=(0.0, EV['ceres']), take=EV['moon_jump'], land=2.35),
    'ceres':  dict(show=(EV['ceres'], EV['deimos']), take=EV['ceres_jump'], land=5.25),
    'deimos': dict(show=(EV['deimos'], EV['bennu']), take=EV['deimos_jump'], land=9.5),
    'bennu':  dict(show=(EV['bennu'], DUR), take=EV['bennu_jump'], land=None),
}
RAMP = 0.3                                  # s of reel time to ease from real speed to the time-lapse (and back)


def height_fn(name):
    p = np.array(PHYS[name]['path'], float)
    return lambda tr: np.interp(tr, p[:, 0], p[:, 1], right=0.0)


def time_map(w, name):
    """reel t -> real t since take-off. Landed worlds: rate eases 1x -> cruise -> 1x so the flight lasts exactly
    take..land; the cruise rate is solved. Bennu: log-time keys (1 s, 1 min, 1 h at the payoff, 1 day at the end)."""
    t = np.arange(int(round(w['take'] * FPS)), int(round(w['show'][1] * FPS)) + 1) / FPS
    if w['land'] is not None:
        T, span = PHYS[name]['t_flight'], w['land'] - w['take']
        def total(rate):
            u = np.linspace(0, span, 4001)
            r = 1 + (rate - 1) * (np.clip(u / RAMP, 0, 1) * np.clip((span - u) / RAMP, 0, 1)) ** 1.0
            return np.trapz(r, u)
        lo, hi = 1.0, 1e5
        for _ in range(80):
            mid = (lo * hi) ** 0.5
            lo, hi = (mid, hi) if total(mid) < T else (lo, mid)
        rate = (lo * hi) ** 0.5
        u = np.clip(t - w['take'], 0, span)
        uu = np.linspace(0, span, 4001)
        rr = 1 + (rate - 1) * np.clip(uu / RAMP, 0, 1) * np.clip((span - uu) / RAMP, 0, 1)
        cum = np.concatenate([[0], np.cumsum((rr[1:] + rr[:-1]) / 2 * np.diff(uu))])
        real = np.interp(u, uu, cum)
        real = np.where(t > w['land'], T + (t - w['land']), real)
        return t, real, rate
    keys = [(EV['bennu_jump'], 0.0), (EV['bennu_jump'] + 0.5, 0.6), (11.5, 12.0), (EV['gone'] + 0.5, 300.0),
            (EV['payoff'], 3600.0), (DUR, 86400.0)]
    kt = np.array([k[0] for k in keys]); kv = np.log1p(np.array([k[1] for k in keys]))
    from scipy.interpolate import PchipInterpolator
    real = np.expm1(PchipInterpolator(kt, kv)(np.clip(t, kt[0], kt[-1])))
    return t, real, None


def fmt_h(h):
    if h < 1:
        return f'{h * 100:.0f} cm'
    if h < 10:
        return f'{h:.1f} m'
    if h < 1000:
        return f'{h:.0f} m'
    if h < 100000:
        return f'{h / 1000:.1f} km'
    return f'{h / 1000:,.0f} km'


def main():
    tl = {'ev': EV, 'dur': DUR, 'worlds': {}}
    counter = [[0.0, fmt_h(PHYS['earth']['h_max']), 'ON EARTH']]
    labels = {'moon': 'ON THE MOON', 'ceres': 'ON CERES', 'deimos': 'ON DEIMOS', 'bennu': 'ON BENNU'}
    for name, w in WORLDS.items():
        t, real, rate = time_map(w, name)
        if name == 'bennu':
            s = np.array(PHYS['bennu']['path'], float)
            h = np.interp(real, s[:, 0], s[:, 1])
        else:
            h = height_fn(name)(real)
        tl['worlds'][name] = dict(show=w['show'], take=w['take'], land=w['land'], rate=rate,
                                  table=[[round(a, 4), round(b, 3), round(c, 4)] for a, b, c in zip(t, real, h)])
        # counter: the highest point so far, a key whenever the shown text changes (at most ~15 per second)
        best, last, last_t = 0.0, None, -1
        counter.append([w['take'] - 0.02 if name != 'moon' else w['take'], '0 cm', labels[name]])
        apex = t[int(np.argmax(h))]
        for ti, hi in zip(t, h):
            best = max(best, hi)
            # Deimos: after the ESCAPED? beat the counter falls with the jumper (it comes back: the fake-out); else the best height so far
            txt = fmt_h(hi) if (name == 'deimos' and ti > max(apex, EV['deimos_fall'] - 0.1)) else fmt_h(best)
            on_pay = abs(ti - EV['payoff']) < 1e-6                 # the payoff frame always gets its exact value (1 h on Bennu)
            if txt != last and (ti - last_t >= 1 / 15 - 1e-6 or on_pay):
                counter.append([round(float(ti), 3), txt]); last, last_t = txt, ti
        print(f"{name:7s} take {w['take']:.2f} land {w['land']}  cruise x{rate:.1f}  peak {fmt_h(h.max())}" if rate else
              f"{name:7s} take {w['take']:.2f}  1 h at {EV['payoff']} s: {fmt_h(np.interp(EV['payoff'], t, h))}, end {fmt_h(h[-1])}")
    # the cut to a new world resets the label before its jump
    counter.insert(0, counter.pop(0))
    for name in ('ceres', 'deimos', 'bennu'):
        counter.append([WORLDS[name]['show'][0], '0 cm', labels[name]])
    counter.sort(key=lambda k: k[0])
    lab, keys = None, []
    for k in counter:                                   # every key carries its world's label (the kit falls back to the default)
        lab = k[2] if len(k) > 2 else lab
        if keys and abs(keys[-1][0] - k[0]) < 1e-6:
            keys.pop()
        keys.append([k[0], k[1], lab])
    counter = keys
    for kk in counter:                                  # Bennu: once it is a ball below, the height is "above Bennu"
        if kk[2] == 'ON BENNU' and kk[0] >= 11.5:
            kk[2] = 'ABOVE BENNU'
    OUT.write_text(json.dumps(tl, separators=(',', ':')))
    print('wrote', OUT, OUT.stat().st_size // 1024, 'kB')

    frame = {
        'kicker': {'text': 'FAMOUS CLAIMS, TESTED', 'out': EV['payoff']},
        'header': [[0.0, 'CAN YOU JUMP\nINTO SPACE?'], [EV['payoff'], 'YOU CAN,\nFROM *BENNU*!']],
        'counter': {'label': 'ON EARTH', 'in': -1, 'out': DUR + 1, 'keys': counter},
        'type': {'font': "'Century Gothic', 'Segoe UI', sans-serif", 'weight': 700, 'color': '#EEF6FF', 'accent': '#8FE3FF',
                 'spacing': 3, 'plate': 'rgba(4,8,16,0.38)', 'entrance': 'drift'},
        'mark': True,
    }
    (HERE / 'frame.json').write_text(json.dumps(frame, indent=1))

    E = EV
    sound = {
        'tail': 0.8,
        'cuts': {
            'bet': [['tick(59, 1.4)', 0.22], ['logo_sting()', 0.9], ['regolith_crunch(1, 0.6)', 0.5, -0.1], ['suit_breath(1.4, 1)', 0.22]],
            'moon_jump': [['tick(60, 1.4)', 0.22], ['regolith_crunch(2, 1.0)', 0.7], ['whoosh(0.6, 2, True)', 0.32], ['kick(3, 0.6)', 0.35]],
            'ceres': [['whoosh(0.35, 4, False)', 0.4], ['tick(5, 1.3)', 0.3]],
            'ceres_jump': [['tick(61, 1.4)', 0.22], ['regolith_crunch(6, 1.0)', 0.7], ['whoosh(0.8, 6, True)', 0.36], ['kick(7, 0.7)', 0.4]],
            'deimos': [['whoosh(0.35, 8, False)', 0.4], ['tick(9, 1.3)', 0.3]],
            'deimos_jump': [['tick(62, 1.4)', 0.22], ['regolith_crunch(10, 1.1)', 0.75], ['whoosh(1.6, 10, True)', 0.45], ['kick(11, 0.8)', 0.45]],
            'peak': [['tick(63, 1.4)', 0.22], ['held_breath(1.0, 12)', 0.4], ['glass_tone(hz(81), 1.6, 0.02)', 0.12]],
            'deimos_fall': [['tick(64, 1.4)', 0.22], ['whoosh(1.0, 13, False)', 0.4]],
            'bennu': [['whoosh(0.35, 14, False)', 0.4], ['tick(15, 1.3)', 0.3]],
            'bennu_jump': [['tick(65, 1.4)', 0.22], ['regolith_crunch(16, 1.0)', 0.7], ['whoosh(1.4, 16, True)', 0.45], ['kick(17, 0.7)', 0.4]],
            'gone': [['tick(66, 1.4)', 0.22], ['glass_tone(hz(69), 3.0, 0.4)', 0.16]],
            'payoff': [['tick(67, 1.4)', 0.22], ['logo_chime()', 0.85], ['sub_drop(3.5)', 0.5], ['bell(hz(57), 4.0)', 0.3], ['bell(hz(64), 4.0)', 0.22, -0.2],
                       ['bell(hz(69), 4.0)', 0.2, 0.2]],
            'why': [['tick(68, 1.4)', 0.22], ['glass_tone(hz(76), 2.4, 0.05)', 0.18], ['bell(hz(69), 3.5)', 0.16]],
            '*': [],
        },
        'bed': [
            # zero-g synth: a soft sub pulse on the beat (sparser in the air), a rising glass arpeggio that climbs one step per world
            {'sound': 'kick(200 + i, 0.32)', 'every': ['0.0', f"{E['payoff']} - 0.01", '0.5'], 'gain': 0.16, 'avoid_cuts': 0.03},
            {'sound': 'pluck(hz([57, 60, 64, 69, 72, 69, 64, 60][i % 8] + [0, 2, 5, 7, 12][min(4, int(h // 2.5))]), 0.45, 1.5)',
             'every': ['0.0', f"{E['payoff']} - 0.01", '0.25'], 'gain': '0.05 + 0.03 * (i % 2 == 0)', 'pan': '0.3 * ((i % 2) * 2 - 1)'},
            {'sound': 'pad([45, 52, 57, 60, 64], 0.0, payoff, payoff + 0.6, 900, 0.03)', 'at': 0, 'gain': 1.0},
            {'sound': 'pad([45, 52, 57, 61, 64, 69], payoff, LONG, LONG, 1600, 0.065)', 'at': 0, 'gain': 1.0},
            {'add': f"drone({E['bennu_jump']}, {E['payoff']}, 33, None, LONG)"},
            {'sound': f"riser({E['payoff'] - E['gone']}, 3, 0.8)", 'at': E['gone'], 'gain': 0.3},
            {'sound': 'glass_tone(hz([76, 81, 83, 88][i % 4]), 2.2, 0.08)', 'every': [f"{E['payoff']} + 0.5", 'DUR - 0.6', '1.0'],
             'gain': 0.11, 'pan': '0.35 * ((i % 2) * 2 - 1)'},
            {'sound': 'regolith_crunch(40, 0.8)', 'at': WORLDS['moon']['land'], 'gain': 0.55},
            {'sound': 'kick(41, 0.5)', 'at': WORLDS['moon']['land'], 'gain': 0.3},
            {'sound': 'regolith_crunch(42, 0.9)', 'at': WORLDS['ceres']['land'], 'gain': 0.6},
            {'sound': 'kick(43, 0.6)', 'at': WORLDS['ceres']['land'], 'gain': 0.35},
            {'sound': 'regolith_crunch(44, 1.2)', 'at': WORLDS['deimos']['land'], 'gain': 0.7},
            {'sound': 'kick(45, 0.9)', 'at': WORLDS['deimos']['land'], 'gain': 0.5},
            {'sound': 'rumble(1.2, 46)', 'at': WORLDS['deimos']['land'], 'gain': 0.25},
            {'sound': 'suit_breath(1.6, 50 + i)', 'every': ['2.5', f"{E['payoff']}", '2.5'], 'gain': 0.12},
        ],
        'master': {'b_reverb': [2.6, 0.22]},
    }
    events = sorted([[v, k] for k, v in EV.items()])
    spec = {
        'name': 'jump_space_reel', 'kind': 'reel', 'look': 'zero_g',
        'about': 'Can you jump into space? The same 3 m/s standing jump (46 cm on Earth) on the Moon (2.8 m), Ceres (16 m), '
                 'Deimos (2.5 km, an hour up and down, then it lands: the fake-out) and Bennu, where it never comes back '
                 '(escape speed 20 cm/s). Physics: bake.py. REELS_PLANS #27, standalone.',
        'dur': DUR, 'bpm': 120.0, 'design': [1080, 1920], 'bg': '#000000',
        'beat_source': 'own 120 BPM grid (no trend sound)',
        'events': events, 'payoff': 'payoff', 'ranges': {}, 'vars': {}, 'hero_props': {},
        'remotion_flags': {'concurrency': '2', 'scale': '2', 'gl': 'angle'},
        'shots': [{'template': 'hero:jump_space_reel', 'custom': 'three/src/shots/jump_space_reel.tsx',
                   'note': 'the suited jumper on four worlds, one hard sun; height bar; Bennu = the real OSIRIS-REx shape model', 'params': {}}],
        'sound': sound,
    }
    (HERE / 'shots.json').write_text(json.dumps(spec, indent=1))
    print('wrote shots.json, frame.json;', len(counter), 'counter keys')


if __name__ == '__main__':
    main()
