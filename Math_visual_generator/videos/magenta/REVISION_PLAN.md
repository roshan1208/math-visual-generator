# magenta: revision plan (v2), written 2026-12-14 after the user's review of the 480p draft

Continue in a fresh chat: "Continue magenta following videos/magenta/REVISION_PLAN.md". Read this file, NEXT_VIDEO.md §3–5,
then only the files named below. Show the user a new 480p draft before any HD render.

## State now
- Script approved (script_review.md); narrated and frozen (build/layout_ref.json), 4:39; verify.py ALL PASS (17 checks).
- Identity OK: indigo palette, accent overridden to magenta (#FF3FD2), lines texture, coach narration,
  thought_experiment shape, am_michael -2%, wipe transitions, flash hits, steady structure, callback ending.
  Music: Matt Harris - Strange Stuff (Thunderstorm, which identity assigned, is a rain-and-thunder ambience with no music).
- 3D shots in three/src/shots/magenta_{common,room,ring,phone,cd,brown,finale}.tsx (registered in index.ts), listed
  in script.json "shots3d" with per-end fades (core/shot3d.py now accepts "fade": [in, out]; 0 = hard cut).
  Wipes at the 3D↔2D seams are drawn by both sides (magenta_common Wipe = base.py's wipe), so the cut hides inside.
- 2D: videos/magenta/scene.py: the CONE TRIANGLE device (LONG / MIDDLE / SHORT corners; the rainbow traces an arch
  that never touches the floor = long + short with no middle), measured curves (three/src/shots/data/magenta_ss2.json),
  "what about red?" name tags, birds' tetrahedron.
- Draft: build/preview_480p.mp4. Commands that work from Math_visual_generator/ (finish needs full paths):
  `python core/render.py videos/magenta --quality l --jobs 12`, `python core/shot3d.py videos/magenta`,
  `python core/finish.py videos/magenta videos/magenta/build/render/silent.mp4 videos/magenta/build/preview_480p.mp4`,
  `python core/still3d.py videos/magenta out.png <shot#> t1 t2 ... --w 640` for 3D look-dev stills.
  Sound: finish.py's tick/chime notes are only D5 G5 A5 B5 D6 E6 G6.

## The user's feedback (all approved, 2026-12-14)
"Lots of static visuals", "background fully black feels faded and normal", "mention a few real-world example images and
cases", "a few numbers on screen for credibility", "improve the animation and visuals", "satisfying ending", "proper
hook", and the main goal: **never lose the audience's interest**. See memory: math-series-real-world-and-motion.

## 1. Script changes (approved), then re-narrate (no --freeze; R() keeps the scene on its words)
- **sort**, after "One stripe, one wavelength. That's all of them.": add
  "Every rainbow in the sky is the same sort. Raindrops do what the glass did." (real rainbow photo).
- **New section `printer`** after `screen` (≈13 s): "Your printer knows it too. Its colour inks are cyan, yellow,
  [0.3] and magenta. [0.4] Magenta ink swallows the middle light and throws back red and blue. Long plus short again,
  on paper." (real photo of C/M/Y ink cartridges; then the cone triangle HUD with the dot on the floor).
- **Hook and ending: APPROVED by the user on 2026-12-14 (wording below); apply them.
  - hook (rainbow on the wall by ~0:03, the bet by ~0:05):
    "One beam of white light. One block of glass. [0.5] Every colour of the rainbow. [0.4] Your job: find magenta in
    it. [0.3] The hot pink of a highlighter pen. [0.3] Point at it the moment you spot it." (APPROVED 2026-12-14)
  - ending (closes the bet, lands, then the pointer):
    "Back to the dark room. One beam of white light. One block of glass. Every colour of the rainbow came out of it.
    [0.5] Except one. [0.8] That one never came from the beam. [0.6] It came from you." (APPROVED 2026-12-14)
- Re-run `core/ai_phrases.py`, `identity.py check` (wording), add a line to script_review.md recording the changes
  and the approval date, then narrate. The payoff ("Magenta.") must stay before ~50%.

## 2. Numbers on screen (small Gill Sans tags; add each to verify.py first, hedge with ≈ / about)
- sort: "red ≈ 700 nm · violet ≈ 400 nm"; "≈ 100 red waves fit across one hair" (hair 50–100 µm / 0.7 µm).
- cones: "≈ 5 million cones in each eye" (Curcio et al. 1990: ~4.6 million); "short cones: fewer than 1 in 10".
- phone: "#FF00FF = red 255 · green 0 · blue 255".
- printer: "C · M · Y (+ black)"; magenta ink absorbs green (subtractive mixing; cite a colour-science text).
- CD: "≈ 625 tracks per millimetre" (1 / 1.6 µm).
- birds: the study's scale (number of experiments / summers / trials) ONLY if confirmed from Stoddard et al., PNAS 2020.

## 3. Real photos (public domain / CC0 / CC-BY with credit; record source + licence in UPLOAD.md)
A highlighter (hook target card), a magenta flower (sort: "when a flower looks magenta"), a rainbow in the sky (sort),
C/M/Y ink cartridges (printer), chocolate / wood / coffee (brown, after "Brown is orange, next to something brighter"),
a real hummingbird (birds; replaces the drawn icon, the weakest visual). Show each INSIDE the world: a print pinned to
the room's wall or projected on it (3D), or a framed photo on the lit backdrop (2D), with a soft shadow and a slow
push-in. Wikimedia Commons first; Pexels only if PEXELS_API_KEY is set. Put downloads in their own folder.

## 4. Look: no black void
- Lift the black level (grade + BG gradient); the room gets real surfaces: plaster wall texture (procedural normal /
  roughness), a window with a curtain gap where the beam enters (the source is visible), haze (volumetric shafts +
  dust), floor and plinth reflections, the rainbow's colour spilling onto wall, floor and plinth, a caustic rainbow
  spot on the plinth top beside the prism.
- 2D sections are drawn on the room's lit wall (a matching warm-indigo backdrop with texture and the band's glow),
  not on flat dark, so the cone triangle lives in the same world.
- Fix from the draft: the prism pull-out passes through the prism (~0:03); the brown shot's lit room is a bare wall
  (show plinth + floor); the CD opening frames the disc off to one side.

## 5. Motion and animation: never static
- The camera always moves (slow dolly / orbit / push-in), with foreground parallax (dust, glass edge, curtain).
- Real motion blur on fast moves if @remotion/motion-blur is available; eased, physical moves only.
- Things animate in: staggered eased reveals, the triangle edges drawn by a travelling light, curve fills sweeping,
  tags fading up, the band shimmering, the beam's dust drifting.
- Measure stillness on the FINAL spliced video (frame-diff), not only QA's 2D render: no hold longer than ~3 s.
- The bet stays open: the FIND THIS card stays as a small running card (top left) through the video; at the payoff it
  shows magenta "found"; at the ending it stamps "FOUND · made by you".

## 6. Hook and ending visuals
- Hook: frame 0 already moving (the beam on the glass, close); the rainbow blooms on the wall by ~0:03; the highlighter
  photo becomes the FIND THIS card on "magenta"; the search pan starts right after.
- Ending: the room as in the hook (callback); "Except one.": the dark past violet; "It came from you.": the band bends
  into the ring, magenta fills the gap, FOUND stamps, flash, and the camera pulls back to the whole lit room and HOLDS
  ~2 s with the music resolving; then the episode-3 pointer card.

## Progress (2026-12-14, second chat)
- §1 done: script.json (new hook, sort line, `printer` section, new ending, hit "you"), ai_phrases PASS, identity OK,
  script_review.md updated; re-narrated (4:54; "Magenta." at 43%). narrate.py warns: 62 s without a re-hook from 141 s
  (ring end → printer → tryit). Not fixed (wording is approved); ask the user.
- §2 done: verify.py ALL PASS (27 checks). Birds number used: "≈ 3,300 plumage and plant colours" (PNAS abstract);
  "19 experiments / 3 summers" NOT confirmed, not used.
- §3 done: media/photos/*.jpg + CREDITS.json (licence, author, page); copies in three/public/mg_*.jpg.
- §4/§5/§6: 3D kit v2 (plaster walls, right wall + curtained window at WIN_X 6.5, Spill, RoomDust, Print, Chip, Fact);
  base.py bg_plaster + bg_band (opt-in style keys); grade eq lifts blacks. Room/ring/phone/cd/brown/finale updated;
  scene.py: screen-pinned HUD (scr), photo layers, camera_plan, printer section, hummingbird photo.
  No @remotion/motion-blur installed: no true motion blur.
- New 480p draft: build/preview_480p.mp4 (4:54). final_check: only the 480p format FAIL (−14.1 LUFS, no dead air).
  Frame-diff stillness (scratchpad stillness.py, 10 fps, diff < 0.6): only the end card 290–294 s (intended hold).
  QA: HOOK/EMPTY/HIT/SPARSE flags are inside 3D stretches (QA sees only the 2D render); CAPTION 'LONG' 0.5 s at 71 s
  (fly-in, accepted); CLIP 'SHORT' 0.8 s at 204 s fixed in scene.py after the draft (zoom 1.07 → 1.045), not re-rendered.
- NEXT: the user reviews the draft (first 45 s especially), then HD (render --quality h, shot3d, finish) and §7.
- User review: CD flicker at 3:05–3:15 fixed (locked-band soft centroid). HD rendered: final_check PASS (294.3 s,
  −14.1 LUFS, peak −1.4 dBFS). Stillness scan flags six 3.5–5.3 s stretches; checked by eye, all are narrated builds
  under slow drift (labels/dots/triangle appearing), not frozen holds.
- Done: identity check OK + registered; UPLOAD.md; v2 thumbnails A "FIND MAGENTA" / B "NO RAINBOW HAS THIS" (start A);
  SERIES.md row 34 `built`; magenta added to the /reel queue (#29); pinned comment reworded (shared "Try it before
  you…" opener with coin_rotation).
- **Licence problem found in the authenticity check:** rainbow (Shellcreek), wood (Shadowmeld) and hummingbird
  (Reynolds) are CC BY-SA, which VISUAL_CARD §9 forbids. Replacements checked on their pages and cropped to the same
  aspects in the scratchpad: rainbow = Thomas Heins, CC BY 4.0 (Norway); wood = "16 wood samples", Anonimski, CC0;
  hummingbird = NPS / Jacob W. Frank, public domain (Yellowstone). Waiting for the user's OK to swap + re-render
  (then: credits.json per §9, UPLOAD.md credits, scene.py credit line, final_check).

## 7. Then (NEXT_VIDEO.md §4–5)
480p draft → show the user (first 45 s especially) → HD → final_check.py → identity check/register → UPLOAD.md,
v2 thumbnails, authenticity check → SERIES.md row 34 `built` → add magenta to the /reel queue.
