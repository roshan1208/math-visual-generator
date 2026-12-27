"""moon_orbit_sun reel v4 (REELS_PLANS #65, standalone): "Does the Moon's whole orbit fit inside the Sun?"
Reel v4 rework (MIXED5_BRIEF round 2): D On the brink, mission display, one unbroken shot, wows: impossible camera + light change.
Top-down over the Earth-Moon system, everything at one true scale. The Moon laps Earth with a fading trail (the orbit reads
without the word) while the real Sun (R 695,700 km) rises up the tall frame as a wall of fire. One unbroken camera:
  0-2.5     the wall surges up; it reaches the orbit right behind the racing Moon (a near miss)
  2.5-7     the wall climbs; Earth goes under at 6.0
  7-9.8     the impossible camera: a dive into the Moon (x22, true scale) as the wall rises behind it, a closest shave at 8.5
            (7,000 km), then back out
  10.5-12   the brink: the camera pushes onto the orbit's far side; the wall slows and nearly stalls 25,000 km short...
  12.0      ...then swallows the Moon: the whole orbit is inside, the frame floods with sunlight, the camera cranes out
  14.5-17.5 the Sun settles concentric: the orbit at 0.553 of its radius, 311,300 km to spare all round; 17.5-20 back to frame 0.

Writes, from one timeline (camera, Sun, Moon, counter, header and sound can't drift apart):
  three/src/shots/data/moon_orbit_sun_tl.json   per frame: scale, Earth's screen x/y, the Sun's offset, the Moon's angle, ...
  shots.json, frame.json, reel.json, cuts.json   the spec and the in-scene text steps (frame.json type.form = scene)
Run: python bake.py && python make_spec.py"""
import json
import math
from pathlib import Path

import numpy as np
from scipy.interpolate import PchipInterpolator

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
OUT = ROOT / 'three/src/shots/data/moon_orbit_sun_tl.json'
FPS, DUR = 60, 20.0
R_SUN = 695_700.0        # km, IAU 2015 nominal solar radius
A_MOON = 384_400.0       # km, the Moon's mean distance (NASA fact sheet): the orbit drawn as a circle of this radius
R_EARTH, R_MOON = 6_371.0, 1_737.4
X0 = 495.0               # Earth's screen x in the wide shot: the middle of the safe band (50..940)
RPX_B, YE_B = 330.0, 930.0       # the wide build: orbit radius on screen (px), Earth's screen y
RPX_P, YE_P = 262.0, 1010.0      # after the crane-out: the whole Sun (R 474 px) inside the frame
LIMB0, LIMB_LAND = 1352.0, 1318.0   # the wall's top on screen at frame 0 and after the first surge (px)
Z_RIDE, Z_BRINK = 22.0, 5.0         # camera zoom on the ride (the Moon ~72 px across) and at the brink
F_RIDE = (600.0, 880.0)             # the Moon's screen position on the ride
F_BRINK = (495.0, 690.0)            # the orbit's far side (top) on screen at the brink
C_RIDE = 7_000.0                    # km: the closest shave on the ride (Moon centre to the Sun's surface)
G_B, G_STALL, T_STALL = 80_000.0, 25_000.0, 11.7   # the brink: gap limb-top -> orbit-top (km) at 10.5 s, the stall, its time

EV = {'bet': 0.0, 'land': 0.5, 'near': 1.5, 'touch': 2.5, 'surge': 4.5, 'earth': 6.0, 'dive': 7.0, 'ride': 8.5,
      'climb': 9.5, 'brink': 10.5, 'payoff': 12.0, 'spare': 14.5, 'retract': 17.5}
SPARE_SWEEP = (14.5, 15.3)
RIDE_READ = (7.6, 9.25)             # the SUN'S EDGE readout beside the Moon on the ride

ease = lambda x: (lambda t: t * t * (3 - 2 * t))(min(1.0, max(0.0, x)))
ease5 = lambda x: (lambda t: t * t * t * (t * (6 * t - 15) + 10))(min(1.0, max(0.0, x)))
eout2 = lambda x: 1 - (1 - min(1.0, max(0.0, x))) ** 2
lerp = lambda a, b, u: a + (b - a) * u

