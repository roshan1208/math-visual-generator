---
name: einstein-tile-lessons
description: "einstein_tile build (2026-12-13): Manim render 6x faster via camera culling; user found the proof section \"complicated\" — one idea per picture; base.win()/peek gotchas"
metadata:
  node_type: memory
  type: project
  originSessionId: c13cadb6-cd1e-4e86-8d86-12a8202668fb
  modified: 2026-12-14T11:16:56.097Z
---

Lessons from building `videos/einstein_tile` (2026-12-13):

- **The user's feedback was "it felt a little complicated".** The cause was the core-proof stretch. Whole-floor recolours and stacked outline webs over a busy floor hid the idea.
  - The fix that worked: one idea per picture. Close up on four real clusters, each lifting out as it's named, with outlines that follow the tiles' own edges. Then follow ONE hat outward through bold nested outlines. Each bigger level is tinted in the same 4 colours. A scrim dims the floor behind the argument. The proof is a solid shape plus its sliding copy, with the overlap filled red (manim `Intersection`) and a stamped verdict.
  - **Why:** the user judges whether the visuals truly explain, not just look premium.
  - **How to apply:** for any "why" section, check that a muted viewer could follow it frame by frame, before the 480p draft.
- **Render speed:** every `win()`-faded mobject sits in the scene at opacity 0 until its cue. Cairo still traces its full path in Python on every frame.
  - The fix is a scene-level camera patch: skip VMobjects that are fully transparent or wholly off-frame, and images at alpha 0. Also merge big floors per spatial cell, so off-screen cells get skipped.
  - Result: the 480p render went from 73 min to 12 min, pixel-identical. The code is `EinsteinTile.cull()` in scene.py. It's a candidate for core/base.py, but ask the user first.
- **Gotchas:**
  - base `win()` fades VMobjects only. Redraws and ImageMobjects need their own fade (`rwin`/`iwin` in scene.py).
  - `peek.py` output paths are relative to the cwd.
  - Text at tiny font sizes gets broken kerning ("PA IR"): set it at full size and `.scale()` it down.
  - Baskerville Old Face has no "·" or "'" glyph (they render as boxes or vanish); use a comma, or Tahoma.
  - faster-whisper can fail on a chunk with initial_prompt and stack 15 words at t=0. Scan the vo_*.json files for zero-length words, then re-align without the prompt.
- **Slow precompute:** put it in prep.py → build/et_data.pkl, so parallel render chunks only load it.
- **Reel v2 fix (2026-12-14, `/reel fix einstein_tile`):**
  - hat.py's metatile `shape` polygons are skeletons: they cut through about 25% of the hats. For a picture on real tiles, draw cluster borders as the joints between hats in different clusters (`reel/export_clusters.py`; split the hat's one length-2 edge first so joints match edge for edge).
  - The best slide's red misfit bands do NOT follow the big cluster borders (checked). Never claim that they do.
  - Remotion/three at camera distance ≈400 with near=0.1: grout z-fights tile tops in screen-row bands. Fix: scale the near plane with distance.
  - The kit's `mux.py` now writes trendsync only when `reel.json` has `"trendsync": true`.

Related: [[math-visual-pipeline]], [[math-series-content-first]]
