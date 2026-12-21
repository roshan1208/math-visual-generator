"""Finish: fitted music + polished voice riding over it + procedural SFX,
a bloom / vignette / grain grade, then word-highlight captions on top.

Usage: python core/finish.py <video_dir> [silent.mp4] [out.mp4]
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = BUILD = None  # set from the video folder in main()
SR = 48000

# Pitched SFX use names from a major pentatonic; script.json "key_shift" (semitones
# from G) moves them into the track's key.
NOTE_G = {"D5": 587.33, "G5": 783.99, "A5": 880.0, "B5": 987.77, "D6": 1174.66, "E6": 1318.51, "G6": 1567.98}
NOTE_HZ = dict(NOTE_G)


def ffmpeg() -> str:
    import imageio_ffmpeg

    return imageio_ffmpeg.get_ffmpeg_exe()


def decode_stereo(path: Path) -> np.ndarray:
    raw = subprocess.run([ffmpeg(), "-v", "error", "-i", str(path), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


# ---------- music ----------
def edit_music(cfg: dict) -> np.ndarray:
    """Re-arrange whole 8-bar phrases; 30 ms equal-power crossfades at cuts."""
    src = decode_stereo((HERE / cfg["music"]).resolve())
    end = cfg["end"]
    out = np.zeros((int((end + 1) * SR), 2), np.float32)
    xf = int(0.03 * SR)
    ramp = np.sin(np.linspace(0, np.pi / 2, xf))[:, None]
    for e in cfg["music_edits"]:
        if e["src"] < -0.05 or e["src"] + e["dur"] > len(src) / SR + 0.05:
            print(f"WARNING: music edit {e} reaches outside the track (0–{len(src) / SR:.1f}s): silence there; "
                  f"add a loop to that song part or shorten it")
        s0 = int(e["src"] * SR) - xf // 2
        d0 = int(e["dst"] * SR) - xf // 2
        n = int(e["dur"] * SR) + xf
        if s0 < 0:  # the very start: no fade-in needed
            d0 -= s0
            n += s0
            s0 = 0
        seg = src[s0 : s0 + n].copy()
        if e["dst"] > 0:
            seg[:xf] *= ramp
        seg[-xf:] *= ramp[::-1]
        d0 = max(d0, 0)
        out[d0 : d0 + len(seg)] += seg[: len(out) - d0]
    out[: int(0.03 * SR)] *= np.linspace(0, 1, int(0.03 * SR))[:, None]  # the cold open starts mid-intro
    f0, f1 = cfg["music_fade"]
    t = np.arange(len(out)) / SR
    gain = np.clip((f1 - t) / (f1 - f0), 0, 1) ** 1.5
    out *= gain[:, None]
    return out[: int(end * SR)]


def polish_voice(voice: np.ndarray) -> np.ndarray:
    """Warmth + gentle compression, then a small room so the voice sits in
    the mix instead of floating dry on top of it."""
    raw_path = BUILD / "voice_raw.wav"
    sf.write(raw_path, voice, SR)
    af = ("highpass=f=75,equalizer=f=200:t=q:w=1.0:g=2.5,equalizer=f=3000:t=q:w=1.4:g=-1.5,"
          "equalizer=f=7500:t=q:w=1.0:g=-2,acompressor=threshold=0.1:ratio=2.5:attack=6:release=120:makeup=1.5")
    raw = subprocess.run([ffmpeg(), "-v", "error", "-i", str(raw_path), "-af", af, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    dry = np.frombuffer(raw, np.float32).copy()[: len(voice)]
    from scipy.signal import fftconvolve

    n = int(0.35 * SR)
    t = np.arange(n) / SR
    ir = lowpass(np.random.default_rng(11).standard_normal(n), 6) * np.exp(-t / 0.07)
    ir[: int(0.012 * SR)] = 0  # 12 ms pre-delay
    wet = fftconvolve(dry, ir)[: len(dry)]
    wet *= 10 ** (-17 / 20) * np.sqrt((dry ** 2).mean()) / (np.sqrt((wet ** 2).mean()) + 1e-12)
    return (dry + wet).astype(np.float32)


def balance(voice: np.ndarray, music: np.ndarray, duck_db: float = -15.0) -> tuple[np.ndarray, np.ndarray]:
    """Voice to a fixed speech level; music rides ~15 dB under it while she
    speaks and comes back up in the gaps (the drop, the suspense pause)."""
    hop = 480
    n = min(len(voice), len(music))
    voice, music = voice[:n], music[:n]
    frames = voice[: n // hop * hop].reshape(-1, hop)
    rms = np.sqrt((frames ** 2).mean(1))
    speaking = rms > 0.01
    voice = voice * (0.1 / np.sqrt((frames[speaking] ** 2).mean()))  # speech RMS ≈ −20 dBFS
    # Attack ~120 ms, release ~450 ms, then hold the duck through short pauses.
    act = speaking.astype(float)
    sm = np.zeros_like(act)
    for i in range(1, len(act)):
        k = 0.17 if act[i] > sm[i - 1] else 0.022
        sm[i] = sm[i - 1] + k * (act[i] - sm[i - 1])
    gain_db = duck_db * np.clip(sm * 1.4, 0, 1)  # script.json "mix": {"duck_db": ...} per video
    gain = np.repeat(10 ** (gain_db / 20), hop)
    gain = np.pad(gain, (0, n - len(gain)), mode="edge")
    music_rms = np.sqrt((music ** 2).mean())
    music = music * (0.16 / music_rms) * gain[:, None]  # bed ≈ −16 dBFS when undocked
    return voice, music


# ---------- sfx primitives ----------
def env(n, attack, decay):
    t = np.arange(n) / SR
    return np.minimum(t / attack, 1.0) * np.exp(-t / decay)


def lowpass(x, w):
    return np.convolve(x, np.ones(w) / w, mode="same")


def norm(x):
    p = np.abs(x).max()
    return x / p if p > 0 else x


def tick(note="G5", soft=False):
    n = int(0.35 * SR)
    t = np.arange(n) / SR
    f = NOTE_HZ[note]
    tone = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 30)
    knock = lowpass(np.random.default_rng(3).standard_normal(n), 12) * np.exp(-t * 220)
    return norm(tone * env(n, 0.002, 0.09) + 0.25 * knock) * (0.09 if soft else 0.14)


def click():
    n = int(0.06 * SR)
    t = np.arange(n) / SR
    body = np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 120) + lowpass(np.random.default_rng(5).standard_normal(n), 4) * np.exp(-t * 300)
    return norm(body) * 0.12


def pop():
    n = int(0.25 * SR)
    t = np.arange(n) / SR
    freq = 180 * np.exp(-t * 22) + 60
    return norm(np.sin(2 * np.pi * np.cumsum(freq) / SR) * env(n, 0.003, 0.06)) * 0.26


def whoosh(dur=0.7):
    n = int(dur * SR)
    t = np.arange(n) / SR
    raw = np.random.default_rng(9).standard_normal(n)
    body = lowpass(raw, 220) + 0.35 * (lowpass(raw, 60) - lowpass(raw, 300)) * (t / dur)
    p = t / dur
    e = np.where(p < 0.65, np.sin(np.pi * p / 1.3) ** 2, np.cos(np.pi * (p - 0.65) / 0.7) ** 2)
    return norm(body) * e * 0.2


def riser(dur=2.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    noise = lowpass(np.random.default_rng(4).standard_normal(n), 90)
    f = 196.0 * 4 ** ((t / dur) ** 2)  # G3 → G5
    sweep = np.sin(2 * np.pi * np.cumsum(f) / SR)
    return norm(0.6 * noise + 0.4 * sweep) * (t / dur) ** 2.2 * 0.22


def impact(big=False):
    n = int((1.8 if big else 0.9) * SR)
    t = np.arange(n) / SR
    sub = np.sin(2 * np.pi * np.cumsum(50 + 60 * np.exp(-t * 14)) / SR) * env(n, 0.002, 0.4 if big else 0.2)
    shimmer = sum(np.sin(2 * np.pi * NOTE_HZ[k] * t) / (i + 1) for i, k in enumerate(("G5", "D6", "G6")))
    shimmer = shimmer * env(n, 0.01, 0.6 if big else 0.25)
    return norm(norm(sub) + (0.35 if big else 0.18) * norm(shimmer)) * (0.42 if big else 0.3)


def chime(note="D6"):
    n = int(1.4 * SR)
    t = np.arange(n) / SR
    f = NOTE_HZ[note]
    out = sum(np.sin(2 * np.pi * f * m * t) * np.exp(-t * (3 + 2.5 * m)) / m for m in (1, 2, 3))
    return norm(out) * env(n, 0.003, 10) * 0.17


def glass_slice(note="G5", dur=0.85):
    """A beam slicing glass: a bright, airy swish across dur, then a clear glassy ring on the note (screen_yellow)."""
    n = int((dur + 1.3) * SR)
    t = np.arange(n) / SR
    raw = np.random.default_rng(31).standard_normal(n)
    air = raw - lowpass(raw, 5)  # high-passed hiss
    p = np.clip(t / dur, 0, 1)
    swish = air * np.where(t < dur, np.sin(np.pi * p) ** 2, 0.0)
    f = NOTE_HZ[note]
    t1 = np.clip(t - dur * 0.35, 0, None)
    ring = sum(np.sin(2 * np.pi * f * m * t1) * np.exp(-t1 * (2.2 + 2.0 * m)) / m for m in (1, 2.76, 5.4)) * (t >= dur * 0.35)
    return norm(0.22 * norm(swish) + norm(ring)) * 0.13


def flick(seed=0, gain=1.0):
    """One card snapping: a 20 ms band-limited noise tick."""
    n = int(0.05 * SR)
    t = np.arange(n) / SR
    raw = np.random.default_rng(100 + seed).standard_normal(n)
    band = lowpass(raw, 3) - lowpass(raw, 14)
    return norm(band * np.exp(-t * 160)) * 0.11 * gain


def riffle(dur=0.8):
    """A riffle shuffle: ~30 flicks, dense in the middle, softer at the ends."""
    n = int((dur + 0.06) * SR)
    out = np.zeros(n)
    rng = np.random.default_rng(21)
    k = 30
    times = np.sort(dur * (0.5 - 0.5 * np.cos(np.pi * np.linspace(0.02, 0.98, k)) + rng.normal(0, 0.006, k)))
    for i, tt in enumerate(np.clip(times, 0, dur)):
        f = flick(i, 0.6 + 0.4 * np.sin(np.pi * tt / dur))
        s = int(tt * SR)
        out[s : s + len(f)] += f[: n - s]
    return out


def thud():
    """A card stack set down on felt: soft low body, no click."""
    n = int(0.3 * SR)
    t = np.arange(n) / SR
    body = np.sin(2 * np.pi * np.cumsum(70 + 50 * np.exp(-t * 30)) / SR) * env(n, 0.003, 0.07)
    brush = lowpass(np.random.default_rng(8).standard_normal(n), 30) * np.exp(-t * 40)
    return norm(body + 0.3 * brush) * 0.22


def build_sfx(events: list[dict], end: float) -> np.ndarray:
    track = np.zeros(int((end + 2) * SR))
    for ev in events:
        k = ev["kind"]
        clip = {
            "tick": lambda: tick(ev.get("note", "G5"), ev.get("soft", False)),
            "click": click, "pop": pop, "whoosh": whoosh,
            "slice": lambda: glass_slice(ev.get("note", "G5"), ev.get("dur", 0.85)),
            "riser": lambda: riser(max(0.3, ev.get("dur", 2.0))) * ev.get("gain", 1.0),   # gain: optional per-event trim
            "impact": lambda: impact(ev.get("big", False)),
            "chime": lambda: chime(ev.get("note", "D6")),
            "flick": lambda: flick(int(ev["t"] * 100) % 97), "riffle": lambda: riffle(ev.get("dur", 0.8)), "thud": thud,
        }[k]()
        at = ev["t"] - (0.45 if k == "whoosh" else 0.0)  # whooshes peak on their event
        s = max(0, int(at * SR))
        e = min(len(track), s + len(clip))
        track[s:e] += clip[: e - s]
    return track[: int(end * SR)]


def video_size(path: Path) -> tuple[int, int]:
    info = subprocess.run([ffmpeg(), "-i", str(path)], capture_output=True, text=True).stderr
    w, h = re.search(r"Video:.*?(\d{3,5})x(\d{3,5})", info).groups()
    return int(w), int(h)


def main():
    global HERE, BUILD
    import shutil

    HERE = Path(sys.argv[1]).resolve()
    BUILD = HERE / "build"
    script = json.loads((HERE / "script.json").read_text(encoding="utf-8"))
    shift = 2 ** (script.get("key_shift", 0) / 12)
    NOTE_HZ.update({k: v * shift for k, v in NOTE_G.items()})
    silent = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else BUILD / "render" / "silent.mp4"
    out = Path(sys.argv[3]).resolve() if len(sys.argv) > 3 else HERE / script["output"]
    cfg = json.loads((BUILD / "narration.json").read_text(encoding="utf-8"))  # the solved timeline
    end = cfg["end"]
    events = json.loads((BUILD / "events.json").read_text(encoding="utf-8"))["events"]
    fonts = BUILD / "fonts"
    fonts.mkdir(exist_ok=True)
    for ff in script.get("caption_font_files", ["C:/Windows/Fonts/seguisb.ttf"]):
        if not (fonts / Path(ff).name).exists():
            shutil.copy(ff, fonts / Path(ff).name)
    music = edit_music(cfg)
    voice, _ = sf.read(BUILD / "narration.wav", dtype="float32")
    voice, music = balance(polish_voice(voice), music, script.get("mix", {}).get("duck_db", -15.0))
    music = music * 10 ** (script.get("mix", {}).get("music_db", 0.0) / 20)  # whole-bed trim, speech and gaps alike
    if cfg.get("music_levels"):  # music only where the story wants it: ramp between per-part levels
        t = np.arange(len(music)) / SR
        g = np.full(len(music), cfg["music_levels"][0][1], np.float32)
        prev = g[0]
        for c, lv, ramp in cfg["music_levels"]:
            a = np.clip((t - c) / max(ramp, 1e-3), 0, 1)
            g = np.where(t >= c, prev + (lv - prev) * a, g)
            prev = lv
        music = music * g[:, None]
    sf.write(BUILD / "music_edit.wav", music, SR)
    sf.write(BUILD / "voice_lev.wav", voice, SR)
    sfx = build_sfx(events, end)
    sf.write(BUILD / "sfx.wav", np.stack([sfx, sfx], 1).astype(np.float32), SR)

    w, h = video_size(silent)
    # Native 4K: blur the glow at the HD size so the bloom looks the same; give the encoder 4K bitrate;
    # captions.ass is laid out at 1920x1080, so libass must scale its outlines and shadows with the fonts.
    gw, gh = (w * 1080 // h // 4, 270) if h > 1080 else (w // 4, h // 4)
    rate = ["-maxrate", "45M", "-bufsize", "90M"] if h > 1080 else ["-maxrate", "12M", "-bufsize", "24M"]
    subs = "captions.ass"
    if h > 1080:
        ass = (BUILD / "captions.ass").read_text(encoding="utf-8")
        if "ScaledBorderAndShadow" not in ass:
            ass = ass.replace("WrapStyle:", "ScaledBorderAndShadow: yes\nWrapStyle:", 1)
        (BUILD / "captions_4k.ass").write_text(ass, encoding="utf-8")
        subs = "captions_4k.ass"
    gr = {"bloom": 0.55, "threshold": 0.38, "vignette": 0.5, "grain": 4, "eq": ""}
    gr.update(script.get("grade", {}))
    eq = f"{gr['eq']}," if gr["eq"] else ""
    # Voice/music balance is done in numpy (balance()); SFX ride on top.
    fc = (
        "[1:a]aformat=channel_layouts=stereo[md];"
        "[2:a]aformat=channel_layouts=stereo[v];"
        "[3:a]volume=1.0[s];"
        # Single-pass loudnorm can overshoot its TP target (fourier_draw peaked at +0.6 dBFS, lagrange_points
        # at +0.1), so a plain limiter after it holds the peak under -1.5 dBFS before the AAC encode.
        "[md][v][s]amix=inputs=3:normalize=0,alimiter=limit=0.95,loudnorm=I=-14:TP=-1.5:LRA=11,"
        "alimiter=limit=0.68:level=0[a];"  # samples ≤ −3.3 dBFS: true (inter-sample) peaks after AAC run ~2–3 dB higher (sunlight_age: −2.0 sample, 0.0 true)
        # Grade: bloom from highlights only, gentle vignette, fine moving grain.
        "[0:v]format=gbrp,split[base][hi];"  # blend in RGB: YUV screen-blend shifts hue
        f"[hi]curves=all='0/0 {gr['threshold']}/0 1/1',scale={gw}:{gh},gblur=sigma=7,scale={w}:{h}[glow];"
        f"[base][glow]blend=all_mode=screen:all_opacity={gr['bloom']},vignette=angle={gr['vignette']},{eq}format=yuv420p,"
        f"noise=c0s={gr['grain']}:c0f=t+u,"
        # Captions last, so the bloom and grain don't touch them.
        f"subtitles={subs}:fontsdir=fonts[vout]"
    )
    cmd = [
        ffmpeg(), "-y", "-v", "error", "-i", str(silent.resolve()),
        "-i", str(BUILD / "music_edit.wav"), "-i", str(BUILD / "voice_lev.wav"), "-i", str(BUILD / "sfx.wav"),
        "-filter_complex", fc, "-map", "[vout]", "-map", "[a]",
        "-c:v", "libx264", "-preset", "medium", "-crf", "16", *rate, "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "256k", "-ar", str(SR), "-t", f"{end:.3f}", "-movflags", "+faststart", str(out.resolve()),
    ]
    subprocess.run(cmd, check=True, cwd=BUILD)  # subtitles= wants a relative path on Windows
    print("wrote", out)


if __name__ == "__main__":
    main()
