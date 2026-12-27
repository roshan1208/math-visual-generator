# paper_tube: handoff (2026-12-27, STOP 1 re-peeked after the coordinator's look pass, waiting for the user's OK)

REELS_PLANS #68, "Roll one sheet tall or wide: which holds more?". Standalone reel (MIXED5_BRIEF), Remotion 3D, 15.5 s.

## State
- Built up to STOP 1: `build/PEEK_SHEET.jpg` and `build/FEED_ROW.jpg`, rendered from the 4 fps overview (`build/overview.mp4`).
- **No 480p draft and no audio yet**, as the brief asks. The sound score is written in shots.json and its voices exist (pt_ section of
  `core/reel/sfx.py`), but `spec.py audio` has not been run.
- `python verify.py`: ALL PASS (the maths, popcorn, Watch and text checks, plus the safe zones on the overview; see issue 4).
- Look pass (coordinator review, 2026-12-27):
  - Popcorn: 6 kernel shapes (5 butterfly, 1 mushroom), puckered skin, buttery creases, hull flecks, sheen and clearcoat, a warm
    subsurface glow; per-piece size and squash vary.
  - Paper: it now reads as backlit translucent paper, a lantern. The outside is matte and ruled; the inside of the far wall glows
    with the machine's light; after the sleeve, the near wall goes from opaque to 70%, so the popcorn shows as a silhouette.
  - Machine: a real 3D popcorn machine behind the tubes (red cart, gold-framed lit glass cabinet, popcorn heap, a steel kettle
    popping kernels, a chasing marquee roof). It is set dressing; its popcorn is not counted.
  - Frame 0: the sheets are bowed (they catch the light) and sit low in the frame, with the machine popping above them (the hook
    motion).
  - Grade: exposure 1.08 → 1.32. Soft lens blur at the frame edges (under the header, at the right edge, at the counter
    reflection) as CSS backdrop blur.
  - Payoff: the camera is higher (36°) looking into the mouth.
  - The old v1 hero is kept at `build/paper_tube_reel_v1.tsx.bak`.

## Story (events in make_spec.py EV)
0 bet: two identical ruled US Letter sheets stand side by side on a dark glossy cinema-lobby counter; chips TALL / WIDE / SAME ·
0.5 the right sheet turns sideways · 1.0 both roll edge to edge into tubes (the ruled lines show which way each was rolled) ·
2.0 TALL / WIDE tags · 3.0 the wide tube sleeves over the tall one · 3.6–4.2 the near wall turns translucent against the glowing machine (the lantern) ·
4.0 popcorn pours into the tall tube (counter POPCORN 0 → 336) · 7.5 FULL (gold ring at the brim) · 8.0 the tall tube lifts out and the
popcorn slumps into the wide tube · **9.75 payoff**: the gold ring at the settled level, header "WIDE HOLDS 29% MORE!", the WIDE chip
lights · 10.25 counter "WIDE TUBE FILLED 77%" · 11.5 the empty tall tube lands beside it · 13.0 slow push, held to 15.5 · hard cut
to frame 0.

## Files
- `sim.py`: the popcorn as a soft-sphere granular simulation (numpy + cKDTree; 336 pieces, 0.52–0.68 in, friction, no rolling).
  `python sim.py 336 8 --final` → `build/sim.npz` (about 1 min). Run 336/8 was picked from 4 runs because nothing escaped the tube.
  It measures tall 10.93 in at FULL (brim 11) and wide 6.605 in = 77.7% (formula 77.3%).
- `make_spec.py`: sim.npz → `three/src/shots/data/paper_tube_reel.json` (int16 positions, base64, 1.6 MB), shots.json, frame.json.
- `three/src/shots/paper_tube_reel.tsx`: the hero (curl-deformed ruled paper planes in two layers for the lantern look, instanced
  popcorn with 6 kernel shapes, a 3D popcorn machine (useMachine/Machine), a mirrored scene under the glossy counter, a painted
  lobby wall, SVG gold rings at the measured levels, CSS lens-edge blur).
- `verify.py` (`--maths` skips the video checks), `sheets.py [peek|draft|hd]`, `reel.json`, look `core/looks/lobby_popcorn.json`.
- Shared files: one entry each in `three/src/kit/heroes.tsx` and `core/spec.py` HEROES; the pt_ voices at the end of `core/reel/sfx.py`.

## Open issues
1. Frame 0 is stronger now (a glowing machine above two bowed, ruled sheets), but it is still a sheets shot, not a tubes shot:
   the Watch needs identical sheets before rolling. If the user wants more, start mid-roll and show the flat sheets at 0.3–0.8 s.
2. The lantern's translucency is exaggerated: real 80 gsm paper blurs what is behind it more. Disclose it lightly in UPLOAD.md:
   "the paper's glow is exaggerated a little so you can see the level". Popcorn seen through the paper still looks paler than
   the popcorn at the mouth.
3. The counter "77%" is the formula (8.5/11). The drawn popcorn measures 77.7%, and verify.py allows 1.5 points.
4. Safe zones: from the sleeve (3 s) to the end, the top and bottom bands are exempt as scenery (`FLOOR` in verify.py): the
   machine's roof, the popcorn stream falling in, the lifted tube leaving through the top, the wide tube running off the bottom
   in the follow shot, the counter's reflection. They were checked by eye on the peek frames; no text sits there. The right strip
   is checked the whole time.
5. The real popcorn keeps creeping slowly after it settles (the sim). The ring uses the final measured level (6.605 in).

## Next steps (after the user approves the peek)
1. `python core/spec.py reels/paper_tube audio`, then listen: the pops (one per three landing pieces), ukulele + whistle, and the
   held G major on the payoff.
2. Draft under the render lock: `python core/reel/render.py reels/paper_tube draft`, then `python core/reel/mux.py reels/paper_tube draft`
   (check mux usage in another reel's HANDOFF), then `python sheets.py draft`. STOP 2: satisfaction, where the payoff lands, sound ends on a hit.
3. Write cuts.json (`core/reel/beats.py` or copy the events) and add the kit checks (onsets, loudness, payoff loudest, no fade)
   to verify.py, using minus_twelfth's `ending()` and `kit()`.
4. HD: `render.py hd` (scale 2), `python hd_finish.py` (copy all_gold's, fix the names), `mux.py hd`, then `python verify.py`.
5. UPLOAD.md (all_gold's format): search title "Roll paper tall or wide: which holds more popcorn?"; sources (V = c²h/4π;
   US Letter 8.5 × 11 in); disclose the exaggerated paper glow and the simulated popcorn; Related video = the closest published video;
   cover frame = frame 0 (no answer).
6. Add credits.json (everything procedural, own work).

## Coordinator note (2026-12-27, after look pass 2)
- Fix at draft: from ~11 s the popcorn machine's red marquee band sits right behind the answer header plate and the chips ("SAME" overlaps the machine edge). Move the camera or the machine so the header sits on a calm backdrop.
- The popcorn seen through the paper is still pale: warm it a little at draft if it is cheap.