# ---- the Moon: two laps per 20 s, time-lapse paced for the story (fast laps, slow-motion on the ride and the brink) ----------
# knots (t, angle deg, counter-clockwise from screen right, unwrapped); a monotone PCHIP, wrapped so the loop is C1-seamless
PHI_K = [(0.0, 150.0), (2.5, 279.0), (4.5, 325.0), (6.0, 352.0), (7.0, 365.0), (8.5, 371.0), (9.5, 380.0), (10.5, 414.0),
         (11.2, 440.0), (12.0, 450.0), (14.5, 570.0), (17.5, 725.0), (20.0, 870.0)]
LAP = PHI_K[-1][1] - PHI_K[0][1]
_PHI = PchipInterpolator([t - DUR for t, _ in PHI_K[-3:-1]] + [t for t, _ in PHI_K] + [t + DUR for t, _ in PHI_K[1:3]],
                         [p - LAP for _, p in PHI_K[-3:-1]] + [p for _, p in PHI_K] + [p + LAP for _, p in PHI_K[1:3]])


def phi(t):
    """the Moon's angle (deg, unwrapped): at the top of the orbit (90 + 360) on the payoff"""
    return float(_PHI(t))


def moon_xy(ph):
    """the Moon's position (km) from Earth, x right, y down the screen"""
    r = math.radians(ph)
    return A_MOON * math.cos(r), -A_MOON * math.sin(r)


def clearance(yc, ph):
    """the Moon's centre outside the Sun's surface (km) when the Sun's centre is yc km below Earth (< 0: swallowed)"""
    mx, my = moon_xy(ph)
    return math.hypot(mx, my - yc) - R_SUN


def yc_from_clearance(ph, c):
    """the Sun's centre below Earth (km) that leaves the Moon c km outside its surface (the Sun comes from below)"""
    mx, my = moon_xy(ph)
    return my + math.sqrt((R_SUN + c) ** 2 - mx * mx)


def coverage(yc):
    """share of the orbit circle inside the Sun's disc when the Sun's centre is yc km below Earth"""
    if yc <= R_SUN - A_MOON:
        return 1.0
    a = (A_MOON ** 2 + yc ** 2 - R_SUN ** 2) / (2 * A_MOON * yc)
    return 0.5 - math.asin(max(-1.0, min(1.0, a))) / math.pi


# ---- the wall: from 2.5 s to the brink it is placed by how far ahead of it the Moon is (km); never retreats (verify.py) ----
C_K = [(EV['touch'], clearance(A_MOON + R_SUN, phi(EV['touch']))),      # touches the orbit's bottom right behind the Moon
       (3.0, clearance(A_MOON + R_SUN - 14_000, phi(3.0))),             # the wall keeps climbing (never retreats) ...
       (3.6, clearance(A_MOON + R_SUN - 50_000, phi(3.6))),
       (EV['surge'], 90_000.0),                                         # ... but the Moon gets away
       (EV['earth'], clearance(R_SUN, phi(EV['earth']))),               # the limb reaches Earth
       (EV['dive'], 30_000.0),
       (EV['ride'], C_RIDE),                                            # the closest shave, on the ride
       (EV['climb'], 30_000.0),
       (EV['brink'], clearance(R_SUN - A_MOON + G_B, phi(EV['brink'])))]
_C = PchipInterpolator([t for t, _ in C_K], [c for _, c in C_K])


def gap(t):
    """the brink: the limb's top below the orbit's far side (km): slows and nearly stalls at 25,000 km, then the last surge"""
    if t < T_STALL:
        u = (t - EV['brink']) / (T_STALL - EV['brink'])
        return G_STALL + (G_B - G_STALL) * (1 - u) ** 2
    v = (t - T_STALL) / (EV['payoff'] - T_STALL)
    return G_STALL * (1 - v ** 3.1)


SB = RPX_B / A_MOON                 # px per km in the wide shot
SP = RPX_P / A_MOON


def s_wide(t):
    return SB * (0.985 + 0.015 * ease(t / EV['dive']))


