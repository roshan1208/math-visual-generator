"""Mux a reel's silent picture with its sound (ffmpeg two-pass loudnorm):
   <name>.mp4             audio_b (our own synthesized mix, -14 LUFS): self-contained. The one export (2026-12-14).
   <name>_trendsync.mp4   audio_a (our quiet SFX, -24 LUFS) for a trend sound attached in-app from 0:00; only when
                          reel.json has "trendsync": true (the user asked for a specific trend)
   python core/reel/mux.py <reel_dir> draft|hd      (reads <reel_dir>/reel.json for "name")
"""
import json
import re
import subprocess
import sys
from pathlib import Path

import imageio_ffmpeg

FF = imageio_ffmpeg.get_ffmpeg_exe()
# x264's VUI tags don't survive into the mp4 (ffprobe shows bt709/unknown/unknown): stamp all three into the stream
BT709 = "h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0"


def duration(video: Path) -> float:
    _, secs = imageio_ffmpeg.count_frames_and_secs(str(video))
    return secs


def loudnorm(wav: Path, lufs: float, tp: float) -> str:
    r = subprocess.run([FF, "-hide_banner", "-i", str(wav), "-af", f"loudnorm=I={lufs}:TP={tp}:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    m = json.loads(re.findall(r"\{[^{}]*\}", r.stderr)[-1])
    return (f"loudnorm=I={lufs}:TP={tp}:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
            f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")


# The source's real range and matrix, per engine. Remotion writes full-range yuvj420p tagged bt470bg, but its pixels
# use the BT.709 matrix (checked against se_bg.png). Manim's x264 path is TV range with swscale's default BT.601
# matrix: confirmed on the first Manim reel (monty_hall/reel, manim 0.21): flat colour cards decode within 2/255 as
# BT.601 and up to 19/255 off as BT.709.
# A "python" reel encodes TV-range BT.709 itself (chaos_pendulum/reel: flat colour cards round-trip within 2/255; BT.601 would be 26/255 off).
SOURCE = {"remotion": ("full", "bt709"), "manim": ("tv", "bt601"), "python": ("tv", "bt709")}


def tv_range(src: Path, engine="remotion") -> Path:
    """Convert to what platforms expect: TV-range BT.709, tagged. accurate_rnd: swscale's default rounding drops a
    BT.601 -> BT.709 conversion by a level of Y and Cr (flat cards 4/255 off; with it, within 2)."""
    rng, mat = SOURCE[engine]
    out = src.with_name(src.stem + "_tv.mp4")
    if not out.exists() or out.stat().st_mtime < src.stat().st_mtime:
        subprocess.run([FF, "-v", "error", "-y", "-i", str(src), "-vf",
                        f"scale=in_range={rng}:in_color_matrix={mat}:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p",
                        "-c:v", "libx264", "-preset", "slow", "-crf", "14", "-profile:v", "high", "-color_range", "tv",
                        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-an", str(out)], check=True)
    return out


def mux(video: Path, wav: Path, out: Path, lufs: float, tp=-1.0, engine="remotion"):
    dur = duration(video)
    video = tv_range(video, engine)
    af = loudnorm(wav, lufs, tp) + ",aresample=48000"
    subprocess.run([FF, "-v", "error", "-y", "-i", str(video), "-i", str(wav), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-bsf:v", BT709,
                    "-af", af, "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-t", f"{dur:.3f}", "-movflags", "+faststart", str(out)],
                   check=True)
    print(out)
    return out


def exports(reel: Path, mode: str, name: str, engine="remotion", trendsync=False):
    b = reel / "build"
    if mode == "draft":
        return [mux(b / "silent_480p.mp4", b / "audio_b.wav", b / "preview_480p.mp4", -14, engine=engine)]
    out = [mux(b / "silent_hd.mp4", b / "audio_b.wav", reel / f"{name}.mp4", -14, engine=engine)]
    if trendsync:
        out.append(mux(b / "silent_hd.mp4", b / "audio_a.wav", reel / f"{name}_trendsync.mp4", -24, -6, engine=engine))
    return out


if __name__ == "__main__":
    reel = Path(sys.argv[1]).resolve()
    cfg = json.loads((reel / "reel.json").read_text())
    exports(reel, sys.argv[2], cfg["name"], cfg.get("engine", "remotion"), cfg.get("trendsync", False))
