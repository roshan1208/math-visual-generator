"""The Earth's death spiral for the v2 thumbnail B: an orbit under a 1/r^3 pull (4 directions of space) started
slightly slow, integrated until it reaches the Sun's surface; ~7 laps as in the video."""
import numpy as np


def props(name, p):
    if name != "B":
        return p
    # 1/r^3 pull, k chosen so a circular orbit at r0 has speed 1; start at 0.985 of that: it spirals in
    r0, k = 4.2, 4.2 ** 2
    pos, vel = np.array([r0, 0.0]), np.array([0.0, 0.9991 * np.sqrt(k) / r0])
    pts, h, ang, last = [pos.copy()], 2e-3, 0.0, 0.0
    while np.linalg.norm(pos) > 1.25 and len(pts) < 3000000:
        acc = lambda x: -k * x / np.linalg.norm(x) ** 4
        v2 = vel + 0.5 * h * acc(pos); pos = pos + h * v2; vel = v2 + 0.5 * h * acc(pos)
        pts.append(pos.copy())
    pts = np.array(pts)
    laps = np.unwrap(np.arctan2(pts[:, 1], pts[:, 0]))[-1] / (2 * np.pi)
    # stop late in the spiral where the Earth is on the camera's side of the Sun (world z = -y > 0, i.e. y < 0)
    n0 = int(len(pts) * p.pop("upto", 0.9))
    ang = np.arctan2(pts[n0:, 1], pts[n0:, 0])
    stop = n0 + int(np.argmin(np.abs(np.angle(np.exp(1j * (ang - np.radians(p.pop("side", -70))))))))
    sub = pts[:stop:max(1, stop // 900)]
    e = pts[stop]
    p.update(spiral=[[float(x), float(-y)] for x, y in sub], earth=[float(e[0]), 0.0, float(-e[1])])
    print(f"why_three spiral: {laps:.1f} laps")
    return p
