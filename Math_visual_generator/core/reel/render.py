"""Render a reel's picture (silent). The reel folder holds reel.json:
   {"name": "slice_einstein", "engine": "remotion", "comp": "slice-einstein-reel", "dur": 29.0}
   {"name": "sunflower_dial", "engine": "manim", "scene": "scene.py", "class": "Reel", "dur": 28.0}
   {"name": "chaos_pendulum_reel", "engine": "python", "scene": "scene.py", "dur": 30.0}
     python: the reel's own renderer (numpy light buffer: additive HDR, bloom, tone map). It is called as
     `python <scene> <mode> [args]` and must write the same outputs (build/peek/<t>.png, overview.mp4,
     silent_480p.mp4, silent_hd.mp4) as TV-range BT.709 H.264.
Modes (outputs in <reel>/build/):
   peek 0 9 24.3 ...   stills at those seconds -> peek/<t>.png (540x960) + peek_sheet.png
   overview [fps]      overview.mp4: whole timeline at a low fps (Remotion: one bundle, ~90 s; use it instead of many peeks)
   draft               silent_480p.mp4 (540x960, 60 fps)
   hd                  silent_hd.mp4 (1080x1920, 60 fps)
   python core/reel/render.py <reel_dir> <mode> [args]
"""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import imageio_ffmpeg

ROOT = Path(__file__).resolve().parents[2]            # Math_visual_generator/
THREE = ROOT / "three"
NODE = Path(os.environ.get("USERPROFILE", "")) / "tools" / "node-v24.23.0-win-x64"
FF = imageio_ffmpeg.get_ffmpeg_exe()
FPS = 60
SIZES = {"draft": (540, 960), "hd": (1080, 1920), "peek": (540, 960), "overview": (540, 960)}


# ---- Remotion ----------------------------------------------------------------------------------------------

def _props(build, dur, w, h, fps, extra=None):
    pf = build / f"props_{w}x{h}_{fps}.json"
    pf.write_text(json.dumps({"dur": dur, "fps": fps, "width": w, "height": h, "palette": {}, "words": [], "sections": {}, **(extra or {})}))
    return pf


def _remotion(args):
    env = dict(os.environ, PATH=str(NODE) + os.pathsep + os.environ.get("PATH", ""), NODE_OPTIONS="--use-system-ca")
    # big textures (e.g. paper_fold's 8k night map) can take longer than Remotion's 30 s default to load per tab
    if subprocess.run([str(NODE / "npx.cmd"), "remotion", *args, "--timeout=120000"], cwd=THREE, env=env).returncode:
        sys.exit("remotion failed")


def _flags(cfg):
    # reel.json "remotion_flags" overrides the defaults, e.g. a GPU ray tracer needs --gl=angle and --concurrency=1
    f = {"concurrency": "8", "log": "error", **cfg.get("remotion_flags", {})}
    return [f"--{k}={v}" for k, v in f.items()]


def remotion(cfg, build, mode, rest):
    comp, dur, extra = cfg["comp"], cfg["dur"], cfg.get("props")
    if cfg.get("spec"):
        # spec-driven reel (core/SPEC.md): comp "spec-shot" draws shots.json + its look preset, no per-video code
        sys.path.insert(0, str(ROOT / "core"))
        from spec import load
        spec, look = load(build.parent / cfg["spec"])
        extra = {**(extra or {}), "spec": spec, "look_preset": look}
    if mode == "peek":
        # one bundle for all stills (core/reel/stills.mjs); `remotion still` would rebundle per still (~45 s each)
        out = build / "peek"
        out.mkdir(exist_ok=True)
        pf = _props(build, dur, 540, 960, FPS, extra)
        frames = [min(int(round(float(s) * FPS)), int(dur * FPS) - 1) for s in rest]
        env = dict(os.environ, PATH=str(NODE) + os.pathsep + os.environ.get("PATH", ""), NODE_OPTIONS="--use-system-ca",
                   REMOTION_GL=cfg.get("remotion_flags", {}).get("gl", ""))
        tmp = build / "peek_frames"
        if subprocess.run([str(NODE / "node.exe"), str(Path(__file__).with_name("stills.mjs")), str(THREE), comp, str(pf), str(tmp),
                           *map(str, frames)], cwd=THREE, env=env).returncode:
            sys.exit("stills failed")
        for s, f in zip(rest, frames):
            shutil.copy(str(tmp / f"{f}.png"), out / f"{float(s):05.2f}.png")
        return out
    if mode == "overview":
        fps = int(rest[0]) if rest else 4
        out = build / "overview.mp4"
        _remotion(["render", "src/index.ts", comp, str(out), f"--props={_props(build, dur, 540, 960, fps, extra)}", "--codec=h264",
                   "--crf=16", *_flags(cfg)])
        return out
    w, h = SIZES[mode]
    out = build / ("silent_480p.mp4" if mode == "draft" else "silent_hd.mp4")
    _remotion(["render", "src/index.ts", comp, str(out), f"--props={_props(build, dur, w, h, FPS, extra)}", "--codec=h264",
               "--crf=12" if mode == "hd" else "--crf=18", *_flags(cfg)])
    return out


