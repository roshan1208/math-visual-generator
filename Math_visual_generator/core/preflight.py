"""One gate before the user sees anything: runs every automatic check we have and writes one PASS/WARN/FAIL summary.
Build chats show the user nothing (draft, HD, stills excepted) until this ends in PREFLIGHT PASS or every WARN has a
one-line reason in the hand-off.

  python core/preflight.py videos/<name>              long video: qa.py, final_check.py, captions frames, contact sheet
  python core/preflight.py videos/<name>/reel         reel: spec check, format, loudness, onsets, safe zones, verify.py,
                                                      contact sheet at every beat event
  python core/preflight.py <dir> --video X.mp4        check another file (e.g. the 480p draft)
  python core/preflight.py <dir> --out <folder>       write the report elsewhere (default <dir>/build/preflight/)
Writes summary.txt + contact.png (+ captions.png); prints the summary; exit 1 on any FAIL. Look at the sheets:
the checks can't see inside 3D shots or judge taste.
"""
from __future__ import annotations

import argparse
import io
import json
import re
import subprocess
import sys
from contextlib import redirect_stdout
from pathlib import Path

CORE = Path(__file__).resolve().parent
sys.path.insert(0, str(CORE))
from contact_sheet import grab  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

PY = sys.executable
rows: list[tuple[str, str, str]] = []


def add(level: str, check: str, msg: str):
    rows.append((level, check, msg))


