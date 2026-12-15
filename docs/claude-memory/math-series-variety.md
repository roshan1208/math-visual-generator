---
name: math-series-variety
description: User rule for the math/physics series — every video must differ in look, fonts, voice, music, captions, animation and structure; hand off builds to fresh chats to save cost
metadata:
  type: feedback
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

**Rule 2: watch LLM cost.** The user doesn't want to spend much on these videos. Once code or design is done, write
a HANDOFF.md in the video folder and suggest continuing in a fresh chat rather than a long context. Rendering costs
no tokens; long conversations do. See [[llm-cost]].

Per-video loop: videos/cards/BUILD_CARD.md is the one-chat-per-video playbook (pick next "idea" row in SERIES.md, design identity, verify, narrate, scene, render, finish, log the identity table). As of 2026-12-07: built time_dilation, paper_fold, card_shuffle; only 2 unused music tracks (Faith, Golden), so the user must add more.
