# plane_treadmill: handoff (2026-12-27, ROUND 2 = Reel v4 rework, STOP 1 reached)

Standalone reel #67 "Can planes take off on treadmills?" (REELS_PLANS "65–74. Mixed ten"; brief `reels/MIXED5_BRIEF.md`,
ROUND 2 + "Per-reel directives"). Status: **STOP 1: peek ready, waiting for the user's OK.** No 480p draft rendered yet.
Deliverables: `build/PEEK_SHEET.jpg` (row 1 with text, row 2 the same frames with all text off), `build/WOWS.jpg`,
`build/FEED_ROW.jpg`, from `build/overview.mp4` and `build/overview_notext.mp4` (4 fps). `python verify.py`: ALL PASS.

## What it is now (v4 draw: C Fake-out · stencilled sign · wildcard top-down only · wows strobe trail + light change)
Same verified physics (bake.py, unchanged: 1,000 kg plane, belt = the plane's ground speed backwards, lift-off 55 kt after
243 m, +1.2% vs a runway; real time, lift-off at 13.0 s). Everything else is restructured. The camera looks STRAIGHT DOWN on
every frame (`cam.up = +x`, the belt runs down the frame, screen right = +z):
- 0–6 s fake-out: tight on the belt (36 → 32.5 m up, 14.7 → 13.3 m of ground across), the camera follows the plane, so it
  sits still in the frame while the belt (worn yellow chevrons painted on it, pointing back) races ever faster under it, with
  dust plumes, slipstream streaks and a faint rumble shake. It looks pinned. Stencilled sign: the question + AIRSPEED plate
  climbing (14 → 39 mph); low sign "BELT RUNS BACK ▼ / SAME SPEED" 0.5–4.1 s.
- 6.0–7.8 s reveal: the camera rises to 64 m and lags (monotone cubic keys `CAMK`), so the plane creeps, then pulls ahead
  to ~37% of the frame; the white bars painted across the grass every 15 m (with cones at their inner ends) come into view
  and slide past: it was moving through the air all along.
- 6.5–9.75 s strobe trail (wow 1): a white ghost outline of the plane left at its ground position every half beat (14),
  each with a shutter click and a faint flash; the ghosts slide down with the painted bars, spacing growing 4.6 → 5.9 m.
- 12–13 s: the dark edge of a cloud's shadow appears ahead; lift-off at 13.0 s in sun; 13.5 s it flies under the cloud
  (sun ×0.14, cool cast).
- 14.5 s payoff (72.5%, wow 2): it flies out of the cloud on the beat: the sun floods back (warm bloom at the plane, warm
  grade over the hold) and its shadow lies on the grass beside the belt, 5.2 m left (it was 2.3 m left, on the black belt,
  while rolling). The header sign flips (black/yellow → yellow/black): "YES, PLANES / TAKE OFF!".
- Hold: the plane climbs toward the lens (it grows ~1.6×, drifts to centre), the shadow slides off the frame; low sign
  "PROPELLER PUSHES AIR, / NOT THE BELT" from 16.5 s; held Bb brass chord at the end; 20.0 s answer → bet cut.

## Files
- `bake.py` (physics, unchanged) → `three/src/shots/data/plane_treadmill.json`.
- `assets.py` (Poly Haven Noon Grass HDR CC0 + belt/hangar/tread textures), unchanged.
- `make_spec.py` → `frame.json` (header steps + AIRSPEED keys; `type.form: "scene"`, so frame.tsx draws only the N mark)
  and `shots.json` (new events: bet, setup, wash, strain, reveal, strobe, push, ahead, liftoff, shade, payoff, why; new score).
- Hero `three/src/shots/plane_treadmill_reel.tsx`: top-down camera (`CAMK`, `mono`), cloud shadow patched into every lit
  material (`cloudify`: the sun's direct light × cloudLit(world pos traced along the sun ray); own program cache keys),
  strobe ghosts (`ghostGeo`), painted bars (in `grassCol`), cones, belt chevrons (belt shader), stencil signs (`Face`,
  `SIGN`), `p.notext` hides all text. The old WHEELS dial and the oblique tracking shots are gone.
- `verify.py` (maths + shadow/cloud/strobe + Watch + layout + v4 checks; ending/kit checks switch on with audio/draft),
  `sheets.py` (PEEK_SHEET two rows, WOWS, FEED_ROW), `credits.json`, look `core/looks/grass_strip.json`.
- `reel.json` remotion_flags now include `"bundle-cache": "false"` (see open issues).

## Regenerate
```
cd reels/plane_treadmill && python bake.py && python make_spec.py
cd ../.. && python core/spec.py reels/plane_treadmill check && python core/spec.py reels/plane_treadmill timeline
# renders: always under the shared lock, in the background (MIXED5_BRIEF); the no-text overview = the same render with
# reel.json "props": {"notext": true}, renamed to build/overview_notext.mp4 (then set props back to {})
python core/reel/render.py reels/plane_treadmill overview 4 && (cd reels/plane_treadmill && python sheets.py)
```

## Open issues
- See the report / peek notes (filled in at STOP 1 below).

## Next steps (after the user's OK on the peek)
1. Draft: `python core/spec.py reels/plane_treadmill audio`, `python core/reel/render.py reels/plane_treadmill draft` (lock),
   `python core/reel/mux.py reels/plane_treadmill draft` → `build/preview_480p.mp4`.
2. Audition the mix: fake-out heartbeat + Bb tuba pedal leaning on B, the reveal whoosh + march, shutter clicks on the 14
   ghosts, snare roll + riser into the cloud, chime + brass Bb chord + crash on the flood, held chord at the end (no fade).
   verify.py checks the payoff is the loudest moment and the ending holds.
3. HD: `render.py ... hd`, `hd_finish.py` (copy jump_space's), `mux.py hd` → `plane_treadmill_reel.mp4`;
   `python core/preflight.py reels/plane_treadmill`; `python verify.py` all PASS.
4. UPLOAD.md (jump_space's format): title "Can a plane on a treadmill take off? ✈️"; numbers (55 kt = 63 mph, 243 m, wheels
   2,440 vs 1,220 rpm, belt costs ~1%); MythBusters (2008) as the source; disclose: the camera follows the plane for the first
   6 s (that is why it looks pinned), the strobe ghosts are drawn every 0.25 s, the cloud is staged; Poly Haven CC0 credit;
   pinned comment (what if the belt matched the wheels? it can't, no finite belt speed does that while the plane moves);
   "HOW THIS VIDEO WAS MADE" line. verify.py then checks the UPLOAD quotes.
5. Do not edit REEL_STATUS.md / REELS_PLANS.md (the coordinator does).

## Upload note (coordinator, 2026-12-27)
Photoreal sim: in UPLOAD.md set "Altered or synthetic content: Yes" with the reason, and add a small "SIMULATION" corner note in the safe zone (videos/AUTHENTICITY.md).
