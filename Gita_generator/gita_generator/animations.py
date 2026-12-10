"""Poetry animation kit — classical Indian warmth, typography as the hero.

Same engine as the tech pipeline (local Manim, seeded per-video variety,
bespoke-code support) but a different visual language: deep plum-charcoal
nights, gold and terracotta glow, falling petals, fireflies, diyas, ink
strokes, moonlight — and Devanagari verse text (Rozha One) as the star.

Frame: 9x16 units, portrait. Captions live at ~72% height, so templates keep
content above y = -2.6.
"""
from __future__ import annotations

import contextlib
import random
import shutil
from pathlib import Path

FONT_NAME = "Libre Baskerville"  # classic book serif — the verse voice
FONT_NAME_BODY = "Libre Baskerville"  # italic variant used for meanings
FONTS_DIR = Path("assets/fonts")

DEFAULT_PALETTE = {
    "background": "#160B10",
    "primary": "#F4B942",    # warm gold
    "secondary": "#E2725B",  # terracotta rose
    "text": "#FFF6E8",       # warm ivory
    "dim": "#8A6F5C",
}

MAX_CONTENT_WIDTH = 7.6
LABEL_Y = -2.2


def available_templates() -> list[str]:
    return sorted(_BUILDERS)


def _font_context():
    """Register every bundled font (Rozha One + Mukta) for manim's Pango."""
    stack = contextlib.ExitStack()
    try:
        from manim import register_font

        for ttf in sorted(FONTS_DIR.glob("*.ttf")):
            stack.enter_context(register_font(str(ttf)))
    except ImportError:
        pass
    return stack


