# einstein_tile: notes (history moved out of the big guides)

## Reel plan and build history (from REELS.md, entry #25)

#### 25. einstein_tile: "Find where it repeats" · 3D · M · **viral 8** (planned 2026-12-13; built 2026-12-14)
- **Mechanic:** snap the stencil. A clear glass stencil, traced from a patch of the floor in amber, drops onto a glazed ceramic floor and slides until it snaps into a match.
  - On squares, hexagons and bricks it snaps on every beat (click, glint): repeating floors match all the time.
  - On the drop, every tile turns into the same single shape (the hat). The stencil slides on and on, beat after beat, with a faint red near-miss each time, and never snaps.
- **Frame 0 (thumbnail):** low and close over a sunlit glazed square-tile floor (ivory, terracotta grout), with the amber-traced glass stencil hovering just above, mid-drop. It's bright, real and tactile, and gives no answer.
- **First 3 s:** a hit on frame 0. The stencil lands and SNAPS at 0.5 s (click and a glint across the glass), slides one tile and snaps again at 1.0 s. A hexagon floor flips in on the beat (snap, 1.5 s), then bricks (snap, 2.0 s). By 3 s the game is obvious.
- **On-screen line:** "Find where it repeats" (3–4 words, trace-on).
- **Clarity (what the viewer reads):**
  - Small floor labels: "SQUARES", "HEXAGONS", "BRICKS", then "ONE SHAPE".
  - A live readout under the stencil: "tiles checked: 0 → 54,289". That's the true size of the generated patch, so nothing is claimed beyond what is shown.
  - The dark tiles carry the small label "mirror images" once.
  - Reveal caption: "It never repeats. Ever."
- **Comment bait:** "There has to be a repeat somewhere… right?" (people will scrub the frames looking for one).
- **Reveal (24–27 s):** the camera cranes up from the low follow shot to top-down. Amber cluster outlines bloom outward, nested (clusters inside clusters), and the caption lands on the drop. Overlays leave by 28.6 s.
- **Loop (hidden cut in a glint):**
  - The stencil lifts off and tilts, and a sun glint sweeps across its glass. Under the glint the floor is back to squares and the stencil drops into frame 0's pose.
  - Why it's allowed: the glint is a real highlight on a moving glass sheet, not a flash frame. The kit checks position and motion at the seam.
  - Sentence loop: "…Ever." → "Find where it repeats".
- **Beats:** 120 BPM. The snaps land on beats 1–4. The hat floor flips in on the bar-2 drop; the near-misses tick on the beats with a rising pitch. The crane-up and the reveal land on the main drop.
- **Open question:** "Who found it? A retired print technician. Full video."
- **Honest:**
  - Every floor is generated, never drawn: square, hexagon and brick lattices, and the hat floor from the authors' metatile rules (the long video's export3d.py, level 5: 54,289 hats, 6,912 mirrored).
  - "Never repeats" holds for every hat tiling (Smith, Myers, Kaplan, Goodman-Strauss 2023). The readout counts only the tiles actually shown.
  - The stencil's near-miss slides are real offsets, checked in verify.py to land on no match.
  - Mirror images are disclosed by the label; the spectre is left to the long video.
- **Overlap check:** a new mechanic ("snap the stencil" is a match test, not find-the-real-one or the infinite zoom). It uses the long video's tracing-sheet idea and glazed-tile materials in all-new 3D shots, not a cut of the video.
- **Look (vs the last 3 finished reels):**
  - Setting: real place (a sunlit ceramic floor).
  - Camera: crane (follows the stencil low, rises to top-down), not orbit, zoom-dive or dolly.
  - Sound: porcelain clinks, glass snaps and a low cello swell, not steel/bells, engine or plucked strings.
  - Text: trace-on.
  - Palette: the video's paper / ivory, terracotta and deep teal. At the feed-row check, make sure it isn't a sibling of infinite_hotel's cream/teal.
- **Build:** 3D. Reuse three/public/et_hats.json and the einstein_tile_common.tsx glaze materials; add square/hex/brick floor meshes and the glass stencil.
- **Why 8:** a satisfying ASMR snap loop that is instantly readable on mute, a "spot it" challenge that drives rewatches and comments, a premium glazed look, and a true headline story. It isn't a 9 because "never repeats" is a slightly abstract payoff without the long video's why.
- **Built (2026-12-14), `einstein_tile/reel/`, 20 s, Remotion 3D.** What the build changed:
  - **Whole-floor glass, not a small stencil (honesty).** Any small patch of a hat floor does recur (the long video says so); only the whole floor never lines up. So one glass sheet carries the tracing of every tile and slides as a whole.
  - **MATCH % replaces "tiles checked".** Each figure is over the whole complete floor: eight slides at 7.9 → 37.7 → 54.0 → 64.0 → 75.0 → 80.0 → 87.0 → 88.4%. verify.py tests all 1,918 candidate slides (best 88.36%, none 100%) with an independent k-d tree; the first version's hashing undercounted (88.0%) and was fixed.
  - **Reveal:** the whole-floor check ripples out while the camera cranes to top-down, and the red misfits form strands. No nested cluster outlines: the why stays in the long video.
  - **Timing:** 20 s; the hat floor drops at 4 s, the payoff at 12 s (60%). Frame 0's tracing sits half a tile off (lines through tile centres). No line shadows (a third grid). Flips sink and rise rather than standing tiles up.
  - **Render:** per-frame culling to the camera's footprint (the floors hold ~110k tiles) made it about 15× faster.
- **Rebuilt as v2 (`/reel fix`, 2026-12-14), 21 s; v1 kept as `*_v1.*` + `reel/v1_src/`.** v1 failed the satisfaction
  checklist (payoff was a caption over pale pink strands, no why, "Who found it?" replaced the answer, the sound faded to −26 dB
  into the seamless loop, many sub-42 px labels). What changed:
  - **Payoff as an event (12.0, 57%):** every misfit flares solid red with a white-hot front racing out while the camera pulls
    back; the loudest moment. Held 2.5 s.
  - **One-picture why (14.5–17.5):** the floor's own level-1..4 clusters light up one size per half bar as the camera pulls back
    to d≈400: "Shapes inside shapes, forever." Borders are drawn along real joints (hats either side in different clusters,
    `reel/export_clusters.py`), not the metatile polygons, which cut through ~25% of the hats. Checked against the long video's
    export. Note: the red misfit bands do NOT follow the big cluster borders (checked: they're less likely near them), so the reel
    never links the two.
  - **Ending:** a D-major chord lands with the biggest clusters at 17.5 and holds (−10 dB) to a hard cut into frame 0; no
    seamless loop. "Who found it?" moved to the description; a quiet "Full story → full video" at 18.5.
  - **Text:** everything ≥ 44 px, "tiles checked" dropped, rule line shortened to "Slide it till it fits".
  - **Render gotcha:** at d≈400 a 0.1 near plane z-fights grout with tile tops in screen-row bands; the near plane now scales
    with distance (0.05·d).

## Script lesson (from SCRIPT_GUIDE.md)

"Felt complicated" was fixed by splitting a shot that introduced two new things (rule: one new thing per picture).
