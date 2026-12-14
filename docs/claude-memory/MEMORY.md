# Memory Index

- [shorts-factory platform decisions](shorts-factory-platform-decisions.md) — Instagram = manual post only; live captions via local faster-whisper; quality over cost
- [poetry pipeline](poetry-pipeline.md) — Poetry_generator: Hindi poetry shorts; PD poets only; kokoro hf voices; whisper unusable for Hindi (Urdu script) → canonical captions
- [ask before touching production](ask-before-touching-production.md) — "use this" is direction-ambiguous; confirm target before modifying production folders or finished videos
- [reel-generator upgrade](reel-generator-upgrade.md) — quality-upgrade plan/progress for Reel_generator (audio mix + grade done; render speed, templates, thumbnail port next)
- [gita pipeline](gita-pipeline.md) — Gita_generator: shloka on-screen (Devanagari over real manuscripts), English-only af_nicole narration, original-paraphrase copyright rule, Devanagari-font PIL gotcha
- [math visual pipeline](math-visual-pipeline.md) — math/physics series: core/ engine, 3D shots (three/ + shot3d.py + still3d.py), Final 15 v2 #18–32; why_three + square_drill 3D lessons; PROMPTS.md
- [LLM cost](llm-cost.md) — claude -p harness overhead ~35x, stale CLI aliases, per-step model tiers; run `claude update`
- [long-form pipeline v2](longform-pipeline.md) — Remotion studio engine + shared media library; portable Node + --use-system-ca; Kokoro fp32
- [math series variety](math-series-variety.md) — every video differs (look/voice/music/captions/structure); hand off builds to fresh chats to save cost
- [math series storytelling](math-series-storytelling.md) — script is key: familiar problem → wonder pause → why; ~2.4 w/s; sparse music; long-form OK
- [math series: content first](math-series-content-first.md) — script quality #1 (SCRIPT_GUIDE + gate, user approves scripts); only am_michael + af_heart; voice -2% + duck_db -21 (2026-12-11)
- [long-form 3D scenes](longform-3d-scenes.md) — studio 'three' scene type, lock_3d, threesheet stills, lf_shortcut vertical cut; QA director picks; EP3 MoonPath lessons
- [math series: opening build-up](math-series-opening-buildup.md) — no sudden full-diagram open: hero close-up + '?', challenge line, HUD appears as narrated, opening audio designed
- [personal repo backup](personal-repo-backup.md) — private GitHub backup of shorts-factory (code+docs), SETUP.md, how to update
- [trend reels](trend-reels.md) — slice_einstein, chaos_pendulum, planets_gap, solar_motion, infinite_hotel, einstein_tile reel lessons (whole-floor honesty, cull instanced scenes); core/reel/ kit (python engine); hook every 2–3 s; safe-zone check in verify
- [einstein_tile lessons](einstein-tile-lessons.md) — "felt complicated" → one idea per picture in proofs; camera culling = 6x faster Manim renders; text/glyph gotchas; reel v2: joint-based cluster borders, near-plane z-fight
- [thumbnail overhaul](thumbnail-overhaul.md) — v2 A/B thumbnails + titles for all math videos: bright real 3D object, thumb3d tooling, batch progress
- [real world + motion](math-series-real-world-and-motion.md) — magenta draft: no black void bg, no static holds, real photos/cases + on-screen credibility numbers
