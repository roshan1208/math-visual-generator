# SPEC: a new video is a spec, not new code

A video or reel = `script.json` (words, sections, style; unchanged) + `shots.json` (what is on screen, when, from
which template). Only shots marked `"custom"` get new code. Templates and their parameters: `core/SHOT_LIBRARY.md`.
Worked sample: `core/spec_samples/black_hole_reel/shots.json` rebuilds the shipped black_hole reel (picture and sound
both identical, see "Proof" in SHOT_LIBRARY.md).

## shots.json (reel, or a 3D shot spliced into a long video)
```json
{
 "name": "monty_hall_reel", "kind": "reel",            // "reel" (1080x1920) or "shot" (16:9 3D shot: "design": [1920, 1080])
 "look": "felt_arcade",                                 // core/looks/<look>.json, one nobody used (core/looks.py pick)
 "dur": 24.0, "bpm": 120, "beat_source": "own 120 BPM grid",
 "events": [[0.0, "bet"], [2.0, "rules"], [14.5, "reveal"], [21.0, "cta"]],   // every beat; names become variables
 "payoff": "reveal",
 "ranges": {"open": [6.0, 9.0]},                        // -> open0, open1 (switch ramps, camera moves)
 "vars": {"HX": 540, "HY": 900},                        // layout constants
 "hero_props": {}, "remotion_flags": {},                // passed to the hero / Remotion (e.g. {"gl": "angle"})
 "shots": [                                             // layers, drawn in order
  {"template": "hero:<name>", "custom": "three/src/shots/<video>_hero.tsx", "params": {"camera": {...}, "switches": {...}}},
  {"template": "text", "params": {"style": "headline", "text": "STICK OR SWITCH?", "x": 40, "y": 250, "w": 860},
   "in": -1, "out": "rules", "fade": 0.2},
  {"template": "arrow", "params": {"from": ["HX + 60", 360], "to": ["HX", "HY - 1.5 * R"]}, "in": "open0", "out": "open1"}
 ],
 "sound": {"cuts": {...}, "bed": [...], "master": {...}}  // core/reel/score.py; or omit and keep a custom audio.py
}
```
- **Times and positions** take numbers or expressions over event names, range ends (`open0`), `dur`, `vars`, and
  the hero's exports (`R` = black-hole shadow radius). `"in"` defaults to −1, `"out"` to `dur + 1`, `"fade"` to 0.25 s.
- **Positions** are design pixels (1080×1920 for reels). Text styles come from the look; a shot may override one
  field with `"style_over": {"color": ...}` but never sets fonts or palette itself.
- **Camera** curves (`kit/curve.ts`): `{"base": b, "terms": [lin | step | sq | jolt | keys | sine]}`, summed in
  order. A curve is data, so a "fix the camera" round is a JSON edit.
- **Custom**: a hero is the one piece of new code (a tracer, a globe, a phone). Write it in
  `three/src/shots/<video>_*.tsx`, add a 10-line adapter to `three/src/kit/heroes.tsx`, name it in `"custom"`.
  Any layer can also be `"custom"`: then the reel keeps its own `.tsx` (as all reels before 2026-12-15 do).

## Commands
```
python core/looks.py pick                       # free looks that clash with none of the last 3 videos
python core/spec.py <dir> check                 # static gate (beat grid, length, payoff place, frame-0 bet, text size
                                                #   and count, safe band from the layout, templates/looks/customs exist)
python core/spec.py <dir> timeline              # cuts.json + reel.json (comp "spec-shot")
python core/reel/render.py <dir> peek t1 t2 ... # STILLS FIRST: key frames for the user's OK
python core/spec.py <dir> audio                 # build/audio_a.wav + audio_b.wav from "sound"
python core/reel/render.py <dir> draft          # then mux.py draft, preflight, then hd
python core/preflight.py <dir>                  # must pass before the user sees a draft
python core/looks.py claim <look> <video>/reel  # when it ships
```

## Long videos
The narrated Manim body stays a `scene.py` written against `core/base.py` (its helpers are the 2D templates:
`shot`, `hit`, `transition`, `card`/`hud`, `counter`, `win`, `glow`/`lit`). Plan it as `shots.json` with
`"kind": "plan"` rows `{"section", "template", "params"}` so the scene is a transcription, not a design session; 3D
hero shots use `"kind": "shot"` specs rendered by `spec-shot`.
