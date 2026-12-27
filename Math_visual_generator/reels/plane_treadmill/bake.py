"""plane_treadmill physics: a generic 4-seat high-wing light plane (1,000 kg, fixed-pitch propeller) takes off from a belt
that runs backwards at exactly the plane's ground speed ("the belt matches the plane").

Take-off roll (no wind, so airspeed = ground speed), integrated with RK4 at 1 ms:
  m_eff dv/dt = T(v) - D(v) - mu_r (W - L(v))
  T(v) = T0 - T1 v                        fixed-pitch prop: thrust falls off with airspeed
  D(v) = 1/2 rho v^2 S CD,  L(v) = 1/2 rho v^2 S CL   (CL = CL_ROLL on the roll, ramped to CL_ROT after VR)
  m_eff = m + k * sum(I / r^2)            the wheels must be spun up: k = 1 on a runway, k = 2 on the belt
                                          (rim speed against the belt = v + v_belt = 2v, so the wheels turn twice as fast)
The belt never touches the air: the propeller pushes on the air, so the only ways the belt can act are rolling friction
(the same force at any wheel speed) and the wheels' spin-up inertia (k = 2): that is the whole difference, ~1%.
Lift-off when L >= W. Then a simple climb: the flight-path angle eases to GAMMA over CLIMB_T s, v' = (T - D - W sin g) / m.
After lift-off the wheels spin down on their bearings only (friction torque TAU_BEARING).

Writes three/src/shots/data/plane_treadmill.json: per-frame (60 fps) table over the reel, and the numbers verify.py checks.
The reel starts mid-roll: reel t = sim t - T_SHIFT, chosen so lift-off lands at reel LOF_AT."""
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
OUT = HERE.parents[1] / 'three' / 'src' / 'shots' / 'data' / 'plane_treadmill.json'

KT = 0.514444                    # m/s per knot
G0, RHO = 9.80665, 1.225         # m/s^2; sea level, 15 C
M = 1000.0                       # kg (a generic 4-seat high-wing trainer, below a typical 1,089 kg max)
S, CD = 16.2, 0.045              # wing area m^2; drag coefficient on the roll (parasite + induced at roll attitude)
CL_ROLL, CL_ROT = 0.40, 1.30     # lift coefficient on the roll (flaps 10, level) and after rotation
VR = 52 * KT                     # rotate: the nose comes up
ROT_T = 1.2                      # s to rotate
T0, T1 = 2400.0, 18.3            # N, N/(m/s): static thrust and its fall-off with airspeed
MU_R = 0.02                      # rolling resistance (tyres on a hard surface; independent of wheel speed)
R_MAIN, I_MAIN = 0.222, 0.25     # main wheel radius m (6.00-6 tyre, 0.444 m across), inertia kg m^2 (x2 wheels)
R_NOSE, I_NOSE = 0.180, 0.10     # nose wheel (5.00-5 tyre)
TAU_BEARING = 0.4                # N m: bearing + tyre air friction once the wheels are off the belt
GAMMA = np.radians(7.0)          # climb angle (about 750 ft/min at 62 kt, a light plane at full power)
CLIMB_T = 1.5                    # s to pitch onto the climb path after lift-off
PITCH_ROT = np.radians(9.0)      # nose-up attitude after rotation
FPS, DUR, LOF_AT = 60, 20.0, 13.0


def i_wheels():
    return 2 * I_MAIN / R_MAIN ** 2 + I_NOSE / R_NOSE ** 2        # kg: the wheels' spin-up "mass" per unit k


def thrust(v):
    return T0 - T1 * v


def drag(v):
    return 0.5 * RHO * v * v * S * CD


def lift(v, cl):
    return 0.5 * RHO * v * v * S * cl


def roll(k, dt=0.001):
    """Take-off roll from standstill. k = 2 on the belt, 1 on a runway. Returns samples [t, x, v, cl] to lift-off."""
    m_eff = M + k * i_wheels()
    W = M * G0
    t, x, v, t_rot = 0.0, 0.0, 0.0, None
    out = []

    def cl_at(tt):
        return CL_ROLL if t_rot is None else CL_ROLL + (CL_ROT - CL_ROLL) * min(1.0, (tt - t_rot) / ROT_T)

    def acc(vv, tt):
        cl = cl_at(tt)
        return (thrust(vv) - drag(vv) - MU_R * max(0.0, W - lift(vv, cl))) / m_eff

    while True:
        out.append([t, x, v, cl_at(t)])
        if t_rot is None and v >= VR:
            t_rot = t
        if lift(v, cl_at(t)) >= W:
            return dict(t_lof=t, x_lof=x, v_lof=v, t_rot=t_rot, samples=np.array(out), m_eff=m_eff)
        k1 = acc(v, t); k2 = acc(v + k1 * dt / 2, t + dt / 2); k3 = acc(v + k2 * dt / 2, t + dt / 2); k4 = acc(v + k3 * dt, t + dt)
        x += dt * (v + dt / 6 * (k1 + k2 + k3))                     # RK4 on x' = v (position from the same stages)
        v += dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        t += dt


def climb(v0, t_end, dt=0.001):
    """After lift-off: path angle eases 0 -> GAMMA over CLIMB_T s. Returns [t since lift-off, ground dist, height, v, gamma]."""
    W = M * G0
    t, s, h, v = 0.0, 0.0, 0.0, v0
    out = []
    while t <= t_end + dt:
        g = GAMMA * min(1.0, t / CLIMB_T) ** 2 * (3 - 2 * min(1.0, t / CLIMB_T))
        out.append([t, s, h, v, g])
        a = (thrust(v) - drag(v) - W * np.sin(g)) / M
        s += v * np.cos(g) * dt; h += v * np.sin(g) * dt; v += a * dt; t += dt
    return np.array(out)


