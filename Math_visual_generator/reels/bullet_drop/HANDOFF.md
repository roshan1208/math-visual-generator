# bullet_drop HANDOFF (REELS_PLANS #69, standalone, mixed five)

"Fired or dropped: which lands first?" A plain rifle on a bench rest on a salt flat at dawn fires level as a solenoid drop
clamp on a stand beside the muzzle (15 cm off the line of fire) lets go of an identical bullet at the same height (1.00 m).
No people anywhere. A high-speed macro camera at bullet height, so both bullets ride the horizon line: frozen 0-2 s (steel
crown, flash, smoke ring, shock cone, the twin in the clamp), then ~1/21 slow motion as the camera trucks with the fired
bullet; at 4 s the frame splits (clamp bullet | downrange), each half a close camera sinking with its bullet, a height ruler
beside each (same marks), "0.80 m | 0.80 m" / "0.38 m | 0.38 m" height moments, flags 100/200/300 m "PASSED" with whooshes,
the shock cone kicking up salt just before impact; at 12.0 s two salt bursts in the same frame, "0.452 s" stamped on both
halves; photo-finish freeze; 14.5 s a high view from behind the rig: the dashed 334 m line along the flagged range, both spots ringed.

## State (2026-12-27)
- **STOP 1 (peek) reached.** Waiting for the user's OK on `build/PEEK_SHEET.jpg` + `build/FEED_ROW.jpg` (from the 4 fps
  overview, `build/overview.mp4`). No 480p draft yet.
- The sound score is written (shots.json) and renders (`build/audio_a.wav`, `audio_b.wav`); not yet heard against picture.
- `python verify.py --maths` ALL PASS; `python verify.py --peek` adds the safe-zone scan on the overview.

## Files
- `make_spec.py`: the one timeline: facts, real time per frame (tau), counter keys, header, chips, sound score. Writes
  `three/src/shots/data/bullet_drop_tl.json`, `shots.json`, `frame.json`, `reel.json`, `cuts.json`. Re-run after any change.
- `three/src/shots/bullet_drop_reel.tsx`: the hero (registered in `three/src/kit/heroes.tsx` and `core/spec.py` HEROES).
  One canvas renders one or two views (the split) with per-view motion blur on the salt (uBlur) and a per-view shadow box.
- `core/looks/salt_dawn.json`; fonts `three/public/bullet_drop/bd_franklin.ttf` (header, tags), `bd_consolas.ttf` (the photo-finish stamps).
- Sound voices `bd_*` at the end of `core/reel/sfx.py` (tick, wind, shot, taiko, odaiko, puff, shutter, rush, sub, koto).
- `verify.py [--maths | --peek]`, `sheets.py [peek|draft|hd]`, `hd_finish.py`, `credits.json`.

## Model and honesty (UPLOAD must say these)
- Fall: both bullets y = h - g t^2/2 (no air in the vertical): sqrt(2 x 1.00 / 9.81) = 0.4515 s, shown "0.452 s".
- Downrange: quadratic drag, 7.62 mm 10.9 g (168 gr) bullet, Cd 0.30, sea-level air, 850 m/s: 334.2 m at landing
  (no air 383.8 m), 648 m/s (Mach 1.9) at landing. The Mach cone's half-angle is asin(343 / v) at each frame.
- The full 2-D drag model (verify.py) lands the fired bullet 21 ms later (0.4727 s, 348 m): the picture draws the no-air
  fall; "≈ SAME TIME (AIR DRAG)" on screen from 13.4 s; MythBusters (2009) measured within ~40 ms. At ~0.4 deg the real
  bullet would skip (ricochet) off the salt; the reel shows only the first touch and a stylised salt spray (grain speeds ~1-7 m/s,
  slower than real so the burst stays in frame). The shock-cone dust starts where the true cone's foot sweeps the ground.
- The bullets use a warmer copy of the sky as their reflection map (a photographer's warm bounce card) so copper reads as copper;
  a warm fill light from the camera side does the same job for the salt. Both are lighting choices, not physics.
- Playback: frame 0 is 0.018 ms after release; ~1/57,000 for the 2 s freeze; ramp to ~1/21 for the flight; slows into the
  photo-finish freeze after the landing (then ~1/670). The counter shows real time until 11.9 s; the stamps show the landing time.
- Earth's curvature over 334 m: 8.8 mm (flat ground is fine). The dropped bullet's own drag: 0.16% of g.

## Open issues (from the STOP 1 self-review, look pass 2)
- The copper is pale against the pale horizon in the split halves; a touch more contrast (less warm-env mix) is worth trying in the draft.
- The solenoid sits behind the chips at 0.35-2.3 s (they stay legible on their plates).
- The fired burst grows into a soft white mass by 13.5 s; the dropped bullet's puff is small (true: it falls at 4.4 m/s).
- The far burst in the reveal is a few pixels at 374 m (true size); the ring carries it.
- 2-4 s truck: the bullet, its shock cone and the distance tag only; flags pass as fast streaks (check in the draft).

## Next steps
1. User OK at STOP 1 (or fixes from the peek).
2. Draft under the render lock (run in the background, log to build/render.log, check rc):
   `python core/reel/render.py reels/bullet_drop draft`; then mux (see `core/reel/mux.py` usage, as all_gold did) into
   `build/preview_480p.mp4`; `python sheets.py draft`; `python verify.py`; `python core/preflight.py reels/bullet_drop`. STOP 2.
3. HD: `render.py ... hd` (scale 2), `python hd_finish.py`, mux hd -> `bullet_drop_reel.mp4` at -14 LUFS,
   `python core/reel_hook_check.py reels/bullet_drop`, full `verify.py`, preflight.
4. cover.png (frame 0 with the bet, never the answer); UPLOAD.md in slice_einstein's format: titles as the search query
   (e.g. "Fire a bullet and drop one: which hits the ground first?"), the honesty lines above, sources (MythBusters 2009),
   Related video = the closest published physics video, the reel "HOW THIS VIDEO WAS MADE" line (videos/AUTHENTICITY.md).
   verify.py already checks the strings UPLOAD must quote.
5. REEL_STATUS / REELS_PLANS register row / REEL_LEDGER via the coordinator.
