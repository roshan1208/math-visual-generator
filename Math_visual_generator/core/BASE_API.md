# BASE_API: scene-writing reference (moved out of NEXT_VIDEO.md; Grep it, do not read whole)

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
- **Every video uses 3D (updated 2026-12-13: the user wants videos as visually appealing as possible).**
  - **Core 3D** where depth *is* the explanation (a globe, a helix, a drill bit, a pattern on a curved body).
  - **Hero shots in every other video:** the hook, the key reveal and the finale as premium 3D (real materials,
    light, a moving camera), usually 2–4 shots of 5–60 s.
  - Flat *explanations* stay in Manim, which is clearer for them. If a 3D shot would make a step harder to follow,
    lock its camera side-on or top-down so it reads flat but looks premium.
  - The per-video plan is in IDEAS_NEXT15.md "3D shots"; follow it and add hero shots where it says none.
  - **Make it look as amazing as the reels** (decided 2026-12-13): the "Premium look" rule at the top of REELS.md
    applies to every video too (hero subject, real light and materials, eased camera moves, motion blur, a graded
    palette from the identity, designed sound). Aim for 3D across a large share of the runtime (every section that
    has a physical object, place or shape), with 2D for the explanations that read better flat.
  - **Thumbnails:** bright or high-contrast, one real-looking hero object (a 3D hero still via core/still3d.py), at
    most 4 words. Never a dark flat graphic like the early uploads (screen_yellow's bright lemon beat them 4–10×).
  - **Maximum visual quality (2026-12-14): read `VISUAL_STANDARD.md` before writing any 3D shot and follow it**
    (look-dev stills approved by the user before animating, real data and measured materials, HDRI light,
    physics-computed motion, true motion blur, supersampled hero shots, a 100% crop check before HD).
  - **Real photos and footage wherever the real thing exists (2026-12-14): `VISUAL_STANDARD.md` §9.** Public-domain
    or openly licensed only (NASA, NOAA, USGS, NIH, Library of Congress, Smithsonian CC0, Pexels/Pixabay minus
    anything AI-generated, CC BY with credit; never BY-SA/NC/ND or anything from other creators). Use them at the hook,
    for real evidence, the try-it and the callback ending, and match-cut each into its 3D replica or diagram. Log
    every file in `credits.json`.
- Write the shot as `three/src/shots/<video>_<what>.tsx` and register it in `three/src/shots/index.ts`. Start from
  `demo_globe.tsx` and `three/src/lib.tsx`. Time it with `cue(p, word)`, the same word cues as Manim, relative to
  the shot's start. Use the video's palette (`p.palette`) so the cut is seamless, and keep labels out of the
  caption band.
- `script.json`: `"shots3d": [{"comp": "<video>_<what>", "start": "section", "end": "section:word", "fade": 0.5,
  "props": {...}}]`. Make the Manim picture at both ends match the shot's first and last frames, or cover the cut
  with a transition.
- After every `render.py`: `python core/shot3d.py videos/<name>`. It keeps the 2D render as `silent_2d.mp4`, splices
  the shots into `silent.mp4`, then finish and thumbnail work as usual. Shots are cached. A 6 s shot at 1080p60
  takes about 2–3 min. QA doesn't see inside 3D shots: look at frames from them yourself.
- Any picture that cheats on scale or speed gets an honest note on screen, small, in a corner: "DISTANCES
  COMPRESSED", "SPED UP 1000×", "NOT TO SCALE". This applies to 2D scenes too.



## Voice, captions, music markup (from NEXT_VIDEO.md "Voice and captions" and script rules)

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

