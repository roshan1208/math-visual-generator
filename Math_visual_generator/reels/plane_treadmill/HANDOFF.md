# plane_treadmill: handoff (2026-12-27, STOP 1 reached)

Standalone reel #67 "Can planes take off on treadmills?" (REELS_PLANS "65–74. Mixed ten"; brief `reels/MIXED5_BRIEF.md`).
Status: **STOP 1: peek sheet ready, waiting for the user's OK.** No 480p draft rendered yet.
Peek: `build/PEEK_SHEET.jpg`, feed row: `build/FEED_ROW.jpg` (both from the 4 fps `build/overview.mp4`). `python verify.py`: ALL PASS.

## What it is
A generic white high-wing light plane (no brand, livery or registration) rolls along a giant black conveyor belt laid on a
grass airfield. The belt runs backwards at exactly the plane's ground speed (setup label "BELT RUNS BACK ▶ / SAME SPEED", the arrow pointing down-belt like the painted belt arrows).
The propeller pushes the air (slipstream streaks, grass combed pale behind it, blown flecks), the AIRSPEED counter climbs,
the WHEELS dial reads 2× the runway rpm (dashed ghost needle = the same wheel on a runway), and it lifts off at 55 kt
(63 mph) at 13.0 s (the 'liftoff' beat); the answer lands at 14.0 s (70%), when it is 1.06 m up and its wheel shadows have slid 1.5 m back along the belt. Header "CAN PLANES TAKE OFF / ON TREADMILLS?" → "YES, PLANES / TAKE OFF!".
Hold: the camera rises with the plane; why line "THE PROPELLER PUSHES AIR, NOT THE BELT" at 16.5 s. 20.0 s, answer → bet cut.
Everything plays in REAL time (on-screen note "SIMULATION · REAL SPEED · NO WIND").

