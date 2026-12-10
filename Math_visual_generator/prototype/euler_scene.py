"""Wordless 90 s prototype: why e^{iπ} = −1, shown by compounding (1 + iπ/n)^n.

Look ("ember & ice"): warm-black graded background with grain, slate grid,
amber = the compounding walk, ice = the exact circle, rose = where we land.
Every beat-aligned event lands on the 100 BPM grid of the music track
(BEAT = 0.6 s); the scene logs its own event times to events.json so the
SFX mixer places sounds sample-accurately against what was rendered.

Render: python -m manim -qh euler_scene.py Euler
"""
from __future__ import annotations

import json
import os
import math
from pathlib import Path

import numpy as np
from manim import *

from euler_math import DISCRETE_N, N_MAX, endpoint, fmt_complex, path_points, unit_point

BEAT = 0.6
BG = "#0B0E14"
INK = "#ECE8E1"
DIM = "#6F7889"
GRID = "#1C2431"
AXIS = "#3A4558"
AMBER = "#FFB13B"
ICE = "#5FD4FF"
ROSE = "#FF5C8A"
MATH_FONT = "Cambria"
MONO = "Consolas"

HUD_X = -4.55  # centre of the left-hand readout column
EVENTS_PATH = Path(__file__).with_name("events.json")


def mt(markup: str, size: float = 60, color=INK) -> MarkupText:
    return MarkupText(markup, font=MATH_FONT, font_size=size, color=color)


_TEXT_CACHE: dict = {}


def mono(s: str, size: float = 40, color=INK) -> Text:
    # Live readouts rebuild every frame; Pango layout is the slow part.
    key = (s, size, color)
    if key not in _TEXT_CACHE:
        _TEXT_CACHE[key] = Text(s, font=MONO, font_size=size, color=color)
    return _TEXT_CACHE[key].copy()


def with_glow(mob: VMobject, color, width: float, layers=((5.0, 0.06), (2.6, 0.14))) -> VGroup:
    """Soft neon glow: wide, faint copies of the stroke behind the crisp one."""
    halos = [mob.copy().set_fill(opacity=0).set_stroke(color, width * k, opacity=o) for k, o in layers]
    mob.set_stroke(color, width, opacity=1)
    return VGroup(*halos, mob)


def background_png() -> str:
    h, w = config.pixel_height, config.pixel_width
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.sqrt(((xx - w * 0.58) / w) ** 2 + ((yy - h * 0.45) / h) ** 2 * 0.8)
    inner, outer = np.array([22, 27, 38]), np.array([6, 7, 11])
    t = np.clip(r / 0.75, 0, 1)[..., None] ** 1.3
    img = inner * (1 - t) + outer * t
    img += np.random.default_rng(7).normal(0, 2.2, (h, w, 1))
    from PIL import Image

    path = Path(__file__).with_name(f"bg_{w}x{h}.png")
    if not path.exists():
        Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(path)
    return str(path)


