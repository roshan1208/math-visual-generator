"""Branded Manim animation template kit.

Each template is a parameterized motion-graphic primitive (word chains,
neural nets, particle flows, ...) rendered locally with Manim Community
Edition — free, offline, deterministic, so animations work identically in
dry-run and live mode. The script generator picks a template + params per
scene (see the animation menu in script_gen.py); unknown templates or render
failures fall back to static images in visuals.py.

Every template sits on a shared ambient layer (drifting particles + faint
grid) so no frame is ever dead, and keeps continuous secondary motion running
for its whole duration — engagement comes from change, not from one intro
animation followed by stillness.

Frame geometry: 9x16 manim units mapped to the vertical video. Captions are
composited at ~72% of frame height (y ≈ -3.5), so templates keep content
above y = -2.6.
"""
from __future__ import annotations

import contextlib
import random
import shutil
from pathlib import Path

FONT_NAME = "Montserrat"
FONT_FILE = Path("assets/fonts/Montserrat-Bold.ttf")

DEFAULT_PALETTE = {
    "background": "#0A0F28",
    "primary": "#00E5FF",
    "secondary": "#7B2FFF",
    "text": "#FFFFFF",
    "dim": "#5A6B8C",
}

MAX_CONTENT_WIDTH = 7.6
LABEL_Y = -2.2


def available_templates() -> list[str]:
    from reel_generator import procedural

    return sorted({*_BUILDERS, *procedural.TEMPLATES})


def render_animation(
    template: str, params: dict, duration: float, config: dict, out_path: Path,
    ambient_seed: int = 5,
) -> Path:
    """Render one template to out_path (mp4, no audio). Raises on failure.
    ambient_seed varies the background character (stars, grid, sweep) so
    different videos don't share an identical sky."""
    from manim import tempconfig

    from reel_generator import procedural

    if template in procedural.TEMPLATES:
        return procedural.render(template, params, duration, config, out_path, ambient_seed)
    builder = _BUILDERS.get(template)
    if builder is None:
        raise KeyError(f"unknown animation template: {template}")

    palette = {**DEFAULT_PALETTE, **config["visual_style"].get("palette", {})}
    width, height = config["visual_style"]["resolution"]
    duration = max(2.0, float(duration))
    out_path = Path(out_path)
    media_dir = out_path.parent / ".manim_media"

    font_ctx = contextlib.nullcontext()
    if FONT_FILE.exists():
        try:
            from manim import register_font

            font_ctx = register_font(str(FONT_FILE))
        except ImportError:
            pass

    with font_ctx, tempconfig(
        {
            "pixel_width": width,
            "pixel_height": height,
            "frame_width": 9.0,
            "frame_height": 16.0,
            "frame_rate": 30,
            "disable_caching": True,
            "verbosity": "ERROR",
            "progress_bar": "none",
            "media_dir": str(media_dir),
            "output_file": out_path.stem,
        }
    ):
        scene = _build_scene(builder, params or {}, palette, duration, ambient_seed)
        scene.render()
        produced = Path(scene.renderer.file_writer.movie_file_path)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(produced), str(out_path))
    shutil.rmtree(media_dir, ignore_errors=True)
    return out_path


def render_custom_animation(
    code: str, duration: float, config: dict, out_path: Path, ambient_seed: int = 5
) -> Path:
    """Render LLM-written bespoke Manim code (must define `class Custom(Scene)`).
    The class is wrapped so it gets the brand background + ambient layer and is
    padded to the exact scene duration. Raises on any failure — callers fall
    back to the template kit."""
    from manim import Scene, tempconfig

    palette = {**DEFAULT_PALETTE, **config["visual_style"].get("palette", {})}
    width, height = config["visual_style"]["resolution"]
    duration = max(2.0, float(duration))
    out_path = Path(out_path)
    media_dir = out_path.parent / ".manim_media"

    namespace: dict = {}
    exec("from manim import *\nimport numpy as np\nimport random\n", namespace)
    namespace["PALETTE"] = dict(palette)
    exec(code, namespace)
    custom_cls = namespace.get("Custom")
    if not (isinstance(custom_cls, type) and issubclass(custom_cls, Scene)):
        raise ValueError("custom_manim must define `class Custom(Scene)`")

    palette_local = palette
    seed_local = ambient_seed
    target = duration

    class BrandedCustom(custom_cls):  # type: ignore[misc, valid-type]
        def construct(self):
            self.camera.background_color = palette_local["background"]
            _add_ambient(self, palette_local, seed_local)
            super().construct()
            remaining = target - self.renderer.time
            if remaining > 0:
                self.wait(remaining)

    font_ctx = contextlib.nullcontext()
    if FONT_FILE.exists():
        try:
            from manim import register_font

            font_ctx = register_font(str(FONT_FILE))
        except ImportError:
            pass

    with font_ctx, tempconfig(
        {
            "pixel_width": width,
            "pixel_height": height,
            "frame_width": 9.0,
            "frame_height": 16.0,
            "frame_rate": 30,
            "disable_caching": True,
            "verbosity": "ERROR",
            "progress_bar": "none",
            "media_dir": str(media_dir),
            "output_file": out_path.stem,
        }
    ):
        scene = BrandedCustom()
        scene.render()
        produced = Path(scene.renderer.file_writer.movie_file_path)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(produced), str(out_path))
    shutil.rmtree(media_dir, ignore_errors=True)
    return out_path


def _build_scene(builder, params: dict, palette: dict, duration: float,
                 ambient_seed: int = 5):
    from manim import Scene

    # The video seed rides along in params so template internals (node
    # layouts, particle angles, glitch shapes) differ per video too — fixed
    # seeds made the same template render identically across videos.
    params = {**params, "_seed": ambient_seed}

    class TemplateScene(Scene):
        def construct(self):
            self.camera.background_color = palette["background"]
            _add_ambient(self, palette, ambient_seed)
            if params.get("kicker"):
                self.add(_kicker_pill(str(params["kicker"]), palette))
            builder(self, params, palette, duration)

    return TemplateScene()


