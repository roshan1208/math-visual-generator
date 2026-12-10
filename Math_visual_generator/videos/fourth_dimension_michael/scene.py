"""What a 4D cube looks like: a shadow, built step by step (Pip on the paper -> us in our room).

Central device: the lamp and the shadow sheet. One world, two floors of it side by side:
  A (left)  Pip's sheet of paper, a lamp above it, a wire cube between them, light rays from the lamp through every
            corner down to the shadow on the paper. The same sheet later becomes the slicing plane.
  B (right) our space, the same picture one step up: a rose "fourth lamp" casting the tesseract's shadow into it.
The camera whips between A and B (hard, motion-led cuts) and the ending pulls out to show both at once.
Colour roles: ICE = shapes we can see, ROSE = the direction you don't have (Pip's up, our fourth), AMBER = light,
Pip, key numbers and the face/cube we track. Every moving thing is a pure function of the clock (chunk-safe).
"""
from __future__ import annotations

import itertools

import numpy as np

from base import *

A = np.array([-8.0, 0.0, 0.0])           # Pip's world (screen centre)
B = np.array([8.0, 0.0, 0.0])            # our world
AC = A + np.array([0, -1.0, 0])         # paper centre on screen
BC = B + np.array([0, 0.3, 0])           # tesseract centre on screen
PAPER, RULE, SHADE, LAMPC = "#2A2563", "#4A44A3", "#05040F", "#17143F"
PX, PY = 3.3, 2.2                        # paper half extents
LZ = 3.9                                 # lamp height over the paper
EC = 1.3                                 # Pip-world cube edge
O = np.array([-0.55, -0.75, 0.0])        # where the drag starts on the paper
CH = np.array([0.0, 0.0, 1.45])          # hanging cube centre
LW = 3.0                                 # the fourth lamp's distance along w
V4 = np.array([1.35, -0.75, 0.95])       # the "drag into the fourth direction" offset, drawn obliquely
SA = 1.15                                # Pip-world screen scale
RL = BC + np.array([-5.0, 2.55, 0])      # the rose lamp on screen
w = cue

# ---------------- geometry ----------------
BITS3 = np.array(list(itertools.product([0, 1], repeat=3)), float)
CED = [(i, j, int(np.argmax(np.abs(BITS3[i] - BITS3[j])))) for i, j in itertools.combinations(range(8), 2)
       if np.abs(BITS3[i] - BITS3[j]).sum() == 1]
V4D = np.array(list(itertools.product([-1, 1], repeat=4)), float)
TED = [(i, j, int(np.argmax(np.abs(V4D[i] - V4D[j])))) for i, j in itertools.combinations(range(16), 2)
       if np.abs(V4D[i] - V4D[j]).sum() == 2]
C4 = np.array(list(itertools.product([0, 1], repeat=4)), float)
CE4 = [(i, j, int(np.argmax(np.abs(C4[i] - C4[j])))) for i, j in itertools.combinations(range(16), 2)
       if np.abs(C4[i] - C4[j]).sum() == 1]
_o = np.ones(4) / 2
HB = np.linalg.svd(np.eye(4) - np.outer(_o, _o))[0][:, :3]   # basis of the slicing hyperplane
_CIRC = Circle(radius=1).points.copy()


def cells4():
    """The tesseract's 8 cubes: (coord, sign) -> its 6 square faces as vertex-index quads."""
    out = []
    idx = {tuple(v): k for k, v in enumerate(V4D)}
    for i in range(4):
        for sg in (-1, 1):
            rest = [j for j in range(4) if j != i]
            quads = []
            for fix in rest:
                a, b = [j for j in rest if j != fix]
                for fs in (-1, 1):
                    q = []
                    for sa, sb in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                        v = np.zeros(4)
                        v[i], v[fix], v[a], v[b] = sg, fs, sa, sb
                        q.append(idx[tuple(v)])
                    quads.append(q)
            out.append(((i, sg), quads))
    return out


CELLS = cells4()


def E(t, t0, dur):
    return ease((t - t0) / dur)


def wnd(t, a, b, fi=0.35, fo=0.35):
    """0 -> 1 from a, 1 -> 0 from b."""
    if t < a or t > b + fo:
        return 0.0
    return min(ease((t - a) / fi), 1.0 if t <= b else ease((b + fo - t) / fo))


def rotz(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])


