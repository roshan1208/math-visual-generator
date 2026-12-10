---
name: reel-generator-upgrade
description: "Quality-upgrade plan and progress for Reel_generator (main pipeline); goal = human-crafted look, no \"AI tell\""
metadata:
  node_type: memory
  type: project
  originSessionId: afd2218b-ad81-43ba-99cd-f6ffebe5193a
  modified: 2026-11-29T11:52:09.991Z
---

Main goal: maximum video quality/engagement so Shorts don't feel AI-made. Don't hide AI where YouTube requires disclosure (realistic synthetic media); stylized animation is fine. Main channel risk = "mass-produced content" policy, so vary templates/pacing per video.

Upgrade target: `Reel_generator/` (copy of `pipeline/`; user said edit directly). User wants quality over cost.

**Done:**
- `reel_generator/audio_mix.py` — sidechain ducking + loudnorm (-14 LUFS target, measured ~-15.2), wired into `assemble._mix_audio`.
- `reel_generator/finish.py` — colour grade + film grain, `finish:` block in config.yaml (grade cinematic/clean/warm, grain 0.035).
- `pipeline/thumbnail.py` (old pipeline copy only, NOT yet ported to Reel_generator); project skills in `.claude/skills/` (manim-motion-templates, shorts-thumbnails, shorts-hooks-retention).
- Verified full assemble on a scratchpad copy of "Why AI Chatbots Sound So Human Now" (render took ~20 min: too slow).

- 2026-11-29: vignette folded into finish pass, settle-zoom as direct crop, caption side margin 200px, encode capped (crf21/maxrate 9M; grain 0.025; was 170MB), thumbnail ported to Reel_generator + best-effort upload in publish. Full 64s render still ~16 min (~0.5s/frame, moviepy single-thread) -> next idea: parallel chunk rendering.

- 2026-11-29 FINAL visual design: user rejected template/Manim visuals; reference look = tmp/render.py (warm navy/cream/amber, concrete per-narration metaphors). Now: `scene_kit.py` (drawing kit, 18 icons, bloom, gates) + `scene_art.py` (art director: one `claude -p` per scene writes `draw(K,t,u)`, validated + auto-repaired, saved to output/<run>/scenes/*.py, template fallback) + `procedural.py` (7 fallback metaphor scenes). config: scene_art.enabled, visuals.photos=false, warm palette. Test video: output/why-chatgpt-confidently-lies-to-you/final.mp4 (~20 min full run). Still to tune: art-director prompt richness, per-scene render speed (~0.3s/frame), transitions between scenes.

**Older todo (partly superseded):** faster render (parallel chunks); verify caption margin visually; new templates from `how-the-video-was-made.md` (lattice_3d, glyph_stream, letter_assemble, silhouette_fill) + typing-letter motif; per-scene transitions; music intensity curve; script critic/QA gate; premium TTS pluggable (Kokoro default; user hasn't chosen provider); more music tracks (only 1 now).

Canva connector was added by user but didn't load until session restart; ManyMotions likely org-blocked. See [[ask-before-touching-production]] — test renders go on copies, not finished videos.

- 2026-11-29 best-of-N art director: scene_art.author_scene = 3 parallel candidates (literal/diagram/contrast, each storyboard->code->validate) -> scene_kit.score_scene (band fill, coverage, motion, payoff, minus text overlap/clip) -> winner gets 1 vision-critique pass (kept only if score doesn't drop). Config scene_art.candidates/critique_rounds. Layout gate: >=6/8 bands filled. Scratch test: scene3 score 46->119, scene2 64->102. Not yet re-rendered full video; remaining nits: small chips, label overlaps (TRUTH?), caption sizing, transitions, render speed.
