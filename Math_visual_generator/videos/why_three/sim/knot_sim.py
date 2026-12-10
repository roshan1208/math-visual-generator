"""Rope simulation for the knot shot (a closed loop of string, as a topologist means it).
A: the trefoil is pulled tight (its length shrinks): it tightens to a clump and holds. B: it loosens again.
C: one strand is lifted into the 4th direction (w, shown as colour), slid across the other strand, set back down.
D: the loop relaxes (mild long-range self-repulsion, fixed length): the unknot it has become opens into a circle.
Position-based dynamics: fixed segment lengths, and no two non-neighbouring parts ever closer than D0 in 4D distance,
so the rope never passes through itself; it only slips past where the strands are apart in w.
Writes knot_frames.json."""
import json, math, sys
import numpy as np

N = 200
D0 = 0.36
t = np.linspace(0, 2 * math.pi, N, endpoint=False)
X = np.zeros((N, 4))
X[:, 0] = np.sin(t) + 2 * np.sin(2 * t); X[:, 1] = np.cos(t) - 2 * np.cos(2 * t); X[:, 2] = -np.sin(3 * t)
L_init = np.linalg.norm(X[:, :3] - np.roll(X[:, :3], -1, 0), axis=1).mean()
idx = np.arange(N)
I, J = np.triu_indices(N, 1)
cyc = np.minimum(J - I, N - (J - I))
far = cyc > 3
I, J = I[far], J[far]

def gap(X, dims=4):
    return np.linalg.norm(X[I, :dims] - X[J, :dims], axis=1).min()

def step(X, L0, iters=25, longrange=0.0, wfix=None):
    for _ in range(iters):
        if longrange:
            d = X[I, :3] - X[J, :3]; r = np.linalg.norm(d, axis=1)
            f = (longrange / np.maximum(r, 0.2) ** 3)[:, None] * d
            F = np.zeros((N, 3)); np.add.at(F, I, f); np.add.at(F, J, -f)
            nrm = np.linalg.norm(F, axis=1, keepdims=True)
            X[:, :3] += F / np.maximum(1.0, nrm / 0.01)   # capped step
        d = X[I] - X[J]; r = np.linalg.norm(d, axis=1); m = r < D0
        if m.any():
            c = (D0 - r[m])[:, None] * d[m] / np.maximum(r[m], 1e-9)[:, None] * 0.5
            np.add.at(X, I[m], c); np.add.at(X, J[m], -c)
        for par in (0, 1):  # lengths (cyclic), red-black
            a = idx[par::2]; b = (a + 1) % N
            v = X[b] - X[a]; r2 = np.linalg.norm(v, axis=1)
            c = ((r2 - L0) / np.maximum(r2, 1e-9))[:, None] * v * 0.5
            X[a] += c; X[b] -= c
        X[:, :3] += 0.03 * (np.roll(X[:, :3], 1, 0) + np.roll(X[:, :3], -1, 0) - 2 * X[:, :3])
        if wfix is not None:
            X[:, 3] = wfix
        else:
            X[:, 3] = 0
        X[:, :3] -= X[:, :3].mean(0)
    return X

frames, marks = [], {}
def snap(): frames.append(np.round(X, 2).tolist())
snap(); marks["start"] = 0
LT = 0.55 * L_init
for f in range(90):                       # A: pull tight
    k = 0.5 - 0.5 * math.cos(math.pi * (f + 1) / 90)
    X = step(X, L_init + (LT - L_init) * k, 40); snap()
marks["tight"] = len(frames) - 1
gap_tight = gap(X, 3)
for f in range(60):                       # B: loosen
    k = 0.5 - 0.5 * math.cos(math.pi * (f + 1) / 60)
    X = step(X, LT + (L_init - LT) * k, 30); snap()
marks["loose"] = len(frames) - 1

# a crossing: the closest pair (in the xy view) of parts far apart along the loop; the higher one is "over"
best = (9, 0, 0)
for i in range(N):
    for j in range(N):
        cy = min(abs(i - j), N - abs(i - j))
        if cy > N // 6:
            dd = math.hypot(X[i, 0] - X[j, 0], X[i, 1] - X[j, 1])
            if dd < best[0]: best = (dd, i, j)
_, ci, cj = best
over, under = (ci, cj) if X[ci, 2] > X[cj, 2] else (cj, ci)
cdist = np.minimum(abs(idx - over), N - abs(idx - over))
win = np.exp(-(cdist / 8.0) ** 2)
dz = (X[under, 2] - X[over, 2]) - 1.4 * D0
W = 1.6
for f in range(45):                       # C1: lift into w
    k = 0.5 - 0.5 * math.cos(math.pi * (f + 1) / 45)
    X = step(X, L_init, 10, wfix=W * k * win); snap()
marks["lifted"] = len(frames) - 1
zc = X[:, 2].copy()
for f in range(60):                       # C2: slide across, up in w where nothing is in the way
    k = 0.5 - 0.5 * math.cos(math.pi * (f + 1) / 60)
    X[:, 2] = zc + dz * k * win
    X = step(X, L_init, 6, wfix=W * win); snap()
marks["slid"] = len(frames) - 1
for f in range(45):                       # C3: set back down
    k = 0.5 - 0.5 * math.cos(math.pi * (f + 1) / 45)
    X = step(X, L_init, 10, wfix=W * (1 - k) * win); snap()
marks["down"] = len(frames) - 1
for f in range(260):                      # D: relax -> circle
    X = step(X, L_init, 30, longrange=0.008); snap()
marks["open"] = len(frames) - 1
r = np.linalg.norm(X[:, :3], axis=1)
flat = np.linalg.svd(X[:, :3], compute_uv=False)
# no pass-through: 4D gap everywhere; 3D gap whenever nothing is lifted
g4 = min(gap(np.array(fr)) for fr in frames)
g3 = min(gap(np.array(fr), 3) for k, fr in enumerate(frames) if not (marks["loose"] < k < marks["down"]))
info = {"crossing": [int(over), int(under)], "tight_gap3": round(float(gap_tight), 3), "min_gap4_all": round(float(g4), 3),
        "min_gap3_unlifted": round(float(g3), 3), "D0": D0, "final_radius_spread": round(float(r.std() / r.mean()), 4),
        "final_flatness": round(float(flat[2] / flat[0]), 4), "frames": len(frames)}
print(json.dumps(info), file=sys.stderr)
json.dump({"marks": marks, "info": info, "frames": frames}, open("knot_frames.json", "w"))
