"""iss_falling (v2, Newton's cannon with an apple): the reel's numbers and motion -> three/src/shots/data/iss_falling.json
and the signature frame -> frame.json (verify.py re-checks them). v1 (the tower climb) is kept in v1/.

Part 1, the bet: gravity at height h is g(h) = g0 (R / (R + h))^2; at the ISS's 420 km it is 88%.
Part 2, why it floats: an apple thrown sideways from 420 km, no air (above almost all of it), Earth as a point mass
(two-body, RK4). 3, 6 and 7.4 km/s hit the ground farther and farther away; at the circular speed sqrt(GM / r) =
7.66 km/s it falls all the way around and comes back: an orbit, the ISS's own speed.
Each throw is shown with one constant time-lapse factor (its real flight time squeezed into its beats), so the speed
along each arc keeps its real profile.
"""
import json
import math
from pathlib import Path

HERE = Path(__file__).parent
OUT = HERE.parents[1] / 'three' / 'src' / 'shots' / 'data' / 'iss_falling.json'

R_KM = 6371.0            # mean Earth radius (NASA Earth fact sheet)
GM = 398600.4418         # km^3/s^2
H_ISS = 420.0            # km
TOWER = {'lat': 28.49, 'lon': -80.58}     # the throw starts above Cape Canaveral, heading east

EV = {'bet': 0.0, 'chips': 1.0, 'scale': 2.0, 'answer1': 3.5, 'q2': 4.5, 'throw1': 5.0, 'crash1': 6.5, 'throw2': 7.0, 'crash2': 9.0,
      'throw3': 9.5, 'crash3': 12.0, 'throw4': 12.5, 'payoff': 15.5, 'why': 17.5, 'photo': 19.5}
DUR = 22.0
SPEEDS = [3.0, 6.0, 7.4]
BEATS = [('throw1', 'crash1'), ('throw2', 'crash2'), ('throw3', 'crash3')]


def g_frac(h_km):
    return (R_KM / (R_KM + h_km)) ** 2


def v_circ():
    return math.sqrt(GM / (R_KM + H_ISS))


def fly(v, dt=0.25, tmax=8000.0):
    """(t, phi, r) samples of an apple thrown horizontally east at v km/s from R + 420 km, until it lands or tmax.
    phi = angle travelled around Earth's centre (rad, unwrapped)."""
    x, y, vx, vy, t = 0.0, R_KM + H_ISS, v, 0.0, 0.0

    def f(s):
        x, y, vx, vy = s
        r3 = math.hypot(x, y) ** 3
        return (vx, vy, -GM * x / r3, -GM * y / r3)
    out, turns, last = [(0.0, 0.0, R_KM + H_ISS)], 0.0, 0.0
    while t < tmax - 1e-9:
        h = min(dt, tmax - t)
        s = (x, y, vx, vy)
        k1 = f(s); k2 = f(tuple(a + h / 2 * b for a, b in zip(s, k1))); k3 = f(tuple(a + h / 2 * b for a, b in zip(s, k2)))
        k4 = f(tuple(a + h * b for a, b in zip(s, k3)))
        x, y, vx, vy = (a + h / 6 * (b + 2 * c + 2 * d + e) for a, b, c, d, e in zip(s, k1, k2, k3, k4))
        t += h
        raw = math.atan2(x, y)
        if raw < last - math.pi:
            turns += 2 * math.pi
        last = raw
        phi, r = raw + turns, math.hypot(x, y)
        if r <= R_KM:
            t0, p0, r0 = out[-1]
            k = (r0 - R_KM) / (r0 - r)
            out.append((t0 + k * h, p0 + k * (phi - p0), R_KM))
            return out, True
        out.append((t, phi, r))
    return out, False


def resample(samples, n=480):
    """n + 1 samples evenly spaced in time: [phi, r]."""
    T = samples[-1][0]
    res, j = [], 0
    for i in range(n + 1):
        t = T * i / n
        while j < len(samples) - 2 and samples[j + 1][0] < t:
            j += 1
        (ta, pa, ra), (tb, pb, rb) = samples[j], samples[j + 1]
        k = 0 if tb == ta else min(1.0, (t - ta) / (tb - ta))
        res.append([round(pa + k * (pb - pa), 7), round(ra + k * (rb - ra), 4)])
    return res