def sheet(video: Path, times: list[float], out: Path, w=360, cols=4, crop=None, labels=None):
    frames = []
    for i, t in enumerate(times):
        f = grab(str(video), t, w)
        if crop:
            f = f.crop((0, int(f.height * crop[0]), f.width, int(f.height * crop[1])))
        d = ImageDraw.Draw(f)
        lab = f"{t:5.1f}s" + (f" {labels[i]}" if labels else "")
        d.rectangle([0, 0, 8 + 7 * len(lab), 16], fill="black")
        d.text((4, 2), lab, fill="yellow")
        frames.append(f)
    h = frames[0].height
    s = Image.new("RGB", (cols * w, -(-len(frames) // cols) * h), "black")
    for i, f in enumerate(frames):
        s.paste(f, ((i % cols) * w, (i // cols) * h))
    s.save(out)
    return out


def run_tool(args: list[str], cwd: Path | None = None) -> tuple[int, str]:
    r = subprocess.run([PY, *args], capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=cwd)
    return r.returncode, r.stdout + r.stderr


# ---------------------------------------------------------------- long video
def long_video(d: Path, video: Path, out: Path):
    script = json.loads((d / "script.json").read_text(encoding="utf-8"))
    narr = json.loads((d / "build" / "narration.json").read_text(encoding="utf-8"))
    # qa.py runs on the 2D render (its own frames + text logs)
    import qa
    buf = io.StringIO()
    with redirect_stdout(buf):
        n = qa.run(d, None)
    flags = [l.strip() for l in buf.getvalue().splitlines() if re.match(r"\s*(OVERRUN|STILL|EMPTY|SPARSE|HOOK|CLIP|CAPTION|EDGE|HIT)\b", l)]
    add("PASS" if n == 0 else "WARN", "qa", f"{n} flag(s)" + "".join(f"\n        {f}" for f in flags[:12]))
    # final_check on the finished file
    code, txt = run_tool([str(CORE / "final_check.py"), str(video)])
    for l in txt.splitlines():
        if l.startswith(("FAIL", "WARN")) and "(" not in l[:6]:
            add(l[:4], "final_check", l[5:].strip())
    add("PASS" if code == 0 else "FAIL", "final_check", txt.strip().splitlines()[-1] if txt.strip() else "no output")
    # every spoken number, as the reel path already does (BUILD_CARD: verify.py PASS/FAIL on every spoken number)
    if (d / "verify.py").exists():
        code, txt = run_tool([str(d / "verify.py")], cwd=d)
        vf = [l for l in txt.splitlines() if l.startswith("FAIL")]
        add("PASS" if code == 0 and not vf else "FAIL", "verify.py", f"{len(vf)} fail(s)" + "".join(f"\n        {f}" for f in vf[:8]))
    else:
        add("WARN", "verify.py", "missing: every spoken number needs a check")
    # captions: the frame at the middle of each phrase, bottom band only; captions must sit inside the frame
    # captions change every few words: sample one word in eight across the narration
    words = [w for p in narr["phrases"] for w in p.get("words", [])]
    pick = [(w["start"] + w["end"]) / 2 for w in words[:: max(1, len(words) // 16)]][:16]
    if pick:
        sheet(video, pick, out / "captions.png", w=480, crop=(0.68, 1.0))
        clipped = []
        for t in pick:
            f = grab(str(video), t, 640).convert("L")
            band = f.crop((0, int(f.height * 0.72), f.width, f.height))
            px = band.load()
            edge = sum(1 for y in range(band.height) for x in (0, 1, band.width - 2, band.width - 1) if px[x, y] > 235)
            if edge > band.height * 0.15:
                clipped.append(round(t, 1))
        add("PASS" if not clipped else "FAIL", "captions",
            f"{len(pick)} caption frames -> captions.png" + (f"; bright text touches the frame edge at {clipped}" if clipped else ""))
    # contact sheet: section starts (+ the first 45 s every 5 s, where viewers decide)
    secs = [round(p["start"] + 0.6, 2) for p in narr["phrases"]]        # one phrase = one section
    times = sorted(set([float(t) for t in range(1, 46, 5)] + secs[:20]))
    sheet(video, times, out / "contact.png", w=360)
    add("INFO", "contact", f"{len(times)} frames -> contact.png (open it)")
    shots = script.get("shots3d", [])
    if shots:
        add("INFO", "3d", f"{len(shots)} 3D shot(s): qa can't see inside them; check them on contact.png")


# ---------------------------------------------------------------- reel
def reel(d: Path, video: Path | None, out: Path):
    from reel import checks
    cfg = json.loads((d / "reel.json").read_text(encoding="utf-8"))
    name = cfg["name"]
    if (d / "shots.json").exists():
        import spec
        buf = io.StringIO()
        with redirect_stdout(buf):
            ok = spec.check(d)
        for l in buf.getvalue().splitlines():
            if l[:4] in ("FAIL", "WARN"):
                add(l[:4], "spec", l[5:])
        add("PASS" if ok else "FAIL", "spec", "static spec gate")
    video = video or next((p for p in (d / f"{name}.mp4", d / "build" / "preview_480p.mp4") if p.exists()), None)
    if not video:
        add("FAIL", "video", f"no {name}.mp4 or build/preview_480p.mp4 yet")
        return
    hd = checks.probe(video)["w"] == 1080
    buf = io.StringIO()
    with redirect_stdout(buf):
        checks.check_format(video, *((1080, 1920) if hd else (540, 960)), lo=15.0, hi=35.0)
        checks.check_loudness(video, -14.0)
        if (d / "cuts.json").exists() and (d / "build" / "audio_a.wav").exists():
            checks.check_onsets(d / "build" / "audio_a.wav", json.loads((d / "cuts.json").read_text())["cuts"], roll=0.5)
        # reel.json "safe_scenery": [[y0, y1], ...] right-strip bands where scenery is meant to run off the edge (as verify.py's check_safe)
        # reel.json "safe_floor": [[t0, t1], ...] windows where the top/bottom bands hold only scenery (verify.py's check_safe floor=);
        # optional, off by default (e.g. australia_moon: a full-bleed globe; its verify.py checks every overlay's position instead)
        rj = d / "reel.json"
        rc = json.loads(rj.read_text()) if rj.exists() else {}
        checks.check_safe(video, scenery=[tuple(b) for b in rc.get("safe_scenery", [])], floor=[tuple(b) for b in rc.get("safe_floor", [])])
    for l in buf.getvalue().splitlines():
        if l.startswith(("PASS", "FAIL")):
            add(l[:4], "kit", l[5:])
    if (d / "verify.py").exists():
        code, txt = run_tool([str(d / "verify.py")], cwd=d)
        fails = [l for l in txt.splitlines() if l.startswith("FAIL")]
        add("PASS" if code == 0 and not fails else "FAIL", "verify.py", f"{len(fails)} fail(s)" + "".join(f"\n        {f}" for f in fails[:8]))
    from reel_hook_check import hook_check
    for lv, ck, msg in hook_check(video):
        add(lv, "hook", f"{ck}: {msg}")
    ev = json.loads((d / "cuts.json").read_text()) if (d / "cuts.json").exists() else None
    times = [min(t + 0.3, cfg["dur"] - 0.1) for t in ev["cuts"]] if ev else [cfg["dur"] * k / 12 for k in range(12)]
    sheet(video, [0.0] + times, out / "contact.png", w=270, cols=7, labels=["frame0"] + (ev.get("kinds", [""] * len(times)) if ev else [""] * len(times)))
    add("INFO", "contact", f"frame 0 + {len(times)} beat frames -> contact.png (open it)")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("dir")
    ap.add_argument("--video")
    ap.add_argument("--out")
    a = ap.parse_args()
    d = Path(a.dir).resolve()
    out = Path(a.out).resolve() if a.out else d / "build" / "preflight"
    out.mkdir(parents=True, exist_ok=True)
    video = Path(a.video).resolve() if a.video else None
    if (d / "reel.json").exists():
        reel(d, video, out)
    else:
        script = json.loads((d / "script.json").read_text(encoding="utf-8"))
        long_video(d, video or d / script["output"], out)
    worst = "FAIL" if any(r[0] == "FAIL" for r in rows) else "WARN" if any(r[0] == "WARN" for r in rows) else "PASS"
    text = "\n".join(f"{lv:4s} {ck:12s} {msg}" for lv, ck, msg in rows) + f"\n\nPREFLIGHT {worst}  ({out})\n"
    (out / "summary.txt").write_text(text, encoding="utf-8")
    print(text)
    sys.exit(1 if worst == "FAIL" else 0)


if __name__ == "__main__":
    main()
