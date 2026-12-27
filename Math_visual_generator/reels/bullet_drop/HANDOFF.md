# bullet_drop HANDOFF (REELS_PLANS #69, standalone, mixed five): Reel v4 round 2

"Fired or dropped: which lands first?" A plain rifle on a bench rest on a salt flat at dawn fires level as a solenoid drop
clamp beside the muzzle (15 cm off the line of fire, 7.5 cm past the crown) lets go of an identical bullet at the same height
(1.00 m). No people anywhere, no brands.

**Variety draw (claimed):** H slow-mo dissection · floating type (no plate) · wildcard: no header for the first 2 s ·
wows: split → merge, strobe / ghost trail. Used as drawn.

## Timeline (18 s, 120 BPM; make_spec.py EV)
| t (s) | what |
|---|---|
| 0-0.5 | the face-off, frozen 0.018 ms after the shot: two dark copper bullets on one line (one leaving the muzzle in its flash, one in the clamp), a long lens at their height, a dashed level line between them. **No words.** |
| 0.5 | BANG at real speed (crack, white flash, shake): the fired one is gone, the dropped one starts to fall |
| 0.6-1.5 | real-speed split: the fired bullet's landing spot (334 m) \| the clamp's whole 1 m column; both puffs in the same frame at 0.95 s, too fast to judge |
| 1.5-2.0 | rewind (tape sound, scan lines) back to exactly frame 0's instant |
| 2.0 | the header floats in: FIRED OR DROPPED: / WHICH LANDS FIRST? |
| 2.5-12 | the replay at 1/20: the frame splits (fired \| dropped), a close camera with each bullet (7.5 cm below it, so it sits on blue sky), one solid levelling staff on the divider (both cameras share one geometry, so one staff reads both), the dashed red level line through both; a strobe flash on every beat 4-12 s stamps a ghost copy (1/9 of the fall each); clock (real time) under the header, the fired one's distance in its half |
| 12.0 | **payoff:** both land in the same frame; "0.452 s" on both halves; the answer BOTH LAND AT / THE SAME TIME! |
| 12.5 | **wow 1, split → merge:** flash, the halves become ONE strobe picture (square-on, 3 m back): the dropped ghosts in a column, the fired ghosts cascade in top to bottom, each joined to its twin by a level line (**wow 2, strobe trail**); the landing line solid |
| 13.5-18 | hold: small print (squeeze, air drag), 15.0 the "334 m" tag, 16.5 the light warms, slow push; loop = cut back to frame 0 |

## Files
- `make_spec.py`: facts, tau(t) (freeze / real speed / rewind / freeze / replay), strobe times, clock keys, header steps, sound
  score. Writes `three/src/shots/data/bullet_drop_tl.json`, `shots.json`, `frame.json` (form "scene"), `reel.json`, `cuts.json`
  and `build/notext/` (the same reel with hero param `notext` and no N mark). Re-run after any change.
- `three/src/shots/bullet_drop_reel.tsx`: the hero; draws every word itself (floating type, header steps and clock keys read from
  frame.json via props.spec.frame). `hp.notext` drops all words (lines, staff and cone stay: they are the picture's proof).
- `core/looks/salt_dawn.json`; fonts `three/public/bullet_drop/bd_franklin.ttf`, `bd_consolas.ttf`.
- Sound voices `bd_*` at the end of the bullet_drop section of `core/reel/sfx.py` (round 2 added bd_crack, bd_rewind, bd_strobe).
- `verify.py [--maths | --peek]`, `sheets.py [peek|draft|hd]` (PEEK_SHEET with a no-text row, WOWS, FEED_ROW, DRAFT_SHEET),
  `hd_finish.py`, `credits.json`. Round-1 files backed up outside the repo (not needed).

## Model and honesty (UPLOAD must say these; verify.py checks the strings once UPLOAD.md exists)
- Fall: both bullets y = h - g t^2/2 (no air in the vertical): sqrt(2 x 1.00 / 9.81) = 0.4515 s, shown "0.452 s".
- Downrange: quadratic drag, 7.62 mm 10.9 g (168 gr), Cd 0.30, sea-level air, 850 m/s: 334.2 m at landing (no air 383.8 m),
  648 m/s (Mach 1.9). Shock-cone half-angle asin(343 / v).
- Full 2-D drag model (verify.py): the fired bullet lands 21 ms later (0.4727 s, 348 m); "≈ SAME TIME (AIR DRAG)" on screen
  from 13.5 s; MythBusters (2009) measured within ~40 ms. The real bullet would skip off the salt; the reel shows the first touch.
- The strobe picture is a composite: sideways distance drawn 1/360 (on screen: "SIDEWAYS DISTANCE SQUEEZED 360×"), both sets
  in the clamp's plane (the fired set 2 cm behind it), ghosts and the landed dropped bullet drawn **1.8× size** there (true size
  would be ~26 px). Heights and flash times are true. UPLOAD must state the 1.8× too.
