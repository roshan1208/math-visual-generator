"""Check every number and geometric claim the fourth_dimension narration states. Prints PASS/FAIL per claim."""
import itertools
import math

import numpy as np

ok = True


def check(name, cond, detail=""):
    global ok
    ok &= bool(cond)
    print(("PASS " if cond else "FAIL ") + name + (f"  ({detail})" if detail else ""))


def cube(n):
    """Unit n-cube: corners = all 0/1 tuples, edges = corner pairs differing in one coordinate."""
    V = list(itertools.product([0, 1], repeat=n))
    E = [(a, b) for a, b in itertools.combinations(V, 2) if sum(x != y for x, y in zip(a, b)) == 1]
    return V, E


# Corners double with every drag: 1, 2, 4, 8, 16
check("corners 1, 2, 4, 8, 16", [len(cube(n)[0]) for n in range(5)] == [1, 2, 4, 8, 16])
# Edges: a cube has 12; dragging gives 12 (old) + 12 (copy) + 8 (one per dragged corner) = 32
check("a cube has 12 edges", len(cube(3)[1]) == 12)
check("tesseract edges = 12 + 12 + 8 = 32", len(cube(4)[1]) == 32 == 12 + 12 + 8)


def cells(n, k):
    """k-dimensional faces of the n-cube: choose k free coordinates, fix the rest to 0/1."""
    return math.comb(n, k) * 2 ** (n - k)


check("a cube has 6 square faces", cells(3, 2) == 6)
check("cube shadow: big + small + 4 squashed = 6 faces", 2 + 4 == cells(3, 2))
check("tesseract has 8 cubes (2 copies + 1 per cube face)", cells(4, 3) == 8 == 2 + 6)

# Shadows from a point lamp: a point at distance d from the lamp lands on the screen (distance D) scaled by D/d,
# so the face nearer the lamp casts the bigger shadow.
L = 3.0  # lamp height above the paper


def shade(p, lamp_h=L):  # 3D point (x, y, z) -> 2D shadow on z = 0, lamp on the z axis
    s = lamp_h / (lamp_h - p[2])
    return np.array(p[:2]) * s


top = shade((0.5, 0.5, 1.5)); bot = shade((0.5, 0.5, 0.5))
check("lamp above: top face (near lamp) shadow is bigger", np.linalg.norm(top) > np.linalg.norm(bot),
      f"{np.linalg.norm(top):.2f} vs {np.linalg.norm(bot):.2f}")


def shade4(p, lamp_w=3.0):  # 4D point -> 3D shadow, lamp out along the w axis
    s = lamp_w / (lamp_w - p[3])
    return np.array(p[:3]) * s


V4 = [np.array(v, float) - 0.5 for v in cube(4)[0]]  # centred tesseract, w in [-0.5, 0.5]
inner = [v for v in V4 if v[3] < 0]; outer = [v for v in V4 if v[3] > 0]
r_in = max(np.abs(shade4(v)).max() for v in inner); r_out = min(np.abs(shade4(v)).max() for v in outer)
check("4D shadow: one cube (8 corners) sits wholly inside the other", r_in < r_out and len(inner) == len(outer) == 8,
      f"inner half-width {r_in:.3f}, outer {r_out:.3f}")

# Turning in the x-w plane: rigid (edge lengths kept) yet the shadow's inner and outer cubes swap.
def rot_xw(a):
    R = np.eye(4); c, s = math.cos(a), math.sin(a)
    R[0, 0], R[0, 3], R[3, 0], R[3, 3] = c, -s, s, c
    return R


E4 = [(np.array(a, float) - 0.5, np.array(b, float) - 0.5) for a, b in cube(4)[1]]
lens = [np.linalg.norm(rot_xw(a) @ p - rot_xw(a) @ q) for a in np.linspace(0, math.pi, 37) for p, q in E4]
check("4D turn keeps every edge length (rigid)", max(lens) - min(lens) < 1e-12)
# corners stay square: dot products of edges at a corner unchanged
c0 = np.array([-.5] * 4); nb = [c0 + np.eye(4)[i] for i in range(4)]
Ra = rot_xw(0.7)
dots = [np.dot(Ra @ (nb[i] - c0), Ra @ (nb[j] - c0)) for i in range(4) for j in range(i + 1, 4)]
check("4D turn keeps every corner square", max(abs(d) for d in dots) < 1e-12)
# after a half turn (180 deg) in x-w, the corners with w<0 now have w>0: inner and outer cubes swapped
R = rot_xw(math.pi)
check("half turn in x-w swaps inner and outer cubes", all((R @ v)[3] > 0 for v in inner))
shadow_len = [np.linalg.norm(shade4(rot_xw(a) @ p) - shade4(rot_xw(a) @ q)) for a in np.linspace(0, math.pi, 37) for p, q in E4]
check("...while the shadow's edges do stretch (it 'warps')", max(shadow_len) / min(shadow_len) > 1.5,
      f"ratio {max(shadow_len) / min(shadow_len):.2f}")
# Same in 3D: tipping the cube through 'up' (x-z turn) swaps the shadow's small and big squares
V3 = [np.array(v, float) - 0.5 + np.array([0, 0, 1.0]) for v in cube(3)[0]]  # cube floating at z in [0.5,1.5]


def tip(p, a):
    c = np.array([0, 0, 1.0]); q = p - c; cs, sn = math.cos(a), math.sin(a)
    return c + np.array([cs * q[0] - sn * q[2], q[1], sn * q[0] + cs * q[2]])


low = [v for v in V3 if v[2] < 1]
check("tipping the cube over through 'up' swaps the shadow squares", all(tip(v, math.pi)[2] > 1 for v in low))

# Slices, corner first: points with x1 + ... + xn = s inside the unit n-cube
def slice_corners(n, s):
    pts = set()
    for free in range(n):
        for fixed in itertools.product([0, 1], repeat=n - 1):
            x = s - sum(fixed)
            if 0 <= x <= 1:
                v = list(fixed); v.insert(free, x); pts.add(tuple(round(c, 9) for c in v))
    return pts


check("cube, corner first: starts as a dot", len(slice_corners(3, 0)) == 1)
check("cube: early slice is a triangle", len(slice_corners(3, 0.5)) == 3)
h = slice_corners(3, 1.5)
d = sorted({round(math.dist(a, b), 9) for a, b in itertools.combinations(h, 2)})
check("cube: halfway slice is a regular hexagon", len(h) == 6 and len(d) == 3, f"{len(h)} corners")
check("cube: late slice is a triangle again, then a dot", len(slice_corners(3, 2.5)) == 3 and len(slice_corners(3, 3)) == 1)
check("tesseract, corner first: point, then a 4-corner pyramid (tetrahedron)",
      len(slice_corners(4, 0)) == 1 and len(slice_corners(4, 0.5)) == 4)
o = slice_corners(4, 2)
od = sorted({round(math.dist(a, b), 9) for a, b in itertools.combinations(o, 2)})
check("tesseract: halfway slice is a regular octahedron (6 corners, 8 triangles)",
      len(o) == 6 and len(od) == 2 and abs(od[1] / od[0] - math.sqrt(2)) < 1e-9, f"{len(o)} corners")
check("tesseract: late slice is a pyramid again, then a point", len(slice_corners(4, 3.5)) == 4 and len(slice_corners(4, 4)) == 1)

print("\nALL PASS" if ok else "\nSOME FAILED")
