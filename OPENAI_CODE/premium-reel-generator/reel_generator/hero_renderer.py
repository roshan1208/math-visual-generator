"""Safe renderer for Claude-authored hero-scene JSON.

Only validated declarative elements/actions are accepted. This module never
uses eval/exec and never imports code from model output.
"""
from __future__ import annotations

import contextlib
import math
import shutil
from pathlib import Path

from reel_generator.script_gen import HeroAction, HeroElement, HeroScene


def render_hero_scene(
    plan: HeroScene,
    duration: float,
    config: dict,
    out_path: Path,
    *,
    ambient_seed: int,
) -> Path:
    from manim import Scene, tempconfig

    from reel_generator.animations import (
        DEFAULT_PALETTE,
        FONT_FILE,
        _add_ambient,
        _kicker_pill,
    )

    palette = {**DEFAULT_PALETTE, **config["visual_style"].get("palette", {})}
    width, height = config["visual_style"]["resolution"]
    fps = int(config.get("video", {}).get("fps", 30))
    duration = max(1.5, float(duration))
    out_path = Path(out_path)
    media_dir = out_path.parent / ".manim_media"

    palette_local = palette
    seed_local = int(ambient_seed)
    target = duration
    plan_local = plan

    class SafeHeroScene(Scene):
        def construct(self):
            self.camera.background_color = palette_local["background"]
            _add_ambient(self, palette_local, seed_local)
            if plan_local.kicker:
                self.add(_kicker_pill(plan_local.kicker, palette_local))
            objects = {
                element.id: _build_element(element, palette_local)
                for element in sorted(plan_local.elements, key=lambda item: item.z_index)
            }
            added: set[str] = set()
            for action in plan_local.actions:
                _play_action(self, action, objects, added, palette_local)
                if self.renderer.time >= target:
                    break
            remaining = target - self.renderer.time
            if remaining > 0:
                self.wait(remaining)

    font_ctx = contextlib.nullcontext()
    if FONT_FILE.exists():
        try:
            from manim import register_font

            font_ctx = register_font(str(FONT_FILE))
        except (ImportError, OSError):
            pass

    with font_ctx, tempconfig(
        {
            "pixel_width": width,
            "pixel_height": height,
            "frame_width": 9.0,
            "frame_height": 16.0,
            "frame_rate": fps,
            "disable_caching": True,
            "verbosity": "ERROR",
            "progress_bar": "none",
            "media_dir": str(media_dir),
            "output_file": out_path.stem,
        }
    ):
        scene = SafeHeroScene()
        scene.render()
        produced = Path(scene.renderer.file_writer.movie_file_path)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(produced), str(out_path))
    shutil.rmtree(media_dir, ignore_errors=True)
    return out_path


def _build_element(element: HeroElement, palette: dict):
    from manim import (
        Arrow,
        Circle,
        Dot,
        Line,
        RoundedRectangle,
        Text,
    )

    color = _resolve_color(element.color, palette)
    fill_color = _resolve_color(element.fill_color or element.color, palette)
    stroke_color = _resolve_color(element.stroke_color or element.color, palette)
    position = [element.x, element.y, 0]

    if element.type == "text":
        obj = Text(
            element.text or "",
            font="Montserrat",
            weight="BOLD",
            color=color,
        ).scale(element.font_scale)
        if obj.width > element.width:
            obj.scale_to_fit_width(element.width)
        obj.move_to(position)
    elif element.type == "circle":
        obj = Circle(
            radius=element.radius,
            stroke_color=stroke_color,
            stroke_width=element.stroke_width,
            stroke_opacity=element.stroke_opacity,
            fill_color=fill_color,
            fill_opacity=element.fill_opacity,
        ).move_to(position)
    elif element.type == "dot":
        obj = Dot(
            point=position,
            radius=element.radius,
            color=color,
            fill_opacity=max(element.fill_opacity, 0.8),
        )
    elif element.type in {"line", "arrow"}:
        start = [element.x, element.y, 0]
        end = [float(element.x2), float(element.y2), 0]
        cls = Arrow if element.type == "arrow" else Line
        kwargs = {
            "color": color,
            "stroke_width": element.stroke_width,
            "stroke_opacity": element.stroke_opacity,
        }
        if element.type == "arrow":
            kwargs["buff"] = 0.0
        obj = cls(start, end, **kwargs)
    else:
        corner_radius = min(0.28, element.height / 2)
        obj = RoundedRectangle(
            corner_radius=corner_radius,
            width=element.width,
            height=element.height,
            stroke_color=stroke_color,
            stroke_width=element.stroke_width,
            stroke_opacity=element.stroke_opacity,
            fill_color=fill_color,
            fill_opacity=element.fill_opacity,
        ).move_to(position)
    if element.rotation_degrees:
        obj.rotate(math.radians(element.rotation_degrees))
    obj.set_z_index(element.z_index)
    return obj


def _play_action(scene, action: HeroAction, objects: dict, added: set[str], palette: dict) -> None:
    from manim import (
        Create,
        FadeIn,
        FadeOut,
        Flash,
        GrowFromCenter,
        LaggedStart,
        Rotate,
        Write,
        there_and_back,
    )

    if action.type == "wait":
        scene.wait(action.duration)
        return

    targets = [objects[target] for target in action.targets]
    if action.type not in {"fade_in", "create", "write", "grow"}:
        for target_id, target in zip(action.targets, targets):
            if target_id not in added:
                scene.add(target)
                added.add(target_id)

    animations = []
    if action.type == "fade_in":
        animations = [FadeIn(target, scale=0.85) for target in targets]
    elif action.type == "fade_out":
        animations = [FadeOut(target) for target in targets]
    elif action.type == "create":
        animations = [Create(target) for target in targets]
    elif action.type == "write":
        animations = [Write(target) for target in targets]
    elif action.type == "grow":
        animations = [GrowFromCenter(target) for target in targets]
    elif action.type == "move":
        animations = [target.animate.move_to([float(action.x), float(action.y), 0]) for target in targets]
    elif action.type == "scale":
        animations = [target.animate.scale(float(action.scale)) for target in targets]
    elif action.type == "rotate":
        animations = [Rotate(target, angle=math.radians(float(action.angle_degrees))) for target in targets]
    elif action.type == "pulse":
        animations = [
            target.animate(rate_func=there_and_back).scale(float(action.scale))
            for target in targets
        ]
    elif action.type == "flash":
        animations = [
            Flash(target.get_center(), color=_resolve_color(action.color or "primary", palette), line_length=0.28)
            for target in targets
        ]
    elif action.type == "set_color":
        animations = [target.animate.set_color(_resolve_color(action.color, palette)) for target in targets]
    else:  # pragma: no cover - schema makes this unreachable
        raise ValueError(f"unsupported hero action: {action.type}")

    if len(animations) == 1:
        scene.play(animations[0], run_time=action.duration)
    else:
        scene.play(
            LaggedStart(*animations, lag_ratio=action.lag_ratio),
            run_time=action.duration,
        )

    if action.type in {"fade_in", "create", "write", "grow"}:
        added.update(action.targets)
    elif action.type == "fade_out":
        added.difference_update(action.targets)


def _resolve_color(role: str | None, palette: dict) -> str:
    if role == "white":
        return "#FFFFFF"
    if role == "black":
        return "#000000"
    return palette.get(role or "primary", palette["primary"])
