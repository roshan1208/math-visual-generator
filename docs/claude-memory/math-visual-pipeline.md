---
name: math-visual-pipeline
description: "Math visual videos: v1 6/10; v2 liked but voice robotic/disconnected; v3 (Ava voice, voice-led timeline, cold-open hook, captions, loop) built in Math_visual_generator/v3; gotchas"
metadata:
  node_type: memory
  type: project
  originSessionId: afd2218b-ad81-43ba-99cd-f6ffebe5193a
  modified: 2026-12-08T16:13:12.647Z
---

On 2026-12-06 the user proposed a new pipeline for math/physics "interesting fact" videos. Their reference was Alan
Becker's "Animation vs. Math", the orange stick figure fighting equations. Decisions from that conversation:

- **No clone.** Do not copy the stick-figure-vs-math style. It is someone's signature franchise (copyright and
  "unoriginal content" risk), and hand-keyed character acting can't be automated at that quality.
- **Format:** wordless or near-wordless visual math and physics set to music. This is the visual-proof niche, built
  with Manim; the shorts pipeline already has a Manim kit in `pipeline/animations.py`. It also removes the AI-voice
  problem.
- **Length:** 3–4 min, one idea per video, with a question → build-up → reveal structure. Cut 45–60 s Shorts for
  discovery.
- **Risks to design for:**
  - Math correctness: automated render-and-inspect, plus my own math check.
  - Retention without narration: no dead frames.
  - Repetitive-content flags: reuse the per-episode look system idea.
  - Topic choice: pick only strongly visual topics.
- **Next step agreed:** a ~90 s prototype on one topic, for example a visual proof that e^iπ = −1 in an original
  style, built in a FRESH chat on Opus 5.5 at high effort. Only build the full pipeline if the user finds the prototype
  engaging.

**Why:** the user wants real, honest feasibility before committing to a direction.
**How to apply:** start with the prototype. Keep cost discipline: every LLM call goes through a lean tier per
[[llm-cost]].

**Prototype status (2026-12-06):** built `Math_visual_generator/prototype/` — 90 s e^iπ = −1 via compounding
(1+iπ/n)^n (right-angle walk → semicircle), "ember & ice" look, music "Patrick Patrikios - Crazy" (100 BPM, F minor,
quiet intro to 9.6 s, breakdown 57.6–60 s used for the n→∞ suspense; all events on the 0.6 s beat grid). User verdict
(2026-12-06): visuals 6/10, target 8–9/10. They want **voice narration** (reverses the wordless decision) and a
**catchier beat** in the music. I proposed a v2 on the same topic: Edge Aria narration with word-timestamp-synced
animation, a story rewrite (intuition scene, fewer n-blocks, longer climax), camera direction, a bloom/grain post
pass, motion polish, and a bar-edited music track. Open questions put to the user: music source (they supply tracks vs
procedural), voice (Aria vs Sonia), v2 length of about 90–120 s.
Technical lessons (non-obvious):
- `render.py` splits plays into `-n a,b` chunks rendered in parallel (skipped plays still advance time + updaters);
  90 s at 1080p60 takes minutes instead of hours. Split long eased plays into sub-plays so chunks balance.
- Per-frame cost killers in Manim: `plane.n2p` per point, `Polygon`/`Line` per segment, `set_points_smoothly`;
  vectorize with numpy + one multi-path VMobject (300 ms → 3 ms/frame).
- `self.sfx()` logs → events.json → `mix_audio.py` places procedural SFX sample-accurately, notes in the track's key.
- ReplacementTransform targets take the source's draw slot; z_index didn't fix a backdrop covering them — add the
  backdrop first, then `bring_to_front` the glyphs.
- When piping `render.py | grep`, `&&` follows grep's exit code — a failed render silently remixed the old video once.

**v2 built (2026-12-06), `Math_visual_generator/v2/euler_v2.mp4` (2:18), awaiting user verdict.** I picked
Vibe Tracks "Golden" (128 BPM, G major, 8-bar phrases at 14.527+15k s) plus Edge Aria narration. The user
supplied 5 Audio Library tracks in `Math_visual_generator/music/`. The user's reference clip in Downloads was an
Animation vs. Math re-upload: we cannot use its audio. The lesson taken from it is SFX on every action and a building
score.
Pipeline: script.json (one narration line per musical phrase, music phrase edits), narrate.py (Edge word timestamps),
scene.py (camera trackers, word cues), render.py, finish.py (bar-cut music, voice/music balance, SFX, grade).
v2 gotchas:
- edge-tts 7.2.8 got a 403. Upgrading to 7.4.2 fixed it. v7 needs `boundary="WordBoundary"`.
- Non-frame-multiple run_times drift picture vs audio. The play override quantises to k frames and passes
  run_time=(k-0.5)/fps.
