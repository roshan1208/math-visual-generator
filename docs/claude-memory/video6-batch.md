---
name: video6-batch
description: "2026-12-27 parallel build of 6 video reels (wagon_wheel, fourier_draw, fourth_dimension, infinite_jar, why_three, sunlight_age v4 fix) by subagents; brief reels/VIDEO6_BRIEF.md"
metadata:
  node_type: memory
  type: project
  originSessionId: afeba216-b625-49ae-b685-e84cc13a2594
  modified: 2026-12-28T06:19:19.255Z
---

2026-12-27: the user asked for reels for wagon_wheel, sunlight_age, why_three, fourth_dimension (4D cube), infinite_jar and fourier_draw. Each went to its own background subagent (effort high), with one shared brief at `Math_visual_generator/reels/VIDEO6_BRIEF.md`. It follows the [[mixed5-batch]] pattern: the shared `reels/.render_lock`, builders stop at STOP 1 and write HANDOFF.md, and the coordinator edits the boards.

- The reels live in `videos/<video>/reel/`. fourth_dimension → `videos/fourth_dimension_michael/reel`. It had been dropped on 2026-12-20 and was un-dropped at the user's request.
- sunlight_age is in fix mode, a v4 rework of the finished reel. v1 is backed up in `reel/v1/` and `sunlight_age_reel_v1.mp4`.
- The coordinator rolled and claimed the variety draws. fourth_dimension was re-rolled once, because its draw paired H slow-mo with "no slow motion".
- The old plans (Manim, open-question endings) are treated as inputs only. Builders pick the engine for the best real-object look.

User 2026-12-28: "continue for 480p draft for all of them once initial is done". So for this batch, once a peek passes my judgement it goes straight to the 480p draft without asking. Then the user added: "HD render also … complete it all". So the whole pipeline is delegated: peek (I judge) → draft (I judge the DRAFT_SHEET) → HD → UPLOAD.md → verify, and I set REEL_STATUS to `ready to post`. Never `posted`. fourier_draw and infinite_jar were approved first.
Render-lock starvation: builders polling every 15 s lost to ones polling every 3 s (fourth_dimension waited 3 h or more). Tell builders to poll with `sleep 15`.

**Outcome (2026-12-28):** all 6 were built to HD and set to `ready to post` (sunlight_age as v2: post v2 only). The first peeks of four reels were sent back for a look pass before drafting (wagon_wheel, fourier_draw, sunlight_age, why_three). Typical faults:
- frame 0 doesn't ask the question with no text;
- a toy-looking or diagram-looking scene;
- an empty flat text card;
- the payoff looks the same as frame 0.

A crashed Remotion render (Chrome "Session closed" loop) held the shared lock for 6 h overnight. Watch for this: check the lock's age against render.log activity.

**Why:** fresh contexts keep the main chat lean, and we still pause at the user's peek stop.
**How to apply:** at STOP 1, judge each peek sheet yourself on its no-text row ([[reel-v4-picture-first]], [[reel-quality-bar-delegated]]). Then add the Look/Structure register rows from the reports and continue each reel from its HANDOFF.md.
