"""Spec-driven reels and 3D shots (format: core/SPEC.md). A new reel is shots.json (+ the script/plan), not new code.

  python core/spec.py <dir> check      static gate: beat grid, length, payoff place, frame-0 bet, text size/count,
                                       safe zones from the layout, looks + templates exist, custom parts named
  python core/spec.py <dir> timeline   cuts.json (the kit's beat file) + reel.json (render config) from shots.json
  python core/spec.py <dir> audio      build/audio_a.wav + audio_b.wav from the "sound" score (core/reel/score.py)
then as usual: core/reel/render.py <dir> peek|draft|hd, core/reel/mux.py, core/preflight.py <dir>.
"""
from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path

CORE = Path(__file__).resolve().parent
LOOKS = CORE / "looks"
ROOT = CORE.parent
TEMPLATES = {"text", "arrow", "note", "pin"}          # three/src/kit/SpecShot.tsx
HEROES = {"paper_tube_reel", "bullet_drop_reel", "galton_board_reel", "black_hole_disk","sunlight_reel", "magenta_reel", "bayes_positive", "monty_doors", "tv4k_reel", "orange_stack", "coin_rotation", "water_ball", "saturn_float", "antipodes_reel", "iss_falling", "moving_sofa_reel", "pizza_size_reel", "point_nine_reel", "minus_twelfth_reel", "benford_reel", "jump_space_reel", "betelgeuse_suns_reel", "australia_moon_reel", "moon_orbit_sun_reel", "all_gold_reel", "penny_double_reel", "plane_treadmill_reel", "none"}                   # three/src/kit/heroes.tsx
SAFE = {"top": 220, "bottom": 1500, "right": 940}      # 1080x1920: top 220, bottom 420, right 140 px stay clear


def load(path: Path) -> tuple[dict, dict]:
    spec = json.loads(Path(path).read_text(encoding="utf-8"))
    look = json.loads((LOOKS / f"{spec['look']}.json").read_text(encoding="utf-8"))
    frame = Path(path).with_name("frame.json")          # the signature frame (REEL_CARD), drawn by three/src/kit/frame.tsx
    if frame.exists():
        spec["frame"] = json.loads(frame.read_text(encoding="utf-8"))
    return spec, look


def _vars(spec):
    v = {"dur": spec["dur"], **spec.get("vars", {}), **{k: t for t, k in spec["events"]}}
    for name, (a, b) in spec.get("ranges", {}).items():
        v[f"{name}0"], v[f"{name}1"] = a, b
    return v


def _ev(x, v):
    """A spec number/expression; None when it needs a hero var (R...) only known at render time."""
    if isinstance(x, (int, float)):
        return float(x)
    try:
        return float(eval(x, {"__builtins__": {}}, dict(v)))
    except NameError:
        return None