def _scene_rng(params: dict, salt: int = 0) -> random.Random:
    return random.Random(int(params.get("_seed", 0)) * 7919 + salt)


def _jitter_y(params: dict, base: float) -> float:
    """Per-video vertical offset for hero elements (+/- 0.24 units)."""
    return base + ((int(params.get("_seed", 0)) >> 3) % 5 - 2) * 0.12


def _kicker_pill(text: str, palette: dict):
    """Small editorial label pinned top-center — an extra information layer
    present from frame 0 (no play() time consumed, so scene timing is exact)."""
    from manim import RoundedRectangle, VGroup

    label = _text(text.upper(), palette, scale=0.38, color=palette["primary"])
    pill = RoundedRectangle(
        corner_radius=0.28,
        width=label.width + 0.7,
        height=label.height + 0.42,
        stroke_color=palette["primary"],
        stroke_width=3,
        stroke_opacity=0.8,
        fill_color=palette["background"],
        fill_opacity=0.85,
    )
    return VGroup(pill, label.move_to(pill)).move_to([0, 5.6, 0])


# --- shared helpers -----------------------------------------------------------


def _add_ambient(scene, palette, seed: int = 5) -> None:
    """Living background built from a POOL of layer types. Every video draws
    a different 6-9 layer combination (seeded), so two videos share the brand
    but never the same sky. Always present: near drifting particles (the
    channel signature) + corner HUD brackets. The rest is drawn from:
    color wash, grid, far parallax, stars, radar sweep, light streaks,
    floating rings, bokeh depth blobs, drifting geometry, scan band,
    shooting stars."""
    import numpy as np
    from manim import (Arc, Circle, DashedVMobject, DOWN, Dot, Line, Polygon,
                       Rectangle, RegularPolygon, UP, VGroup)

    rng = random.Random(seed)

    def layer_wash():
        return VGroup(
            Circle(radius=rng.uniform(5.5, 7.5), color=palette["primary"], stroke_width=0,
                   fill_opacity=0.05).move_to(UP * rng.uniform(1.0, 3.0)),
            Circle(radius=rng.uniform(4.0, 6.0), color=palette["secondary"], stroke_width=0,
                   fill_opacity=0.04).move_to(DOWN * rng.uniform(4.5, 6.5)),
        )

    def layer_grid():
        grid = VGroup()
        for x in (-3.0, -1.5, 0.0, 1.5, 3.0):
            grid.add(Line([x, -8, 0], [x, 8, 0], stroke_width=1,
                          stroke_opacity=0.05, stroke_color=palette["dim"]))
        if rng.random() < 0.5:
            for y in (-6, -3, 0, 3, 6):
                grid.add(Line([-4.5, y, 0], [4.5, y, 0], stroke_width=1,
                              stroke_opacity=0.05, stroke_color=palette["dim"]))
        return grid

    def make_drift_layer(count, radius_range, opacity_range, speed_range):
        layer = VGroup()
        for _ in range(count):
            color = palette["primary"] if rng.random() < 0.7 else palette["secondary"]
            dot = Dot(
                [rng.uniform(-4.3, 4.3), rng.uniform(-7.8, 7.8), 0],
                radius=rng.uniform(*radius_range),
                color=color,
                fill_opacity=rng.uniform(*opacity_range),
            )
            dot.drift_speed = rng.uniform(*speed_range)
            layer.add(dot)

        def drift(group, dt):
            for d in group:
                d.shift(UP * d.drift_speed * dt)
                if d.get_center()[1] > 8.2:
                    d.shift(DOWN * 16.4)

        layer.add_updater(drift)
        return layer

    def layer_far_parallax():
        return make_drift_layer(8, (0.1, 0.2), (0.04, 0.09), (0.05, 0.15))

    def layer_bokeh():
        # Very large, very faint discs — camera-depth feel.
        return make_drift_layer(4, (0.5, 1.1), (0.025, 0.05), (0.03, 0.09))

    def layer_stars():
        stars = VGroup()
        for _ in range(rng.randint(8, 16)):
            star = Dot([rng.uniform(-4.2, 4.2), rng.uniform(-7.6, 7.6), 0],
                       radius=0.02, color=palette["text"], fill_opacity=0.3)
            star.phase = rng.uniform(0, 6.283)
            star.speed = rng.uniform(0.6, 1.6)
            stars.add(star)
        stars.clock = 0.0

        def twinkle(group, dt):
            group.clock += dt
            for s in group:
                s.set_opacity(0.12 + 0.3 * (0.5 + 0.5 * np.sin(
                    s.speed * group.clock * 6.283 + s.phase)))

        stars.add_updater(twinkle)
        return stars

    def layer_sweep():
        direction = rng.choice([1, -1])
        sweep = DashedVMobject(
            Arc(radius=rng.uniform(3.9, 4.6), start_angle=rng.uniform(0, 6.28),
                angle=1.1, arc_center=[0, 0.5, 0]),
            num_dashes=14,
        ).set_stroke(palette["dim"], width=2, opacity=0.22)
        sweep.add_updater(
            lambda m, dt: m.rotate(direction * 0.1 * dt, about_point=[0, 0.5, 0])
        )
        return sweep

    def layer_streaks():
        # Faint diagonal light streaks slowly sliding — anamorphic feel.
        streaks = VGroup()
        for _ in range(3):
            x = rng.uniform(-4.5, 4.5)
            streak = Line([x - 2.5, -8.5, 0], [x + 2.5, 8.5, 0], stroke_width=rng.uniform(18, 42),
                          stroke_color=rng.choice([palette["primary"], palette["secondary"]]),
                          stroke_opacity=rng.uniform(0.02, 0.045))
            streak.slide = rng.uniform(-0.12, 0.12)
            streaks.add(streak)

        def slide(group, dt):
            for s in group:
                s.shift(np.array([s.slide * dt, 0, 0]))
                if abs(s.get_center()[0]) > 7:
                    s.move_to([-7 * np.sign(s.get_center()[0]), s.get_center()[1], 0])

        streaks.add_updater(slide)
        return streaks

    def layer_rings():
        rings = VGroup()
        for _ in range(rng.randint(2, 4)):
            ring = Circle(radius=rng.uniform(0.3, 0.9),
                          stroke_color=rng.choice([palette["primary"], palette["dim"]]),
                          stroke_width=2, stroke_opacity=rng.uniform(0.08, 0.18)
                          ).move_to([rng.uniform(-3.8, 3.8), rng.uniform(-7, 7.5), 0])
            ring.spin = rng.uniform(-0.4, 0.4)
            ring.drift_speed = rng.uniform(0.06, 0.2)
            rings.add(ring)

        def float_(group, dt):
            for r in group:
                r.shift(UP * r.drift_speed * dt)
                r.rotate(r.spin * dt)
                if r.get_center()[1] > 8.5:
                    r.shift(DOWN * 17)

        rings.add_updater(float_)
        return rings

    def layer_geometry():
        shapes = VGroup()
        for _ in range(rng.randint(2, 4)):
            poly = RegularPolygon(n=rng.choice([3, 6]), stroke_width=1.5,
                                  stroke_color=palette["dim"],
                                  stroke_opacity=rng.uniform(0.1, 0.2))
            poly.scale(rng.uniform(0.25, 0.6)).move_to(
                [rng.uniform(-3.8, 3.8), rng.uniform(-7, 7.5), 0])
            poly.spin = rng.uniform(-0.5, 0.5)
            poly.drift_speed = rng.uniform(0.08, 0.22)
            shapes.add(poly)

        def tumble(group, dt):
            for p in group:
                p.shift(UP * p.drift_speed * dt)
                p.rotate(p.spin * dt)
                if p.get_center()[1] > 8.5:
                    p.shift(DOWN * 17)

        shapes.add_updater(tumble)
        return shapes

    def layer_scanband():
        band = Rectangle(width=9.4, height=rng.uniform(1.2, 2.2), stroke_width=0,
                         fill_color=palette["primary"], fill_opacity=0.025)
        band.move_to([0, rng.uniform(-6, 6), 0])
        band.speed = rng.choice([-1, 1]) * rng.uniform(0.25, 0.5)

        def scan(m, dt):
            m.shift(UP * m.speed * dt)
            if abs(m.get_center()[1]) > 8.5:
                m.speed = -m.speed

        band.add_updater(scan)
        return band

    def layer_shooting_stars():
        holder = VGroup()
        holder.clock = rng.uniform(0, 2.0)
        holder.interval = rng.uniform(2.2, 4.0)

        def maybe_shoot(group, dt):
            group.clock += dt
            for s in list(group):
                s.shift(np.array([s.vx * dt, s.vy * dt, 0]))
                s.life -= dt
                s.set_opacity(max(0.0, min(0.6, s.life)))
                if s.life <= 0:
                    group.remove(s)
            if group.clock >= group.interval:
                group.clock = 0.0
                star = Dot([rng.uniform(-4, 4), rng.uniform(2, 7.5), 0],
                           radius=0.035, color=palette["text"], fill_opacity=0.6)
                star.vx, star.vy = rng.uniform(1.5, 3.0), rng.uniform(-1.2, -0.4)
                star.life = 1.2
                group.add(star)

        holder.add_updater(maybe_shoot)
        return holder

    # Always-on signature layers.
    scene.add(make_drift_layer(22, (0.02, 0.055), (0.12, 0.3), (0.15, 0.5)))
    hud = VGroup()
    bracket = 0.55
    for sx, sy in ((-1, 1), (1, 1), (-1, -1), (1, -1)):
        corner_x, corner_y = 4.1 * sx, 7.3 * sy
        hud.add(Line([corner_x, corner_y, 0], [corner_x - bracket * sx, corner_y, 0],
                     stroke_width=3, stroke_opacity=0.3, stroke_color=palette["dim"]))
        hud.add(Line([corner_x, corner_y, 0], [corner_x, corner_y - bracket * sy, 0],
                     stroke_width=3, stroke_opacity=0.3, stroke_color=palette["dim"]))
    scene.add(hud)

    # Seeded draw from the optional pool — each video gets its own mix.
    pool = [layer_wash, layer_grid, layer_far_parallax, layer_bokeh, layer_stars,
            layer_sweep, layer_streaks, layer_rings, layer_geometry,
            layer_scanband, layer_shooting_stars]
    for build in rng.sample(pool, rng.randint(4, 7)):
        scene.add(build())


