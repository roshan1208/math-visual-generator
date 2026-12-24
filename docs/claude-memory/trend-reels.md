---
name: trend-reels
description: "Trend reels (e.g. slice_einstein): timing-only reuse of a viral sound, two exports (in-app trend sound vs self-contained), measured-vs-estimated onset lesson"
metadata:
  node_type: memory
  type: project
  originSessionId: df2877fa-ffea-4b45-b94f-3d9d895b15cd
  modified: 2026-12-13T12:31:23.755Z
---

2026-12-12: first trend reel built, now at `Math_visual_generator/videos/screen_yellow/slice_einstein/` (user moved it: reels live in videos/<video>/<reel>/, see videos/cards/REEL_CARD.md) (29 s, 1080×1920). It is a
"guess who" knife-slicing reel that reuses screen_yellow's glass slab. Rules the user set:
- Use only the trend's timing, never its audio, look or assets.
- Deliver two exports: (a) our quiet cut sounds only, so the trend sound attached in-app from 0:00 lines up;
  (b) a self-contained synthesized beat.
- Show a storyboard first, then a 480p draft before HD.
- Skip BUILD_CARD's script/identity/SERIES steps, but keep its quality bar.

Lessons:
- The user's onset estimate ("~71 cuts") was wrong. The sound had **254** knife hits (runs 1,1,2,2,…,64,64,
  binary 128×128), confirmed by the trend's own on-screen counter. Measure first and tell the user when the data
  overrides their estimate. Periodic runs fit far better as grid search + per-hit snap (fit_cuts.py) than plain
  peak-picking, which misses half the hits under loud music.
- `remotion still` rebundles every call (~45 s each). Use render.py's `overview` mode (fps as a prop, 4 fps), which
  renders the whole timeline in ~90 s.
- A vertical frame with a knife along the depth axis pushes its handle into the caption. A dark header band the
  3D passes under fixed it.

**Reel kit (2026-12-12):** the slice_einstein scripts now live in `core/reel/` (beats, onsets, synth, render, mux,
checks). Each reel folder holds a `reel.json` (name, engine remotion|manim, comp or scene, dur). slice_einstein runs on
the kit, and its audio, cuts and onsets came out byte-identical. `videos/REELS_PLANS.md` is the approved plan: one reel per
video, ranked, with seamless loops by default and frame 0 used as the feed thumbnail. Manim confirmed tv/bt601 on the
first Manim reel (monty_hall/reel, 2026-12-13). Engine `python` added 2026-12-12
(chaos_pendulum/reel: the reel renders itself with a numpy light buffer and encodes TV-range BT.709; colour card round-trips 2/255).
**Why:** each new reel reuses the kit, never copies slice_einstein's scripts.
**How to apply:** `core/reel/render.py <reel> peek|overview|draft|hd`, then `audio.py`, then `core/reel/mux.py <reel> draft|hd`,
then `verify.py`. Related: [[math-visual-pipeline]]