def throws():
    out = []
    for v, (a, b) in zip(SPEEDS, BEATS):
        s, landed = fly(v)
        assert landed
        T, phi = s[-1][0], s[-1][1]
        out.append({'v': v, 't_flight_s': T, 'phi_land': phi, 'range_km': R_KM * phi, 'at': EV[a], 'end': EV[b],
                    'lapse': T / (EV[b] - EV[a]), 'path': resample(s)})
    vc = v_circ()
    period = 2 * math.pi * (R_KM + H_ISS) / vc
    s, landed = fly(vc, dt=0.1, tmax=period)
    assert not landed
    rs = [r for _, _, r in s]
    out.append({'v': vc, 't_flight_s': period, 'phi_land': None, 'range_km': None, 'at': EV['throw4'], 'end': EV['payoff'],
                'lapse': period / (EV['payoff'] - EV['throw4']), 'r_min': min(rs), 'r_max': max(rs), 'phi_end': s[-1][1], 'path': resample(s)})
    return out


def main():
    th = throws()
    vc = v_circ()
    d = {'R': R_KM, 'h_iss': H_ISS, 'tower': TOWER, 'events': EV, 'dur': DUR, 'g_iss_pct': 100 * g_frac(H_ISS),
         'v_circ': vc, 'period_min': 2 * math.pi * (R_KM + H_ISS) / vc / 60, 'fall_1s_m': 0.5 * GM / (R_KM + H_ISS) ** 2 * 1000,
         'curve_drop_m': ((R_KM + H_ISS) - math.sqrt((R_KM + H_ISS) ** 2 - vc ** 2)) * 1000, 'throws': th}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(d))
    for t in th:
        print(f"v {t['v']:.2f} km/s: flight {t['t_flight_s'] / 60:5.1f} min, "
              + (f"lands {t['range_km']:6.0f} km away ({math.degrees(t['phi_land']):5.1f} deg)" if t['range_km'] else
                 f"never lands: {t['r_min'] - R_KM:.2f}-{t['r_max'] - R_KM:.2f} km up, back to {math.degrees(t['phi_end']):.2f} deg")
              + f", shown x{t['lapse']:.0f}")
    print(f"g at 420 km {d['g_iss_pct']:.2f}%, v_circ {vc:.3f} km/s, period {d['period_min']:.1f} min, "
          f"falls {d['fall_1s_m']:.2f} m in 1 s, curve drops {d['curve_drop_m']:.2f} m")

    # the signature frame: two bets. 1) gravity on the ISS? -> 'answer1'   2) then why does it float? -> the payoff
    keys = [[EV['bet'], None]]
    for i in range(13):                                    # 0 -> 420 km in 12 steps: 100% -> 88%, whole numbers
        keys.append([round(EV['scale'] + 0.15 + 1.2 * i / 12, 4), round(100 * g_frac(H_ISS * i / 12))])
    assert keys[-1][1] == 88 and keys[1][1] == 100
    keys.append([EV['q2'] + 0.3, None, 'THROW', ' km/s', 1])
    keys += [[EV[a], v, 'THROW', ' km/s', 1] for v, (a, _) in zip(SPEEDS, BEATS)]
    keys.append([EV['throw4'], round(vc, 1), 'THROW', ' km/s', 1])
    frame = {
        'header': [[EV['bet'], 'Is there gravity\non the ISS?'], [EV['answer1'], 'Yes. Almost *90%*.'],
                   [EV['q2'], 'Then why\ndoes it float?'], [EV['payoff'] + 0.1, 'It *never* lands.'],
                   [DUR - 0.6, 'Is there gravity\non the ISS?']],   # back to the bet just before the seam: the loop is seamless
        'counter': {'label': 'GRAVITY', 'unit': '%', 'decimals': 0, 'placeholder': '?', 'in': EV['chips'] - 0.2, 'out': EV['why'] + 0.2,
                    'keys': keys},
        'chips': [{'items': ['0%', '50%', '90%'], 'in': EV['chips'], 'out': EV['q2'], 'win': 2, 'win_at': EV['answer1'] + 0.1}],
        'mark': True,
    }
    (HERE / 'frame.json').write_text(json.dumps(frame, indent=1), encoding='utf-8')


if __name__ == '__main__':
    main()