def cam(t):
    """(px per km, Earth's screen x, Earth's screen y) for one unbroken camera move"""
    sw = s_wide(t)
    E0 = (X0, YE_B)
    if t < EV['dive'] or 9.8 <= t < 9.9:
        return sw, X0, YE_B
    mx, my = moon_xy(phi(t))
    mw = (X0 + sw * mx, YE_B + sw * my)                 # the Moon's screen position in the wide shot
    if t < 7.8:                                          # the dive: a log zoom while the Moon slides to its ride spot
        u = ease5((t - EV['dive']) / 0.8)
        s = sw * (SB * Z_RIDE / sw) ** u
        m = (lerp(mw[0], F_RIDE[0], u), lerp(mw[1], F_RIDE[1], u))
        return s, m[0] - s * mx, m[1] - s * my
    if t < 9.0:                                          # the ride: with the Moon, a slow push, the wall rising behind it
        u = ease((t - 7.8) / 1.2)
        s = SB * Z_RIDE * (1 + 0.15 * u)
        m = (F_RIDE[0], F_RIDE[1] - 30 * u)
        return s, m[0] - s * mx, m[1] - s * my
    if t < 9.8:                                          # back out to the wide shot
        u = ease5((t - 9.0) / 0.8)
        s1 = SB * Z_RIDE * 1.15
        s = s1 * (sw / s1) ** u
        m = (lerp(F_RIDE[0], mw[0], u), lerp(F_RIDE[1] - 30, mw[1], u))
        return s, m[0] - s * mx, m[1] - s * my
    if t < EV['payoff']:                                 # the brink: push onto the orbit's far side, then hold still (the gap shrinks)
        u = ease5((t - 9.9) / 0.9)
        s = SB * Z_BRINK ** u * (1 + 0.04 * ease((t - 10.8) / (EV['payoff'] - 10.8)))
        top = (lerp(X0, F_BRINK[0], u), lerp(YE_B - A_MOON * SB, F_BRINK[1], u))
        return s, top[0], top[1] + s * A_MOON
    if t < EV['spare']:                                  # the crane-out, anchored on the point where the Moon went in
        u = ease5((t - EV['payoff']) / 2.5)
        s0 = SB * Z_BRINK * 1.04
        s = s0 * (SP / s0) ** u
        top = (X0, lerp(F_BRINK[1], YE_P - RPX_P, u))
        return s, top[0], top[1] + s * A_MOON
    if t < EV['retract']:                                # the hold: a slow drift in
        return SP * (1 + 0.02 * ease((t - EV['spare']) / 3.0)), X0, YE_P
    u = ease5((t - EV['retract']) / (DUR - EV['retract']))   # back to frame 0 (seamless picture)
    s = SP * 1.02 * (s_wide(0) / (SP * 1.02)) ** u
    return s, X0, lerp(YE_P, YE_B, u)


S0 = s_wide(0.0)
YC0 = (LIMB0 - YE_B) / S0 + R_SUN                       # the Sun's centre below Earth at frame 0 (km)


def sun_yc(t):
    """the Sun's centre below Earth (km) at time t"""
    if t < EV['touch']:                                  # surges: up on 0.5, a nudge on 1.5, contact on 2.5 (the limb's depth in km)
        L0, L1 = (LIMB0 - YE_B) / S0, (LIMB_LAND - YE_B) / S0
        if t < EV['land']:
            return R_SUN + L0 + (L1 - L0) * eout2(t / EV['land'])
        u = (t - EV['land']) / (EV['touch'] - EV['land'])
        return R_SUN + L1 + (A_MOON - L1) * (0.55 * ease(u) + 0.45 * ease((t - EV['near']) / 1.0))
    if t < EV['brink']:
        return yc_from_clearance(phi(t), float(_C(t)))
    if t < EV['payoff']:
        return R_SUN - A_MOON + gap(t)
    yc_pay = R_SUN - A_MOON
    if t < EV['retract']:
        return yc_pay * (1 - eout2((t - EV['payoff']) / 2.4))
    return YC0 * ease5((t - EV['retract']) / (DUR - EV['retract']))


def km(x, step=1):
    return f"{int(round(x / step)) * step:,} km"


def prominence_angle(t=EV['ride']):
    """the limb angle (rad, screen y down, from the Sun's centre) of the point nearest the Moon at the closest shave: the ride's
    prominence arch is rooted just behind it"""
    mx, my = moon_xy(phi(t))
    return math.atan2(my - sun_yc(t), mx)