**Playlist (2026-12-12):** slice_einstein goes in the YouTube playlist "How pictures really work" (screen_yellow's
playlist). The user plans more media/visual videos and wants them in the same playlist. Rename it later only if the
topics outgrow pictures ("How we see" / "Inside your screen" were suggested).
- Cover: cover.py renders the shot with props hud:false + slabT (slab state from one time, knife pose from
  another), then lays out text in PIL inside Instagram's 3:4 grid crop. A knife along the depth axis crosses the
  title, so the horizontal-cut pose (knife across the slab's bottom) works best.

**Every new video gets a reel (decided 2026-12-12).** cards/BUILD_CARD.md §5 now ends with: plan the reel entry in videos/REELS_PLANS.md (rules at its top, incl. the first-3-s hook), show it, then print the filled Step 2 prompt (PROMPTS.md "Reels") for a fresh chat. **Why:** the user wants reels made alongside each video to funnel viewers to it; building in the video's own chat would cost too much context. **How to apply:** never skip the reel entry when wrapping up a video; reels needn't be games if a stronger idea exists.

**planets_gap reel (done 2026-12-13, `videos/planets_gap/reel/`, python engine, 20 s):** the user approved the peek sheet and the 480p draft as built, with no changes.
Choices that worked: the plan's ~30 s was cut to 20 s (fit at 60%, then the caveat loop); a true-scale rack of the waiting planets at the left; frame 0 dims everything except the subject.
Planet looks come from NASA public-domain imagery via images-assets.nasa.gov (works; eoimages.gsfc and photojournal don't). library/media/nasa "cloudy-earth" is a cloud-fraction data map, not true colour.
Lessons: put a safe-zone check in verify.py (it caught a label in the top 220 px while the Moon was at apogee); recheck label collisions inside zooms; another session may be rendering at the same time, so check process command lines before stopping anything.

**paper_fold reel lessons (2026-12-13, Remotion 3D, desk -> Moon in one shot):**
- One scene spanning 5 cm to 440,000 km works with `logarithmicDepthBuffer: true` + log-depth chunks in every custom
  shader, Earth ray-cast in a full-screen pass (surface term h(2R+h) computed in float64 on the CPU), and long objects
  split into segments whose origin sits near the camera. Ray direction from the NEAR plane (far plane at 3e9 gave NaN).
- Camera-facing strip shaders need `side: DoubleSide` (they were back-face culled) and pass endpoints camera-relative.
- Textures loaded as sRGB already come back linear: an extra pow 2.2 is a contrast curve, not a decode.
- NASA Black Marble 2016 500 m tiles (B1/C1, 30-60 MB) download from assets.science.nasa.gov (eoimages is blocked).
- Kit render.py now passes `--timeout=120000` (8k textures timed out at 30 s per tab).
- User approved: a reel may run 28 s with the payoff at 24 s; "passes the Moon" not "touches" (2^42 x 0.1 mm overshoots).

**chaos_pendulum reel lessons (2026-12-12):**
- User feedback on the first draft: "start too long, people won't wait", and too much glow everywhere. The fix was a 20 s reel
  with something new every ~2 s: a curiosity hook at frame 0 ("THERE ARE 1,000 PENDULUMS HERE" over one visible
  pendulum), a reveal by 2.5 s, the split at 4 s and the climax at 12 s. The bloom is light, with a flash only on the drop.
  **How to apply:** for every reel, plan an escalation every 2–3 s and put the climax by ~60% of the length. Keep glow subtle.
- Physics timing overrode the plan: exponential growth makes the visible split late. Retime with s(t) (honest: the frames
  are the true state, and the description says so) rather than fake the physics.
- Pathlib `read_text()`/`write_text()` default to cp1252 on this machine: a failed write truncated scene.py to 0 bytes. Always
  pass `encoding="utf-8"`.

**monty_hall reel lessons (2026-12-13), `videos/monty_hall/reel/` (Manim, 28 s, seamless scroll tower):**
- Kit fixes: `mux.tv_range` now uses swscale `flags=accurate_rnd+full_chroma_int` (the default rounding put BT.601->709
  4/255 off); `checks.check_onsets(..., roll=0.5)` for loop audio (an STFT can't see an onset at sample 0). Decode colour
  cards from raw YUV with the matrix formulas: ffmpeg's rgb conversion of a re-tagged file adds its own error.
- Manim reel pattern: standalone scene (base.py needs narration.json), frame(t) pure function, px coords at
  frame 10.8x19.2 (stroke widths = HD px), tower copies k=-1,0,1 so the seam is exact; draft 540p ~3.5 min.
- Gill Sans' "1" reads as "I": use Calibri Bold for digits. A frame-0 "glowing door" must not mark the car (it would
  answer the puzzle): the rattles gave every door the same light.

**Reel goals, in order (user, 2026-12-13): easy to understand → stunning visuals → premium quality.** cards/REEL_CARD.md now has a Clarity rule (subject named by 1.5 s, rules by 3 s, labels/readouts, ≤6-word payoff caption, stranger test at peek) and a Premium look rule (hero subject, real light/materials, eased motion + blur, one font, 3-colour palette + grade, designed sound, draft-still gate). **Why:** the user wants strangers to get it instantly and the reels to look premium, not template-made. **How to apply:** when planning or reviewing any reel, check clarity first, then look, then polish; an earlier goal wins any conflict.

**time_dilation reel (built 2026-12-13, `videos/time_dilation/reel/`, python engine, 22 s):** the user approved the peek sheet and the draft as built ("go ahead").
- I changed the plan's physics for clarity: at the planned γ≈16 the muon's own clock reads 3.2 µs at the ground, more than its "2.2 µs" life. A typical 99.95% c muon (γ≈32) reads 1.58 µs. Flag any such change at the peek stop.
- Varying playback speed with true clock readouts makes beat-synced events honest (the km marks pass on beats, and Earth's clock hits 2.20 µs exactly at the line). The description says the playback speed varies.
- verify caught a label passing through the bottom band while the camera moved out of the shot: check labels across camera moves, not only in poses.
**Why:** these lessons apply to the remaining physics reels. **How to apply:** reuse its timeline.py pattern (PCHIP knots → true state; periodic global clock for background particles).

**/reel command (2026-12-13):** `.claude/skills/reel/SKILL.md` holds the reel queue and the full brief; `/reel next|status|<video>` in a fresh chat replaces copy-pasting prompts. Status comes from each `videos/<v>/reel/` folder (UPLOAD.md + *_reel.mp4 = done). **Why:** the user wants less manual effort. **How to apply:** point the user to `/reel` rather than writing out long prompts; new videos get appended to its queue at wrap-up.

**Reels must not look alike (2026-12-13):** each reel inherits its long video's identity (videos/identities.json: palette, texture, fonts, grade) and varies 4 reel-only axes (setting, camera, sound palette, text animation), logged in REELS_PLANS.md's Look register; the peek sheet includes a "feed row" of all finished reels' frame 0s. **Why:** the user asked that reels differ the way the videos do. **How to apply:** never default reels to "on black"; check the register before choosing a look.

**birthday reel (done 2026-12-13, `videos/birthday/reel/`, python engine, 20 s):** the user approved the peek sheet and the draft as built ("go ahead").
- Honesty catch: a lottery drum draws *without* replacement, so it can't repeat. Fix: blank balls whose date slot-rolls and locks as each pops out.
- Seeded runs: search for the first seed meeting stated rules (FEB 14 first, first repeat at 23, twin in the first half so the thread reads), re-run the search in verify.py, and disclose the pick in the description.
- Things moving in front of the HUD (flying balls) go on their own premultiplied layer composited *after* the text, or the readout text prints across them.
- Pattern: a live "exact chance" readout next to one random run makes the payoff honest and clear.

**gravity_tunnel reel (built 2026-12-13, `videos/gravity_tunnel/reel/`, Remotion 3D, 22 s):** the user approved the peek sheet and the draft as built.
- Kit: `core/reel/stills.mjs` makes render.py `peek` (Remotion) bundle once for all stills (~90 s for 8 stills, not ~45 s each).
- A 180° camera-orbit loop fails on a textured globe (the continents jump); use the physics' own period instead (the balls fall back and arrive at the seam).
- NASA GIBS WMS (`gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi`, layer BlueMarble_NextGeneration) serves cloud-free Blue Marble at any size/bbox; eoimages and assets.science BMNG paths 404.
- An in-place loupe = a second ThreeCanvas from the same camera position, fov/zoom, markers scaled by k.
- check_onsets fails if a riser ends exactly on a hit (it masks the onset): end risers ~60 ms early. Trendsync −24 LUFS under −6 dBTP needs a firmer soft-clip (write drive=3) for sparse, peaky hits.

**infinite_hotel reel (built 2026-12-13, `videos/infinite_hotel/reel/`, Remotion 3D, 20 s):** the user approved the peek sheet and the draft as built ("go ahead"). It is the first light (paper palette) reel; the Look register in REELS_PLANS.md is now backfilled for all finished reels.
- An endlessly repeating scene (a 330 m corridor) is cheap with analytic, periodic-in-z lighting in one shared GLSL `lightAt()` (nearest 3 lamps, doorway spill traced through the opening, corner AO, haze) plus merged static geometry and InstancedMesh figures.
- Never put a screen-blend glow div over the 3D: figures crossing it get fuzzy halos. Keep glow in the scene (fog/haze).
- check_onsets(roll=r) must not land any cut on sample 0: with a cut at DUR-0.5, roll 0.5 fails; use roll 0.25.
- On light palettes: dark ink captions with a soft cream text glow. verify.py checks text layout with the real font (PIL getbbox) plus a Python copy of the camera projection, instead of the pixel-brightness safe-zone check (which only suits dark reels).

**solar_motion reel (built 2026-12-13, `that-famous-solar-system-animation-is-wrong/reel/`, python engine, 22 s):** the user approved the re-judged plan ("redline the speedometer": spin → orbit → galaxy, then the ride where Earth's galactic speed peaks in June), the peek sheet and the draft as built.
- Re-judge rule kept: never recreate the viral vortex/helix, not even as the "wrong" version; the reel tells its own true fact instead.
- One orthographic true-scale world with a log zoom (Earth 10^-1.4 → galaxy 10^-15 px/km) works in numpy: gate each layer by zoom level, not only by time, or it fades in hugely magnified (giant orbit arcs, galaxy haze).
- Seam into a slow push-in: a cubic Hermite dive still brakes on the last frame (4× frame 0's speed). Use a quintic with zero end acceleration, then a short linear push; verify compares one-sided zoom speeds.
- A gear-shifting dial keeps every step near the redline, so huge ranges (1,670 → 886,000) stay readable.
- Zoom blur needs ~16 samples on the fastest zooms, or bright points ghost.

**einstein_tile reel (built 2026-12-14, `videos/einstein_tile/reel/`, Remotion 3D, 20 s):** the user approved the peek sheet (asked for the frame-0 contrast fix) and the draft as built.
- Honesty catch: a small stencil on an aperiodic floor misleads (finite patches DO recur, i.e. repetitivity). The test must be whole-floor: one glass sheet tracing every tile; MATCH % over the whole floor (best of all 1,918 candidate slides = 88.4%, never 100%).
- An independent recount in verify.py (k-d tree) caught the timeline's rounding-grid hash undercounting matches (88.0 vs 88.4). Hash float positions with several offset grids, or use a tree.
- Remotion with ~110k instanced tiles: ~30 s/frame and tab timeouts until per-frame culling to the camera's ground footprint (compact InstancedMesh.count) made it ~15x faster. Cull big instanced scenes from the start.
- Flip transitions that stand tiles upright look huge at low camera angles (not foreshortened like the floor): use sink-and-rise. Line shadows of a hovering tracing read as an extra grid: leave them out.

**Reel v2: satisfaction first (2026-12-14).** User: reels feel "incomplete, I expected more". Data: planets_gap reel 17k+ Shorts views; screen_yellow video 1,300+. Review of 12 reels found: 8/12 end by asking a NEW question instead of rewarding; payoffs are captions not events (square_drill never shows the square being cut); static compositions with ticking numbers; audio peaks at 60% then fades to −25 dB (ending peters out); too many tiny labels; 7/12 share a 20 s/drop-at-12 s template. Fix written at the top of cards/REEL_CARD.md ("Reel v2" + satisfaction checklist, overrides old rules) and in the /reel skill (satisfaction test at both stops, `fix <video>` mode, read only own REELS_PLANS.md entry for cost). Videos: SCRIPT_CARD criterion 13 Satisfaction (visible proof as the payoff at 55–75%, endings land, no closing cliffhanger). **How to apply:** judge every reel/video by "how does a stranger feel in the last 2 s" before anything else.
- **`/reel fix gravity_tunnel` (v2, 2026-12-14), the first fix-mode rebuild:** a "tie" payoff becomes an event with **photo-finish strips**: one head-on 3D view per lane, each zoomed to a fixed fraction of its own lane, so balls sharing one phase move in lockstep toward one shared finish line (the tie is visible with no text). Strip cameras: set `up` = the lane's normal, then mirror by CSS `scaleY(-1)` where needed so the sky is up. Fix-mode gotchas: a camera push-in puts bright rims into the right 140 px (the safe check catches it); a HUD item flying across sliding panels collides, so dip it out and back in. Keep heavy low hits off the cut layer (audio_a), or a kick's late click beats the onset check.

**Famous-claim formula (2026-12-14):** planets_gap reel (17k+ views) works because it tests a claim people already know, yes/no on frame 0 with the whole puzzle visible, the tall frame as the ruler, one piece per beat, a fail at ~30% then the payoff at ~60%, real NASA objects at true scale, the caveat only after the answer, and checkable numbers that start comment arguments. Written up in REELS_PLANS.md; reels #26–30 (saturn_float, jump_space, water_ball, all_gold, orange_stack) use it. Swapped "Everest into the Mariana Trench" out: at sea level Everest is far too wide for the trench, so it only works as a height comparison.

**Low-view reels re-planned as new Shorts (2026-12-16):** the user flagged bayes_test and monty_hall reels for low views; other Shorts get 1,500+. Shared causes:
- an unfair or unreasonable bet;
- abstract dots or flat doors, with no real object and no "you";
- too much text to read on mute;
- proof of *that* without a visible *why*;
- a saturated puzzle;
- ending on a new question.

Plans in REELS_PLANS.md:
- #33 bayes "You tested positive", into `reel_positive/`;
- #34 monty_hall "100 doors", into `reel_100doors/`.

Old reels stay posted; each new one goes up as a new Short.

**orange_stack reel lessons (2026-12-19, standalone `reels/orange_stack/`, Remotion 3D, real sphere packing):**
- React gotcha: animating the CSS `background` shorthand per frame silently resets `background-clip: text` (stills mount fresh and look fine, video frames update and show solid bars). Animate `backgroundImage` instead (fixed in kit text.tsx "fill"). Always check a draft frame, not only peeks, for per-frame CSS animations.
- Lattice counts: an index meshgrid over (i, j) is a parallelogram, not a box; it silently missed rim slivers (932,473 vs the true 938,111). verify.py now recounts from a full index cube. Show crescents/gaps in stills as data bugs first.
- Drop-and-roll deposition in a sphere makes a crater-shaped surface (~31° up the walls); cull pile Earths by "covered by a later Earth", not by a flat level. Near-contacts need a tolerance (2e-3) or balls cycle forever.
- Blue Marble: use three/public/thumb_earth_day.jpg (BMNG, blue oceans); gtr_earth.jpg has near-black oceans. NeutralToneMapping keeps Earth-blue/Sun-orange saturated where AgX washed them out.
- Dynamic near/far per camera distance (near = d - 1.35 R) is required for 2-unit spheres seen from ~1000 units.
- Kit hook check measures motion 0–0.5 s: a big smooth Sun with a gentle push scored 0.08/255; an ease-out orbit fastest at frame 0 + faster plasma fixes it.
- antipodes reel (2026-12-20, desk globe "Dig down… China?"): country masks from Natural Earth 1:50m GeoJSON (raw.githubusercontent.com works; rasterize with PIL, no shapely needed) → `ap_reel_mask.png` (R land, G lower-48, B China+Argentina). A share like land-on-land moves with raster resolution (13.3% vs 13.8%): put a robust form on screen ("1 in 7"), not an exact %. Antipode claims are one-way: 73% of Argentina → China but only 22% of China → Argentina.
- Render gotchas: piping `render.py draft | tail` hides "remotion failed" (exit 0); log to a file and chain with &&. Peek stills once hung 20 min on one frame and a draft once failed at getCompositionId: both transient, a plain re-run worked. preflight's safe check reads right-strip scenery bands from shots.json `"safe_scenery": [[y0, y1]]` (copied to reel.json by spec.py timeline, added 2026-12-23); document why in the spec.
- Shader: sampling a repeat-wrapped mask at fract(u - shift) draws a seam line (fract's jump picks the lowest mip); drop the fract and let RepeatWrapping do it.

- **Render speed (point_nine v2, 2026-12-23):** a heavy Three.js reel (shadows, PMREM, thousands of instances) ran ~5 min per still on Remotion's default GL; `"gl": "angle"` in shots.json `remotion_flags` (GPU) made the 480p draft 2.5 min and the 2× HD 5 min. Multi-still `peek` runs on angle crash (GPU memory leak across pages): peek via `render.py <reel> overview 4` and pull frames. Never wrap renders in `timeout` (kills the Python, not the render). Drop `scale` from reel.json for the draft (spec.py timeline re-adds it for HD).