def _text(content: str, palette: dict, scale: float = 1.0, color: str | None = None,
          t2c: dict | None = None):
    from manim import BOLD, Text

    mobj = Text(
        str(content),
        font=FONT_NAME,
        weight=BOLD,
        color=color or palette["text"],
        line_spacing=1.1,
        t2c=t2c or {},
    ).scale(scale)
    if mobj.width > MAX_CONTENT_WIDTH:
        mobj.scale_to_fit_width(MAX_CONTENT_WIDTH)
    return mobj


def _glow_circle(radius: float, color: str, center=None):
    """Fake glow: stacked translucent strokes around a filled core."""
    from manim import Circle, ORIGIN, VGroup

    center = ORIGIN if center is None else center
    # color= (not just fill_color=) so the mobject's base color matches;
    # otherwise a later set_opacity() re-applies manim's default RED.
    core = Circle(radius=radius, color=color, stroke_width=0, fill_opacity=0.9)
    layers = VGroup(
        *[
            Circle(radius=radius * (1 + 0.35 * i), color=color,
                   stroke_width=6, stroke_opacity=0.14 / i, fill_opacity=0)
            for i in range(1, 4)
        ]
    )
    return VGroup(layers, core).move_to(center)


def _snappy():
    """Overshoot easing when available; falls back to smooth."""
    try:
        from manim import rate_functions

        return rate_functions.ease_out_back
    except (ImportError, AttributeError):
        from manim import smooth

        return smooth


