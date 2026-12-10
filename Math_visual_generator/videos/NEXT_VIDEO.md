# Build the next series video, start to finish (one video per chat)

Run this in a **fresh chat** for each video. One video per chat keeps the context small, so the run is cheap.
Prompt: `Build the next video in Math_visual_generator/videos following NEXT_VIDEO.md. Keep it lean.`

## 0. Pick
- Take the first row in `SERIES.md` whose Status is `rebuild` or `idea`, and work in `videos/<folder>/`.
- `rebuild` (a video made before the v2 pipeline): first move the old mp4 to `build/<name>_v1.mp4`. Keep
  `verify.py` and the verified facts, but build everything else fresh, starting with `identity.py assign`.
  Write a new script and scene in the new identity; don't patch the old scene.
- Read `videos/infinite_hotel/` (script.json, scene.py) as the reference build: it is the user's favourite (one
  persistent world, characters, rule cards, a guided proof walk). Also see `videos/card_shuffle/scene.py` for
  depth and hits, and `videos/paper_fold/scene.py` for the perf patterns. Borrow techniques, never the look.
- Read `core/narrate.py` (`solve`, `solve_steady`, `write_captions`) and the top of `core/base.py` (the STYLE
  keys) before writing script.json.

## 1. Identity: assigned, not chosen (the user wants no two videos to feel alike)
```
python core/identity.py assign videos/<name>     # -> identity.json: 16 axes, least-used options, never the previous video's
```
Follow `identity.json` exactly. It sets palette, background texture, fonts, caption preset, transition, camera
style, hit style, story structure, opening, ending, grade, voice and music, and `brief` says how to apply each
one in the scene. After writing script.json's sections, run `python core/identity.py apply videos/<name>` to merge
the style, grade, captions, voice and music into script.json. Then run `python core/music_grid.py "music/<track>"`
for the bar grid.
- **Run `python core/identity.py check videos/<name>` now, before narrating.** Besides the per-video check it
  gates the whole channel (see `videos/AUTHENTICITY.md`): no look/story/opening/ending/music used three videos in
  a row, no wording reused from an earlier script, and no catchphrase forming in the opening or closing. Fixing
  these now costs a few words; after the render they're only reported, never a reason to re-render.
