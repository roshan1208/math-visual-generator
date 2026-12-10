"""Channel art for NUMBERSTRUCK: icon (800x800), banner (2560x1440), watermark (150x150, transparent).

  cd Math_visual_generator/channel
  python -m manim -s -r 800,800 --disable_caching -o icon brand.py Icon
  python -m manim -s -r 2560,1440 --disable_caching -o banner brand.py Banner
  python -m manim -s -t -r 300,300 --disable_caching -o watermark brand.py Mark
"""
from __future__ import annotations

import numpy as np
from manim import *

INK, GOLD, CYAN, DIM = "#ECE8E1", "#FFB13B", "#7FD8FF", "#6F7889"
BG_IN, BG_OUT = "#161B28", "#06080C"
NAME, TAG = "NUMBERSTRUCK", "Numbers that sound impossible. Proved on screen."
SANS, SERIF = "Segoe UI", "Georgia"


def halo(mob: VMobject, color, reach: float, opacity: float, layers: int = 14) -> VGroup:
    """Stacked translucent outline copies: a soft glow without a blur."""
    fam = mob.family_members_with_points()
    pts = np.concatenate([m.points for m in fam])
    filled = any(m.get_fill_opacity() > 0 for m in fam)
    a = 1 - (1 - opacity) ** (1 / layers)
    g = VGroup()
    for i in range(layers, 0, -1):
        m = VMobject()
        m.set_points(pts.copy())
        m.set_fill(color, a if filled else 0).set_stroke(color, width=200 * reach * (i / layers) ** 1.6, opacity=a)
        m.joint_type = LineJointType.ROUND
        g.add(m)
    return g


def lit(mob, color, reach=0.25, opacity=0.4):
    return VGroup(halo(mob, color, reach, opacity), mob)


def backdrop(w: float, h: float) -> VGroup:
    """A dark radial gradient made of concentric discs."""
    g = VGroup(Rectangle(width=w + 1, height=h + 1, fill_color=BG_OUT, fill_opacity=1, stroke_width=0))
    n = 40
    for k in range(n, 0, -1):
        r = max(w, h) * 0.62 * k / n
        g.add(Ellipse(width=2 * r, height=2 * r * 0.75, stroke_width=0,
                      fill_color=interpolate_color(ManimColor(BG_IN), ManimColor(BG_OUT), k / n), fill_opacity=1))
    return g


def bolt_n(height: float = 3.6) -> VGroup:
    """The mark: an N whose diagonal is a lightning bolt (numbers, struck)."""
    s = height / 3.6  # geometry is scaled before the glow is built, so strokes match the size
    left = Polygon([-1.65, -1.8, 0], [-0.95, -1.8, 0], [-0.95, 1.8, 0], [-1.65, 1.8, 0])
    right = Polygon([0.95, -1.8, 0], [1.65, -1.8, 0], [1.65, 1.8, 0], [0.95, 1.8, 0])
    bolt = Polygon([-1.65, 1.8, 0], [-0.8, 1.8, 0], [0.42, 0.22, 0], [0.02, 0.22, 0], [1.65, -1.8, 0],
                   [0.8, -1.8, 0], [-0.42, -0.22, 0], [-0.02, -0.22, 0])
    for p in (left, right, bolt):
        p.scale(s, about_point=ORIGIN).set_stroke(width=0)
    left.set_fill(INK, 1)
    right.set_fill(INK, 1)
    bolt.set_fill(GOLD, 1)
    return VGroup(left, right, lit(bolt, GOLD, 0.1 * s, 0.45))


def orbit(rx: float, ry: float, angle: float, color=CYAN, width=3.0, opacity=0.8) -> VMobject:
    return Ellipse(width=2 * rx, height=2 * ry).rotate(angle).set_stroke(color, width, opacity=opacity).set_fill(opacity=0)


class Icon(Scene):
    def construct(self):
        k = config.frame_width / 8  # designed on an 8x8 grid
        ring = orbit(3.05 * k, 1.05 * k, 0.5, CYAN, 6, 0.8)
        dot = Dot(ring.point_from_proportion(0.12), radius=0.12 * k, color=CYAN)
        self.add(backdrop(config.frame_width, config.frame_width), lit(ring, CYAN, 0.1 * k, 0.25), bolt_n(3.9 * k),
                 lit(dot, CYAN, 0.2 * k, 0.5))


class Mark(Scene):
    """The watermark: the bolt-N alone on transparency, legible at 150 px."""
    def construct(self):
        self.camera.background_opacity = 0
        k = config.frame_width / 8
        disc = Circle(radius=3.7 * k, fill_color=BG_OUT, fill_opacity=0.55, stroke_width=0)
        self.add(disc, bolt_n(4.8 * k))


