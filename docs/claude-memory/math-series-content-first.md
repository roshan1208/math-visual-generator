---
name: math-series-content-first
description: Math series priorities (2026-12-08): script quality is #1; only two narrator voices (kokoro am_michael, af_heart); variety goes to visuals/story/narration
metadata:
  type: feedback
---
For the NUMBERSTRUCK math/physics series the user ranks the **script above everything**: problem → explanation → hook → satisfying ending → easy everyday example, understandable by a 12-year-old. Reference scripts they liked: planets_gap and infinite_hotel; infinite_hotel_v2_final.mp4 is their favourite video overall (one persistent world, role colours, rule card after the action, contrast inset, guided proof walk, callback ending; its helpers now live in core base.py: win/card/hud/screen/Actor/R + narrate --freeze). The standard lives in `Math_visual_generator/videos/SCRIPT_GUIDE.md`, with a 10-point score gate (all ≥ 4) and the user approves each script before any scene work.

Voices: only `kokoro:am_michael` and `kokoro:af_heart`, alternating. Variety must come from visuals, story shape, narration style and structure (identity.py axes `story`/`narration`; voice is excluded from the similarity check).
Update 2026-12-09 (coin_rotation): af_heart slowed to -24% to hit ~2.5 w/s felt "very slow" to the user; they switched it to am_michael at the standard -8%. Dont slow a voice that far to meet the pace target; if af_heart reads too fast at -8%, ask, or prefer am_michael.

**Why:** the user felt content and storytelling decide whether viewers stay. Two consistent narrators act as the channel's brand voice.
**How to apply:** never trade script quality for speed or cost. Swap a story shape if it fits the topic badly. Never add other voices.

Related: [[math-series-storytelling]] (story rules from infinite_hotel feedback), [[math-series-variety]], [[math-visual-pipeline]]
