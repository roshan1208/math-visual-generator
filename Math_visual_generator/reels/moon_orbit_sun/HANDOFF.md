# moon_orbit_sun: HANDOFF (2026-12-27, at STOP 1: peek sheet)

REELS_PLANS #65, standalone short-only reel: "Does the Moon's whole orbit fit inside the Sun?". Brief: `reels/MIXED5_BRIEF.md`.
Post it **at least 14 days after betelgeuse_suns** (Watch: both are a star around an orbit).

## Current state
- Picture built and peeked (overview at 4 fps): `build/PEEK_SHEET.jpg`, `build/FEED_360.jpg`, `build/FEED_ROW.jpg`.
- `python verify.py --maths` passes, 36/36 (build/verify_peek.txt); `core/spec.py check` SPEC OK.
- **Waiting for the user's OK on the peek sheet.** No 480p draft, no audio render, no UPLOAD.md yet.

## The reel (20 s, 120 BPM, payoff 12.0 s = 60%, held to 17.5 s)
Top-down, everything at one true scale. The real Sun (NASA SDO/HMI face) slides up the tall frame as a white-gold wall
until its centre sits on Earth. The Moon (time-lapse, one orbit per 20 s) runs ahead of the limb; contact 2.5 s right
behind it, Earth goes under 7.5 s, the wall catches the Moon at the top of the orbit on 12.0 s = 100% inside (the orbit
flashes, the header swaps). Crane-out 12-14.5 while the Sun settles concentric; 14.5 the room to spare (311,300 km) is
measured top and bottom; 17.5-20 back to frame 0 (seamless picture; the header cuts answer -> bet).
- Header: "MOON'S ORBIT: / FITS IN THE SUN?" -> "IT *FITS*, WITH / ROOM TO SPARE!" (Eras Demi ITC, warm white, ICE accent, rise).
- Counter: ORBIT INSIDE 0% -> 100% (floored share of the orbit inside the disc), then ROOM TO SPARE 311,300 km.
- Labels: EARTH + MOON 0-2.4 s (with x16 loupes), EARTH again on 7.5 s, MOON again 10.8-12.6 s; note "TRUE SCALE · LOUPES ×16 · SUN: NASA SDO".

## Plan / fact changes (vs REELS_PLANS #65)
- Payoff header "YES, TWICE OVER" was wrong (1.81x across, orbit at 0.553 of the radius): now "IT FITS, WITH ROOM TO SPARE!".
- Mechanic kept ("orbit inside"), staged as a wall sliding up the frame (the plan's frame 0: "a glowing wall rushing in
  from the edge") rather than a Sun inflating from Earth; the Moon-vs-wall chase added so one thing builds to one moment.
- Bet header shortened to 6 words (REEL_CARD): "MOON'S ORBIT: FITS IN THE SUN?"; the title keeps the search wording.

## Files
- `bake.py`: SDO/HMI flattened continuum -> `three/public/moon_orbit_sun/mo_sun.jpg` (limb fitted to 0.27 px, disc cropped).
- `make_spec.py`: the timeline -> `three/src/shots/data/moon_orbit_sun_tl.json`, `shots.json`, `frame.json`, `reel.json`, `cuts.json`.
- Hero: `three/src/shots/moon_orbit_sun_reel.tsx` (registered in `three/src/kit/heroes.tsx` and `core/spec.py` HEROES).
- Look preset: `core/looks/sun_face.json`. Sound voices: `core/reel/sfx.py` section "moon_orbit_sun voices" (mo_ prefix).
- `verify.py`, `sheets.py`, `hd_finish.py`, `credits.json`.

## Look pass (2026-12-27, after the coordinator's peek review; story, timing and maths unchanged)
- Sun exposed for the photosphere: gold-orange ramp with a gentle hot core (soft knee, no white clipping: at HD the
  all-channels->=250 share is 0.03-0.05%, only UI/flash), limb to deep red-orange; SDO detail (sunspot, faculae) at higher contrast;
  churning convection cells at the meso/supergranule scales (warped cells, per-cell brightness, soft lanes; contrast
  enhanced: disclose) plus a true-scale granulation grain at HD; the glare breathes (5 s / 2.5 s periods).
- Frame 0 hero: in-place x16 loupes (same magnification for both, labelled "x16") on Earth (real Blue Marble NG + clouds,
  lit from the Sun below) and the Moon (LRO), at true scale to each other; they collapse into the marker rings at 2.2-2.8 s,
  reopen on Earth at 7.5 s and on the Moon for the catch (10.6-12.6 s). The wall starts higher (bottom third), the orbit is a
  thicker glowing ICE line; one big broken-strand prominence arch on the limb.
- Sky: faint coronal streamers out to ~1 R, a sparse star field drowned by the glare.
- New baked assets: three/public/moon_orbit_sun/mo_earth.png, mo_moon.png (bake.py); credits.json updated.
- HD stills for the clipping check: build/hd/ (00.00, 12.25, 15.50), via a stills.mjs helper at 1080x1920.

## Open issues
- Frame 0 now holds its own in the feed row (blazing lower third, glowing ring, Earth loupe) but its top half is still
  dark sky, so it is not the single brightest tile (great_wall / everest_trench / australia_moon are brighter overall).
- The payoff Moon loupe (r 42) sits ~20 px under the counter at 11.5-12.6 s: tight but clear.
- Prominences and streamers are stylised (white light doesn't show them); cell contrast is enhanced: disclose in UPLOAD.
- The hold's top spare line ends at y 524, 19 px under the counter.
- Audio not rendered yet; `mo_rumble` peaks low (0.17), adjust its gain after the first listen.

## Next steps (after the user approves the peek)
1. Draft (under the render lock, background):
   `until mkdir reels/.render_lock 2>/dev/null; do sleep 15; done; python core/reel/render.py reels/moon_orbit_sun draft > reels/moon_orbit_sun/build/render.log 2>&1; rc=$?; rmdir reels/.render_lock; exit $rc`
2. `python core/spec.py reels/moon_orbit_sun audio` (writes build/audio_a.wav, audio_b.wav), then `python core/reel/mux.py reels/moon_orbit_sun draft`
   (check the exact mux args against australia_moon's HANDOFF / UPLOAD), `python sheets.py --draft`, `python core/preflight.py reels/moon_orbit_sun`.
3. STOP 2: satisfaction test on the draft; payoff at 12.0 s (60%), held to 17.5 s; ends on the E-flat major harp/strings bed.
4. HD: `render.py ... hd` under the lock, `python hd_finish.py`, `mux.py ... hd`, `python verify.py` (full).
5. UPLOAD.md in australia_moon's format: title "Does the Moon's whole orbit fit inside the Sun?"; numbers 695,700 / 384,400 /
   768,800 / 1,391,400 / 311,300 / 0.55; disclose the time-lapse orbit (one per 20 s), the Sun's slide (placed, not real
   motion), SDO face used as a top-down view, prominences/glare stylised; credits from credits.json; HOW THIS VIDEO WAS MADE line;
   Related video = the closest published video (planets_gap reel's long video or moon_path); posting note: >= 14 days after betelgeuse_suns.
