"""Render single frames of a video's scene at chosen times, without playing the timeline (~seconds per frame).

Usage: python core/peek.py <video_dir> <out.png> t1 t2 ...   (a contact sheet of the frames, 480p)
Builds the scene (construct with run_to/finish_stage stubbed), then for each t sets the clock, runs the updaters
and grabs the frame. Clock-driven scenes (redraw/win/shot) look exactly as rendered; play()-driven animations don't.
"""
import json
import os
import sys
from pathlib import Path

video = Path(sys.argv[1]).resolve()
out = Path(sys.argv[2]).resolve()
times = [float(x) for x in sys.argv[3:]]
os.chdir(video)
sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(video))

from manim import config, tempconfig  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

script = json.loads((video / "script.json").read_text(encoding="utf-8"))
with tempconfig({"pixel_width": 854, "pixel_height": 480, "frame_rate": 30, "disable_caching": True,
                 "write_to_movie": False}):
    import importlib

    mod = importlib.import_module("scene")
    cls = getattr(mod, script["scene_class"])
    scene = cls()
    scene.run_to = lambda t, step=3.0: None
    scene.finish_stage = lambda: None
    scene.setup()
    scene.construct()
    frames = []
    for t in times:
        scene.clock.set_value(t)
        for _ in range(2):  # twice: redraws that read other mobjects settle
            for m in scene.mobjects:
                for sm in m.get_family():
                    for u in sm.updaters:
                        if "dt" in u.__code__.co_varnames[:u.__code__.co_argcount]:
                            continue
                        u(sm)
        scene.renderer.update_frame(scene)
        img = Image.fromarray(scene.renderer.get_frame()).convert("RGB")
        ImageDraw.Draw(img).text((8, 6), f"{t:.2f}", fill=(255, 255, 0))
        frames.append(img)
    cols = 3 if len(frames) > 4 else len(frames)
    rows = -(-len(frames) // cols)
    sheet = Image.new("RGB", (854 * cols, 480 * rows))
    for k, f in enumerate(frames):
        sheet.paste(f, (854 * (k % cols), 480 * (k // cols)))
    sheet.save(out)
    print("wrote", out)
