"""Hook check for a finished reel mp4 (REEL_CARD "Reel v3", Preflight line).

  python core/reel_hook_check.py videos/<name>/reel/<name>_reel.mp4 [--json]
Each check -> (PASS|WARN|FAIL, name, number text). Exit 1 on any FAIL.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from reel.checks import FF, probe  # noqa: E402

# Calibrated 2026-12-18 on planets_gap (PASS ref) vs time_dilation / infinite_hotel (FAIL refs). Mean luma does NOT
# separate them (planets_gap 24, time_dilation 19, infinite_hotel 122: planets_gap is a dark-background frame), so
# brightness is judged on the 95th-percentile luma (the hero's highlights: 139 / 54 / 200). infinite_hotel is bright
# and fails on motion (0.61) instead.
T = dict(motion=(2.0, 0.8), peak_db=(-20.0, -30.0), p95=(120.0, 90.0), contrast=(42.0, 36.0),
         bet_px=(90, 70), loop=2.0, dur=(15.0, 30.0, 35.0))  # (pass_at_least, warn_at_least)
# 2026-12-21: motion / audio / brightness / contrast were calibrated on 3 reels, so they cap at WARN (look, then fix
# or give a reason); a missing loop is WARN (REEL_CARD: loops are a bonus). Length follows REEL_CARD: 15-35 s, and
# over 30 s is WARN (every breakout so far is <= 30 s).


def _soft(lv):
    return "WARN" if lv == "FAIL" else lv


def _frames(vid, ss, n, w=270, h=480):
    raw = subprocess.run([FF, "-v", "error", "-ss", f"{ss}", "-i", str(vid), "-frames:v", str(n), "-vf", f"scale={w}:{h}",
                          "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(float)


def _grade(x, pw):
    return "PASS" if x >= pw[0] else "WARN" if x >= pw[1] else "FAIL"


def _audio_peak_db(vid, t=0.1):
    raw = subprocess.run([FF, "-v", "error", "-i", str(vid), "-t", f"{t}", "-vn", "-ac", "1", "-ar", "48000", "-f", "f32le", "-"],
                         capture_output=True).stdout
    a = np.frombuffer(raw, np.float32)
    return 20 * np.log10(max(float(np.abs(a).max()), 1e-6)) if a.size else -120.0


def _bet_px(d: Path):
    """Largest-first: size of the first text layer live at t=0 from shots.json, or None."""
    if not (d / "shots.json").exists():
        return None
    import spec
    try:
        s, look = spec.load(d / "shots.json")
        v = spec._vars(s)
        for sh in s["shots"]:
            if sh["template"] != "text":
                continue
            a, b = spec._ev(sh.get("in", -1), v), spec._ev(sh.get("out", "dur + 1"), v)
            if a is not None and b is not None and a <= 0 < b:
                q = sh["params"]
                st = {**look["text"].get(q["style"], {}), **q.get("style_over", {})}
                return st.get("size"), len(q["text"].split())
    except Exception:
        return None
    return None


def hook_check(video: Path) -> list[tuple[str, str, str]]:
    video = Path(video)
    r = []
    fr = _frames(video, 0, 30)
    last = _frames(video, max(probe(video)["dur"] - 0.2, 0), 12)
    m = float(np.abs(np.diff(fr[:30], axis=0)).mean()) if len(fr) > 1 else 0.0
    r.append((_soft(_grade(m, T["motion"])), "motion 0-0.5s", f"mean frame diff {m:.2f}/255"))
    pk = _audio_peak_db(video)
    r.append((_soft(_grade(pk, T["peak_db"])), "audio hit <0.1s", f"peak {pk:.1f} dBFS"))
    f0 = fr[0]
    luma, p95, rms = float(f0.mean()), float(np.percentile(f0, 95)), float(f0.std())
    r.append((_soft(_grade(p95, T["p95"])), "frame0 brightness", f"p95 luma {p95:.0f}/255 (mean {luma:.0f})"))
    r.append((_soft(_grade(rms, T["contrast"])), "frame0 contrast", f"RMS contrast {rms:.0f}"))
    bet = _bet_px(video.parent.parent) or _bet_px(video.parent)
    if bet and bet[0]:
        px, words = bet
        lv = _grade(px, T["bet_px"])
        if words > 6:
            lv = "FAIL"
        r.append((lv, "bet text", f"{px}px tall, {words} words (>=90px, <=6 words)"))
    else:
        r.append(("WARN", "bet text", "no shots.json bet layer at t=0; skipped"))
    ld = float(np.abs(last[-1] - f0).mean()) if len(last) else 255.0
    r.append(("PASS" if ld < T["loop"] else "WARN", "last vs frame0", f"mean diff {ld:.2f}/255 (<{T['loop']:.0f})"))
    dur = probe(video)["dur"]
    lo, ok, hi = T["dur"]
    r.append(("PASS" if lo <= dur <= ok else "WARN" if ok < dur <= hi else "FAIL", "length", f"{dur:.1f} s ({lo:.0f}-{ok:.0f}, WARN to {hi:.0f})"))
    return r


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    p = Path(sys.argv[1])
    rows = hook_check(p)
    for lv, ck, msg in rows:
        print(f"{lv:4s} {ck:18s} {msg}")
    sys.exit(1 if any(x[0] == "FAIL" for x in rows) else 0)


if __name__ == "__main__":
    main()
