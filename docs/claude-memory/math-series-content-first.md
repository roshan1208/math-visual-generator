---
name: math-series-content-first
description: Math series priorities (2026-12-08): script quality is #1; only two narrator voices (kokoro am_michael, af_heart); variety goes to visuals/story/narration
metadata:
  type: feedback
  modified: 2026-12-18T16:17:59.829Z
---
For the NUMBERSTRUCK math/physics series the user ranks the **script above everything**: problem → explanation → hook → satisfying ending → easy everyday example, understandable by a 12-year-old. Reference scripts they liked: planets_gap and infinite_hotel; infinite_hotel_v2_final.mp4 is their favourite video overall (one persistent world, role colours, rule card after the action, contrast inset, guided proof walk, callback ending; its helpers now live in core base.py: win/card/hud/screen/Actor/R + narrate --freeze). The standard lives in `Math_visual_generator/videos/cards/SCRIPT_CARD.md`, with a 10-point score gate (all ≥ 4) and the user approves each script before any scene work.

Voices: only `kokoro:am_michael` and `kokoro:af_heart`, alternating. Variety must come from visuals, story shape, narration style and structure (identity.py axes `story`/`narration`; voice is excluded from the similarity check).
Update 2026-12-09 (coin_rotation): af_heart slowed to -24% to hit ~2.5 w/s felt "very slow" to the user; they switched it to am_michael at the standard -8%. Dont slow a voice that far to meet the pace target; if af_heart reads too fast at -8%, ask, or prefer am_michael.

**Why:** the user felt content and storytelling decide whether viewers stay. Two consistent narrators act as the channel's brand voice.
**How to apply:** never trade script quality for speed or cost. Swap a story shape if it fits the topic badly. Never add other voices.

Related: [[math-series-storytelling]] (story rules from infinite_hotel feedback), [[math-series-variety]], [[math-visual-pipeline]]

Update 2026-12-11 (square_drill): the user found am_michael at -8% "a bit slow" and the music too loud under the voice; -2% plus `"mix": {"duck_db": -21}` was approved. Start new videos there unless the user says otherwise.
2026-12-18 (tv_4k): the user heard "background sound high while narrating": script.json had no "mix" block (finish.py default is duck -15). **Check every new script.json has `"mix": {"duck_db": -21, "music_db": -2}` before finish.** Steady-structure "full" parts (gain 1.0) under speech still get loud: dip them after the hit word (music_levels), and keep risers under speech at `gain` ~0.45 (finish.py event param). Measure music vs voice per section (aim ≥ ~18 dB under speech).

**Not "fully AI" (2026-12-13):** every description ends with the "HOW THIS VIDEO WAS MADE" block (videos/AUTHENTICITY.md: user's part, visuals "made by me" — user wants no mention of code anywhere —, double-checked maths, AI "drafting the script and assisting with production", synthetic voice); reels use its short form. Scripts must pass core/ai_phrases.py (stock AI phrasing = HARD fail). **Why:** the user is growing and wants to be seen as AI-assisted, not AI-generated. **How to apply:** keep the block true per video (change a bullet if a video differs); never overclaim the user's role. Voice upgrade discussed: own voice > ElevenLabs for authenticity (undecided).
`/authenticity all|<video>` (.claude/skills/authenticity/SKILL.md) audits videos for AI-slop/template signals; cards/BUILD_CARD.md wrap-up runs it per video. Text fixes allowed, re-renders need the user's OK.
**Studio data 2026-12-14:** screen_yellow 5:42 → avg 1:51 (32%), CTR 3.9% (8.9K impressions), 81% Browse / 16% Suggested / no Shorts-feed share, 10 likes, 0 shares; title payoff at 3:18 (after most viewers leave). planets_gap 1:53 → 58%, 0 shares. A/B: lemon-zoom thumbnails 37% each vs Mona Lisa 25%. Rules added to SCRIPT_CARD: promise as spine, payoff before ~40%, 4–6 min, a try-it-yourself moment.

**Real footage + easy-to-follow (2026-12-14):** user wants real-world photos/footage where copyright-free, and explanations that are top-notch, easy to follow, never confusing, with an amazing hook and a satisfying ending. → cards/VISUAL_CARD.md §9 (allowed: own phone footage, NASA/NOAA/USGS/NIH PD, LoC/Smithsonian CC0, Pexels/Pixabay minus AI-generated, CC BY; never BY-SA/NC/ND or other creators; credits.json; never AI-alter), SCRIPT_CARD "Easy to follow" section + gate row 14 + cheap haiku fresh-eyes check, "open on the real thing", "how it lands" ending; AUTHENTICITY block gets a "Real photos and footage" bullet when used. Smallest caption presets raised to ≥ 46 (new videos only).

**Topic gate ≥ 8/10 (2026-12-24):** user: "quality of the idea must be high… 8 or higher out of 10". Every topic is scored on the IDEAS_NEXT15 rubric (max 70) before a script is written; build only at ≥ 56 with Click, Visual, Script each ≥ 4 (BUILD_CARD chat A). Weaker topics are folded into a stronger video (rearrange_sum → minus_twelfth, block_stack → paint_horn), made a reel, or dropped. **Why:** the user would rather build fewer videos than average ones. **How to apply:** never pad a list to reach a count; say what was cut and why.