# ---- Manim -------------------------------------------------------------------------------------------------

def manim(cfg, reel, build, mode, rest):
    """Manim renders one scene class straight to a vertical frame. Peek/overview are taken from the draft (Manim
    can't jump to a time), so they render the draft first if it is missing or older than the scene."""
    scene = reel / cfg.get("scene", "scene.py")
    draft = build / "silent_480p.mp4"
    if mode in ("peek", "overview") and (not draft.exists() or draft.stat().st_mtime < scene.stat().st_mtime):
        manim(cfg, reel, build, "draft", [])
    if mode == "peek":
        out = build / "peek"
        out.mkdir(exist_ok=True)
        for s in rest:
            subprocess.run([FF, "-v", "error", "-y", "-ss", str(float(s)), "-i", str(draft), "-frames:v", "1",
                            str(out / f"{float(s):05.2f}.png")], check=True)
        return out
    if mode == "overview":
        fps = int(rest[0]) if rest else 4
        out = build / "overview.mp4"
        subprocess.run([FF, "-v", "error", "-y", "-i", str(draft), "-vf", f"fps={fps}", "-an", str(out)], check=True)
        return out
    w, h = SIZES[mode]
    media = build / "manim_media"
    env = dict(os.environ, PYTHONPATH=os.pathsep.join([str(ROOT / "core"), str(reel), os.environ.get("PYTHONPATH", "")]))
    subprocess.run([sys.executable, "-m", "manim", "render", str(scene), cfg.get("class", "Reel"), "-r", f"{w},{h}", "--fps", str(FPS),
                    "--media_dir", str(media), "--disable_caching", "-o", "reel"], cwd=reel, env=env, check=True)
    src = next(media.rglob("reel.mp4"))
    out = build / ("silent_480p.mp4" if mode == "draft" else "silent_hd.mp4")
    shutil.move(str(src), out)
    return out


# ---- Python (the reel renders itself) ------------------------------------------------------------------------

def python(cfg, reel, build, mode, rest):
    env = dict(os.environ, PYTHONPATH=os.pathsep.join([str(ROOT / "core"), os.environ.get("PYTHONPATH", "")]))
    subprocess.run([sys.executable, str(reel / cfg.get("scene", "scene.py")), mode, *rest], cwd=reel, env=env, check=True)
    return {"peek": build / "peek", "overview": build / "overview.mp4", "draft": build / "silent_480p.mp4",
            "hd": build / "silent_hd.mp4"}[mode]


def sheet(folder: Path, out: Path):
    from PIL import Image, ImageDraw
    fs = sorted(folder.glob("*.png"))
    ims = [Image.open(f).convert("RGB") for f in fs]
    w, h = ims[0].size
    cols = min(len(ims), 4)
    s = Image.new("RGB", (w * cols, h * -(-len(ims) // cols)))
    for i, (im, f) in enumerate(zip(ims, fs)):
        s.paste(im, (w * (i % cols), h * (i // cols)))
        ImageDraw.Draw(s).text((w * (i % cols) + 8, h * (i // cols) + 8), f.stem, fill=(255, 80, 80))
    s.save(out)
    return out


def main():
    reel, mode, rest = Path(sys.argv[1]).resolve(), sys.argv[2], sys.argv[3:]
    cfg = json.loads((reel / "reel.json").read_text())
    build = reel / "build"
    build.mkdir(exist_ok=True)
    engine = cfg.get("engine", "remotion")
    out = {"remotion": lambda: remotion(cfg, build, mode, rest), "manim": lambda: manim(cfg, reel, build, mode, rest),
           "python": lambda: python(cfg, reel, build, mode, rest)}[engine]()
    if mode == "peek" and rest:
        out = sheet(out, build / "peek_sheet.png")
    print(out)


if __name__ == "__main__":
    main()
