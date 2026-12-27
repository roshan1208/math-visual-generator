---
name: reel
description: Build the next NUMBERSTRUCK reel (or a named one) for Math_visual_generator videos — plans it if REELS_PLANS.md has no entry, then builds with core/reel/. Use when the user types /reel, "/reel next", "/reel <video>", "/reel status", or asks to make the next reel.
argument-hint: "[next | status | <video folder> | fix <video folder>]"
disable-model-invocation: true
---

# /reel: one command per reel

Argument: `next` (default when empty), `status`, a video folder name under `Math_visual_generator/videos/`, or `fix <video>` (upgrade a finished reel to the v2 satisfaction checklist; see below).

## Queue
**Board (2026-12-18): `Math_visual_generator/reels/REEL_STATUS.md` is the source of truth for posted / ready to post / building / todo.** `next` takes the first `todo` row of its "To build" table (same order as "Build order" at the top of `videos/REELS_PLANS.md`). Set the row to `building` when you start and `ready to post` when you finish (never `posted`: only the user posts). The older list below applies only after that table is done; skip entries REELS_PLANS says wait (viral ≤ 7). Every build applies cards/REEL_CARD.md "Reel v3" proven rules (a question/guess bet, a familiar subject, viral ≥ 8) and logs its hypotheses in REEL_LEDGER.md. Before planning, read the newest entry of `Math_visual_generator/channel/DATA_LOG.md` (what the latest Studio data showed).

Older order (cards/REEL_CARD.md; later new videos are appended when their wrap-up plans a reel):
1 chaos_pendulum · 2 square_drill · 3 sunflower · 4 planets_gap · 5 paper_fold · 6 monty_hall · 7 wagon_wheel ·
8 fourier_draw · 9 fourth_dimension · 10 coin_rotation · 11 infinite_jar · 12 why_three · 13 birthday ·
14 infinite_hotel · 15 point_nine · 16 bayes_test · 17 card_shuffle ·
18 the-moon-doesn-t-orbit-earth-the-way-you-picture-it (name: moon_path) · 19 gravity_tunnel ·
20 the-closest-planet-to-earth-isn-t-venus (name: closest_planet) · 21 cicada_primes · 22 benford · 23 time_dilation ·
24 lagrange_points · 25 line_universe · 26 antipodes ·
27 that-famous-solar-system-animation-is-wrong (name: solar_motion; re-judge, see its Dropped line in cards/REEL_CARD.md) ·
28 einstein_tile · 29 magenta · 30 sunlight_age · 31 foucault
Then any video in `videos/SERIES.md` marked built that isn't in this list (with or without a REELS_PLANS.md entry: step 1 plans it if it has none). Never: screen_yellow (has slice_einstein).

Status of a video, from its `reel/` folder:
- **done**: `reel/UPLOAD.md` and a `reel/*_reel.mp4` exist.
- **in progress**: `reel/` exists but isn't done (another chat may be on it; don't touch it unless the user named this video).
- **todo**: no `reel/` folder.

## Steps
1. `status`: print `reels/REEL_STATUS.md` as a short summary (posted count, the ready-to-post list, the next 3 todo) and stop.
2. `next`: pick the first **todo** video in the queue. A named video: use it, and if it is in progress, read what is already in `reel/` and continue from there instead of starting over.
3. Say in one line which video you're building, whether it's 3D or Manim, and the suggested effort (3D: high, Manim: medium). If it's 3D and the session effort is lower, tell the user to consider `/effort high`, then carry on.
4. Create `reel/` at once (so parallel `/reel next` chats skip it), then follow the brief below.