- An ffmpeg screen-blend in YUV turns everything purple. Use `format=gbrp` first, and blur at 1/4 resolution with
  explicit dimensions (full-res gblur ran at 7 fps).
- Track loudness: the raw music sat 9 dB above Edge speech. finish.balance() normalises the voice and ducks the music
  15 dB under it.

**v2 verdict and v3 (2026-12-07).** The user liked v2's quality but found the voice robotic and disconnected
from the visuals, and wanted a stronger opening hook. My diagnosis:
- Aria is flat.
- Each line sat in a fixed 15 s music box, leaving dead air.
- Some animations fired on the beat instead of on the spoken word.
- There was no on-screen text.

In a 7-voice audition the user liked Edge **en-US-AvaMultilingualNeural** and **Kokoro af_heart**. I chose Ava:
Edge gives word timestamps and Kokoro does not. v3 is in `Math_visual_generator/v3/` (euler_v3.mp4, about 2:01):
- **Timeline:** the voice leads. Sections run back to back. The hook's "minus" lands on Golden's bass entry (14.527).
  The drop comes exactly 32 bars later, with the slack spread over the gaps. The suspense is trimmed to whole bars.
- **Hook:** a cold open on the payoff.
- **Loop:** the last frame is the first frame.
- **Captions:** ASS word-highlight captions via libass, burned in after the grade.
- **Voice:** EQ, compression and a small-room IR.

v3 gotchas:
- Edge sometimes merges two words into one boundary, e.g. "i. Multiplying". narrate.split_merged handles it.
- Manim pauses an animated mobject's updaters. FadeOut or Create during a camera move leaves ghost copies. Fade with
  the camera still, or animate an opacity tracker.
- A silent `till()` overrun used to drift the timeline. It now prints OVERRUN, and render.py surfaces it.
- The ffmpeg subtitles filter needs a relative path on Windows: run with cwd=build and use fontsdir.

**Series (2026-12-07).** The user liked v3 and asked for "10 most engaging math/physics ideas" as videos, each
with a hook, a proper explanation and an epic conclusion. Decisions:
- Each video gets bespoke scene code, so build them one at a time, not all 10 at once.
- The shared engine is `Math_visual_generator/core/` (base.py, narrate.py, render.py, finish.py, music_grid.py).
- Each video lives in `videos/<name>/` with its own script.json, scene.py and verify.py.
- The list and status are in `videos/SERIES.md`.
- #1 time_dilation uses "Beat Your Competition" (128 BPM, D major, so key_shift is −5).

Engine gotcha: in Manim's skipped plays, updaters get one big dt. Time-integrated state (ship position, photon
phase) must be precomputed as a pure function of time (ShipSim), or the parallel chunks jump at their boundaries.

**Series list v2 (2026-12-07).** The user asked for ideas "people must click to watch". SERIES.md was replaced
with a click-first list: paper fold → Moon, card shuffles (52!), Earth tunnel, Monty Hall, birthday, 0.999…=1,
infinite hotel, black hole, sky blue, 4D cube. The user said "lets do this", and #1 `paper_fold` was built next:
- **Music:** Dyalla "GTA Type Beat", 89 BPM, A major (key_shift +2). It has two breakdown → return spots
  (23–31 s and 110–118 s), which map onto the drop and the reveal.
- **cold_open:** a new narrate.py song flag. The voice is alone until the anchor word, then the music hits.

Per-frame perf gotchas (fixed 330 → 20–50 ms/frame):
- A `Text` copy is a deepcopy, ~90 ms. Use base.glyphs() (cached outlines, one VMobject) inside redraws.
- always_redraw's become() point-aligns old vs new every frame. Use base.redraw(), which swaps the child instead.
- Hundreds of Dots cost one draw call each, even at opacity 0. Merge them into one VMobject per tier, and leave
  them out of the frame while invisible.