def _pulse_fill(scene, target, remaining: float, period: float = 1.2, scale: float = 1.06):
    """Consume remaining seconds with gentle pulses, then an exact-fit wait."""
    from manim import there_and_back

    while remaining >= period:
        scene.play(target.animate.scale(scale), rate_func=there_and_back, run_time=period)
        remaining -= period
    if remaining > 0:
        scene.wait(remaining)


def _burst(scene, point, palette, count: int = 10, run_time: float = 0.5):
    """Radial particle burst — a beat of visual punctuation."""
    from manim import Dot, FadeOut, LaggedStart
    import numpy as np

    rng = random.Random(3)
    sparks = []
    for i in range(count):
        angle = 6.283 * i / count + rng.uniform(-0.2, 0.2)
        spark = Dot(point, radius=0.05, color=palette["primary"], fill_opacity=0.9)
        target = point + np.array([1.3 * np.cos(angle), 1.3 * np.sin(angle), 0])
        sparks.append((spark, target))
    scene.add(*[s for s, _ in sparks])
    scene.play(
        LaggedStart(
            *[FadeOut(spark, target_position=target) for spark, target in sparks],
            lag_ratio=0.02,
        ),
        run_time=run_time,
    )


# --- templates ----------------------------------------------------------------


def _hook_text(scene, params, palette, duration):
    """Reveal is distributed across the WHOLE duration (halo -> line by line
    -> underline -> burst) so long narration never leaves a dead tail."""
    from manim import Create, DOWN, FadeIn, LaggedStart, LEFT, Line, RIGHT, UP, VGroup

    raw = str(params.get("text", "wait for it"))
    last_word = raw.split()[-1] if raw.split() else raw
    lines_raw = [line for line in raw.split("\n") if line.strip()] or [raw]

    lines = VGroup()
    for i, line in enumerate(lines_raw):
        t2c = {last_word: palette["primary"]} if i == len(lines_raw) - 1 else None
        lines.add(_text(line, palette, scale=1.9, t2c=t2c))
    lines.arrange(DOWN, buff=0.35).move_to(UP * 1.0)

    underline = Line(
        lines.get_corner(LEFT + DOWN) + DOWN * 0.5,
        lines.get_corner(RIGHT + DOWN) + DOWN * 0.5,
        stroke_width=10,
    ).set_color_by_gradient(palette["primary"], palette["secondary"])
    halo = _glow_circle(2.6, palette["secondary"]).move_to(UP * 1.0)
    halo.set_opacity(0.12)

    # Time budget spans the whole scene, not a front-loaded intro.
    scene.play(FadeIn(halo, scale=0.4), run_time=duration * 0.1)
    per_line = duration * 0.62 / len(lines)
    for line in lines:
        scene.play(
            LaggedStart(*[FadeIn(chunk, shift=UP * 0.45, scale=1.25) for chunk in line],
                        lag_ratio=0.05, rate_func=_snappy()),
            run_time=per_line * 0.7,
        )
        scene.wait(per_line * 0.3)
    scene.play(Create(underline), run_time=duration * 0.12)
    _burst(scene, underline.get_center(), palette, run_time=0.4)
    _pulse_fill(scene, VGroup(lines, underline), duration * 0.16 - 0.4, period=0.9)


def _word_chain(scene, params, palette, duration):
    from manim import (Arrow, DOWN, FadeIn, Flash, GrowArrow, RIGHT, RoundedRectangle,
                       Transform, UP, VGroup)

    words = [str(w) for w in params.get("words", ["one", "word", "at", "a", "time"])][:5]
    bubbles = VGroup()
    for i, word in enumerate(words):
        label = _text(word, palette, scale=0.62)
        is_last = i == len(words) - 1
        box = RoundedRectangle(
            corner_radius=0.2,
            width=label.width + 0.55,
            height=label.height + 0.5,
            stroke_color=palette["secondary"] if is_last else palette["primary"],
            stroke_width=5,
            fill_color=palette["background"],
            fill_opacity=1.0,
        )
        bubbles.add(VGroup(box, label.move_to(box)))
    bubbles.arrange(RIGHT, buff=0.5)
    if bubbles.width > MAX_CONTENT_WIDTH:
        bubbles.scale_to_fit_width(MAX_CONTENT_WIDTH)
    bubbles.move_to(UP * 0.9)

    arrows = VGroup(
        *[
            Arrow(bubbles[i].get_edge_center(RIGHT), bubbles[i + 1].get_edge_center(RIGHT * -1),
                  buff=0.06, stroke_width=5, color=palette["dim"],
                  max_tip_length_to_length_ratio=0.4)
            for i in range(len(words) - 1)
        ]
    )
    intro = min(3.0, duration * 0.55)
    step = intro / max(1, len(words))
    for i, bubble in enumerate(bubbles):
        scene.play(FadeIn(bubble, shift=DOWN * 0.4, scale=1.2), run_time=step * 0.7,
                   rate_func=_snappy())
        if i < len(arrows):
            scene.play(GrowArrow(arrows[i]), run_time=step * 0.3)
    scene.play(Flash(bubbles[-1], color=palette["secondary"], line_length=0.4), run_time=0.5)
    _burst(scene, bubbles[-1].get_center(), palette, run_time=0.4)

    # The "?" resolving into place: cycle the last bubble's emphasis.
    remaining = duration - intro - 0.9
    while remaining >= 0.8:
        scene.play(
            bubbles[-1].animate.scale(1.12).set_stroke(palette["primary"]),
            rate_func=_there_and_back(),
            run_time=0.8,
        )
        remaining -= 0.8
    if remaining > 0:
        scene.wait(remaining)


