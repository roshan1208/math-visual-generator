# Everyday track (decided 2026-12-15)

Goal: a real audience and earnings. Topics people meet every day, which also help them: a claim title, a real object,
the promise shown by 0:40, and a second layer by 2:30 (SCRIPT_CARD "Opening gate"). Order: SERIES.md "Build queue".
Every number below is a starting point: verify.py checks and hedges each one at build time.

| Folder | Series | Second layer (by 2:30) | Real footage / 3D |
|---|---|---|---|
| `braess` | Why traffic is weird, ep 1 | Real cases where closing a road sped traffic up (Seoul's Cheonggyecheon, 2003; hedge) | Aerial city traffic; 3D town map |
| `phantom_jam` | Why traffic is weird, ep 2 | One car keeping a steady gap damps the wave (Stern et al. 2018) | Ring-road experiment footage if licensable, else our 3D ring |
| `crash_floors` | | Crumple zones and airbags: same energy, longer stop, smaller force | Crash-test stock; 3D car + building side by side |
| `gps_relativity` | | Satellite clocks are set slow on purpose before launch | Phone map; 3D Earth and GPS constellation |
| `compound_72` | | The same rule against you: 24% card debt doubles in 3 years | Coins/jars macro; no brands, not financial advice |
| `noise_cancel` | | Why voices still get through (high, sudden sounds) | Headphones macro; 3D waves meeting |
| `microwave_spots` | | Measure the speed of light with a chocolate bar | Real chocolate test (film or stock); 3D standing waves |
| `battery_lie` | | What really helps a battery last (source every claim) | Phone in the cold; 3D cell cutaway |
| `wifi_room` | | Where to put the router | 3D floor plan with signal heat map |

Picture-series slots in the queue use the planned episodes 3–5 (`afterimage_colour`, `blind_spot`, `jpeg_missing`).
`camera_guess` (Bayer filter) and `ray_tracing` stay optional episodes 6–7.

# Image & movie mini-series (decided 2026-12-11)

Five videos on how pictures and movies really work, one idea each. Build #33 first (right after square_drill), the
rest later, spread between other topics. Each episode owns its idea: never spend a later episode's idea early.

| # | Folder | Title | The one idea | Its 3D |
|---|---|---|---|---|
| 33 | `screen_yellow` | Your screen has never shown you yellow | Your eye is an averaging machine: a pixel is the average of its patch (a face reads at ~16×16 blocks), and a screen fakes every colour with red, green and blue lights too small to separate | core: a glass slab sliced by a light beam into averaged blocks (the guessing game); a dive into a phone screen's subpixels, then a pull-back where red + green blend into yellow |
| — | `jpeg_secret` | Your photos throw away 90% of themselves | JPEG: 8×8 blocks rebuilt from a few smooth waves; what it discards and why you can't tell | hero shot: a photo peeling apart into its wave layers |
| — | `camera_guess` | Your camera sees in black and white | The Bayer filter: each sensor pixel sees one colour, and two thirds of every photo's colour is filled in by a guess | core: light falling through a colour-filter grid onto a sensor |
| — | `movie_frames` | A movie never moves | 24 still frames a second, and why the brain fills the gaps (and why games want 60) | hero shot: a film strip unspooling into a flipbook (not wagon_wheel's aliasing: that video owns it) |
| — | `ray_tracing` | How a game draws one frame | Light traced backwards from your eye: every pixel is a ray asking "what do I see?" | core: rays fired from a camera through a pixel grid into a scene |

**Pinned for #33** (the build chat checks each against sources in verify.py and the description):
- Face recognition from very coarse images (Harmon 1973 blocked Lincoln portrait, Harmon & Julesz 1973; later studies put
  faces at roughly 16×16 pixels): hedge the exact number.
- Screens: each pixel is red, green and blue subpixels; 8 bits each, so 256³ = 16,777,216 colours. Some phone screens
  use other layouts (e.g. shared subpixels): one honest line.
- Three cone types; spectral yellow (~580 nm) and red + green light look identical (metamerism).
- Owned by later episodes, so NOT in #33: JPEG and compression (one line in the description at most), camera sensors
  and the Bayer filter, frame rate, ray tracing.
- Pictures: public-domain only (e.g. NASA's Apollo 17 Earth, a pre-1928 portrait), credited; a generic phone, no brand.
- Inspired by a viral "guess the animal" slicing Short: borrow nothing of its look (no wooden board, knife, animal or
  caption style). Ours is glass, light and maths.

# Final 15 v2 (#18–32, decided 2026-12-10)

Picked for two audiences at once: curious general viewers (an everyday hook, every step visual) and experts or
scientists (a named discovery or a recent result, every claim exact and sourced). No more probability videos; more
physics, space and recent mathematics. #17 `point_nine` is being built. colliding_blocks (3Blue1Brown's signature
video) and rope_earth (too slight for experts; it works as a Short) are benched. The prompts are in PROMPTS.md.

| # | Folder | Title (click line) | One persistent world | Payoff (verify.py) | Act 2: the bigger question | 3D |
|---|---|---|---|---|---|---|
| 18 | `square_drill` | A drill that makes square holes | Odd shapes rolling smoothly between two boards, then a bit turning inside a square guide | A Reuleaux triangle has constant width, so it turns inside a square, touching all four sides; Watts' drill cuts about 98.8% of the square (slightly rounded corners) | Barbier's theorem: every constant-width shape of width w has perimeter exactly πw. Coins (the UK 50p) and why manhole covers can't fall in | core: the bit turning in its guide and cutting the hole; the constant-width idea in Manim |
| 19 | `cicada_primes` | Why some insects count in prime numbers | A forest floor across the years: broods and predators on their cycles | 13- and 17-year cycles rarely meet predators: a 17-year brood meets a 6-year predator every 102 years, a 12-year brood every 12 | 2024: Broods XIII and XIX came out together, the first time since 1803; next in 2245. The rival "hybrid avoidance" idea | no |
| 20 | `lagrange_points` | Five places in space where a spacecraft parks for free | The Sun and Earth in a turning frame: gravity plus spin as a glowing landscape with five flat spots | L1–L3 are saddles (unstable: JWST at L2, about 1.5 million km out, needs small burns); L4 and L5 sit 60° ahead of and behind Earth | L4/L5 are hilltops, yet stable, thanks to the Coriolis force, but only when one mass is more than 24.96× the other (Routh). That's why Jupiter has thousands of Trojan asteroids | core: the landscape, a craft rolling off the saddles, the Trojan swarms; force balance in Manim |
| 21 | `line_universe` | A 1 cm line has as many points as the whole universe | One centimetre of ruler, mapped onto a line, a square, all of space | Pair the points by interleaving digits (Cantor, 1877) | A single unbroken curve that fills a whole square (Peano 1890, Hilbert 1891), and why such a map can't be both smooth and one-to-one | no; callback to infinite_hotel |
| 22 | `antipodes` | Two opposite places on Earth have the same temperature right now | The globe, its temperature field, two opposite pointers turning | The opposite-point difference flips sign along any great circle, so it must hit zero | Borsuk–Ulam (1933): some opposite pair matches temperature *and* pressure at once | core: the globe, its field, the pointers; flat steps in Manim |
| 23 | `einstein_tile` | The shape mathematicians hunted for 60 years | One floor, tiled piece by piece, that never repeats | 2022: David Smith, a retired print technician, found the "hat": one tile that covers the plane but never repeats (paper with Myers, Kaplan, Goodman-Strauss, 2023) | The hat needs mirror copies; the "spectre" (May 2023) doesn't. And the history: Berger's 20,426 tiles (1966), Penrose's two (1974), quasicrystals (Shechtman, 1982; Nobel 2011) | no |
| 24 | `sunlight_age` | The sunlight on your skin is thousands of years old | The Sun cut open, one photon zigzagging out from the core, then 8 minutes to Earth | A random walk of N steps only gets about √N steps away, so escaping takes thousands of years or more | Why published estimates range from ~10,000 to ~170,000 years; never give one exact number | hero shot: the glowing Sun cut open, hook and finale; the walk in Manim |
| 25 | `braess` | Adding a road made traffic worse | A town map with thousands of car dots choosing routes | 4,000 drivers: 65 min each; add a free shortcut and everyone takes 80 (Braess, 1968) | The spring version: cut a string and the weight rises (Cohen and Horowitz, Nature, 1991) | no |
| 26 | `why_three` | Why does space have exactly 3 dimensions? | The universe with a dimension dial reading D = 3 | Orbits are stable only in D ≤ 3 (Ehrenfest, 1917); sharp, echo-free sound needs odd D ≥ 3 (Huygens' principle, Hadamard); only D = 3 does both | Knots exist only in 3D (in 4D every knot falls open), and Tegmark's 1997 chart of space × time dimensions with one habitable cell. Caveat: tiny curled-up extra dimensions escape the argument | core: the dial, the orbit under 3D vs 4D gravity (real simulation, labelled), the sound shell vs the 2D ripple's wake, the knot slipping through the 4th direction (as colour); the logic and the chart in Manim. No tesseracts |
| 27 | `turing_spots` | How the leopard gets its spots | A blank skin where two chemicals react and spread, live | Reaction–diffusion: a short-range activator and a long-range inhibitor make spots and stripes by themselves (Turing, 1952) | Change one number: spots, stripes, mazes. Body shape decides: a spotted animal can have a striped tail, never the reverse (Murray). Evidence in fish (Kondo and Asai, 1995); proven for some animals, not all | no (real simulations) |
| 28 | `falling_slinky` | Drop a slinky, and its bottom floats in mid-air | A stretched slinky hanging from a hand, released, slowed down | The bottom feels nothing until the collapse wave arrives (about 0.3 s for a toy slinky: hedge) | The centre of mass falls normally the whole time: the wave and the centre-of-mass picture agree | core: hanging, release, slow-motion collapse; the reasoning in Manim |
| 29 | `brachistochrone` | The fastest slide isn't a straight line | A wooden ramp workshop: straight ramp, steep dive, curve | The cycloid wins: in our race (drop 2, width π) the straight ramp is 18.5% slower; Johann Bernoulli's 1696 challenge | Bernoulli's trick: treat the ball as light bending through layers (Snell's law). Then the tautochrone: from any height the trip takes the same time (Huygens, 1673) | no: the race must read side-on |
| 30 | `foucault` | The pendulum that proves the Earth spins | A pendulum on a turning globe, its swing drifting against the floor | The swing turns once every 23.9 h ÷ sin(latitude): once a day at the pole, about 32 h in Paris, never at the equator (Foucault, Panthéon, 1851) | Why sin(latitude)? Carry an arrow around a loop on a sphere and it comes back turned by the area the loop encloses: the same geometry as the pendulum | core: the globe with pendulums at several latitudes; the sin geometry in Manim |
| 31 | `coastline` | How long is Britain's coastline? Infinite. | Rulers shrinking along a coast; a Koch snowflake growing spikes | Shorter ruler, longer coast; the Koch snowflake has infinite perimeter but only 1.6× its triangle's area | Fractal dimension: Britain's west coast ≈ 1.25 (Richardson; Mandelbrot, 1967): hedge the number | hero shot: a dive toward a procedural fractal island; the rest in Manim |
| 32 | `orange_stack` | A grocer's orange pyramid took 400 years to prove | A market stall, oranges stacked layer by layer | Kepler (1611): nothing beats the pyramid's 74.05% (π/√18); Hales proved it by computer (1998), formally checked in 2014 | Two different stackings (ABAB, ABCABC) tie at 74%; a random pour gets only ~64%. In 8 and 24 dimensions there's a perfect answer: Maryna Viazovska (2016), Fields Medal 2022 | core: oranges stacking, the gaps, the two layerings; the dimensions finale in Manim |

Facts to pin in verify.py (beyond the table): the Reuleaux drill's 98.77% of the square; LCMs for the cicada cycles;
the Routh ratio (25 + √621)/2 ≈ 24.96; Hales 1998 and Flyspeck 2014; Viazovska's 24-dimension work was with Cohn,
Kumar, Miller and Radchenko; Foucault: 67 m wire, 28 kg bob, Paris at 48.85° N; Tegmark, Classical and Quantum
Gravity, 1997. Competition: Vsauce and Veritasium have famous brachistochrone and slinky videos. Use our own world,
story and look, and never borrow anyone's framing or visuals.


# (Superseded 2026-12-10 by Final 15 v2 above) The final 15 (#14–28, decided 2026-12-09), plus #11–13

**Final pick (2026-12-09, after the first uploads):** infinite_hotel is the channel's best video, so three infinity
sequels are spaced through the list (infinite_jar #14, line_universe #20, point_nine #28). Too many in a row would bore
viewers, so the other twelve alternate between space, physics, nature, data and geometry, for an audience fascinated
by science and math in general. No two neighbours share a subject. New picks were checked by computation (✓).
The earlier list (2026-12-09 morning) is kept at the end, under 'Earlier list and bench'.

(History: v4 research, 2026-12-08; revised twice on 2026-12-09.)

**Revision (user, 2026-12-09):** every video must amaze, and the channel is math *and* physics. pigeonhole and
missing_square scored well but were too mild (a shrug, a picture trick), so they were dropped. brachistochrone and
falling_slinky (both physics, both checked by simulation) replace them. friendship_paradox moved to #22 so the probability
videos (bayes 12, galton 19, friendship 22) are spread out.

## How they were picked
1. **Demand.** Topics with proven pull: the biggest recent math videos (3Blue1Brown's "Why colliding blocks
   compute pi", about 6.7M views; Veritasium's math videos, around 9M), and the facts that every "sounds impossible
   but true" list repeats. View-count data online is thin (trackers only sample recent uploads), so demand is
   one score among six, not the whole decision.
2. **Long list:** 38 candidates.
3. **Scores** (1–5), weighted toward the user's priorities:

   | Criterion | Weight | What it checks |
   |---|---|---|
   | Click | ×3 | The title sounds impossible within 2 s |
   | Visual | ×3 | Plays to Manim's strengths (motion, geometry, pattern, scale) and has a thumbnail frame |
   | Script | ×3 | Familiar hook, an everyday example, a felt problem, and a payoff a 12-year-old can follow |
   | Proof | ×2 | Can be shown honestly on screen |
   | Demand | ×2 | Proven interest |
   | Distinct | ×1 | Unlike our 10 |

   Maximum 70.
   **Quality bar (2026-12-24):** overall = total ÷ 7, out of 10. Build only at ≥ 8.0 (≥ 56) with Click, Visual
   and Script each ≥ 4 (BUILD_CARD chat A topic gate). A topic below it is folded into a stronger video, made a reel, or dropped.
4. **Fact test:** the core claim of every pick was checked by computation (all pass), before anything was written.
5. **Order:** subjects alternate, so the three probability/statistics topics are spread out.

## In build order
| # | Folder | Title (click line) | One persistent world | Payoff (verified) | Suggested shape / style | Score |
|---|---|---|---|---|---|---|
| 11 | `wagon_wheel` | Why car wheels spin backwards on camera | A wheel filmed by a camera whose frames are snapshots | A camera samples ~24 times a second: a spoke that moves almost one gap per frame looks like it moved back | `mystery` / `curious_friend` | 68 |
| 12 | `bayes_test` | A 99% accurate test says you're sick. You probably aren't. | A town of 1,000 people as dots | 1 in 1,000 sick, 99% accurate test: only about 9% of positives are sick | `guess_first` / `coach` | 66 |
| 13 | `coin_rotation` | The SAT question with no right answer | Two coins on a table | A coin rolled around an equal coin turns twice, not once; the 1982 SAT's answer (3) was wrong, the truth was 4 | `myth_buster` / `storyteller` | 64 |
| 14 | `infinite_jar` | Add 10 balls, take 1 out, forever. The jar ends up empty. | A glass jar and numbered balls; a clock racing toward midnight (each step takes half the time of the last) | Ball n leaves at step n, so every ball is gone by midnight ✓, though the count grows 9, 18, 27… ✓ (Littlewood 1953, Ross 1976) | `thought_experiment` / `storyteller` | 63, and infinite_hotel is our best video |
| 15 | `gravity_tunnel` | Jump into a tunnel through the Earth. You'd come out in 42 minutes. | A cut-away Earth with a tunnel straight through it, a falling traveller | Uniform Earth: 42.2 min one way, 7.9 km/s at the centre ✓; the real Earth's dense core makes it about 38 min (hedge) | `guess_first` / `awe` | 66 |
| 16 | `benford` | Why do 30% of real numbers start with a 1? | A wall of real-life numbers (prices, heights, populations) sorting by first digit | log10(1+1/d): 30.1% start with 1, 4.6% with 9 ✓; powers of 2 and Fibonacci numbers match to 0.1% ✓ | `mystery` / `curious_friend` | 63 |
| 17 | `square_drill` | A drill that makes square holes | Rolling shapes between two boards, then a drill | Shapes of constant width (Reuleaux triangle) roll like circles; spun the right way, it cuts an almost-square hole | `escalating_challenge` / `storyteller` | 63 |
| 18 | `sunlight_age` | The sunlight on your skin is thousands of years old | The Sun cut open: a photon's zigzag from core to surface, then 8 minutes to Earth | A random walk only gets about √N steps away ✓, so escaping takes thousands to over a hundred thousand years (estimates vary: hedge), then 8.3 min to us ✓ | `scale_ladder` / `awe` | 58, picked for space |
| 19 | `colliding_blocks` | Two blocks collide, and count the digits of π | A frictionless floor, a wall, two blocks and a counter | Mass ratios 1, 100, 10,000, 1,000,000 give 3, 31, 314, 3141 collisions (simulated) | `mystery` / `awe` | 62 |
| 20 | `line_universe` | A 1 cm line has as many points as the whole universe | A ruler's centimetre stretched, folded and mapped onto ever bigger spaces | Each point of the line pairs with exactly one point of an endless line, a square, all of space: interleave the digits (Cantor, 1877) | `escalating_challenge` / `deadpan` | 58, infinity series |
| 21 | `cicada_primes` | Why some insects count in prime numbers | A forest floor through the years; cicada broods and predators on cycles | A 17-year brood meets a 6-year predator every 102 years, a 12-year brood every 12 ✓ (the leading hypothesis: hedge) | `mystery` / `storyteller` | 60 |
| 22 | `falling_slinky` | Drop a slinky, and its bottom floats in mid-air | A slinky hanging from a hand, filmed in slow motion | The bottom can't 'know' the top was let go until the collapse wave reaches it: it stays still ✓, then everything lands at once, about 0.3 s later for a toy slinky | `mystery` / `curious_friend` | 60 → picked for physics |
| 23 | `braess` | Adding a road made traffic worse | A town's two routes with cars as dots | 4,000 drivers: 65 min each; add a free shortcut and everyone takes 80 | `escalating_challenge` / `deadpan` | 62 |
| 24 | `antipodes` | Two opposite places on Earth have the same temperature right now | The Earth's equator as a ring of temperatures | Opposite-point difference g(x) flips sign by half a turn, so it must hit zero somewhere | `mystery` / `awe` | 63 |
| 25 | `brachistochrone` | The fastest slide isn't a straight line | A wooden ramp workshop: balls racing down a straight ramp, a steep dive, and a curve | The cycloid wins: in our race (drop 2, width π) the straight ramp is 18.5% slower ✓; Johann Bernoulli's 1696 challenge | `race` / `storyteller` | 59 → picked for physics |
| 26 | `coastline` | How long is Britain's coastline? Infinite. | A coastline, measured with ever shorter rulers | Shorter ruler, longer coast; the Koch snowflake has infinite perimeter but only 1.6× its triangle's area | `scale_ladder` / `awe` | 63 |
| 27 | `rope_earth` | Add 1 metre of rope around the Earth. How high does it lift? | The Earth and a football, side by side, each with a rope | About 16 cm, for the Earth and for the football alike (1 m ÷ 2π) | `guess_first` / `storyteller` | 60 |
| 28 | `point_nine` | 0.999… is exactly 1 | A number line zoomed in forever, the gap that never appears | 1/3 = 0.333…, so 3/3 = 0.999… = 1; no number fits between ✓ | `myth_buster` / `coach` | 59, infinity series |

Notes:
- **Competition.** 3Blue1Brown has made colliding_blocks and Bayes, and Veritasium has made coin_rotation.
  Demand is proven; our story, world and look must be our own. Never borrow their framing or visuals.
- **Facts to pin down in verify.py:**
  - SAT 1982: the answer choices lacked the correct 4; three students reported it.
  - Hair counts: hedge, "fewer than a million".
  - Braess: Dietrich Braess, 1968.
  - Koch/coastline: Lewis Fry Richardson; Mandelbrot, 1967.
  - Square drill: Harry Watts, 1910s; the corners are slightly rounded.
  - Friendship paradox: Scott Feld, 1991.
  - Colliding blocks: Gregory Galperin, 2003.
  - Brachistochrone: Johann Bernoulli's challenge, 1696; Newton's anonymous answer (the 'lion by its claw' line is
    a famous anecdote: hedge it). Tautochrone: Huygens, 1673.
  - Slinky: collapse time about 0.3 s for a toy slinky (it depends on the slinky: hedge).
  - Braess springs: Joel Cohen and Paul Horowitz, Nature, 1991.
  - Infinite jar: Littlewood (1953), Ross (1976). It's a 'supertask': philosophers still argue about it, so frame it honestly.
  - Gravity tunnel: about 38 min for the real Earth (Klotz, 2015): hedge it.
  - Benford: Simon Newcomb (1881) noticed worn log tables; Frank Benford (1938).
  - Sunlight age: published estimates range from about 10,000 to 170,000 years. Never give one exact number.
  - Cicadas: Broods XIII and XIX emerged together in 2024, the first time since 1803. Prime cycles are the leading
    hypothesis, not proven.
  - Line vs universe: Cantor's 1877 letter to Dedekind ('Je le vois, mais je ne le crois pas').
- **Competition:** Vsauce and Veritasium have famous brachistochrone and slinky videos. Same rule: our own world,
  story and look.

## 3D shots (decided 2026-12-09; the prompts are in PROMPTS.md)
`core/shot3d.py` splices GPU 3D shots (three.js, `three/`) into the Manim render (see BUILD_CARD "3D shots").
The rule: 3D where depth *is* the explanation or the wow; 2D where a flat view explains it more clearly.
**Upgrade (2026-12-13, the user: "use 3D where possible to make videos more visually appealing"):** every new video gets at least
hero 3D shots (the hook, key reveals, the finale), even when its explanation stays 2D. A 3D shot may never make a step
harder to follow: where flat reads better, render the 3D camera locked side-on or top-down (premium materials and light,
flat readability).
| Video | 3D | What |
|---|---|---|
| infinite_jar | no | A jar and balls read best flat, like the hotel |
| gravity_tunnel | core | The cut-away Earth, the traveller falling through, tunnels at different angles. The timing graph stays 2D |
| benford | no | Numbers and bar charts read best flat |
| square_drill | core | The Reuleaux bit turning inside its square guide, seen from an angle, cutting the hole |
| sunlight_age | hero shot | The glowing Sun, cut open, for the hook and the finale. The random walk itself stays 2D |
| colliding_blocks | no | 1D motion and the circle in Act 2 are clearest flat |
| line_universe | no | The mappings are clearest flat |
| cicada_primes | no | Timelines read best flat |
| falling_slinky | core | The helix hanging, released, collapsing in slow motion |
| braess | hero shots | The hook: a miniature-city diorama at dusk, headlight streams on the two routes; the new road is built and the jam forms. Act 2: the real spring-and-string rig in 3D, cut the string, the weight *rises*. The route maths stays a flat 2D map |
| antipodes | core | The spinning globe, its temperature field, opposite pointers; the Act 2 sphere |
| brachistochrone | core, locked side-on | The wooden ramp workshop in 3D (real wood, steel balls, light), the camera locked side-on so the curve's shape still reads as the answer; slow-motion photo-finish. Snell's-law layers and the tautochrone proof in 2D |
| coastline | hero shot | The hook: a camera diving from high above toward a procedural fractal island; the coast keeps sprouting detail. The rulers and Koch stay 2D |
| rope_earth | core | The rope around a lit Earth, then lifted at one point. The 121 m geometry stays 2D |
| point_nine | no | A number line is flat |
| einstein_tile | hero shots | The hook and finale: a vast floor of glazed ceramic hat tiles, low camera gliding to the horizon, never repeating; the mirror tiles in a second glaze. The tiling logic stays 2D, top-down |
| turing_spots | core | The real simulation mapped onto 3D shapes: a stylised fish and a tapering tail (cone) growing their pattern live; on the cone, spots on the wide end turn to stripes on the narrow end (Murray's rule: depth *is* the explanation). Parameter sweeps stay 2D. Stylised, never a realistic animal |

## Act 2: the depth section per video (for 5–8 min, see SCRIPT_CARD "Long and gripping")
Starting points. The script writer may find a better one; it must raise the stakes, not recap. ✓ = checked by
computation.

| # | Video | Act 2: the bigger question |
|---|---|---|
| 11 | wagon_wheel | Helicopter blades that look frozen on video; engineers use strobe lights to "freeze" spinning machines and inspect them |
| 12 | bayes_test | Test positive a second time: 9% jumps to about 91% ✓. Why doctors re-test |
| 13 | coin_rotation | The Earth does it too: it spins about 366.24 times a year relative to the stars, not 365 ✓ |
| 14 | infinite_jar | It depends *which* ball you take out: remove ball 10 each time instead of ball 1, and the counts at every step are identical ✓, but the jar ends infinitely full ✓. Infinity cares about which, not how many. Call back to infinite_hotel |
| 15 | gravity_tunnel | Any straight tunnel, even London to Paris, takes the same 42 min ✓, the same as half an orbit skimming the surface (84 min round trip ✓). The real Earth's dense core: about 38 min through the centre (hedge) |
| 16 | benford | Catching liars: invented numbers don't follow the law, and fraud investigators check for it (hedge the examples). Why it happens: things that grow by multiplying spend the longest time starting with 1 (a log scale) ✓ |
| 17 | square_drill | Coins of constant width (the UK 20p and 50p are curved heptagons), and why manholes are round |
| 18 | sunlight_age | The neutrinos made in the same reactions fly straight out in 2.3 s ✓ and stream through your body right now (tens of billions per cm² per second: hedge) |
| 19 | colliding_blocks | Why π? Energy and momentum turn every collision into an equal step around a circle (the hardest: give it the most time) |
| 20 | line_universe | Even a square, or all of space, has no more points than the line (interleave the digits); Cantor wrote 'I see it, but I don't believe it'. Then what *is* bigger? The callback to infinite_hotel's ∞ > ∞ |
| 21 | cicada_primes | Two broods, 13 and 17 years, meet only every 221 years ✓; in 2024 they emerged together for the first time since 1803 |
| 22 | falling_slinky | Why: a push or pull travels at a finite speed through anything, even a 'solid' (hedge the comparison); the centre of mass falls exactly like a dropped stone the whole time, the slinky just rearranges around it (Newton's second law) |
| 23 | braess | The same paradox in physics: a weight hung from two springs joined by a short string rises when you cut the string ✓ (Cohen & Horowitz, 1991). Real cities that removed a road (Seoul's Cheonggyecheon, early 2000s; hedge) can be a short coda |
| 24 | antipodes | On the whole globe: one opposite pair matches in temperature and pressure at once (Borsuk–Ulam) |
| 25 | brachistochrone | Let balls go from different heights on the same curve: they all reach the bottom together ✓ (tautochrone; Huygens used it for pendulum clocks, 1673) |
| 26 | coastline | How wiggly is a coast? Fractal dimension (Britain's west coast ≈ 1.25, Richardson/Mandelbrot); hedge the number |
| 27 | rope_earth | Pull the 1 m longer rope up at a single point instead: it rises about 121 m, taller than a 30-storey building ✓ |
| 28 | point_nine | Infinite sums that land exactly: 1/2 + 1/4 + 1/8 + … = 1 ✓ (Zeno's race), and why 'infinitely close' means 'equal' |

## Close but not picked (59–60)
- stacked ball drop (61: a tennis ball on a basketball bounces up to about 9× higher in theory ✓, about 7× with real
  masses ✓; three balls → 49×. Too close to colliding_blocks (elastic collisions) for now: next in line)
- pigeonhole (63) and missing_square (62): dropped 2026-12-09 for not amazing enough
- hexagon honeycomb (59)
- great-circle flight routes (59: needs accurate map data)
- 100 prisoners riddle (59: hard to explain without leaps)
- Prince Rupert's cube (60: needs real 3D)
- bus-waiting paradox (58: too close to friendship_paradox)
- Olbers' dark night sky (58)
- Collatz (58: no proof, so no satisfying payoff)

## Rejected
- Banach–Tarski: can't be explained honestly to a 12-year-old. (1+2+3+… = −1/12 revived 2026-12-23 as a myth-buster, see below.)
- Mandelbrot zoom: needs complex numbers.
- Gabriel's horn: needs calculus. (Revived 2026-12-23 with the paint framing, see below.)
- Prime spirals: too close to sunflower.
- The bottom of a rolling wheel standing still: too close to coin_rotation.
- Falling Moon: the Moon is already in three videos.
- Doubling puzzles (rice on a chessboard): paper_fold already did doubling.
- Mercator/Greenland: saturated, and needs map data.
- Sphere eversion: needs 3D.

## Earlier list and bench (kept for reference)
The order before the final pick (#14–25): coastline, braess, brachistochrone, dvd_corner, antipodes, galton_board, square_drill, colliding_blocks, friendship_paradox, falling_slinky, rope_earth, block_stack.
Benched for variety and audience (good ideas, ready to build later with these rows):

| # | Folder | Title | World | Payoff | Shape / style | Score |
|---|---|---|---|---|---|---|
| — | `dvd_corner` | Will the bouncing logo ever hit the corner? | An old screen with a bouncing logo (our own shape, no brand) | Unfold the screen into a grid of mirrored copies: corners happen at a common multiple of the two widths | `thought_experiment` / `curious_friend` | 65 |
| — | `galton_board` | Random balls always make the same shape | A pegboard (Galton, 1889) | Each ball is random, yet the pile is a bell: with 10 rows, the middle 5 of 11 bins catch about 89% | `race` / `deadpan` | 62 |
| — | `friendship_paradox` | Your friends have more friends than you | A party network of people and links | Popular people are counted in many friend lists; in our test networks about 77% had fewer friends than their friends' average | `guess_first` / `curious_friend` | 65 |
| — | `block_stack` | Stack blocks past the table edge, as far as you like | A table edge and a growing stack | Overhang = 1/2 + 1/4 + 1/6 + …: 4 blocks clear a full length, 31 clear 2, 227 clear 3, forever | `scale_ladder` / `deadpan` | 61 |

| # | Video | Act 2 |
|---|---|---|
| — | dvd_corner | Will it ever hit exactly? It depends on whether the start lines up; otherwise it only comes ever closer (billiard paths) |
| — | galton_board | Why bell curves are everywhere: heights, errors, scores. Many small random nudges add up |
| — | friendship_paradox | Turning it into a tool: watching friends of random people spots outbreaks earlier (Christakis & Fowler, 2010; hedge) |
| — | block_stack | It grows forever but painfully slowly (227 blocks for 3 lengths ✓); smarter stacks lean out much further |

| Video | 3D | What |
|---|---|---|
| dvd_corner | no | A screen is flat; the mirrored-grid unfolding is 2D |
| galton_board | hero shot | The hook and finale: a lit, tilted pegboard with thousands of real balls. Paths and Pascal stay 2D |
| friendship_paradox | no | A network reads best flat |
| block_stack | hero shot | The hook and finale: the leaning stack with real light and shadow, the camera circling to prove it stands. Centre-of-mass reasoning stays 2D side-on |

## How pictures really work: episodes 2–5 (added 2026-12-13, after screen_yellow passed 900 views in 24 h)
screen_yellow is episode 1 (its UPLOAD.md says "episode 1 of 5"). Each episode grows out of something the previous
one taught, so a viewer who finishes one wants the next. Each ends by pointing to the next episode. Same playlist.
Every episode gets its own identity (no shared intro, outro or look; see AUTHENTICITY.md), and 3D is core in all four.

| Ep | Folder | Title (click line) | One persistent world | Payoff (verify.py) | Act 2 | 3D |
|---|---|---|---|---|---|---|
| 2 | `magenta` | Magenta isn't in the rainbow | A dark room, a prism, one beam of white light | The rainbow runs red → violet and stops; magenta appears only when the long- and short-wave cones fire without the middle one, so the brain *invents* it to close the colour circle | Why the colour wheel is a wheel at all: the cone-response curves, and other "impossible" mixes (hedge any claim about other animals' colour vision) | core: the prism splitting light, the rainbow bending into a ring, magenta filling the gap; the cone curves in 2D |
| 3 | `afterimage_colour` | Stare for 20 seconds and this photo turns colour | One black-and-white photo of an everyday scene (our own render or public domain) | Staring tires each cone type where its colour was strong (adaptation); on the grey photo the tired channels under-report, and opponent channels (red–green, blue–yellow) swing to the opposite colour | Why it fades in seconds and drifts with your eyes (it's on the retina, not the screen); the same mechanism in everyday life (a white wall after a bright screen). Viewer test in the video: on screen, with a clear countdown | core: inside the eye, a 3D carpet of cone cells glowing and dimming as they tire; the opponent channels in 2D. Safety: no flashing or strobing |
| 4 | `blind_spot` | There's a hole in your vision right now | One card with a cross and a dot, held at arm's length (the viewer's own test) | The optic disc, where the nerve leaves the eye, has no photoreceptors: a hole about 15° from centre and about 5° wide in each eye; the two eyes cover each other's holes, and the brain fills in the pattern around it | Filling-in: a line across the hole looks unbroken; the inverted retina (wiring in front of the sensors), and why an octopus's eye has no blind spot (hedge, and source it) | core: a camera flies into a 3D eyeball to the optic disc, where the cone carpet stops; the geometry of the test in 2D |
| 5 | `jpeg_missing` | Your photos are 90% missing | One photo, cut back into episode 1's blocks | JPEG splits a photo into 8×8 blocks, rewrites each as a mix of 64 simple wave patterns (the DCT), and throws away the fine waves your eye barely sees; typical photos shrink about 10:1 with little visible loss (hedge: it depends on the image and quality) | Why colour is squeezed harder than brightness (the eye resolves brightness detail better than colour detail, so chroma subsampling), and why over-compressed pictures show blocks and ringing | core: the photo as a 3D height landscape; the 64 wave patterns as 3D surfaces stacking up block by block until the photo reappears; the maths in 2D |

Sources to start from (check, cite, date): magenta and the cone-response curves (standard colour-science texts;
CIE colour matching); afterimages (cone adaptation and opponent-process theory: Hering; Hurvich and Jameson,
1957); the blind spot (Mariotte, 1660s; optic disc size from physiology texts); JPEG (ITU-T T.81 / ISO 10918-1,
1992; Wallace, "The JPEG still picture compression standard", 1991).


## Famous-claim checks (the planets_gap formula, added 2026-12-14, after its reel passed 17k views)
Each video tests a claim people have already heard, with real objects at true scale, and grows out of a reel built on
the planets_gap formula (REELS_PLANS.md "The famous-claim formula"; the reel plans are REELS_PLANS.md #26–29, and orange_stack's
reel is #30). Build the video first, then `/reel <folder>`. **Visual bar: `cards/VISUAL_CARD.md`** (look-dev stills
approved before animating, real data, HDRI light, physics-computed motion, true motion blur, supersampled hero shots).
3D across most of the runtime; Manim only for the explanations that read better flat.

| Folder | Title (click line) | Promise and bet (first 15 s) | Payoff by ~40% (verify.py) | Act 2 / Act 3 | 3D (max quality) | Try-it |
|---|---|---|---|---|---|---|
| `saturn_float` | Only one planet would float | Bet: "Drop every planet in water. Which floats?" | Archimedes: a body floats if it's less dense than water. Only Saturn (0.687 g/cm³) is; it floats with ~69% submerged (waterline 0.25 R above the centre). Sink order from a drag model: Uranus slowest | Act 2: what would really happen (a fluid planet: the core sinks, the gas mixes; the rings are mostly ice and would float). Act 3: why ice floats, the rare solid lighter than its own liquid, and why lakes freeze from the top so fish survive winter (hedge the list of other such substances: silicon, gallium, bismuth…) | core: the daylight ocean and the planet drops (reel world), underwater light shafts and caustics; Saturn floating; a steel ship hull displacing water; ice crystal lattice (the open hexagonal structure) in 3D | an egg sinks in fresh water and floats after stirring in lots of salt (or two unopened cans of the same soda, diet and regular: the diet one usually floats; no brand shown) |
| `jump_space` | You could jump off this asteroid | Bet: "Where could you jump into space?" | Escape speed: v = √(2GM/R). A 3 m/s standing jump (46 cm on Earth): Moon 2.8 m, Ceres 16 m, Deimos 2.4 km and back an hour later (escape 5.6 m/s), Bennu gone forever (escape ~0.20 m/s) | Act 2: Newton's cannon (his own thought experiment, our render): faster throws fall around the Earth; orbit vs escape; why direction doesn't matter for escape (energy) but does for orbits; Earth's 11.2 km/s. Act 3: your jump sets the biggest asteroid you could leave (about 5 km across for a 46 cm jump, rock density ~2–2.6 g/cm³) | core: the four worlds from real shape models and mosaics (LRO, Dawn, Viking/HiRISE, OSIRIS-REx), computed trajectories and vacuum dust arcs, Newton's cannon on a true-scale Earth | measure your own standing jump, get your take-off speed (v = √(2gh)), and your personal asteroid size (on-screen table) |
| `water_ball` | All of Earth's water fits in this ball | Bet: "All Earth's water in one ball: bigger than the Moon?" | USGS volumes: all water ≈ 1.386 billion km³ → a ball ~1,385 km across, less than half the Moon's 3,475 km. Why: the ocean averages 3.7 km deep on a 12,742 km planet, a film thinner than paper on a basketball (0.07 mm) | Act 2: the drained planet from ETOPO 2022: the 65,000 km mid-ocean ridge, the Challenger Deep (~10,935 m) vs Everest (8,849 m) as a *height* comparison only (Everest is far too wide at sea level to sink into the trench; say so), Mauna Kea base to peak. Act 3: the fresh-water ball (273 km) and the lakes-and-rivers bead (56 km) | core: the sea level falling shell by shell on a true-scale Earth (computed from ETOPO), the water gathering into its ball, the Moon beside it, low-sun flyovers of the real seafloor | wet a basketball: that thin shine is about as thick, at scale, as the whole ocean |
| `all_gold` | Your gold is older than the Sun | Bet: "All the gold ever mined: will it fill this stadium?" | The cube: ~216,000 t ÷ 19.32 t/m³ ≈ 11,200 m³ → 22.4 m on a side. Then the promise: gold can't be made in stars like the Sun; it needs a flood of neutrons (the r-process), most likely in neutron-star collisions, which happened before the Sun formed | Act 2: the 2017 collision seen in gravitational waves and light (GW170817 and its kilonova: heavy elements seen, gold inferred; hedge: some gold may come from rare supernovae). Act 3: why it's rare at the surface (most sank to the core; hedge the late-meteorite delivery) and why it's yellow (relativity shifts its electrons so it absorbs blue light) | core: the stadium and the growing cube (USGS production data), real gold material; two neutron stars spiralling and merging; a dive to Earth's core; electron orbitals for the colour | put gold and silver jewellery side by side: the yellow is relativity at work (then the on-screen why) |

Sources to start from (check, cite, date): NASA Planetary Fact Sheet (densities, diameters, Moon/Mars/Deimos);
NASA Saturn facts ("float in a bathtub"); Archimedes, *On Floating Bodies*; ice density 0.917 g/cm³. Ceres (Dawn: GM,
radius); Bennu (Lauretta et al. 2019; Scheeres et al. 2019); Newton, *A Treatise of the System of the World* (1728,
the cannon). USGS Water Science School "How much water is there on Earth?" (Shiklomanov's data); NOAA ETOPO 2022;
mean ocean depth (Charette and Smith, 2010). World Gold Council above-ground stocks; USGS historical gold statistics;
GW170817 (Abbott et al. 2017) and kilonova papers (e.g. Kasen et al. 2017); Pyykkö on relativistic effects in gold.

## Pool, checked 2026-12-17 (after the Build queue's top 20 in SERIES.md; facts checked, give each a table row before its build)
| slug | Hook (first sentence) | Second layer (by 2:30) | Ending | Facts / hedges |
|---|---|---|---|---|
| `shuffle_random` | Spotify made shuffle less random, because random felt broken | Clustering illusion: hot streaks, "cancer clusters" | Two playlists; the one that feels random isn't | Spotify engineering blog (2014). Only after wait_paradox, since the series already has 6+ probability videos |
| `spf_math` | SPF 50 isn't twice as strong as SPF 25 | People apply about 1/4–1/2 of the tested 2 mg/cm² | A bar 93 → 97 → 98%; apply enough beats buy higher | UVB blocked ≈ 1 − 1/SPF. Cite Skin Cancer Foundation; no health advice of our own |
| `wing_lift` | The wing explanation from school is wrong | Bernoulli and Newton are both right; upside-down flight | A flat board lifts; an inverted plane flies | NASA Glenn "equal transit time" fallacy page |
| `mirror_flip` | Mirrors don't flip left and right | Why your selfie looks wrong to you | Front and back flip, left and right don't | Widely covered: win on 3D |
| `moon_illusion` | The Moon isn't bigger on the horizon; it's slightly smaller | Photo proof, then the brain puzzle (no settled answer; say so) | Two photos overlaid | About 1.5% smaller (one Earth radius farther) |
| `rainbow_circle` | Every rainbow is a full circle | 42°; your rainbow isn't the one beside you | The full ring seen from a plane | Secondary bow at ~51° with colours reversed; Alexander's dark band |
| `toast_drop` | Toast really does land butter-side down | Table height is set by human height | A taller table lands it butter-side up | R. Matthews, Eur. J. Phys. 1995; Ig Nobel 1996 |
| `wobbly_table` | Any wobbly table can be fixed by turning it | Intermediate value theorem | A quarter turn and it stops | Baritompa, Löwen, Polster, Ross (2005): continuous floor, not too steep |
| `piano_tuning` | Every piano is out of tune on purpose | 2^(1/12); the comma that can't close | Pure vs piano chord: hear the beats | Equal-tempered fifth 700 cents vs pure 701.955 |
| `light_speed_view` | Star Wars hyperspace is wrong | Terrell rotation, first shown in a lab in 2025 (TU Wien, Communications Physics) | The cube looks rotated, not squashed | Reuses the black hole engine; build after black_hole |

## After point_nine (decided 2026-12-23, rescored 2026-12-24 against the 8/10 bar)
point_nine is pulling views. Read: a claim everyone thinks is false, in school notation, that starts a comment fight.
Scores: Click, Visual, Script (×3), Proof, Demand (×2), Distinct (×1). Payoffs are checked by verify.py at build time.

| # | Folder | Title (click line) | C V S P D Dist | /70 | /10 | Notes |
|---|---|---|---|---|---|---|
| 1 | `minus_twelfth` | Does 1 + 2 + 3 + … = −1/12? | 5 4 5 4 5 4 | 64 | 9.1 | **built** 2026-12-24 (6:27, 4K; upload pending, UPLOAD.md; no reel: fails the standalone reel gate). Act 2 is the folded rearrange_sum. Myth-buster: as a sum false, as a fingerprint true |
| 2 | `colliding_blocks` | Two blocks collide, and count the digits of π | 5 5 4 4 5 4 | 64 | 9.1 | Mass ratios 1, 100, 10⁴, 10⁶ give 3, 31, 314, 3141. Strongest proven demand (3Blue1Brown ~6.7M); our own story and look |
| 3 | `no_wind` | You can't comb a hairy ball flat (so somewhere there's no wind) | 5 5 4 3 3 3 | 57 | 8.1 | Hook: a fuzzy ball / coconut you can't comb flat. A head is not a whole sphere, so the crown whorl is only a look-alike: never call it proof. Second layer: the globe's wind always has a calm spot (horizontal wind, smooth model: hedge). Proof is a combing demonstration, not a full proof: say so |
| 4 | `paint_horn` | A horn you can fill with paint but never paint | 5 4 5 4 4 4 | 62 | 8.9 | y = 1/x from x = 1, spun: volume π, surface infinite. Slices: volume pieces shrink like ½ + ¼ + … (stops), rim pieces like 1 + ½ + ⅓ + … (never stops). **block_stack folded in** as the second layer: the same never-ending sum lets a stack of books hang as far past the table as you like. Honest catch: real paint has thickness |
| 5 | `ball_drop` | Drop a tennis ball on a basketball: it flies 9× higher | 4 5 4 5 4 3 | 60 | 8.6 | Ideal 9×, ~7× with real masses, three balls 49×. Keep 2+ videos after colliding_blocks (both elastic collisions). Chat A must find an honest 4:00 second layer, or it becomes a reel |

**Cut (below 8.0), 2026-12-24:**
- `rearrange_sum` (~7.5): folded into minus_twelfth by its chat (no gut belief to defend, weak comment fight).
- `block_stack` (8.0 at best, Demand 3, Distinct 3): folded into paint_horn, which shares its sum.
- `divide_zero` (54, 7.7): Visual 3 (a 1/x graph), crowded topic.
- `one_equals_two` (49, 7.0): Visual 2, a short puzzle not a 4:00 video, and minus_twelfth already proves 0 = 1 with fake moves.
- `pi_birthday` (48, 6.9): the payoff is "unproven", an anticlimax; Script 3, Proof 3.
- `rope_earth` (Script 3 as a long video: can't fill 4:00): reel candidate only (picture: a cat walking under a rope lifted around the whole Earth); must pass the REEL_CARD mute test.

## Pure maths five (2026-12-24): merged ideas, all scored ≥ 8.0
The user liked divide_zero and pi_birthday; each is merged with a related idea until it clears the bar.
Every number is a starting point for verify.py; hedge records and dates at build.

| Folder | Title (click line) | What's merged | C V S P D Dist | /70 | /10 | Notes |
|---|---|---|---|---|---|---|
| `divide_zero` | What is 1 ÷ 0? | divide_zero + the point at infinity | 5 5 4 5 5 4 | 66 | 9.4 | Viewer commits to ∞, 0 or "error". 1/x races to +∞ from one side and −∞ from the other, so ordinary arithmetic has no answer. Second layer: bend the number line into a circle and +∞ and −∞ meet at one point, where 1 ÷ 0 = ∞ is allowed (projective line; the sphere version for the plane). Give it a different story shape from minus_twelfth's "both half right" |
| `pi_hidden` | Is your phone number hidden in π? | pi_birthday + the "infinite and never repeating" myth + the digit record | 5 4 5 4 5 4 | 64 | 9.1 | Search real digits for a birthday on screen. Myth: "π never ends and never repeats, so it contains everything". False reasoning: 0.1010010001… never repeats and has no 2 at all. The truth: π looks "normal" in every digit checked (record ~300 trillion, 2025: verify) but nobody has proved it. Must say "unproven" on screen |
| `fake_proofs` | π = 4. Find the mistake. | one_equals_two + the π = 4 staircase + a famous wrong proof | 5 5 4 5 4 4 | 64 | 9.1 | Fold a square's corners in forever: it hugs the circle, its perimeter stays 4. Then 1 = 2 (divide by zero: callback to divide_zero). Second layer: a real wrong proof stood for 11 years (Kempe's four-colour proof, 1879; Heawood found the flaw, 1890: verify). Not next to minus_twelfth (both use fake moves) |
| `prime_lock` | Your bank card is protected by prime numbers | primes + why there are infinitely many | 4 4 5 4 4 4 | 60 | 8.6 | Multiplying two primes takes a blink; undoing it takes a computer longer than the universe has existed (hedge key sizes). Second layer: Euclid's proof that primes never run out, simple enough for a 12-year-old. Different angle from cicada_primes (security, not nature); no prime spirals (sunflower) |
| `huge_number` | A number so big your head would become a black hole | googol → googolplex → Graham's number | 5 4 4 4 5 3 | 61 | 8.7 | A scale journey up the arrow ladder (3↑3, 3↑↑3, …), each step dwarfing the last. The black-hole line is a famous physics bound: hedge it. Distinct 3: card_shuffle already did one big number, so the look must be different |

**Build order:** see SERIES.md "Next up (2026-12-25)", which merges these with the tv_4k-level maths below.
fake_proofs comes after divide_zero so its 1 = 2 can call back to it.

Reels: only four of these topics pass the reel mute test; their standalone plans are REELS_PLANS.md 57–60 (ball_drop, pi_four, rope_cat, comb_ball).

## tv_4k-level maths (2026-12-25)
The user's favourite: tv_4k (visual, explanation, narration). Its pattern: a claim about something the viewer owns or uses
("your couch"), a mystery with clues and a false "case closed… not quite", one invented device that makes the hidden maths
visible (the eye's net), one photoreal everyday room, a try-it-yourself moment (tape measure, thumb), and a practical Act 2
(what does help). Each idea below has all six. Facts to verify at build.

| Folder | Title (click line) | Device + room | "Not quite" turn | Try it | C V S P D Dist | /70 | /10 | Watch |
|---|---|---|---|---|---|---|---|---|
| `shuffle_random` | Your shuffle isn't random. On purpose. | Rain falling on a tiled floor: true random clumps. A phone, earbuds, a playlist | "So shuffle is fair, case closed." Not quite: Apple (2005, "less random to feel more random") and Spotify (2014 engineering blog) changed theirs | Write 20 "random" coin flips, then flip 20 real ones: the fake has no long streaks | 5 4 5 4 5 5 | 65 | 9.3 | Already in the pool (2026-12-17); verify both quotes and dates; don't name a song catalogue on screen |
| `lottery_pick` | Your lottery numbers don't change your odds. They change your prize. | 292 million tickets filling a stadium, one gold (Powerball 1 in 292,201,338). A kitchen table, a ticket | "Every pick is equal, case closed." Not quite: birthdays crowd 1–31, so popular picks split the jackpot (2005: 110 second-prize winners from fortune-cookie numbers) | Your own favourite numbers: are they all ≤ 31? | 5 4 5 5 4 5 | 65 | 9.3 | Never encourage playing (show the expected loss); no real lottery logos; verify the 2005 case |
| `spf_math` | SPF 50 isn't twice as strong as SPF 25 | UV rays as a crowd hitting a skin wall: 1 in 25 vs 1 in 50 gets through (96% vs 98%). A beach bag | "So buy SPF 50, case closed." Not quite: people apply ¼–½ of the tested 2 mg/cm², which cuts the real protection far more | The two-finger rule on your own arm | 5 4 4 4 4 5 | 60 | 8.6 | Already in the pool; SPF is UVB only (say so); hedge the dose effect; no medical advice beyond "apply enough" |
| `password_crack` | Your password would fall in under an hour | A combination lock gaining dials: each character multiplies the rooms ×95. A desk, a laptop | "Add a symbol, case closed." Not quite: length beats symbols; four random words beat P@ssw0rd! | Count your password's characters (never type it anywhere) | 5 4 4 4 4 4 | 59 | 8.4 | Hedge crack speeds (they depend on the hash and hardware); don't copy xkcd's framing or words; keep apart from prime_lock (both security) |

Borderline, not picked: `card_check` (your card number's last digit is a checksum, Luhn) 56 = 8.0, Demand 3 and close to qr_damage.
Already queued and in this style: compound_72, wait_paradox, percent_trap (SERIES.md build queue).