def check(d: Path) -> bool:
    spec, look = load(d / "shots.json")
    v, ok = _vars(spec), [True]
    res = []

    def say(level, msg):
        res.append(f"{level:4s} {msg}")
        if level == "FAIL":
            ok[0] = False

    dur, beat = spec["dur"], 60.0 / spec.get("bpm", 120.0)
    reel = spec.get("kind", "reel") == "reel"
    if reel:
        say("PASS" if 15 <= dur <= 35 else "FAIL", f"length {dur:.1f} s (reels 15-35 s)")
    off = [t for t, _ in spec["events"] if abs(t / (beat / 2) - round(t / (beat / 2))) > 1e-6]
    say("PASS" if not off else "FAIL", "events on the half-beat grid" + (f"; off: {off}" if off else ""))
    if spec.get("payoff"):
        p = v[spec["payoff"]] / dur
        say("PASS" if 0.57 <= p <= 0.82 else "WARN", f"payoff '{spec['payoff']}' at {p:.0%} (card: ~60-80%)")
    else:
        say("FAIL", 'no "payoff" event named')
    heroes = [s for s in spec["shots"] if s["template"].startswith("hero:")]
    for s in heroes:
        name = s["template"][5:]
        say("PASS" if name in HEROES else "FAIL", f"hero {name} " + ("registered" if name in HEROES else "not in kit/heroes.tsx"))
        if name != "none":
            c = s.get("custom")
            say("PASS" if c and (ROOT / c).exists() else "FAIL", f"custom hero code named: {c}")
    texts = []
    for i, s in enumerate(spec["shots"]):
        t = s["template"]
        if t.startswith("hero:"):
            continue
        if t not in TEMPLATES:
            say("FAIL", f"layer {i}: unknown template {t}")
            continue
        a, b = _ev(s.get("in", -1), v), _ev(s.get("out", "dur + 1"), v)
        q = s["params"]
        if t == "text":
            st = {**look["text"].get(q["style"], {}), **q.get("style_over", {})}
            if not st:
                say("FAIL", f"layer {i}: look '{spec['look']}' has no text style {q['style']}")
                continue
            texts.append((a, b, i, q["text"]))
            if reel and st["size"] < 42:
                say("FAIL", f"layer {i}: text {st['size']} px < 42 px")
            x, y, w = _ev(q.get("x", 40), v), _ev(q.get("y"), v), _ev(q.get("w", 860), v)
            if None in (x, y, w):
                say("INFO", f"layer {i}: position uses hero vars; checked on frames by preflight")
                continue
            per = max(1, int(w / (0.55 * st["size"])))
            rows = sum(max(1, math.ceil(len(l) / per)) for l in q["text"].split("\n"))
            bot = y + rows * st["size"] * st.get("lineHeight", 1.2)
            if reel and (y < SAFE["top"] or bot > SAFE["bottom"] or x + w > SAFE["right"]):
                say("FAIL", f"layer {i} '{q['text'][:30]}' box y {y:.0f}-{bot:.0f}, x to {x + w:.0f} leaves the safe band")
    fr = spec.get("frame")
    if reel and fr:
        # the signature frame (frame.json): its header, counter and chips are text items too; the question is the frame-0 bet
        q0 = fr["question"] if "question" in fr else fr["header"][0][1]
        texts.append((fr.get("in", -1), fr.get("out", dur + 1), None, q0.replace("\n", " ").replace("*", "")))
        if fr.get("counter"):
            texts.append((fr["counter"].get("in", -1), fr["counter"].get("out", dur + 1), None, fr["counter"]["label"]))
        for c in (fr["chips"] if isinstance(fr.get("chips"), list) else [fr["chips"]] if fr.get("chips") else []):
            spans, a = [], c["in"]
            for h0, h1 in sorted(c.get("hide", [])):
                spans.append((a, h0)); a = h1
            spans.append((a, c.get("out", dur + 1)))
            texts += [(a, b, None, " ".join(c["items"])) for a, b in spans]
    if reel:
        worst = max((sum(1 for a, b, *_ in texts if a + 0.25 <= t < b - 0.25) for t in [k / 20 for k in range(int(dur * 20))]), default=0)
        say("PASS" if worst <= 3 else "FAIL", f"at most {worst} text items at once (card: <= 3)")
        first = [x for x in texts if x[0] <= 0 < x[1]]
        words = len(re.findall(r"\d+(?:[.,]\d+)*(?:-\w+)*|\w+(?:['’]\w+)?(?:-\w+)*", first[0][3])) if first else 0   # "1.3", "1,300,000", "12-inch", "MOON'S" are one word
        cap = 6 if fr else 5                               # the signature frame's question: 3-6 words (REEL_CARD)
        say("PASS" if first and words <= cap else "FAIL", f"frame-0 bet on screen ({words} words, card: <= {cap})" if first else "no text at frame 0")
    if reel and "sound" not in spec and not (d / "audio.py").exists():
        say("FAIL", 'no "sound" score and no custom audio.py')
    print("\n".join(res))
    print("SPEC OK" if ok[0] else "SPEC FAIL")
    return ok[0]


def timeline(d: Path):
    sys.path.insert(0, str(CORE))
    from reel.beats import write_cuts
    spec, _ = load(d / "shots.json")
    write_cuts(d / "cuts.json", [t for t, _ in spec["events"]], spec.get("beat_source", f"own {spec.get('bpm', 120):g} BPM grid"),
               bpm=spec.get("bpm", 120.0), kinds=[k for _, k in spec["events"]])
    cfg = {"name": spec["name"], "engine": "remotion", "comp": "spec-shot", "dur": spec["dur"], "spec": "shots.json",
           "props": spec.get("hero_props", {}), "remotion_flags": spec.get("remotion_flags", {})}
    if spec.get("safe_scenery"):
        cfg["safe_scenery"] = spec["safe_scenery"]       # right-strip scenery bands for the safe-zone check (core/preflight.py)
    if spec.get("safe_floor"):
        cfg["safe_floor"] = spec["safe_floor"]           # time windows where top/bottom bands hold only scenery (core/preflight.py)
    (d / "reel.json").write_text(json.dumps(cfg, indent=1) + "\n", encoding="utf-8")
    for t, k in spec["events"]:
        print(f"{t:5.1f} s  {k}")


def audio(d: Path):
    sys.path.insert(0, str(CORE))
    from reel import score
    spec, _ = load(d / "shots.json")
    score.render(spec, d / "build")


def main():
    d, cmd = Path(sys.argv[1]).resolve(), sys.argv[2]
    if cmd == "check":
        sys.exit(0 if check(d) else 1)
    {"timeline": timeline, "audio": audio}[cmd](d)


if __name__ == "__main__":
    main()