**infinite_hotel built (2026-12-08):** a perspective corridor device (room s at depth 0.8^(s-1); guests live in slot space, so n→n+1 and n→2n just interpolate s), a Cantor ledger for act two, paper/Century Gothic/dip/kinetic, Edge Emma, "The Universe" (91 BPM, no real breakdown, so the suspense uses the quiet intro bars via breakdown_end = first_bass). 100 s, −13.8 LUFS. Gotchas:
- Edge TTS outside narrate.py needs `truststore.inject_into_ssl()` because of corporate TLS.
- cue(word, k) counts every earlier occurrence ("all" in "all rooms", "guest" in "guest one's"), so pick k carefully.
- Century Gothic has no "⋮"; it renders as tofu, so use Dots.
- FadeIn on a group's children leaves orphans that remove(group) misses.
- base.hit() adds its redraw at call time: in a scene built later, wrap it to set z_index.

**infinite_hotel v2 (2026-12-08), 4:13 long-form:**
- Rebuilt story-first after [[math-series-storytelling]]: kokoro am_michael at rate −8%, music "The Rising", steady solver.
- New engine feature: song.parts[k] takes `gain` (0 = silent, 0.4 = low, 1 = full) and optional `fade`. narrate writes `music_levels`, and finish ramps the music after balance(). Use it to keep music out of the wonder and question beats.
- v1 is kept at build/infinite_hotel_v1.mp4, with build/scene_v1.py and build/script_v1.json.
- Gotchas:
  - Animating a group's `.animate` moves it to the top of the draw order, so an opaque bar covered its own digits. Move related parts as one VGroup.
  - Define `sine` yourself or use rate_functions.ease_in_out_sine.
  - The user heard a weird pause before every *word*. With Kokoro, emphasis split the word into its own TTS clip: about 0.2 s of silence, then the word spoken as a one-word sentence. narrate.py now strips `*` for kokoro voices. Use [pause] beats and wording for emphasis instead.
  - Re-narrating can shift the timeline by seconds, because hits snap to other bars. The scene's fixed times go through R(), which maps build/layout_ref.json onto the current narration word by word.

