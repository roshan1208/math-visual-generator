---
name: manim-motion-templates
description: Add or use Manim animation templates in pipeline/animations.py. Use whenever the user wants a new scene animation, motion graphic, kinetic text, chart/counter/orbit effect, or says an animation looks flat, off-brand, clipped or wrong-length — even if they don't say "Manim" or "template".
---

# Manim motion templates

Scenes in `script.json` carry `"animation": {"template": <name>, "params": {...}}`. Templates live in `pipeline/animations.py` and render locally (free, offline, same in dry-run and live).

## Add a template
1. Write `_name(scene, params, palette, duration)` next to the others; register it in `_BUILDERS` (bottom of file). `available_templates()` lists them.
2. Reuse helpers instead of rewriting: `_text`, `_kicker_pill`, `_glow_circle`, `_burst`, `_pulse_fill`, `_snappy`, `_add_ambient`, `_scene_rng` (seeded → deterministic).
3. Colors only from `palette` (`background/primary/secondary/text/dim`); font is Montserrat Bold. Never hardcode hex — config owns the look.
4. Fit the 9:16 frame: keep content within `MAX_CONTENT_WIDTH` (7.6), label at `LABEL_Y`. Captions occupy the lower area, so keep key visuals upper/middle.
5. Time to `duration`: the render receives the *measured* narration length from `voice_timing.json`. Budget entrance (~0.4s), hold, then idle motion (pulse/ambient) to fill remaining time; never end early (assemble freezes the last frame as a fallback, which looks dead).
6. Smoke test one scene: dry-run a folder in `videos/` whose script uses the template; check the scene clip, don't run the full queue.

## Use / choose
- Match template to the claim: numbers → `counter_scale`/`probability_bars`; contrast → `split_compare`; process → `word_chain`/`neural_net`; opener → `hook_text`; closer → `cta_follow`.
- One-off visuals: `custom_manim` in the scene (see `render_custom_animation`), or `photo_query` for stock photos (live, needs `PEXELS_API_KEY`).
- Motion principles: ease in/out (`_snappy`), one focal element per beat, change something every ~1.5s, no more than ~6 words of on-screen text.
