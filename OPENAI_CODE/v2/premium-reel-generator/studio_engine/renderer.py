from __future__ import annotations

import math
import os
from pathlib import Path

from .assets import AssetBundle
from .config import StudioConfig
from .models import CameraMove, EditPlan, Shot, Transition, VisualSource
from .utils import PipelineError, atomic_json, ensure_dir, media_duration, run, which
from .visuals import render_overlay_clip, render_procedural_clip, resolve_font


XFADES = {
    Transition.cut: "fade",
    Transition.match_cut: "smoothleft",
    Transition.push: "slideleft",
    Transition.whip: "wipeleft",
    Transition.zoom: "zoomin",
    Transition.flash: "fadegrays",
    Transition.blur: "fadeblack",
    Transition.luma: "radial",
    Transition.dissolve: "dissolve",
}


def _grade_filter(grade: str) -> str:
    return {
        "clean": "eq=contrast=1.03:saturation=1.02:brightness=0.01",
        "cinematic": "eq=contrast=1.10:saturation=1.08:gamma=0.98,colorbalance=bs=.025:rs=.015",
        "cool_tech": "eq=contrast=1.12:saturation=1.10,colorbalance=bs=.055:rs=-.015",
        "warm_human": "eq=contrast=1.07:saturation=1.10,colorbalance=rs=.045:bs=-.018",
        "high_contrast": "eq=contrast=1.20:saturation=1.04:gamma=.97",
        "documentary": "eq=contrast=1.08:saturation=.90:gamma=1.01",
    }.get(grade, "eq=contrast=1.08:saturation=1.05")


def _video_filter(shot: Shot, config: StudioConfig, duration: float, focal_x: float=.5, focal_y: float=.45) -> str:
    w, h, fps = config.video.width, config.video.height, config.video.fps
    scale_w, scale_h = int(w * 1.12), int(h * 1.12)
    t = max(duration, 0.1)
    # Source is scaled beyond the canvas so camera motion never exposes empty edges.
    base_x = f"max(0,min(iw-ow,iw*{focal_x:.5f}-ow/2))"
    base_y = f"max(0,min(ih-oh,ih*{focal_y:.5f}-oh/2))"
    if shot.camera == CameraMove.pan_left:
        x = f"max(0,min(iw-ow,{base_x}+(iw-ow)*.10*(1-2*t/{t:.4f})))"
        y = base_y
    elif shot.camera == CameraMove.pan_right:
        x = f"max(0,min(iw-ow,{base_x}-(iw-ow)*.10*(1-2*t/{t:.4f})))"
        y = base_y
    elif shot.camera == CameraMove.tilt_up:
        x = base_x
        y = f"max(0,min(ih-oh,{base_y}+(ih-oh)*.08*(1-2*t/{t:.4f})))"
    elif shot.camera == CameraMove.tilt_down:
        x = base_x
        y = f"max(0,min(ih-oh,{base_y}-(ih-oh)*.08*(1-2*t/{t:.4f})))"
    elif shot.camera in {CameraMove.handheld, CameraMove.orbit}:
        x = f"max(0,min(iw-ow,{base_x}+10*sin(t*7.1)))"
        y = f"max(0,min(ih-oh,{base_y}+8*cos(t*5.7)))"
    else:
        x = base_x
        y = base_y
    return (
        f"setpts=PTS/{shot.speed:.6f},scale={scale_w}:{scale_h}:force_original_aspect_ratio=increase,"
        f"crop={w}:{h}:x='{x}':y='{y}',fps={fps},{_grade_filter(shot.grade)},"
        "unsharp=5:5:.35:3:3:0.0,format=yuv420p"
    )


def _photo_filter(shot: Shot, config: StudioConfig, duration: float, focal_x: float=.5, focal_y: float=.45) -> str:
    w, h, fps = config.video.width, config.video.height, config.video.fps
    frames = max(1, int(duration * fps))
    if shot.camera == CameraMove.pull_out:
        zoom = "max(1.0,1.14-on*0.14/{frames})".format(frames=frames)
    else:
        zoom = "min(1.15,1.0+on*0.15/{frames})".format(frames=frames)
    x = f"max(0,min(iw-iw/zoom,iw*{focal_x:.5f}-iw/zoom/2))"
    y = f"max(0,min(ih-ih/zoom,ih*{focal_y:.5f}-ih/zoom/2))"
    if shot.camera == CameraMove.pan_left:
        x = f"max(0,min(iw-iw/zoom,iw*{focal_x:.5f}-iw/zoom/2+(iw-iw/zoom)*.10*(1-2*on/{frames})))"
    elif shot.camera == CameraMove.pan_right:
        x = f"max(0,min(iw-iw/zoom,iw*{focal_x:.5f}-iw/zoom/2-(iw-iw/zoom)*.10*(1-2*on/{frames})))"
    return (
        f"scale={w*2}:{h*2}:force_original_aspect_ratio=increase,"
        f"zoompan=z='{zoom}':x='{x}':y='{y}':d={frames}:s={w}x{h}:fps={fps},"
        f"{_grade_filter(shot.grade)},unsharp=5:5:.45:3:3:0,format=yuv420p"
    )


