"""iss_falling: the reel's numbers and motion -> three/src/shots/data/iss_falling.json (verify.py re-checks them).

Gravity at height h above the surface: g(h) = g0 * (R / (R + h))^2 (inverse square; R = mean Earth radius).
The ISS: circular orbit at h_iss, v = sqrt(GM / r), period 2 pi r / v. Each second it falls 0.5 g(h) t^2 toward
Earth while it moves v sideways, and over that distance the curved surface drops away by about v^2 / (2 r): the same
amount, so it never gets closer ("falling and missing").
The ground apple: dropped from rest, free fall (no drag over ~1.5 m), one small bounce on the grass (e = 0.15),
then rest. The elevator: an imagined 420 km tower at Cape Canaveral; the car's climb is time-lapsed (eased).
"""
import json
import math
from pathlib import Path

HERE = Path(__file__).parent
OUT = HERE.parents[1] / 'three' / 'src' / 'shots' / 'data' / 'iss_falling.json'

R_KM = 6371.0            # mean Earth radius (NASA Earth fact sheet: volumetric mean radius 6371.0 km)
GM = 3.986004418e14      # m^3/s^2 (IERS / WGS84)
G0 = 9.80665             # standard gravity, m/s^2
H_ISS = 420.0            # km: the ISS's typical height (NASA: "about 250 miles" / ~400-420 km)
TOWER = {'lat': 28.49, 'lon': -80.58}     # Cape Canaveral (Space Launch Complex area)

EV = {'bet': 0.0, 'thud': 0.5, 'chips': 1.0, 'tower': 3.0, 'go': 3.5, 'top': 12.5, 'payoff': 13.0,
      'why': 15.5, 'back': 19.0, 'photo': 20.5}
DUR = 22.0
HZ = 60


def g_frac(h_km):
    return (R_KM / (R_KM + h_km)) ** 2


def smoother(u):
    u = min(1.0, max(0.0, u))
    return u * u * u * (u * (6 * u - 15) + 10)


def car_h(t):
    """Car height (km) at reel time t: parked at the base, then an eased climb from 'go' to 'top'."""
    return H_ISS * smoother((t - EV['go']) / (EV['top'] - EV['go']))


def counter_keys():
    """(time, value) each time the shown percentage (one decimal) changes during the climb (ticks on screen)."""
    keys, last = [(EV['tower'], 100.0)], 100.0
    n = int((EV['top'] - EV['go']) * 2400)
    for i in range(n + 1):
        t = EV['go'] + i / 2400
        v = round(100 * g_frac(car_h(t)), 1)
        if v != last:
            keys.append((round(t, 4), v))
            last = v
    assert keys[-1][1] == round(100 * g_frac(H_ISS), 1)
    return keys


def apple_drop():
    """Ground apple height above the grass (m), sampled at HZ from t=-0.05 (release) to 'chips' + 2 s."""
    t_land = EV['thud']
    t_rel = -0.05
    h0 = 0.5 * G0 * (t_land - t_rel) ** 2
    v_land = G0 * (t_land - t_rel)
    e = 0.15
    v_up = e * v_land
    t_hop = 2 * v_up / G0
    ys = []
    for i in range(int(3.0 * HZ) + 1):
        t = i / HZ
        if t < t_land:
            s = t - t_rel
            y = h0 - 0.5 * G0 * s * s
        elif t < t_land + t_hop:
            s = t - t_land
            y = v_up * s - 0.5 * G0 * s * s
        else:
            y = 0.0
        ys.append(round(max(0.0, y), 5))
    return {'h0': h0, 't_release': t_rel, 'v_land': v_land, 'e': e, 't_hop': t_hop, 'y': ys}


def iss():
    r = (R_KM + H_ISS) * 1000
    v = math.sqrt(GM / r)
    period = 2 * math.pi * r / v
    g_here = GM / r ** 2
    fall_1s = 0.5 * g_here                      # m fallen in the first second
    curve_drop = r - math.sqrt(r * r - v * v)   # m the circle falls below the tangent after moving v metres
    return {'v_ms': v, 'v_kmh': v * 3.6, 'period_min': period / 60, 'g_ms2': g_here, 'g_frac': g_here / (GM / (R_KM * 1000) ** 2),
            'fall_1s_m': fall_1s, 'curve_drop_m': curve_drop}


def main():
    d = {
        'R': R_KM, 'h_iss': H_ISS, 'tower': TOWER, 'events': EV, 'dur': DUR, 'hz': HZ,
        'g_iss_pct': 100 * g_frac(H_ISS), 'counter': counter_keys(),
        'marks_km': [0, 100, 200, 300, 420], 'marks_pct': [round(100 * g_frac(h)) for h in [0, 100, 200, 300, 420]],
        'apple': apple_drop(), 'iss': iss(),
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(d, indent=1))
    # the signature frame (three/src/kit/frame.tsx): the bet, the counter (gravity at the car's height), the chips, the answer
    frame = {
        'question': 'Is there gravity\non the ISS?',
        'answer': {'text': 'Yes. Almost *90%*.', 'at': EV['payoff'] + 0.15},
        'counter': {'label': 'GRAVITY', 'unit': '%', 'decimals': 1, 'placeholder': '?', 'in': EV['chips'] - 0.2, 'out': EV['why'] + 0.2,
                    'keys': [[EV['bet'], None]] + [[t, v] for t, v in d['counter']]},
        'chips': {'items': ['0%', '50%', '90%'], 'in': EV['chips'], 'hide': [[EV['tower'] - 0.2, EV['payoff'] + 0.45]],
                  'win': 2, 'win_at': EV['payoff'] + 0.6, 'out': EV['why'] + 0.2},
        'mark': True,
    }
    (HERE / 'frame.json').write_text(json.dumps(frame, indent=1), encoding='utf-8')
    # the counter's clicks in the score: a firm click per whole percent, a faint one per tenth (shots.json sound bed)
    sp = HERE / 'shots.json'
    shots = json.loads(sp.read_text(encoding='utf-8'))
    keys = d['counter'][1:]
    whole = [t for t, v in keys if abs(v - round(v)) < 1e-6]
    tenth = [t for t, v in keys if abs(v - round(v)) >= 1e-6]
    for it in shots['sound']['bed']:
        if it.get('id') == 'ticks_whole':
            it['each'] = whole
        if it.get('id') == 'ticks_tenth':
            it['each'] = tenth
    sp.write_text(json.dumps(shots, indent=1, ensure_ascii=False), encoding='utf-8')
    print(f"g at {H_ISS:.0f} km = {d['g_iss_pct']:.2f}% ; counter {d['counter'][0]} .. {d['counter'][-1]} ({len(d['counter'])} keys)")
    i = d['iss']
    print(f"ISS v = {i['v_ms']:.0f} m/s ({i['v_kmh']:.0f} km/h), period {i['period_min']:.1f} min, falls {i['fall_1s_m']:.2f} m in 1 s, "
          f"curve drops {i['curve_drop_m']:.2f} m")
    a = d['apple']
    print(f"apple drop h0 = {a['h0']:.3f} m, lands {a['v_land']:.2f} m/s, hop {a['t_hop']:.3f} s")


if __name__ == '__main__':
    main()
