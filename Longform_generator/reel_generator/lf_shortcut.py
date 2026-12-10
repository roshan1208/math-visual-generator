"""Vertical (1080x1920) Short cut of a long-form episode, built from authored beats (short_script.json):
Kokoro narration -> studio timeline of 3D/graphic scenes + burned-in captions -> Remotion -> mastered mp4.

    python -m reel_generator.lf_shortcut output/<slug>            (LF_TIMELINE_ONLY=1 stops before the render)
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys
from pathlib import Path

import numpy as np

from reel_generator import broll, lf_render as R, lf_studio as S

FPS = S.FPS
LEAD, PAUSE, TAIL = 0.35, 0.18, 1.2


def _captions(words: list[str], starts: list[float], t0: float, end: float) -> list[dict]:
    """Groups of up to 3 words, broken at punctuation, each shown until the next group starts."""
    groups, cur = [], []
    for i, w in enumerate(words):
        cur.append(i)
        if len(cur) == 3 or w[-1:] in ".,?!;:" or i == len(words) - 1:
            groups.append(cur)
            cur = []
    out = []
    for k, g in enumerate(groups):
        a = t0 + starts[g[0]]
        b = t0 + (starts[groups[k + 1][0]] if k + 1 < len(groups) else end)
        out.append({"from": int(round(a * FPS)), "to": int(round(b * FPS)),
                    "words": [{"w": words[i], "f": int(round((t0 + starts[i]) * FPS))} for i in g]})
    return out


EP1_STAT = {"value": 20, "prefix": "≈", "label": "laps of the Milky Way since Earth formed",
            "context": "4.5 billion years ÷ ~230 million"}


def build(run_dir: Path, config: dict, log=print) -> tuple[Path, Path, float]:
    short = json.loads((run_dir / "short_script.json").read_text(encoding="utf-8"))
    work = run_dir / "short_work"
    work.mkdir(parents=True, exist_ok=True)
    voices = R.make_voice({"sections": [{"title": "", "beats": short["beats"]}]}, config, work, log)
    scenes, caps, voice_at = [], [], []
    t = LEAD
    for gi, b in enumerate(short["beats"]):
        wav, speech = voices[gi]
        words = b["text"].split()
        wst = R.word_starts(wav, b["text"], speech)
        dur = math.ceil((speech + PAUSE + (TAIL if gi == len(short["beats"]) - 1 else 0)) * FPS) / FPS
        start = 0.0 if gi == 0 else t                      # first scene covers the lead-in
        sdur = dur + (t if gi == 0 else 0)
        v = b["visual"]
        if v["kind"] == "3d":
            props = {"scene": v["scene"], "tag": v.get("tag", "")}
            if v.get("mode"):
                props["mode"] = v["mode"]
            pv = scenes[-1] if scenes else None
            props["t0"] = round(pv["props"]["t0"] + pv["dur"] / FPS, 3) if pv and pv["type"] == "three" and pv["props"]["scene"] == v["scene"] else 0
            typ = "three"
        else:                                             # the closing number; episode 1 predates the "stat" field
            typ, props = "stat", {"style": "giant", **v.get("stat", EP1_STAT)}
        scenes.append({"id": f"s{gi:03d}", "type": typ, "from": int(round(start * FPS)), "dur": int(round(sdur * FPS)),
                       "transition": "cut" if gi == 0 else "fade", "bg": "space", "props": props})
        caps += _captions(words, wst, t, speech)
        voice_at.append((t, wav))
        t += dur
    total = t
    for a, b in zip(scenes, scenes[1:]):                  # frame rounding must not leave black gaps between shots
        a["dur"] = b["from"] - a["from"]
    scenes[-1]["dur"] = int(math.ceil(total * FPS)) - scenes[-1]["from"]
    tl = {"fps": FPS, "width": 1080, "height": 1920, "durationInFrames": int(math.ceil(total * FPS)), "scenes": scenes, "captions": caps,
          "grain": 0.05}
    tl_path = run_dir / "short_timeline.json"
    tl_path.write_text(json.dumps(tl, indent=1, ensure_ascii=False), encoding="utf-8")
    master = _audio(voice_at, total, work, config)
    log(f"  short: {len(scenes)} scenes, {total:.1f} s")
    return tl_path, master, total


def _audio(voice_at, total: float, work: Path, config: dict) -> Path:
    import soundfile as sf

    sr = 24000
    mix = np.zeros(int(total * sr) + sr, dtype=np.float32)
    for at, wav in voice_at:
        x, r = sf.read(str(wav), dtype="float32")
        x = x if x.ndim == 1 else x.mean(axis=1)
        assert r == sr, r
        i = int(at * sr)
        mix[i:i + len(x)] += x
    track = Path(config["pipeline"].get("music_dir", "assets/music")) / "Tiny Shell - Blue Deer, Nyles Lannon.mp3"
    if track.exists():                                    # quiet bed under the voice, faded in and out
        raw = work / "music_bed.wav"
        subprocess.run([broll._ffmpeg(), "-y", "-loglevel", "error", "-i", str(track), "-t", f"{total + 1:.2f}", "-ac", "1", "-ar", str(sr),
                        "-af", f"afade=t=in:d=1.5,afade=t=out:st={max(0.0, total - 2.0):.2f}:d=2", str(raw)], check=True)
        m, _ = sf.read(str(raw), dtype="float32")
        n = min(len(m), len(mix))
        mix[:n] += 0.11 * m[:n]
    out = work / "short_master.wav"
    sf.write(str(out), np.clip(mix, -1, 1), sr)
    return out


def render(run_dir: Path, config: dict, log=print) -> Path:
    tl_path, master, total = build(run_dir, config, log)
    if os.environ.get("LF_TIMELINE_ONLY"):
        return tl_path
    pub = run_dir / "studio_public"
    S.ensure_fx(pub)
    video = run_dir / "short_work" / "short_video.mp4"
    S.remotion(tl_path, pub, video, concurrency=8, log=log)
    final = run_dir / "short_final.mp4"
    subprocess.run([broll._ffmpeg(), "-y", "-loglevel", "error", "-i", str(video), "-i", str(master), "-map", "0:v", "-map", "1:a",
                    "-vf", "scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-profile:v", "high", "-g", "60",
                    "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                    "-af", "alimiter=limit=0.84:attack=2:release=50:level=disabled", "-c:a", "aac", "-b:a", "192k",
                    "-shortest", "-movflags", "+faststart", str(final)], check=True)
    log(f"done: {final} ({total:.1f} s)")
    return final


if __name__ == "__main__":
    import yaml

    cfg = yaml.safe_load(open("config.yaml", encoding="utf-8"))
    render(Path(sys.argv[1]), cfg)
