# MIXED5_BRIEF (2026-12-27): five standalone reels built in parallel

Reels: moon_orbit_sun (#65), galton_board (#66), plane_treadmill (#67), paper_tube (#68), bullet_drop (#69).
Plans: `videos/REELS_PLANS.md` → "65–74. Mixed ten" (read only your own entry plus the Look register and the Mechanic check).
Five builders run at the same time, one per reel. All paths below are relative to `Math_visual_generator/`.

## What to do
Follow `../.claude/skills/reel/SKILL.md` for a **standalone, short-only reel** (step 5b). The folder is `reels/<name>/`. It already exists, and REEL_STATUS already says `building`. Your plan entry exists, so don't re-plan; adapt it only where REEL_CARD's newer rules (Reel v2/v3, the satisfaction checklist, curiosity) or honesty require it, and say so.

Read first, and nothing broader:
- `videos/cards/REEL_CARD.md` (all of it);
- `videos/cards/VISUAL_CARD.md`;
- your entry plus the Look register in REELS_PLANS.md;
- the newest two entries of `channel/DATA_LOG.md`.

Then use one finished reel as your code reference (named in your prompt): its make_spec.py, reel.json, frame.json, verify.py, sheets.py, hd_finish.py and credits.json, and its hero in `three/src/shots/<ref>_reel.tsx`.

**Go as far as STOP 1 (the peek sheet), then stop.** Don't render the 480p draft until the user approves.

## Lessons from earlier reels (apply them all)
- Goals, in order: easy to understand → satisfying → stunning → premium. Frame 0 is the feed thumbnail: one bold hero, bright, the bet visible, ≤ 3 text items. Hook motion in 0–0.5 s (the kit's hook check measures it). Something new every 2–3 s, with no static holds. Payoff at 55–75%, held, shown as an event and not as a caption. The sound ends on a hit or a held chord, never a fade.
- The mute test is judged on feed-size frames: one hero big, one thing builds, the payoff looks different, no unit needed. Real objects in real light, not a toy render, a diagram or a busy mosaic. No black void unless the subject is space.
- Every number on screen comes from the true model (a seeded sim or a formula), and verify.py recomputes it. Disclose stylisation (time stretch, scale cheats) in UPLOAD.md later.
- Remotion: use `"gl": "angle"` in shots.json `remotion_flags` for heavy scenes. Peek via `core/reel/render.py reels/<name> overview 4`, then pull frames (multi-still peek on angle can crash). Cull big instanced scenes to the camera footprint from the start. Never wrap renders in `timeout`. Log render output to a file and check the exit code: piping through `tail` hides "remotion failed". Transient hangs and getCompositionId failures: re-run once.
- Python file I/O: always `encoding="utf-8"` (cp1252 is the default here).
- Header: the signature frame layout is fixed (`three/src/kit/frame.tsx`); choose the font, colour and entrance to suit your reel's world (REEL_CARD 2026-12-23 test), and write them in your register row.
- Standalone reel: there is no full video, so there's no "→ full video" line. Still end on the held answer.

## Working beside four other builders
- **Render lock.** Run every Remotion or Manim render (overview, peek, stills, draft) under the shared lock, in the background (run_in_background), and wait for the notification instead of polling:
  `until mkdir reels/.render_lock 2>/dev/null; do sleep 15; done; python core/reel/render.py reels/<name> overview 4 > reels/<name>/build/render.log 2>&1; rc=$?; rmdir reels/.render_lock; exit $rc`
  Hold the lock only while rendering. If the lock is older than 45 minutes and no render process is running (check the command lines), remove it.
- **Shared files** (`three/src/kit/heroes.tsx`, `core/spec.py` HEROES, `core/reel/sfx.py`, `three/src/shots/index.ts`): make only small, targeted Edit calls. If an edit fails because the file changed, re-read it and retry. Never rewrite a whole shared file. Put sfx voices in your own section at the end of sfx.py, with a unique prefix (mo_, gb_, pt_, tu_, bd_). Make a new look preset in `core/looks/<look>.json`.
- **Don't edit** `reels/REEL_STATUS.md` or `videos/REELS_PLANS.md`: put your Look register row and your Mechanic name in your report, and the coordinator adds them.
- Stop only processes you started. Don't commit or push. Don't touch other reels' folders, pizza_size, or the laptop-2 reels.

## At STOP 1, deliver
1. `reels/<name>/build/PEEK_SHEET.jpg`: frame 0 at feed size; stills at 0.5 s, 1.5 s and 3 s; the 50% moment; the payoff; the frames either side of the loop seam.
2. `reels/<name>/build/FEED_ROW.jpg`: your frame 0 beside the finished reels' frame 0s at feed size.
3. Open both and judge them yourself before reporting. "Would this stop a scroll as a still?" If the light is flat, the materials look like a toy, or frame 0 is weak, fix it first.
4. Run verify.py on what exists (the maths plus layout and safe-zone checks), with every Watch item marked PASS/FAIL.
5. Write `reels/<name>/HANDOFF.md`: current state, files, open issues, and the exact next steps (draft → HD → UPLOAD), so a fresh chat can continue.
6. **Report** (≤ 300 words):
   - peek and feed-row paths;
   - the mute test (the stranger's one sentence plus the 4 checks);
   - the text test, the stranger tests for the 3 s and payoff stills, and the satisfaction word;
   - Watch PASS/FAIL;
   - the Look register row (in the table's 6-column format) and the Mechanic name;
   - plan and fact changes, shared-file changes, and open issues.

---

# ROUND 2 (2026-12-27): Reel v4 rework, each reel in a fresh builder

Why: the user saw the five peeks. Every reel had the same text card, and none explained itself without reading. REEL_CARD now opens with **Reel v4** (read it fully: visual question, no-text test, ≥ 2 wows, structure menu, viral elements, satisfying end, text in the scene, and §9 "not a template"). Each reel's variety draw is already rolled and claimed (`python core/reel/variety_draw.py --show`). Use it, or argue in the report why one part clearly makes the reel worse; don't re-roll yourself.

**Start from** your reel's `HANDOFF.md`, its current files and its last peek sheet. Keep what works (the maths, verify.py, the honest facts, the look-pass upgrades), and rework the structure, the text and the wows. The render lock and shared-file etiquette from round 1 still apply.

**Text in the scene:** `frame.json` "type": {"form": "scene"} makes `three/src/kit/frame.tsx` draw only the N mark (added by the coordinator; don't edit frame.tsx). Your hero draws the header, answer and any counter in the world. Keep the header steps in frame.json, so the text test and verify still read them. Readability rules still apply (header ≥ 90 px cap height, story labels ≥ 60 px, ≤ 6 words, safe zones).

**At STOP 1 again, deliver:**
- `build/PEEK_SHEET.jpg` with a **second row of the same frames with all text off** (render with the hud/text props off, or a `notext` prop you add to your hero);
- `build/WOWS.jpg`: each planned wow frame big;
- `build/FEED_ROW.jpg`;
- verify.py passing;
- `HANDOFF.md` updated.

**Report (≤ 300 words):**
- the no-text sentences (frame 0: what's asked; payoff: what happened), judged only on the no-text row;
- each wow, with "would it alone stop a scroll?";
- the structure, text form and wildcard as built;
- the satisfaction word;
- the Watch list;
- the Look register row if it changed;
- open issues.

## Per-reel directives

### moon_orbit_sun: D On the brink · mission display · one unbroken shot · wows: light change on the beat, impossible camera
- **No-text fix:** before and while the Sun's edge closes in, the Moon visibly circles Earth with a fading trail, so "orbit" reads without the word. Earth and the Moon stay recognisable (the loupes are fine).
- **On the brink:** the tension is whether the Sun's edge reaches the far side of the orbit. Slow it right at the end (will it fall short?), then it swallows the Moon.
- **Text:** a spacecraft mission display (thin HUD type, reticles, telemetry ticks), no plate. Fix the dark top half of frame 0 as part of the visual question.
- **Wows:**
  - *Escalation (by ~40%), impossible camera:* e.g. a dive along the Sun's surface, or riding with the Moon as the wall rises behind it.
  - *Payoff, light change on the beat:* the frame floods with sunlight as the orbit goes inside.
- **One unbroken shot:** no cuts.
- **End:** settle with the orbit glowing inside the disc, room to spare shown by the picture.

### galton_board: A Bet → build → payoff · engraved plaque · colour drains to mono, the answer returns the colour · wows: chain reaction, strobe trail
- **No-text fix for "random":** early on, one highlighted ball leaves a strobe/ghost trail zig-zagging left and right through the pegs.
- **Text:** the question engraved on a brass plaque on the walnut frame; the count on a mechanical counter wheel in the plaque; the answer engraved or flipped in the same place.
- **Wildcard:** as the pile builds, the colour drains toward monochrome. When the formula curve locks onto the pile, the colour floods back (gold brass, red velvet, blue curve): the answer returns the colour.
- **Wows:**
  - *Chain reaction:* the gate opens, and a wave of balls floods the pegs.
  - *Strobe trail:* the single ball's path.
  - *Payoff:* the colour return plus the curve lock.

### plane_treadmill: C Fake-out · stencilled sign · top-down only · wows: strobe trail, light change on the beat
- **Fake-out (~35%):** the belt speeds up and the plane seems pinned in place (it looks like the belt wins). Then it creeps, then pulls clearly ahead.
- **Top-down only (this is also the no-text fix):** the camera looks straight down; the belt runs down the frame.
  - Fixed ground markers (painted bars or cones on the grass beside the belt) prove the plane moves through the air while the belt runs back.
  - Lift-off reads from above: the shadow separates from the plane and slides away, and the plane grows toward the camera.
  - If top-down truly kills the lift-off read after you try it, say so in the report with stills; don't silently drop it.
- **Text:** stencil paint in the world (a sign board beside the belt, or painted on the grass or the belt frame).
- **Wows:**
  - *Strobe trail:* ghost positions of the plane against the fixed markers, or the air streaks frozen as a trail.
  - *Light change on the beat:* e.g. a cloud shadow sweeps off, or the sun flares at lift-off.

### paper_tube: F Transformation · printed on the hero object · answer on the off-beat · wows: transformation, bullet-time
- **Strong suggestion: use ONE sheet.**
  1. Roll it tall and fill it with popcorn.
  2. Then the same sheet unrolls and re-rolls wide around the popcorn, and the level drops.
  This kills the "same paper?" doubt with no text, and the answer lives in the transformation.
  If you keep two sheets, lay one on top of the other first (edges match) as the no-text proof.
- **Text:** the question printed or handwritten on the paper itself; the answer printed on the wide tube. It ends the clutter of the header against the machine's red band.
- **Wows:**
  - *Transformation:* the re-roll.
  - *Bullet-time:* a freeze mid-fall of the popcorn as the tube widens, with a camera orbit.
- **Wildcard:** the answer lands on the off-beat.
- The fill still comes from the model and is measured on the drawn popcorn.

### bullet_drop: H Slow-mo dissection · floating type (no plate) · no header for the first 2 s · wows: split → merge, strobe trail
- **Real speed first (~1 s):** a face-off of two big bullets, the bang, both fall, and two puffs land too fast to judge. Then "again, slowly": the slow-motion replay is the reel.
- **No header for the first 2 s:** the picture asks alone (two big bullets side by side at the same height).
- **No-text proof: the textbook strobe image.** Ghost copies of both bullets at fixed time steps, with level lines joining each pair at the same height. The horizontal distance is compressed, and the reel says so in small print and in UPLOAD.
- **Wows:**
  - *Split → merge:* the two close cameras snap into one strobe picture at the payoff.
  - *Strobe trail:* the ghost copies themselves.
- **Fix the washed-out look:** dark, saturated copper bullets, rim-lit against the sky; tighter framing so each bullet is big; more contrast overall; solid rulers, not see-through bars.
- Keep the drop clamp, the flags, the 0.452 s physics, and no people anywhere.

---

# ROUND 2b (2026-12-27): Reel v4 rework of four FINISHED reels (australia_moon, betelgeuse_suns, penny_double, all_gold)

These were built to HD and marked ready to post, so this is the /reel skill's **fix mode**. The coordinator already backed up v1:
- `reels/<name>/<name>_reel_v1.mp4`;
- `reels/<name>/v1/` (UPLOAD.md, cover.png, frame.json, make_spec.py, shots.json, cuts.json, reel.json, verify.py, the hero tsx).

Never delete or overwrite those. v1 stays postable until the user approves v2. Rework in place, using everything in ROUND 2 above (the rules, the deliverables at STOP 1, the report). Start from the reel's own files and its `build/DRAFT_SHEET.jpg`, and read `reels/SIBLINGS_HANDOFF.md` only for your reel's open issues and facts. The variety draw is claimed (`python core/reel/variety_draw.py --show`).

## Per-reel directives

### australia_moon: A Bet → build → payoff · projected light · split screen as the main view · wows: impossible camera, scale jump
- **Without text it is already close.** The Moon laid over a country, and Australia's coast poking out at both sides, reads well. Keep that overlay as the payoff picture.
- **Split screen:** e.g. left half the real Moon, right half the country at the same scale, each measured. At each test the halves slide together into the overlay (split → merge is the verdict). The final merge onto Australia is the payoff, with Australia's coastline glowing where it sticks out beyond the disc.
- **Text:** the question and labels as light projected onto the globe or Moon surface, no plate.
- **Wows:**
  - *Impossible camera:* e.g. the Moon lowered from orbit down onto Earth, its shadow growing.
  - *Scale jump:* e.g. a pull-back to show both bodies at true scale.
- **No-text check:** the UK and India steps must be recognisable by their outlines. If a country isn't recognisable at feed size, cut that step and keep the ladder short.

### betelgeuse_suns: E Reveal pull-back · neon sign · hand-made prop look · wows: chain reaction, light change on the beat
- **Wildcard:** a hand-made diorama (a papercraft/clay solar system on a dark stage, wire orbits, a paper Sun), lit like a stop-motion set. Betelgeuse is a huge glowing fabric or paper-lantern sphere that swells through it. Keep the true orbit radii and Betelgeuse's size honest; the materials are the style. If this clearly looks cheap after a real try, say so with stills.
- **Reveal pull-back:** start tight on a mystery detail (e.g. tiny Earth on its wire, with a red glow creeping across it). Then pull back: Betelgeuse has replaced the Sun and fills past Mars. The reveal is the answer.
- **No-text fix:**
  - Earth must be recognisable (a blue marble bead, not a labelled dot), and visibly swallowed.
  - "Where the Sun is" must be visible: the small Sun is lifted off and the giant takes its place.
  - The 446 million suns is confirmation only.
- **Text:** a neon sign in the scene (a flickering red neon header on the stage wall).
- **Wows:**
  - *Chain reaction:* the planets' wire orbits are swallowed one after another, Mercury → Venus → Earth → Mars, each popping its light out.
  - *Light change on the beat:* the stage floods red as Earth goes in.

### penny_double: C Fake-out · paper label / tag · top-down only · wows: perfect fit / click, transformation
- **v1 fails the no-text test worst.** The money question lives only in the dollar counter, and the briefcase vs a coin stack isn't a value comparison you can see.
- **Fix with one unit:** show the $1,000,000 as a ghost pile of pennies of the same value: 100,000,000 cents. Compute its real volume (US cent 2.5 g, 19.05 mm × 1.52 mm, packing honest), and verify.py checks it.
  - The doubling pile is day n alone, 2ⁿ⁻¹ cents.
  - The fake-out: the doubling pile stays laughably small for 20+ days (the million looks certain to win).
  - Then on day 28 the doubling pile visibly overtakes and overflows the ghost million: the perfect-fit/click moment as it fills the ghost exactly between day 27 and 28.
  - Day 30 dwarfs it.
- **Top-down only:** volumes and footprints read well from above, and the ghost cube against the growing pile is very clear. The day-30 height can be shown by the pile rushing up at the camera, or by its shadow. If top-down kills the final wow, argue with stills.
- **Text:** paper labels or tags in the world (a price tag on each pile, the day as a tear-off calendar tag).
- **Wows:**
  - *Transformation:* e.g. the briefcase of bills dissolves into its ghost penny pile at the start.
  - *Perfect fit / click:* the overtake.
- Keep "day 30 alone vs running total" stated once in small print.

### all_gold: D On the brink · stencilled sign · macro lens throughout · wows: true-scale surprise, cutaway / x-ray
- **Wildcard:** a shallow depth of field throughout (a tilt-shift miniature feel). The whole stadium reads like a model, so the gold cube's true size relative to it pops. Keep the night-stadium look, the real-gold material and the true volume (224,200 t, a 22.6 m cube).
- **On the brink:** set up the target picture. A faint ghost of the stadium bowl filled to the brim, plus a fill-line rising on the stands, is the "will it fill?". Gold pours or pours in bars and rises, then stalls far short. The visible gap between the cube and the brim is the answer (it fills just the centre).
- **Text:** stencilled paint in the world (e.g. on the pitch or a stand wall), no plate. The kicker "FAMOUS CLAIMS, TESTED" can move into the stencil style.
- **Wows:**
  - *True-scale surprise:* the cube compared with a goal or a player-size marker, then against the bowl.
  - *Cutaway / x-ray:* the Earth's-core coda as a real cutaway with gold glowing in the core. Today it reads as a generic orange cutaway, so make it unmistakably gold, or drop it if it can't pass the no-text test.
- Keep the World Gold Council sourcing and "ERAS ESTIMATED".