## Brief
Make the reel for `Math_visual_generator/videos/<video>/` into its `reel/` subfolder. The rules are in `videos/cards/REEL_CARD.md`; plans and the Look register in `videos/REELS_PLANS.md` (built reels' history: `videos/<name>/NOTES.md`). The goals, in order: **easy to understand, satisfying (the v2 checklist), stunning to look at, premium quality**. Follow the rules at its top: **Reel v4: picture first** (the visual question, the no-text test, ≥ 2 wow moments, a structure from the menu, text in the scene, the satisfying end; the idea decides and `core/reel/variety_draw.py` breaks the habit), then **Reel v2: satisfaction first** (it overrides anything older in the file and in this video's entry: if the entry ends on a new question or puts the payoff in the last 2 s, adapt it to the checklist and say so), the first 3 s hook, Clarity, Premium look, frame 0 = feed thumbnail.

**Keep the context small (cost):** Read `videos/cards/REEL_CARD.md` fully, then only this video's entry in `videos/REELS_PLANS.md` (Grep it; built reels: its `videos/<name>/NOTES.md`) and the Look register there; don't read other entries. For a 3D reel also read `videos/cards/VISUAL_CARD.md` and follow it. Open one finished reel as a code reference (the closest engine), not all of them.

1. **Plan check.** The plan must have the v4 fields (REEL_CARD v4 §8: visual question, structure, wows, viral elements, ending, no-text sentences, text form); if any is missing, add it from the idea, then run `python core/reel/variety_draw.py <reel> --fits <letters> --forms <fits> --wows <fits>` and use the draw (one `--reroll` allowed, with the reason written in the plan); `--claim` once the plan is approved. The plan must also have a **Watch** list (REEL_CARD rule 2); turn each item into a `verify.py` check or a peek-stop check, and report each one PASS/FAIL at the peek stop. If REELS_PLANS.md has an entry for this video, use it (no re-planning). If it has none, or the video is listed under "Dropped", plan it **blind, as a standalone idea** (REEL_CARD rule 3, 2026-12-22): read only the verified facts (verify.py, UPLOAD.md numbers), never the long video's scene, renders or script; ask "if the video didn't exist, what is the most exciting 20-second picture of this fact?"; if no picture passes the mute test, recommend no reel; write its entry in the same format (mechanic, frame 0, first 3 s, on-screen line, clarity, comment bait, payoff, loop, beat, 3D or Manim, effort, viral score), respecting the Mechanic check. Show the user the entry and **stop**. If it scores under 6, say so; if the user agrees to skip it, move it to "Dropped" and delete the empty `reel/`.
2. **Look first.** Read the **Look register** (not the long video's identity: the reel gets its own look, different from the video's) in REELS_PLANS.md. If finished reels are missing from the register, backfill their rows from their reel.json, thumbnail and audio. Then choose this reel's setting, camera and music bed so that it differs from every finished reel on at least 2 of those 3, and from the last 3 finished reels on both camera and music bed. The counter, header position/size and sound logo are the fixed **signature frame** (REEL_CARD); the header's font, colour and entrance follow the reel's world (REEL_CARD 2026-12-23 test, next 3 reels): choose them here and write them in the register row. Write its row in the register. Variety never costs quality: if a different choice would look or sound worse, vary another axis instead.
3. **Signature frame.** Write `<reel>/frame.json`: the question header (3–6 words), counter keyframes, optional chips and the answer. If `three/src/kit/frame.tsx` doesn't exist yet, this build creates it (REEL_CARD "One implementation for every engine") and adds its look-dev stills to the first stop below; once the user approves it, never restyle its layout per reel (the header's type treatment varies under the 2026-12-23 test). Check the "Authentic, not mass-produced" rule: no reel in the last 30 days with the same mechanic and only a parameter changed. If this reel is one of the 3 in REEL_CARD "Subscriber test" (jump_space, all_gold, red_spot), add the series kicker and the pinned-comment line from there.
3b. **Build** with the shared kit in `core/reel/` (beats.py, onsets.py, synth.py, render.py with reel.json, mux.py, checks.py); `screen_yellow/slice_einstein` is the reference build, and finished reels in other `videos/*/reel/` folders are further examples. If the reel is Manim and core/reel hasn't yet confirmed Manim's colour conversion (BT.601), confirm it first with a flat colour card and record the result in core/reel. New footage only: a different hero object or setting from the long video's main shots, and no reuse of its 3D models or shots (generic shared assets such as the Earth texture are fine).
4. **Deliver:**
   - `<name>_reel.mp4`: self-contained, our own synthesized sound, −14 LUFS.
   - No trendsync variant unless the user asks for a specific trend (cost; one export per reel since 2026-12-14).
   - `verify.py`: the reel's maths plus the kit checks (cuts, loop if the reel loops, format, loudness, frame-0 thumb, safe zones).
   - `UPLOAD.md` in slice_einstein's format: titles, description with sources, hashtags, pinned comment, a cover frame that doesn't give the answer away, Related video = the long video (and a pinned comment linking it), and the description ends with the reel form of the "HOW THIS VIDEO WAS MADE" line from `videos/AUTHENTICITY.md`.

   `<name>` is the folder name, or the short name from the queue.