def rpm(rim_speed, r):
    return rim_speed / (2 * np.pi * r) * 60


def main():
    belt, runway = roll(2), roll(1)
    T_SHIFT = belt['t_lof'] - LOF_AT
    s = belt['samples']
    cl = climb(belt['v_lof'], DUR - LOF_AT + 0.1)
    t = np.arange(int(DUR * FPS) + 1) / FPS
    ts = t + T_SHIFT
    on = ts < belt['t_lof']
    x = np.where(on, np.interp(ts, s[:, 0], s[:, 1]), belt['x_lof'] + np.interp(ts - belt['t_lof'], cl[:, 0], cl[:, 1]))
    v = np.where(on, np.interp(ts, s[:, 0], s[:, 2]), np.interp(ts - belt['t_lof'], cl[:, 0], cl[:, 3]))
    h = np.where(on, 0.0, np.interp(ts - belt['t_lof'], cl[:, 0], cl[:, 2]))
    gam = np.where(on, 0.0, np.interp(ts - belt['t_lof'], cl[:, 0], cl[:, 4]))
    # attitude: level on the roll, the nose comes up over ROT_T after VR, then path angle + a steady angle of attack
    rot = np.clip((ts - belt['t_rot']) / ROT_T, 0, 1)
    pitch = PITCH_ROT * rot * rot * (3 - 2 * rot)
    pitch = np.where(on, pitch, np.maximum(pitch, gam + np.radians(3.0)))
    vb = np.where(on, v, np.interp(belt['t_lof'], s[:, 0], s[:, 2]) * 0 + v)        # the belt keeps matching the ground speed
    belt_pos = -x                                                                    # belt surface position (m, ground frame)
    # wheel spin (rad): on the belt the rim runs at v + v_belt = 2v; off it, it spins down on its bearings
    w_main_lof = 2 * belt['v_lof'] / R_MAIN
    w_nose_lof = 2 * belt['v_lof'] / R_NOSE
    dec_m, dec_n = TAU_BEARING / I_MAIN, TAU_BEARING / I_NOSE
    tau = np.maximum(0, ts - belt['t_lof'])
    ang_m = np.where(on, 2 * x / R_MAIN, 2 * belt['x_lof'] / R_MAIN + w_main_lof * tau - 0.5 * dec_m * tau ** 2)
    ang_n = np.where(on, 2 * x / R_NOSE, 2 * belt['x_lof'] / R_NOSE + w_nose_lof * tau - 0.5 * dec_n * tau ** 2)
    om_m = np.where(on, 2 * v / R_MAIN, w_main_lof - dec_m * tau)
    wheel_rpm = om_m * 60 / (2 * np.pi)
    runway_rpm = rpm(v, R_MAIN)                                                      # what the same wheel would read on a runway
    table = [[round(float(a), 4) for a in row] for row in zip(t, x, v, h, pitch, ang_m, ang_n, wheel_rpm, runway_rpm, belt_pos, on.astype(float))]
    res = dict(
        cols=['t', 'x', 'v', 'h', 'pitch', 'ang_main', 'ang_nose', 'wheel_rpm', 'runway_rpm', 'belt_pos', 'on_belt'],
        table=table, fps=FPS, dur=DUR, lof_at=LOF_AT, t_shift=T_SHIFT,
        rot_at=belt['t_rot'] - T_SHIFT,
        belt=dict(t_lof=belt['t_lof'], x_lof=belt['x_lof'], v_lof=belt['v_lof'], kt_lof=belt['v_lof'] / KT, m_eff=belt['m_eff']),
        runway=dict(t_lof=runway['t_lof'], x_lof=runway['x_lof'], v_lof=runway['v_lof'], kt_lof=runway['v_lof'] / KT, m_eff=runway['m_eff']),
        params=dict(M=M, S=S, CD=CD, CL_ROLL=CL_ROLL, CL_ROT=CL_ROT, VR_kt=VR / KT, T0=T0, T1=T1, MU_R=MU_R, R_MAIN=R_MAIN, I_MAIN=I_MAIN,
                    R_NOSE=R_NOSE, I_NOSE=I_NOSE, TAU_BEARING=TAU_BEARING, GAMMA_deg=float(np.degrees(GAMMA)), CLIMB_T=CLIMB_T, RHO=RHO, KT=KT),
    )
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, separators=(',', ':')), encoding='utf-8')
    for name, r in (('belt', belt), ('runway', runway)):
        print(f"{name:6s} lift-off {r['t_lof']:.2f} s after brake release, {r['x_lof']:.0f} m, {r['v_lof'] / KT:.1f} kt  (m_eff {r['m_eff']:.1f} kg)")
    print(f"belt costs {100 * (belt['t_lof'] / runway['t_lof'] - 1):+.2f}% time, {100 * (belt['x_lof'] / runway['x_lof'] - 1):+.2f}% distance")
    print(f"reel starts {T_SHIFT:.2f} s into the roll at {v[0] / KT:.1f} kt; rotate at reel {belt['t_rot'] - T_SHIFT:.2f} s; lift-off at reel {LOF_AT} s")
    print(f"wheel rpm at lift-off {rpm(2 * belt['v_lof'], R_MAIN):.0f} on the belt vs {rpm(belt['v_lof'], R_MAIN):.0f} on a runway")
    print(f"end: {v[-1] / KT:.1f} kt, {h[-1]:.1f} m up, {x[-1] - x[0]:.0f} m travelled in the reel")


if __name__ == '__main__':
    main()
