# SHOT_LIBRARY: reusable shots and parts

Pick parts from here before writing code. A part used in a spec costs a JSON line; one written in a `scene.py` or
`.tsx` costs a design session. Format: `core/SPEC.md`. Preview stills are in `core/shot_library/`. They are
gitignored; to regenerate them, run the command under "Previews" at the bottom.
Survey (2026-12-15): `three/src/shots/` (8 reels, 9 `*_common.tsx`), `core/`, `core/reel/`, and the scene files of
magenta, einstein_tile, antipodes and screen_yellow.

## A. Templates (parameterized; a spec names them)
| # | Template | Was re-written in | Parameters | File | Preview |
|---|---|---|---|---|---|
| 1 | **text**: headline, sub-line, CTA | 8 of 9 reel `.tsx` (26 hand-styled text components) | `style` (look's headline/subline/cta), `text` (`\n` = line break), `x y w align`, `in out fade`, `style_over` | `three/src/kit/text.tsx` `TextBlock` | `kit_text.png`, `bh_00.50.png` |
| 2 | **arrow** callout | 7 shot files with svg/polygon callouts | `from to` (design px or expressions), colour/width/head from the look | `kit/text.tsx` `Arrow` | `bh_06.00.png` |
| 3 | **note**, the corner caveat ("NOT TO SCALE") | 7 `*_common.tsx` copies of `Note` | `lines`, `color`, font from the look; top-right | `kit/text.tsx` `CornerNote` | `kit_text.png` |
| 4 | **pin**, a label with a leader tick | `Pin` ×3, plus lib `Tags` | `screen [x,y]` or a 3D point via `pinAt(at, cam)`; `text sub side` | `kit/text.tsx` `PinLabel` | `kit_text.png` |
| 5 | **camera curve** | `camAt` ×7 (orbit, drift, push, jolt) | `{"base", "terms": [lin, step, sq, jolt, keys, sine]}` per channel (az, el/th, r/dist, fov) | `kit/curve.ts` | `bh_*.png` (the whole move) |
| 6 | **backdrop** loader + `scene.background` | `useBg`/`SceneBg` ×6 (identical except the file name) | `useStaticTex(file, srgb)`, `<SceneBg tex fog fogFar>` | `kit/backdrop.tsx` | (any 3D shot) |
| 7 | **beat timeline**: events → cuts.json + picture clock | every reel `timeline.py` (13) | `events`, `bpm`, `ranges`, `payoff` in shots.json | `core/spec.py timeline` | `bh_sheet.png` |
| 8 | **sound score**: cut layer per event kind + bed + master | every reel `audio.py` (13 `cut_layer`, 10 `bed`) | `"sound": {"cuts", "bed", "master"}`; voices from `reel/synth.py` + `reel/sfx.py` | `core/reel/score.py`, `core/reel/sfx.py` (`hit0 glass tape_stop drop_hit drone`) | (audio) |
| 9 | **counter** (Manim) | 13 scene files | `t0 t1 v0 v1 pos size color fmt fade t_out end_color glow log font` | `core/base.py` `BaseScene.counter` | `counter.png` |

The hero is the custom part. `kit/heroes.tsx` maps spec params onto custom components. It holds `black_hole_disk`
(the proof-shot tracer) and `none` (a plain backdrop). Add one adapter per new hero.

## B. Already-shared parts (use them, don't copy them)
| Part | Parameters | File |
|---|---|---|
| Narration cues: `cue()`, `self.till()`, `w(section, word)` | word, k, section | `core/base.py`, `three/src/lib.tsx` |
| 2D camera: `shot`, `wide`, `punch`, `shake`, `pin`, `screen` | t, focus, zoom, dur | `core/base.py` |
| Hits and transitions: `hit` (sparks, ring, flash), `transition` (wipe, shutter, iris, dip) | t, at, colour, power | `core/base.py` |
| Readouts: `card`, `hud`, `win`, `timed` | mob, t_in, t_out, fade | `core/base.py` |
| Light and depth: `glow`, `lit`, `grounded`, `shadow`, `soft_halo`, `with_glow` | colour, reach, strength | `core/base.py` |
| Fast drawing: `glyphs`, `redraw`, `segments` | | `core/base.py` |
| 3D: `orbitCam`, `Rig`, `project`, `Glow`, `fresnelMat`, `Stars`, `Tags`, `line` | | `three/src/lib.tsx` |
| Sound voices: `kick snare tick pluck bell pad riser sub_drop air whoosh reverb` | | `core/reel/synth.py` |
| Long-video SFX: `tick click pop whoosh riser impact chime glass_slice flick riffle thud` | | `core/finish.py` |
| Grade: bloom, vignette, grain, eq per video | `script.json` `grade` | `core/finish.py` |
| Captions styles (10) | `identity.py` `CAPTIONS` | `core/identity.py` |

## C. Looks (`core/looks/*.json`, preview `looks.png`)
Each look sets the palette (bg, main, accent, dim), light (kind, key, rim, env, shadows), grade, text styles for
templates 1–4, sound (BPM, key, palette, music style) and identity axes (palette, fonts, captions, voice, grade) for
`identity.py`.
- Presets: `event_horizon` (used: black_hole reel), `paper_lab`, `felt_arcade`, `ember_forge`, `slate_signal`,
  `plum_velvet`.
- `python core/looks.py pick` lists the unused looks that share no palette or fonts with the last 3 videos and no
  caption style with the previous one.
- `claim` refuses a look that is already used. When none fits, fork a new preset.

## Proof (2026-12-15): old renders unchanged
- No finished video's files were edited. The kit is new code, `index.ts` only gained `spec_shot`, and `base.py`
  only gained `counter`.
- Shared tools changed only in ways that are opt-in:
  - `render.py` and `shot3d.py` inline a spec only for `spec`/`spec_shot`.
  - `stills.mjs` uses GL only when `REMOTION_GL` is set.
  - `checks.py` gained `check_safe`.
- The original `black-hole-reel` comp was rendered at 9 frames (0.5–26.5 s, 540×960) before any change, then again
  after every change. The two renders were pixel-identical, 0 px differing.
- `spec_samples/black_hole_reel/shots.json` rebuilds that reel through `spec-shot` with no reel code. It matched
  the original frames pixel for pixel, 0 px differing on all 9 frames.
- The spec's `"sound"` score rebuilds the shipped `audio_a.wav` and `audio_b.wav` bit-exactly (max diff 0.0), and
  its `cuts.json` is identical.
- `spec.py check` on that spec flags one real break of the card's rule: 4 text items on screen at about 19 s
  (40× BRIGHTER + coming/going + gas line). A new reel would be stopped there.

## Previews
```
python core/spec.py core/spec_samples/kit_preview timeline && python core/reel/render.py core/spec_samples/kit_preview peek 1
python core/spec.py core/spec_samples/black_hole_reel timeline && python core/reel/render.py core/spec_samples/black_hole_reel peek 0.5 6 26.5
python core/looks.py sheet core/shot_library/looks.png
```
Then copy the peek PNGs into `core/shot_library/`.
