"""bullet_drop reel (REELS_PLANS #69, standalone), Reel v4 round 2: "Fired or dropped: which lands first?"
Structure H (slow-mo dissection). A plain rifle on a bench rest on an empty salt flat at dawn fires level as a solenoid drop
clamp beside the muzzle (15 cm off the line of fire) lets go of an identical bullet at the same height (1.00 m). No people.
  0-0.5 s   the face-off, frozen: two big copper bullets side by side at the same height (one leaving the muzzle in its
            flash, one in the clamp), no text (the picture asks alone)
  0.5-1.5   BANG at real speed: the fired one is gone, the dropped one falls; a split (the fired bullet's landing spot |
            the clamp's column) shows both salt puffs in the same frame, too fast to judge
  1.5-2.0   rewind to the face-off; 2.0 the header floats in ("again, slowly")
  2.5-12    the replay at ~1/20: the frame splits (fired | dropped), a close camera with each bullet, one levelling staff on
            the divider; a strobe fires every 1/9 of the fall and stamps a ghost copy; the level line joins the pair
  12.0      both land in the same frame (0.452 s on both halves); 12.5 the halves snap into ONE strobe picture: every
            ghost pair at the same height, joined by level lines (sideways distance squeezed 360x, small print says so)
Model (sources in UPLOAD.md, every number re-derived in verify.py):
  fall      both bullets: y = h - g t^2 / 2 (no air in the vertical), so both land at sqrt(2h/g) = 0.4515 s
  downrange the fired bullet slows by quadratic air drag: dv/dt = -k v^2, k = rho Cd A / 2m  ->  x = ln(1 + k v0 t) / k
            (7.62 mm, 10.9 g bullet, Cd 0.30, sea-level air); 850 m/s at the muzzle -> 334 m at landing (384 m without air)
  air in the vertical (not drawn): verify.py runs the full 2-D drag model; the fired bullet lands ~0.02 s later, inside
            MythBusters' measured ~40 ms (2009). That is the small print.
Playback: real time tau(t) per frame (60 fps): frozen (creeping) 0-0.5 s, real speed 0.5-1.5 s, a rewind to frame 0's
instant by 2.0 s, frozen again to 2.5 s, a ramp to ~1/20, the flight, then a slow-down into the photo-finish freeze.

Writes three/src/shots/data/bullet_drop_tl.json, shots.json, frame.json, reel.json, cuts.json, and build/notext/ (the same
reel with every word off, for the no-text row of the peek sheet).
Run: python make_spec.py"""
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
OUT = ROOT / 'three/src/shots/data/bullet_drop_tl.json'
FPS, DUR = 60, 18.0

# ---- facts ----
G = 9.81                      # m/s^2
H = 1.00                      # m: muzzle axis and the held bullet above the ground (fall distance to first contact)
V0 = 850.0                    # m/s: a typical rifle muzzle speed (.308-class)
MASS = 0.0109                 # kg: a 168-grain 7.62 mm bullet (168 x 0.06480 g)
DIAM = 0.00782                # m
CD = 0.30                     # drag coefficient of a boat-tail rifle bullet at Mach ~1.9-2.5
RHO = 1.225                   # kg/m^3, standard sea-level air
AREA = math.pi * (DIAM / 2) ** 2
K = RHO * CD * AREA / (2 * MASS)          # 1/m
T_LAND = math.sqrt(2 * H / G)             # s
X0 = 0.02                                 # m: the fired bullet's centre at t = 0 (just clear of the muzzle crown)
TAU_START = 1.8e-5                        # s: frame 0 is 0.018 ms after release (the fired bullet just leaving the crown)
CREEP = 1.5e-5                            # s of real time during each 0.5 s freeze (the bullet creeps 13 mm)
FLAGS = [100, 200, 300]                   # m: numbered range flags the fired bullet passes
RC = 0.0015                               # real s per reel s after the landing freeze (the puffs keep blooming)
N_STROBE = 9                              # strobe intervals over the fall: ghosts at tau_i = i * T_LAND / 9 (10 pairs)
SQUEEZE = 360                             # the strobe picture's sideways distance is drawn 1/360 of true (small print)

