"""jump_space physics: the same standing jump (3.0 m/s straight up from the ground) on the Moon, Ceres, Deimos and Bennu.
Each jump is integrated (RK4, fixed small steps) in the body's own rotating frame:
  a = -GM r/|r|^3 - 2 w x v - w x (w x r)                      (Moon, Ceres, Bennu: spin about +z)
  Deimos: Hill's equations in its orbit frame (it is tidally locked, so that frame is its body frame):
  x'' - 2n y' - 3n^2 x = gx,  y'' + 2n x' = gy,  z'' + n^2 z = gz   (x away from Mars, y along the orbit, z orbit normal)
Writes three/src/shots/data/jump_space.json (the hero plays it back) and prints the numbers verify.py re-checks.
Earth is the reference only (46 cm), shown as the counter's first value."""
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
OUT = HERE.parents[1] / 'three' / 'src' / 'shots' / 'data' / 'jump_space.json'
V0 = 3.0                                      # m/s take-off, the same everywhere (a 46 cm standing jump on Earth)

# GM in m^3/s^2, mean radius in m, sidereal spin period in s (sources in UPLOAD.md / verify.py)
WORLDS = {
    'earth': dict(GM=3.986004418e14, R=6.3710e6, P=86164.1, lat=0.0),
    'moon': dict(GM=4.9028e12, R=1.7374e6, P=2360591.5, lat=0.0),
    'ceres': dict(GM=6.26284e10, R=4.697e5, P=9.074170 * 3600, lat=45.0),
    'deimos': dict(GM=6.6743e-11 * 1.4762e15, R=6.2e3, P=30.312 * 3600, site=(-0.259, 0.0, 0.966)),  # 75 deg from sub-Mars toward the pole: Mars 15 deg above the horizon
    'bennu': dict(GM=4.892, R=245.0, P=4.296057 * 3600, lat=20.7),
}
GM_MARS, A_DEIMOS = 4.282837e13, 2.3458e7


def accel_spin(GM, w):
    W = np.array([0, 0, w])
    return lambda r, v: -GM * r / np.linalg.norm(r) ** 3 - 2 * np.cross(W, v) - np.cross(W, np.cross(W, r))


def accel_hill(GM, n):
    def f(r, v):
        g = -GM * r / np.linalg.norm(r) ** 3
        return g + np.array([2 * n * v[1] + 3 * n * n * r[0], -2 * n * v[0], -n * n * r[2]])
    return f


def fly(acc, r0, v0, R, dt0, tmax, rec=0.0, grow=0.0):
    """RK4 until it comes back to the surface (or tmax). Returns samples [t, height, lateral] every `rec` s."""
    r, v, t = r0.astype(float), v0.astype(float), 0.0
    up0 = r0 / np.linalg.norm(r0)
    out, nxt = [], 0.0
    hmax = 0.0
    while t < tmax:
        dt = dt0 * (1 + grow * t)          # Bennu: the step grows as the jumper drifts away (forces fall off as 1/r^2)
        if rec and grow:
            rec_now = max(rec, 0.02 * t)
        else:
            rec_now = rec
        if t >= nxt:
            h = np.linalg.norm(r) - R
            lat = np.linalg.norm(r / np.linalg.norm(r) - up0) * R
            out.append([t, h, lat]); nxt += rec_now
        k1v = acc(r, v); k1r = v
        k2v = acc(r + k1r * dt / 2, v + k1v * dt / 2); k2r = v + k1v * dt / 2
        k3v = acc(r + k2r * dt / 2, v + k2v * dt / 2); k3r = v + k2v * dt / 2
        k4v = acc(r + k3r * dt, v + k3v * dt); k4r = v + k3v * dt
        r = r + dt / 6 * (k1r + 2 * k2r + 2 * k3r + k4r); v = v + dt / 6 * (k1v + 2 * k2v + 2 * k3v + k4v); t += dt
        h = np.linalg.norm(r) - R
        hmax = max(hmax, h)
        if h < 0 and t > dt0 * 4:
            out.append([t, 0.0, np.linalg.norm(r / np.linalg.norm(r) - up0) * R])
            return dict(t=t, hmax=hmax, landed=True, samples=out, r=r, v=v)
    return dict(t=t, hmax=hmax, landed=False, samples=out, r=r, v=v)