## Files
- `bake.py`: the physics (thrust, drag, rolling friction, the wheels' spin-up inertia; belt k = 2 vs runway k = 1). Writes
  `three/src/shots/data/plane_treadmill.json` (60 fps table: x, v, h, pitch, wheel angles, wheel rpm, runway rpm, belt position).
- `assets.py`: Poly Haven Noon Grass HDR + tonemapped pano (CC0, files in `real/`) → `three/public/pt_env.hdr`, `pt_sky.jpg`;
  procedural belt albedo/normal (`pt_belt_c.png`, `pt_belt_n.png`), hangar corrugation (`pt_hangar_n.png`).
- `make_spec.py` → `frame.json` (header, AIRSPEED counter in mph from the table) and `shots.json` (events, hero, sound score).
- Hero: `three/src/shots/plane_treadmill_reel.tsx` (plane, belt, rollers, arrows, grass blades, wash, streaks, dust, camera, dial).
- `verify.py` (maths + Watch + layout now; ending/kit checks switch on when audio/draft/export exist), `sheets.py`
  (PEEK_SHEET/FEED_ROW from the export, else the draft, else the overview), `credits.json`, look `core/looks/grass_strip.json`.
- Shared-file edits (small): `three/src/kit/heroes.tsx` (+PlaneTreadmillReel), `core/spec.py` HEROES (+plane_treadmill_reel),
  `core/reel/sfx.py` (pt_ section at the end: pt_engine, pt_belt, pt_snare_roll, pt_tuba, pt_crash).
- Sound score is written (in shots.json) and `build/audio_*.wav` already renders (`python core/spec.py reels/plane_treadmill audio`);
  not yet auditioned against picture.

## Regenerate
```
cd reels/plane_treadmill && python bake.py && python assets.py && python make_spec.py
cd ../.. && python core/spec.py reels/plane_treadmill check && python core/spec.py reels/plane_treadmill timeline
# renders: always under the shared lock, in the background (see MIXED5_BRIEF)
python core/reel/render.py reels/plane_treadmill overview 4 && (cd reels/plane_treadmill && python sheets.py)
```

## Look pass 2 (coordinator review, 2026-12-27)
- Treadmill reads: black ribbed rubber with dense raised V cleats (roughness map, shiny worn tops), shutter motion blur along
  the belt (16 taps, 2v x 1/120 s), belt raised to 0.8 m on yellow stringers with idler ends + bearing caps, legs, return belt
  and return idlers, big end drums with the belt wrapping round them and yellow end frames; black direction arrows stencilled
  on the stringers (the white runway-like arrows on the belt are gone). Frame 0: raised, nearly nose-on, the belt running up
  the tall frame to its tail drum (belt starts at x = -7 m, just behind the tail at brake release).
- Plane: reshaped fuselage (lower cabin, rising tail cone, raked windscreen), glossy clearcoat paint, panel lines (cowling,
  door, frames, oil door; flap/aileron hinges and ribs on the wing), real see-through tinted glass with a dark cabin, panel,
  seats and a pilot with a headset, tyres with tread (normal map; it smears with speed), brake discs, prop disc with blade
  ghosts, painted tips and a sun glint. Gear: tricycle, 1 nose + 2 mains.
- Prop wash: grass wake 45 m long and wider, combed pale with gusts rolling back; 5,200 particles (clippings + soft dust
  puffs) thrown back from beside the belt; 22 slipstream streaks drawn in through the disc, corkscrewing back and sinking
  toward the belt; brighter at the why line.
- Light: sun 35 deg up from the plane's 3/4 front (4.6), sky fill down (env 0.6, hemi 0.3), long shadows back over the belt.
- Timeline: bake.py climb eases onto 7 deg in 1.5 s (was 6 deg in 2 s); 'liftoff' beat 13.0 s, payoff 14.0 s, why 16.5 s.

## Open issues (judge on the next pass)
- The wheels spin so fast (9 rev/s at frame 0) that the hub is a blur disc throughout; the ×2 lives in the dial. A painted
  sidewall stripe that smears could make spin more visible.
- Prop wash now reads at feed size in frame 0 (dust plumes either side behind the plane) and in the hold (streaks thrown back);
  in the side shots it is mostly the streaks. The nose-on frame 0 makes the plane modest in size (full span across the frame).
- Hangars are simple arched boxes in haze; fine at distance, plain if looked at.
- 'RPM' under 'WHEELS ×2' is a 44 px sub-line (unit only); drop it if the text test is read strictly.
- The plane is still procedural (no rivets, no dirt, no control-surface gaps in depth); the noon pano sky does not show the sun.
- The background pano is at infinity with a slow yaw (tree line treated as ~600 m away); its nearer trees don't parallax.

## Next steps (after the user's OK on the peek)
1. Draft: `python core/spec.py reels/plane_treadmill audio`, `python core/reel/render.py reels/plane_treadmill draft` (lock),
   `python core/reel/mux.py reels/plane_treadmill draft` (check mux.py's args), → `build/preview_480p.mp4`.
2. Audition the mix: engine drone rising with rpm, belt rumble, snare march + tuba, snare roll + riser into lift-off,
   brass Bb chord + crash on the payoff, march with brass after, held Bb brass chord at the end (no fade). Payoff must be the
   loudest moment (verify.py checks). Report payoff s/%, hold length, hit vs fade.
3. HD: `render.py ... hd` (reel.json scale=2 → 2160×3840), `python hd_finish.py` (copy jump_space's: lanczos to 1080×1920),
   `mux.py hd` → `plane_treadmill_reel.mp4`; `python core/preflight.py reels/plane_treadmill`; `python verify.py` all PASS.
4. UPLOAD.md in jump_space's format: title "Can a plane on a treadmill take off? ✈️" (search words), description with the
   numbers (55 kt = 63 mph, 243 m, wheels 2,440 vs 1,220 rpm, belt costs ~1%), MythBusters (2008, a real ultralight took off)
   as the source, Poly Haven CC0 credit, the pinned comment (what if the belt matched the *wheels*? → it can't: no finite belt
   speed does that while the plane moves; the plane still takes off, the tyres just fail), Related video = closest published
   physics video, the "HOW THIS VIDEO WAS MADE" line. verify.py then checks the UPLOAD quotes.
5. Do not edit REEL_STATUS.md / REELS_PLANS.md (the coordinator does).