def _there_and_back():
    from manim import there_and_back

    return there_and_back


def _neural_net(scene, params, palette, duration):
    from manim import Create, Dot, FadeIn, FadeOut, LaggedStart, Line, VGroup, linear

    layers = [int(n) for n in params.get("layers", [3, 4, 4, 2])][:5]
    columns = VGroup()
    xs = [-3.0 + 6.0 * i / max(1, len(layers) - 1) for i in range(len(layers))]
    for x, count in zip(xs, layers):
        col = VGroup(
            *[
                Dot([x, (2.6 - 5.2 * j / max(1, count - 1)) if count > 1 else 0, 0],
                    radius=0.16, color=palette["primary"])
                for j in range(count)
            ]
        )
        columns.add(col)

    edge_pairs = []
    edges = VGroup()
    for a, b in zip(columns, columns[1:]):
        for dot_a in a:
            for dot_b in b:
                line = Line(dot_a.get_center(), dot_b.get_center(),
                            stroke_width=1.8, stroke_opacity=0.5)
                edges.add(line)
                edge_pairs.append((dot_a.get_center(), dot_b.get_center()))
    edges.set_color_by_gradient(palette["primary"], palette["secondary"])

    labels = VGroup(
        _text("INPUT", palette, scale=0.34, color=palette["dim"]).move_to(
            [columns[0].get_center()[0], columns[0].get_bottom()[1] - 0.6, 0]),
        _text("OUTPUT", palette, scale=0.34, color=palette["dim"]).move_to(
            [columns[-1].get_center()[0], columns[-1].get_bottom()[1] - 0.6, 0]),
    )

    intro = min(2.4, duration * 0.45)
    scene.play(LaggedStart(*[FadeIn(c, scale=0.5) for c in columns], lag_ratio=0.15),
               run_time=intro * 0.45)
    scene.play(Create(edges, lag_ratio=0.02), FadeIn(labels), run_time=intro * 0.55)

    # Signals travel along edges continuously — motion with purpose.
    rng = _scene_rng(params, 13)
    remaining = duration - intro
    while remaining >= 0.55:
        chosen = rng.sample(edge_pairs, k=min(6, len(edge_pairs)))
        signals = [
            Dot(start, radius=0.09, color=palette["secondary"], fill_opacity=0.95)
            for start, _ in chosen
        ]
        scene.add(*signals)
        scene.play(
            *[sig.animate.move_to(end) for sig, (_, end) in zip(signals, chosen)],
            rate_func=linear,
            run_time=0.45,
        )
        scene.play(*[FadeOut(sig, scale=2.5) for sig in signals], run_time=0.1)
        remaining -= 0.55
    if remaining > 0:
        scene.wait(remaining)


def _particle_flow(scene, params, palette, duration):
    from manim import Circle, Dot, FadeIn, LaggedStart, UP, VGroup, linear
    import numpy as np

    rng = _scene_rng(params, 11)
    center = UP * _jitter_y(params, 1.2)
    core = _glow_circle(0.6, palette["primary"], center=center)
    ring = Circle(radius=1.15, stroke_color=palette["secondary"], stroke_width=3,
                  stroke_opacity=0.7).move_to(center)

    # A share of the "particles" are tiny words — this core is reading text,
    # not absorbing abstract dust.
    tiny_words = ["the", "cat", "is", "of", "to", "AI", "you", "word", "and", "data"]

    def make_particles(count):
        group = VGroup()
        for k in range(count):
            angle = rng.uniform(0, 6.283)
            radius = rng.uniform(3.4, 5.8)
            pos = np.array([radius * np.cos(angle), 1.2 + radius * np.sin(angle), 0])
            if k % 3 == 0:
                word = _text(rng.choice(tiny_words), palette, scale=0.3,
                             color=palette["primary"]).move_to(pos)
                word.set_opacity(0.75)
                group.add(word)
            else:
                group.add(Dot(pos, radius=rng.uniform(0.04, 0.07), color=palette["primary"],
                              fill_opacity=0.85))
        return group

    label = _text(params.get("label", ""), palette, scale=0.62, color=palette["dim"])
    label.move_to([0, LABEL_Y, 0])

    intro = min(2.8, duration * 0.55)
    scene.play(FadeIn(core, scale=0.4), FadeIn(ring), run_time=intro * 0.25)
    first_wave = make_particles(40)
    anims = [
        LaggedStart(*[p.animate.move_to(center).set_opacity(0) for p in first_wave],
                    lag_ratio=0.012),
        core.animate.scale(1.15),
    ]
    if label.width > 0:
        anims.append(FadeIn(label, shift=UP * 0.2))
    scene.add(first_wave)
    scene.play(*anims, run_time=intro * 0.75)

    # Keep matter streaming in while the ring slowly spins — never static.
    remaining = duration - intro
    while remaining >= 1.0:
        wave = make_particles(16)
        scene.add(wave)
        scene.play(
            LaggedStart(*[p.animate.move_to(center).set_opacity(0) for p in wave],
                        lag_ratio=0.03),
            ring.animate.rotate(1.6),
            core.animate.scale(1.04),
            rate_func=linear,
            run_time=1.0,
        )
        core.scale(1 / 1.04)
        remaining -= 1.0
    if remaining > 0:
        scene.wait(remaining)