def site(lat_deg, R):
    la = np.radians(lat_deg)
    return np.array([np.cos(la), 0, np.sin(la)]) * R


def jump(name, dt=None, tmax=None, rec=None, grow=0.0):
    w = WORLDS[name]
    GM, R = w['GM'], w['R']
    if name == 'deimos':
        n = np.sqrt(GM_MARS / A_DEIMOS ** 3)
        u = np.array(w['site']); u /= np.linalg.norm(u)
        acc, r0 = accel_hill(GM, n), u * R
    else:
        acc, r0 = accel_spin(GM, 2 * np.pi / w['P']), site(w['lat'], R)
    v0 = r0 / np.linalg.norm(r0) * V0
    g0 = GM / R ** 2
    flat_t = 2 * V0 / g0
    dt = dt or flat_t / 4000
    tmax = tmax or flat_t * 20
    return fly(acc, r0, v0, R, dt, tmax, rec or flat_t / 400, grow), g0


def main():
    res = {}
    for name in ('earth', 'moon', 'ceres', 'deimos'):
        j, g0 = jump(name)
        res[name] = dict(g=g0, h_max=j['hmax'], t_flight=j['t'], landed=j['landed'], drift_m=j['samples'][-1][2],
                         path=[[round(a, 3), round(b, 4)] for a, b, _ in j['samples'][::2]])
        print(f"{name:7s} g={g0:.5f} m/s2  h_max={j['hmax']:.3f} m  flight={j['t']:.1f} s ({j['t'] / 60:.1f} min)  landed={j['landed']}  drift={j['samples'][-1][2]:.1f} m")
    # Deimos without Mars (no tide, no spin): how much Mars changes the answer
    w = WORLDS['deimos']
    u = np.array(w['site']); u /= np.linalg.norm(u)
    alone = fly(accel_spin(w['GM'], 0.0), u * w['R'], u * V0, w['R'], 0.5, 1e6, 60)
    res['deimos']['h_max_no_mars'] = alone['hmax']; res['deimos']['t_no_mars'] = alone['t']
    print(f"deimos without Mars: h_max={alone['hmax']:.1f} m flight={alone['t'] / 60:.1f} min")
    # Bennu: it never comes back. Escape speed, and the distance after given times.
    w = WORLDS['bennu']
    v_esc = np.sqrt(2 * w['GM'] / w['R'])
    # inertial frame: take-off velocity = 3 m/s up + the ground's spin velocity (w x r0); height |r| - R is the same in both frames
    r0 = site(w['lat'], w['R']); W = np.array([0, 0, 2 * np.pi / w['P']])
    j = fly(accel_spin(w['GM'], 0.0), r0, r0 / np.linalg.norm(r0) * V0 + np.cross(W, r0), w['R'], 0.005, 86400 * 2, 0.5, 0.05)
    g0 = w['GM'] / w['R'] ** 2
    s = np.array(j['samples'])
    at = {lab: float(np.interp(T, s[:, 0], s[:, 1])) for lab, T in (('1 s', 1), ('10 s', 10), ('1 min', 60), ('10 min', 600), ('1 h', 3600), ('1 day', 86400))}
    vf = np.linalg.norm(j['v'])
    res['bennu'] = dict(g=g0, v_esc=v_esc, landed=j['landed'], v_left=float(vf), after=at,
                        path=[[round(a, 2), round(b, 3)] for a, b, _ in s])
    print(f"bennu   g={g0:.6f} m/s2  v_esc={v_esc:.4f} m/s  landed={j['landed']}  v after 2 days={vf:.3f} m/s")
    for k, v in at.items():
        print(f"   after {k:6s}: {v:,.1f} m")
    res['v0'] = V0
    res['worlds'] = WORLDS
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, separators=(',', ':')))
    print('wrote', OUT, OUT.stat().st_size // 1024, 'kB')


if __name__ == '__main__':
    main()