class Banner(Scene):
    def construct(self):
        W, H = 16.0, 9.0  # designed on a 16x9 grid, scaled to Manim's frame
        art = VGroup(backdrop(W, H), *self.motifs())
        title = Text(NAME[1:], font=SANS, weight=HEAVY, font_size=150, color=INK)  # the bolt-N is the first letter
        title.scale_to_fit_width(7.0)
        mark = bolt_n(title.height).next_to(title, LEFT, buff=0.12).align_to(title, DOWN)
        head = VGroup(mark, title).move_to([0, 0.38, 0])
        tag = Text(TAG, font=SERIF, font_size=60, slant=ITALIC, color=GOLD).scale_to_fit_width(6.2)
        tag.next_to(head, DOWN, buff=0.28)
        art.add(head, lit(tag, GOLD, 0.12, 0.25))
        self.add(art.scale(config.frame_width / W, about_point=ORIGIN))

    def motifs(self) -> list[Mobject]:
        """Faint line drawings of the series' topics, kept outside the title's safe area."""
        dim = dict(stroke_color=DIM, stroke_opacity=0.45, stroke_width=2.2)
        out = []
        # golden-angle sunflower (right)
        k = np.arange(1, 260)
        r, th = 0.075 * np.sqrt(k), k * np.deg2rad(137.508)
        out.append(VGroup(*[Dot([5.9 + rr * np.cos(t), 1.2 + rr * np.sin(t), 0], radius=0.028, color=GOLD)
                            for rr, t in zip(r, th)]).set_opacity(0.55))
        # tesseract wireframe (left)
        verts = np.array([[x, y, z, w] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1) for w in (-1, 1)], float)
        def proj(v):
            a = 0.6
            x, y, z, w = v
            x, w = x * np.cos(a) - w * np.sin(a), x * np.sin(a) + w * np.cos(a)
            f = 2.2 / (3.2 - w)
            p = np.array([x * f, y * f, z * f])
            rx = np.array([[1, 0, 0], [0, np.cos(0.5), -np.sin(0.5)], [0, np.sin(0.5), np.cos(0.5)]])
            ry = np.array([[np.cos(0.6), 0, np.sin(0.6)], [0, 1, 0], [-np.sin(0.6), 0, np.cos(0.6)]])
            q = ry @ rx @ p
            return np.array([q[0] * 0.55 - 5.9, q[1] * 0.55 + 1.0, 0])
        edges = VGroup(*[Line(proj(verts[i]), proj(verts[j]), **dim) for i in range(16) for j in range(i + 1, 16)
                         if np.sum(verts[i] != verts[j]) == 1])
        out.append(edges.set_stroke(CYAN, 2, opacity=0.5))
        # playing cards (lower left)
        for i, (x, y, a) in enumerate([(-4.3, -1.9, 0.25), (-3.7, -2.05, -0.05), (-3.1, -1.95, -0.3)]):
            out.append(RoundedRectangle(corner_radius=0.08, width=0.75, height=1.05, **dim).rotate(a).move_to([x, y, 0]))
        # fourier epicycles tracing a curve (lower right)
        c = np.array([4.2, -2.0, 0])
        out.append(Circle(radius=0.6, **dim).move_to(c))
        p1 = c + 0.6 * np.array([np.cos(0.8), np.sin(0.8), 0])
        out.append(Circle(radius=0.3, **dim).move_to(p1))
        out.append(Line(c, p1, **dim))
        t = np.linspace(0, 2 * np.pi, 200)
        curve = VMobject(**dim).set_points_smoothly(np.stack([5.4 + 1.2 * t / (2 * np.pi), -2.0 + 0.35 * np.sin(3 * t) + 0.15 * np.sin(7 * t), 0 * t], 1))
        out.append(curve.set_stroke(GOLD, 2.2, opacity=0.5))
        # chaotic pendulum trail (top left) and orbit (top right)
        tt = np.linspace(0, 9, 600)
        trail = np.stack([-3.2 + 0.9 * np.sin(1.3 * tt) * np.cos(0.31 * tt), 3.0 + 0.6 * np.sin(2.1 * tt + 1) * np.sin(0.23 * tt), 0 * tt], 1)
        out.append(VMobject(**dim).set_points_smoothly(trail).set_stroke(GOLD, 1.6, opacity=0.35))
        out.append(orbit(1.3, 0.45, 0.25, CYAN, 2, 0.4).move_to([3.4, 3.0, 0]))
        out.append(Dot([3.4, 3.0, 0], radius=0.09, color=GOLD).set_opacity(0.7))
        return out
