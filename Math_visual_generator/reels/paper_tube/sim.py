"""paper_tube: the popcorn, as a granular simulation (soft-sphere DEM, numpy + scipy cKDTree). Units: inches, seconds.
Tall tube: an 8.5 x 11 in sheet rolled edge to edge round its 8.5 in side (radius 8.5/2pi, 11 in high); the wide tube is the
same sheet rolled round its 11 in side (radius 11/2pi, 8.5 in high). Reel v4 (one sheet, the transformation):
Phase 1: popcorn pours into the tall tube until its rough top's mean height reaches the brim (11 in).
Phase 2 (T_REL): the same sheet unrolls and re-rolls wide round the column. In the reel this happens in frozen time (bullet-time),
so in the simulation the tall wall is simply gone from T_REL on and the wide wall (always there, outside the tall one) holds the
column as it slumps and settles.
Each piece is a sphere for contact (radius 0.26-0.34 in: small popcorn, 0.5-0.7 in across), with Coulomb friction and
no rolling (popcorn doesn't roll). The fill level is measured on the geometry: the mean height of the rough top surface,
probed on a 0.05 in grid across the tube with a 0.25 in probe disc (sim.level). make_spec.py and verify.py use it.
Run: python sim.py [N]   -> build/sim.npz (cached; make_spec.py reads it)"""
import math
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

HERE = Path(__file__).parent
OUT = HERE / "build" / "sim.npz"

C_T, H_T = 8.5, 11.0                   # tall: circumference, height
C_W, H_W = 11.0, 8.5                   # wide
R_T, R_W = C_T / (2 * math.pi), C_W / (2 * math.pi)
G = 386.09                             # in/s^2
FPS = 60
DT = 1 / 6000                          # 100 substeps per frame
T_POUR = 3.0                           # sim seconds of pouring (reel 4.0 .. 7.0)
T_REL = 4.0                            # the tall wall is gone (the sheet unrolls); the wide wall takes the column
T_END = 6.6
RMIN, RMAX = 0.26, 0.34
TC = 0.004                             # contact time (stiffness)
E_REST = 0.25                          # popcorn barely bounces
MU, MU_W = 0.7, 0.35                   # piece-piece, piece-paper friction
SEED = 7
Y_SPAWN = 16.0                         # out of frame above the tube; lands at ~ 50 in/s


def level(pos, rad, R, probe=0.25, step=0.05):
    """Mean height of the rough top surface inside radius R: a probe disc dropped at each grid point rests on the highest piece."""
    g = np.arange(-R, R + 1e-9, step)
    X, Z = np.meshgrid(g, g)
    m = X ** 2 + Z ** 2 <= (R - probe) ** 2
    X, Z = X[m], Z[m]
    best = np.zeros(X.size)
    for p, r in zip(pos, rad):
        d2 = (X - p[0]) ** 2 + (Z - p[2]) ** 2
        rr = (r + probe) ** 2
        h = np.where(d2 < rr, p[1] + np.sqrt(np.maximum(rr - d2, 0)) - probe, 0.0)
        best = np.maximum(best, h)
    return float(best.mean())


