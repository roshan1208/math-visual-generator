# BUILD_CARD: build one series video (one video per fresh chat)

## Three chats per video (cost rule, 2026-12-15)
Most spend comes from turns in chats past 150k tokens, so one video is three short chats, each ending with `videos/<name>/HANDOFF.md` (done, next step, files to read, open issues):
- **A. Script** (`Model: Opus 5.5`, `/effort high`): steps 0–2 + `shots.json`. Stop when the user approves the script.
- **B. Build** (`Model: Opus 5.5` if `shots.json` has `"custom"` shots, else `Sonnet 5.5`; `/effort high` only while writing custom/3D shots): narrate, first-pass scene + 3D shots, **stills sheet → stop for the user's OK**, then render, preflight, 480p draft, HD. Stop at HD PREFLIGHT PASS. (Stills need narration and scene code, so they open chat B, not close chat A.)
- **C. Finish** (`Model: Sonnet 5.5`, `/effort medium`): step 5. Reel later in its own `/reel <video>` chat.
- **Context cap:** run `/context` at every stage boundary and after each render; past ~120k tokens write HANDOFF.md and stop, even mid-stage.
- **Renders:** run `render.py` in the background, don't poll; read the preflight summary, open each contact sheet once, open single frames only if a sheet shows a problem.

Prompt (first line names the model, `cards/MODEL_GUIDE.md`): `Model: Opus 5.5. Chat A for the next video in Math_visual_generator/videos following cards/BUILD_CARD.md. Keep it lean.` Chats B/C: `Model: <model>. Continue <name> from videos/<name>/HANDOFF.md (chat B|C, BUILD_CARD.md).` Detail (markup, camera, depth, hits, transitions, 3D wiring, helpers): `core/BASE_API.md`, Grep it. Read in full only this card, SCRIPT_CARD, VISUAL_CARD, the reference build and the `core/` parts named; Grep other docs; contact sheets ≤ 1600 px wide. `/effort high` for script/scenes/3D, medium for wrap-up text.

## 0 Pick
First `SERIES.md` row with Status `rebuild`/`idea`, in `videos/<folder>/`. `rebuild`: move old mp4 to `build/<name>_v1.mp4`, keep `verify.py` and facts, build the rest fresh from `identity.py assign` (never patch the old scene). Reference `videos/infinite_hotel/`; Grep `card_shuffle/scene.py` (depth) and `paper_fold/scene.py` (perf); never borrow the look. Read `core/narrate.py` (`solve`, `solve_steady`, `write_captions`) and top of `core/base.py` (STYLE keys) before script.json.

## 1 Identity
`python core/identity.py assign videos/<name>`; follow identity.json exactly; after the script sections `identity.py apply`, then `core/music_grid.py "music/<track>"`. Run `identity.py check` **before narrating** (channel gate: nothing three videos in a row, no reused wording, no catchphrase). Voices only `kokoro:am_michael` / `kokoro:af_heart`. If the story shape fits badly, swap for the least-used fitting one and say why in `brief`. **New central visual device** each video; never the zoom-out column, top-left readout panel, epic quote card, rewind loop, slot grid, card ribbon or any earlier one.

## Quality bar
Every frame thumbnail-worthy: one focal point, depth, no dead frames; something meaningful always moves, eased, never linear pops; one accent + two supporting colours; minimal large text; numbers animate in. **Easy to follow beats impressive:** highlight cued to the word, one new thing per shot, colour = one meaning, picture before name, recap before every turn; if a stunning shot hurts a step, simplify the shot.

## 2 Script (SCRIPT_CARD first)
`script_review.md` scored (all ≥ 4); **show the user and wait for OK before any scene code.** `verify.py` PASS/FAIL on every spoken number; hedge estimates. Kokoro ignores `*word*` (use `[0.4]`). Music `"structure": "steady"`: faint intro, silence on the wonder beat, full on payoff, low under the hardest step, full on the reveal.

## 3 Spec, stills, narrate, scene
**Spec first** (`core/SPEC.md`): after the script OK, write `shots.json`: per section the template + params from `core/SHOT_LIBRARY.md`; only shots marked `"custom"` get new code (new central device, new hero). Look: `python core/looks.py pick`, never a used preset. **Stills first:** before any full render, `peek.py` (2D) + `still3d.py` (3D) key frames (hook, each section's key frame, every hero shot) on one sheet; the user approves the stills, then render.
`python core/narrate.py videos/<name>`, once `--freeze` on the first approved narration; fixed times in `R(t)`; re-narrate without `--freeze` after script changes. Animate to `cue()`/`self.till()`.
**Perf:** static mobjects once + `.animate`; no dt-updaters; `redraw(fn)` not `always_redraw`, fresh mobjects returned; `glyphs()` not `Text` in redraws; merge dots; `segments()` not DashedLine; nothing important below y ≈ −3.
**Depth/hits:** never `set_opacity` a lit/grounded group; 3–5 `hit`s on hit words and the payoff only (calm sections `sparks=False, punch=False`); never a hit on an unchanged frame; never > ~1 s bare background; 2–4 transitions, one kind per video, never on a hit word; `self.world()` never for readable text.
**3D in every video:** core 3D where depth explains; hero shots (hook, reveal, finale; 2–4 of 5–60 s) elsewhere; flat explanations stay Manim. Follow VISUAL_CARD. Run `python core/shot3d.py videos/<name>` after every `render.py`; QA can't see inside 3D, look yourself. Scale/speed cheats get a small corner note ("NOT TO SCALE"), 2D too.

## 4 Render, check
`render.py --quality l --jobs 12` (fix OVERRUN > 0.2 s), `finish.py` 480p. **Preflight gate:** `python core/preflight.py videos/<name> --video <480p>` (qa + final_check + captions frames + contact sheet in one summary) must end PREFLIGHT PASS, or every WARN has a one-line reason, **before the user sees anything**; open its sheets. Then show the 480p draft; ask about the first 45 s. Fix every `core/qa.py` flag (HOOK, STILL, EMPTY, SPARSE, CLIP, CAPTION, HIT, OVERRUN) or justify in one wrap-up line; open every sheet. HD `--quality h` + `finish.py`, then `python core/preflight.py videos/<name>` again: fix every FAIL (clipping, loudness off −14 LUFS, dead air ≥ 1.5 s in first 45 s), fix/justify every WARN, look at frames with captions. `[1.0]`+ pauses keep a bed, never true silence.

## 5 Wrap up
`identity.py check` → IDENTITY OK, then `register`. `UPLOAD.md` like infinite_hotel's: 3 titles ≤ 60 chars; description (2-line hook, chapters from narration.json, first at 0:00, each ≥ 10 s; verified math only; AUTHENTICITY.md "HOW THIS VIDEO WAS MADE"; music credit; credits.json footage list; 3 hashtags, no #Shorts); tags, thumbnail text, pinned question (own form), settings, ready replies. **Two thumbnails (v2):** one bright real-looking 3D hero object (`thumb_<name>.tsx`, `thumbs_v2.json`, `core/thumb_make.py`), ≤ 4 words (one accent), never the title or answer; A and B different concepts; `core/thumb_sheet.py` check; write "Start with X". **No trailer** unless asked. **Reel in its own chat:** queue it in `.claude/skills/reel/SKILL.md`, tell the user to type `/reel <video>` fresh. **Authenticity check** (`.claude/skills/authenticity/SKILL.md`, lean single-video form); ask before any re-render. Set `SERIES.md` row `built`; stop.