def _chat_typing(scene, params, palette, duration):
    from manim import (AddTextLetterByLetter, Create, Dot, FadeIn, FadeOut, LEFT,
                       Line, RoundedRectangle, UP, VGroup, there_and_back)

    text = _text(params.get("text", "How does this work?"), palette, scale=0.62)
    box = RoundedRectangle(
        corner_radius=0.3,
        width=min(text.width + 0.9, 7.4),
        height=text.height + 0.85,
        stroke_color=palette["primary"],
        stroke_width=5,
        fill_color=palette["background"],
        fill_opacity=1.0,
    ).move_to(UP * _jitter_y(params, 0.9))
    text.move_to(box).align_to(box.get_center() + LEFT * (box.width / 2 - 0.45), LEFT)

    # A recognizable phone silhouette around the bubble sells "your phone",
    # not "an abstract rectangle".
    phone = RoundedRectangle(
        corner_radius=0.55,
        width=min(box.width + 1.0, 8.4),
        height=box.height + 4.6,
        stroke_color=palette["dim"],
        stroke_width=5,
        fill_color=palette["background"],
        fill_opacity=0.55,
    ).move_to(UP * 0.9)
    speaker = Line(LEFT * 0.5, LEFT * -0.5, stroke_color=palette["dim"],
                   stroke_width=6).move_to(phone.get_top() + UP * -0.45)
    home_bar = Line(LEFT * 0.8, LEFT * -0.8, stroke_color=palette["dim"],
                    stroke_width=6).move_to(phone.get_bottom() + UP * 0.4)

    # Typing indicator first — the universally understood "something's coming".
    dots = VGroup(*[Dot(radius=0.09, color=palette["dim"]) for _ in range(3)])
    dots.arrange(LEFT * -1, buff=0.25).move_to(box)

    intro = min(3.4, duration * 0.65)
    scene.play(Create(phone), FadeIn(speaker), FadeIn(home_bar), run_time=intro * 0.14)
    scene.play(Create(box), run_time=intro * 0.06)
    scene.play(FadeIn(dots), run_time=intro * 0.1)
    for _ in range(2):
        scene.play(
            *[d.animate.shift(UP * 0.15) for d in dots],
            rate_func=there_and_back,
            run_time=intro * 0.08,
        )
    scene.play(FadeOut(dots), run_time=intro * 0.06)
    scene.play(AddTextLetterByLetter(text), run_time=intro * 0.48)

    cursor = RoundedRectangle(corner_radius=0.02, width=0.09, height=text.height * 0.9,
                              fill_color=palette["primary"], fill_opacity=1.0,
                              stroke_width=0)
    cursor.next_to(text, buff=0.12)
    remaining = duration - intro
    while remaining >= 0.8:
        scene.play(FadeIn(cursor), run_time=0.4)
        scene.play(FadeOut(cursor), run_time=0.4)
        remaining -= 0.8
    if remaining > 0:
        scene.wait(remaining)


def _split_compare(scene, params, palette, duration):
    from manim import (Create, DashedLine, DOWN, FadeIn, FunctionGraph, UP,
                       ValueTracker, VMobject, always_redraw, linear)
    import numpy as np

    from manim import RoundedRectangle, VGroup

    divider = DashedLine(UP * 3.4, DOWN * 1.6, stroke_color=palette["dim"], stroke_width=3)
    # Card panels ground each side — UI depth instead of floating lines.
    cards = VGroup(*[
        RoundedRectangle(corner_radius=0.35, width=3.9, height=5.2,
                         stroke_color=palette["dim"], stroke_width=2,
                         stroke_opacity=0.5, fill_color=palette["dim"],
                         fill_opacity=0.1).move_to([x, 0.9, 0])
        for x in (-2.2, 2.2)
    ])
    left_label = _text(params.get("left_label", "smooth"), palette, scale=0.6,
                       color=palette["primary"]).move_to([-2.2, 2.8, 0])
    right_label = _text(params.get("right_label", "glitchy"), palette, scale=0.6,
                        color=palette["secondary"]).move_to([2.2, 2.8, 0])

    phase = ValueTracker(0.0)
    wave = always_redraw(
        lambda: FunctionGraph(
            lambda x: 0.6 * np.sin(2.4 * x + phase.get_value()),
            x_range=[-1.7, 1.7],
            stroke_width=7,
        )
        .set_color_by_gradient(palette["primary"], "#7FE8FF")
        .move_to([-2.2, 0.6, 0])
    )

    rng = _scene_rng(params, 23)

    def make_glitch():
        points = [[-1.7 + 3.4 * i / 14, 0.6 + rng.uniform(-0.7, 0.7), 0] for i in range(15)]
        mobj = VMobject(stroke_color=palette["secondary"], stroke_width=7)
        mobj.set_points_as_corners(points)
        return mobj.move_to([2.2, 0.6, 0])

    glitch = make_glitch()

    intro = min(2.2, duration * 0.45)
    scene.play(FadeIn(cards), Create(divider), FadeIn(left_label), FadeIn(right_label),
               run_time=intro * 0.45)
    scene.add(wave)
    scene.play(Create(glitch), run_time=intro * 0.55)

    # Left flows forever; right keeps re-glitching — living contrast.
    remaining = duration - intro
    while remaining >= 0.5:
        new_glitch = make_glitch()
        scene.remove(glitch)
        glitch = new_glitch
        scene.add(glitch)
        scene.play(phase.animate.increment_value(2.2), rate_func=linear, run_time=0.5)
        remaining -= 0.5
    if remaining > 0:
        scene.wait(remaining)