class Euler(Scene):
    def construct(self):
        self.camera.background_color = BG
        self.events: list[dict] = []
        # Baked into the camera's base layer: copied per frame, not composited.
        self.camera.background_image = background_png()
        self.camera.init_background()
        self.camera.reset()

        self.clock = ValueTracker(0)
        self.clock.add_updater(lambda m, dt: m.increment_value(dt))
        self.add(self.clock)
        self.add(self.dust())

        self.act_hook()
        self.act_setup()
        self.act_build()
        self.act_converge()
        self.act_reveal()
        self.act_circle()
        self.act_finale()

        EVENTS_PATH.write_text(json.dumps({"duration": self.now(), "events": self.events}, indent=1), encoding="utf-8")

    # ---------- timing helpers ----------
    def play(self, *args, **kwargs):
        # render.py's count pass logs every play's duration (waits included,
        # since Scene.wait goes through play) to balance parallel chunks.
        t0 = self.now()
        super().play(*args, **kwargs)
        log = os.environ.get("EULER_PLAY_LOG")
        if log:
            with open(log, "a") as fh:
                fh.write(f"{self.now() - t0:.4f}\n")

    def now(self) -> float:
        return self.renderer.time

    def till(self, t: float, *anims, **kw):
        rt = t - self.now()
        if rt < 1e-3:
            return
        if anims:
            self.play(*anims, run_time=rt, **kw)
        else:
            self.wait(rt)

    def sfx(self, kind: str, at: float | None = None, **params):
        self.events.append({"t": round(self.now() if at is None else at, 4), "kind": kind, **params})

    def beat_pulse(self, amp=0.35) -> float:
        phase = self.clock.get_value() % BEAT
        return 1 + amp * math.exp(-phase / 0.09)

    def pulsing_dot(self, color, radius=0.09) -> VGroup:
        core = Dot(radius=radius, color=color)
        halo = Dot(radius=radius * 2.6, color=color).set_opacity(0.18)
        g = VGroup(halo, core)
        base = halo.width

        def upd(m):
            m[0].set(width=base * self.beat_pulse())

        g.add_updater(upd)
        return g

    def flash(self, mob, color, life=0.6, grow=2.2):
        """Fire-and-forget expanding ghost of mob; consumes no timeline."""
        base = mob.copy().clear_updaters().set_color(color)
        ghost = base.copy()
        age = [0.0]

        def upd(m, dt):
            age[0] += dt
            a = min(age[0] / life, 1.0)
            m.become(base.copy().scale(1 + (grow - 1) * rate_functions.ease_out_cubic(a)).set_opacity(1 - a))

        ghost.add_updater(upd)
        self.add(ghost)

    # ---------- ambient ----------
    def dust(self) -> VGroup:
        rng = np.random.default_rng(11)
        motes = VGroup()
        for _ in range(70):
            d = Dot(
                point=[rng.uniform(-7.4, 7.4), rng.uniform(-4.2, 4.2), 0],
                radius=rng.uniform(0.008, 0.026),
                color=[INK, ICE, AMBER][rng.integers(3)],
            ).set_opacity(rng.uniform(0.06, 0.28))
            vel = np.array([rng.uniform(-0.06, 0.06), rng.uniform(0.02, 0.10), 0])

            def drift(m, dt, vel=vel):
                m.shift(vel * dt)
                x, y = m.get_center()[:2]
                if y > 4.3:
                    m.shift(DOWN * 8.6)
                if abs(x) > 7.5:
                    m.shift(RIGHT * (-15 if x > 0 else 15))

            d.add_updater(drift)
            motes.add(d)
        return motes

    # ---------- world (complex plane) ----------
    def make_plane(self):
        plane = ComplexPlane(
            x_range=[-4, 3, 1],
            y_range=[-2, 4, 1],
            background_line_style={"stroke_color": GRID, "stroke_width": 1.4, "stroke_opacity": 1},
            faded_line_style={"stroke_color": GRID, "stroke_width": 0.8, "stroke_opacity": 0.55},
            faded_line_ratio=2,
            axis_config={"stroke_color": AXIS, "stroke_width": 2.2},
        )
        plane.scale(1.85)
        plane.shift(np.array([2.6, -2.85, 0]) - plane.n2p(0))
        return plane

    def unit(self) -> float:
        return np.linalg.norm(self.plane.n2p(1) - self.plane.n2p(0))

    def P(self, z: complex):
        return self.plane.n2p(z)

    def anchored_label(self, markup: str, z: complex, direction, size=34, color=DIM) -> MarkupText:
        lab = mt(markup, size, color)
        lab.add_updater(lambda m: m.next_to(self.P(z), direction, buff=0.14))
        return lab

    # ---------- walk geometry ----------
    def right_angle(self, p: complex, size=0.13) -> VMobject:
        u = p / abs(p)
        a, b = self.P(p) - size * self.dir(u), self.P(p) + size * self.dir(1j * u)
        c = a + size * self.dir(1j * u)
        return VMobject(stroke_color=INK, stroke_width=1.6, stroke_opacity=0.7).set_points_as_corners([a, c, b])

    @staticmethod
    def dir(z: complex):
        return np.array([z.real, z.imag, 0.0])

    def fan_triangle(self, a: complex, b: complex, k: int, n: int) -> Polygon:
        op = 0.22 if k % 2 == 0 else 0.10
        op *= min(1.0, 12 / n) ** 0.5 if n > 12 else 1.0
        return Polygon(self.P(0), self.P(a), self.P(b), stroke_width=0, fill_color=AMBER, fill_opacity=op)

    def Pv(self, zs) -> np.ndarray:
        """Vectorized plane mapping: complex array -> (N, 3) scene points."""
        zs = np.asarray(zs, dtype=complex)
        o = self.P(0)
        ex, ey = self.P(1) - o, self.P(1j) - o
        return o + np.outer(zs.real, ex) + np.outer(zs.imag, ey)

    @staticmethod
    def segments(starts: np.ndarray, ends: np.ndarray, **style) -> VMobject:
        """Many straight segments as one multi-path VMobject, built in numpy
        (Manim splits subpaths where one curve's end != the next's start)."""
        a, b = starts, ends
        quads = np.stack([a, a + (b - a) / 3, a + 2 * (b - a) / 3, b], axis=1).reshape(-1, 3)
        m = VMobject(**style)
        m.set_points(quads)
        return m

    def fan_parity(self, P: np.ndarray, parity: int, op: float) -> VMobject:
        """Every other fan triangle (O, z^k, z^k+1) as closed subpaths of one mobject."""
        o = np.repeat(self.P(0)[None], len(P) - 1, axis=0)
        a, b = P[:-1], P[1:]
        idx = np.arange(parity, len(P) - 1, 2)
        if len(idx) == 0:
            return VMobject()
        o, a, b = o[idx], a[idx], b[idx]
        edges = [np.stack([u, u + (v - u) / 3, u + 2 * (v - u) / 3, v], axis=1) for u, v in ((o, a), (a, b), (b, o))]
        tri = np.concatenate(edges, axis=1).reshape(-1, 3)
        m = VMobject(stroke_width=0, fill_color=AMBER, fill_opacity=op)
        m.set_points(tri)
        return m

    def walk_snapshot(self, n: int) -> VGroup:
        """Full drawing of the n-step walk; used every frame while n sweeps."""
        P = self.Pv(path_points(n))
        fan = VGroup()
        if n <= 64:
            damp = min(1.0, 12 / n) ** 0.5 if n > 12 else 1.0
            fan.add(self.fan_parity(P, 0, 0.22 * damp), self.fan_parity(P, 1, 0.10 * damp))
        else:
            fan.add(VMobject(stroke_width=0, fill_color=AMBER, fill_opacity=0.15).set_points_as_corners(
                np.vstack([self.P(0)[None], P, self.P(0)[None]])))
        spokes = VGroup()
        if n <= 400:
            op = 0.45 * min(1.0, 10 / n) ** 0.6
            spokes.add(self.segments(np.repeat(self.P(0)[None], n, axis=0), P[1:],
                                     stroke_color=INK, stroke_width=1, stroke_opacity=op))
        path = with_glow(VMobject().set_points_as_corners(P), AMBER, 3.6 if n < 40 else 3.0)
        return VGroup(fan, spokes, path)

    def convergence_curve(self, m_hi: float) -> VMobject:
        ms = np.geomspace(1, max(1.0001, m_hi), 400)
        zs = np.exp(ms * np.log(1 + 1j * np.pi / ms))  # == endpoint(m), vectorized
        return VMobject(stroke_color=ROSE, stroke_width=2, stroke_opacity=0.55).set_points_as_corners(self.Pv(zs))

    # ================= ACT 1 · hook (0 – 9.6, quiet intro) =================
    def act_hook(self):
        title = mt("<i>e</i><sup><i>iπ</i></sup> = ?", 150)
        title.move_to(ORIGIN)
        g_e, g_i, g_pi, g_eq, g_q = title  # glyphs: e, i, π, =, ?

        consts = VGroup(mt("<i>e</i>", 150, AMBER), mt("<i>i</i>", 150, ICE), mt("π", 150, ROSE))
        consts.arrange(RIGHT, buff=2.6).shift(UP * 0.5)
        caps = VGroup(mono("2.71828…", 30, DIM), mono("√−1", 30, DIM), mono("3.14159…", 30, DIM))
        for c, cap in zip(consts, caps):
            cap.next_to(c, DOWN, buff=1.25)

        # Tiny emblem under each constant: growth, quarter-turn, circle.
        e_curve = with_glow(
            FunctionGraph(lambda x: 0.12 * math.exp(x), x_range=[-1.6, 1.4], color=AMBER).move_to(consts[0].get_bottom() + DOWN * 0.6),
            AMBER, 2.4,
        )
        arrow = Arrow(ORIGIN, RIGHT * 0.7, buff=0, color=ICE, stroke_width=4, max_tip_length_to_length_ratio=0.3)
        arrow.shift(consts[1].get_bottom() + DOWN * 0.65 - arrow.get_start() + LEFT * 0.0)
        ring = with_glow(Circle(radius=0.3, color=ROSE).move_to(consts[2].get_bottom() + DOWN * 0.65), ROSE, 2.4)

        for k, (c, cap, emblem) in enumerate(zip(consts, caps, (e_curve, arrow, ring))):
            t0 = BEAT * (2 + 4 * k)  # 1.2, 3.6, 6.0
            self.till(t0)
            self.sfx("tick", note=("F5", "C6", "Ab5")[k])
            anims = [FadeIn(c, scale=0.6), FadeIn(cap, shift=UP * 0.2)]
            if emblem is arrow:
                anims.append(GrowArrow(arrow))
            else:
                anims.append(Create(emblem))
            self.play(*anims, run_time=1.0)
            if emblem is arrow:
                self.play(Rotate(arrow, PI / 2, about_point=arrow.get_start()), run_time=0.8, rate_func=smooth)

        self.till(7.2)
        self.sfx("whoosh")
        self.play(
            FadeOut(VGroup(caps, e_curve, arrow, ring), shift=DOWN * 0.3),
            ReplacementTransform(consts[0], g_e),
            ReplacementTransform(consts[1], g_i),
            ReplacementTransform(consts[2], g_pi),
            run_time=1.2,
        )
        self.sfx("pop")
        self.play(FadeIn(g_eq, shift=LEFT * 0.3), FadeIn(g_q, scale=1.6), run_time=0.6)
        self.remove(g_e, g_i, g_pi, g_eq, g_q)
        self.add(title)
        self.play(g_q.animate.scale(1.15).set_color(ROSE), run_time=BEAT, rate_func=there_and_back)
        self.title = title

    # ================= ACT 2 · setup (9.6 – 19.2) =================
    def act_setup(self):
        self.till(9.6)
        self.sfx("impact")
        self.plane = self.make_plane()
        self.ucircle = Circle(radius=self.unit(), color=ICE, stroke_width=2, stroke_opacity=0.35).move_to(self.P(0))
        self.world = VGroup(self.plane, self.ucircle)
        labels = VGroup(
            self.anchored_label("1", 1, DR),
            self.anchored_label("−1", -1, DL),
            self.anchored_label("<i>i</i>", 1j, UL),
            self.anchored_label("0", 0, DL),
        )
        self.axis_labels = labels
        self.play(
            self.title.animate.scale(0.42).move_to([HUD_X, 3.15, 0]),
            Create(self.plane, lag_ratio=0.02),
            run_time=2.4,
        )
        self.play(Create(self.ucircle), FadeIn(labels), run_time=1.2)

        # The definition of e^x as compounding, then substitute x = iπ.
        card = mt("<i>e</i><sup><i>x</i></sup> = (1 + <i>x</i>/<i>n</i>)<sup><i>n</i></sup>", 52)
        card.move_to([HUD_X, 1.75, 0])
        nlim = mono("n → ∞", 26, DIM).next_to(card, DOWN, buff=0.2).align_to(card, RIGHT)
        self.till(13.2)
        self.sfx("tick", note="F5")
        self.play(FadeIn(card, shift=UP * 0.2), FadeIn(nlim), run_time=1.2)
        card2 = mt("<i>e</i><sup><i>iπ</i></sup> = (1 + <i>iπ</i>/<i>n</i>)<sup><i>n</i></sup>", 52)
        card2.move_to(card).align_to(card, LEFT)
        card2[1:3].set_color(AMBER)
        card2[7:9].set_color(AMBER)
        self.till(15.6)
        self.sfx("whoosh")
        self.play(TransformMatchingShapes(card, card2), run_time=1.2)
        self.card, self.nlim = card2, nlim

        # The walker starts at 1.
        self.walker = self.pulsing_dot(AMBER).move_to(self.P(1))
        self.n_label = mono("n = 1", 54, AMBER).move_to([HUD_X, -0.15, 0])
        self.till(18.0)
        self.sfx("pop")
        self.play(FadeIn(self.walker, scale=3), FadeIn(self.n_label, shift=UP * 0.2), run_time=0.6)
        self.readout = mono(" ", 38, ROSE).move_to([HUD_X, -1.05, 0])
        self.add(self.readout)

    # ================= ACT 3 · build (19.2 – 48.0) =================
    def act_build(self):
        # (n, beats per step, hold beats): 46 beats, 19.2 → 46.8, every step
        # landing on a beat or half-beat.
        plan = ((1, 5, 2), (2, 2, 2), (3, 1, 2), (4, 1, 2), (6, 0.5, 2), (8, 0.5, 1))
        self.landings = VGroup()
        self.old_paths = VGroup()
        self.add(self.old_paths)
        prev = None
        t = 19.2
        for n, step_beats, hold in plan:
            self.till(t)
            new_label = mono(f"n = {n}", 54, AMBER).move_to(self.n_label)
            anims = [Transform(self.n_label, new_label), self.walker.animate.move_to(self.P(1))]
            if prev is not None:
                fan, spokes, marks, path = prev
                self.remove(path)
                self.old_paths.add(path)
                anims += [
                    FadeOut(fan), FadeOut(spokes), FadeOut(marks),
                    path[0].animate.set_stroke(opacity=0), path[1].animate.set_stroke(opacity=0),
                    path[2].animate.set_stroke(opacity=0.16, width=2),
                    self.readout.animate.set_opacity(0.35),
                ]
                self.sfx("tick", note="C5")
            self.play(*anims, run_time=BEAT)
            prev = self.walk_n(n, step_beats * BEAT)
            self.sfx("pop")
            ring = Circle(radius=0.07, color=ROSE, stroke_width=2.5).move_to(self.P(endpoint(n)))
            ring.add_updater(lambda m, n=n: m.move_to(self.P(endpoint(n))))
            self.landings.add(ring)
            self.play(
                Transform(self.readout, mono(fmt_complex(endpoint(n)), 38, ROSE).move_to([HUD_X, -1.05, 0])),
                FadeIn(ring, scale=3),
                run_time=BEAT,
            )
            t += BEAT * (1 + n * step_beats + 1 + hold)
        self.till(t)
        self.add(self.landings)
        self.walk_parts = prev

    def walk_n(self, n: int, step_t: float):
        pts = path_points(n)
        fan, spokes, marks = VGroup(), VGroup(), VGroup()
        path = VMobject().set_points_as_corners([self.P(pts[0]), self.P(pts[0])])
        path_glow = with_glow(path, AMBER, 3.6 if n < 40 else 3.0)
        self.add(path_glow)
        corners = [self.P(pts[0])]
        for k, (a, b) in enumerate(zip(pts, pts[1:])):
            tri = self.fan_triangle(a, b, k, n)
            spoke = Line(self.P(0), self.P(a), stroke_color=INK, stroke_width=1, stroke_opacity=0.45)
            mark = self.right_angle(a, size=min(0.13, 0.45 * abs(b - a) * self.unit()))
            seg = Line(self.P(a), self.P(b), stroke_color=AMBER, stroke_width=3.6)
            fan.add(tri)
            spokes.add(spoke)
            marks.add(mark)
            self.play(
                FadeIn(tri),
                Create(spoke),
                Create(mark),
                Create(seg),
                self.walker.animate.move_to(self.P(b)),
                run_time=step_t,
                rate_func=rate_functions.ease_in_out_sine if step_t > 0.5 else linear,
            )
            self.sfx("tick", note="F5" if k % 2 == 0 else "Ab5", soft=n >= 6)
            corners.append(self.P(b))
            new_glow = with_glow(VMobject().set_points_as_corners(corners), AMBER, 3.6 if n < 40 else 3.0)
            self.remove(seg)
            path_glow.become(new_glow)
        self.add(fan, spokes, marks)  # regroup so each set can be faded as one
        self.bring_to_front(path_glow, self.walker)
        return fan, spokes, marks, path_glow

    # ================= ACT 4 · converge (48.0 – 60.0) =================
    def act_converge(self):
        fan, spokes, marks, path = self.walk_parts
        # Join the landing spots: they lie on one curve heading for −1.
        self.till(46.8)
        curve0 = self.convergence_curve(8)
        self.play(Create(curve0), FadeOut(self.old_paths), FadeOut(marks), run_time=1.2)

        self.till(48.0)
        self.sfx("whoosh")
        self.remove(fan, spokes, path, curve0)
        s = ValueTracker(0)
        n_of = lambda: max(8, int(round(8 * (N_MAX / 8) ** s.get_value())))
        walk = always_redraw(lambda: self.walk_snapshot(n_of()))
        curve = always_redraw(lambda: self.convergence_curve(8 * (N_MAX / 8) ** s.get_value()))
        self.walker.add_updater(lambda m: m.move_to(self.P(endpoint(n_of()))))
        live_n = always_redraw(lambda: mono(f"n = {n_of()}", 54, AMBER).move_to([HUD_X, -0.15, 0]))
        live_val = always_redraw(lambda: mono(fmt_complex(endpoint(n_of())), 38, ROSE).move_to([HUD_X, -1.05, 0]))
        self.remove(self.n_label, self.readout)
        self.add(walk, curve, self.landings, live_n, live_val)
        self.bring_to_front(self.walker)
        # Accelerating ticks while n climbs, denser as it speeds up.
        for k in range(16):
            self.sfx("tick", at=48.0 + 9.6 * (k / 16) ** 0.8, note="F5" if k % 2 else "C6", soft=True)
        # One eased 9.6 s sweep, split into 8 plays so parallel render chunks
        # can share it; each piece's rate_func reproduces the global easing.
        ease, parts = rate_functions.ease_in_out_sine, 8
        for k in range(parts):
            lo, hi = ease(k / parts), ease((k + 1) / parts)
            self.play(
                s.animate.set_value(hi),
                run_time=9.6 / parts,
                rate_func=lambda a, k=k, lo=lo, hi=hi: (ease((k + a) / parts) - lo) / (hi - lo),
            )

        # Breakdown (57.6 – 60.0): freeze at n = N_MAX, hold the tension.
        walk.clear_updaters()
        curve.clear_updaters()
        live_n.clear_updaters()
        live_val.clear_updaters()
        self.walker.clear_updaters()
        self.walker.add_updater(lambda m: m[0].set(width=0.47 * self.beat_pulse(0.6)))
        inf = mono("n → ∞", 54, AMBER).move_to(live_n)
        self.sfx("riser", dur=2.4)
        self.play(
            Transform(live_n, inf),
            walk[0].animate.set_opacity(0.06),
            walk[1].animate.set_opacity(0.03),
            self.landings.animate.set_opacity(0.35),
            run_time=2.4,
        )
        self.walk, self.curve, self.live_n, self.live_val = walk, curve, live_n, live_val

    # ================= ACT 5 · reveal (60.0 – 67.2) =================
    def act_reveal(self):
        self.till(60.0)
        self.sfx("impact", big=True)
        u = self.unit()
        arc = with_glow(Arc(radius=u, start_angle=0, angle=PI, arc_center=self.P(0)), ICE, 6)
        half_disc = Sector(radius=u, angle=PI, arc_center=self.P(0), fill_color=ICE, fill_opacity=0.10, stroke_width=0)
        target = self.pulsing_dot(ROSE, radius=0.11).move_to(self.P(-1))
        shock = VGroup(*[Circle(radius=0.1, color=ROSE, stroke_width=4).move_to(self.P(-1)) for _ in range(2)])
        new_title = mt("<i>e</i><sup><i>iπ</i></sup> = −1", 150).scale(0.42).move_to(self.title)
        new_title[4:].set_color(ROSE)
        self.add(shock)
        self.play(
            ReplacementTransform(self.walk[2], arc),
            ReplacementTransform(self.walk[0], half_disc),
            FadeOut(self.walk[1]),
            FadeOut(self.curve),
            FadeOut(self.landings),
            ReplacementTransform(self.walker, target),
            ReplacementTransform(self.title, new_title),
            Transform(self.live_val, mono("= −1", 54, ROSE).move_to(self.live_val)),
            Transform(self.live_n, mono("n = ∞", 54, AMBER).move_to(self.live_n)),
            LaggedStart(
                *[c.animate.scale(14 + 8 * k).set_stroke(opacity=0) for k, c in enumerate(shock)],
                lag_ratio=0.25,
            ),
            run_time=1.2,
        )
        self.remove(shock)
        self.title = new_title
        self.arc, self.half_disc, self.target = arc, half_disc, target

        # Re-frame on the unit circle; label the walked arc: length π.
        self.till(62.4)
        self.sfx("whoosh")
        self.world.add(arc, half_disc)
        k = 2.96 / self.unit()
        o_now, o_new = self.P(0), np.array([2.3, -0.1, 0])
        self.target.add_updater(lambda m: m.move_to(self.P(-1)))
        self.play(
            self.world.animate.scale(k, about_point=o_now).shift(o_new - o_now),
            FadeOut(VGroup(self.card, self.nlim, self.live_n), shift=LEFT * 0.4),
            self.live_val.animate.set_opacity(0),
            run_time=1.8,
            rate_func=rate_functions.ease_in_out_cubic,
        )
        self.remove(self.live_val)
        self.till(64.8)
        self.sfx("tick", note="C6")
        pi_lab = mt("π", 64, ICE)
        pi_lab.add_updater(lambda m: m.move_to(self.P(1.2 * unit_point(0.75 * PI))))
        trace = Arc(radius=self.unit(), start_angle=0, angle=PI, arc_center=self.P(0), color=INK, stroke_width=3)
        self.play(Create(trace), FadeIn(pi_lab, scale=0.5), run_time=1.2, rate_func=smooth)
        self.play(FadeOut(trace), run_time=0.6)
        self.pi_lab = pi_lab

    # ================= ACT 6 · walk the circle (67.2 – 76.8) =================
    def act_circle(self):
        theta = ValueTracker(0)
        th = theta.get_value
        spoke = always_redraw(lambda: Line(self.P(0), self.P(unit_point(th())), stroke_color=INK, stroke_width=2, stroke_opacity=0.7))
        sweep = always_redraw(
            lambda: with_glow(
                Arc(radius=self.unit(), start_angle=0, angle=max(th(), 1e-4), arc_center=self.P(0)), AMBER, 5
            )
        )
        dot = self.pulsing_dot(AMBER).move_to(self.P(1))
        dot.add_updater(lambda m: m.move_to(self.P(unit_point(th()))))
        formula = mt("<i>e</i><sup><i>iθ</i></sup>", 72, AMBER).move_to([HUD_X, 1.2, 0])
        th_read = always_redraw(lambda: mono(f"θ = {th() / PI:.2f}π", 46, INK).move_to([HUD_X, 0.05, 0]))
        val_read = always_redraw(lambda: mono(fmt_complex(unit_point(th())), 38, ROSE).move_to([HUD_X, -0.85, 0]))
        neg_i = self.anchored_label("−<i>i</i>", -1j, DL)

        self.till(66.6)
        self.play(FadeIn(formula, shift=UP * 0.2), FadeIn(th_read), FadeIn(val_read), FadeIn(dot, scale=3), FadeIn(neg_i), run_time=0.6)
        self.add(sweep, spoke)
        self.bring_to_front(dot)

        # One quarter-turn per bar: i, −1, −i, 1 land on the bar lines.
        labels = {1: self.axis_labels[2], 2: self.axis_labels[1], 3: neg_i, 4: self.axis_labels[0]}
        for q in range(1, 5):
            self.play(theta.animate.set_value(q * PI / 2), run_time=4 * BEAT, rate_func=linear)
            self.sfx("chime", note=("C6", "F5", "Ab5", "F6")[q - 1])
            self.flash(labels[q], AMBER)
        self.circle_parts = VGroup(spoke, sweep, dot, formula, th_read, val_read, neg_i)

    # ================= ACT 7 · finale (76.8 – 90.0) =================
    def act_finale(self):
        self.till(76.8)
        self.sfx("whoosh")
        for m in self.circle_parts:
            m.clear_updaters()
        src = self.title
        final = mt("<i>e</i><sup><i>iπ</i></sup> + 1 = 0", 150).move_to([0, 0.3, 0])
        f_e, f_i, f_pi, f_plus, f_one, f_eq, f_zero = final
        s_e, s_i, s_pi, s_eq, s_minus, s_one = src
        # Backdrop goes in *below* the title glyphs (draw order, not z_index:
        # ReplacementTransform targets take their source's slot in the list).
        backdrop = Rectangle(width=16, height=9, fill_color=BG, fill_opacity=0, stroke_width=0)
        self.add(backdrop)
        self.bring_to_front(src)
        self.play(
            backdrop.animate.set_fill(opacity=0.72),
            FadeOut(self.circle_parts),
            FadeOut(self.pi_lab),
            ReplacementTransform(s_e, f_e),
            ReplacementTransform(s_i, f_i),
            ReplacementTransform(s_pi, f_pi),
            ReplacementTransform(s_eq, f_eq),
            # "−1" hops over the equals sign and becomes "+1".
            ReplacementTransform(s_minus, f_plus, path_arc=PI / 2),
            ReplacementTransform(s_one, f_one, path_arc=PI / 2),
            run_time=BEAT,
        )
        self.sfx("pop")
        self.play(FadeIn(f_zero, shift=UP * 0.4), run_time=0.6)
        self.add(final)

        notes = ("F5", "Ab5", "Bb5", "C6", "Eb6")
        colors = (AMBER, ICE, ROSE, INK, INK)
        for k, (glyph, color) in enumerate(zip((f_e, f_i, f_pi, f_one, f_zero), colors)):
            self.till(78.0 + 1.2 * k)
            self.sfx("chime", note=notes[k])
            self.flash(glyph, color, life=0.9, grow=1.8)
            self.play(glyph.animate.set_color(color).scale(1.25), run_time=0.3, rate_func=rate_functions.ease_out_back)
            self.play(glyph.animate.scale(1 / 1.25), run_time=0.3)

        # Everything resolves back onto the circle.
        self.till(84.0)
        self.sfx("chime", note="F6")
        ring = with_glow(Circle(radius=self.unit(), arc_center=self.P(0)), ICE, 4)
        self.play(
            FadeOut(backdrop),
            final.animate.scale(0.6).move_to([HUD_X + 0.1, 0.3, 0]),
            Create(ring),
            run_time=2.4,
            rate_func=smooth,
        )
        self.till(86.4)
        everything = [m for m in self.mobjects if not isinstance(m, ValueTracker)]
        self.play(*[FadeOut(m) for m in everything], run_time=3.6, rate_func=rate_functions.ease_in_sine)