EV = {'bet': 0.0, 'bang': 0.5, 'cut': 0.6, 'land0': None, 'rewind': 1.5, 'again': 2.0, 'fire': 2.5, 'cruise': 3.5,
      'half': 6.5, 'low': 9.0, 'brace': 11.0, 'payoff': 12.0, 'merge': 12.5, 'lines': 13.5, 'tag': 15.0, 'coda': 16.5}
TAU_B = TAU_START + CREEP                 # real time when the bang unfreezes the clock
EV['land0'] = round(EV['bang'] + T_LAND - TAU_B, 4)     # both puffs at real speed (~0.95 s)


def smooth(u):
    u = np.clip(u, 0, 1)
    return u * u * (3 - 2 * u)


def x_fired(tau):
    """downrange position of the fired bullet's centre (m) after tau real seconds"""
    return X0 + np.log1p(K * V0 * np.asarray(tau, float)) / K


def downrange(tau):
    """distance flown from the muzzle (m): the number on screen"""
    return float(x_fired(tau)) - X0


def v_fired(tau):
    return V0 / (1 + K * V0 * np.asarray(tau, float))


def y_fall(tau):
    """height above the ground of both bullets (m) until first contact"""
    return np.maximum(0.0, H - 0.5 * G * np.asarray(tau, float) ** 2)


R0 = CREEP / (EV['fire'] - EV['again'])
# cruise rate: lands exactly on the payoff beat (the ramp fire -> cruise integrates to R0 + (R1 - R0) / 2 over its 1 s)
R1 = (T_LAND - TAU_B - 0.5 * R0 * (EV['cruise'] - EV['fire'])) / (0.5 * (EV['cruise'] - EV['fire']) + EV['payoff'] - EV['cruise'])


def rate(t):
    """replay only (t >= fire): real seconds per reel second"""
    t = np.asarray(t, float)
    r = R0 + (R1 - R0) * smooth((t - EV['fire']) / (EV['cruise'] - EV['fire']))
    u = smooth((t - EV['payoff']) / 1.0)
    return np.where(t >= EV['payoff'], R1 * (1 - u) + RC * u, r)


def tau_table():
    """real time at every frame: freeze, real speed, rewind, freeze, then the replay's rate integrated with fine substeps"""
    n = int(DUR * FPS) + 1
    t = np.arange(n) / FPS
    tau = np.empty(n)
    tau_r = TAU_B + (EV['rewind'] - EV['bang'])
    for i, x in enumerate(t):
        if x < EV['bang']:
            tau[i] = TAU_START + CREEP * x / EV['bang']
        elif x < EV['rewind']:
            tau[i] = TAU_B + (x - EV['bang'])
        elif x < EV['again']:
            tau[i] = TAU_START + (tau_r - TAU_START) * (1 - float(smooth((x - EV['rewind']) / (EV['again'] - EV['rewind']))))
        elif x < EV['fire']:
            tau[i] = TAU_START + CREEP * (x - EV['again']) / (EV['fire'] - EV['again'])
    sub = 40
    i0 = int(round(EV['fire'] * FPS))
    ts = EV['fire'] + np.arange((n - i0) * sub) / (FPS * sub)
    r = rate(ts)
    rep = TAU_B + np.concatenate([[0.0], np.cumsum((r[1:] + r[:-1]) / 2) / (FPS * sub)])
    tau[i0:] = rep[::sub][:n - i0]
    return tau


COUNTER_IN, COUNTER_OUT = EV['fire'], 11.9    # the clock runs in the replay only; the stamps carry 0.452 s at the landing


def flag_time(tau, X):
    """reel time (s) when the fired bullet's centre passes X metres downrange in the replay (interpolated)"""
    i0 = int(round(EV['fire'] * FPS))
    d = x_fired(tau[i0:]) - X0
    i = int(np.argmax(d >= X))
    return (i0 + i - 1 + (X - d[i - 1]) / (d[i] - d[i - 1])) / FPS