def render_animation(
    template: str, params: dict, duration: float, config: dict, out_path: Path,
    ambient_seed: int = 5,
) -> Path:
    """Render one template to out_path (mp4, no audio). Raises on failure."""
    from manim import tempconfig

    builder = _BUILDERS.get(template)
    if builder is None:
        raise KeyError(f"unknown animation template: {template}")

    palette = {**DEFAULT_PALETTE, **config["visual_style"].get("palette", {})}
    width, height = config["visual_style"]["resolution"]
    duration = max(2.0, float(duration))
    out_path = Path(out_path)
    media_dir = out_path.parent / ".manim_media"

    with _font_context(), tempconfig(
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
    """Render LLM-written bespoke Manim code (`class Custom(Scene)`), wrapped
    with the poetry background/ambient and padded to exact duration."""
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

    palette_local, seed_local, target = palette, ambient_seed, duration

    class BrandedCustom(custom_cls):  # type: ignore[misc, valid-type]
        def construct(self):
            self.camera.background_color = palette_local["background"]
            _add_ambient(self, palette_local, seed_local)
            super().construct()
            remaining = target - self.renderer.time
            if remaining > 0:
                self.wait(remaining)

    with _font_context(), tempconfig(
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
    return base + ((int(params.get("_seed", 0)) >> 3) % 5 - 2) * 0.12


def _kicker_pill(text: str, palette: dict):
    from manim import RoundedRectangle, VGroup

    label = _text(text, palette, scale=0.4, color=palette["primary"],
                  font=FONT_NAME_BODY)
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


# --- ambient ------------------------------------------------------------------


def _add_ambient(scene, palette, seed: int = 5) -> None:
    """Warm, living night behind every scene, drawn from a pool so each video
    has its own atmosphere. Always on: fireflies + a thin gold frame. Pool:
    color wash, falling petals, rising embers, bokeh, stars, rotating mandala
    arc, diya corner glow."""
    import numpy as np
    from manim import (Arc, Circle, DashedVMobject, DOWN, Dot, Ellipse, Line,
                       Rectangle, UP, VGroup)

    rng = random.Random(seed)

    # -- always: fireflies (deterministic Lissajous wander + twinkle)
    flies = VGroup()
    for _ in range(10):
        fly = Dot([rng.uniform(-4.0, 4.0), rng.uniform(-7.5, 7.5), 0],
                  radius=rng.uniform(0.025, 0.05), color=palette["primary"],
                  fill_opacity=0.5)
        fly.base = fly.get_center().copy()
        fly.w1, fly.w2 = rng.uniform(0.2, 0.6), rng.uniform(0.15, 0.5)
        fly.p1, fly.p2 = rng.uniform(0, 6.28), rng.uniform(0, 6.28)
        fly.amp = rng.uniform(0.3, 0.9)
        flies.add(fly)
    flies.clock = 0.0

    def wander(group, dt):
        group.clock += dt
        t = group.clock
        for f in group:
            f.move_to(f.base + np.array([
                f.amp * np.sin(f.w1 * t + f.p1),
                f.amp * 0.7 * np.sin(f.w2 * t + f.p2), 0]))
            f.set_opacity(0.25 + 0.35 * (0.5 + 0.5 * np.sin(1.3 * t + f.p1 * 2)))

    flies.add_updater(wander)
    scene.add(flies)

    # -- always: thin gold inner frame
    frame = Rectangle(width=8.6, height=15.2, stroke_color=palette["primary"],
                      stroke_width=1.5, stroke_opacity=0.14)
    scene.add(frame)

    def layer_wash():
        return VGroup(
            Circle(radius=rng.uniform(5.5, 7.5), color=palette["primary"],
                   stroke_width=0, fill_opacity=0.045).move_to(UP * rng.uniform(1.5, 3.5)),
            Circle(radius=rng.uniform(4.0, 6.0), color=palette["secondary"],
                   stroke_width=0, fill_opacity=0.04).move_to(DOWN * rng.uniform(4.5, 6.5)),
        )

    def layer_petals():
        petals = VGroup()
        for _ in range(9):
            petal = Ellipse(width=rng.uniform(0.14, 0.24), height=rng.uniform(0.06, 0.1),
                            color=rng.choice([palette["secondary"], palette["primary"]]),
                            fill_opacity=rng.uniform(0.3, 0.55), stroke_width=0)
            petal.rotate(rng.uniform(0, 3.14))
            petal.move_to([rng.uniform(-4.3, 4.3), rng.uniform(-7.8, 8.2), 0])
            petal.fall = rng.uniform(0.25, 0.6)
            petal.sway_w = rng.uniform(0.5, 1.2)
            petal.sway_p = rng.uniform(0, 6.28)
            petal.spin = rng.uniform(-0.8, 0.8)
            petals.add(petal)
        petals.clock = 0.0

        def fall(group, dt):
            group.clock += dt
            for p in group:
                p.shift(DOWN * p.fall * dt +
                        np.array([0.35 * np.sin(p.sway_w * group.clock + p.sway_p) * dt, 0, 0]))
                p.rotate(p.spin * dt)
                if p.get_center()[1] < -8.4:
                    p.shift(UP * 16.8)

        petals.add_updater(fall)
        return petals

    def layer_embers():
        embers = VGroup()
        for _ in range(12):
            ember = Dot([rng.uniform(-4.3, 4.3), rng.uniform(-8, 8), 0],
                        radius=rng.uniform(0.015, 0.035), color=palette["primary"],
                        fill_opacity=rng.uniform(0.15, 0.4))
            ember.rise = rng.uniform(0.1, 0.35)
            embers.add(ember)

        def rise(group, dt):
            for e in group:
                e.shift(UP * e.rise * dt)
                if e.get_center()[1] > 8.3:
                    e.shift(DOWN * 16.6)

        embers.add_updater(rise)
        return embers

    def layer_bokeh():
        blobs = VGroup()
        for _ in range(4):
            blob = Dot([rng.uniform(-4, 4), rng.uniform(-7.5, 7.5), 0],
                       radius=rng.uniform(0.5, 1.1),
                       color=rng.choice([palette["primary"], palette["secondary"]]),
                       fill_opacity=rng.uniform(0.025, 0.05))
            blob.rise = rng.uniform(0.03, 0.08)
            blobs.add(blob)

        def rise(group, dt):
            for b in group:
                b.shift(UP * b.rise * dt)
                if b.get_center()[1] > 8.5:
                    b.shift(DOWN * 17)

        blobs.add_updater(rise)
        return blobs

    def layer_stars():
        stars = VGroup()
        for _ in range(rng.randint(8, 14)):
            star = Dot([rng.uniform(-4.2, 4.2), rng.uniform(0, 7.6), 0],
                       radius=0.018, color=palette["text"], fill_opacity=0.3)
            star.phase = rng.uniform(0, 6.283)
            star.speed = rng.uniform(0.5, 1.4)
            stars.add(star)
        stars.clock = 0.0

        def twinkle(group, dt):
            group.clock += dt
            for s in group:
                s.set_opacity(0.1 + 0.3 * (0.5 + 0.5 * np.sin(
                    s.speed * group.clock * 6.283 + s.phase)))

        stars.add_updater(twinkle)
        return stars

    def layer_mandala():
        direction = rng.choice([1, -1])
        arcs = VGroup()
        for radius in (3.9, 4.15):
            arcs.add(DashedVMobject(
                Arc(radius=radius, start_angle=rng.uniform(0, 6.28),
                    angle=6.283, arc_center=[0, 0.5, 0]),
                num_dashes=rng.choice([24, 36]),
            ).set_stroke(palette["primary"], width=1.5, opacity=0.1))
        arcs.add_updater(
            lambda m, dt: m.rotate(direction * 0.06 * dt, about_point=[0, 0.5, 0]))
        return arcs

    def layer_diya_glow():
        glows = VGroup()
        for x in (-3.6, 3.6):
            glow = Circle(radius=1.6, color=palette["primary"], stroke_width=0,
                          fill_opacity=0.05).move_to([x, -7.2, 0])
            glow.phase = rng.uniform(0, 6.28)
            glows.add(glow)
        glows.clock = 0.0

        def flicker(group, dt):
            group.clock += dt
            for g in group:
                g.set_opacity(0.035 + 0.02 * np.sin(2.1 * group.clock + g.phase))

        glows.add_updater(flicker)
        return glows

    pool = [layer_wash, layer_petals, layer_embers, layer_bokeh, layer_stars,
            layer_mandala, layer_diya_glow]
    for build in rng.sample(pool, rng.randint(4, 6)):
        scene.add(build())


# --- shared helpers -----------------------------------------------------------


def _text(content: str, palette: dict, scale: float = 1.0, color: str | None = None,
          t2c: dict | None = None, font: str | None = None):
    from manim import BOLD, Text

    mobj = Text(
        str(content),
        font=font or FONT_NAME,
        weight=BOLD,
        color=color or palette["text"],
        line_spacing=1.15,
        t2c=t2c or {},
    ).scale(scale)
    if mobj.width > MAX_CONTENT_WIDTH:
        mobj.scale_to_fit_width(MAX_CONTENT_WIDTH)
    return mobj


def _glow_circle(radius: float, color: str, center=None):
    from manim import Circle, ORIGIN, VGroup

    center = ORIGIN if center is None else center
    core = Circle(radius=radius, color=color, stroke_width=0, fill_opacity=0.9)
    layers = VGroup(
        *[
            Circle(radius=radius * (1 + 0.35 * i), color=color,
                   stroke_width=6, stroke_opacity=0.14 / i, fill_opacity=0)
            for i in range(1, 4)
        ]
    )
    return VGroup(layers, core).move_to(center)


def _pulse_fill(scene, target, remaining: float, period: float = 1.4, scale: float = 1.04):
    from manim import there_and_back

    while remaining >= period:
        scene.play(target.animate.scale(scale), rate_func=there_and_back, run_time=period)
        remaining -= period
    if remaining > 0:
        scene.wait(remaining)


def _petal_burst(scene, point, palette, count: int = 8, run_time: float = 0.6):
    """Petals scatter softly from a point — poetry's version of a spark burst."""
    from manim import Ellipse, FadeOut, LaggedStart
    import numpy as np

    rng = random.Random(3)
    petals = []
    for i in range(count):
        angle = 6.283 * i / count + rng.uniform(-0.3, 0.3)
        petal = Ellipse(width=0.18, height=0.08, color=palette["secondary"],
                        fill_opacity=0.7, stroke_width=0).move_to(point)
        petal.rotate(angle)
        target = point + np.array([1.1 * np.cos(angle), 1.1 * np.sin(angle) - 0.3, 0])
        petals.append((petal, target))
    scene.add(*[p for p, _ in petals])
    scene.play(
        LaggedStart(*[FadeOut(p, target_position=t) for p, t in petals], lag_ratio=0.04),
        run_time=run_time,
    )


def _gold_divider(palette, width: float = 2.6, y: float = 0.0):
    """Thin gold line with a small diamond at the center — classic separator."""
    from manim import Line, RegularPolygon, VGroup

    line_l = Line([-width / 2, y, 0], [-0.25, y, 0], stroke_color=palette["primary"],
                  stroke_width=2, stroke_opacity=0.7)
    line_r = Line([0.25, y, 0], [width / 2, y, 0], stroke_color=palette["primary"],
                  stroke_width=2, stroke_opacity=0.7)
    diamond = RegularPolygon(n=4, stroke_color=palette["primary"], stroke_width=2,
                             fill_color=palette["primary"], fill_opacity=0.9)
    diamond.scale(0.09).move_to([0, y, 0])
    return VGroup(line_l, diamond, line_r)


# --- templates ----------------------------------------------------------------


def _theme_hook(scene, params, palette, duration):
    """Opening line/question, revealed like a title page."""
    from manim import Create, DOWN, FadeIn, LaggedStart, UP, VGroup

    raw = str(params.get("text", "एक सवाल"))
    lines_raw = [line for line in raw.split("\n") if line.strip()] or [raw]
    lines = VGroup(*[_text(line, palette, scale=1.5) for line in lines_raw])
    lines.arrange(DOWN, buff=0.4).move_to(UP * _jitter_y(params, 1.2))

    halo = _glow_circle(2.6, palette["secondary"]).move_to(lines.get_center())
    halo.set_opacity(0.1)
    divider = _gold_divider(palette, width=3.2,
                            y=lines.get_bottom()[1] - 0.7)

    scene.play(FadeIn(halo, scale=0.5), run_time=duration * 0.12)
    per_line = duration * 0.55 / len(lines)
    for line in lines:
        scene.play(
            LaggedStart(*[FadeIn(ch, shift=UP * 0.3, scale=1.1) for ch in line],
                        lag_ratio=0.05),
            run_time=per_line * 0.75,
        )
        scene.wait(per_line * 0.25)
    scene.play(Create(divider), run_time=duration * 0.12)
    _petal_burst(scene, divider.get_center(), palette, run_time=0.5)
    _pulse_fill(scene, VGroup(lines, divider), duration * 0.21 - 0.5)


def _verse_reveal(scene, params, palette, duration):
    """THE workhorse: couplet lines appear one by one as recited, then the
    English essence fades in under a gold divider."""
    from manim import DOWN, FadeIn, LaggedStart, UP, VGroup

    lines_raw = [str(l) for l in params.get("lines", ["साईं इतना दीजिये", "जामे कुटुम समाय"])][:4]
    meaning = str(params.get("meaning", ""))
    poet = str(params.get("poet", ""))

    lines = VGroup(*[_text(line, palette, scale=0.82) for line in lines_raw])
    lines.arrange(DOWN, buff=0.42).move_to(UP * _jitter_y(params, 1.8))

    divider = _gold_divider(palette, y=lines.get_bottom()[1] - 0.55)
    below = VGroup()
    if meaning:
        below.add(_text(meaning, palette, scale=0.44, color=palette["dim"],
                        font=FONT_NAME_BODY))
    if poet:
        below.add(_text(f"— {poet}", palette, scale=0.5, color=palette["primary"],
                        font=FONT_NAME_BODY))
    if len(below) > 0:
        below.arrange(DOWN, buff=0.3)
        below.next_to(divider, DOWN, buff=0.45)

    reveal = duration * 0.6
    per_line = reveal / len(lines)
    for line in lines:
        scene.play(
            LaggedStart(*[FadeIn(ch, shift=UP * 0.22) for ch in line], lag_ratio=0.04),
            run_time=per_line * 0.7,
        )
        scene.wait(per_line * 0.3)
    scene.play(FadeIn(divider, scale=0.6), run_time=duration * 0.08)
    if len(below) > 0:
        scene.play(FadeIn(below, shift=UP * 0.2), run_time=duration * 0.12)
    _pulse_fill(scene, lines, duration * 0.2)


def _poet_card(scene, params, palette, duration):
    """Poet introduction: name in gold, era beneath, flanked by lines."""
    from manim import DOWN, FadeIn, UP, VGroup

    poet = str(params.get("poet", "कबीर"))
    era = str(params.get("era", ""))

    name = _text(poet, palette, scale=1.7, color=palette["primary"])
    name.set_color_by_gradient(palette["primary"], palette["secondary"])
    name.move_to(UP * _jitter_y(params, 1.3))
    top_div = _gold_divider(palette, width=3.4, y=name.get_top()[1] + 0.6)
    bottom_div = _gold_divider(palette, width=3.4, y=name.get_bottom()[1] - 0.6)
    era_text = (_text(era, palette, scale=0.5, color=palette["dim"], font=FONT_NAME_BODY)
                if era else None)
    if era_text is not None:
        era_text.next_to(bottom_div, DOWN, buff=0.4)

    intro = min(3.0, duration * 0.6)
    scene.play(FadeIn(top_div), FadeIn(bottom_div), run_time=intro * 0.3)
    scene.play(FadeIn(name, scale=1.15), run_time=intro * 0.45)
    if era_text is not None:
        scene.play(FadeIn(era_text, shift=UP * 0.2), run_time=intro * 0.25)
    _petal_burst(scene, name.get_center(), palette, run_time=0.5)
    _pulse_fill(scene, name, duration - intro - 0.5)


def _candle_glow(scene, params, palette, duration):
    """A single candle flame breathing in the dark — stillness itself."""
    from manim import Circle, Ellipse, FadeIn, UP, VGroup
    import numpy as np

    center = UP * _jitter_y(params, 1.0)
    from manim import Rectangle
    bowl = Rectangle(width=0.5, height=1.1, color=palette["text"],
                     fill_opacity=0.8, stroke_width=0).move_to(center + UP * -0.85)
    flame = VGroup(
        _glow_circle(0.35, palette["primary"], center=center + UP * 0.15),
        Ellipse(width=0.28, height=0.52, color=palette["text"], fill_opacity=0.9,
                stroke_width=0).move_to(center + UP * 0.18),
    )
    label = _text(str(params.get("label", "")), palette, scale=0.5,
                  color=palette["dim"], font=FONT_NAME_BODY)
    label.move_to([0, LABEL_Y, 0])

    intro = min(2.4, duration * 0.4)
    scene.play(FadeIn(bowl, shift=UP * 0.2), run_time=intro * 0.4)
    scene.play(FadeIn(flame, scale=0.5), run_time=intro * 0.4)
    if label.width > 0:
        scene.play(FadeIn(label, shift=UP * 0.2), run_time=intro * 0.2)

    flame.clock = 0.0

    def flicker(group, dt):
        group.clock += dt
        group.set_opacity(0.8 + 0.2 * np.sin(6.5 * group.clock) * np.sin(2.3 * group.clock))

    flame.add_updater(flicker)
    scene.wait(max(0.2, duration - intro))
    flame.clear_updaters()


def _petal_fall(scene, params, palette, duration):
    """A denser petal shower over a centered word — monsoon of feeling."""
    from manim import DOWN, Ellipse, FadeIn, UP, VGroup
    import numpy as np

    rng = _scene_rng(params, 41)
    word = _text(str(params.get("label", "")), palette, scale=1.1)
    word.move_to(UP * _jitter_y(params, 1.0))

    petals = VGroup()
    for _ in range(16):
        petal = Ellipse(width=rng.uniform(0.16, 0.28), height=rng.uniform(0.07, 0.12),
                        color=rng.choice([palette["secondary"], palette["primary"]]),
                        fill_opacity=rng.uniform(0.4, 0.7), stroke_width=0)
        petal.rotate(rng.uniform(0, 3.14))
        petal.move_to([rng.uniform(-4, 4), rng.uniform(2, 9), 0])
        petal.fall = rng.uniform(0.5, 1.1)
        petal.sway_w = rng.uniform(0.6, 1.4)
        petal.sway_p = rng.uniform(0, 6.28)
        petal.spin = rng.uniform(-1.0, 1.0)
        petals.add(petal)
    petals.clock = 0.0

    def fall(group, dt):
        group.clock += dt
        for p in group:
            p.shift(DOWN * p.fall * dt +
                    np.array([0.4 * np.sin(p.sway_w * group.clock + p.sway_p) * dt, 0, 0]))
            p.rotate(p.spin * dt)
            if p.get_center()[1] < -8.4:
                p.shift(UP * 17)

    petals.add_updater(fall)
    scene.add(petals)
    if word.width > 0:
        scene.play(FadeIn(word, scale=1.15), run_time=min(1.4, duration * 0.3))
    _pulse_fill(scene, word if word.width > 0 else petals,
                duration - min(1.4, duration * 0.3))
    petals.clear_updaters()


def _moon_night(scene, params, palette, duration):
    """Crescent moon rising with a label — the classic ghazal sky."""
    from manim import Circle, FadeIn, UP, VGroup

    center = UP * _jitter_y(params, 2.2)
    moon_body = Circle(radius=1.0, color=palette["primary"], stroke_width=0,
                       fill_opacity=0.85).move_to(center)
    moon_shadow = Circle(radius=0.95, color=palette["background"], stroke_width=0,
                         fill_opacity=1.0).move_to(center + UP * 0.28 + UP * -0.0)
    moon_shadow.shift([0.35, 0.2, 0])
    moon = VGroup(moon_body, moon_shadow)
    halo = _glow_circle(1.5, palette["primary"], center=center)
    halo.set_opacity(0.12)

    label = _text(str(params.get("label", "")), palette, scale=0.55,
                  color=palette["dim"], font=FONT_NAME_BODY)
    label.move_to([0, LABEL_Y, 0])

    intro = min(3.0, duration * 0.5)
    scene.play(FadeIn(halo, scale=0.6), run_time=intro * 0.3)
    scene.play(FadeIn(moon, shift=UP * 0.6), run_time=intro * 0.5)
    if label.width > 0:
        scene.play(FadeIn(label, shift=UP * 0.2), run_time=intro * 0.2)
    _pulse_fill(scene, halo, duration - intro, period=1.8, scale=1.05)


def _ink_reveal(scene, params, palette, duration):
    """A brush line draws itself; the words settle above it like fresh ink."""
    from manim import Create, FadeIn, LaggedStart, Line, UP, VGroup

    text = _text(str(params.get("text", "शब्द")), palette, scale=1.0)
    text.move_to(UP * _jitter_y(params, 1.1))
    stroke = Line(text.get_corner(UP * -1) + [-text.width / 2 - 0.3, -0.5, 0],
                  text.get_corner(UP * -1) + [text.width / 2 + 0.3, -0.5, 0],
                  stroke_width=7)
    stroke.set_color_by_gradient(palette["primary"], palette["secondary"])

    intro = duration * 0.6
    scene.play(Create(stroke), run_time=intro * 0.35)
    scene.play(
        LaggedStart(*[FadeIn(ch, shift=UP * 0.25) for ch in text], lag_ratio=0.05),
        run_time=intro * 0.65,
    )
    _petal_burst(scene, stroke.get_center(), palette, run_time=0.5)
    _pulse_fill(scene, VGroup(text, stroke), duration - intro - 0.5)


def _word_soul(scene, params, palette, duration):
    """One weighty word, held; its meaning arrives quietly below."""
    from manim import DOWN, FadeIn, UP, VGroup

    word = _text(str(params.get("word", "मन")), palette, scale=2.0,
                 color=palette["primary"])
    word.set_color_by_gradient(palette["primary"], palette["secondary"])
    word.move_to(UP * _jitter_y(params, 1.2))
    halo = _glow_circle(2.0, palette["secondary"]).move_to(word.get_center())
    halo.set_opacity(0.1)
    meaning = _text(str(params.get("meaning", "")), palette, scale=0.5,
                    color=palette["dim"], font=FONT_NAME_BODY)
    meaning.next_to(word, DOWN, buff=0.7)

    intro = min(3.0, duration * 0.55)
    scene.play(FadeIn(halo, scale=0.5), run_time=intro * 0.25)
    scene.play(FadeIn(word, scale=1.25), run_time=intro * 0.45)
    if meaning.width > 0:
        scene.play(FadeIn(meaning, shift=UP * 0.2), run_time=intro * 0.3)
    _pulse_fill(scene, VGroup(word, halo), duration - intro, period=1.6)


def _cta_follow(scene, params, palette, duration):
    from manim import Broadcast, Circle, FadeIn, RoundedRectangle, UP, VGroup

    button_label = _text(str(params.get("button", "FOLLOW")), palette, scale=0.8,
                         color=palette["background"], font=FONT_NAME_BODY)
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

    tagline = _text(str(params.get("text", "रोज़ एक मोती")), palette, scale=0.55,
                    color=palette["dim"], font=FONT_NAME_BODY)
    tagline.move_to([0, LABEL_Y, 0])

    intro = min(1.8, duration * 0.45)
    scene.play(FadeIn(group, scale=0.6), run_time=intro * 0.6)
    scene.play(FadeIn(tagline, shift=UP * 0.2), run_time=intro * 0.4)
    _petal_burst(scene, button.get_center(), palette, run_time=0.5)

    ring = Circle(radius=1.3, stroke_color=palette["primary"], stroke_width=4).move_to(button)
    remaining = duration - intro - 0.5
    while remaining >= 1.4:
        scene.play(Broadcast(ring, focal_point=button.get_center()), run_time=1.4)
        remaining -= 1.4
    if remaining > 0:
        scene.wait(remaining)


def _shloka_reveal(scene, params, palette, duration):
    """The sacred centerpiece: Devanagari shloka lines appear one by one,
    transliteration settles beneath, then the chapter.verse seal."""
    from manim import DOWN, FadeIn, LaggedStart, UP, VGroup

    sanskrit = [str(l) for l in params.get("sanskrit_lines", ["कर्मण्येवाधिकारस्ते"])][:4]
    translit = str(params.get("transliteration", ""))
    ref = str(params.get("ref", ""))

    lines = VGroup(*[
        _text(line, palette, scale=0.8, font="Rozha One") for line in sanskrit
    ])
    lines.arrange(DOWN, buff=0.45).move_to(UP * _jitter_y(params, 2.0))

    divider = _gold_divider(palette, y=lines.get_bottom()[1] - 0.55)
    below = VGroup()
    if translit:
        below.add(_text(translit, palette, scale=0.4, color=palette["dim"],
                        font="Mukta"))
    if ref:
        below.add(_text(ref, palette, scale=0.52, color=palette["primary"],
                        font="Mukta"))
    if len(below) > 0:
        below.arrange(DOWN, buff=0.3)
        below.next_to(divider, DOWN, buff=0.45)

    reveal = duration * 0.58
    per_line = reveal / len(lines)
    for line in lines:
        scene.play(
            LaggedStart(*[FadeIn(ch, shift=UP * 0.22) for ch in line], lag_ratio=0.04),
            run_time=per_line * 0.7,
        )
        scene.wait(per_line * 0.3)
    scene.play(FadeIn(divider, scale=0.6), run_time=duration * 0.08)
    if len(below) > 0:
        scene.play(FadeIn(below, shift=UP * 0.2), run_time=duration * 0.12)
    _pulse_fill(scene, lines, duration * 0.22)


_BUILDERS = {
    "theme_hook": _theme_hook,
    "verse_reveal": _verse_reveal,
    "shloka_reveal": _shloka_reveal,
    "poet_card": _poet_card,
    "gita_card": _poet_card,        # same card, Gita-flavored params
    "candle_glow": _candle_glow,
    "diya_glow": _candle_glow,      # a diya is the natural reading here
    "petal_fall": _petal_fall,
    "moon_night": _moon_night,
    "ink_reveal": _ink_reveal,
    "word_soul": _word_soul,
    "cta_follow": _cta_follow,
}