- Voices: the channel has exactly two narrators, `kokoro:am_michael` and `kokoro:af_heart` (the user's choice).
  `assign` alternates them. Never use any other voice.
- `story` and `narration` set how the video tells its story (shapes and styles are defined in `SCRIPT_GUIDE.md`).
  Content comes first: if the assigned story shape fits the topic badly, swap it for the least-used shape that
  fits, and write one line in identity.json's brief saying why.
- Also invent a **new central visual device** for the topic. Check the earlier videos' scene.py files: do not
  reuse the zoom-out column, the top-left readout panel, the epic quote card, the rewind loop, the slot grid, the
  card ribbon, or any device from an earlier video.

## Quality bar: it must look expert-made (the user won't compromise on this)
- Every frame should be thumbnail-worthy: one clear focal point, depth (layers, glow, soft shadows), and no empty
  dead frames.
- Something meaningful moves at all times. Nothing should feel like a slide of text and equations; show the idea
  instead of writing it.
- Use eased, physical motion (follow-through, staggered LaggedStart). Never linear pops.
- Keep one colour story: 1 accent and 2 supporting colours, used consistently.
- Text is minimal, large, and placed on a layout grid. Numbers animate in rather than appearing.
- Before the final render, ask: would a top math channel post this frame? If not, redesign that section.

## Voice and captions (script.json)
- Voice markup in section text, removed before captions and cues: `[0.6]` = a 0.6 s pause (a beat before a
  reveal); `*word*` = emphasis, but **Edge voices only**: it records the word as its own clip. With Kokoro it
  sounded like "...get a | Room." (a gap, then a one-word sentence), so narrate.py ignores `*` for kokoro.
  Emphasise with a `[0.4]` pause or by ending the sentence on the key word. Use pauses generously in the
  wonder beats (a `[1.2]` after the question works well).
- `"voice"`: set by identity.py, either `kokoro:am_michael` or `kokoro:af_heart`, nothing else. Vary delivery through
  the narration style, the pacing (`"rate"`) and the pauses instead.
- `"captions"` motion keys: `pop` (scale % of the spoken word, 100 = off), `pop_ms`, `fade_in` (ms), `rise` (px
  the card slides up), `num_color` (number words always in this colour). Vary these per video, like the font.

## 2. Script and math: the most important step (read `SCRIPT_GUIDE.md` first, every time)
- Follow the guide's spine: hook → the problem (felt, with a pause) → explanation ladder with everyday examples
  and the why → tension and turn → payoff → an ending that echoes the opening.
- Write `script_review.md` with the guide's 10-point score table; every score must be ≥ 4. **Show the user the
  script and the scores, and wait for their OK before writing any scene code.**
- `verify.py`: check every number the narration says, and print PASS/FAIL. Fix the script until all pass.
  Hedge estimates on screen ("roughly", "about"). Never state an unverified fact.
- **Script and story are the key (user feedback on infinite_hotel v1, "too fast, no hook connection").** Get the
  user to review the script text before building scenes. Rules:
  - **Start from something familiar** the viewer already believes or knows (an ordinary full hotel, "the Moon
    drawn next to the Earth"). Then state the problem so clearly that it feels impossible.
  - **Ask, then wait.** Pose the question, pause (`[1.2]`), and list why it seems impossible. Only then reveal.
    Never answer within 2 s of asking.
  - **Explain why each step works**, not just what it does; contrast it with the ordinary case.
  - **Escalate the stakes** step by step, include a false sense of victory ("it can take anything... right?"),
    then the turn ("Not quite.").
  - **Give the hardest idea the most time.** Never speed up there.
  - **Pace: about 2.4–2.6 words/s while speaking, about 2.0–2.3 overall with the pauses** (kokoro with
    `"rate": "-8%"`). The five built videos range 2.4–2.6 while speaking; paper_fold's 2.95 was too fast.
    A section can set its own `"rate"` to override the video's. bayes_test used this to keep its opening even.
  - **Length: aim for 5–8 min when the topic has depth**, built as two acts (the spine, then a depth section
    that raises the stakes). Never pad, never slow down: follow "Long and gripping" in SCRIPT_GUIDE.md, and
    score gate criterion 11. Naturally short topics (pigeonhole, missing_square) stay short. Planets_gap's
    narration and infinite_hotel's structure are the references the user liked.
  - Use original wording, and end on a payoff line that echoes the opening.
- **Music only where it helps** (`"structure": "steady"`): each `song.parts[k]` takes `"gain"` (0 = silence,
  0.4 = low bed, 1 = full) and an optional `"fade"` (s). Each part starts on its section's `"hit"` word. Pattern
  from infinite_hotel: faint intro under the hook, **silence for the wonder beat**, full on the first payoff, low
  under the hardest explanation, full again on the big reveal. Pick a track whose loud entries can land on those
  words (run music_grid.py and look for clear build/breakdown/return bars).

## 3. Narrate, then write the scene
Reference build for long-form: `videos/infinite_hotel/scene.py`. Its helpers now live in `base.py` (see "Shared
helpers" below), so don't copy them. Prefer `cue()` times wherever possible.
```
python core/narrate.py videos/<name>            # -> build/narration.json, captions.ass, narration.wav
python core/narrate.py videos/<name> --freeze   # once, on the first approved narration: build/layout_ref.json
```
narrate.py warns if `script_review.md` has no "Approved by user" line, or if the voice isn't one of the two.
Time every animation to word cues from narration.json with `cue(section, word, k)` and `self.till()`.
Perf rules (these matter, renders get 10x slower without them):
- Build static mobjects once and move them with `.animate`; avoid dt-updaters.
- Use `redraw(fn)` (not `always_redraw`) and `glyphs()` (not `Text`) for anything redrawn every frame.
- `redraw` fn must return fresh mobjects, never reused ones (otherwise you get ghost duplicates).
- Merge many dots into one VMobject; don't use DashedLine in redraws (use `segments()`).
- Keep captions' zone clear: nothing important below y ≈ −3.

Camera (in `base.py`; plan every shot in one `camera_plan()` method called right after `init_stage()`):
- `self.shot(t, focus, zoom, dur)` glides the whole frame at time t (focus = point or mobject; `track=True` follows
  it); `self.wide(t)` returns to the full frame; `self.punch(t, amount, shake=…)` is a push-in reaction on hits.
- `self.pin(mob)` keeps HUD elements (readouts, titles, tallies) fixed on screen while the camera moves.
- `"camera_drift": 1.0` in `style` adds slow handheld breathing, so no frame is ever dead.
- Rules: start close on a big subject (the hook frame); go wide when the layout grows; push in on the detail the
  narration names; punch on hits; end on the opening framing so the loop is seamless. Never crop text: pin it,
  or frame it fully.

Depth & light (in `base.py`): Cairo has no blur, so these stack translucent outline layers into soft edges.
- `grounded(mob)` / `shadow(mob, offset, reach, opacity)`: a soft drop shadow, so objects sit on the surface.
  Bake it into reusable pieces (e.g. a card's first submobject), so overlaps stack with real depth. Stacks of
  identical pieces need a faint per-piece opacity, or the shadows add up to a black slab.
- `lit(mob, color, reach, strength)` / `glow(...)`: light the object emits. Use it for the accent colour only
  (key numbers, the payoff line, the hero object), not for everything.
- Never call `set_opacity` on a lit/grounded group: it flattens the halo into a solid block. Fade it with a
  per-part opacity scaler (like card_shuffle's `win`) or FadeIn/FadeOut.
- The halos cost render time (card_shuffle went from 75 s to 143 s at 480p). Avoid them on things redrawn every
  frame in large numbers.

Hit moments (in `base.py`): `self.hit(t, at, color, power, sparks=, ring=, flash=, punch=, sfx=)` layers a soft
light flash, a shockwave ring, sparks and a camera punch at time t (all clock-driven, so chunk-safe).
- Use 3–5 per video, only on the script's `hit` words and the payoff. Too many and none of them land.
- Calm sections (breakdowns) get `sparks=False, punch=False`: light only. Drops get full power.
- Never leave a hit word on an empty or unchanged frame; QA's HIT check enforces this.
- Bridge sections: the next visual arrives while the last one leaves. Never more than ~1 s of bare background
  (QA's EMPTY check).

Shared helpers in `base.py` (from infinite_hotel; use these instead of re-writing them):
- `self.win(mob, t_in, t_out)`: a clock-driven fade that is safe for lit/grounded groups; `self.run_to(t)`.
- `self.card(mob)` / `self.hud(mob, t_in, t_out)`: rule cards and insets on a soft panel that suits the palette
  (pinned on screen for `hud`). `self.screen(group)` keeps redraw content on screen while the camera moves.
- `Actor(pos, color).mv(t0, t1, to, lift).tint(t, color)`, read with `.at(t)` and `.color(t)`: keyframed
  characters and tokens, pure functions of the clock, drawn inside a `redraw()`.
- `ease`, `gate`, `bump`; `cue()` is cached, so it's cheap inside per-frame functions.
- **Re-narration-proof timing:** after the first narration, run `python core/narrate.py videos/<name> --freeze`.
  Write fixed times against `build/layout_ref.json`, wrapped in `R(t)`. When the script or pacing changes (the user
  reviews scripts, so it will), re-narrate without `--freeze`, and every camera move stays on its words.
- `self.world(mob)`: marks world text the camera may crop on purpose (door numbers down a corridor, ruler
  ticks), so QA's CLIP check skips it. Never use it on signs, labels, rule cards or numbers the viewer must read.
- Text cropped by the frame edge was the main flaw left in infinite_hotel v2 (the NO VACANCY sign at 16, 104 and
  215 s, the ledger at 166 s, the "new name" row under the captions at 180 s). QA now names these exactly: frame
  that text fully, pin it, or shrink it.

Transitions (in `base.py`): `tm = self.transition(t, kind, dur, at=…)` draws over everything, on screen.
- Kinds: `wipe`, `wipe_up`, `shutter`, `iris` (closes on screen point `at`), `dip`. Set the video's default in
  `style.transition` (and optionally `transition_color`). Pick one look per video, so it differs between videos.
- The screen is fully covered from t + 0.42·dur to t + 0.58·dur: put camera cuts and content swaps there.
- Use 2–4 per video, at the big section changes. Not between every section, and never on top of a hit word.

3D shots (GPU, `three/` + `core/shot3d.py`; learned from Longform's heliosphere prototype):
Cairo can't do real depth. Where the story is truly 3D (a globe, a helix, a drill bit cutting, a camera flying
around an object), a shot written in three.js replaces that stretch of the Manim render. You get real perspective
and lighting, rim-lit glass and atmospheres (`fresnelMat`), cheap additive glow (`Glow`), star fields, and crisp HUD
labels pinned to 3D points (`Tags`, which hides a label when its point goes behind an object).
- **Only where 3D is the explanation**, not decoration: 1–3 shots per video, 5–60 s each. Flat ideas stay in
  Manim, which is clearer for them. Topics that need 3D: antipodes (the globe), square_drill (the drill bit
  turning in its guide), falling_slinky (the helix), rope_earth (rope around a real Earth). galton_board could
  use one.
- Write the shot as `three/src/shots/<video>_<what>.tsx` and register it in `three/src/shots/index.ts`. Start from
  `demo_globe.tsx` and `three/src/lib.tsx`. Time it with `cue(p, word)`, the same word cues as Manim, relative to
  the shot's start. Use the video's palette (`p.palette`) so the cut is seamless, and keep labels out of the
  caption band.
- `script.json`: `"shots3d": [{"comp": "<video>_<what>", "start": "section", "end": "section:word", "fade": 0.5,
  "props": {...}}]`. Make the Manim picture at both ends match the shot's first and last frames, or cover the cut
  with a transition.
- After every `render.py`: `python core/shot3d.py videos/<name>`. It keeps the 2D render as `silent_2d.mp4`, splices
  the shots into `silent.mp4`, then finish/trailer/thumbnail work as usual. Shots are cached. A 6 s shot at 1080p60
  takes about 2–3 min. QA doesn't see inside 3D shots: look at frames from them yourself.
- Any picture that cheats on scale or speed gets an honest note on screen, small, in a corner: "DISTANCES
  COMPRESSED", "SPED UP 1000×", "NOT TO SCALE". This applies to 2D scenes too.

## 4. Render, check, finish
```
python core/peek.py videos/<name> build/peek.png <t1> <t2> ...     # seconds: single frames, no render (clock-driven scenes)
python core/render.py videos/<name> --quality l --jobs 12          # fix every OVERRUN > 0.2 s
python core/contact_sheet.py videos/<name>/build/render/silent.mp4 videos/<name>/build/sheet.png <t1> <t2> ...
python core/finish.py videos/<name> build/render/silent.mp4 build/preview_480p.mp4   # draft with sound
python core/render.py videos/<name> --quality h --jobs 12 && python core/finish.py videos/<name>
```
**Show the user the 480p draft before the HD render, and ask about the first 45 s especially.** bayes_test made
a full HD final, then the user sent the opening back twice. Each round meant a rebuild, re-narration and
re-render (about 15 min per HD render). A draft costs a few minutes.
Every render ends with `core/qa.py` (you can also run it alone: `python core/qa.py videos/<name>`). It writes
`build/qa/report.txt` and labelled contact sheets at each section start, hit word, and at least every 6 s.
**Fix every QA issue before the high-quality render** (HOOK, STILL, EMPTY, SPARSE, CLIP, CAPTION, HIT, OVERRUN),
or write one line in the wrap-up explaining why a flagged stretch is intended. Open and look at every sheet.
- `CLIP` and `CAPTION` are exact: during the render every Text/Tex/glyph mobject is checked against the camera
  frame, so they name the text that is cut by the edge or sits under the captions (worlds running past the frame
  are fine and not flagged). `CAPTION … busy caption band` means a large busy shape sits behind the captions:
  check that they are readable there.
- `SPARSE` usually means thin lines on a big empty background (time_dilation's graphs): give the frame a
  subject with mass (a filled shape, a glow, a card), or push the camera in.
QA can't see overlaps, ghosts or ugly layouts. Then check the final mp4: loudness about −14 LUFS, and a couple of
frames with captions on.

## 5. Wrap up
```
python core/identity.py check videos/<name>      # must print IDENTITY OK (fails if > 4 axes match an earlier video)
python core/identity.py register videos/<name>   # records it in videos/identities.json for the next video
```
Write `videos/<name>/UPLOAD.md` in the same format as `videos/infinite_hotel/UPLOAD.md`:
- 3 titles (≤ 60 characters);
- a paste-ready description: a 2-line hook, chapters from narration.json's section starts (the first at 0:00, each
  ≥ 10 s), "The math in this video" with only verify.py-checked numbers, a synthetic-voice note, a music credit,
  and 3 hashtags (no #Shorts: the videos are landscape);
- tags, a thumbnail frame and text, a pinned-comment question, settings and ready replies.

Make two thumbnails for YouTube's A/B test: write `videos/<name>/thumbs.json` (two variants with different
hooks, e.g. the paradox vs the number) and run `python core/thumbnail.py videos/<name>`. Rules: one big subject,
2–3 words of huge text that don't repeat the title, nothing in the bottom-right corner (the duration badge). Open
`build/thumbs_preview.png` and check that the phone-size copy is readable, then list both in UPLOAD.md.

Make the vertical trailer (a YouTube Short that sends viewers to the full video):
`python core/trailer.py videos/<name>`. It writes `<name>_vertical.mp4`, 1080×1920: hook title, the graded video,
big word captions, and an end card. The layout (`stack`, `poster` or `under`) comes from identity.json via
script.json `"trailer": {"layout"}`, so the channel's Shorts rotate looks; keep it. By default it ends on the hook's first question (a cliffhanger);
set `"trailer": {"start", "end", "title"}` in script.json to choose another stretch. Mark the key number in the
title with `*…*`. Watch it once on a phone-size preview. In UPLOAD.md, add: upload it as a Short and set its
"Related video" to the full video.

Set the row's Status to `built` in `SERIES.md`, and stop. Don't start the next video in the same chat.

## Identities used so far
Kept in `videos/identities.json`, written by `identity.py register`. If the music menu runs out, `assign` warns:
add new royalty-free tracks to `music/` rather than reusing one.