def strobe_times(tau):
    """reel time of each strobe flash in the replay: the first frame at or past tau_i (ghost 0 = the replay's start)"""
    i0 = int(round(EV['fire'] * FPS))
    out = []
    for i in range(N_STROBE + 1):
        ti = i * T_LAND / N_STROBE
        j = int(np.argmax(tau[i0:] >= ti - 1e-9))
        out.append(round((i0 + j) / FPS, 4))
    return out


def clock_txt(tau):
    return f'{min(tau, T_LAND):.3f} s'


def counter_keys(tau_f):
    keys, last, last_t = [], None, -1.0
    for f in range(int(DUR * FPS) + 1):
        t = f / FPS
        if t < COUNTER_IN - 1e-9:
            continue
        if t >= COUNTER_OUT:
            break
        txt, lab = clock_txt(tau_f[f]), 'SLOW-MO'
        if (txt, lab) != last and t - last_t >= 1 / 15 - 1e-6:
            keys.append([round(t, 3), txt, lab]); last, last_t = (txt, lab), t
    return keys


def main():
    tau = tau_table()
    i_pay = int(round(EV['payoff'] * FPS))
    assert abs(tau[i_pay] - T_LAND) < 2e-5, (tau[i_pay], T_LAND)
    tau[i_pay] = T_LAND
    flag_t = [flag_time(tau, X) for X in FLAGS]
    tg = [i * T_LAND / N_STROBE for i in range(N_STROBE + 1)]
    gt = strobe_times(tau)
    tl = {'flags': FLAGS, 'flag_t': [round(x, 4) for x in flag_t], 'ev': EV, 'dur': DUR, 'fps': FPS, 'g': G, 'h': H, 'v0': V0, 'k': K,
          'x0': X0, 't_land': T_LAND, 'x_land': float(x_fired(T_LAND)), 'r1': R1, 'squeeze': SQUEEZE,
          'tg': [round(x, 7) for x in tg], 'gt': gt, 'tau': [round(float(x), 7) for x in tau]}
    OUT.write_text(json.dumps(tl, separators=(',', ':')), encoding='utf-8')
    print(f'wrote {OUT.name}: k {K:.4e} /m, lands {T_LAND:.4f} s at {x_fired(T_LAND):.1f} m (no air {X0 + V0 * T_LAND:.1f} m), '
          f'{v_fired(T_LAND):.0f} m/s; cruise 1/{1 / R1:.1f}; real-speed puffs at {EV["land0"]} s; strobe at {gt}')

    keys = counter_keys(tau)
    frame = {
        'header': [[EV['again'], 'FIRED OR DROPPED:\nWHICH LANDS FIRST?'], [EV['payoff'], 'BOTH LAND AT\n*THE SAME TIME!*']],
        'in': EV['again'] - 0.3,
        'counter': {'label': 'SLOW-MO', 'in': COUNTER_IN, 'out': COUNTER_OUT, 'keys': keys},
        # floating type (Reel v4 §7): the hero draws every word in the world, no plate; this overlay draws only the N mark
        'type': {'form': 'scene', 'font': "'BD Franklin', 'Franklin Gothic Demi Cond', 'Franklin Gothic Medium', sans-serif",
                 'weight': 400, 'size': 100, 'color': '#FFFFFF', 'accent': '#FF5A4F', 'spacing': 1, 'entrance': 'drift'},
        'mark': True,
    }
    (HERE / 'frame.json').write_text(json.dumps(frame, indent=1), encoding='utf-8')

    strobe_bed = [{'sound': f'bd_strobe({70 + i}, {1.0 + 0.04 * i:.2f})', 'at': t_, 'gain': 0.42} for i, t_ in enumerate(gt)]
    cascade = [{'sound': f'bd_strobe({90 + i}, {1.25 + 0.05 * i:.2f})', 'at': round(EV['merge'] + 0.15 + 0.08 * i, 4), 'gain': 0.3}
               for i in range(N_STROBE + 1)]
    sound = {
        'tail': 0.8,
        'cuts': {
            'bet': [['logo_sting()', 0.9], ['bd_wind(1.0, 2)', 0.2], ['held_breath(0.5, 3)', 0.3]],
            'bang': [['bd_crack(5)', 1.0], ['bd_taiko(6, 1.0)', 0.6]],
            'cut': [['whoosh(0.3, 7, True)', 0.3]],
            'land0': [['bd_puff(8, 0.9, 1.3)', 0.8], ['bd_puff(9, 0.7, 1.5)', 0.7]],
            'rewind': [['bd_rewind(0.5, 10)', 0.8]],
            'again': [['bd_taiko(11, 0.9)', 0.6], ['bd_tick(12, 1.0)', 0.35]],
            'fire': [['bd_shot(13)', 1.0], ['bd_taiko(14, 1.0)', 0.7], ['whoosh(1.0, 15, False)', 0.35]],
            'cruise': [['bd_taiko(16, 0.8)', 0.55], ['bd_tick(17, 1.0)', 0.35]],
            'half': [['bd_taiko(18, 0.9)', 0.6], ['bd_tick(19, 1.0)', 0.35]],
            'low': [['bd_taiko(20, 1.0)', 0.65], ['bd_tick(21, 1.1)', 0.35]],
            'brace': [['bd_taiko(22, 1.0)', 0.6], ['held_breath(1.0, 23)', 0.3]],
            'payoff': [['bd_puff(24, 1.0)', 0.9], ['bd_puff(25, 0.8, 1.15)', 0.75], ['logo_chime()', 0.85], ['bd_odaiko(26)', 1.0],
                       ['sub_drop(3.0)', 0.5]],
            'merge': [['bd_shutter(27)', 0.6], ['whoosh(0.5, 28, True)', 0.4], ['bd_taiko(29, 0.9)', 0.55]],
            'lines': [['bell(hz(74), 3.0)', 0.2], ['bd_tick(30, 1.2)', 0.25]],
            'tag': [['bd_koto(hz(69), 2.2)', 0.25], ['bd_tick(31, 1.0)', 0.2]],
            'coda': [['bell(hz(81), 3.0)', 0.16], ['bd_koto(hz(74), 2.2)', 0.2]],
            '*': [],
        },
        'bed': [
            # the slow-mo clock: a heavy reverberant tick on every beat of the replay up to the landing
            {'sound': 'bd_tick(100 + i, 0.8 + 0.25 * (b >= cruise))', 'every': ['again', 'payoff - 0.01', '0.5'], 'gain': 0.2, 'avoid_cuts': 0.1},
            # taiko pattern (don ... don-don) under the flight, building
            {'sound': 'bd_taiko(200 + i, 0.6 + 0.4 * (b - fire) / (payoff - fire))', 'every': ['fire + 1.0', 'payoff - 0.01', '2.0'],
             'offsets': [[0.75, 0.35], [1.25, 0.3]], 'gain': 'g'},
            # every strobe flash in the replay (the ghost stamps), and the cascade that builds the strobe picture
            *strobe_bed, *cascade,
            {'sound': 'bd_wind(DUR + 0.8, 30)', 'at': 0, 'gain': 0.16},
            {'sound': 'bd_rush(payoff - fire, 31)', 'at': 'fire', 'gain': 0.2},
            *[{'sound': f'whoosh(0.7, {50 + i}, True)', 'at': round(ft - 0.35, 4), 'gain': 0.35} for i, ft in enumerate(flag_t)],
            # sub bed: D minor drone with a slow pulse, a riser into the landing
            {'sound': 'pad([38, 45, 50, 53], again, payoff, payoff + 0.5, 600, 0.03)', 'at': 0, 'gain': 1.0},
            {'sound': 'bd_sub(payoff - again, 40)', 'at': 'again', 'gain': 0.5},
            {'sound': 'riser(payoff - brace, 41, 0.8)', 'at': 'brace', 'gain': 0.3},
            # D major from the landing to the end (held: no fade)
            {'sound': 'pad([38, 45, 50, 54, 57, 62], payoff, LONG, LONG, 1500, 0.045)', 'at': 0, 'gain': 1.0},
            {'sound': 'choir([50, 54, 57, 62], DUR - payoff + 0.8, 0.5, 0.045)', 'at': 'payoff', 'gain': 1.0},
            {'sound': 'organ([38, 50, 57, 62, 66], DUR - lines + 0.8, 1.5, 1.0)', 'at': 'lines', 'gain': 0.5},
        ],
        'master': {'a_reverb': [1.4, 0.12], 'b_reverb': [2.8, 0.26], 'a_drive': 1.15, 'b_drive': 1.2},
    }
    events = sorted([[v, k] for k, v in EV.items()])
    flags = {'concurrency': '2', 'scale': '2', 'gl': 'angle'}
    shot = {'template': 'hero:bullet_drop_reel', 'custom': 'three/src/shots/bullet_drop_reel.tsx',
            'note': 'salt flat at dawn, bench-rest rifle (plain silhouette), solenoid drop clamp, two copper bullets; real-speed face-off '
                    '+ split, rewind, the slow replay split (fired | dropped) with strobe ghosts, then one strobe picture', 'params': {}}
    spec = {
        'name': 'bullet_drop_reel', 'kind': 'reel', 'look': 'salt_dawn',
        'about': f'Fired or dropped: which lands first? A rifle on a bench rest fires level ({V0:.0f} m/s) at {H:.2f} m as a drop '
                 f'clamp beside the muzzle lets go of an identical bullet. Real speed first, then a slow-motion replay with a strobe. '
                 f'Both land at {T_LAND:.3f} s; the fired one {x_fired(T_LAND):.0f} m downrange (air drag in the downrange distance; '
                 'the vertical is drawn without air: small print "≈ same time (air drag)"). REELS_PLANS #69, standalone, Reel v4.',
        'dur': DUR, 'bpm': 120.0, 'design': [1080, 1920], 'bg': '#1B2740',
        'beat_source': 'own 120 BPM grid (no trend sound); the real-speed beats (cut, land0) follow the physics',
        'events': events, 'payoff': 'payoff', 'ranges': {}, 'vars': {}, 'hero_props': {},
        'remotion_flags': flags, 'shots': [shot], 'sound': sound,
    }
    (HERE / 'shots.json').write_text(json.dumps(spec, indent=1), encoding='utf-8')
    reel = {'name': 'bullet_drop_reel', 'engine': 'remotion', 'comp': 'spec-shot', 'dur': DUR, 'spec': 'shots.json', 'props': {},
            'remotion_flags': flags,
            # the salt flat, sky and mountains run off every edge by design; every word, line and the staff sit inside
            # x 50-930, y 236-1480
            'safe_scenery': [[220, 1500]], 'safe_floor': [[0.0, DUR]]}
    (HERE / 'reel.json').write_text(json.dumps(reel, indent=1), encoding='utf-8')
    (HERE / 'cuts.json').write_text(json.dumps({'source': spec['beat_source'], 'bpm': 120.0,
                                                'kinds': [k for _, k in events], 'cuts': [t_ for t_, _ in events]}, indent=1), encoding='utf-8')
    # the no-text twin (Reel v4 §2): same spec, hero param notext, no N mark -> build/notext/build/overview.mp4
    nt = HERE / 'build/notext'
    nt.mkdir(parents=True, exist_ok=True)
    (nt / 'shots.json').write_text(json.dumps({**spec, 'shots': [{**shot, 'params': {'notext': True}}]}, indent=1), encoding='utf-8')
    (nt / 'frame.json').write_text(json.dumps({**frame, 'mark': False}, indent=1), encoding='utf-8')
    (nt / 'reel.json').write_text(json.dumps(reel, indent=1), encoding='utf-8')
    print('wrote shots.json, frame.json, reel.json, cuts.json, build/notext/;', len(keys), 'counter keys')


if __name__ == '__main__':
    main()
