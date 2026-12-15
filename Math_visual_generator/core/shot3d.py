"""3D shots: render GPU 3D moments (Remotion + three.js, in three/) and splice them into the Manim render.

Manim/Cairo draws the 2D story; where the story is truly 3D (a globe, a helix, a drill bit, a camera flying
around an object), a shot from three/src/shots/ replaces that stretch of build/render/silent.mp4. finish.py,
trailer.py and thumbnail.py then use the spliced video as usual, with captions, audio and grade on top.

script.json:
  "shots3d": [
    {"comp": "antipodes_globe", "start": "sphere", "end": "sphere:pressure", "fade": 0.5, "props": {...}}
  ]
  start/end: seconds, "section" (its start), "section:word" or "section:word:k" (that word's start).
  fade: cross-dissolve with the Manim picture at both ends (s), or [in, out]; 0 = hard cut (e.g. under a wipe that
  the shot and the Manim scene both draw). props: passed to the shot as is.

Usage: python core/shot3d.py videos/<name>     (after core/render.py; re-run after every render)
The 2D render is kept as build/render/silent_2d.mp4; silent.mp4 becomes the spliced video. Shots are cached in
build/shots3d/ by a hash of their source, props, timing and resolution.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

CORE = Path(__file__).parent
THREE = CORE.parent / "three"
NODE = Path(os.environ.get("USERPROFILE", "")) / "tools" / "node-v24.23.0-win-x64"


def ffmpeg() -> str:
    import imageio_ffmpeg

    return imageio_ffmpeg.get_ffmpeg_exe()


def probe(path: Path) -> tuple[int, int, float, float]:
    info = subprocess.run([ffmpeg(), "-i", str(path)], capture_output=True, text=True).stderr
    w, h = map(int, re.search(r", (\d{3,5})x(\d{3,5})", info).groups())
    fps = float(re.search(r"([\d.]+) fps", info).group(1))
    hh, mm, ss = re.search(r"Duration: (\d+):(\d+):([\d.]+)", info).groups()
    return w, h, fps, int(hh) * 3600 + int(mm) * 60 + float(ss)


def norm(s: str) -> str:
    return "".join(ch for ch in s.lower() if ch.isalnum() or ch == "'")


def when(spec, narr: dict) -> float:
    if isinstance(spec, (int, float)):
        return float(spec)
    sec, *rest = spec.split(":")
    ph = next((p for p in narr["phrases"] if p["id"] == sec), None)
    if ph is None:
        sys.exit(f"shot3d: no section '{sec}' in narration")
    if not rest:
        return ph["start"]
    word, k = rest[0], int(rest[1]) if len(rest) > 1 else 1
    hits = [w["start"] for w in ph["words"] if norm(word) in [norm(x) for x in w["text"].split()]]
    if len(hits) < k:
        sys.exit(f"shot3d: '{word}' #{k} not spoken in section '{sec}'")
    return hits[k - 1]


def base_video(render: Path) -> Path:
    """The 2D render to splice onto: a fresh render.py output, or the kept copy if silent.mp4 is our own output."""
    silent, keep, mark = render / "silent.mp4", render / "silent_2d.mp4", render / "shot3d.json"
    st = silent.stat()
    sig = [st.st_size, int(st.st_mtime)]
    if mark.exists() and json.loads(mark.read_text())["spliced"] == sig and keep.exists():
        return keep
    shutil.copy2(silent, keep)  # a new 2D render: keep it
    return keep


def render_shot(comp: str, props: dict, out: Path):
    env = dict(os.environ, PATH=str(NODE) + os.pathsep + os.environ.get("PATH", ""), NODE_OPTIONS="--use-system-ca")
    pf = out.with_suffix(".props.json")
    pf.write_text(json.dumps(props), encoding="utf-8")
    cmd = [str(NODE / "npx.cmd"), "remotion", "render", "src/index.ts", comp.replace("_", "-"), str(out), f"--props={pf}",
           "--gl=angle", "--muted", "--crf=12", "--x264-preset=medium", "--concurrency=8", "--log=error"]
    if subprocess.run(cmd, cwd=THREE, env=env).returncode != 0:
        sys.exit(f"shot3d: remotion failed on {comp}")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    vd = Path(sys.argv[1]).resolve()
    build, render = vd / "build", vd / "build" / "render"
    script = json.loads((vd / "script.json").read_text(encoding="utf-8"))
    shots = script.get("shots3d", [])
    if not shots:
        sys.exit("shot3d: script.json has no \"shots3d\"")
    narr = json.loads((build / "narration.json").read_text(encoding="utf-8"))
    base = base_video(render)
    w, h, fps, total = probe(base)
    palette = script.get("style", {}).get("palette", {})
    (build / "shots3d").mkdir(exist_ok=True)

    clips = []
    for i, s in enumerate(shots):
        t0, t1 = when(s["start"], narr), when(s["end"], narr)
        if total < t1 <= total + 1 / fps:  # narration end vs the render's last whole frame
            t1 = total
        if not 0 <= t0 < t1 <= total:
            sys.exit(f"shot3d: shot {i} ({s['comp']}) range {t0:.2f}-{t1:.2f}s is outside 0-{total:.2f}s")
        words = [{"w": x["text"], "t": round(x["start"] - t0, 3), "end": round(x["end"] - t0, 3), "section": p["id"]}
                 for p in narr["phrases"] for x in p["words"] if t0 - 1 <= x["start"] <= t1 + 1]
        props = dict(s.get("props", {}), dur=round(t1 - t0, 4), fps=fps, width=w, height=h, palette=palette, words=words,
                     sections={p["id"]: round(p["start"] - t0, 3) for p in narr["phrases"]})
        if s["comp"] == "spec_shot":   # core/SPEC.md: props {"spec": "shots_<name>.json"} -> the spec + its look, inlined
            from spec import load
            props["spec"], props["look_preset"] = load(vd / props["spec"])
        src = b"".join(f.read_bytes() for f in sorted((THREE / "src").rglob("*.ts*")))
        key = hashlib.sha1(src + json.dumps([s["comp"], props], sort_keys=True).encode()).hexdigest()[:12]
        out = build / "shots3d" / f"{i:02d}_{s['comp']}_{key}.mp4"
        if out.exists():
            print(f"shot {i} {s['comp']}: cached ({t0:.2f}-{t1:.2f}s)")
        else:
            print(f"shot {i} {s['comp']}: rendering {t1 - t0:.1f}s at {w}x{h}/{fps:g} ...", flush=True)
            render_shot(s["comp"], props, out)
        f = s.get("fade", 0.5)
        clips.append((out, t0, t1, tuple(map(float, f)) if isinstance(f, list) else (float(f), float(f))))

    # Remotion frames are full-range BT.601; Manim's are TV-range BT.601: convert, then dissolve each shot in and out.
    cmd, fc, last = [ffmpeg(), "-y", "-v", "error", "-i", str(base)], [], "0:v"
    for k, (clip, t0, t1, fade) in enumerate(clips, start=1):
        cmd += ["-i", str(clip)]
        d = t1 - t0
        fi, fo = fade
        fades = (f"fade=t=in:st=0:d={fi}:alpha=1," if fi > 0 else "") + \
                (f"fade=t=out:st={max(d - fo, 0):.3f}:d={fo}:alpha=1," if fo > 0 else "")
        fc.append(f"[{k}:v]scale=in_range=full:out_range=tv,format=yuva420p,{fades}"
                  f"setpts=PTS-STARTPTS+{t0:.4f}/TB[s{k}]")
        fc.append(f"[{last}][s{k}]overlay=eof_action=pass:format=yuv420[v{k}]")
        last = f"v{k}"
    out = render / "silent.mp4"
    tmp = render / "silent_3d_tmp.mp4"
    cmd += ["-filter_complex", ";".join(fc), "-map", f"[{last}]", "-c:v", "libx264", "-preset", "medium", "-crf", "14",
            "-pix_fmt", "yuv420p", "-r", f"{fps:g}", str(tmp)]
    subprocess.run(cmd, check=True)
    tmp.replace(out)
    st = out.stat()
    (render / "shot3d.json").write_text(json.dumps({"spliced": [st.st_size, int(st.st_mtime)],
                                                    "shots": [[c.name, a, b] for c, a, b, _ in clips]}))
    print(f"spliced {len(clips)} shot(s) into silent.mp4 (2D render kept as silent_2d.mp4)")


if __name__ == "__main__":
    main()