def state(t):
    s, ex, ey = cam(t)
    yc = sun_yc(t)
    ph = phi(t)
    return s, ex, ey, yc, ph, coverage(yc), clearance(yc, ph)


def event_times():
    ts = np.arange(int(DUR * FPS) + 1) / FPS
    out = {}
    for t in ts:
        s, ex, ey, yc, ph, cov, cl = state(float(t))
        if 'earth_in' not in out and yc - R_SUN <= 1e-6:
            out['earth_in'] = float(t)
        if 'contact' not in out and cov > 0:
            out['contact'] = float(t)
        if 'moon_in' not in out and t > 1 and cl <= 0:
            out['moon_in'] = float(t)
        if 'full' not in out and cov >= 1.0:
            out['full'] = float(t)
    return out


def main():
    ts = np.arange(int(DUR * FPS) + 1) / FPS
    frames = []
    for t in ts:
        s, ex, ey, yc, ph, cov, cl = state(float(t))
        frames.append([round(float(t), 4), round(s * 1e6, 6), round(ex, 3), round(ey, 3), round(yc, 2), round(ph % 360.0, 4),
                       round(cov, 6), round(cl, 1)])
    et = event_times()
    tl = {'ev': EV, 'dur': DUR, 'fps': FPS, 'R_SUN': R_SUN, 'A_MOON': A_MOON, 'R_EARTH': R_EARTH, 'R_MOON': R_MOON, 'X0': X0,
          'spare_sweep': SPARE_SWEEP, 'ride_read': RIDE_READ, 'prom_th': prominence_angle(), 'times': et, 'frames': frames,
          'cols': ['t', 'px_per_Mkm', 'earth_x', 'earth_y', 'sun_yc_km', 'moon_deg', 'coverage', 'clearance_km']}
    OUT.write_text(json.dumps(tl, separators=(',', ':')))
    print('wrote', OUT, OUT.stat().st_size // 1024, 'kB;', 'times', {k: round(v, 3) for k, v in et.items()})

    # counter: ORBIT INSIDE (floored share of the orbit inside the disc) from contact to the payoff, 15 changes a second; on the
    # ride it reads SUN'S EDGE (the Moon's distance from the Sun's surface, to 100 km); after the payoff ROOM TO SPARE
    keys = []
    for t in np.arange(EV['touch'] - 0.2, EV['payoff'] + 0.001, 1 / 15):
        t = round(float(t), 3)
        if RIDE_READ[0] <= t < RIDE_READ[1]:
            keys.append([t, km(clearance(sun_yc(t), phi(t)), 100), "SUN'S EDGE"])
        else:
            keys.append([t, f"{math.floor(coverage(sun_yc(t)) * 100 + 1e-9)}%", 'ORBIT INSIDE'])
    keys.append([EV['payoff'], '100%', 'ORBIT INSIDE'])
    a, b = SPARE_SWEEP
    for t in np.arange(a, b, 1 / 15):
        keys.append([round(float(t), 3), km((R_SUN - A_MOON) * ease((t - a) / (b - a)), 100), 'ROOM TO SPARE'])
    keys.append([b, km(R_SUN - A_MOON), 'ROOM TO SPARE'])
    frame = {
        'header': [[0.0, "MOON'S ORBIT:\nFITS IN THE SUN?"], [EV['payoff'], "IT *FITS*, WITH\nROOM TO SPARE!"]],
        'counter': {'label': 'ORBIT INSIDE', 'in': 2.3, 'out': EV['retract'], 'keys': keys},
        # Reel v4 §7: the hero draws the text as a spacecraft mission display (thin condensed type, reticles, telemetry ticks)
        'type': {'form': 'scene', 'font': "Bahnschrift, 'DIN Alternate', 'Segoe UI', sans-serif", 'weight': 300, 'stretch': 75,
                 'size': 127, 'color': '#EAF6FF', 'accent': '#8FE3FF', 'spacing': 3, 'entrance': 'type-in'},
        'mark': True,
    }
    (HERE / 'frame.json').write_text(json.dumps(frame, indent=1), encoding='utf-8')

    # harp + solar rumble bed in E flat: a rolling harp arpeggio that climbs a step per stage, a deep plasma rumble that swells with
    # the wall, a sustained low string pad; it thins to a held breath at the stall; E flat minor turning E flat major on the payoff
    arp = [51, 58, 63, 66, 70, 75, 70, 66]
    sound = {
        'tail': 0.8,
        'cuts': {
            'bet': [['logo_sting()', 0.9], ['mo_flare(1, 1.0)', 0.55], ['mo_gliss(51, 75, 0.45, 1)', 0.35]],
            'land': [['mo_thud(2, 0.8)', 0.6], ['mo_harp(hz(63), 1.6)', 0.3]],
            'near': [['mo_gliss(58, 70, 0.35, 3, False)', 0.3], ['mo_harp(hz(66), 1.4)', 0.25]],
            'touch': [['mo_flare(4, 0.9)', 0.6], ['mo_harp(hz(70), 2.0)', 0.4], ['mo_thud(4, 0.6)', 0.45]],
            'surge': [['mo_gliss(55, 79, 0.5, 5)', 0.35], ['mo_thud(5, 0.6)', 0.45]],
            'earth': [['mo_swallow(6, 1.0)', 0.75], ['mo_harp(hz(75), 2.2)', 0.4], ['mo_thud(6, 0.9)', 0.5]],
            'dive': [['whoosh(0.9, 7, True)', 0.45], ['mo_gliss(63, 87, 0.7, 7)', 0.3]],
            'ride': [['mo_flare(8, 1.2)', 0.7], ['mo_thud(8, 1.0)', 0.55], ['mo_harp(hz(78), 2.0)', 0.3]],
            'climb': [['whoosh(0.8, 9, False)', 0.4], ['mo_harp(hz(75), 2.0)', 0.3]],
            'brink': [['held_breath(1.4, 10)', 0.4], ['mo_harp(hz(77), 1.8)', 0.28]],
            'payoff': [['logo_chime()', 0.9], ['mo_swallow(11, 1.4)', 0.8], ['drop_hit()', 0.7], ['mo_gliss(51, 87, 0.8, 11, True, True)', 0.4],
                       ['bell(hz(63), 4.0)', 0.26], ['bell(hz(67), 4.0)', 0.22, -0.2], ['bell(hz(70), 4.0)', 0.22, 0.2]],
            'spare': [['mo_gliss(63, 82, 0.6, 12, True, True)', 0.32], ['mo_harp(hz(82), 2.4)', 0.3]],
            'retract': [['whoosh(2.0, 13, False)', 0.3], ['mo_harp(hz(70), 2.4)', 0.22]],
            '*': [],
        },
        'bed': [
            {'sound': 'mo_rumble(payoff + 0.3, 21, 0.35, 1.0)', 'at': 0, 'gain': 0.5},
            {'sound': 'mo_rumble(DUR - payoff + 1.0, 22, 1.0, 0.45)', 'at': 'payoff', 'gain': 0.35},
            {'sound': 'mo_strings([39, 46, 51, 54], 0.0, payoff, payoff + 0.8, 0.05)', 'at': 0, 'gain': 1.0},
            {'sound': 'mo_strings([39, 46, 51, 55, 58], payoff, LONG, LONG, 0.06)', 'at': 0, 'gain': 1.0},
            {'sound': f"mo_harp(hz({arp}[i % 8] + (0 if h < touch else 2 if h < earth else 3 if h < brink else 5)), 1.2, 0.8)",
             'every': ['0.25', 'brink + 0.7', '0.25'], 'gain': '0.05 + 0.03 * (i % 4 == 0)', 'pan': '0.35 * np.sin(i * 0.9)'},
            {'sound': 'mo_harp(hz([63, 67, 70, 75, 79, 82, 79, 75][i % 8]), 1.8, 0.7)', 'every': ['payoff + 0.25', 'DUR - 0.4', '0.25'],
             'gain': '0.05 + 0.02 * (i % 4 == 0)', 'pan': '0.35 * np.sin(i * 1.3)'},
            {'sound': 'riser(1.3, 3, 0.9)', 'at': 'payoff - 1.3', 'gain': 0.32},
            {'sound': 'sub_drop(3.0)', 'at': 'payoff', 'gain': 0.45},
        ],
        'master': {'a_reverb': [1.6, 0.16], 'b_reverb': [2.8, 0.24], 'a_drive': 1.15, 'b_drive': 1.15},
    }
    events = sorted([[v, k] for k, v in EV.items()])
    spec = {
        'name': 'moon_orbit_sun_reel', 'kind': 'reel', 'look': 'sun_face',
        'about': "Does the Moon's whole orbit fit inside the Sun? Reel v4: on the brink, one unbroken top-down shot at true scale. "
                 'The real Sun (R 695,700 km, NASA SDO/HMI image) rises over the Earth-Moon system while the Moon laps Earth; a dive '
                 'rides with the Moon as the wall nearly catches it (7,000 km), the wall stalls short of the far side, then swallows '
                 'the Moon: the orbit (r 384,400 km) is 100% inside, at 0.553 of the radius, 311,300 km to spare. REELS_PLANS #65.',
        'dur': DUR, 'bpm': 120.0, 'design': [1080, 1920], 'bg': '#070B18',
        'beat_source': 'own 120 BPM grid (no trend sound)',
        'events': events, 'payoff': 'payoff', 'ranges': {}, 'vars': {}, 'hero_props': {},
        'remotion_flags': {'concurrency': '2', 'scale': '2', 'gl': 'angle'},
        # a full-bleed Sun: the photosphere and its glow run into every UI band by design; verify.py overlay_safe() checks
        # that every overlay (orbit, markers, labels, HUD) sits in the safe band on every frame instead
        'safe_scenery': [[220, 1500]], 'safe_floor': [[0.0, DUR]],
        'shots': [{'template': 'hero:moon_orbit_sun_reel', 'custom': 'three/src/shots/moon_orbit_sun_reel.tsx',
                   'note': 'true-scale Sun face (NASA SDO/HMI) rising over the true-scale Earth-Moon orbit; one unbroken camera '
                           '(dive onto the Moon, brink push, crane-out); mission-display text drawn in the scene',
                   'params': {}}],
        'sound': sound,
    }
    (HERE / 'shots.json').write_text(json.dumps(spec, indent=1), encoding='utf-8')
    (HERE / 'reel.json').write_text(json.dumps({'name': spec['name'], 'engine': 'remotion', 'comp': 'spec-shot', 'dur': DUR,
                                                'spec': 'shots.json', 'props': {}, 'remotion_flags': spec['remotion_flags'],
                                                'safe_scenery': spec['safe_scenery'], 'safe_floor': spec['safe_floor']}, indent=1), encoding='utf-8')
    # the no-text twin (Reel v4 §2): the same spec rendered with every text item off, into notext/build/
    (HERE / 'notext').mkdir(exist_ok=True)
    (HERE / 'notext/reel.json').write_text(json.dumps({'name': spec['name'] + '_notext', 'engine': 'remotion', 'comp': 'spec-shot',
                                                       'dur': DUR, 'spec': '../shots.json', 'props': {'notext': True},
                                                       'remotion_flags': spec['remotion_flags']}, indent=1), encoding='utf-8')
    (HERE / 'cuts.json').write_text(json.dumps({'cuts': [t for t, _ in events]}), encoding='utf-8')
    print('wrote shots.json, frame.json, reel.json, notext/reel.json, cuts.json;', len(keys), 'counter keys; prominence at',
          round(math.degrees(tl['prom_th']), 2), 'deg')
    for t in (0, 0.5, 1.5, 2.0, 2.5, 3.5, 4.5, 5.5, 6.0, 7.0, 7.5, 8.0, 8.5, 9.0, 9.5, 10.0, 10.5, 11.0, 11.5, 11.7, 11.9, 12, 13, 14.5, 17.5, 19, 20):
        s, ex, ey, yc, ph, cov, cl = state(t)
        print(f'  t {t:5.2f}  zoom {s / SB:5.2f}  earth ({ex:7.1f},{ey:7.1f})  limb_top_y {ey + (yc - R_SUN) * s:8.1f}  R_px {R_SUN * s:7.1f}'
              f'  moon {ph % 360:6.1f} ({phi(t + 1e-3) * 1000 - phi(t) * 1000:5.1f} deg/s)  cover {cov * 100:5.1f}%  clear {cl:9.0f} km')


if __name__ == '__main__':
    main()
