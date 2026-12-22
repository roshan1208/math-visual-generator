---
name: longform-3d-scenes
description: "Long-form studio 3D scene type \"three\" (built 2026-12-09 for the solar-vortex episode): how 3d beats flow script -> director lock -> timeline, plus still-QA and Short-cut tooling"
metadata:
  node_type: memory
  type: project
  originSessionId: 7478f3a9-4dfd-4cf5-9fde-5d2f00152b8d
  modified: 2026-12-09T19:34:12.501Z
---

Studio scene type `three` (studio/src/three/SolarMotion.tsx, shared pieces in three/lib.ts; HelioSim.tsx left untouched as the
visual standard) — added 2026-12-09 for "That Famous Solar System Animation Is Wrong"
(output/that-famous-solar-system-animation-is-wrong).

- Script beats with `visual.kind == "3d"` + `scene` (+ optional `mode`) are pinned by `lf_director.lock_3d` as locked shots; the
  LLM director never replaces them. `build_timeline` passes `t0` so back-to-back shots of one scene don't jump.
- Still QA without video: `node studio/tools/threesheet.mjs jobs.json` (Three16 / Three9 preview compositions, ~1.6 s/still on GPU);
  `clean: true` prop hides 2D overlays (used for thumbnail backgrounds via lf_thumb.compose).
- Vertical Short cut from authored beats: `python -m reel_generator.lf_shortcut output/<slug>` (short_script.json -> short_final.mp4,
  burned captions via timeline.captions in Main.tsx).
- Director still invents numbers for non-3D beats (e.g. a fake "0° tilt in the vortex" stat, a mug clip for a train analogy):
  always QA directing2.json before rendering.

Episode 2 (2026-12-09, "The Closest Planet to Earth Isn't Venus"): scenes in three/ClosestPlanet.tsx (cp_*), merged into
SolarMotion's SCENES via `...CP_SCENES`. Its `frame()` auto-fit camera + real JPL-element ephemeris are reusable. Gotchas:
- Preview comps have no SceneCtx, so `T` (shot length) = 3 s there; scenes that fade/anchor on T look black/odd in stills only.
- Short captions sit at ~0.76h in 9:16: keep portrait panels under the headline (~0.225h), picture between.
- Short beats are short: running readouts must already be settled when the voice quotes them (Venus avg wobbles until ~20 yrs).
- Director document cards: the highlight it writes is often NOT a real quote -> replace with exact wording; use style "web" for
  online commentaries (journal style prints "ABSTRACT"). `resolve_document` splits sources[i].source at the first comma when a
  quote mark is present: write it as "Outlet, Title (Authors, Date)".
- Stills went 16 s each when run alongside other GPU work, ~2 s alone. Full 7.3-min render ≈ 14-16 min.

Episode 3 (2026-12-10, "The Moon Doesn't Orbit Earth the Way You Picture It"): scenes in three/MoonPath.tsx (mp_*), via
`...MP_SCENES`; ClosestPlanet now exports helio/frame/Panel/slot/fmtDate. Lessons:
- `frame()` assumes flat content (scales by sin(el)): low camera elevations or spheres need `fit` 2-5 or they're far too close.
- Cameras far from origin end up outside the useStars shell (stars show as a ball) -> put the star group at the camera.
- True-scale Moon weave (0.0026 AU) is invisible in any along-orbit perspective; show it top-down at ×400 instead.
- Stretching the Moon's distance on screen at real timing creates dents at ×~2 and loops at ×~28 (a "×50" label would draw loops).
- lf_shortcut's closing stat is now data-driven: short beat `visual.stat` {value,prefix,label,context}; EP1_STAT default.
- Thumbnails from 1-px 3D line art are too faint: thicken (MaxFilter 5 + glow) before lf_thumb.compose.
- Real line endings differ from what the user listed: lf_shortcut.py and ClosestPlanet.tsx are LF; `file` misreports CRLF.
- Another session often runs Math_visual manim/ffmpeg jobs; wait for them before GPU stills/renders.

Related: [[longform-pipeline]], [[ask-before-touching-production]]

**3D→2D match cuts via plates (pizza_size, 2026-12-21):** render the 2D backdrop/objects from the 3D shot's *own* final camera (wider fov for margin, objects alone with alpha, crop in PIL), never from a camera above each object: glossy specular is view-dependent and the hotspots won't match. If the 3D comp draws a CapScrim, draw the same in 2D (stacked vector bands; an RGBA-gradient ImageMobject rendered flat). Verify numerically (3D frame vs peek frame mean diff); pizza_size reached 5.7/255. Constantia lacks ″ (U+2033): use ". See [[math-visual-pipeline]].