def _counter_scale(scene, params, palette, duration):
    # Plain Text + ValueTracker rather than DecimalNumber, which needs LaTeX.
    from manim import Broadcast, Circle, FadeIn, UP, ValueTracker, always_redraw

    end_value = int(float(params.get("end_value", 1000)))
    tracker = ValueTracker(0)
    hero_y = _jitter_y(params, 1.2)
    number = always_redraw(
        lambda: _text(f"{int(tracker.get_value()):,}", palette, scale=2.1,
                      color=palette["primary"])
        .set_color_by_gradient(palette["primary"], palette["secondary"])
        .move_to(UP * hero_y)
    )
    label = _text(params.get("label", ""), palette, scale=0.62, color=palette["dim"])
    label.move_to([0, LABEL_Y, 0])

    intro = min(3.0, duration * 0.6)
    scene.add(number)
    if label.width > 0:
        scene.play(FadeIn(label, shift=UP * 0.2), run_time=intro * 0.25)
    else:
        scene.wait(intro * 0.25)
    scene.play(tracker.animate.set_value(end_value), run_time=intro * 0.75)
    number.clear_updaters()
    _burst(scene, number.get_center(), palette, count=12, run_time=0.4)

    ring = Circle(radius=1.7, stroke_color=palette["primary"], stroke_width=4).move_to(UP * 1.2)
    remaining = duration - intro - 0.4
    while remaining >= 1.2:
        scene.play(Broadcast(ring, focal_point=ring.get_center()), run_time=1.2)
        remaining -= 1.2
    if remaining > 0:
        scene.wait(remaining)


def _orb_field(scene, params, palette, duration):
    from manim import FadeIn, LaggedStart, UP, VGroup, there_and_back

    field = VGroup()
    for row in range(7):
        for col in range(5):
            pos = [-3.2 + 1.6 * col, 4.0 - 1.3 * row, 0]
            field.add(_glow_circle(0.09, palette["dim"], center=pos))
    field.set_opacity(0.3)

    orb = _glow_circle(0.42, palette["primary"], center=UP * _jitter_y(params, 0.9)).scale(1.8)
    label = _text(params.get("label", ""), palette, scale=0.62, color=palette["dim"])
    label.move_to([0, LABEL_Y, 0])

    intro = min(2.6, duration * 0.5)
    scene.play(FadeIn(orb, scale=0.4), run_time=intro * 0.4)
    anims = [orb.animate.scale(0.55), FadeIn(field, lag_ratio=0.01)]
    if label.width > 0:
        anims.append(FadeIn(label, shift=UP * 0.2))
    scene.play(*anims, run_time=intro * 0.6)

    # Highlight ripples sweep the field — the crowd "reacts" to the star orb.
    center = orb.get_center()
    ordered = sorted(
        field,
        key=lambda m: sum((a - b) ** 2 for a, b in zip(m.get_center(), center)),
    )
    remaining = duration - intro
    while remaining >= 1.1:
        scene.play(
            LaggedStart(
                *[m.animate.set_opacity(0.85).scale(1.4) for m in ordered],
                lag_ratio=0.015,
                rate_func=there_and_back,
            ),
            orb.animate.scale(1.08),
            run_time=1.1,
        )
        field.set_opacity(0.3)
        orb.scale(1 / 1.08)
        remaining -= 1.1
    if remaining > 0:
        scene.wait(remaining)


def _web_connect(scene, params, palette, duration):
    from manim import Create, FadeIn, LaggedStart, Line, ShowPassingFlash, UP, VGroup

    rng = _scene_rng(params, 7)
    positions = [[rng.uniform(-3.4, 3.4), rng.uniform(-1.4, 4.0), 0] for _ in range(14)]
    nodes = VGroup(*[_glow_circle(0.12, palette["primary"], center=p) for p in positions])

    edges = VGroup()
    for i, pos in enumerate(positions):
        distances = sorted(
            range(len(positions)),
            key=lambda j: sum((a - b) ** 2 for a, b in zip(pos, positions[j])),
        )
        for j in distances[1:3]:
            if i < j:
                edges.add(Line(pos, positions[j], stroke_color=palette["dim"],
                               stroke_width=2.2, stroke_opacity=0.7))

    label = _text(params.get("label", ""), palette, scale=0.62, color=palette["dim"])
    label.move_to([0, LABEL_Y, 0])

    intro = min(2.8, duration * 0.5)
    scene.play(LaggedStart(*[FadeIn(n, scale=0.4) for n in nodes], lag_ratio=0.05),
               run_time=intro * 0.45)
    anims = [Create(edges, lag_ratio=0.04)]
    if label.width > 0:
        anims.append(FadeIn(label, shift=UP * 0.2))
    scene.play(*anims, run_time=intro * 0.55)

    # Several thoughts racing through the web at once.
    remaining = duration - intro
    i = 0
    while remaining >= 0.5 and len(edges) > 0:
        flashes = [
            ShowPassingFlash(
                edges[(i * 5 + k * 3) % len(edges)].copy().set_stroke(
                    palette["primary"] if k % 2 == 0 else palette["secondary"],
                    width=6, opacity=1.0),
                time_width=0.7,
            )
            for k in range(3)
        ]
        scene.play(*flashes, run_time=0.5)
        remaining -= 0.5
        i += 1
    if remaining > 0:
        scene.wait(remaining)


def _icon_orbit(scene, params, palette, duration):
    from manim import Circle, Dot, FadeIn, Rotate, UP, VGroup, linear, there_and_back

    center = UP * _jitter_y(params, 0.9)
    core_ring = Circle(radius=1.0, stroke_color=palette["primary"], stroke_width=6).move_to(center)
    core_text = _text(params.get("center_text", "you"), palette, scale=0.7)
    core_text.scale_to_fit_width(min(core_text.width, 1.6)).move_to(center)

    orbits = VGroup()
    satellites = VGroup()
    for radius, color, start in ((1.8, palette["secondary"], 0.0), (2.5, palette["primary"], 2.1),
                                 (3.2, palette["dim"], 4.2)):
        ring = Circle(radius=radius, stroke_color=palette["dim"], stroke_width=1.5,
                      stroke_opacity=0.4).move_to(center)
        orbits.add(ring)
        satellites.add(Dot(ring.point_from_proportion(start / 6.283), radius=0.15, color=color))

    intro = min(2.0, duration * 0.4)
    scene.play(FadeIn(core_ring, scale=0.5), FadeIn(core_text), run_time=intro * 0.5,
               rate_func=_snappy())
    scene.play(FadeIn(orbits), FadeIn(satellites), run_time=intro * 0.5)

    remaining = max(0.5, duration - intro)
    scene.play(
        *[Rotate(sat, angle=6.283 * (0.6 + 0.25 * i) * remaining / 4, about_point=center)
          for i, sat in enumerate(satellites)],
        core_ring.animate(rate_func=there_and_back).scale(1.1),
        rate_func=linear,
        run_time=remaining,
    )


