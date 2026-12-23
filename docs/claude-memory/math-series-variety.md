---
name: math-series-variety
description: "User rule for the math/physics series — every video must differ in look, fonts, voice, music, captions, animation and structure; hand off builds to fresh chats to save cost"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 2aef1ed1-a5f4-46bb-8753-17162f62ff39
  modified: 2026-12-20T08:30:04.546Z
---

**Rule 1: no shared template.** Every video in the math/physics series must feel different from the others in
visual look, fonts, voice and tone, music, caption style, animation devices and story structure. The user said
viewers would find a repeated template boring.

How to apply:
- Each video's script.json sets `style` (palette, fonts, bg texture), `grade`, `captions` and
  `caption_font_files`.
- Pick a `structure`: the classic drop/suspense/reveal, or "steady" with music parts and hit words.
- Choose a different voice and track for each video.
- Avoid reusing the earlier videos' signature devices.
- See [[math-visual-pipeline]].

**Exception (user decision, 2026-12-20): reels use one fixed signature frame.** The frame is a question header that turns into the answer, a live counter, optional choice chips, a sound logo and the N mark. Everything inside it still varies: subject, simulation, setting, camera and music bed. Long videos keep Rule 1 in full.
- Why: 99.6% of viewers are new and 0% return, and niche outliers reuse one template ([[niche-research-2026-12-20]]).
- Guard against YouTube's "inauthentic content" rule: a different phenomenon each reel, and no same-mechanic, parameter-only repeats within 30 days.
- Details are in REEL_CARD "Signature frame".

**Rule 2: watch LLM cost.** The user doesn't want to spend much on these videos. Once code or design is done, write
a HANDOFF.md in the video folder and suggest continuing in a fresh chat rather than a long context. Rendering costs
no tokens; long conversations do. See [[llm-cost]].

Per-video loop: videos/cards/BUILD_CARD.md is the one-chat-per-video playbook (pick next "idea" row in SERIES.md, design identity, verify, narrate, scene, render, finish, log the identity table). As of 2026-12-07: built time_dilation, paper_fold, card_shuffle; only 2 unused music tracks (Faith, Golden), so the user must add more.

**Text form varies too (2026-12-22):** the user saw long-video text cards as "almost the same"; fonts varied but the form didn't (bottom caption, label-over-number HUD, tiny labels). BUILD_CARD "Text test": readable (≥ 40 px cap height at 1080p) or gone, ≤ 3 text items, designed full cards for claim/proof/reveal, each video its own caption + label form, not repeating the last 3.