5. **Stop** for the user twice:
   - After the peek sheet. It shows frame 0 at feed size, stills at 0.5 s, 1.5 s and 3 s, the 50% moment, the payoff, and the frames either side of the loop seam, **plus a second row of the same frames with all text off** (the no-text row, REEL_CARD v4 §2) and each planned **wow frame** big. Give the no-text sentences (frame 0: what's asked; payoff: what happened) judged only on the no-text row, and per wow "would this alone stop a scroll?"; any fail goes back before the draft. Give the **mute test** judged on the feed-size frames (REEL_CARD v3 rule 2: the one sentence a stranger says at the payoff, plus its four visual checks: one hero big, one thing builds, the payoff looks different, no unit needed; any fail: fix the picture before going on) and the **text test** (headers alone tell the story; bet names who/where; answer reuses the question's words; story labels ≥ 60 px, ≥ 1 s, no collisions or off-frame text), the one-sentence stranger test for the 3 s still and the payoff still, and the **satisfaction test** (one word for how a stranger feels in the last 2 s; "so?"/"huh?" fails). Also give the **feed row**: this reel's frame 0 beside every finished reel's frame 0, at feed size, with a one-line verdict on whether it looks like a sibling of any of them.
   - After the 480p draft with sound: repeat the satisfaction test, and say where the payoff lands (s and % of the reel), how long it is held, and whether the sound ends on a hit or a fade.

   Then render HD and run verify.py.
5b. **Short-only topic** (no long video yet: no `videos/<name>/script.json`, or SERIES.md says "Short/reel only", or the REELS_PLANS entry says "planned … before its video"): create `Math_visual_generator/reels/<name>/` (NOT `videos/`) holding the reel files directly (reel.json, shots.json, verify.py, UPLOAD.md, `<name>_reel.mp4`; pass that folder to core/ tools such as `core/preflight.py reels/<name>`), plus its own `reel/verify.py` checking every number on screen and in the caption (sources in its UPLOAD.md). No REELS_PLANS entry: plan it from its SERIES.md row in the same format and **stop for the user's OK** before building. There's no full video, so drop the "→ full video" line; set the Related video in UPLOAD.md to the closest published video and say which. Its look still goes in the Look register.
6. **`fix <video>` mode** (a finished reel): read its reel folder, timeline and REELS_PLANS.md entry, then grade it against the v2 satisfaction checklist (bet in second one, visible progress, payoff as an event, one-picture why, held landing, few big words, quiet full-video line). Propose the smallest set of changes that makes it pass (e.g. show the cut happening, enlarge the payoff, replace the closing question with the held answer, end on a hit) and **stop for the user's OK**. Then re-render into the same folder, keeping the old files as `*_v1.*` until the user approves the new draft. Re-run verify.py and update UPLOAD.md (and say if the reel was already posted: then it goes up as a new Short only if the change is big).
7. **Finish:** set its row in `reels/REEL_STATUS.md` to `ready to post` (folder path filled in). if the build changed the plan, add a short "Built" note under its REELS_PLANS.md entry. End with "Next: `/reel next` → <next todo video>".

Quality first, no compromises; keep the chat lean.
