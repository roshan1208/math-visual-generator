"""Physics checks for the black hole proof shot.
usage: python checks.py shadow <mask.png> <t>      shadow radius from a mode-1 mask vs b_c = sqrt(27)
       python checks.py doppler <t> [step]           independent float64 tracer: first disk image, g and g^4 F
The tracer here is written separately from the shader: float64 RK4 with a 5x finer step, and disk crossings
found by a sign change of the height (not the shader's analytic crossing angle)."""
import json, math, sys
import numpy as np

W, H = 1920, 1080
BC = math.sqrt(27)


def cam(t):  # mirrors camAt() in three/src/shots/black_hole_proof.tsx
    az = -8 + 1.0 * t + 1.2 * max(0, t - 7) ** 2
    th = 80.5 - 0.35 * max(0, t - 7) ** 2
    return 88 - 0.6 * t, math.radians(az), math.radians(th), 21.0


def shadow(mask, t):
    from PIL import Image
    m = np.asarray(Image.open(mask).convert('L'), dtype=np.float64) / 255.0
    r, az, th, fov = cam(t)
    dark = 1.0 - m
    area = dark.sum()                               # 16-spp coverage: sub-pixel accurate
    ys, xs = np.nonzero(dark > 0.5)
    cx, cy = (np.average(np.arange(W), weights=dark.sum(0)), np.average(np.arange(H), weights=dark.sum(1)))
    rpx = math.sqrt(area / math.pi)
    f = (H / 2) / math.tan(math.radians(fov / 2))
    alpha = math.atan(rpx / f)
    b = r * math.sin(alpha) / math.sqrt(1 - 2 / r)  # static observer at r: b = r sin(alpha) / sqrt(1 - 2/r)
    pred_alpha = math.asin(BC * math.sqrt(1 - 2 / r) / r)
    out = dict(t=t, r_cam=r, area_px=area, centre=(cx - (W - 1) / 2, cy - (H - 1) / 2), radius_px=rpx,
               radius_px_pred=f * math.tan(pred_alpha), b_measured=b, b_c=BC, err_pct=100 * (b / BC - 1),
               extent_x=(xs.max() - xs.min() + 1) / 2, extent_y=(ys.max() - ys.min() + 1) / 2)
    print(json.dumps(out, indent=1))


def doppler(t, step=4, h=0.004):
    r0, az, th, fov = cam(t)
    C = r0 * np.array([math.sin(th) * math.sin(az), math.cos(th), math.sin(th) * math.cos(az)])
    F = -C / np.linalg.norm(C)
    R = np.array([-F[2], 0, F[0]]); R /= np.linalg.norm(R); U = np.cross(R, F)
    tan = math.tan(math.radians(fov / 2))
    X, Y = np.meshgrid(np.arange(0, W, step), np.arange(0, H, step))
    X, Y = X.ravel(), Y.ravel()
    nx = (X + 0.5) / W * 2 - 1
    ny = (H - 1 - Y + 0.5) / H * 2 - 1
    d = F + (nx * tan * W / H)[:, None] * R + (ny * tan)[:, None] * U
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    e1 = C / r0
    ca = d @ e1
    e2 = d - ca[:, None] * e1; sa = np.linalg.norm(e2, axis=1); e2 /= sa[:, None]
    u0 = 1 / r0; fz = math.sqrt(1 - 2 * u0)
    b = r0 * sa / fz
    k = -d                                           # photon momentum direction at the camera
    L = np.cross(C, k); lam = L[:, 1] / np.linalg.norm(L, axis=1) * b
    u = np.full(len(X), u0); du = -u0 * fz * ca / sa
    phi = 0.0
    hit_r = np.full(len(X), np.nan); alive = np.ones(len(X), bool)
    acc = lambda uu: 3 * uu * uu - uu
    y_prev = np.full(len(X), e1[1] / u0)           # height of the photon above the disk plane
    for i in range(int(20 / h)):
        k1u, k1v = du, acc(u)
        k2u, k2v = du + 0.5 * h * k1v, acc(u + 0.5 * h * k1u)
        k3u, k3v = du + 0.5 * h * k2v, acc(u + 0.5 * h * k2u)
        k4u, k4v = du + h * k3v, acc(u + h * k3u)
        un = u + h / 6 * (k1u + 2 * k2u + 2 * k3u + k4u)
        dn = du + h / 6 * (k1v + 2 * k2v + 2 * k3v + k4v)
        phi += h
        with np.errstate(divide='ignore', invalid='ignore'):
            y = (math.cos(phi) * e1[1] + math.sin(phi) * e2[:, 1]) / un
        cross = alive & (un > 0) & (np.sign(y) != np.sign(y_prev))
        if cross.any():
            fr = y_prev[cross] / (y_prev[cross] - y[cross])          # linear in the height
            uc = u[cross] + fr * (un[cross] - u[cross])
            hit_r[cross] = 1 / uc
            alive[cross] = False
        alive &= (un > 0) & (un < 0.5)
        u, du, y_prev = un, dn, y
        if not alive.any():
            break
    ok = (hit_r > 6) & (hit_r < 22)
    r = hit_r
    Om = r ** -1.5
    g = 1 / (1 / np.sqrt(1 - 3 / r) * (1 - Om * lam)) / math.sqrt(1 - 2 / r0)
    Fr = r ** -3 * (1 - np.sqrt(6 / r)) / 2.6234e-4
    I = g ** 4 * Fr
    ann = ok & (r >= 6) & (r <= 8)
    left, right = ann & (X < W / 2), ann & (X >= W / 2)
    ia, ir = np.nanargmax(np.where(ann, g, -1)), np.nanargmin(np.where(ann, g, 9))
    near7 = ok & (np.abs(r - 7) < 0.05)
    a7, r7 = np.nanargmax(np.where(near7, g, -1)), np.nanargmin(np.where(near7, g, 9))
    out = dict(t=t, step_px=step, rk4_h=h, meanL=float(I[left].mean()), meanR=float(I[right].mean()),
               ratio_mean=float(I[left].mean() / I[right].mean()),
               gmax=[float(g[ia]), float(r[ia]), int(X[ia]), int(Y[ia])], gmin=[float(g[ir]), float(r[ir]), int(X[ir]), int(Y[ir])],
               r7_approach=dict(px=[int(X[a7]), int(Y[a7])], r=float(r[a7]), g=float(g[a7]), I=float(I[a7])),
               r7_recede=dict(px=[int(X[r7]), int(Y[r7])], r=float(r[r7]), g=float(g[r7]), I=float(I[r7])),
               r7_ratio_I=float(I[a7] / I[r7]), r7_ratio_g4=float((g[a7] / g[r7]) ** 4 * (Fr[a7] / Fr[r7])),
               r7_ratio_g4_only=float((g[a7] / g[r7]) ** 4))
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    if sys.argv[1] == 'shadow':
        shadow(sys.argv[2], float(sys.argv[3]))
    else:
        doppler(float(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 4)