**time_dilation v2 (2026-12-08):**
- The user wants it rebuilt in infinite_hotel's style.
- They approved SCRIPT_V2.md and chose kokoro am_michael (a deliberate repeat).
- videos/time_dilation/HANDOFF.md has the build plan for a fresh chat.
- v1 is saved in build/*_v1.*.
- **Built 2026-12-08**, 4:22, −13.8 LUFS. Plum/grid/travelling camera (one wide canvas of stations, hard cuts); music "Reflective Realm Retreat - Our last moments" (The Universe has no build); 6 steady-solver hits (Think/time/muon/thirty-five/wait/Two). Device: a survival-glow strip, exp(−d/range), that stretches ×16. Awaiting the user's verdict.
- Gotchas: cue(word, 1) silently picks earlier common words ("the", "and" in the finale broke the camera); `.copy()` of a win()-faded group carries its updater, so it dies at the same t_out (build fresh); Baskerville Old Face lacks ₀ and − (use <sub>0</sub> and –); QA SPARSE fires constantly on dark line-art palettes.

Related: [[llm-cost]], [[longform-pipeline]]

Pipeline upgrades (2026-12-07, plan: 1 QA, 2 camera, 3 depth/glow, 4 hit moments, 5 transitions, 6 voice, 7 captions, 8 sound, 9 thumbnail, 10 metadata): DONE 1 core/qa.py (auto-run by render.py; flags HOOK/STILL/EMPTY/SPARSE/EDGE/CAPTION/HIT/OVERRUN + sheets in build/qa); DONE 2 frame camera in base.py (BaseScene is now MovingCameraScene; shot/wide/punch/pin, style camera_drift). DONE 3 depth kit: soft_halo/shadow/glow/lit/grounded (stacked stroke layers, round joins; never set_opacity on a lit group). DONE 4 hit(t, at, color, power) = flash+ring+sparks+punch. finish.py now caps bitrate (maxrate 12M). DONE 5 transition(t, kind) wipe/wipe_up/shutter/iris/dip (style.transition). DONE 6 voice markup [0.6] pauses + *word* emphasis, voice "kokoro:<v>" (Longform fp32 model, whisper "base" for word times; small.en cache is broken). DONE 7 caption motion keys pop/pop_ms/fade_in/rise/num_color. Left: 8 sound design, 9 thumbnail, 10 metadata. Variety is now enforced by core/identity.py (assign/apply/check/register; registry videos/identities.json; 13 axes; bg textures plain/felt/mottled/paper/grid/lines). v1 card_shuffle kept at build/card_shuffle_v1.mp4. EDGE flags during deliberate zoom-ins are expected noise. card_shuffle is the test bed (camera_plan added; v1 scene saved at build/scene_v1.py).

**paper_fold v2 rebuild (2026-12-08):** decade-dial device (log rim, each fold = equal click), mono_red/locked/shutter/kokoro bf_emma/Blue Deer; whole scene a pure function of the clock (n(t) keyframes + redraw). Gotchas: identity.py used to write bare caption font names (finish.py needs full paths; fixed in apply's patch); chime notes only D5 G5 A5 B5 D6 E6 G6; QA STILL fires at 60 fps (h) on holds the 30 fps (l) pass doesn't flag; a locked camera (drift 0) makes holds prone to it.

**planets_gap built (2026-12-08):** true-scale world (13.2 units = Earth + apogee gap + Moon), elastic tape-measure device, ember/lines/iris/scale_journey/kokoro am_michael/Golden; 112 s, −13.1 LUFS. Gotchas: Manim stroke widths scale with the frame-camera zoom (at 8–11× a 7 px border fills the box): in zoomed shots use fills or sub-1 strokes; pin(redraw(...)) mis-places content (pin's home is the empty box's centre); whisper writes spoken numbers as digits ("4,000") so kokoro word times smear — patch the cached build/vo_*.json and re-run narrate (it reuses the cache).
- 2026-12-08 review after 5 videos built: pixel EDGE check was mostly false alarms (worlds run past the frame), so QA now uses exact per-text CLIP/CAPTION logs written during render (base.update_mobjects → build/render/text_*.log); `self.world(mob)` opts out deliberate crops. narrate.py warns without an "Approved by user" line in script_review.md (none of the 5 had one) or with a non-approved voice. Next five order in SERIES.md: sunflower, monty_hall, chaos_pendulum, birthday, fourier_draw (af_heart first; am_michael used 4×).

**monty_hall built (2026-12-08):** game-show stage + "chance sand" glasses device, indigo/mottled/iris/steady/myth_buster/storyteller/am_michael/Dyalla; 4:00, −14.0 LUFS; h render ~70 min at 12 jobs. Gotchas: cue() is case-insensitive, so "Switch" also matches "switch" (pass k); caption_subs keys go through norm_word (hyphens stripped: "Air-dish" → key "airdish"); respell names for Kokoro (Erdős → "Air-dish") and check with a direct whisper pass; Gill Sans "1" reads as "I" (use Garamond for fractions); for a set swap under the iris, cover with an ImageMobject of background_png.

**fourier_draw built (2026-12-08):** chain of circles (one numpy multi-path VMobject per tier) + spin-art turntable device, slate_lime/lines/wipe_up/scale_journey/af_heart/Faith (steady override: Faith is wall-to-wall loud); 4:24. Gotchas:
- Physics check on scripts: in spin art the paper must turn ALONG with a circle to freeze it ("backwards" was wrong; fixed before narration).
- Gibbs 9% only shows with standard symmetric partial sums on a high-res path (65k samples); size-sorted circles on 4096 samples gave 2-12%. Use symmetric sums for any overshoot close-up.
- QA SPARSE counts pixels >40 off the background: glowing line art never passes; a 0.25 colour-in fill under drawings fixes it and looks good.
- Fast layout iteration: a peek harness (construct with run_to/finish_stage stubbed, set clock, renderer.update_frame/get_frame) renders single frames in ~7 s; whole l render 2.5 min, h 10 min.
**chaos_pendulum built (2026-12-08):** one long bench of stations (single stand + coin jar, twin doubles hung on one pivot, log "gap thermometer" with a tick per doubling, 1,000-pendulum crowd, Lorenz wall → 16-day forecast tiles), navy_cyan/plain/wipe/travelling/af_heart/Chill Rain (a flat 30 s loop; gains do the shaping); mystery/deadpan override of assigned guess_first/coach. 3:13, −14.1 LUFS, h render 22 min. Real RK4 sims cached in videos/chaos_pendulum/build/sim.npz (sim.py); the 1e-12 pair needs verify's ~1e-4 s step or it splits 0.7 s late. Gotchas: set_opacity on a stroke-only VMobject fills it (white blobs) — set stroke opacity only; scale_to_fit_height makes "same arms" bigger than "same weights" (scale by an "Hg" reference height); Candara lacks "→" (tofu); cue("lorenz","He") matched an earlier "he". Left flagged: 3 s plate-under-captions at 117 s (readable) and SPARSE at the Lorenz panel's first seconds.
- Python edits on Windows: open(..., encoding="utf-8") or non-ASCII replacements silently miss; heredocs with nested ''' can break bash, so write patch scripts with Write.
**wagon_wheel built (2026-12-08):** 5:52, plum/paper/shutter, guess_first/coach, am_michael, Vibe Tracks. Device: blink shutter + lavender ghosts + pink nearest-match threads + pinned "last photos" log; sawtooth rule graph. −13.8 LUFS. Gotchas: run `identity.py check` right after `assign` (assign's pick was TOO CLOSE to time_dilation; fixed by swapping grade post-build); narrate.py crashes at the music step if script.json lacks bpm/song (TTS cache survives); camera push-ins > ~1.15 zoom crop right-panel text — keep panels pinned or zoom ≤ 1.12; check physics order in narration (speeding up a wheel looks forwards → flips backwards near half a gap → frozen, not "slowing → frozen → backwards").
**fourth_dimension built (2026-12-09):** 7:15, indigo/felt/kinetic/hard whips, mystery/storyteller, af_heart, Fotwik "Hub kun" (99 s track, so steady solver instead of the assigned classic_cold_open; part 0 gain 0 keeps the cold open). Device: two side-by-side worlds (Pip's paper with lamp + wire cube + shadow at x=-8, our space with the rose 4th lamp + tesseract at x=+8), camera whips between them, ending pulls out to zoom 0.58 to show both. −14.1 LUFS; h render ~7 min. Gotchas:
- af_heart runs ~2.9 w/s at rate −8% (am_michael ~2.55): needed −20% plus pauses to land 2.2 w/s overall.
- Whisper word times can collapse in a long kokoro clip (pip_slice: 10 words at one time, a 9 s gap). Scan narration.json for stuck/gapped starts after every narrate; adding [0.3] pauses splits the clip and fixes it.
- solve_steady ignores a "hit" in the first section: put the anchor word in section 2 (a split-off "stamp" section).
- Fast exception check without rendering: instantiate the scene, setup()+times(), monkeypatch self.t, call the redraw fns over the timeline (~1 min).
**bayes_test built (2026-12-09):** 5:27, midnight/lines/wipe/travelling/guess_first/awe, am_michael, Cheel "Sunday Rain" (every track in music/ is now used: ask the user for new ones). Device: a night hillside town (1 window light per person), a lighthouse beam = the test, flagged windows get amber letters, positives gather in a hall as figures (1 rose among 10 ice → mirrored 10 rose + 1 ice after the ice-blue second lighthouse). Low render 10 min at 12 jobs. New tool `core/peek.py <video> out.png t1 t2 …` renders single frames (~9 s per 6) from clock-driven scenes: use it for layout iteration before any render. Gotchas: numpy bools in sfx params break events.json (cast with bool()); Baskerville Old Face's old-style "0" reads as "()" in counters (use the mono font for digits); hyphenated number words are one cue token ("eighty-nine"), so cue a neighbouring word.

**bayes_test lesson (2026-12-09):** the user sent back v1's opening twice: a weak first 30 s, then 0:25–0:45 dragging. Now in SCRIPT_CARD as "first 45 s" rules: world on screen from frame 1, answer by ~0:20, world running by ~0:40, nothing repeated before 0:45. BUILD_CARD now says to show the user a 480p draft (finish.py to build/preview_480p.mp4) before the HD render. New tools: core/peek.py (single frames in seconds) and a per-section `"rate"` in script.json.

**List revised (2026-12-09, user):** every video must amaze, and the channel is math *and* physics, so mild ideas are cut even if they score well. Dropped pigeonhole and missing_square. Added brachistochrone (#16) and falling_slinky (#23). Moved friendship_paradox to #22. Next on the bench: stacked ball drop.

**3D shots (2026-12-09):** copied from the Longform heliosphere prototype. `Math_visual_generator/three/` is a Remotion + three.js project whose node_modules is a junction to Longform studio's. `core/shot3d.py` renders `script.json` "shots3d" and splices them into silent.mp4 (the 2D render is kept as silent_2d.mp4; Remotion's full-range colour is converted to TV range). Tested on a scratch copy of sunflower. Composition ids can't contain `_` (mapped to `-`). Use 3D only where it *is* the explanation: antipodes, square_drill, falling_slinky, rope_earth, maybe galton_board.

**Final 15 (#14–28, user-approved 2026-12-09; replaces the earlier order).** Uploaded so far: bayes_test, infinite_hotel (best performer, so three infinity sequels are spaced through the list) and paper_fold. Goal: one upload a day and real viewers who like fascinating science and math. Order, 3D in brackets:
infinite_jar (2D), gravity_tunnel (3D core), benford (2D), square_drill (3D core), sunlight_age (3D hero shot), colliding_blocks (2D), line_universe (2D), cicada_primes (2D), falling_slinky (3D core), braess (2D), antipodes (3D core), brachistochrone (2D), coastline (3D hero shot), rope_earth (3D core), point_nine (2D).
Earlier list, benched with rows kept in IDEAS_NEXT15.md: dvd_corner (2D), galton_board (3D hero shot), friendship_paradox (2D), block_stack (3D hero shot). Dropped: pigeonhole, missing_square. Prompts: videos/PROMPTS.md.

**Authenticity / YouTube "generic or repetitive content" (2026-12-10):** user wants the channel safe from the
monetization rule without any quality cost. Decided: full video every other day + its Short between (daily only
with 5+ in buffer). identity.py now has a "trailer" axis (stack/poster/under in trailer.py), picks music not heard
in the last 10 videos, and `check` runs a series gate (3-in-a-row on visible axes, reused 5-gram wording,
opening/closing catchphrases) — FAILs only before render; after render it only notes, never forces a re-render.
User's part: ~25 more Audio Library tracks, About text, one Short per video. Details in videos/AUTHENTICITY.md.

**gravity_tunnel (2026-12-10, 7:03, first 3D-core video):** 3 three.js shots (drop 0–106 s, chords+satellite 267–321 s, finale 403–end) written by a background fork while I wrote the Manim scene; ~0.2 s/frame at 1080p. Dips: shots fade to/from `three/public/gt_bg.png` (a copy of the Manim backdrop), Manim content win()-fades at the same times, so no base transition() is needed. Gotchas:
- redraw() children have z_index 0 and Manim sorts the whole family by z: wrap `redraw(lambda: fn().set_z_index(z))`, or a static z-10 panel hides the redraw.
- identity `apply` merges identity.json's `script_patch`, so edit the patch (texture/dust/grade) too, not just `identity`; switching structure to steady re-ran the TOO CLOSE check (swapped texture + grade).
- finish.py resolves argv paths against the cwd: from Math_visual_generator pass `videos/<n>/build/...`, not `build/...`.
- QA flags HOOK/STILL/EMPTY/HIT inside 3D ranges (it reads the 2D render): expected, check the shots by contact sheet instead.
- cue() is case-insensitive: "Half your weight" vs "half as wide" needed k=2.

**benford (2026-12-10, 7:52, 2D only, locked camera):** QA fixes that generalise:
- QA "fill" counts only pixels >40 grey levels off the background: dark chips/cards on a dark BG read as EMPTY/SPARSE. Light paper tiles (dark digits) fixed it.
- Locked camera + clock-driven scene → many STILL flags; a faint upward digit drift layer (z −5, ~#292929) cleared all 27 without hurting readability.
- Mid-video identity re-check: structure "steady" (needed for song.parts) adds a shared axis; plan to swap grade/ending early (benford needed both).
- render.py has no partial re-render: peek every hand-off (e.g. readout → big %) before HD, a 1 s overlap cost a full 15-min HD pass.

**Final 15 v2 (2026-12-10) supersedes the 12-09 list.** Built by then: #1–16 + time_dilation; #17 point_nine in
progress. New order #18–32: square_drill(3D), cicada_primes, lagrange_points(3D), line_universe, antipodes(3D),
einstein_tile, sunlight_age(hero), braess, why_three(3D), turing_spots, falling_slinky(3D), brachistochrone,
foucault(3D), coastline(hero), orange_stack(3D). Audience goal: general viewers AND experts/scientists. Benched:
colliding_blocks (3B1B's signature), rope_earth (too slight), no more probability topics. Rows in IDEAS_NEXT15.md
"Final 15 v2"; prompts in PROMPTS.md (3D core → high effort). Three Longform-engine space videos were also saved in
videos/ (solar-system animation, closest planet, Moon path); they mark synthetic=YES while math videos mark No.

**why_three (2026-12-10, 7:26, 3D core):** v1 got 4/10 from the user ("music not a fit; look cheap, not proper 3D, dull": murky teal felt grid, flat unlit top-down 3D). v2 rebuild, which the user approved as a draft: midnight palette + new base.py texture "stars" (nebula + star field; copied to three/public/wt_bg.png), Eyes of Glory (F# minor → key_shift +2), cinematic 3D kit in three/src/shots/why_three_common.tsx (shader Sun with corona, procedural lit Earth, DeepStars parallax, Well = potential-energy surface the planets ride on, Env reflections, useBg/SceneBg), plus a new lamp/spread 3D shot; 3D ≈ 2 of 7.4 min. Lessons:
- For 3D-core videos, aim for real lighting, tilted moving cameras and a ground/surface for depth from the first draft; flat top-down "3D" reads as cheap.
- Use a three.js scene.background texture (useBg/SceneBg), never a DOM <Img> under the canvas: additive materials write alpha = 1 and punch black holes through it.
- A Sun drawn at the bottom of a potential well lights planets from below (night side shows): light them from the plane centre instead (PlaneLight).
- core/still3d.py <video> out.png <shot#> t… renders single 3D frames (bundle once); temp dir per shot+pid so parallel agents don't race.
- Parallel forks per 3D shot (orbits/knot/clap/spread) worked well; give each one file, forbid kit edits.
- cue('four', 1) hit "four and a half billion" in the hook: a v1 bug that fired the switch 10 s early. Always check repeated words.
- identity: midnight + steady + ending + grade 3 + guess_first was TOO CLOSE to bayes_test, so grade 0 was used.

**CTR review 2026-12-10:** Hilbert's Hotel at 2.7% CTR (2,865 impressions). The cause was hand-made thumbnails (other font) plus titles repeated by the thumbnail text. Decision: only pipeline thumbnails (Segoe UI Black, one accent word) so the grid reads as one channel; the palette varies per video. Every UPLOAD.md now says "Start with X". thumbnail.py gained `src` and `mask` keys (paper_fold has no silent.mp4). The user still has to apply these in Studio: infinite_hotel title "The One Guest an Infinite Hotel Can't Fit" + thumbnail C; paper_fold new A/B. The rule is in cards/BUILD_CARD.md (Pair test).

**square_drill (2026-12-11, 7:06, 3D core):** user liked the draft ("video is good") but said the voice was a bit slow and the music too loud under speech. Fixed with `"rate": "-2%"` (2.53 w/s speaking) and a new per-video `"mix": {"duck_db": -21}` in script.json (finish.py `balance()`; default stays −15). One background fork wrote all three 3D shots + a shared kit while I wrote the Manim scene (worked well). Lessons:
- A 3D shot's final camera move must settle ≥ 0.9 s before its end, or the 0.5 s dissolve shows a still-moving camera; re-check after any re-narration (faster pace compressed the ends). Match spin direction across the 3D→2D cut too.
- shots3d `"end"` given as a number (finale) doesn't follow re-narration: update it to the new narration end.
- finish.py chime notes are only D5 G5 A5 B5 D6 E6 G6 (F#6 crashed finish).
- QA SPARSE on thin-line construction scenes: fills at mix(BG, colour, ≥0.35) and steel at INK 0.3/0.56 cleared most.

**lagrange_points (2026-12-12, 7:15, 3D core):** the user approved the script and the 480p draft without changes ("go ahead"). One background fork wrote all three 3D shots and a shared kit again; that worked. Lessons:
- When projecting rotating-frame dynamics onto a local screen basis, check that the basis is right-handed. v1 of the hilltop map used a mirrored (TN, RN) pair, so the Coriolis arrow pointed off the hill instead of steering around it. Only a peek of the arrows caught it.
- Big radial light washes (halo() with a few discs) show visible bands at large radii. Use many faint discs with f² weighting (scene.py `wash()`).
- identity.py assigned a ragtime track ("Gaiety in the Golden Age") to a space video. I swapped it for an unused track that fits, and told the user. Switching structure to steady then forced changes to ending, grade and captions to pass the TOO CLOSE check.
- No matplotlib or skimage in this environment: contours come from a small numpy marching-squares function (in lagrange_points/scene.py).

**line_universe (2026-12-12, 7:20, 2D):** script approved as is. Digit zipper + balance + scale-journey hook drawn in log space; Hilbert curve built live. The user asked me to judge the first 30 s; my honest read was "average": a fast zoom through tiny line drawings reads empty, and an 8 s hold on the claim looked frozen. Fixed with stages that each fill the frame (room, night city, big Earth, solar system, galaxies), speed streaks + a "view: …" scale readout, and gold points streaming cm → universe during the claim; the user approved ("go ahead"). Gotchas:
- finish.py fails with "Permission denied" if the user has the old preview open in a player: write the draft to a new name (preview_480p_v2.mp4).
- cue() is case-insensitive and counts every earlier match: "Across"/"Up" after "across"/"up", "And" after "and", "Every" thrice, "cut" twice; check each cue against the word dump.
- Peek cheaply, but the h render (60 fps) still flags STILL on holds the l render passes; add tiny motion (twinkle, float) before the HD pass.

**antipodes built (2026-12-12):** 6:22, −14.1 LUFS; 5 three.js shots (globe/turn/circles/seam/finale, all data from field.py → antipodes_field.json) + Manim flats (lifts, thermograph drum → chart, isobar map, 2-band drum, Borsuk–Ulam ball). plum/mottled/iris/kinetic/sparks/steady, franklin captions, grade 0, am_michael at −5%, Patrikios "The Awakening". Gotchas: in steady mode the hook section can't carry a hit (narrate IndexError); images written to disk inside a scene race across parallel render chunks on Windows (build ImageMobjects from in-memory numpy arrays); a dim building on a dark backdrop reads as SPARSE to QA while it fills the frame; shot3d ranges must end ≤ the narration end (re-check after any re-narration). User approved the 480p draft without changes; I restaged the lifts opening (windows light floor by floor, cabins arrive on the noun, close camera pulls back as displays arrive) after HD QA.

**3D in every video (2026-12-13):** the user wants maximum visual appeal — every new video gets core 3D or at least hero 3D shots (hook, reveal, finale); flat explanations stay Manim; lock 3D side-on/top-down where flat reads better. Plan per video in IDEAS_NEXT15.md "3D shots"; cards/BUILD_CARD.md updated.

**Final-file check (2026-12-14):** qa.py runs on the 2D render, so it can't see inside 3D shots or hear the final mix (its STILL/EMPTY flags over 3D stretches are false). `core/final_check.py <final.mp4>` now checks the finished file: clipping, −14 LUFS, dead air (true silence ≥1.5 s in the first 45 s = FAIL), frozen pictures ≥4 s, slow stretches, near-black. finish.py now has a limiter after loudnorm (fourier_draw peaked +0.6 dBFS, lagrange_points +0.1). Audit of all 29 finals: technically solid; issues = 2 clipped mixes, dead air in openings (fourth_dimension 0:08 2.5 s, monty_hall 0:08, card_shuffle 0:38 3.3 s), slow stretches (infinite_jar 34%, line_universe 33%, why_three 29%, lagrange 25%, gravity_tunnel 22%), the 3 long-form (Remotion) videos mostly near-black with tiny HUD text and 14 s stills; 11 videos over 7 min (winner screen_yellow 5:41).

**Max visual quality (2026-12-14):** user wants the highest visual quality in all videos and reels → `videos/cards/VISUAL_CARD.md` (look-dev stills approved before animating, real data, CC0 HDRI light, physics-computed "4D" motion, true motion blur via 4× fps + tmix, 2× supersampling, 100% crop gate). Linked from cards/BUILD_CARD.md, cards/REEL_CARD.md Premium look and the /reel skill.