def run(N, record=True, seed=SEED):
    rs = np.random.default_rng(seed)
    rad = RMIN + (RMAX - RMIN) * rs.random(N) ** 1.3
    m = (rad / 0.4) ** 3
    k = float(np.mean(m)) * (math.pi / TC) ** 2
    lne = math.log(E_REST)
    zeta = -lne / math.sqrt(math.pi ** 2 + lne ** 2)
    # spawn: a stream from above the frame, centred on the tall tube, staggered over T_POUR (popcorn tumbling out of a scoop).
    # Every piece leaves at the same speed, so an older piece (lower, faster) never meets a younger one; each new piece starts
    # clear of the ones already falling (stacked higher in the column if needed), so no two pieces ever spawn overlapping.
    u = np.sort(rs.random(N))
    ts = T_POUR * 0.97 * u ** 1.4         # a scoop: a rush, then the last pieces trickle in
    sv = np.tile([0.0, -30.0, 0.0], (N, 1))
    sp = np.zeros((N, 3))
    for a in range(N):
        best = None
        for _ in range(24):
            an, rr = rs.random() * 2 * math.pi, math.sqrt(rs.random()) * (R_T - rad[a] - 0.1)
            x, z, y = rr * math.cos(an), rr * math.sin(an), Y_SPAWN
            for b in range(a):
                dt = ts[a] - ts[b]
                qy = sp[b, 1] - 30.0 * dt - 0.5 * G * dt * dt
                if qy < Y_SPAWN - 3:
                    continue
                gap = rad[a] + rad[b] + 0.05
                dh2 = (x - sp[b, 0]) ** 2 + (z - sp[b, 2]) ** 2
                if dh2 < gap * gap:
                    y = max(y, qy + math.sqrt(gap * gap - dh2))
            if best is None or y < best[1]:
                best = (x, y, z)
        sp[a] = best
    pos, vel = sp.copy(), sv.copy()
    act = np.zeros(N, bool)
    frames, path, spin = [], np.zeros(N), []
    nstep = int(round(T_END / DT))
    per = int(round(1 / (FPS * DT)))
    for s in range(nstep + 1):
        t = s * DT
        new = (~act) & (ts <= t)
        act |= new
        if record and s % per == 0:
            frames.append(np.where(act[:, None], pos, sp).astype(np.float32))
            spin.append(path.astype(np.float32))
        if s == nstep:
            break
        idx = np.nonzero(act)[0]
        if idx.size == 0:
            continue
        P, V, Rd, M = pos[idx], vel[idx], rad[idx], m[idx]
        F = np.zeros_like(P)
        F[:, 1] -= M * G
        # piece-piece
        tree = cKDTree(P)
        pr = tree.query_pairs(2 * RMAX, output_type="ndarray")
        if len(pr):
            i, j = pr[:, 0], pr[:, 1]
            d = P[j] - P[i]
            dist = np.linalg.norm(d, axis=1)
            ov = Rd[i] + Rd[j] - dist
            c = ov > 0
            if c.any():
                i, j, d, dist, ov = i[c], j[c], d[c], dist[c], ov[c]
                n = d / dist[:, None]
                v = V[j] - V[i]
                vn = np.einsum("ij,ij->i", v, n)
                me = M[i] * M[j] / (M[i] + M[j])
                cn = 2 * zeta * np.sqrt(k * me)
                fn = np.maximum(k * ov - cn * vn, 0)
                vt = v - vn[:, None] * n
                vtn = np.linalg.norm(vt, axis=1) + 1e-9
                ft = np.minimum(cn * 1.0 * vtn, MU * fn)
                fvec = fn[:, None] * n - (ft / vtn)[:, None] * vt     # on j: push away along n, drag against relative slip
                np.add.at(F, j, fvec)
                np.add.at(F, i, -fvec)
        # floor (the counter)
        ov = Rd - P[:, 1]
        c = ov > 0
        if c.any():
            cn = 2 * zeta * np.sqrt(k * M[c])
            fn = np.maximum(k * ov[c] - cn * V[c, 1], 0)
            F[c, 1] += fn
            vt = V[c].copy(); vt[:, 1] = 0
            vtn = np.linalg.norm(vt, axis=1) + 1e-9
            ft = np.minimum(cn * vtn, MU_W * 1.4 * fn)
            F[c] -= (ft / vtn)[:, None] * vt
        # cylinder walls: the tall tube (inside face; and outside face once pieces escape under it), the wide tube (inside)
        rho = np.hypot(P[:, 0], P[:, 2]) + 1e-9
        er = np.stack([P[:, 0] / rho, np.zeros_like(rho), P[:, 2] / rho], 1)
        walls = [(R_W, 0.0, H_W, True)] + ([(R_T, 0.0, H_T, True), (R_T, 0.0, H_T, False)] if t < T_REL else [])
        for R, y0, y1, inside in walls:
            wv = np.zeros(3)
            inb = (P[:, 1] >= y0) & (P[:, 1] <= y1)
            if inside:
                sel = inb & (rho < R) & (rho + Rd > R)
                ov = rho + Rd - R
                nrm = -er
            else:
                sel = inb & (rho >= R) & (rho - Rd < R)
                ov = R - (rho - Rd)
                nrm = er
            if not sel.any():
                continue
            vrel = V[sel] - wv
            vn = np.einsum("ij,ij->i", vrel, nrm[sel])
            cn = 2 * zeta * np.sqrt(k * M[sel])
            fn = np.maximum(k * ov[sel] - cn * vn, 0)
            vt = vrel - vn[:, None] * nrm[sel]
            vtn = np.linalg.norm(vt, axis=1) + 1e-9
            ft = np.minimum(cn * vtn, MU_W * fn)
            F[sel] += fn[:, None] * nrm[sel] - (ft / vtn)[:, None] * vt
        V = V + F / M[:, None] * DT
        P = P + V * DT
        pos[idx], vel[idx] = P, V
        path[idx] += np.linalg.norm(V, axis=1) * DT
    return rad, ts, np.array(frames), np.array(spin), pos


def main():
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    if N == 0:
        # find the count that fills the tall tube to the brim: pour a surplus, measure the settled level as pieces land
        N = 150
    seed = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else SEED
    rad, ts, fr, spin, pos = run(N, seed=seed)
    f_full = int(round((T_REL - 0.05) * FPS))
    lt = level(fr[f_full], rad, R_T)
    lw = level(fr[-1], rad, R_W)
    print(f"N {N} seed {seed}: tall level {lt:.3f} in (brim {H_T}); wide level {lw:.3f} in = {lw / H_W:.4f} of {H_W} "
          f"(ideal {C_T ** 2 * H_T / (C_W ** 2 * H_W):.4f}); max speed end {np.abs(np.diff(fr[-2:], axis=0)).max() * FPS:.2f} in/s")
    OUT.parent.mkdir(exist_ok=True)
    out = OUT if '--final' in sys.argv else OUT.with_name(f'sim_{N}_{seed}.npz')
    np.savez_compressed(out, rad=rad, ts=ts, frames=fr, spin=spin, N=N, seed=seed)


if __name__ == "__main__":
    main()
