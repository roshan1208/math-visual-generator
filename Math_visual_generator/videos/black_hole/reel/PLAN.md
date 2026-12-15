# black_hole reel: audience test for the 10-minute video (script for approval)

**Purpose:** find out whether strangers care before we build the long video. Same renderer as the proof shot, but new
footage: vertical framing, a new camera, two switches instead of one.
**Format:** 1080×1920, 60 fps, **28 s**, mute-first (on-screen text and designed sound, no voice), 120 BPM grid.
**Formula:** famous claim (planets_gap). The viewer makes a bet on frame 0 → it fails once → the picture fixes itself in
three visible states → the payoff is an event (the disk blazes) at ~55 % → hold → the twist comes *after* the answer.

## Frame 0
The textbook picture: a black ball sitting in a flat, evenly glowing disk, already moving (gas orbiting, slow drift).
One line in the safe band: **IS THIS A BLACK HOLE?** Sound hit on frame 0. The viewer bets "yes"; it's the picture
everyone knows.

## Beats (time · picture · on-screen text · sound)
| s | Picture | Text (big ≤ 5 words; small in italics) | Sound |
|---|---|---|---|
| 0.0 | State 1: textbook disk (straight light, no Doppler) | **IS THIS A BLACK HOLE?** · *every textbook drawing* (0.8 s) | hit, low pad |
| 2.0 | Freeze-nudge (tiny camera jolt) | **NOT EVEN CLOSE.** | record-scratch tick |
| 3.0 | Gravity switches on (bending 0 → 1 over 3–7 s): the far side of the disk climbs over the top | **GRAVITY BENDS LIGHT** | riser |
| 5.5 | Arrow on the arch | *that's the BACK of the disk* | whoosh |
| 7.0 | Under-image is now complete; arrow on it | *…and its UNDERSIDE* | click |
| 8.0 | State 2: bent, but evenly lit. Slow push-in, photon ring glints | **INTERSTELLAR GOT THIS RIGHT** | pad swell |
| 11.0 | Same frame, camera keeps drifting | **…BUT LEFT THIS OUT** | silence gap (1 beat) |
| 12.0 | Doppler switches on (0 → 1 over 12–15 s): the left side whitens, the right sinks to orange | (none) | riser 2 |
| **15.0** | **State 3: the real one.** Left side blazing, right dim; slow orbit so it reads as 3D | **THE REAL ONE.** | **drop**, resolving chord |
| 15–18 | Hold the payoff (3 s) | (only the line above) | chord rings out |
| 18.0 | Small labels on the two sides: *coming at you* (left) / *going away* (right) | **40× BRIGHTER** (between them) · *gas at half the speed of light* | soft clicks |
| 22.0 | Same image | *Interstellar's team rendered this version too.* · *Their verdict: "exceedingly lopsided."* | low pulse |
| 25.5 | Same image, camera finishes its arc | *Want the full 10-minute build?* · **Comment BUILD** (bottom of the safe band) | chord re-struck, full mix to the end, no fade |
| 28.0 | Hard cut to frame 0 (answer → bet loop) | | |

Three visible states: textbook → bent → real. Payoff at 15/28 = 54 %, held 3 s, with no text needed to see it.
Ending: the last 2 s hold the most beautiful frame. Target feeling: "no way".

## Every claim, and its source
- **The textbook picture is wrong.** The picture assumes light travels in straight lines. Near the hole it doesn't. That
  is the end-state render (shadow √27 checked to 0.0001 %).
- **"…the BACK of the disk"** is the lifted image of the far side, from our ray tracer. **"UNDERSIDE"** is the
  secondary image of the disk's lower face.
- **"INTERSTELLAR GOT THIS RIGHT"**: the film shows the gravitational lensing of the disk (James et al. 2015, CQG 32,
  065001).
- **"…BUT LEFT THIS OUT"**: §1.2 of the same paper: Nolan and Franklin "chose to omit the Doppler shifts in the movie".
- **"exceedingly lopsided"**: §4.2, verbatim: "A fully realistic accretion disk, Figure 15c, that is exceedingly lopsided,
  with the hole's shadow barely discernible, was obviously unacceptable."
- **"40× BRIGHTER"**: our render at r ≈ 7: 43.1×, which equals g⁴, checked by an independent tracer. The paper's
  Gargantua is a spinning hole with different numbers (frequency factors 1.5 and 0.4), so the reel says 40× for *this*
  black hole and the pinned comment explains it. (The paper gives no single ratio. With its factors the ratio is ~50×
  at one frequency and larger for total brightness.)
- **"half the speed of light"**: Keplerian gas at the inner edge (r = 6M) moves at 0.5c relative to a static
  observer. The paper says "roughly 0.55c" for its own hole.

## Honesty notes (description and pinned comment)
- The switching on is a visual device. Only the final image is physically exact. The middle frames show the effect
  "half on".
- The disk is a non-spinning (Schwarzschild) hole. Gas colours are true blackbody colours on a chosen temperature
  scale; a real disk this small would glow in X-rays. Stars are simulated points; the Milky Way glow is
  ESO/S. Brunier (CC BY 4.0, credited).
- AUTHENTICITY short-form block, as on every reel.

## What we measure (decides the 10-minute video)
- The ending asks for a keyword comment (BUILD) instead of likes: a clean count of demand that doesn't inflate the
  likes we're measuring, and avoids engagement-bait demotion. (Changed 2026-12-14; the long video doesn't exist yet,
  so "full video" would have been false.)
Benchmark: your best reels (planets_gap 17k+, infinite_hotel).
- **Go:** viewed-vs-swiped and average % viewed at or above planets_gap, and shares/saves at least that high, and
  comments that argue about or ask about Interstellar/black holes.
- **Rethink the angle:** good retention but no engagement → the image works, the Interstellar story doesn't.
- **Stop:** a high swipe-away in the first 2 s → even this image doesn't stop the scroll.
Read the numbers after 72 h.

## Build (after approval)
Vertical camera (hero in the safe band: nothing in the top 220, bottom 420 or right 140 px), separate bending and
Doppler ramps (the shader already has both), text and arrows as an overlay layer, the reel kit for sound, mix and
checks, `verify.py` for the numbers above. Render: 1,680 frames × ~0.8 s ≈ 25 min draft; HD at 8 samples/pixel
≈ 50 min. Effort M (about a day).