def _probability_bars(scene, params, palette, duration):
    from manim import (Create, FadeIn, Flash, GrowFromEdge, LaggedStart, LEFT,
                       RoundedRectangle, RIGHT, UP, VGroup)

    words = [str(w) for w in params.get("words", ["cat", "dog", "car"])][:4]
    weights = [float(w) for w in params.get("weights", [0.7, 0.2, 0.1])][: len(words)]
    while len(weights) < len(words):
        weights.append(0.1)
    winner = weights.index(max(weights))

    rows = VGroup()
    fills = VGroup()
    for i, (word, weight) in enumerate(zip(words, weights)):
        label = _text(word, palette, scale=0.55)
        # Full-length dim track behind each fill — reads as a real meter.
        track = RoundedRectangle(corner_radius=0.12, width=4.6, height=0.55,
                                 stroke_color=palette["dim"], stroke_width=2,
                                 stroke_opacity=0.5, fill_color=palette["dim"],
                                 fill_opacity=0.12)
        color = palette["primary"] if i == winner else palette["dim"]
        fill = RoundedRectangle(corner_radius=0.12, width=max(0.3, 4.6 * weight),
                                height=0.55, color=color, fill_opacity=0.9,
                                stroke_width=0)
        if i == winner:
            fill.set_color_by_gradient(palette["primary"], palette["secondary"])
        pct = _text(f"{int(weight * 100)}%", palette, scale=0.42,
                    color=palette["primary"] if i == winner else palette["dim"])
        row = VGroup(label, track, pct).arrange(RIGHT, buff=0.35, aligned_edge=UP)
        track.align_to(label, UP)
        pct.align_to(label, UP)
        fill.move_to(track).align_to(track, LEFT)
        fills.add(fill)
        row.add(fill)
        rows.add(row)
    rows.arrange(UP * -1, buff=0.6, aligned_edge=LEFT).move_to(UP * 1.0)

    intro = min(3.0, duration * 0.6)
    scene.play(
        LaggedStart(*[FadeIn(VGroup(row[0], row[1])) for row in rows], lag_ratio=0.15),
        run_time=intro * 0.3,
    )
    scene.play(
        LaggedStart(*[GrowFromEdge(fill, LEFT) for fill in fills], lag_ratio=0.2),
        LaggedStart(*[FadeIn(row[2]) for row in rows], lag_ratio=0.2),
        run_time=intro * 0.7,
        rate_func=_snappy(),
    )
    scene.play(Flash(rows[winner][2], color=palette["primary"], line_length=0.3),
               run_time=0.4)
    _burst(scene, rows[winner].get_center(), palette, run_time=0.4)
    _pulse_fill(scene, rows[winner], duration - intro - 0.8, period=0.9, scale=1.08)


def _cta_follow(scene, params, palette, duration):
    from manim import (Broadcast, Circle, Dot, FadeIn, FadeOut, RoundedRectangle, UP,
                       VGroup)

    button_label = _text("FOLLOW", palette, scale=0.85, color=palette["background"])
    button = RoundedRectangle(
        corner_radius=0.5,
        width=button_label.width + 1.3,
        height=button_label.height + 0.85,
        fill_color=palette["primary"],
        fill_opacity=1.0,
        stroke_width=0,
    ).move_to(UP * 1.0)
    button_label.move_to(button)
    group = VGroup(button, button_label)

    tagline = _text(params.get("text", "one idea a day"), palette, scale=0.62,
                    color=palette["dim"])
    tagline.move_to([0, LABEL_Y, 0])

    intro = min(1.8, duration * 0.4)
    scene.play(FadeIn(group, scale=0.5), run_time=intro * 0.6, rate_func=_snappy())
    scene.play(FadeIn(tagline, shift=UP * 0.2), run_time=intro * 0.4)

    # A cursor flies in and actually clicks the button.
    cursor = Dot([3.5, -1.5, 0], radius=0.14, color=palette["text"], fill_opacity=0.95)
    ring = Circle(radius=1.3, stroke_color=palette["primary"], stroke_width=4).move_to(button)
    remaining = duration - intro
    if remaining >= 1.6:
        scene.add(cursor)
        scene.play(cursor.animate.move_to(button.get_center() + UP * -0.2), run_time=0.6)
        scene.play(group.animate.scale(0.92), run_time=0.12)
        scene.play(group.animate.scale(1.16), Broadcast(ring, focal_point=button.get_center()),
                   FadeOut(cursor), run_time=0.7)
        group.scale(1 / (0.92 * 1.16))
        remaining -= 1.42
    while remaining >= 1.2:
        scene.play(Broadcast(ring, focal_point=button.get_center()), run_time=1.2)
        remaining -= 1.2
    if remaining > 0:
        scene.wait(remaining)


_BUILDERS = {
    "hook_text": _hook_text,
    "word_chain": _word_chain,
    "neural_net": _neural_net,
    "particle_flow": _particle_flow,
    "chat_typing": _chat_typing,
    "split_compare": _split_compare,
    "counter_scale": _counter_scale,
    "orb_field": _orb_field,
    "web_connect": _web_connect,
    "icon_orbit": _icon_orbit,
    "probability_bars": _probability_bars,
    "cta_follow": _cta_follow,
}