- Playback: frozen ~1/33,000 (0-0.5 s and 2.0-2.5 s), **real speed** 0.5-1.5 s, rewind, replay ramps to **1/20** (strobe on every
  beat), slows into the landing freeze (~1/670). Clock shows real time 2.5-11.9 s.
- Lighting choices: the bullets use a product-shot env (dark surround, the dawn sky behind them as a rim, a cool top strip), so
  the copper reads dark and saturated; the face-off flash, the strobe glows and the closing warm grade are stylised.
- Earth's curvature over 334 m: 8.8 mm. The dropped bullet's own drag: 0.16% of g.

## State (2026-12-27, round 2)
- **STOP 1 reached** with the overview (`build/overview.mp4`) and the no-text twin (`build/notext/build/overview.mp4`):
  `build/PEEK_SHEET.jpg` (row 2 = no text), `build/WOWS.jpg`, `build/FEED_ROW.jpg`. No 480p draft yet.
- `python verify.py --maths` ALL PASS; `python verify.py --peek` adds the safe-zone scan.
- `core/spec.py ... check`: one deliberate FAIL, "no text at frame 0" (the wildcard: the picture asks alone for 2 s).
- Audio score renders (`build/audio_a.wav`, `audio_b.wav`): landing loudest (-5.6 dB), held organ/choir to the end.

## Open issues
- Replay 4-6 s: the first dropped ghosts sit near the header until the camera sinks past them.
- The real-speed split (0.6-1.5 s) is only ~0.9 s: check in the draft that both puffs read as "at once".
- The 2.5-3.0 s transition (long lens -> close cameras, divider sliding in) is a fast dolly: check smoothness in the draft.
- Strobe picture ghosts are small at feed size even at 1.8×; the level lines carry the read.

## Next steps
1. User OK at STOP 1 (or fixes from the peek).
2. Draft under the render lock (background, log to build/render.log, check rc):
   `python core/reel/render.py reels/bullet_drop draft`; mux (see `core/reel/mux.py`, as all_gold did) into
   `build/preview_480p.mp4`; `python sheets.py draft`; `python verify.py`; `python core/preflight.py reels/bullet_drop`. STOP 2.
3. HD: `render.py ... hd`, `python hd_finish.py`, mux -> `bullet_drop_reel.mp4` at -14 LUFS, `python core/reel_hook_check.py
   reels/bullet_drop`, full `verify.py`, preflight.
4. cover.png (frame 0, never the answer); UPLOAD.md in slice_einstein's format: title as the search query ("Fire a bullet and drop
   one: which hits the ground first?"), the honesty lines above (incl. real speed, 1/20, squeezed 360, 1.8× ghosts), MythBusters
   2009, Related video = the closest published physics video, the "HOW THIS VIDEO WAS MADE" line. Pinned comment share line:
   "send this to the friend who said the dropped one wins".
5. REEL_STATUS / REELS_PLANS register rows / REEL_LEDGER via the coordinator.

## Upload note (coordinator, 2026-12-27)
Photoreal sim: in UPLOAD.md set "Altered or synthetic content: Yes" with the reason, and add a small "SIMULATION" corner note in the safe zone (videos/AUTHENTICITY.md).
