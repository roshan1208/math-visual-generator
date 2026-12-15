# square_drill: notes (history moved out of the big guides)

## Reel plan and build history (from REELS.md, entry #2)

#### 2. square_drill: "How is this hole square?" · 3D · M · **viral 9**
- **Mechanic:** impossible-looking moment, then an x-ray. A 3D drill bores a crisp square hole in oak, in a seamless loop, and the viewer can't see how. It isn't a game: the impossible object is the hook, and a game would only delay it.
- **Frame 0 (thumbnail):** a crisp square hole in pale oak, with the bit a motion blur inside it and sawdust in the air. The square reads instantly.
- **On-screen line:** "…makes square holes" (the first half of a sentence loop)
- **Clarity (what the viewer reads):** frame 0's line already names it (a drill that makes square holes). Small label on the bit: "drill bit". At the x-ray, a label "a rolling triangle" with an arrow to the Reuleaux triangle, and "guide" on the square frame. Reveal caption: "A triangle cuts the square."
- **Comment bait:** "Fake or real?"
- **Reveal (26–28 s):** the wood turns to glass. Inside, a Reuleaux triangle rolls round a square guide, touching all four sides.
- **Loop (seamless + sentence loop):** the x-ray is a glass band that sweeps down the block over the last 3 s. At the seam its last sliver is
  leaving the bottom edge, and frame 0 starts with that sliver. The bit spins at a constant rate, so its phase matches. The last words "This
  triangle…" run into frame 0's "…makes square holes".
- **Beats:** every 120° of bit rotation lands on a beat; the bores push in on bars 1–8; the x-ray lands on the drop.
- **Open question:** "Why does a triangle make a square?" (constant width, answered in the long video)
- **Honest:** Watts' drill cuts about 98.8% of the square (slightly rounded corners). The render must show the true rounded corners, not perfect ones. verify.py checks the swept area.
- **Why 9:** "fake or real?" impossible objects pull huge comment counts. We reuse square_drill_geom.ts.
- **Built (2026-12-13), `square_drill/reel/`, 24 s, remotion.** What the build changed:
  - **Length and rhythm:** 24 s, not ~30. The oak plank feeds left one spacing per bore, like a press: a bore every bar (0–8 s), every beat pair (8–11 s), the x-ray on the 12 s drop, two more bores from 20 s.
  - **Loop:** the feed makes the seam, not a glass band. The plank moves exactly 10 spacings (two grain tiles) and the bit turns 79 whole 120° steps, so the last frame runs into frame 0.
  - **Guide:** it sits inside the round housing (as in Watts' floating chuck), hidden until the x-ray. The camera cranes to top-down for the x-ray; the bit's outline leaves a trail over one 120° step that fills the square except the round corners ("corners: 98.8% cut").
  - **Sound:** a motor whine tuned to the spin rate dives two octaves on the drop (slow motion) and climbs back.
  - **Gotcha:** don't toggle `material.transparent` per frame in a Remotion shot: a sequential render never recompiles the shader, so a fade that works in stills stays opaque in the video. Keep `transparent: true` and fade `opacity`.
- **v2 fix (2026-12-14, `/reel fix square_drill`; v1 kept as `*_v1.*`).** Graded 1/7 on the satisfaction checklist (only the one-picture why passed). What changed:
  - **Bet in second one:** frame 0 reads "Square holes. / Fake or real?" over v1's frame-0 picture (the feed thumbnail is unchanged).
  - **Payoff as an event:** the trail fills the square over 4.5 s (one 120° step, slow motion) and at **18.0 s** the square completes and flashes: the loudest hit of the reel (−6.4 dB vs the drop's −9.8), the chord turns D major. Caption "A triangle cuts the square."
  - **Held landing:** still in glass, the bit lifts and the plank feeds the glowing square out from under the head; the wood comes back and the reel holds 4 s on the real hole in oak, from above, with "Real." (answers the bet), a held chord and a last knock at 23 s. "Full story → full video" small at 21.5 s.
  - **Cut:** all small labels ("drill bit", "X-RAY · SLOWED DOWN", "square guide", "corners: 98.8% cut"; the 98.8% moved to the description and pinned comment), "Why a triangle?", the two late bores and the sentence loop. The loop is now a hard cut (answer → bet).
  - **Gotchas:** with the camera top-down, an opaque housing lifting toward the lens fills the frame: lift and feed while it's still glass. Draw x-ray overlays with `depthTest: false` (the opaque bit hid a trail drawn at the wood's surface), and let the payoff shape settle to the surface before the camera tilts, or it parallaxes off its hole.
