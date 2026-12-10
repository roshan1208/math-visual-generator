"""v3: narrated, camera-directed "why e^{iπ} = −1".

Timing comes from build/narration.json (the voice leads; sections run back
to back and the music is fitted around them): animations fire on the word
they illustrate. Opens cold on the payoff and ends on its first frame (loop).

The "camera" is three trackers (centre x/y, log zoom). Every world-space
object is either rebuilt from them each frame (always_redraw) or carries an
updater that maps its math-space base points through them, so zooms and pans
are single tracker animations and nothing has to be regrouped.

Frame-exact clock: every play is quantised to whole frames and counted in
self.frame, so picture and audio cannot drift apart across ~200 plays.

Render: python render.py   (parallel chunks, see render.py)
"""
from __future__ import annotations

import json
import math
import os
from pathlib import Path

import numpy as np
from manim import *

from euler_math import endpoint, path_points, unit_point

HERE = Path(__file__).parent
NARR = json.loads((HERE / "build" / "narration.json").read_text(encoding="utf-8"))
END = NARR["end"]
BEAT = 60 / 128
BAR = 4 * BEAT
PH = {p["id"]: p["start"] for p in NARR["phrases"]}

BG = "#0B0E14"
INK = "#ECE8E1"
DIM = "#6F7889"
GRID = "#1A2230"
AXIS = "#3A4558"
AMBER = "#FFB13B"
ICE = "#5FD4FF"
ROSE = "#FF5C8A"
MATH_FONT = "Cambria"
MONO = "Consolas"
EVENTS_PATH = HERE / "build" / "events.json"
TITLE_POS = np.array([-5.0, 3.3, 0])
FORMULA_POS = np.array([-4.4, 2.35, 0])
CALLOUT_POS = np.array([0, -2.45, 0])  # the bottom band belongs to the captions
HOOK_O = np.array([0.0, -0.85, 0.0])  # opening composition: unit circle centre / radius on screen
HOOK_R = 1.75
NLABEL_POS = np.array([-5.4, -3.2, 0])


def cue(pid: str, word: str, k: int = 1) -> float:
    """Absolute start time of the k-th spoken occurrence of word in a phrase."""
    words = next(p for p in NARR["phrases"] if p["id"] == pid)["words"]
    hits = [w["start"] for w in words if word.lower() in [t.strip(".,:?!…").lower() for t in w["text"].split()]]
    if len(hits) < k:
        raise KeyError(f"cue {pid}:{word}#{k} not in narration")
    return hits[k - 1]


def mt(markup: str, size: float = 60, color=INK) -> MarkupText:
    return MarkupText(markup, font=MATH_FONT, font_size=size, color=color)


_TEXT_CACHE: dict = {}


def mono(s: str, size: float = 40, color=INK) -> Text:
    key = (s, size, color)
    if key not in _TEXT_CACHE:
        _TEXT_CACHE[key] = Text(s, font=MONO, font_size=size, color=color)
    return _TEXT_CACHE[key].copy()


def with_glow(mob: VMobject, color, width: float, opacity: float = 1.0) -> VGroup:
    # One soft halo; the bloom post-pass does the rest.
    halo = mob.copy().set_fill(opacity=0).set_stroke(color, width * 3.2, opacity=0.10 * opacity)
    mob.set_stroke(color, width, opacity=opacity)
    return VGroup(halo, mob)


def segments(a: np.ndarray, b: np.ndarray, **style) -> VMobject:
    """Many straight segments as one multi-path VMobject (numpy-built)."""
    quads = np.stack([a, a + (b - a) / 3, a + 2 * (b - a) / 3, b], axis=1).reshape(-1, 3)
    m = VMobject(**style)
    if len(quads):
        m.set_points(quads)
    return m


def background_png() -> str:
    from PIL import Image

    h, w = config.pixel_height, config.pixel_width
    path = HERE / "build" / f"bg_{w}x{h}.png"
    if not path.exists():
        yy, xx = np.mgrid[0:h, 0:w]
        r = np.sqrt(((xx - w * 0.55) / w) ** 2 + ((yy - h * 0.45) / h) ** 2 * 0.8)
        inner, outer = np.array([22, 27, 38]), np.array([6, 7, 11])
        t = np.clip(r / 0.75, 0, 1)[..., None] ** 1.3
        img = inner * (1 - t) + outer * t + np.random.default_rng(7).normal(0, 2.0, (h, w, 1))
        Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(path)
    return str(path)