def render_shot(
    shot: Shot,
    record,
    target: Path,
    config: StudioConfig,
    *,
    incoming_transition: float = 0.0,
    proxy: bool = False,
) -> None:
    duration = (shot.end - shot.start) + incoming_transition
    if record is None:
        render_procedural_clip(shot, target, duration, config, proxy=proxy)
        return
    ffmpeg = which("ffmpeg")
    if not ffmpeg:
        raise PipelineError("ffmpeg is required")
    source = Path(record.local_path)
    is_photo = source.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}
    command = [ffmpeg, "-y"]
    if is_photo:
        command += ["-loop", "1", "-i", str(source)]
        video_filter = _photo_filter(shot, config, duration, record.focal_x, record.focal_y)
    else:
        source_duration = max(0.1, float(record.duration or media_duration(source)))
        start = max(0.0, min(source_duration * 0.62, source_duration - min(duration, source_duration)))
        if source_duration < duration * shot.speed + 0.05:
            command += ["-stream_loop", "-1"]
        command += ["-ss", f"{start:.3f}", "-i", str(source)]
        video_filter = _video_filter(shot, config, duration, record.focal_x, record.focal_y)
    base_target = target.with_name(target.stem + "-base.mp4") if shot.overlays else target
    command += [
        "-t", f"{duration:.4f}", "-an", "-vf", video_filter,
        "-c:v", "libx264", "-preset", "medium" if not proxy else "veryfast",
        "-crf", "16" if not proxy else "20", "-pix_fmt", "yuv420p",
        "-movflags", "+faststart", str(base_target),
    ]
    run(command, timeout=max(180, int(duration * 30)))
    if shot.overlays:
        overlay_target = target.with_name(target.stem + "-overlay.mov")
        render_overlay_clip(shot, overlay_target, duration, config, proxy=proxy)
        run([
            ffmpeg, "-y", "-i", str(base_target), "-i", str(overlay_target),
            "-filter_complex", "[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[v]",
            "-map", "[v]", "-an", "-t", f"{duration:.4f}",
            "-c:v", "libx264", "-preset", "medium" if not proxy else "veryfast",
            "-crf", "16" if not proxy else "20", "-pix_fmt", "yuv420p",
            "-movflags", "+faststart", str(target),
        ], timeout=max(180, int(duration * 30)))
        base_target.unlink(missing_ok=True)
        overlay_target.unlink(missing_ok=True)


def render_all_shots(
    plan: EditPlan,
    assets: AssetBundle,
    output_dir: Path,
    config: StudioConfig,
    *,
    proxy: bool = False,
) -> list[Path]:
    root = ensure_dir(output_dir / ("proxy_shots" if proxy else "shots"))
    paths: list[Path] = []
    for index, shot in enumerate(plan.shots):
        transition = 0.0 if index == 0 else max(0.02, shot.transition_duration)
        target = root / f"{index:03d}-{shot.id}.mp4"
        render_shot(
            shot, assets.by_shot.get(shot.id), target, config,
            incoming_transition=transition, proxy=proxy,
        )
        paths.append(target)
    return paths


def assemble_shots(plan: EditPlan, clips: list[Path], target: Path, config: StudioConfig) -> None:
    if len(clips) != len(plan.shots):
        raise PipelineError("Clip count does not match edit plan")
    ffmpeg = which("ffmpeg")
    if not ffmpeg:
        raise PipelineError("ffmpeg is required")
    if len(clips) == 1:
        run([ffmpeg, "-y", "-i", str(clips[0]), "-c", "copy", str(target)])
        return
    command = [ffmpeg, "-y"]
    for clip in clips:
        command += ["-i", str(clip)]
    filters: list[str] = []
    current_label = "[0:v]"
    current_length = plan.shots[0].end - plan.shots[0].start
    for index in range(1, len(clips)):
        shot = plan.shots[index]
        transition_duration = max(0.02, shot.transition_duration)
        transition_name = XFADES.get(shot.transition_in, "fade")
        out_label = f"[v{index}]"
        offset = max(0.0, current_length - transition_duration)
        filters.append(
            f"{current_label}[{index}:v]xfade=transition={transition_name}:"
            f"duration={transition_duration:.4f}:offset={offset:.4f}{out_label}"
        )
        current_label = out_label
        current_length += shot.end - shot.start
    filters.append(
        f"{current_label}trim=duration={plan.duration:.4f},setpts=PTS-STARTPTS,"
        f"fps={config.video.fps},format=yuv420p[vout]"
    )
    command += [
        "-filter_complex", ";".join(filters), "-map", "[vout]", "-an",
        "-c:v", "libx264", "-preset", "slow", "-crf", "15",
        "-maxrate", config.video.video_bitrate, "-bufsize", "24M",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(target),
    ]
    run(command, timeout=max(600, int(plan.duration * 60)))


def render_picture(plan: EditPlan, assets: AssetBundle, output_dir: Path, config: StudioConfig) -> Path:
    clips = render_all_shots(plan, assets, output_dir, config)
    target = output_dir / "picture.mp4"
    assemble_shots(plan, clips, target, config)
    atomic_json(output_dir / "render_report.json", {
        "picture": str(target), "duration": media_duration(target),
        "shot_count": len(clips), "resolution": [config.video.width, config.video.height],
        "fps": config.video.fps,
    })
    return target