def roty(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def rot_axis(n, a):
    n = n / np.linalg.norm(n)
    K = np.array([[0, -n[2], n[1]], [n[2], 0, -n[0]], [-n[1], n[0], 0]])
    return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K


N_CORNER = np.cross([1, 1, 1], [0, 0, 1.0])
A_CORNER = math.acos(1 / math.sqrt(3))


def view(P, yaw, pitch, c, s=1.0, persp=0.06):
    """3D (x right, y away, z up) -> screen, looking down by `pitch`. Returns screen points and depth."""
    P = np.atleast_2d(np.asarray(P, float))
    cy, sy = math.cos(yaw), math.sin(yaw)
    x = P[:, 0] * cy - P[:, 1] * sy
    d = P[:, 0] * sy + P[:, 1] * cy
    cp, sp = math.cos(pitch), math.sin(pitch)
    Y = P[:, 2] * cp + d * sp
    D = d * cp - P[:, 2] * sp
    k = 1 / (1 + persp * D)
    return np.stack([c[0] + s * x * k, c[1] + s * Y * k, np.zeros(len(P))], 1), D


def lines(P, Q, color, width, op=1.0) -> VMobject:
    P, Q = np.asarray(P, float).reshape(-1, 3), np.asarray(Q, float).reshape(-1, 3)
    return segments(P, Q, stroke_color=color, stroke_width=width, stroke_opacity=max(0.0, min(1.0, op)))


def glines(P, Q, color, width, op=1.0, halo=3.2) -> VGroup:
    return VGroup(lines(P, Q, color, width * halo, 0.12 * op), lines(P, Q, color, width, op))


def dots(P, r, color, op=1.0) -> VMobject:
    m = VMobject(fill_color=color, fill_opacity=max(0.0, min(1.0, op)), stroke_width=0)
    P = np.asarray(P, float).reshape(-1, 3)
    if len(P):
        m.set_points(np.concatenate([_CIRC * r + p for p in P]))
    return m


def polys(shapes, **style) -> VMobject:
    pts = []
    for c in shapes:
        c = [np.array([p[0], p[1], 0.0]) for p in c]
        for i in range(len(c)):
            a, b = c[i], c[(i + 1) % len(c)]
            pts += [a, a + (b - a) / 3, a + 2 * (b - a) / 3, b]
    m = VMobject(**style)
    if pts:
        m.set_points(np.array(pts))
    return m


def poly(c, color, op, stroke=None, sw=0.0, sop=1.0) -> VMobject:
    return polys([c], fill_color=color, fill_opacity=max(0.0, min(1.0, op)), stroke_color=stroke or color,
                 stroke_width=sw, stroke_opacity=sop)


def gtext(s, size, color, pos, op=1.0, font=None) -> VMobject:
    m = glyphs(s, size, color, font or MATH_FONT).move_to(pos)
    m.set_fill(color, opacity=max(0.0, min(1.0, op)))
    return m


def bulb(p, color, r, op=1.0, reach=1.0) -> VGroup:
    """A glowing light source: concentric discs (a cheap radial gradient) + a hot core."""
    g = VGroup()
    for k in range(6, 0, -1):
        g.add(Circle(radius=r + reach * k / 6, stroke_width=0, fill_color=color, fill_opacity=0.07 * op).move_to(p))
    g.add(Circle(radius=r, stroke_width=0, fill_color=color, fill_opacity=op).move_to(p))
    g.add(Circle(radius=r * 0.5, stroke_width=0, fill_color=WHITE, fill_opacity=0.8 * op).move_to(p))
    return g


def arrow3(P0, P1, color, width, op, yaw, pitch, c, s=1.0, head=0.22) -> VGroup:
    (a, b), _ = view(np.array([P0, P1]), yaw, pitch, c, s)
    d = b - a
    L = np.linalg.norm(d) + 1e-9
    u = d / L
    n = np.array([-u[1], u[0], 0])
    hs = min(head, 0.5 * L)
    tip = [b, b - u * hs + n * hs * 0.55, b - u * hs - n * hs * 0.55]
    return VGroup(glines([a], [b - u * hs * 0.6], color, width, op),
                  poly(tip, color, op))


def ramp(x, a=0.8):
    return 0.0 if x <= 0 else (x * x / (2 * a) if x < a else x - a / 2)


def piecewise(t, keys):
    ts, vs = zip(*keys)
    return float(np.interp(t, ts, vs, left=vs[0], right=vs[-1]))


class FourthDimension(BaseScene):
    def construct(self):
        self.init_stage()
        self.times()
        self.add(redraw(self.world_a))
        self.add(redraw(self.world_b))
        self.texts()
        self.camera_plan()
        self.sounds()
        self.run_to(END)
        self.finish_stage()

    # ================= timeline =================
    def times(self):
        self.tFin = PH["finale"]
        self.tD = (w("drag", "Drag"), w("drag", "Drag", 2), w("drag", "up"))
        self.tPoint = w("drag", "point")
        self.tHang = w("shadow", "Hang")
        self.tLamp = w("shadow", "lamp")
        self.tTop, self.tBot = w("shadow", "top"), w("shadow", "bottom")
        self.tOff = w("visitor", "But")
        self.tSpin = w("pip_turn", "Spin")
        self.tTip0, self.tTip1 = w("pip_turn", "Watch"), w("pip_turn", "swap") + 0.5
        self.tTip2 = w("pip_why", "bottom") - 0.3
        self.tAsk, self.tPush, self.tFirst = w("visitor", "Ask"), w("visitor", "Push"), w("visitor", "first")
        self.pen_keys = [(self.tFirst + 0.5, -0.04), (w("pip_slice", "dot") - 0.05, 0.0), (w("pip_slice", "triangle"), 0.2),
                         (w("pip_slice", "clip"), 0.36), (w("pip_slice", "hexagon"), 0.5),
                         (w("pip_slice", "triangle", 2), 0.8), (w("pip_slice", "dot", 2), 0.99),
                         (w("pip_slice", "gone"), 1.12)]
        self.tPuz0, self.tPuz1 = w("pip_puzzle", "Pip"), w("pip_puzzle", "But")
        # tesseract windows (it lives at B)
        self.TW = [(-1.0, w("problem", "Left") - 0.2), (w("edges", "We") - 0.3, w("shadow", "Second") + 0.7),
                   (w("reveal", "Now") - 0.3, w("pip_turn", "Back") + 0.7),
                   (w("guess_4d", "Now") - 0.3, w("visitor", "But") + 0.7), (self.tFin - 0.3, END + 1)]
        self.tIO = w("inside_out", "swells") - 0.4
        self.io_rate = PI / ramp(w("inside_out", "outside") - self.tIO)
        self.tCast = w("reveal", "cast")
        self.s_keys = [(w("our_slice", "point") - 0.01, -0.05), (w("our_slice", "point"), 0.0),
                       (w("our_slice", "grows") - 0.1, 0.02), (w("our_slice", "pyramid"), 0.6),
                       (w("our_slice", "clip"), 1.15), (w("our_slice", "gem"), 2.0), (w("our_slice", "Then"), 2.05),
                       (w("our_slice", "pyramid", 2), 3.35), (w("our_slice", "point", 2), 4.0),
                       (w("our_slice", "gone") - 0.2, 4.0), (w("our_slice", "gone"), 4.06)]
        # Pip (paper coordinates)
        p = Actor((-2.2, -0.9), AMBER)
        p.mv(w("witness", "left") - 0.1, w("witness", "left") + 0.45, (-2.85, -0.9))
        p.mv(w("witness", "right") - 0.1, w("witness", "forward") - 0.1, (-1.5, -0.9))
        p.mv(w("witness", "forward"), w("witness", "forward") + 0.5, (-1.5, -0.25))
        p.mv(w("witness", "back") - 0.1, w("witness", "But") - 0.1, (-1.75, -1.15))
        p.mv(PH["drag"], PH["drag"] + 1.0, (-2.45, -1.35))
        p.mv(self.tHang, self.tHang + 1.4, (-2.7, -1.7))
        p.mv(w("shadow", "Pip", 3) - 0.2, w("shadow", "Pip", 3) + 0.6, (-2.55, -1.55), lift=0.0)
        p.mv(w("locked", "Draw") - 1.2, w("locked", "Draw") - 0.2, (0.35, -0.45))
        p.mv(self.tFin, self.tFin + 0.5, (-2.7, -1.7))
        self.pip = p
        self.marks = [("?", w("witness", "But"), w("witness", "For")), ("?", w("drag", "Pip", 2), PH["corners"]),
                      ("?", w("pip_puzzle", "baffled"), w("pip_puzzle", "But")), ("!", w("pip_why", "gasps"), w("pip_why", "But")),
                      ("!", w("pip_slice", "gone"), w("pip_slice", "sides")), ("?", w("visitor", "Ask"), w("visitor", "Push"))]

    # ================= Pip's world (A) =================
    def yawA(self, t):
        return -0.32 + 0.05 * math.sin(0.23 * t)

    def hideA(self, t):
        return gate(t, self.tPuz0, self.tPuz0 + 1.3, self.tPuz1, self.tPuz1 + 1.3)

    def pitchA(self, t):
        return 0.52 + (PI / 2 - 0.53) * self.hideA(t)

    def lamp_light(self, t):
        if t >= self.tFin:
            return 1.0
        return wnd(t, self.tLamp + 0.8, self.tOff, 0.5, 0.7)

    def lamp_z(self, t):
        if t >= self.tFin:
            return LZ
        return LZ + 4.0 * (1 - E(t, self.tLamp - 0.2, 1.0)) + 5.0 * E(t, self.tOff + 0.4, 1.6)

    def pen(self, t):
        return piecewise(t, self.pen_keys)

    def cube_pts(self, t):
        """The Pip-world cube's 8 corners (bits order) in paper space."""
        if t >= self.tFin:
            R = rotz(0.3 * (t - self.tFin) + 0.4)
            return CH + (R @ (EC * (BITS3 - 0.5)).T).T
        d = np.array([E(t, self.tD[0], 1.1), E(t, self.tD[1], 1.2), E(t, self.tD[2], 1.8)])
        Pd = O + EC * BITS3 * d
        h = E(t, self.tHang, 1.8)
        if h <= 0:
            return Pd
        phi = PI / 2 * E(t, self.tSpin, 2.6)
        tau = PI * E(t, self.tTip0, self.tTip1 - self.tTip0) + PI * E(t, self.tTip2, 4.8)
        kc = E(t, self.tAsk, 1.6)
        R = rotz(phi) @ roty(tau) @ rot_axis(N_CORNER, A_CORNER * kc)
        dg = EC * math.sqrt(3)
        cz = CH[2] + (dg / 2 - CH[2]) * E(t, self.tPush, self.tFirst + 0.4 - self.tPush) - dg * self.pen(t)
        Ph = np.array([0, 0, cz]) + (R @ (EC * (BITS3 - 0.5)).T).T
        return Pd * (1 - h) + Ph * h

    def cube_alpha(self, t):
        if t >= self.tFin:
            return 1.0
        return wnd(t, self.tPoint, w("pip_slice", "gone") + 0.2, 0.3, 0.5)

    def pip_draw(self, t, yaw, pitch, op=1.0) -> VGroup:
        p = self.pip.at(t)
        br = 1 + 0.035 * math.sin(2.6 * t)
        a = np.linspace(0, TAU, 28, endpoint=False)
        rx, ry = 0.42 * br, 0.36 / br
        body = np.stack([p[0] + rx * np.cos(a) * (1 + 0.05 * np.sin(3 * a + 0.7)), p[1] + ry * np.sin(a), 0 * a], 1)
        bs, _ = view(body, yaw, pitch, AC, SA)
        look = self.pip_look(t, p)
        ec = p + np.array([0.1, 0.06, 0]) + 0.05 * look
        blink = 0.12 if (t % 3.3) < 0.13 else 1.0
        eye = np.stack([ec[0] + 0.15 * np.cos(a), ec[1] + 0.15 * blink * np.sin(a), 0 * a], 1)
        pc = ec + 0.07 * look
        pup = np.stack([pc[0] + 0.07 * np.cos(a), pc[1] + 0.07 * blink * np.sin(a), 0 * a], 1)
        es, _ = view(eye, yaw, pitch, AC, SA)
        ps, _ = view(pup, yaw, pitch, AC, SA)
        g = VGroup(poly(bs, AMBER, 0.13 * op, AMBER, 26, 0.10 * op), poly(bs, AMBER, op, "#FFE3A3", 2, 0.8 * op),
                   poly(es, WHITE, 0.95 * op))
        if blink == 1.0:
            g.add(poly(ps, SHADE, op))
        return g

    def pip_look(self, t, p):
        tgt = np.array([0.0, 0.0, 0.0])
        if w("witness", "left") - 0.1 < t < w("witness", "But"):
            tgt = p + np.array([1.0 if (t % 1.4) < 0.7 else -1.0, -0.3, 0])
        if w("locked", "reach") < t < w("locked", "To"):
            tgt = p + np.array([-1.0, -0.4, 0])
        d = tgt - p
        n = np.linalg.norm(d)
        return d / n if n > 1e-6 else np.array([0.0, -1.0, 0])

    def world_a(self):
        t = self.t()
        if t < PH["witness"] - 0.8 or (w("edges", "We") + 0.8 < t < w("shadow", "Second") - 0.8) or \
                (w("reveal", "Now") + 0.8 < t < w("pip_turn", "Back") - 0.8) or \
                (w("guess_4d", "Now") + 0.8 < t < w("visitor", "But") - 0.8) or \
                (w("our_slice", "Now") + 0.8 < t < w("locked", "Why") - 0.8) or \
                (w("locked", "To") + 0.8 < t < self.tFin + 0.3):
            return VGroup()
        yaw, pitch = self.yawA(t), self.pitchA(t)
        V = lambda P: view(P, yaw, pitch, AC, SA)[0]
        g = VGroup()
        app = E(t, PH["witness"] - 0.6, 0.8)
        hide = 1 - self.hideA(t)
        cp = self.cube_pts(t)
        ca = self.cube_alpha(t)
        slicing = self.tAsk < t < self.tFin
        # --- below-paper parts of the slicing cube (dim: seen through the sheet)
        P0 = np.array([cp[i] for i, j, _ in CED])
        P1 = np.array([cp[j] for i, j, _ in CED])
        if slicing and ca > 0:
            lo0, lo1 = [], []
            for a, b in zip(P0, P1):
                if a[2] < 0 or b[2] < 0:
                    if a[2] > b[2]:
                        a, b = b, a
                    if b[2] > 0:
                        b = a + (b - a) * (-a[2]) / (b[2] - a[2])
                    lo0.append(a)
                    lo1.append(b)
            if lo0:
                g.add(lines(V(np.array(lo0)), V(np.array(lo1)), ICE, 2.5, 0.5 * ca))
        # --- the sheet
        sheet = np.array([[-PX, -PY, 0], [PX, -PY, 0], [PX, PY, 0], [-PX, PY, 0]])
        ss = V(sheet)
        cut = wnd(t, self.tAsk, w("pip_slice", "sides"), 0.8, 0.8)
        g.add(poly(ss + np.array([0.12, -0.2, 0]), SHADE, 0.45 * app))
        g.add(poly(ss, PAPER, (0.94 - 0.12 * cut) * app, RULE, 3, app))
        ys = np.linspace(-PY + 0.45, PY - 0.45, 8)
        g.add(lines(V(np.stack([0 * ys - PX + 0.3, ys, 0 * ys], 1)), V(np.stack([0 * ys + PX - 0.3, ys, 0 * ys], 1)),
                    RULE, 1.4, 0.45 * app))
        if cut > 0:
            g.add(glines([ss[i] for i in range(4)], [ss[(i + 1) % 4] for i in range(4)], ICE, 3.5, 0.9 * cut))
        # --- the lamp's light pool and the shadow
        lv = self.lamp_light(t)
        lz = self.lamp_z(t)
        S = None
        if lv > 0.01 and not slicing:
            for k in (1.0, 0.82, 0.62, 0.42, 0.25):
                a = np.linspace(0, TAU, 40)
                g.add(poly(V(np.stack([3.05 * k * np.cos(a), 2.05 * k * np.sin(a), 0 * a], 1)), AMBER, 0.055 * lv))
            sc = lz / np.maximum(lz - cp[:, 2], 0.05)
            S = np.stack([cp[:, 0] * sc, cp[:, 1] * sc, 0 * sc], 1)
            Ss = V(S)
            trap = wnd(t, w("pip_puzzle", "four"), w("reveal", "Now"), 0.3, 0.6)
            if trap > 0:
                for k, (ax, v) in enumerate(((0, 0), (1, 0), (0, 1), (1, 1))):
                    idx = [i for i in range(8) if BITS3[i][ax] == v]
                    q = self.face_order(idx, ax)
                    a2 = trap * E(t, w("pip_puzzle", "four") + 0.25 * k, 0.3)
                    g.add(poly(Ss[q], ICE, 0.24 * a2, ICE, 2, 0.5 * a2))
            sP0 = np.array([Ss[i] for i, j, _ in CED])
            sP1 = np.array([Ss[j] for i, j, _ in CED])
            g.add(lines(sP0, sP1, SHADE, 7, 0.92 * lv))
            top = self.face_edges(1)
            bot = self.face_edges(0)
            ta = E(t, self.tTop, 0.5) * lv
            ba = E(t, self.tBot, 0.5) * lv
            if ta > 0:
                g.add(glines(Ss[[i for i, j in top]], Ss[[j for i, j in top]], AMBER, 2.6, 0.9 * ta))
            if ba > 0:
                g.add(glines(Ss[[i for i, j in bot]], Ss[[j for i, j in bot]], ICE, 2.6, 0.9 * ba))
        # --- slice polygon (the cube passing through the sheet)
        if slicing and ca > 0:
            pts = []
            for a, b in zip(P0, P1):
                if (a[2] - 1e-9) * (b[2] + 1e-9) <= 0 and a[2] != b[2]:
                    pts.append(a + (b - a) * (-a[2]) / (b[2] - a[2]))
            if len(pts) >= 1:
                pts = np.unique(np.round(np.array(pts), 6), axis=0)
                ctr = pts.mean(0)
                if len(pts) >= 3:
                    ang = np.arctan2(pts[:, 1] - ctr[1], pts[:, 0] - ctr[0])
                    pts = pts[np.argsort(ang)]
                    ps = V(pts)
                    g.add(poly(ps, AMBER, 0.16, AMBER, 30, 0.12))
                    g.add(poly(ps, AMBER, 0.82, "#FFE3A3", 3.5, 1.0))
                elif 0.0 <= self.pen(t) <= 1.0:
                    g.add(bulb(V(ctr[None])[0], AMBER, 0.06, 1.0, 0.35))
        # --- the film strip: what Pip saw, slice by slice
        fs = wnd(t, w("pip_slice", "appeared") - 0.2, w("our_slice", "Now") + 0.5, 0.3, 0.4)
        if fs > 0:
            for k, pv in enumerate((0.0, 0.2, 0.5, 0.8, 1.0)):
                ak = fs * E(t, w("pip_slice", "appeared") - 0.2 + 0.28 * k, 0.3)
                if ak <= 0:
                    continue
                c0 = np.array([-2.2 + 1.1 * k, 1.35, 0])
                if pv in (0.0, 1.0):
                    g.add(bulb(V(c0[None])[0], AMBER, 0.05, ak, 0.25))
                    continue
                pts = self.slice_pts(self.corner_cube(pv))
                pts = (pts - pts.mean(0)) * 0.42 + c0
                g.add(poly(V(pts), AMBER, 0.75 * ak, "#FFE3A3", 2, ak))
        # --- paper arrows (left/right, forward/back)
        for (d, word, k) in ((np.array([1.0, 0, 0]), "left", 1), (np.array([0, 0.8, 0]), "forward", 1)):
            a = wnd(t, w("witness", word), w("witness", "For"), 0.4, 0.6)
            if a > 0:
                c0 = np.array([-2.2, -0.75, 0])
                g.add(arrow3(c0, c0 + d * 1.05, ICE, 3, 0.8 * a, yaw, pitch, AC, SA))
                g.add(arrow3(c0, c0 - d * 1.05, ICE, 3, 0.8 * a, yaw, pitch, AC, SA))
        # --- fence (locked)
        fa = wnd(t, w("locked", "fence"), w("locked", "To") + 0.5, 0.3, 0.5)
        if fa > 0:
            pp = np.array([0.35, -0.45, 0])
            n = 18
            an = np.linspace(0, TAU, n, endpoint=False)
            base = np.stack([pp[0] + 1.15 * np.cos(an), pp[1] + 0.95 * np.sin(an), 0 * an], 1)
            ks = np.array([E(t, w("locked", "fence") + 0.04 * i, 0.25) for i in range(n)])
            tops = base + np.array([0, 0, 0.42]) * ks[:, None]
            g.add(lines(V(base), V(tops), ICE, 3.2, 0.9 * fa))
            g.add(lines(V(tops), V(np.roll(tops, -1, 0)), ICE, 2.4, 0.75 * fa * ks.min()))
            mids = (base + tops) / 2
            g.add(lines(V(mids), V(np.roll(mids, -1, 0)), ICE, 1.6, 0.5 * fa * ks.min()))
        # --- Pip
        if t > w("witness", "Meet") - 0.4:
            g.add(self.pip_draw(t, yaw, pitch, E(t, w("witness", "Meet") - 0.4, 0.5)))
        # --- rays from the lamp
        if S is not None and hide > 0:
            lp = np.array([0, 0, lz])
            Ls = V(lp[None])[0]
            Ss = V(S)
            base_op = 0.06 * lv * hide
            g.add(lines(np.repeat(Ls[None], 8, 0), Ss, AMBER, 1.6, base_op))
            for t0, t1, face, col in ((self.tTop, self.tBot - 0.2, 1, AMBER), (self.tBot, w("shadow", "Pip", 3), 0, ICE),
                                      (w("pip_puzzle", "small"), w("reveal", "Now") - 0.5, 0, ICE),
                                      (self.tTip2, w("pip_why", "Only"), 1, AMBER), (self.tTip2, w("pip_why", "Only"), 0, ICE)):
                a = wnd(t, t0, t1, 0.4, 0.5) * lv * hide
                if a > 0:
                    idx = [i for i in range(8) if BITS3[i][2] == face]
                    g.add(glines(np.repeat(Ls[None], 4, 0), Ss[idx], col, 1.8, 0.4 * a))
        # --- the cube (and the dragged shapes) on / above the paper
        if ca > 0 and hide > 0.01:
            cs, D = view(cp, yaw, pitch, AC, SA)
            h = E(t, self.tHang, 1.8)
            q0, q1, cols, wd = [], [], [], []
            for i, j, ax in CED:
                if slicing and min(cp[i][2], cp[j][2]) < 0:
                    a, b = cp[i], cp[j]
                    if a[2] > b[2]:
                        a, b = b, a
                    if b[2] <= 0:
                        continue
                    a = a + (b - a) * (-a[2]) / (b[2] - a[2])
                    pa, pb = view(np.array([a, b]), yaw, pitch, AC, SA)[0]
                else:
                    pa, pb = cs[i], cs[j]
                if np.linalg.norm(pb - pa) < 1e-4:
                    continue
                col = ICE
                if ax == 2:
                    col = interpolate_color(ManimColor(ROSE), ManimColor(ICE), h)
                topf = BITS3[i][2] == 1 and BITS3[j][2] == 1 and ax != 2
                if topf and t > self.tTop and t < self.tFin:
                    col = interpolate_color(ManimColor(col), ManimColor(AMBER), E(t, self.tTop, 0.5))
                q0.append(pa)
                q1.append(pb)
                cols.append(col)
                wd.append(4.6 if (D[i] + D[j]) / 2 < 0 else 3.2)
            fop = ca * hide
            # side faces seen at a slant
            sf = wnd(t, w("pip_puzzle", "Those"), w("reveal", "Now"), 0.3, 0.6)
            if sf > 0:
                for k, (ax, v) in enumerate(((0, 0), (1, 0), (0, 1), (1, 1))):
                    idx = [i for i in range(8) if BITS3[i][ax] == v]
                    q = self.face_order(idx, ax)
                    a2 = sf * E(t, w("pip_puzzle", "Those") + 0.25 * k, 0.3)
                    g.add(poly(cs[q], ICE, 0.17 * a2 * fop))
            # square fill while dragging
            sq = wnd(t, self.tD[1], self.tHang, 0.6, 1.0)
            if sq > 0:
                idx = [i for i in range(8) if BITS3[i][2] == 0]
                g.add(poly(cs[self.face_order(idx, 2)], ICE, 0.16 * sq * fop))
            for col in set(map(str, cols)):
                sel = [k for k, c in enumerate(cols) if str(c) == col]
                for wv in (4.6, 3.2):
                    s2 = [k for k in sel if wd[k] == wv]
                    if s2:
                        g.add(glines(np.array(q0)[s2], np.array(q1)[s2], col, wv, fop))
            # corners
            vis = cs if not slicing else cs[cp[:, 2] >= 0]
            pulse = 0.0
            for k in range(8):
                pulse = max(pulse, bump(t, w("corners", "eight", 2) + 0.12 * k, 0.4))
            g.add(dots(np.unique(np.round(vis, 4), axis=0), 0.055 + 0.03 * pulse, AMBER, fop))
            if t < self.tD[0] + 0.3:
                g.add(bulb(cs[0], AMBER, 0.07, fop * E(t, self.tPoint, 0.3), 0.4))
            # "keep the old shape ... make a copy": bottom then top square glows
            for face, word in ((0, "keep"), (1, "copy")):
                a = bump(t, w("corners", word), 1.4)
                if a > 0:
                    e2 = self.face_edges(face)
                    g.add(glines(cs[[i for i, j in e2]], cs[[j for i, j in e2]], AMBER, 5, a))
        # --- the lamp
        if (lv > 0.01 or (self.tLamp - 0.3 < t < self.tOff + 2.0) or t >= self.tFin) and hide > 0.01:
            lp = V(np.array([[0, 0, lz]]))[0]
            if lp[1] < A[1] + 6:
                top = np.array([lp[0], A[1] + 6, 0])
                g.add(lines([top], [lp + np.array([0, 0.45, 0])], DIM, 2.5, hide))
                shade = [lp + np.array([-0.18, 0.45, 0]), lp + np.array([0.18, 0.45, 0]), lp + np.array([0.55, 0.02, 0]),
                         lp + np.array([-0.55, 0.02, 0])]
                g.add(bulb(lp, AMBER, 0.16, max(lv, 0.15) * hide, 1.4 * lv + 0.2))
                g.add(poly(shade, LAMPC, hide, ICE, 2.2, 0.6 * hide))
        # --- Pip's "up": the direction Pip doesn't have
        ua = max(wnd(t, w("witness", "up"), PH["drag"] + 0.5, 0.4, 0.6),
                 wnd(t, w("pip_puzzle", "direction"), w("reveal", "Now"), 0.3, 0.5),
                 wnd(t, w("pip_turn", "through"), w("pip_turn", "Watch"), 0.3, 0.5),
                 0.7 * wnd(t, w("finale", "up") - 0.3, END + 1, 1.2, 0.5))
        if ua > 0:
            p = self.pip.at(t)
            g.add(arrow3(p + np.array([0, 0, 0.25]), p + np.array([0, 0, 2.1]), ROSE, 4.5, ua, yaw, pitch, AC, SA, head=0.3))
            tip = V((p + np.array([0, 0, 2.1]))[None])[0]
            g.add(gtext("UP", 30, ROSE, tip + np.array([0.45, 0.05, 0]), ua))
        # --- the hand from above (locked)
        ha = wnd(t, w("locked", "reach"), w("locked", "To") + 0.4, 0.3, 0.4)
        if ha > 0:
            pp = np.array([0.95, -0.4, 0])
            zt = 0.35 + 4.4 * (1 - E(t, w("locked", "reach"), 1.6))
            g.add(arrow3(pp + np.array([0, 0, zt + 3.5]), pp + np.array([0, 0, zt]), ROSE, 6, ha, yaw, pitch, AC, SA, head=0.35))
            g.add(bulb(V((pp + np.array([0, 0, zt]))[None])[0], ROSE, 0.05, ha * 0.8, 0.5))
        # --- Pip's thoughts
        for ch, t0, t1 in self.marks:
            a = wnd(t, t0, t1, 0.25, 0.3)
            if a > 0:
                ps = V(self.pip.at(t)[None])[0]
                g.add(gtext(ch, 54, AMBER, ps + np.array([0.05, 0.75 + 0.06 * math.sin(5 * t), 0]), a))
        return g

    @staticmethod
    def corner_cube(pv):
        R = rotz(PI / 2) @ rot_axis(N_CORNER, A_CORNER)
        dg = EC * math.sqrt(3)
        return np.array([0, 0, dg / 2 - dg * pv]) + (R @ (EC * (BITS3 - 0.5)).T).T

    @staticmethod
    def slice_pts(cp):
        pts = []
        for i, j, _ in CED:
            a, b = cp[i], cp[j]
            if (a[2] - 1e-9) * (b[2] + 1e-9) <= 0 and a[2] != b[2]:
                pts.append(a + (b - a) * (-a[2]) / (b[2] - a[2]))
        pts = np.unique(np.round(np.array(pts), 6), axis=0)
        c = pts.mean(0)
        return pts[np.argsort(np.arctan2(pts[:, 1] - c[1], pts[:, 0] - c[0]))]

    @staticmethod
    def face_edges(zbit):
        return [(i, j) for i, j, ax in CED if ax != 2 and BITS3[i][2] == zbit and BITS3[j][2] == zbit]

    @staticmethod
    def face_order(idx, ax):
        """Corner indices of a face (all with the same bit on axis ax) in cyclic order."""
        free = [a for a in range(3) if a != ax]
        key = {(0, 0): 0, (1, 0): 1, (1, 1): 2, (0, 1): 3}
        return sorted(idx, key=lambda i: key[(int(BITS3[i][free[0]]), int(BITS3[i][free[1]]))])

    # ================= our world (B) =================
    def yawB(self, t):
        return 0.55 + 0.11 * t

    def t_alpha(self, t):
        return max(wnd(t, a, b, 0.3, 0.5) for a, b in self.TW)

    def theta(self, t):
        th = 0.6 * gate(t, w("promise", "turn") - 0.5, w("promise", "turn") + 0.4, w("promise", "out") + 0.2,
                        w("promise", "out") + 1.4)
        th += 0.22 * bump(t, w("act2", "turns") - 0.2, 1.6) + 0.22 * bump(t, w("guess_4d", "turns") - 0.2, 1.6)
        if self.TW[3][0] < t < self.TW[3][1] + 1:
            th += self.io_rate * ramp(t - self.tIO)
        if t >= self.TW[4][0]:
            th += 0.38 * (t - self.tFin)
        return th

    def tess(self, t):
        """Screen points, depths and 3D shadow points of the tesseract's 16 corners."""
        th = self.theta(t)
        X = V4D.copy()
        in2 = self.TW[1][0] <= t <= self.TW[2][1]
        d = E(t, w("edges", "Drag"), w("edges", "Sixteen") - w("edges", "Drag")) if in2 else 1.0
        m = E(t, self.tCast, 2.2) if in2 else 1.0
        X[:, 3] = -1 + (X[:, 3] + 1) * d
        c, s = math.cos(th), math.sin(th)
        x, ww = X[:, 0] * c - X[:, 3] * s, X[:, 0] * s + X[:, 3] * c
        xyz = np.stack([x, X[:, 1], X[:, 2]], 1)
        p0 = xyz + np.outer((ww + 1) * 0.5, V4) - V4 * 0.5 * d
        p1 = xyz * (LW / (LW - ww))[:, None]
        P = p0 * (1 - m) + p1 * m
        S, D = view(P, self.yawB(t), 0.36, BC, 1.1)
        return S, D, P, m

    def world_b(self):
        t = self.t()
        g = VGroup()
        ta = self.t_alpha(t)
        yaw = self.yawB(t)
        if ta > 0:
            S, D, P, m = self.tess(t)
            # the fourth lamp and its rays
            la = 0.0
            if t < self.TW[0][1] + 1:
                la = E(t, w("stamp", "shadow") - 0.1, 0.5)
            elif self.TW[2][0] <= t <= self.TW[2][1] + 1:
                la = E(t, w("reveal", "lamp"), 0.6)
            elif t >= self.TW[3][0]:
                la = 1.0
            la *= ta
            if la > 0:
                g.add(lines(np.repeat(RL[None], 16, 0), S, ROSE, 1.5, 0.09 * la))
            # cells (name section)
            if w("name", "big") - 0.5 < t < w("act2", "So"):
                for k, ((i, sg), quads) in enumerate(CELLS):
                    if i == 3:
                        a = 0.16 * wnd(t, w("name", "big" if sg > 0 else "small"), w("name", "bent"), 0.3, 0.6)
                        col = ICE
                    else:
                        j = 2 * i + (sg > 0)
                        t0 = w("name", "six") + 0.32 * j
                        a = (0.07 + 0.22 * bump(t, t0, 0.7)) * wnd(t, t0, w("name", "bent"), 0.2, 0.6)
                        col = AMBER
                    a += 0.12 * bump(t, w("name", "perfect"), 0.9) * (t < w("name", "bent") + 0.6)
                    if a > 0.004:
                        for q in quads:
                            g.add(poly(S[q], col, a * ta))
            # edges
            amb = (E(t, w("inside_out", "small"), 0.6) if t >= self.TW[3][0] else 0.0)
            if t >= self.TW[4][0]:
                amb = 1.0
            in_edges = w("edges", "edges") <= t < w("shadow", "Second") + 1
            groups: dict = {}
            for n_, (i, j, ax) in enumerate(TED):
                inner = V4D[i][3] < 0 and V4D[j][3] < 0
                if ax == 3:
                    col, op = ROSE, 1.0
                elif inner:
                    col, op = (interpolate_color(ManimColor(ICE), ManimColor(AMBER), amb), 1.0)
                else:
                    col, op = ICE, 1.0
                if in_edges:
                    if ax == 3:
                        k = [e for e in TED if e[2] == 3].index((i, j, ax))
                        lit_ = E(t, w("edges", "corner") + 0.33 * k, 0.25)
                    elif inner:
                        lit_ = E(t, w("edges", "twelve"), 0.3)
                    else:
                        lit_ = E(t, w("edges", "twelve", 2), 0.3)
                    op = 0.6 + 0.4 * lit_
                if self.TW[2][0] <= t <= self.TW[2][1]:
                    op += 0.6 * bump(t, w("reveal", "thirty-two"), 0.9)
                deep = bool((D[i] + D[j]) / 2 > 0)
                key = (str(col), deep)
                groups.setdefault(key, [[], [], col, 0])
                groups[key][0].append(S[i])
                groups[key][1].append(S[j])
                groups[key][3] = max(groups[key][3], op)
            for (cs, deep), (p0, p1, col, op) in sorted(groups.items(), key=lambda kv: -int(kv[0][1])):
                g.add(glines(np.array(p0), np.array(p1), col, 2.8 if deep else 4.4, min(1, op) * ta * (0.7 if deep else 1)))
            # the measured edge (no_bend)
            ra = wnd(t, w("no_bend", "edge"), self.TW[3][1] - 0.7, 0.4, 0.5)
            if ra > 0:
                i0, j0 = self.edge_x()
                g.add(glines([S[i0]], [S[j0]], WHITE, 6, ra, 3.6))
            # corners
            pulse = bump(t, w("edges", "Sixteen"), 1.0) + bump(t, w("reveal", "Sixteen"), 1.0) + bump(t, w("finale", "count"), 1.0)
            g.add(dots(S, 0.05 + 0.035 * pulse, AMBER, ta))
            if la > 0:
                g.add(bulb(RL, ROSE, 0.17, la, 1.3))
            # the drag direction (edges section): a rose arrow, the fourth direction
            da = wnd(t, w("edges", "fourth"), w("edges", "edges"), 0.4, 0.6)
            if da > 0:
                a0, _ = view(np.array([[1.6, -1.2, -1.2], [1.6, -1.2, -1.2] + V4 * 1.0]), yaw, 0.36, BC, 1.1)
                g.add(self.arrow2(a0[0], a0[1], ROSE, 5, da))
                g.add(gtext("4th", 32, ROSE, a0[1] + np.array([0.45, 0.2, 0]), da))
        # --- the tripod (problem)
        tp = wnd(t, w("problem", "three") - 0.3, w("witness", "To") + 0.6, 0.4, 0.4)
        if tp > 0:
            TO = B + np.array([0, 0.0, 0])
            yaw = 0.62 + 0.08 * math.sin(0.4 * t)
            fl = np.linspace(-2.6, 2.6, 9)
            for k_ in range(9):
                pa, _ = view(np.array([[fl[0], fl[k_], -1.8], [fl[-1], fl[k_], -1.8], [fl[k_], fl[0], -1.8], [fl[k_], fl[-1], -1.8]]), yaw, 0.36, TO, 1.15)
                g.add(lines([pa[0], pa[2]], [pa[1], pa[3]], ICE, 1.5, 0.26 * tp))
            an = np.linspace(0, TAU, 40)
            for kk in (1.0, 0.75, 0.5, 0.28):
                pl, _ = view(np.stack([2.4 * kk * np.cos(an), 2.4 * kk * np.sin(an), 0 * an - 1.8], 1), yaw, 0.36, TO, 1.15)
                g.add(poly(pl, ICE, 0.05 * tp))
            g.add(bulb(TO, ICE, 0.05, 0.7 * tp, 0.9))
            labs = (("left", "right", 0, "Left"), ("back", "forward", 1, "Forward"), ("down", "up", 2, "Up"))
            for neg, pos, ax, word in labs:
                a = E(t, w("problem", word), 0.6) * tp
                if a <= 0:
                    continue
                e = np.zeros(3)
                e[ax] = (1.9 if ax == 2 else 2.3) * a
                if ax == 1:
                    e = -e
                g.add(arrow3(-e, e, INK, 5, a, yaw, 0.36, TO, 1.15, 0.28))
                g.add(arrow3(e, -e, INK, 5, a, yaw, 0.36, TO, 1.15, 0.28))
                (pp, pn), _ = view(np.array([e * 1.2, -e * 1.2]), yaw, 0.36, TO, 1.15)
                if ax == 2:
                    pn = pn + np.array([0.75, 0.35, 0])
                g.add(gtext(pos, 34, INK, pp, a * 0.95, MONO), gtext(neg, 34, INK, pn, a * 0.8, MONO))
            ra = E(t, w("problem", "angles"), 0.5) * tp
            if ra > 0:
                for a1, a2 in ((0, 1), (1, 2), (0, 2)):
                    u, v = np.zeros(3), np.zeros(3)
                    u[a1], v[a2] = 0.32, 0.32
                    if a1 == 1:
                        u = -u
                    if a2 == 1:
                        v = -v
                    sq, _ = view(np.array([u, u + v, v]), yaw, 0.36, TO, 1.15)
                    o_, _ = view(np.zeros((1, 3)), yaw, 0.36, TO, 1.15)
                    g.add(polys([[o_[0], sq[0], sq[1], sq[2]]], fill_color=AMBER, fill_opacity=0.18 * ra,
                                stroke_color=AMBER, stroke_width=2.5, stroke_opacity=ra))
            fa = wnd(t, w("problem", "fourth"), w("problem", "nowhere"), 0.4, 0.6) * tp
            if fa > 0:
                tt = max(0.0, t - w("problem", "Try"))
                az = 0.8 + 2.7 * math.sin(1.3 * tt) * min(1, tt) + 0.9 * tt
                el = 0.55 + 0.6 * math.sin(2.1 * tt) * min(1, tt)
                dirv = np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)])
                L = 2.0 * E(t, w("problem", "fourth"), 0.7)
                g.add(arrow3(np.zeros(3), dirv * L, ROSE, 6, fa, yaw, 0.36, TO, 1.15, 0.32))
            qa = wnd(t, w("problem", "nowhere"), w("witness", "To") + 0.3, 0.4, 0.3) * tp
            if qa > 0:
                p = TO + np.array([1.7, 1.6, 0])
                g.add(bulb(TO + np.array([0, 0, 0]), ROSE, 0.06, qa, 0.6))
                g.add(gtext("?", 120, ROSE, p, qa).scale(1 + 0.12 * math.sin(4 * t)))
        # --- our room: the tesseract passing through (our_slice)
        ra = wnd(t, w("our_slice", "Now") - 0.3, w("locked", "Why") + 0.6, 0.3, 0.4)
        if ra > 0:
            g.add(self.room(t, yaw, ra))
        # --- the locked room
        ka = wnd(t, w("locked", "To") - 0.3, self.tFin, 0.3, 0.5)
        if ka > 0:
            g.add(self.locked_room(t, yaw, ka))
        # --- the sunset (no_bend)
        sa = wnd(t, w("no_bend", "sunset") - 0.4, self.TW[3][1] - 0.7, 0.4, 0.4)
        if sa > 0:
            g.add(self.sunset(t, sa))
        # --- stamps
        g.add(self.stamps(t))
        # --- "we are Pip"
        pa = wnd(t, w("reveal", "Pip") - 0.3, w("name", "tesseract") - 0.3, 0.3, 0.4)
        if pa > 0:
            g.add(self.mini_pip(BC + np.array([4.3, -2.2, 0]), pa, t))
        return g

    def arrow2(self, a, b, color, width, op, head=0.28) -> VGroup:
        d = b - a
        L = np.linalg.norm(d) + 1e-9
        u = d / L
        n = np.array([-u[1], u[0], 0])
        tip = [b, b - u * head + n * head * 0.55, b - u * head - n * head * 0.55]
        return VGroup(glines([a], [b - u * head * 0.6], color, width, op), poly(tip, color, op))

    @staticmethod
    def edge_x():
        for i, j, ax in TED:
            if ax == 0 and V4D[i][1] < 0 and V4D[i][2] > 0 and V4D[i][3] < 0:
                return i, j
        return TED[0][:2]

    def mini_pip(self, p, a, t) -> VGroup:
        an = np.linspace(0, TAU, 28)
        body = np.stack([p[0] + 0.5 * np.cos(an), p[1] + 0.3 * np.sin(an), 0 * an], 1)
        eye = np.stack([p[0] - 0.08 + 0.13 * np.cos(an), p[1] + 0.05 + 0.09 * np.sin(an), 0 * an], 1)
        pup = np.stack([p[0] - 0.13 + 0.06 * np.cos(an), p[1] + 0.09 + 0.045 * np.sin(an), 0 * an], 1)
        return VGroup(poly(body, AMBER, 0.12 * a, AMBER, 24, 0.1 * a), poly(body, AMBER, a), poly(eye, WHITE, a),
                      poly(pup, SHADE, a), gtext("?", 44, AMBER, p + np.array([0.1, 0.7 + 0.05 * math.sin(5 * t), 0]), a))

    def slice_shape(self, s):
        """The slice x1+..+x4 = s of the unit tesseract: list of 3D face polygons (each ordered)."""
        faces = []
        for j in range(4):
            for b in (0, 1):
                pts = []
                for i0, i1, ax in CE4:
                    if C4[i0][j] != b or C4[i1][j] != b:
                        continue
                    k = C4[i0].sum()
                    lo, hi = (i0, i1) if C4[i0].sum() < C4[i1].sum() else (i1, i0)
                    k = C4[lo].sum()
                    if k - 1e-9 <= s <= k + 1 + 1e-9:
                        pts.append(C4[lo] + (s - k) * (C4[hi] - C4[lo]))
                if len(pts) < 3:
                    continue
                pts = np.unique(np.round(np.array(pts), 6), axis=0)
                if len(pts) < 3:
                    continue
                P3 = (pts - s / 4) @ HB
                c = P3.mean(0)
                _, _, vt = np.linalg.svd(P3 - c)
                u, v = vt[0], vt[1]
                ang = np.arctan2((P3 - c) @ v, (P3 - c) @ u)
                faces.append(P3[np.argsort(ang)])
        return faces

    def room(self, t, yaw, a) -> VGroup:
        g = VGroup()
        RC = B + np.array([0, 0.25, 0])
        fz = -1.95
        xs = np.linspace(-3.6, 3.6, 13)
        ys = np.linspace(-2.6, 2.6, 9)
        fl0 = np.stack([xs, 0 * xs - 2.6, 0 * xs + fz], 1)
        fl1 = np.stack([xs, 0 * xs + 2.6, 0 * xs + fz], 1)
        fm0 = np.stack([0 * ys - 3.6, ys, 0 * ys + fz], 1)
        fm1 = np.stack([0 * ys + 3.6, ys, 0 * ys + fz], 1)
        V = lambda P: view(P, yaw * 0.25 - 0.25, 0.36, RC, 1.0)[0]
        g.add(lines(V(fl0), V(fl1), ICE, 1.6, 0.3 * a), lines(V(fm0), V(fm1), ICE, 1.6, 0.3 * a))
        bk = np.array([[-3.6, 2.6, fz], [3.6, 2.6, fz], [-3.6, -2.6, fz]])
        bt = bk + np.array([0, 0, 3.6])
        g.add(lines(V(bk), V(bt), ICE, 1.6, 0.18 * a), lines(V(bt[[0]]), V(bt[[1]]), ICE, 1.6, 0.18 * a))
        s = piecewise(t, self.s_keys)
        k = 1.35
        an = np.linspace(0, TAU, 40)
        glow_k = 0.35 + 0.65 * E(t, w("our_slice", "passes"), 4.0)
        for kk in (1.0, 0.75, 0.5, 0.28):
            g.add(poly(V(np.stack([2.3 * kk * np.cos(an), 2.3 * kk * np.sin(an), 0 * an + fz], 1)), ROSE, 0.06 * a * glow_k))
        if 0 <= s <= 4:
            if s < 0.04 or s > 3.96:
                g.add(bulb(V(np.zeros((1, 3)))[0], AMBER, 0.07, a, 0.6))
            else:
                faces = self.slice_shape(s)
                sy = 0.4 + 0.3 * t
                shaded = []
                for f in faces:
                    pts, D = view(f * k, sy, 0.42, RC, 1.0)
                    shaded.append((D.mean(), pts))
                for _, pts in sorted(shaded, key=lambda z: -z[0]):
                    g.add(poly(pts, AMBER, 0.2 * a, "#FFE3A3", 3.0, 0.95 * a))
        # progress through the fourth direction
        bar0, bar1 = B + np.array([-3.0, 2.45, 0]), B + np.array([3.0, 2.45, 0])
        g.add(lines([bar0], [bar1], ROSE, 3, 0.55 * a))
        f = min(max((s + 0.05) / 4.1, 0), 1)
        if s < 0:
            f = 0.0
        c4 = bar0 + (bar1 - bar0) * f + np.array([0, 0.05, 0])
        X = V4D.copy()
        th = 0.6 * t
        x4, w4 = X[:, 0] * math.cos(th) - X[:, 3] * math.sin(th), X[:, 0] * math.sin(th) + X[:, 3] * math.cos(th)
        P4 = np.stack([x4, X[:, 1], X[:, 2]], 1) * (LW / (LW - w4))[:, None]
        S4, _ = view(P4, 0.5 + 0.4 * t, 0.36, c4, 0.22)
        g.add(glines(S4[[i for i, j, _ in TED]], S4[[j for i, j, _ in TED]], ROSE, 2.0, a))
        g.add(gtext("through the fourth direction", 26, ROSE, B + np.array([0.7, 3.0, 0]), 0.85 * a, MONO))
        qa = wnd(t, w("our_slice", "passes"), w("our_slice", "point") - 0.1, 0.3, 0.3)
        if qa > 0:
            g.add(gtext("?", 110, AMBER, RC + np.array([0, 0.1, 0]), qa).scale(1 + 0.08 * math.sin(5 * t)))
        return g

    def locked_room(self, t, yaw, a) -> VGroup:
        g = VGroup()
        K = 1.5 * (BITS3 * 2 - 1)
        V = lambda P: view(P, yaw * 0.3, 0.36, BC + np.array([0, -0.2, 0]), 1.0)
        S, D = V(K)
        for i, j, ax in CED:
            deep = (D[i] + D[j]) / 2 > 0
            g.add(glines([S[i]], [S[j]], ICE, 2.6 if deep else 4.2, a * (0.6 if deep else 1)))
        for ax in range(3):
            for v in (0, 1):
                idx = [i for i in range(8) if BITS3[i][ax] == v]
                g.add(poly(S[self.face_order(idx, ax)], ICE, 0.045 * a))
        front = [i for i in range(8) if BITS3[i][1] == 0]
        fc = S[front].mean(0)
        lk = VGroup(RoundedRectangle(corner_radius=0.06, width=0.5, height=0.4).move_to(fc + np.array([0, -0.08, 0]))
                    .set_fill(AMBER, a).set_stroke(width=0),
                    Arc(radius=0.17, start_angle=0, angle=PI).move_to(fc + np.array([0, 0.2, 0])).set_stroke(AMBER, 5, a))
        g.add(lk)
        oa = E(t, w("locked", "open") - 0.4, 0.6) * a
        if oa > 0:
            c0, _ = V(np.zeros((1, 3)))
            c0 = c0[0] + np.array([0.0, 0.25, 0])
            g.add(bulb(c0, ROSE, 0.08, oa, 1.3))
            v = np.array([0.9, 0.55, 0])
            g.add(self.arrow2(c0 + v * 1.3 + np.array([0.6, 0.35, 0]) * (1 - oa), c0 + v * 0.25, ROSE, 6, oa, 0.3))
        return g

    def sunset(self, t, a) -> VGroup:
        c = BC + np.array([4.6, -1.85, 0])
        W_, H_ = 2.9, 1.5
        g = VGroup()
        panel = RoundedRectangle(corner_radius=0.15, width=W_, height=H_).move_to(c).set_fill(
            interpolate_color(ManimColor(BG), ManimColor(INK), 0.08), 0.95 * a).set_stroke(RULE, 2, a)
        g.add(panel)
        hy = c[1] - 0.25
        k = E(t, w("no_bend", "sunset") - 0.2, 2.6)
        sun_y = hy + 0.55 * (1 - k) + 0.06
        g.add(Circle(radius=0.16).move_to([c[0] - 1.05, sun_y, 0]).set_fill(AMBER, a).set_stroke(width=0))
        g.add(lines([[c[0] - W_ / 2 + 0.1, hy, 0]], [[c[0] + W_ / 2 - 0.1, hy, 0]], DIM, 2, a))
        px = c[0] - 0.55
        g.add(lines([[px, hy, 0]], [[px, hy + 0.55, 0]], INK, 5, a))
        elev = math.atan2(sun_y + 0.1 - hy, 0.6)
        L = min(1.9, 0.55 / max(math.tan(elev), 0.12))
        g.add(polys([[[px, hy, 0], [px + L, hy - 0.03, 0], [px + L, hy - 0.09, 0], [px, hy - 0.06, 0]]],
                    fill_color=SHADE, fill_opacity=0.9 * a, stroke_width=0))
        return g

    def stamps(self, t) -> VGroup:
        g = VGroup()
        t0, t1 = w("stamp", "not"), w("promise", "watch")
        if t0 - 0.05 < t < t1 + 0.6:
            a = wnd(t, t0, t1, 0.12, 0.5)
            sc = 1 + 0.55 * (1 - E(t, t0, 0.22))
            k = E(t, w("stamp", "shadow") - 0.1, 0.35)
            for txt, col, op in (("NOT A 4D CUBE", ROSE, 1 - k), ("A 4D SHADOW", AMBER, k)):
                if op * a <= 0.01:
                    continue
                m = gtext(txt, 66, col, ORIGIN, op * a)
                box = RoundedRectangle(corner_radius=0.12, width=m.width + 0.7, height=m.height + 0.5)
                box.set_fill(BG, 0.72 * op * a).set_stroke(col, 6, op * a)
                grp = VGroup(box, m).scale(sc).rotate(-0.12).move_to(BC + np.array([0, 0.15, 0]))
                g.add(grp)
        t0, t1 = w("act2", "Case"), w("act2", "quite")
        if t0 - 0.05 < t < t1 + 1.6:
            a = wnd(t, t0, t1 + 1.0, 0.12, 0.5)
            sc = 1 + 0.5 * (1 - E(t, t0, 0.22))
            dt = max(0.0, t - t1)
            m = gtext("CASE CLOSED?", 64, INK, ORIGIN, a)
            box = RoundedRectangle(corner_radius=0.12, width=m.width + 0.7, height=m.height + 0.5)
            box.set_fill(BG, 0.72 * a).set_stroke(AMBER, 6, a)
            grp = VGroup(box, m).scale(sc).rotate(0.1 - 1.1 * dt * dt).move_to(BC + np.array([0.6 * dt, 0.3 - 6 * dt * dt, 0]))
            g.add(grp)
        return g

    # ================= static text (world-placed, faded by the clock) =================
    def text(self, s, size, color, pos, t_in, t_out, font=None, glow_=False):
        m = glyphs(s, size, color, font or MATH_FONT).move_to(pos)
        if glow_:
            m = lit(m, color, 0.14, 0.3)
        return self.win(m, t_in, t_out, 0.3)

    def texts(self):
        # scoreboard on Pip's side (corners)
        y0, yn = A[1] + 2.75, A[1] + 1.85
        xs = [A[0] + x for x in (-4.2, -1.4, 1.4, 4.2)]
        tin, tout = w("corners", "point"), w("edges", "We") + 0.4
        ic = []
        ic.append(VGroup(Dot([xs[0], y0, 0], radius=0.075, color=AMBER)))
        l = Line([xs[1] - 0.45, y0, 0], [xs[1] + 0.45, y0, 0]).set_stroke(ICE, 4)
        ic.append(VGroup(l, Dot(l.get_start(), radius=0.06, color=AMBER), Dot(l.get_end(), radius=0.06, color=AMBER)))
        sq = Square(0.8).move_to([xs[2], y0, 0]).set_stroke(ICE, 4)
        ic.append(VGroup(sq, *[Dot(v, radius=0.06, color=AMBER) for v in sq.get_vertices()]))
        f = Square(0.62).move_to([xs[3] - 0.13, y0 - 0.12, 0]).set_stroke(ICE, 4)
        b2 = f.copy().shift([0.3, 0.26, 0])
        cub = VGroup(b2, f, *[Line(p, q).set_stroke(ICE, 4) for p, q in zip(f.get_vertices(), b2.get_vertices())])
        cub.add(*[Dot(v, radius=0.055, color=AMBER) for v in list(f.get_vertices()) + list(b2.get_vertices())])
        ic.append(cub)
        words = (("point", "1"), ("line", "2"), ("square", "4"), ("cube", "8"))
        for k, ((word, n), x, icon) in enumerate(zip(words, xs, ic)):
            t0 = w("corners", word)
            self.win(icon, t0, tout, 0.3)
            self.text(n, 60, AMBER, [x, yn, 0], w("corners", ["one", "two", "four", "eight"][k]) - 0.05, tout, MONO, True)
        for k in range(3):
            self.text("×2", 30, ROSE, [(xs[k] + xs[k + 1]) / 2, yn + 0.05, 0], w("corners", "doubles") + 0.18 * k, tout, MONO)
        # edges count (B, right column)
        cx = BC[0] + 4.75
        e1 = w("shadow", "Second") + 0.4
        self.text("16", 72, AMBER, [cx, 2.4, 0], w("edges", "Sixteen"), e1, MONO, True)
        self.text("corners", 26, DIM, [cx, 1.85, 0], w("edges", "Sixteen"), e1, MONO)
        self.text("?", 80, AMBER, [cx, 0.55, 0], w("edges", "How"), w("edges", "twelve") - 0.3, MONO, True)
        self.text("12", 52, ICE, [cx + 0.25, 0.85, 0], w("edges", "twelve"), e1, MONO)
        self.text("+ 12", 52, ICE, [cx + 0.05, 0.2, 0], w("edges", "twelve", 2), e1, MONO)
        self.text("+  8", 52, ROSE, [cx + 0.05, -0.45, 0], w("edges", "Eight"), e1, MONO)
        rule = Line([cx - 0.75, -0.85, 0], [cx + 0.85, -0.85, 0]).set_stroke(INK, 3)
        self.win(rule, w("edges", "Thirty-two") - 0.2, e1, 0.3)
        self.text("32", 72, AMBER, [cx + 0.25, -1.35, 0], w("edges", "Thirty-two"), e1, MONO, True)
        self.text("edges", 26, DIM, [cx + 0.25, -1.9, 0], w("edges", "Thirty-two"), e1, MONO)
        # reveal counts
        r1 = w("pip_turn", "Back") + 0.4
        self.text("16", 60, AMBER, [cx, 1.5, 0], w("reveal", "Sixteen"), w("name", "tesseract") + 0.5, MONO, True)
        self.text("corners", 24, DIM, [cx, 1.02, 0], w("reveal", "Sixteen"), w("name", "tesseract") + 0.5, MONO)
        self.text("32", 60, AMBER, [cx, 0.15, 0], w("reveal", "thirty-two"), w("name", "tesseract") + 0.5, MONO, True)
        self.text("edges", 24, DIM, [cx, -0.33, 0], w("reveal", "thirty-two"), w("name", "tesseract") + 0.5, MONO)
        # name
        self.text("TESSERACT", 80, INK, [BC[0], 3.35, 0], w("name", "tesseract"), w("act2", "Case") - 0.3, None, True)
        self.text("8", 72, AMBER, [cx, 0.6, 0], w("name", "Eight"), w("act2", "Case") - 0.3, MONO, True)
        self.text("cubes", 26, DIM, [cx, 0.05, 0], w("name", "Eight"), w("act2", "Case") - 0.3, MONO)
        # guess
        self.text("?", 96, AMBER, [cx, 0.4, 0], w("guess_4d", "What"), w("inside_out", "swells") - 0.2, MONO, True)
        # no_bend readouts
        self.add(redraw(self.readout))
        # Pip-world chips (pip_why)
        self.text("near the lamp: big", 30, AMBER, [A[0] + 4.6, 2.55, 0], w("pip_why", "Near"), w("guess_4d", "Now") + 0.4, MONO)
        self.text("far from it: small", 30, ICE, [A[0] + 4.6, 2.0, 0], w("pip_why", "Far"), w("guess_4d", "Now") + 0.4, MONO)
        # finale line
        self.text("never knowing about up", 92, ROSE, [0.0, 4.6, 0], w("finale", "never", 2), END + 1, None, True)

    def readout(self):
        t = self.t()
        a = wnd(t, w("no_bend", "edge"), self.TW[3][1] - 0.7, 0.4, 0.5)
        if a <= 0:
            return VGroup()
        S, D, P, m = self.tess(t)
        i, j = self.edge_x()
        L = np.linalg.norm(P[i] - P[j])
        cx = BC[0] + 4.75
        g = VGroup(gtext("edge in 4D", 26, DIM, [cx, 1.55, 0], a, MONO), gtext("2.00", 60, AMBER, [cx, 1.0, 0], a, MONO),
                   gtext("its shadow", 26, DIM, [cx, 0.15, 0], a, MONO), gtext(f"{L:.2f}", 60, WHITE, [cx, -0.4, 0], a, MONO))
        return g

    # ================= camera =================
    def whip(self, t, to, zoom=1.0, dur=0.6):
        self.shot(t - 0.05, to, zoom, dur, rate=rate_functions.ease_in_out_cubic)
        self.sfx("whoosh", at=t + 0.25)

    def camera_plan(self):
        Bv, Av = (B[0], B[1]), (A[0], A[1])
        self.shot(0.0, (B[0], BC[1]), 1.35, dur=0.01)
        self.shot(0.1, (B[0], BC[1]), 1.12, dur=9.0, rate=rate_functions.ease_in_out_sine)
        self.punch(w("stamp", "not"), 0.05, shake=0.05)
        self.shot(w("stamp", "shadow") - 0.1, (B[0] - 0.5, 0.35), 1.0, dur=0.8)
        self.hit(w("stamp", "shadow"), BC, AMBER, 0.9, sparks=False, ring=False)
        self.shot(w("promise", "turn") - 0.3, (B[0], BC[1]), 1.15, dur=0.5)
        self.shot(PH["problem"], (B[0], -0.2), 1.3, dur=0.5)
        self.shot(w("problem", "Up"), (B[0], -0.1), 1.15, dur=0.6)
        self.shot(w("problem", "fourth"), (B[0], -0.1), 1.12, dur=0.5)
        self.shot(w("problem", "nowhere"), (B[0] + 0.5, 0.2), 1.2, dur=0.5)
        self.whip(w("witness", "To"), Av)
        self.shot(w("witness", "Meet"), (A[0] - 1.6, -1.2), 1.45, dur=0.5)
        self.shot(w("witness", "paper"), (A[0] - 0.6, -0.6), 1.1, dur=0.6)
        self.shot(w("witness", "up"), (A[0] - 1.4, 0.0), 1.3, dur=0.5)
        self.shot(PH["drag"], (A[0] - 0.9, -0.9), 1.3, dur=0.6)
        self.shot(PH["drag"] + 0.7, (A[0], -0.5), 1.15, dur=4.5, rate=rate_functions.ease_in_out_sine)
        self.shot(w("drag", "sideways"), (A[0] - 0.6, -0.7), 1.28,
                  dur=w("drag", "up") - w("drag", "sideways") - 0.1, rate=rate_functions.ease_in_out_sine)
        self.shot(w("drag", "up"), (A[0] - 0.3, -0.2), 1.25, dur=0.6)
        self.shot(w("drag", "Pip", 2), (A[0] - 1.6, -1.0), 1.4, dur=0.5)
        self.shot(PH["corners"], Av, 1.0, dur=0.6)
        self.shot(w("corners", "keep"), (A[0], -0.2), 1.15, dur=0.5)
        self.shot(w("corners", "So"), Av, 1.0, dur=0.6)
        self.whip(w("edges", "We"), (B[0] + 0.6, 0.2), 1.0)
        self.shot(w("edges", "Drag"), (B[0] - 0.2, 0.3), 1.15, dur=0.5)
        self.shot(w("edges", "edges"), (B[0] + 0.6, 0.2), 1.0, dur=0.5)
        self.punch(w("edges", "Thirty-two"), 0.05, shake=0.03)
        self.whip(w("shadow", "Second"), (A[0], 0.2), 1.0)
        self.shot(w("shadow", "lamp"), (A[0], 0.4), 1.05, dur=0.6)
        self.shot(w("shadow", "top"), (A[0], 0.2), 1.15, dur=0.5)
        self.shot(w("shadow", "bottom"), (A[0], -0.6), 1.15, dur=0.5)
        self.shot(w("shadow", "Pip", 3), (A[0] - 0.4, -1.0), 1.3, dur=0.6)
        self.shot(w("pip_puzzle", "Pip"), (A[0], -0.85), 1.15, dur=1.2)
        self.shot(w("pip_puzzle", "But"), (A[0], 0.2), 1.0, dur=1.2)
        self.shot(w("pip_puzzle", "small"), (A[0], -0.3), 1.15, dur=0.5)
        self.whip(w("reveal", "Now"), (B[0] + 0.3, 0.2), 1.0)
        self.shot(w("reveal", "cast"), (B[0] - 0.8, 0.4), 1.0, dur=0.6)
        self.shot(w("reveal", "small"), (B[0], BC[1]), 1.2, dur=0.5)
        self.shot(w("reveal", "start"), (B[0] + 0.4, 0.2), 1.0, dur=0.5)
        self.hit(w("reveal", "Pip"), BC, AMBER, 1.0, sparks=False, ring=False)
        self.shot(w("name", "tesseract"), (B[0], 0.6), 1.05, dur=0.5)
        self.shot(w("name", "six"), (B[0], 0.55), 1.08, dur=0.5)
        self.shot(w("name", "Eight"), (B[0] + 0.5, 0.3), 1.05, dur=0.5)
        self.shot(w("act2", "Case"), (B[0], 0.3), 1.0, dur=0.5)
        self.hit(w("act2", "quite"), BC, ROSE, 0.7, sparks=False, ring=False)
        self.shot(w("act2", "turns"), (B[0], BC[1]), 1.15, dur=0.6)
        self.whip(w("pip_turn", "Back"), (A[0], 0.2), 1.0)
        self.shot(w("pip_turn", "Spin"), (A[0], 0.0), 1.12, dur=0.5)
        self.shot(w("pip_turn", "through"), (A[0] - 0.6, 0.2), 1.05, dur=0.5)
        self.shot(w("pip_turn", "Watch"), (A[0], -0.9), 1.25, dur=0.6)
        self.shot(w("pip_why", "gasps"), (A[0] - 1.8, -1.2), 1.4, dur=0.5)
        self.shot(w("pip_why", "bottom") - 0.2, (A[0], 0.25), 1.0, dur=0.6)
        self.shot(w("pip_why", "Near"), (A[0] + 0.8, 0.4), 1.05, dur=0.5)
        self.whip(w("guess_4d", "Now"), (B[0], BC[1]), 1.0)
        self.shot(w("guess_4d", "What") - 0.3, (B[0] + 0.3, BC[1]), 1.15, dur=3.0, rate=rate_functions.ease_in_out_sine)
        self.shot(w("inside_out", "swells") - 0.2, (B[0], BC[1]), 1.0, dur=0.5)
        self.hit(w("inside_out", "outside"), BC, AMBER, 1.2, sparks=False, ring=False)
        self.shot(w("inside_out", "Over"), (B[0], BC[1]), 1.12, dur=2.5, rate=rate_functions.ease_in_out_sine)
        self.hit(w("no_bend", "strangest"), BC, ICE, 0.5, sparks=False, ring=False, punch=False)
        self.shot(w("no_bend", "edge"), (B[0] + 1.2, 0.3), 1.05, dur=0.6)
        self.shot(w("no_bend", "sunset") - 0.3, (B[0] + 2.4, -0.7), 1.3, dur=0.6)
        self.whip(w("visitor", "But"), (A[0], 0.1), 1.0)
        self.shot(w("visitor", "Push"), (A[0], 0.2), 1.08, dur=0.6)
        self.shot(w("pip_slice", "triangle"), (A[0], -0.8), 1.3, dur=0.6)
        self.shot(w("pip_slice", "gone"), (A[0] - 0.8, -0.8), 1.15, dur=0.6)
        self.whip(w("our_slice", "Now"), (B[0], 0.4), 1.0)
        self.shot(w("our_slice", "passes"), (B[0], 0.2), 1.3, dur=0.6)
        self.shot(w("our_slice", "point"), (B[0], 0.3), 1.25, dur=0.6)
        self.shot(w("our_slice", "gem") - 0.2, (B[0], 0.35), 1.4, dur=0.7)
        self.shot(w("our_slice", "gone"), (B[0], 0.4), 1.0, dur=0.6)
        self.whip(w("locked", "Why"), (A[0], -0.2), 1.0)
        self.shot(w("locked", "fence"), (A[0] + 0.3, -1.1), 1.4, dur=0.6)
        self.shot(w("locked", "reach"), (A[0] + 0.4, 0.3), 1.05, dur=0.6)
        self.whip(w("locked", "To"), (B[0], 0.0), 1.15)
        self.punch(w("locked", "open"), 0.05, shake=0.03)
        self.shot(self.tFin - 0.1, (B[0], BC[1]), 1.0, dur=0.6)
        self.shot(w("finale", "count"), (B[0], BC[1]), 1.12, dur=2.5, rate=rate_functions.ease_in_out_sine)
        self.hit(w("finale", "remember"), BC, AMBER, 0.6, sparks=False, ring=False, punch=False)
        self.shot(w("finale", "remember") - 0.3, (0.0, 0.3), 0.58, dur=3.6, rate=rate_functions.ease_in_out_sine)

    # ================= sound =================
    def sounds(self):
        self.sfx("impact", at=w("stamp", "not"), big=True)
        self.sfx("chime", at=w("stamp", "shadow"), note="D6")
        for word in ("Left", "Forward", "Up"):
            self.sfx("tick", at=w("problem", word), note="G5", soft=True)
        self.sfx("pop", at=w("witness", "Meet"))
        self.sfx("pop", at=self.tPoint)
        for t0 in self.tD:
            self.sfx("riser", at=t0, dur=1.1)
        for k, word in enumerate(("one", "two", "four", "eight")):
            self.sfx("tick", at=w("corners", word), note=["G5", "A5", "B5", "D6"][k])
        self.sfx("tick", at=w("edges", "Sixteen"), note="G6")
        self.sfx("pop", at=w("edges", "twelve"))
        self.sfx("pop", at=w("edges", "twelve", 2))
        self.sfx("pop", at=w("edges", "Eight"))
        self.sfx("chime", at=w("edges", "Thirty-two"), note="G6")
        self.sfx("click", at=self.tLamp + 0.8)
        self.sfx("chime", at=w("reveal", "Pip"), note="D6")
        self.sfx("impact", at=w("act2", "Case"))
        self.sfx("thud", at=w("act2", "quite"))
        self.sfx("riser", at=w("inside_out", "outside") - 2.0, dur=2.0)
        self.sfx("chime", at=w("inside_out", "outside"), note="G6")
        self.sfx("click", at=self.tOff)
        self.sfx("pop", at=w("pip_slice", "dot"))
        self.sfx("pop", at=w("our_slice", "point"))
        self.sfx("chime", at=w("our_slice", "gem"), note="D6")
        self.sfx("thud", at=w("locked", "open"))
        self.sfx("chime", at=w("finale", "remember"), note="D6")