class Euler2(Scene):
    # ================= infrastructure =================
    def setup(self):
        self.fps = config.frame_rate
        self.frame = 0
        self.events: list[dict] = []
        self.dead: list[Mobject] = []  # finished fire-and-forget effects, removed at the next play

    def play(self, *anims, run_time=None, **kw):
        if run_time is None:
            run_time = max(getattr(a, "run_time", 1.0) for a in anims)
        k = max(1, round(run_time * self.fps))
        if self.dead:
            self.remove(*self.dead)
            self.dead.clear()
        # (k - 0.5)/fps makes Manim render exactly k frames (it uses arange).
        self.clock.set_value(self.frame / self.fps)
        super().play(*anims, run_time=(k - 0.5) / self.fps, **kw)
        self.frame += k
        log = os.environ.get("EULER_PLAY_LOG")
        if log:
            with open(log, "a") as fh:
                fh.write(f"{k / self.fps:.5f}\n")

    def now(self) -> float:
        return self.frame / self.fps

    def till(self, t: float, *anims, **kw):
        k = round(t * self.fps) - self.frame
        if k <= 0:
            if anims:
                raise RuntimeError(f"timeline overrun: wanted {t:.3f}, at {self.now():.3f}")
            if k < -1:
                print(f"OVERRUN till {t:.3f} reached at {self.now():.3f}", flush=True)
            return
        if anims:
            self.play(*anims, run_time=k / self.fps, **kw)
        else:
            self.wait(k / self.fps)

    def at(self, t: float, *anims, dur: float, **kw):
        """Wait until t, then play anims for dur seconds."""
        self.till(t)
        self.play(*anims, run_time=dur, **kw)

    def sfx(self, kind: str, at: float | None = None, **params):
        self.events.append({"t": round(self.now() if at is None else at, 4), "kind": kind, **params})

    def t(self) -> float:
        return self.clock.get_value()

    def beat_pulse(self, amp=0.35) -> float:
        return 1 + amp * math.exp(-(self.t() % BEAT) / 0.09)

    # ---------- camera ----------
    def u(self) -> float:
        return math.exp(self.cam_lu.get_value())

    def c(self) -> complex:
        c = complex(self.cam_x.get_value(), self.cam_y.get_value())
        age = self.t() - self.shake_t0
        if 0 <= age < 0.6:
            amp = self.shake_amp * math.exp(-age * 7) / self.u()
            c += complex(math.sin(age * 71), math.cos(age * 53)) * amp
        return c

    def P(self, z) -> np.ndarray:
        d = (complex(z) - self.c()) * self.u()
        return np.array([d.real, d.imag, 0.0])

    def Pv(self, zs) -> np.ndarray:
        zs = np.asarray(zs, dtype=complex)
        d = (zs - self.c()) * self.u()
        return np.stack([d.real, d.imag, np.zeros(len(zs))], axis=1)

    def cam(self, c: complex, u: float):
        return [self.cam_x.animate.set_value(c.real), self.cam_y.animate.set_value(c.imag),
                self.cam_lu.animate.set_value(math.log(u))]

    def cam_set(self, c: complex, u: float):
        self.cam_x.set_value(c.real)
        self.cam_y.set_value(c.imag)
        self.cam_lu.set_value(math.log(u))

    def shake(self, amp=0.12):
        self.shake_t0, self.shake_amp = self.now(), amp

    def worldify(self, base: VMobject) -> VMobject:
        """Copy of a math-space mobject that follows the camera every frame."""
        m = base.copy()
        pairs = list(zip(m.family_members_with_points(), base.family_members_with_points()))

        def upd(mm):
            u, c = self.u(), self.c()
            off = np.array([c.real, c.imag, 0.0])
            for a, b in pairs:
                a.points = (b.points - off) * u

        m.add_updater(upd)
        upd(m)
        return m

    def anchored(self, mob: Mobject, z, direction=ORIGIN, buff=0.14) -> Mobject:
        if np.allclose(direction, 0):
            mob.add_updater(lambda m: m.move_to(self.P(z)))
        else:
            mob.add_updater(lambda m: m.next_to(self.P(z), direction, buff=buff))
        return mob

    # ---------- fire-and-forget effects (consume no timeline) ----------
    def timed(self, mob: Mobject, t_in: float, t_out: float | None = None, fade=0.35, rise=0.15) -> Mobject:
        """Opacity (and a small rise) driven by the clock between t_in and t_out."""
        base = mob.copy()
        last = [None]

        def upd(m):
            t = self.t()
            a = np.clip((t - t_in) / fade, 0, 1)
            if t_out is not None:
                a = min(a, np.clip((t_out - t) / fade, 0, 1))
            a = float(rate_functions.smooth(a))
            if a != last[0]:  # rebuilding is the costly part: only when it changes
                m.become(base.copy().shift(DOWN * rise * (1 - a)).set_opacity(a))
                last[0] = a
            if t_out is not None and t > t_out + fade:
                m.clear_updaters()
                self.dead.append(m)

        mob.add_updater(upd)
        upd(mob)
        self.add(mob)
        return mob

    def flash(self, mob: Mobject, color, life=0.6, grow=2.0):
        hollow = isinstance(mob, VMobject) and mob.get_fill_opacity() == 0
        base = mob.copy().clear_updaters().set_color(color)
        if hollow:
            base.set_fill(opacity=0)
        ghost = base.copy()
        t0 = self.now()

        def upd(m):
            a = np.clip((self.t() - t0) / life, 0, 1)
            g = base.copy().scale(1 + (grow - 1) * rate_functions.ease_out_cubic(a))
            g.set_stroke(opacity=1 - a)
            if not hollow:
                g.set_fill(opacity=1 - a)
            m.become(g)
            if a >= 1:
                m.clear_updaters()
                self.dead.append(m)

        ghost.add_updater(upd)
        self.add(ghost)

    def shockwave(self, z, color=ROSE, rings=2):
        t0 = self.now()
        for k in range(rings):
            ring = Circle(radius=0.1, color=color, stroke_width=4)

            def upd(m, k=k):
                a = np.clip((self.t() - t0 - 0.12 * k) / 0.9, 0, 1)
                r = 0.1 + rate_functions.ease_out_cubic(a) * (3.2 + 1.2 * k)
                m.become(Circle(radius=r, color=color, stroke_width=4 * (1 - a) + 0.5).move_to(self.P(z)).set_stroke(opacity=1 - a))
                if a >= 1:
                    m.clear_updaters()
                    self.dead.append(m)

            ring.add_updater(upd)
            self.add(ring)

    def callout(self, text: str, t_in: float, t_out: float, color=INK, size=34, pos=CALLOUT_POS):
        lab = mt(text, size, color).move_to(pos)
        pill = RoundedRectangle(corner_radius=0.25, width=lab.width + 0.8, height=lab.height + 0.45,
                                fill_color=BG, fill_opacity=0.7, stroke_width=0).move_to(lab)
        return self.timed(VGroup(pill, lab), t_in, t_out)

    def pulsing_dot(self, color, radius=0.085) -> VGroup:
        core = Dot(radius=radius, color=color)
        halo = Dot(radius=radius * 2.6, color=color).set_opacity(0.2)
        g = VGroup(halo, core)
        base = halo.width
        g.add_updater(lambda m: m[0].set(width=base * self.beat_pulse()))
        return g

    def dust(self) -> VGroup:
        rng = np.random.default_rng(11)
        motes = VGroup()
        for _ in range(60):
            d = Dot(point=[rng.uniform(-7.4, 7.4), rng.uniform(-4.2, 4.2), 0], radius=rng.uniform(0.008, 0.024),
                    color=[INK, ICE, AMBER][rng.integers(3)]).set_opacity(rng.uniform(0.05, 0.22))
            vel = np.array([rng.uniform(-0.05, 0.05), rng.uniform(0.02, 0.09), 0])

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

    # ---------- world geometry ----------
    def grid_base(self) -> VMobject:
        xs, ys = np.arange(-7, 8), np.arange(-5, 7)
        a = [np.array([x, -5, 0.0]) for x in xs if x != 0] + [np.array([-7, y, 0.0]) for y in ys if y != 0]
        b = [np.array([x, 6, 0.0]) for x in xs if x != 0] + [np.array([7, y, 0.0]) for y in ys if y != 0]
        return segments(np.array(a), np.array(b), stroke_color=GRID, stroke_width=1.3)

    def right_angle_marks(self, verts: np.ndarray, zs: np.ndarray, size: float) -> VMobject:
        """Corner marks at screen vertices verts, between the radius and the step."""
        u = zs / np.abs(zs)
        ud = np.stack([u.real, u.imag, np.zeros(len(u))], 1)
        vd = np.stack([-u.imag, u.real, np.zeros(len(u))], 1)
        a = verts - size * ud
        c = a + size * vd
        b = verts + size * vd
        return segments(np.vstack([a, c]), np.vstack([c, b]), stroke_color=INK, stroke_width=1.6, stroke_opacity=0.75)

    def fan(self, P: np.ndarray, op_even: float, op_odd: float) -> VGroup:
        o = self.P(0)
        out = VGroup()
        for parity, op in ((0, op_even), (1, op_odd)):
            idx = np.arange(parity, len(P) - 1, 2)
            if len(idx) == 0:
                continue
            O = np.repeat(o[None], len(idx), 0)
            A, B = P[idx], P[idx + 1]
            edges = [np.stack([s, s + (e - s) / 3, s + 2 * (e - s) / 3, e], 1) for s, e in ((O, A), (A, B), (B, O))]
            m = VMobject(stroke_width=0, fill_color=AMBER, fill_opacity=op)
            m.set_points(np.concatenate(edges, 1).reshape(-1, 3))
            out.add(m)
        return out

    def walk_state(self):
        n = max(1, int(round(self.ntr.get_value())))
        prog = min(self.wprog.get_value(), n)
        return n, prog

    def walk_tip(self) -> complex:
        n, prog = self.walk_state()
        pts = path_points(n)
        k = int(math.floor(prog + 1e-9))
        if k >= n:
            return pts[n]
        return pts[k] + (pts[k + 1] - pts[k]) * (prog - k)

    def walk_drawing(self) -> VGroup:
        n, prog = self.walk_state()
        op = self.walk_op.get_value()
        if op <= 0.001:
            return VGroup()
        zs = np.array(path_points(n))
        k = int(math.floor(prog + 1e-9))
        tip = self.walk_tip()
        zdraw = np.append(zs[: k + 1], tip) if k < n else zs
        P = self.Pv(zdraw)
        damp = (min(1.0, 12 / n) ** 0.5 if n > 12 else 1.0) * op
        g = VGroup()
        if n <= 64:
            g.add(self.fan(P, 0.22 * damp, 0.10 * damp))
        else:
            g.add(VMobject(stroke_width=0, fill_color=AMBER, fill_opacity=0.15 * op).set_points_as_corners(
                np.vstack([self.P(0)[None], P, self.P(0)[None]])))
        if n <= 400 and len(P) > 1:
            sop = 0.45 * min(1.0, 10 / n) ** 0.6 * op
            g.add(segments(np.repeat(self.P(0)[None], len(P) - 1, 0), P[1:], stroke_color=INK, stroke_width=1, stroke_opacity=sop))
        if n <= 16:
            step_px = abs(zs[1] - zs[0]) * self.u()
            nm = min(k + (1 if k < n and prog > k else 0), n)
            if nm > 0:
                g.add(self.right_angle_marks(P[:nm], zs[:nm], min(0.16, 0.35 * step_px)).set_stroke(opacity=0.75 * op))
        if len(P) > 1:
            g.add(with_glow(VMobject().set_points_as_corners(P), AMBER, 3.4 if n < 40 else 2.8, op))
        return g

    def ghost_drawing(self) -> VGroup:
        g = VGroup()
        for n in self.ghosts:
            P = self.Pv(path_points(n))
            g.add(VMobject(stroke_color=AMBER, stroke_width=1.6, stroke_opacity=0.18 * self.ghost_op.get_value()).set_points_as_corners(P))
        return g

    def curve_drawing(self) -> VMobject:
        hi, op = self.curve_hi.get_value(), self.curve_op.get_value()
        if hi <= 1.001 or op <= 0.001:
            return VMobject()
        ms = np.geomspace(1, hi, 400)
        zs = np.exp(ms * np.log(1 + 1j * np.pi / ms))
        return VMobject(stroke_color=ROSE, stroke_width=2.2, stroke_opacity=0.6 * op).set_points_as_corners(self.Pv(zs))

    def landing_ring(self, n: int) -> Mobject:
        ring = Circle(radius=0.075, color=ROSE, stroke_width=2.5)
        ring.add_updater(lambda m: m.move_to(self.P(endpoint(n))).set_stroke(opacity=self.curve_op.get_value() * 0.9 + 0.1 if self.rings_on else 0))
        return ring

    def walk_n(self, n: int, t0: float, step_t: float, note_base=0):
        """Draw the n-step walk, one step per play, starting at t0."""
        self.till(t0)
        self.ntr.set_value(n)
        self.wprog.set_value(0)
        notes = ("G5", "A5", "B5", "D6", "E6", "G6")
        for k in range(n):
            self.play(self.wprog.animate.set_value(k + 1), run_time=step_t,
                      rate_func=rate_functions.ease_in_out_sine if step_t > 0.3 else linear)
            self.sfx("tick", note=notes[(k + note_base) % len(notes)], soft=n >= 4)
        ring = self.landing_ring(n)
        ring.update()  # place it before the flash copies it
        self.rings.add(ring)
        self.add(ring)
        self.flash(ring, ROSE, life=0.5, grow=3)
        self.sfx("pop")

    # ================= construct =================
    def construct(self):
        self.camera.background_image = background_png()
        self.camera.init_background()
        self.camera.reset()

        self.clock = ValueTracker(0)
        self.clock.add_updater(lambda m, dt: m.increment_value(dt))
        self.add(self.clock)
        self.cam_x, self.cam_y, self.cam_lu = ValueTracker(-0.4), ValueTracker(0.2), ValueTracker(math.log(2.4))
        self.add(self.cam_x, self.cam_y, self.cam_lu)
        self.shake_t0, self.shake_amp = -10.0, 0.0
        self.dust_layer = self.dust()
        self.add(self.dust_layer)

        # World state shared by the always_redraw objects.
        self.ntr, self.wprog, self.walk_op = ValueTracker(1), ValueTracker(0), ValueTracker(1)
        self.curve_hi, self.curve_op, self.ghost_op = ValueTracker(1), ValueTracker(1), ValueTracker(1)
        self.ghosts: list[int] = []
        self.rings = VGroup()
        self.rings_on = True

        self.act_hook()
        self.act_rotate()
        self.act_grow()
        self.act_walk()
        self.act_curve()
        self.act_drop()
        self.act_suspense()
        self.act_reveal()
        self.act_finale()
        EVENTS_PATH.write_text(json.dumps({"duration": self.now(), "events": self.events}, indent=1), encoding="utf-8")

    # ================= HOOK: cold open on the payoff =================
    def hook_layer(self):
        """The opening composition. The finale returns to exactly this frame, so the video loops."""
        ax = VGroup(Line(HOOK_O + LEFT * (HOOK_R + 1.3), HOOK_O + RIGHT * (HOOK_R + 1.3)),
                    Line(HOOK_O + DOWN * (HOOK_R + 0.45), HOOK_O + UP * (HOOK_R + 0.45))).set_stroke(AXIS, 2.4)
        circ = with_glow(Circle(radius=HOOK_R).move_to(HOOK_O), ICE, 2, 0.4)
        labs = VGroup(mt("1", 34, DIM).move_to(HOOK_O + RIGHT * (HOOK_R + 0.32) + DOWN * 0.3),
                      mt("−1", 34, DIM).move_to(HOOK_O + LEFT * (HOOK_R + 0.42) + DOWN * 0.3))
        dot = self.pulsing_dot(AMBER, 0.1).move_to(HOOK_O + RIGHT * HOOK_R)
        return ax, circ, labs, dot

    def act_hook(self):
        ax, circ, labs, dot = self.hook_layer()
        self.add(ax, circ, labs, dot)
        title = mt("<i>e</i><sup><i>iπ</i></sup> = −1", 160).scale(0.96).move_to([0, 2.55, 0])
        g_e, g_i, g_pi, g_eq, g_m, g_1 = title
        for g, col in ((g_e, AMBER), (g_i, ICE), (g_pi, ROSE), (g_m, ROSE), (g_1, ROSE)):
            g.set_color(col)
        phi = ValueTracker(0)

        def on_circle(a):
            return HOOK_O + HOOK_R * np.array([math.cos(a), math.sin(a), 0])

        dot.add_updater(lambda m: m.move_to(on_circle(phi.get_value())))
        trail = always_redraw(lambda: with_glow(Arc(radius=HOOK_R, start_angle=0, angle=max(phi.get_value(), 1e-4), arc_center=HOOK_O),
                                                AMBER, 4, 1.0 if phi.get_value() > 1e-3 else 0.0))
        self.add(trail)
        self.bring_to_front(dot)

        # "Raise e ... to an imaginary power": the equation builds on the words.
        self.till(cue("hook", "e") - 0.08)
        self.sfx("pop")
        self.sfx("tick", note="G5")
        self.play(FadeIn(g_e, scale=0.4, rate_func=rate_functions.ease_out_back), run_time=0.4)
        self.till(cue("hook", "imaginary") - 0.08)
        self.sfx("tick", note="B5")
        self.play(FadeIn(VGroup(g_i, g_pi), scale=0.4, rate_func=rate_functions.ease_out_back), run_time=0.4)
        # ...and the point swings round, accelerating into −1 on "minus".
        t_m = cue("hook", "minus")
        self.sfx("riser", dur=t_m - 0.12 - self.now())
        self.play(phi.animate.set_value(PI), run_time=t_m - 0.12 - self.now(), rate_func=rate_functions.ease_in_quad)
        self.sfx("impact", big=True)
        m1 = HOOK_O + LEFT * HOOK_R
        self.flash(Circle(radius=0.25).move_to(m1).set_stroke(ROSE, 4), ROSE, life=0.8, grow=6)
        self.flash(dot, ROSE, life=0.6, grow=3)
        for part in dot:
            part.set_fill(ROSE)
        self.play(FadeIn(g_eq, shift=LEFT * 0.4), FadeIn(VGroup(g_m, g_1), scale=2.2, rate_func=rate_functions.ease_out_back),
                  labs[1].animate.set_color(ROSE).scale(1.3), run_time=0.45)
        self.remove(*title)
        self.add(title)
        self.till(cue("hook", "Exactly") - 0.05)
        self.sfx("tick", note="E6")
        self.flash(VGroup(g_m, g_1).copy(), ROSE, life=0.6, grow=1.6)
        self.till(cue("hook", "impossible") - 0.05)
        self.sfx("click")
        self.play(Wiggle(title, scale_value=1.06, rotation_angle=0.02 * TAU), run_time=0.7)
        self.till(cue("hook", "else") - 0.1)
        self.sfx("chime", note="D6")
        self.flash(trail, AMBER, life=0.8, grow=1.12)
        self.wait(1 / self.fps)
        trail.clear_updaters()
        dot.clear_updaters()
        self.title, self.why = title, VGroup(ax, circ, labs, trail, dot)

    # ================= ROTATE (14.53 – 29.53): i is a quarter turn =================
    def act_rotate(self):
        t0 = PH["rotate"]
        self.till(t0 - 0.35)
        self.sfx("whoosh")
        self.cam_set(complex(-0.4, 0.2), 2.4)
        real_axis = self.worldify(Line([-6.5, 0, 0], [6.5, 0, 0], stroke_color=AXIS, stroke_width=2.4))
        labels = VGroup(
            self.anchored(mt("1", 34, DIM), 1, DOWN), self.anchored(mt("−1", 34, DIM), -1, DOWN),
            self.anchored(mt("0", 34, DIM), 0, DOWN),
        )
        self.lab_1, self.lab_m1 = labels[0], labels[1]
        dot_phi = ValueTracker(0)
        self.rot_dot = self.pulsing_dot(AMBER, 0.1)
        self.rot_dot.add_updater(lambda m: m.move_to(self.P(unit_point(dot_phi.get_value()))))
        self.play(
            self.title.animate.scale(0.36).move_to(TITLE_POS),
            FadeOut(self.why),
            Create(real_axis), FadeIn(labels), FadeIn(self.rot_dot, scale=3),
            run_time=0.9, rate_func=rate_functions.ease_in_out_cubic,
        )
        self.real_axis = real_axis

        # × (−1): flip across 0 (drawn as a half turn, which is the whole point).
        trail_from, trail_on = ValueTracker(0), ValueTracker(0)
        trail = always_redraw(lambda: with_glow(
            Arc(radius=self.u(), start_angle=trail_from.get_value(), angle=max(dot_phi.get_value() - trail_from.get_value(), 1e-4),
                arc_center=self.P(0)), AMBER, 3, trail_on.get_value()))
        self.add(trail)
        self.callout("× (−1)  :  flip", cue("rotate", "minus") - 0.1, cue("rotate", "Multiplying", 2) - 0.3)
        t_flip = cue("rotate", "flips")
        self.till(t_flip - 0.1)
        trail_on.set_value(1)
        self.sfx("whoosh")
        self.play(dot_phi.animate.set_value(PI), run_time=0.9, rate_func=rate_functions.ease_in_out_cubic)
        self.sfx("pop")
        self.flash(self.lab_m1, AMBER)
        # back to 1 (rewind), then reveal the vertical axis: i lives off the line.
        self.at(cue("rotate", "side") + 0.12, trail_on.animate.set_value(0), dot_phi.animate.set_value(0), dur=0.55,
                rate_func=rate_functions.ease_in_out_sine)
        grid = self.worldify(self.grid_base())
        imag_axis = self.worldify(Line([0, -5, 0], [0, 6, 0], stroke_color=AXIS, stroke_width=2.4))
        lab_i = self.anchored(mt("<i>i</i>", 38, DIM), 1j, UL)
        self.lab_i = lab_i
        self.ucircle_op = ValueTracker(0)
        ucircle = self.worldify(Circle(radius=1, stroke_color=ICE, stroke_width=2))
        # During the drop the circle breathes on the beat.
        ucircle.add_updater(lambda m: m.set_stroke(opacity=self.ucircle_op.get_value(),
                                                   width=2 * (self.beat_pulse(0.8) if self.ucircle_pulse else 1)))
        self.ucircle_pulse = False
        self.add(ucircle)
        t_mul_i = cue("rotate", "Multiplying", 2)
        self.till(t_mul_i)
        self.sfx("whoosh")
        self.play(Create(imag_axis), FadeIn(grid), FadeIn(lab_i), run_time=0.9)
        trail_from.set_value(0)
        self.callout("× <i>i</i>  :  a quarter turn", cue("rotate", "quarter") - 0.3, cue("rotate", "rotation") - 0.3, ICE)
        t_q = cue("rotate", "quarter")
        self.till(t_q - 0.15)
        trail_on.set_value(1)
        self.sfx("whoosh")
        corner = always_redraw(lambda: VMobject(stroke_color=INK, stroke_width=2, stroke_opacity=0.8).set_points_as_corners(
            [self.P(0.22), self.P(0.22 + 0.22j), self.P(0.22j)]))
        self.play(dot_phi.animate.set_value(PI / 2), run_time=0.8, rate_func=rate_functions.ease_in_out_back)
        self.add(corner)
        self.flash(lab_i, ICE)
        self.sfx("click")
        t_tw = cue("rotate", "twice")
        self.till(t_tw)
        self.sfx("whoosh")
        self.play(dot_phi.animate.set_value(PI), run_time=0.8, rate_func=rate_functions.ease_in_out_back)
        self.sfx("pop")
        self.flash(self.lab_m1, AMBER)
        sq = mt("<i>i</i> × <i>i</i> = −1", 44, INK)
        self.timed(sq.move_to(self.P(1.75 + 0.95j)), cue("rotate", "flipped") - 0.2, PH["grow"] - 0.4)
        # "i is a rotation": a full sweep traces the unit circle.
        t_rot = cue("rotate", "rotation")
        self.till(t_rot - 0.2)
        self.sfx("chime", note="D6")
        self.callout("<i>i</i>  =  rotation", t_rot - 0.2, PH["grow"] - 0.3, ICE, 38)
        self.play(dot_phi.animate.set_value(3 * PI), self.ucircle_op.animate.set_value(0.4), FadeOut(corner),
                  run_time=1.5, rate_func=rate_functions.ease_in_out_cubic)
        trail_on.set_value(0)
        self.remove(trail)
        self.world_static = VGroup(real_axis, imag_axis, grid, ucircle, labels, lab_i)

    # ================= GROW (29.53 – 44.53): e as compounding =================
    def act_grow(self):
        t0 = PH["grow"]
        self.till(t0 - 0.3)
        self.sfx("whoosh")
        # The plane steps back; a compounding chart takes the stage.
        self.play(FadeOut(self.world_static), FadeOut(self.rot_dot), run_time=0.6)
        X0, Y0, W, H = -3.2, -2.6, 6.4, 4.6

        def C(t, v):
            return np.array([X0 + t * W, Y0 + (v - 1) / 1.8 * H, 0])

        axes = VGroup(Line(C(0, 1), C(1.04, 1), stroke_color=AXIS, stroke_width=2.4),
                      Line(C(0, 1), C(0, 2.85), stroke_color=AXIS, stroke_width=2.4))
        yl = VGroup(mono("1", 26, DIM).next_to(C(0, 1), LEFT), mono("2", 26, DIM).next_to(C(0, 2), LEFT))
        xcap = mono("x = 1", 26, DIM).next_to(C(1, 1), DOWN)
        gn, gprog = ValueTracker(4), ValueTracker(0)

        def stair():
            n = max(1, int(round(gn.get_value())))
            prog = min(gprog.get_value(), n)
            k = int(math.floor(prog + 1e-9))
            pts = [C(0, 1)]
            v = 1.0
            for j in range(k):
                pts.append(C((j + 1) / n, v))
                v *= 1 + 1 / n
                pts.append(C((j + 1) / n, v))
            if k < n and prog > k:
                frac = prog - k
                pts.append(C((k + frac) / n, v))
            if len(pts) < 2:
                pts.append(C(0, 1))
            return with_glow(VMobject().set_points_as_corners(pts), AMBER, 3.4)

        def value_now():
            n = max(1, int(round(gn.get_value())))
            k = int(math.floor(min(gprog.get_value(), n) + 1e-9))
            return n, (1 + 1 / n) ** k

        stair_m = always_redraw(stair)
        readout = always_redraw(lambda: VGroup(
            mono(f"n = {value_now()[0]}", 32, DIM).move_to([5.3, 0.55, 0]),
            mono(f"{value_now()[1]:.3f}", 60, AMBER).move_to([5.3, -0.25, 0])))
        self.till(cue("grow", "e") - 0.1)
        self.sfx("pop")
        self.play(Create(axes), FadeIn(yl), FadeIn(xcap), run_time=0.7)
        self.add(stair_m, readout)
        # "Grow by a tiny fraction, again and again": 4 compounding hops on the beat.
        t_f = cue("grow", "fraction")
        for k in range(4):
            self.till(t_f + k * BEAT)
            self.play(gprog.animate.set_value(k + 1), run_time=BEAT * 0.8, rate_func=rate_functions.ease_out_back)
            self.sfx("tick", note=("G5", "A5", "B5", "D6")[k])
        formula = mt("(1 + <i>x</i>/<i>n</i>)<sup><i>n</i></sup>", 64).move_to([-0.2, 3.0, 0])
        self.till(cue("grow", "one") - 0.1)
        self.sfx("pop")
        self.play(LaggedStart(*[FadeIn(g, shift=UP * 0.2) for g in formula], lag_ratio=0.12), run_time=1.4)
        self.at(cue("grow", "times") - 0.1, Indicate(formula[-1], color=AMBER, scale_factor=1.6), dur=0.6)
        # "As n gets huge": staircase smooths into the curve, value → e.
        e_curve = DashedVMobject(VMobject().set_points_smoothly([C(t, math.exp(t)) for t in np.linspace(0, 1, 40)]), num_dashes=40)
        e_curve.set_stroke(ICE, 2, opacity=0.6)
        t_h = cue("grow", "huge")
        self.till(cue("grow", "As") - 0.05)
        gprog.set_value(10**9)
        self.sfx("riser", dur=1.9)
        self.play(gn.animate.set_value(1000), FadeIn(e_curve), run_time=t_h + 0.9 - self.now(),
                  rate_func=lambda a: (math.exp(a * math.log(250)) - 1) / 249)
        e_line = DashedLine(C(0, math.e), C(1.04, math.e), dash_length=0.12, stroke_color=ICE, stroke_width=2)
        e_lab = mt("<i>e</i> = 2.71828…", 48, ICE).next_to(C(0.02, math.e), UP, buff=0.18, aligned_edge=LEFT)
        f2 = mt("<i>e</i><sup><i>x</i></sup> = (1 + <i>x</i>/<i>n</i>)<sup><i>n</i></sup>", 64).move_to(formula)
        lim = mono("n → ∞", 26, DIM).next_to(f2, DOWN, buff=0.15).align_to(f2, RIGHT)
        self.till(cue("grow", "e", 2) - 0.1)
        self.sfx("impact")
        self.play(Create(e_line), FadeIn(e_lab, shift=LEFT * 0.3), FadeOut(readout),
                  TransformMatchingShapes(formula, f2), FadeIn(lim), run_time=0.8)
        self.chart = VGroup(axes, yl, xcap, stair_m, e_curve, e_line, e_lab)
        self.formula, self.lim = f2, lim

    # ================= WALK (44.53 – 59.53): multiply by (1 + iπ/n), n times =================
    def act_walk(self):
        t0 = PH["walk"]
        self.till(t0 - 0.6)
        self.sfx("whoosh")
        for m in self.chart:
            m.clear_updaters()
        self.cam_set(complex(-0.55, 1.5), 1.8)
        self.ucircle_op.set_value(0.35)
        big_pos = np.array([0.4, 2.3, 0])
        self.play(FadeOut(self.chart), FadeIn(self.world_static), FadeOut(self.lim),
                  self.formula.animate.scale(1.15).move_to(big_pos), run_time=0.6)
        f3 = mt("<i>e</i><sup><i>iπ</i></sup> = (1 + <i>iπ</i>/<i>n</i>)<sup><i>n</i></sup>", 76).move_to(big_pos)
        f3[1:3].set_color(AMBER)
        f3[7:9].set_color(AMBER)
        self.till(cue("walk", "e") - 0.05)
        self.sfx("whoosh")
        self.play(TransformMatchingShapes(self.formula, f3), run_time=0.8)
        self.formula = f3
        self.at(cue("walk", "plus") - 0.1, Indicate(f3[4:11], color=AMBER, scale_factor=1.12), dur=0.7)
        self.at(cue("walk", "times") - 0.15, Indicate(f3[12], color=AMBER, scale_factor=1.8), dur=0.6)

        # Demo: from 1, the step points at a right angle to the radius.
        demo_r = always_redraw(lambda: Line(self.P(0), self.P(1), stroke_color=ICE, stroke_width=3))
        demo_a = always_redraw(lambda: Arrow(self.P(1), self.P(1 + 0.9j), buff=0, color=AMBER, stroke_width=5,
                                             max_tip_length_to_length_ratio=0.22))
        demo_mark = always_redraw(lambda: self.right_angle_marks(self.P(1)[None], np.array([1 + 0j]), 0.22).set_stroke(width=2.4, opacity=1))
        # Formula to its corner; camera in close on 1 for the right-angle demo.
        self.lim = mono("n → ∞", 22, DIM)
        self.till(cue("walk", "Thanks") - 0.1)
        self.sfx("whoosh")
        self.play(f3.animate.scale(48 / 76).move_to(FORMULA_POS), *self.cam(complex(0.65, 0.15), 3.2),
                  run_time=0.8, rate_func=rate_functions.ease_in_out_cubic)
        self.lim.next_to(f3, DOWN, buff=0.1).align_to(f3, RIGHT)
        self.add(self.lim)
        self.till(cue("walk", "every") - 0.1)
        self.sfx("whoosh")
        self.play(Create(demo_r), GrowArrow(demo_a), run_time=0.6)
        self.till(cue("walk", "right") - 0.05)
        self.sfx("click")
        self.add(demo_mark)
        # Flash a plain square at the corner (the mark's own bounds would scale it off across the frame).
        self.flash(Square(side_length=0.22).move_to(self.P(1) + np.array([-0.11, 0.11, 0])).set_stroke(INK, 2.4).set_fill(opacity=0),
                   INK, life=0.7, grow=2.5)
        self.callout("every step ⟂ the radius", cue("walk", "right") - 0.05, cue("walk", "With") - 0.2)

        # n = 1: one big step from 1 to 1 + πi.
        self.walker = self.pulsing_dot(AMBER, 0.09)
        self.walker.add_updater(lambda m: m.move_to(self.P(self.walk_tip())))
        self.walk_obj = always_redraw(self.walk_drawing)
        self.ghost_obj = always_redraw(self.ghost_drawing)
        self.curve_obj = always_redraw(self.curve_drawing)
        self.ntr.set_value(1)
        self.wprog.set_value(0)
        self.n_label = always_redraw(lambda: mono(f"n = {self.walk_state()[0]}", 46, AMBER).move_to(NLABEL_POS, aligned_edge=LEFT))
        self.till(cue("walk", "With") - 0.1)
        self.play(FadeOut(demo_a), FadeOut(demo_mark), FadeOut(demo_r), FadeIn(self.n_label),
                  *self.cam(complex(-0.55, 1.5), 1.8), run_time=0.5, rate_func=rate_functions.ease_in_out_cubic)
        self.add(self.ghost_obj, self.curve_obj, self.walk_obj, self.walker)
        self.walk_n(1, cue("walk", "big") - 0.1, 1.2)
        self.sfx("impact")
        self.shake(0.08)

    # ================= CURVE (59.53 – 74.53): 2, 4, 8 steps =================
    def act_curve(self):
        for n, word, step in ((2, ("curve", "Two"), 0.42), (4, ("curve", "Four"), 0.2), (8, ("curve", "Eight"), 0.11)):
            self.ghosts.append(int(round(self.ntr.get_value())))
            self.walk_n(n, cue(*word) - 0.08, step, note_base=1)
        # Push in: the steps shrink, the turns get gentler.
        t_s = cue("curve", "shrink")
        self.till(t_s - 0.3)
        self.sfx("whoosh")
        self.play(*self.cam(complex(-0.45, 0.62), 3.1), self.ghost_op.animate.set_value(0.4), run_time=1.6,
                  rate_func=rate_functions.ease_in_out_cubic)
        # "...and the path starts to curve": the landing spots join up.
        self.till(cue("curve", "curve") - 0.4)
        self.sfx("chime", note="B5")
        self.play(*self.cam(complex(-0.55, 1.5), 1.8), self.curve_hi.animate.set_value(8), self.ghost_op.animate.set_value(0),
                  run_time=1.2, rate_func=rate_functions.ease_in_out_cubic)
        self.ghosts.clear()
        # "Now, let n grow": pull back into drop framing; the music's fill + a riser lead into the drop.
        self.till(cue("curve", "Now") + 0.3)
        self.sfx("whoosh")
        self.play(*self.cam(complex(-0.6, 1.35), 1.75), run_time=1.6, rate_func=rate_functions.ease_in_out_sine)
        self.sfx("riser", at=PH["drop"] - 1.875, dur=1.875)

    # ================= DROP (74.53 – 89.53): n → thousands =================
    def act_drop(self):
        t0 = PH["drop"]
        self.till(t0)
        self.sfx("impact", big=True)
        self.shake(0.1)
        self.flash(self.walker, AMBER, life=0.8, grow=4)
        self.wprog.set_value(10**9)
        t100, t1000 = cue("drop", "hundred"), cue("drop", "thousand")

        def sweep(a, b, until):
            la, lb = math.log(a), math.log(b)
            self.play(self.ntr.animate.set_value(b), self.curve_hi.animate.set_value(b), run_time=until - self.now(),
                      rate_func=lambda x: (math.exp(la + (lb - la) * rate_functions.ease_in_out_sine(x)) - a) / (b - a))

        for k, (a, b, until) in enumerate(((8, 30, t0 + BAR), (30, 100, t100 + 0.15), (100, 1000, t1000 + 0.15), (1000, 2000, cue("drop", "perfect") - 0.3))):
            sweep(a, b, until)
            self.sfx("tick", note=("B5", "D6", "E6", "G6")[k])
        # "...part of a perfect circle": the exact arc lights up under the path.
        self.arc_op = ValueTracker(0)
        exact = always_redraw(lambda: with_glow(Arc(radius=self.u(), start_angle=0, angle=PI, arc_center=self.P(0)), ICE, 5,
                                                self.arc_op.get_value()))
        self.add(exact)
        self.sfx("chime", note="G6")
        self.play(self.arc_op.animate.set_value(1), self.ucircle_op.animate.set_value(0.55), *self.cam(complex(0, 0.55), 3.0),
                  run_time=2.0, rate_func=rate_functions.ease_in_out_cubic)
        self.exact = exact
        # Ride the drop: the circle breathes on the beat.
        self.ucircle_pulse = True
        self.till(PH["suspense"] - 0.5)
        self.ucircle_pulse = False

    # ================= SUSPENSE (89.53 – 104.53): total length π → halfway =================
    def act_suspense(self):
        t0 = PH["suspense"]
        self.sfx("whoosh")
        self.rings_on = False
        # Swap the dense walk for a readable n = 12 one, then zoom onto its first step.
        self.play(self.walk_op.animate.set_value(0), self.curve_op.animate.set_value(0), self.arc_op.animate.set_value(0.25),
                  FadeOut(self.walker), FadeOut(self.n_label), run_time=0.5)
        n12 = path_points(12)
        steps12 = always_redraw(lambda: VMobject(stroke_color=AMBER, stroke_width=3).set_points_as_corners(self.Pv(n12)))
        first = always_redraw(lambda: with_glow(Line(self.P(n12[0]), self.P(n12[1])), AMBER, 6))
        self.till(t0 + 0.1)
        self.play(FadeIn(steps12), *self.cam(complex(1.05, 0.14), 8.0), run_time=1.2, rate_func=rate_functions.ease_in_out_cubic)
        self.add(first)
        lab = mt("π/<i>n</i>", 64, AMBER)
        self.anchored(lab, (n12[0] + n12[1]) / 2 + 0.07, RIGHT, buff=0.25)
        self.till(cue("suspense", "pi") - 0.1)
        self.sfx("tick", note="D6")
        self.play(FadeIn(lab, shift=LEFT * 0.2), run_time=0.4)
        # "...so together they add up to π": pull back, light the steps in sequence.
        hl = ValueTracker(0)
        lit = always_redraw(lambda: with_glow(VMobject().set_points_as_corners(self.Pv(n12[: max(2, int(hl.get_value()) + 1)])), ICE, 4)
                            if hl.get_value() > 0.5 else VMobject())
        self.add(lit)
        self.till(cue("suspense", "together") - 0.3)
        self.sfx("whoosh")
        self.play(*self.cam(complex(0, 0.5), 3.0), FadeOut(lab), run_time=1.0, rate_func=rate_functions.ease_in_out_cubic)
        self.play(hl.animate.set_value(12), run_time=cue("suspense", "pi", 2) - self.now(), rate_func=linear)
        sum_lab = mt("<i>n</i> × π/<i>n</i> = π", 52, ICE).move_to([4.9, 1.4, 0])
        self.sfx("chime", note="B5")
        self.timed(sum_lab, self.now(), cue("suspense", "walking") + 1.2)
        # "...walking π around a circle of radius one": radius, then the slow walk.
        self.till(cue("suspense", "walking") - 0.2)
        self.play(FadeOut(steps12), FadeOut(first), FadeOut(lit), run_time=0.5)
        radius = always_redraw(lambda: Line(self.P(0), self.P(1), stroke_color=INK, stroke_width=2.5))
        r_lab = self.anchored(mt("1", 40, INK), 0.5, DOWN, buff=0.12)
        self.till(cue("suspense", "radius") - 0.1)
        self.sfx("tick", note="G5")
        self.play(Create(radius), FadeIn(r_lab), run_time=0.5)
        theta = ValueTracker(0)
        self.theta = theta
        trail = always_redraw(lambda: with_glow(Arc(radius=self.u(), start_angle=0, angle=max(theta.get_value(), 1e-4),
                                                     arc_center=self.P(0)), ICE, 6))
        hero = self.pulsing_dot(ICE, 0.11)
        hero.add_updater(lambda m: m.move_to(self.P(unit_point(theta.get_value()))))
        pi_lab = mt("π", 60, ICE)
        pi_lab.add_updater(lambda m: m.move_to(self.P(1.22 * unit_point(theta.get_value() / 2))).set_opacity(min(1, theta.get_value())))
        self.add(trail, hero, pi_lab)
        self.till(cue("suspense", "halfway") - 0.4)
        self.sfx("whoosh")
        self.play(theta.animate.set_value(0.93 * PI), run_time=2.6, rate_func=rate_functions.ease_in_out_sine)
        # Hold on the edge: the last sliver crawls while the riser climbs.
        self.sfx("riser", dur=PH["reveal"] - self.now())
        self.play(theta.animate.set_value(0.985 * PI), radius.animate.set_stroke(opacity=0.3),
                  run_time=PH["reveal"] - 0.1 - self.now(), rate_func=rate_functions.ease_out_sine)
        self.hero, self.trail, self.radius, self.r_lab, self.pi_lab = hero, trail, radius, r_lab, pi_lab

    # ================= REVEAL (104.53 – 119.53) =================
    def act_reveal(self):
        t0 = PH["reveal"]
        self.play(self.theta.animate.set_value(PI), run_time=t0 - self.now(), rate_func=rate_functions.ease_in_quad)
        self.sfx("impact", big=True)
        self.shake(0.16)
        self.shockwave(-1)
        self.flash(self.hero, ROSE, life=0.7, grow=2.5)
        big = mt("−1", 96, ROSE)
        big.move_to(self.P(-1) + np.array([-0.9, 0.75, 0]))
        self.hero[1].set_color(ROSE)  # instant: animating it mid-camera-move detaches it from its halo
        self.play(FadeIn(big, scale=2.4, rate_func=rate_functions.ease_out_back),
                  *self.cam(complex(0, 0.5), 3.3), run_time=0.35)
        self.play(*self.cam(complex(0, 0.5), 3.0), run_time=0.45, rate_func=rate_functions.ease_out_cubic)

        # "e to the i pi equals minus one": the title comes home, word by word.
        center_title = mt("<i>e</i><sup><i>iπ</i></sup> = −1", 120).move_to([0, 3.0, 0])
        center_title[4:].set_color(ROSE)
        self.till(cue("reveal", "e") - 0.15)
        self.sfx("whoosh")
        self.play(Transform(self.title, center_title), FadeOut(big), FadeOut(self.formula), FadeOut(self.lim),
                  FadeOut(self.r_lab), FadeOut(self.radius), FadeOut(self.pi_lab),
                  *self.cam(complex(0, 0.25), 2.2), run_time=0.6, rate_func=rate_functions.ease_in_out_cubic)
        for word, idx, col in ((("reveal", "e"), [0], AMBER), (("reveal", "i"), [1], ICE), (("reveal", "pi"), [2], ROSE), (("reveal", "minus", 2), [4, 5], ROSE)):
            t = cue(*word)
            self.till(max(t - 0.05, self.now()))
            for i in idx:
                self.flash(self.title[i], col, life=0.5, grow=1.6)
            self.sfx("tick", note="D6")
            self.wait(1 / self.fps)

        # "growth, turned sideways by i": e^{iθ}'s velocity is i × position — a tangent, so it circles.
        th = ValueTracker(PI)
        self.remove(self.trail)
        self.hero.clear_updaters()
        self.hero.add_updater(lambda m: m.move_to(self.P(unit_point(th.get_value()))))
        self.hero.add_updater(lambda m: m[0].set(width=0.57 * self.beat_pulse()))
        spoke = always_redraw(lambda: Arrow(self.P(0), self.P(unit_point(th.get_value())), buff=0, color=AMBER, stroke_width=4,
                                            max_tip_length_to_length_ratio=0.08))
        tangent = always_redraw(lambda: Arrow(self.P(unit_point(th.get_value())), self.P(unit_point(th.get_value()) * (1 + 0.75j)),
                                              buff=0, color=ICE, stroke_width=5, max_tip_length_to_length_ratio=0.22))
        t_lab = mt("× <i>i</i>", 40, ICE)
        t_lab.add_updater(lambda m: m.move_to(self.P(unit_point(th.get_value()) * (1 + 0.75j) * 1.18)))
        sweep_trail = always_redraw(lambda: with_glow(Arc(radius=self.u(), start_angle=PI, angle=max(th.get_value() - PI, 1e-4),
                                                          arc_center=self.P(0)), AMBER, 4))
        self.till(cue("reveal", "growth") - 0.15)
        self.sfx("pop")
        self.play(GrowArrow(spoke), run_time=0.4)
        self.till(cue("reveal", "sideways") - 0.1)
        self.sfx("pop")
        self.play(GrowArrow(tangent), FadeIn(t_lab), run_time=0.4)
        self.callout("growth, turned\nsideways  →  a circle", cue("reveal", "sideways"), PH["finale"] - 0.3, INK, 32,
                     pos=np.array([4.75, -0.9, 0]))
        self.add(sweep_trail)
        self.bring_to_front(self.hero)
        # One full lap from −1, a quarter per bar (lands on the finale downbeat).
        neg_i = self.anchored(mt("−<i>i</i>", 38, DIM), -1j, DL)
        self.add(neg_i)
        self.till(PH["finale"] - 4 * BAR)
        for q in range(1, 5):
            self.play(th.animate.set_value(PI + q * PI / 2), run_time=BAR, rate_func=linear)
            self.sfx("chime", note=("B5", "D6", "E6", "G6")[q - 1])
            lab = {1: neg_i, 2: self.lab_1, 3: self.lab_i, 4: self.lab_m1}[q]
            self.flash(lab, AMBER)
        self.reveal_parts = VGroup(spoke, tangent, t_lab, sweep_trail, neg_i)

    # ================= FINALE (119.53 – 138.28) =================
    def act_finale(self):
        t0 = PH["finale"]
        self.till(t0)
        for m in self.reveal_parts:
            m.clear_updaters()
        self.play(FadeOut(self.reveal_parts), run_time=0.4)
        src = self.title
        final = mt("<i>e</i><sup><i>iπ</i></sup> + 1 = 0", 120).move_to([0, 0.2, 0])
        f_e, f_i, f_pi, f_plus, f_one, f_eq, f_zero = final
        s_e, s_i, s_pi, s_eq, s_minus, s_one = src
        backdrop = Rectangle(width=16, height=9, fill_color=BG, fill_opacity=0, stroke_width=0)
        self.add(backdrop)
        self.bring_to_front(src)
        self.till(cue("finale", "Move") - 0.05)
        self.sfx("whoosh")
        self.play(backdrop.animate.set_fill(opacity=0.72),
                  ReplacementTransform(s_e, f_e), ReplacementTransform(s_i, f_i), ReplacementTransform(s_pi, f_pi),
                  ReplacementTransform(s_eq, f_eq),
                  ReplacementTransform(s_minus, f_plus, path_arc=PI / 2), ReplacementTransform(s_one, f_one, path_arc=PI / 2),
                  run_time=0.9, rate_func=rate_functions.ease_in_out_cubic)
        self.sfx("pop")
        self.play(FadeIn(f_zero, shift=UP * 0.4), run_time=0.45)
        self.remove(*final)
        self.add(final)
        for (word, glyph, color, note) in ((("finale", "e"), f_e, AMBER, "G5"), (("finale", "i"), f_i, ICE, "A5"),
                                           (("finale", "pi"), f_pi, ROSE, "B5"), (("finale", "one", 2), f_one, INK, "D6"),
                                           (("finale", "zero"), f_zero, INK, "E6")):
            self.till(cue(*word) - 0.05)
            self.sfx("chime", note=note)
            self.flash(glyph, color, life=0.8, grow=1.8)
            glyph.set_color(color)
            self.play(glyph.animate(rate_func=there_and_back).scale(1.22), run_time=0.18)
        under = Line(final.get_corner(DL) + DOWN * 0.3, final.get_corner(DR) + DOWN * 0.3, stroke_color=AMBER, stroke_width=4)
        self.till(cue("finale", "line") - 0.2)
        self.sfx("chime", note="G6")
        self.play(Create(under), run_time=0.6, rate_func=rate_functions.ease_out_cubic)
        # Resolve onto the circle: equation left, the walked circle right.
        self.till(max(PH["finale"] + 4 * BAR, self.now()))
        # (Opacity, not Create: an animated mobject's updaters pause, so it would lag the camera.)
        ring_w, ring_op = ValueTracker(4), ValueTracker(0)
        ring = always_redraw(lambda: with_glow(Circle(radius=self.u(), arc_center=self.P(0)), ICE, ring_w.get_value(), ring_op.get_value()))
        self.add(ring)
        self.sfx("whoosh")
        self.play(backdrop.animate.set_fill(opacity=0.0), VGroup(final, under).animate.scale(0.6).move_to([-4.0, 0.2, 0]),
                  *self.cam(complex(-0.75, 0), 2.5), ring_op.animate.set_value(1), run_time=2.0, rate_func=rate_functions.ease_in_out_cubic)
        # Loop: everything clears back to the opening frame (the camera lands the
        # unit circle exactly on the hook's circle, then a static copy takes over).
        loop_at = END - 3.0
        self.till(loop_at)
        ax, circ, labs, dot = self.hook_layer()
        c_end = complex(-HOOK_O[0], -HOOK_O[1]) / HOOK_R
        keep = (ValueTracker,)
        others = [m for m in self.mobjects if not isinstance(m, keep) and m is not ring and m is not self.dust_layer]
        # Fade first with the camera still (fading mobjects stop following it), then glide home.
        self.play(*[FadeOut(m) for m in others], run_time=0.9)
        self.sfx("whoosh")
        self.play(*self.cam(c_end, HOOK_R), ring_w.animate.set_value(2), ring_op.animate.set_value(0.4),
                  FadeIn(VGroup(ax, labs)), FadeIn(dot, scale=2), run_time=1.9, rate_func=rate_functions.ease_in_out_cubic)
        self.remove(ring)
        self.add(circ)
        self.bring_to_front(dot)
        self.till(END)
