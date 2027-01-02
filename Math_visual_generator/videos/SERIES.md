# Math & physics series: 10 videos (v3 list: click-through AND top-tier visuals only)

Each video has its own `script.json`, `scene.py` and `verify.py`, and shares the engine in `../core/`. Each one
must look, sound and move differently from the others (see the identity table in `cards/BUILD_CARD.md`).

Selection test, all four required:
1. The title is a question anyone understands in 2 seconds, and it sounds impossible or wrong.
2. It has a concrete number or image, and the answer can be proved on screen.
3. **Its visuals play to Manim's strengths:** motion, scale, geometry, patterns. No topic that needs realism,
   photos or cinematic 3D to look good.
4. **Its key frame would work as a thumbnail on its own.**

## Build queue (re-ranked 2026-12-17: educate first; screen_yellow sequels and the phone series lead)
Chat A takes the first entry here that isn't `built`, isn't marked `laptop 2` and has no HANDOFF.md in progress. The goal is a real audience
learning something useful: topics people meet daily, a claim title, a second layer by 2:30 (SCRIPT_CARD "Opening
gate"), and series that binge. Ranked against the built videos: the series already has 6 probability videos
(monty_hall, birthday, bayes_test, card_shuffle, benford, infinite_jar), so only one more (wait_paradox). Similar
topics (money, sound) are kept apart.

**Standard every queued video must meet (SCRIPT_CARD "Opening gate" + Ending; checked at chat A's script gate):** the
first sentence is the claim (no greeting/logo/"in this video"); the contradiction is felt by 0:15; the proof is
underway by 0:30; the promise is shown by 0:40; a second layer by 2:30; a turn every 30–40 s; **≥ 4:00**; the ending
names an already-published video + an end screen (one video, subscribe). A reel only when the topic passes the reel gate on its own,
planned as a standalone idea (REEL_CARD rule 3, 2026-12-22); otherwise the video gets no reel. If an idea can't fill 4:00 honestly, chat A converts it to a reel in
`reels/<name>/`, adds it to `reels/REEL_STATUS.md`, and moves on to the next entry.

Done: ~~`tv_4k`~~ built (Your phone is lying to you, ep 1) · ~~`minus_twelfth`~~ built 2026-12-24 (Infinite sums ep 2, after point_nine; pure-maths list in IDEAS_NEXT15.md) · ~~`afterimage_colour`~~ reel only (colour-resolution layer moves to `jpeg_missing`).
**Re-gate under Long-form v3 (2027-01-02):** every topic below passes chat A0 (coverage map of 8–15 searched questions + packaging at CTR level) before its script; flagship (10–20 min) or focused (6–9 min) is decided there. A topic that can't fill the map is folded, made a reel, or dropped.

**Next up (2026-12-25): build these first, in this order** (all scored ≥ 8/10, rows in IDEAS_NEXT15.md "After point_nine",
"Pure maths five" and "tv_4k-level maths"). Everyday tv_4k-style claims alternate with pure-maths wonders; probability topics
are kept apart; each chat A copies the row's Watch notes into script_review.md.
1. `lottery_pick` (tv_4k style, 9.3) · 2. `colliding_blocks` (9.1) · 3. `spf_math` (tv_4k style, 8.6) · 4. `divide_zero` (9.4) ·
5. `shuffle_random` (tv_4k style, 9.3) · 6. `no_wind` (8.1) · 7. `password_crack` (tv_4k style, 8.4) · 8. `pi_hidden` (9.1) ·
9. `paint_horn` (8.9, block_stack folded in) · 10. `ball_drop` (8.6) · 11. `fake_proofs` (9.1, after divide_zero and the `pi_four` reel) ·
12. `prime_lock` (8.6, far from password_crack) · 13. `huge_number` (8.7, a look unlike card_shuffle).
Then the Top 20 below (laptop-2 rows stay on laptop 2).

**Top 20, re-ranked 2026-12-20 against Studio Research (Shorts outliers): pizza_size is trending now; moving_sofa added.**
1. `pizza_size` (a "Pizza math" Short got 19k views in 1 day, 2026-12-19) (main laptop, in progress 2026-12-21)
2. `blind_spot` (How pictures really work, ep 4) **(laptop 2, see /LAPTOP2.md)**
3. `qr_damage` (Your phone is lying to you, ep 2) **(laptop 2, see /LAPTOP2.md)**
4. `crash_floors` (stopping distance merged in) **(laptop 2, see /LAPTOP2.md)**
5. ~~`moving_sofa`~~ **built** 2026-12-20, upload pending; reel #2 in REEL_STATUS (new: the biggest sofa that turns a corner; 11M + 2.7M Short outliers; Gerver's sofa ≈ 2.2195, Baek's 2024 proof. Chat A fact-checks first; its reel is reel #2)
6. `jpeg_missing` (How pictures really work, ep 5) **(laptop 2, see /LAPTOP2.md)**
7. `missing_bass` (Your phone is lying to you, ep 3) **(laptop 2, see /LAPTOP2.md)**
8. `compound_72`
9. `braess` (Why traffic is weird, ep 1)
10. `phantom_jam` (Why traffic is weird, ep 2)
11. `gps_relativity`
12. `phone_ir` (Your phone is lying to you, ep 4)
13. `wait_paradox`
14. `coriolis_drain`
15. `polarized_screen` (Your phone is lying to you, ep 5)
16. `percent_trap`
17. `battery_lie`
18. `wifi_room`
19. `noise_cancel`
20. `microwave_spots`
Re-rank the long videos again once the Research tab has been checked with the filter on long videos (CHANNEL.md "Monthly trend check").
- Separate flagship track: `black_hole` (videos/black_hole/; starts after the user approves the proof shot).
- Later, in this order unless re-ranked: `turing_spots`, `shuffle_random`, `spf_math`, `wing_lift`,
  `mirror_flip`, `moon_illusion`, `rainbow_circle`, `toast_drop`, `wobbly_table`, `piano_tuning`, `light_speed_view`
  (the ideas without a table row are in IDEAS_NEXT15.md "Pool, checked 2026-12-17").
- Timed: `eclipse_2027` (the total solar eclipse of 2 Aug 2027, about 6 min at Luxor): publish mid-July 2027.
- "Your phone is lying to you" (added 2026-12-17, the screen_yellow formula): a claim about the device in the
  viewer's hand, plus a test they run right now on their own screen/ears/camera. The test is on screen by 0:40.
- Short/reel only (visual, already well covered as long videos): `falling_slinky`, `brachistochrone`.
- Famous-claim checks (#38–41) stay as planned with their reels.
- Parked, last: `coastline`, `orange_stack` (abstract, low search, widely covered).

| # | Folder | Title (click line) | The visual that sells it | Payoff | Status |
|---|---|---|---|---|---|
| 1 | `paper_fold` | Fold paper 42 times and it reaches the Moon | A paper tower zooming from a desk past Everest, the ISS and up to the Moon | 0.1 mm × 2⁴² ≈ 440,000 km | built (v2 pipeline) |
| 2 | `card_shuffle` | Every shuffle you've made has never happened before | Riffles on green felt, the 68-digit number slamming in | No shuffle in history has repeated | built (v2 pipeline) |
| 3 | `planets_gap` | Every planet fits between the Earth and the Moon | True-scale planets sliding one by one into the Earth–Moon gap, ending with a hairline to spare | Their diameters add up to ~379,000 km. Caveat (verify.py): they only fit surface to surface when the Moon is near its farthest point (~397,000 km), not at the 376,000 km average | built (v2 pipeline) |
| 4 | `infinite_hotel` | A full hotel with room for infinitely many guests | An endless corridor of glowing doors; guests shifting in waves; an infinite bus unloading | Cantor's diagonal: some infinities are bigger and can't fit | built (v2 pipeline) |
| 5 | `sunflower` | Why sunflowers use 137.5° | Seeds placed one by one at different angles: spokes and gaps, until 137.5° snaps into a perfect spiral | The golden angle is the "most irrational" turn, so seeds never line up | built (v2 pipeline) |
| 6 | `monty_hall` | The game show question that fooled mathematicians | Three doors become 100 doors, then 1,000 simulated games pour into a live win-rate chart | Switching wins 2/3 | built |
| 7 | `chaos_pendulum` | Two pendulums, a billionth of a degree apart | Two double pendulums with glowing trails, together for seconds then wildly apart; then 1,000 of them blooming into colour | Chaos: tiny differences grow exponentially; why weather can't be forecast past ~2 weeks | built |
| 8 | `birthday` | 23 people, a 50% chance two share a birthday | 23 people in a ring, 253 connecting threads lighting up, a live probability curve | 70 people → 99.9% | built |
| 9 | `fourier_draw` | Spinning circles can draw anything | A chain of rotating circles, tip to tip, tracing a detailed original drawing | Every closed shape is a sum of circles (Fourier series) | built |
| 10 | `fourth_dimension` | What a 4D cube looks like | Point → line → square → cube, then a glowing tesseract rotating through the 4th axis, turning inside out | A shadow of 4D, built step by step | built |
| 11 | `wagon_wheel` | Why car wheels spin backwards on camera | A spoked wheel filmed frame by frame: snapshots that make it freeze, crawl back, or race | Camera sampling: a spoke moving almost one gap per frame looks like it moved back | built |
| 12 | `bayes_test` | A 99% accurate test says you're sick. You probably aren't. | A town of 1,000 dots lighting up as sick, positive, false alarm | 1 in 1,000 sick → only about 9% of positives are sick | built |
| 13 | `coin_rotation` | The SAT question with no right answer | One coin rolling around another, its face visibly turning | Equal coins: 2 turns, not 1; the 1982 SAT answer was wrong (4, not 3) | built |
| 14 | `infinite_jar` | Add 10 balls, take 1 out, forever. The jar ends up empty. | A glass jar filling with numbered balls while a clock races toward midnight | Ball n leaves at step n, so by midnight every ball is gone, though the count only grows | built |
| 15 | `gravity_tunnel` | Jump into a tunnel through the Earth. You'd come out in 42 minutes. | A cut-away Earth, a tunnel straight through, a traveller falling and rising | 42 min one way through any straight tunnel; 7.9 km/s at the centre | built |
| 16 | `benford` | Why do 30% of real numbers start with a 1? | A wall of real-life numbers sorting themselves by first digit | Benford's law: 30.1% start with 1, only 4.6% with 9; used to catch made-up numbers | built |
| 17 | `point_nine` | 0.999… is exactly 1 | A number line zoomed in forever, hunting for a gap that never appears | No number fits between 0.999… and 1, so they are the same number | built |
| 18 | `square_drill` | A drill that makes square holes | Odd shapes rolling smoothly between two boards, then a bit turning inside a square guide | A Reuleaux triangle has constant width, so it turns inside a square, touching all four sides; Watts' drill cuts about 98.8% of the square (slightly rounded corners) | built |
| 19 | `cicada_primes` | Why some insects count in prime numbers | A forest floor across the years: broods and predators on their cycles | 13- and 17-year cycles rarely meet predators: a 17-year brood meets a 6-year predator every 102 years, a 12-year brood every 12 | built |
| 20 | `lagrange_points` | Five places in space where a spacecraft parks for free | The Sun and Earth in a turning frame: gravity plus spin as a glowing landscape with five flat spots | L1–L3 are saddles (unstable: JWST at L2, about 1.5 million km out, needs small burns); L4 and L5 sit 60° ahead of and behind Earth | built |
| 21 | `line_universe` | A 1 cm line has as many points as the whole universe | One centimetre of ruler, mapped onto a line, a square, all of space | Pair the points by interleaving digits (Cantor, 1877) | built |
| 22 | `antipodes` | Two opposite places on Earth have the same temperature right now | The globe, its temperature field, two opposite pointers turning | The opposite-point difference flips sign along any great circle, so it must hit zero | built |
| 23 | `einstein_tile` | The shape mathematicians hunted for 60 years | One floor, tiled piece by piece, that never repeats | 2022: David Smith, a retired print technician, found the "hat": one tile that covers the plane but never repeats (paper with Myers, Kaplan, Goodman-Strauss, 2023) | built |
| 24 | `sunlight_age` | The sunlight on your skin is thousands of years old | The Sun cut open, one photon zigzagging out from the core, then 8 minutes to Earth | A random walk of N steps only gets about √N steps away, so escaping takes thousands of years or more | built |
| 25 | `braess` | Adding a road made traffic worse | A town map with thousands of car dots choosing routes | 4,000 drivers: 65 min each; add a free shortcut and everyone takes 80 (Braess, 1968) | idea |
| 26 | `why_three` | Why does space have exactly 3 dimensions? | The universe with a dimension dial reading D = 3 | Orbits are stable only in D ≤ 3 (Ehrenfest, 1917); sharp, echo-free sound needs odd D ≥ 3 (Huygens' principle, Hadamard); only D = 3 does both; Tegmark 1997 leaves 3+1 | built |
| 27 | `turing_spots` | How the leopard gets its spots | A blank skin where two chemicals react and spread, live | Reaction–diffusion: a short-range activator and a long-range inhibitor make spots and stripes by themselves (Turing, 1952) | idea |
| 28 | `falling_slinky` | Drop a slinky, and its bottom floats in mid-air | A stretched slinky hanging from a hand, released, slowed down | The bottom feels nothing until the collapse wave arrives (about 0.3 s for a toy slinky: hedge) | idea (Short/reel only) |
| 29 | `brachistochrone` | The fastest slide isn't a straight line | A wooden ramp workshop: straight ramp, steep dive, curve | The cycloid wins: in our race (drop 2, width π) the straight ramp is 18.5% slower; Johann Bernoulli's 1696 challenge | idea (Short/reel only) |
| 30 | `foucault` | The pendulum that proves the Earth spins | A pendulum on a turning globe, its swing drifting against the floor | The swing turns once every 23.9 h ÷ sin(latitude): once a day at the pole, about 32 h in Paris, never at the equator (Foucault, Panthéon, 1851) | built |
| 31 | `coastline` | How long is Britain's coastline? Infinite. | Rulers shrinking along a coast; a Koch snowflake growing spikes | Shorter ruler, longer coast; the Koch snowflake has infinite perimeter but only 1.6× its triangle's area | parked (low priority, 2026-12-15) |
| 32 | `orange_stack` | A grocer's orange pyramid took 400 years to prove | A market stall, oranges stacked layer by layer | Kepler (1611): nothing beats the pyramid's 74.05% (π/√18); Hales proved it by computer (1998), formally checked in 2014 | parked (low priority, 2026-12-15) |
| 33 | `screen_yellow` | Your screen has never shown you yellow | A glass slab sliced by a beam of light, each block the average colour of a hidden face; then a dive into a phone screen's red, green and blue lights | A face is recognisable from a few hundred averaged blocks; a screen makes every colour from three lights your eye can't separate (256³ = 16,777,216) | built |
| 34 | `magenta` | Magenta isn't in the rainbow | A prism in a dark room fans out the rainbow; the rainbow bends into a ring and the gap where red meets violet glows magenta | No single wavelength looks magenta: it is what the brain reports when the long- and short-wave cones fire and the middle one doesn't | built (How pictures really work, ep 2) |
| 35 | `afterimage_colour` | Stare for 20 seconds and this photo turns colour | A strange negative image; the viewer stares, then a black-and-white photo looks full colour | Tired cones (adaptation) plus opponent colour channels paint the missing colour; it fades in seconds | reel only (2026-12-17; script + verify.py in folder) |
| 36 | `blind_spot` | There's a hole in your vision right now | Close one eye, look at the cross: the dot vanishes; a dive into a 3D eye to where the optic nerve leaves | The optic disc has no photoreceptors (about 15° from centre, about 5° wide); the brain fills the hole in | planned (How pictures really work, ep 4) |
| 37 | `jpeg_missing` | Your photos are 90% missing | A photo becomes a 3D landscape; simple wave patterns stack up block by block until the photo reappears | JPEG keeps 8×8 blocks of simple waves and drops the fine detail your averaging eye won't miss (often ~10:1 with little visible loss: hedge) | planned (How pictures really work, ep 5) |
| 38 | `saturn_float` | Only one planet would float | Every planet dropped into a sunlit ocean, one per beat; only Saturn bobs back up | Floats if less dense than water: only Saturn (0.687 g/cm³), ~69% submerged; then why ice floats | planned (famous-claim check; reel REELS #26) |
| 39 | `jump_space` | You could jump off this asteroid | The same standing jump on the Moon, Ceres, Deimos and Bennu | Escape speed √(2GM/R): Deimos 2.4 km and back in an hour, Bennu gone forever (~0.2 m/s) | planned (famous-claim check; reel REELS #27) |
| 40 | `water_ball` | All of Earth's water fits in this ball | The sea level falls on a true-scale Earth; the water gathers into a ball beside the Moon | ~1,385 km across, under half the Moon's width: the ocean is a film 3.7 km thick on a 12,742 km planet | planned (famous-claim check; reel REELS #28) |
| 41 | `all_gold` | Your gold is older than the Sun | All the gold ever mined grows into a 22 m cube in a stadium; two neutron stars collide | ~216,000 t → a 22.4 m cube; gold needs the r-process, most likely neutron-star mergers before the Sun formed | planned (famous-claim check; reel REELS #29) |
| 42 | `phantom_jam` | Traffic jams that start from nothing | 22 cars evenly spaced on a circular track; one brakes a little and a stop-and-go wave forms and runs backwards | Sugiyama et al. (2008): 22 cars on a ~230 m circle jammed with no bottleneck; small over-reactions to braking grow into a wave travelling against the traffic. Second layer: one car keeping a steady gap damps it (Stern et al. 2018, one automated car in a ring) | idea (Why traffic is weird, ep 2) |
| 43 | `crash_floors` | A 50 km/h crash is a fall from 3 floors | The same car driving at 50 km/h and dropped from a third-floor window, hitting at the same speed | h = v²/2g: 50 km/h = 13.9 m/s, so 9.8 m, about 3 floors; 100 km/h is 4× the height (~39 m). Second layer: crumple zones and airbags stop you over a longer distance, so the force drops. Stopping distance (merged 2026-12-17): braking distance also grows with v², so twice the speed needs 4× the braking road, plus reaction distance (~1.5 s of travel). Use official stopping-distance charts (UK Highway Code / NHTSA) and hedge pedestrian survival figures by source. End: two cars brake side by side, one stops at the crossing, the other doesn't | idea |
| 44 | `gps_relativity` | Without Einstein, your GPS would drift 10 km a day | A phone's blue dot sliding off the map; satellite clocks ticking 20,000 km up | Satellite clocks run ~45 µs/day fast (weaker gravity) and ~7 µs/day slow (speed): net ~38 µs/day, × the speed of light ≈ 11 km/day of range error if uncorrected (hedge how it shows in position). Second layer: the clocks are set slow on purpose before launch | idea |
| 45 | `compound_72` | Save from 25, not 35, and you end with twice as much | Two jars of coins growing year by year, one started 10 years later | Rule of 72: at 7% a year money doubles about every 10 years; the same monthly saving from 25 to 65 vs 35 to 65 ends ~2.1× bigger (pure maths, illustrative rate, not financial advice). Second layer: the same rule against you, 24% card debt doubles in 3 years | idea |
| 46 | `noise_cancel` | Your headphones fight sound with sound | A sound wave meeting its upside-down twin and flattening to silence | A wave plus its inverse adds to zero; it works best on steady low sounds like engine hum, because sudden high sounds change too fast to predict (hedge the frequency limit). Second layer: why voices still get through | idea |
| 47 | `microwave_spots` | Why your microwave leaves cold spots | A chocolate bar melting in spots about 6 cm apart; standing waves filling the box | 2.45 GHz gives a 12.2 cm wavelength; hot spots of the standing wave sit about half a wavelength apart, and the turntable carries food through them. Second layer: spot spacing × 2 × frequency ≈ the speed of light, measured with chocolate | idea |
| 48 | `battery_lie` | Why your phone dies at 15% | A battery gauge beside the battery's real voltage curve, in the cold | The % is an estimate from voltage; a lithium-ion curve is flat in the middle and steep at the ends, and cold or an aged battery sags under load, so the phone shuts down early (source every claim in verify.py). Second layer: what really helps it last | idea |
| 49 | `wifi_room` | Why WiFi dies in one room | Waves spreading from a router through walls, a dead zone behind the fridge | Signal weakens with distance and each wall; 5 GHz carries more data but walls block it more than 2.4 GHz; metal and water reflect or absorb it (hedge the numbers). Second layer: where to put the router | idea |
| 50 | `tv_4k` | Your eyes can't see 4K from your couch (was: "…your 4K TV is a 1080p TV", fails the pedant test after Ashraf, Chapiro & Mantiuk 2025: eye limit ~94 ppd, not 60) | A living room in 3D, sight lines from the couch fanning out to the TV's pixels as they merge | 20/20 vision resolves about 1 arcminute. Pixel angle = pixel pitch ÷ distance, so for a given screen size there's a distance beyond which 4K and 1080p look the same (give the formula and a chart; it depends on size and distance, no blanket claim). Viewer test: measure your couch distance. Second layer: why phones went past "retina" and what really matters (HDR/contrast) | built |
| 51 | `qr_damage` | Rip a third of this QR code off. It still scans. | A QR code on screen, torn away chunk by chunk while the viewer's phone keeps scanning it | Reed–Solomon error correction: levels L/M/Q/H recover about 7/15/25/30% of damaged codewords. The finder squares must survive. Viewer test: scan the on-screen code as damage grows (the code links to the channel). Second layer: the same maths keeps CDs, DVDs and deep-space photos readable | idea |
| 52 | `missing_bass` | Your phone can't play bass. You hear it anyway. | A sound wave splitting into its harmonics; the lowest one deleted, the pitch you hear unchanged | Small phone speakers barely reproduce the low bass range (hedge the cut-off). The "missing fundamental": harmonics at 2f, 3f, 4f… repeat every 1/f, so the brain hears pitch f. Viewer test: two tones, one with no fundamental, same pitch. Second layer: phone calls (about 300–3400 Hz on classic lines) and how audio "bass enhancement" uses this | idea |
| 53 | `phone_ir` | Your phone camera sees light you can't | A TV remote's invisible beam revealed as a purple flash on a phone screen | Remotes use near-infrared (about 940 nm). Silicon sensors detect it; many rear cameras filter it, so say "try the front camera". Viewer test: remote → front camera. Second layer: the spectrum we can't see, and night-vision / Face ID dot projectors (hedge per device) | idea |
| 54 | `polarized_screen` | Tilt your sunglasses and your screen goes black | A phone screen fading to black as polarized glasses rotate 90° | LCDs emit polarized light. Malus's law, I = I₀cos²θ, gives black at 90°. Many OLED phones also carry a polarizer (hedge). Viewer test: polarized sunglasses + screen, rotate. Second layer: why glare off water is polarized and why fishing sunglasses work | idea |
| 55 | `pizza_size` | One 18-inch pizza has more pizza than two 12-inch ones | Two 12″ pizzas sliding onto one 18″; the leftover area glows | Area = πr²: 18″ = 254 sq in vs 2 × 113 = 226 sq in (28 sq in more). Area grows with the square of the width. Second layer: your eye judges width, not area, so bigger sizes are usually better value per sq in; unit prices and shrinkflation (packaging that keeps the width and trims the depth). Verify current menu prices before quoting any | idea |
| 56 | `wait_paradox` | The other line really is faster, two times out of three | Three checkout lines; yours is fastest only 1 time in 3. Then a bus stop clock landing in the long gaps | With 3 lines, the chance yours is fastest is 1/3. Inspection paradox: you are more likely to arrive during a long gap, so your average wait is longer than half the average gap when buses bunch (E[wait] = E[G²]/2E[G]). Second layer: why one snake queue is fairer (same mean, smaller spread) | idea |
| 57 | `coriolis_drain` | Your sink doesn't swirl the other way in Australia | A sink draining both ways in one hemisphere; then a still tank and a hurricane from space | The Coriolis effect is real but tiny at sink scale; basin shape and leftover motion decide the swirl. Shapiro (MIT, 1962) saw a consistent anticlockwise swirl only after the water stood about 24 h in a large tank (the Southern Hemisphere repeat gave clockwise). Hurricanes are hundreds of km wide, so they turn reliably: anticlockwise in the north, clockwise in the south | idea |
| 58 | `percent_trap` | Lose 50%, and a 50% gain doesn't get you back | One investment bar halving, then growing 50%: still 25% down | Recovering a loss L needs a gain of L/(1−L): −50% needs +100%, −20% needs +25%. Volatility drag: +50% then −50% averages 0% but leaves 75%; the long-run growth rate is the geometric mean, not the average. Education only, not financial advice (say so) | idea |

Built so far (all v2 pipeline, 2026-12-08): `paper_fold` (uploaded), `card_shuffle` (final = `card_shuffle_v2.mp4`),
`planets_gap`, `infinite_hotel` (final = `infinite_hotel_v2_final.mp4`, the user's favourite), `time_dilation`.
`sunflower` (2026-12-08, af_heart, race/awe). `fourier_draw` (2026-12-08, af_heart, escalating_challenge/curious_friend, 4:24).
`monty_hall` (am_michael). `chaos_pendulum` (2026-12-08, af_heart, mystery/deadpan, 3:13). `birthday` (2026-12-08, am_michael, thought_experiment/deadpan, 4:13).
Voices so far: am_michael ×4, bf_emma ×1 (paper_fold, before the two-voice rule), so lead the next ones with af_heart.

## The next five: what each is built on (story shape, style, and the kit from infinite_hotel)
Order matters: the two probability videos are kept apart, and voices alternate. `identity.py assign` still picks
the look; if it assigns a story shape or style other than the one suggested here, use the suggested one, unless
it was the previous video's (and write one line in the brief).

| # | Video | Story shape / style | Voice | One persistent world | Characters (`Actor`) | Rule card (`hud`) after the action | Contrast inset | Guided walk | Callback ending |
|---|---|---|---|---|---|---|---|---|---|
| 5 | sunflower | `race` / `awe` | af_heart | One flower head, growing seed by seed | Seeds, one colour per contender angle | `turn 137.5° each seed` | A 90° flower beside it: 4 spokes, wasted space | Seed 1, 2, 3... each one landing in the biggest gap | Back to a real-looking sunflower, now with its two spiral families counted (often 34 and 55: verify.py) |
| 6 | monty_hall | `myth_buster` / `storyteller` | am_michael | A game-show stage with three doors | Host, contestant, the car, two goats | `switch → win 2 of 3` | 100 doors: the host opens 98 | The three possible starting picks, one by one | The same three doors; now you switch without blinking |
| 7 | chaos_pendulum | `mystery` / `deadpan` | af_heart | A clockmaker's bench with two pendulums | Two double pendulums (teal and orange) | `the gap multiplies, it doesn't add` | Simple single pendulums: they stay together | The gap measured at 1 s, 2 s, 4 s... on a ruler | The weather map: why the forecast fades after about two weeks |
| 8 | birthday | `guess_first` / `coach` | am_michael | A party room: 23 guests in a ring | Guests, each with a birthday tag | `pairs = 23 × 22 ÷ 2 = 253` | You alone vs. a room: your own match chance stays small | Threads lighting up one pair at a time, then all 253 | The ring again at 70 guests: 99.9% |
| 9 | fourier_draw | `escalating_challenge` / `curious_friend` | af_heart | One drawing board where circles spin | Circles as a team, biggest to smallest | `shape = circle + circle + circle...` | One circle alone: only a circle | Adding circles 1 → 5 → 50, with the drawing sharpening | The opening doodle redrawn perfectly by circles |

All five: `narrate.py --freeze` after the approved narration, `R(t)` for fixed times, `self.world()` only on
world text the camera may crop, and a clean QA CLIP list before the high-quality render.

**#11–13 approved 2026-12-08. #14–28 are the final 15 (2026-12-09):** after the first uploads, infinite_hotel did best, so three infinity sequels are spaced through the list (#14, #20, #28). The rest alternate between space, physics, nature, data and geometry, for an audience fascinated by science and math in general. The earlier list's dvd_corner, galton_board, friendship_paradox and block_stack are on the bench (rows kept in IDEAS_NEXT15.md); pigeonhole and missing_square were dropped. Scores, Act 2, the 3D decisions and the facts to pin in verify.py: `IDEAS_NEXT15.md`. Ready-to-paste prompts: `PROMPTS.md`.

Dropped from v2: good topics, but they need realism or 3D to look expert-made, and Manim would make them look flat.
- `earth_tunnel`: a cut-away Earth looks plain.
- `sky_blue`: skies and sunsets need realism.
- `point_nine`: mostly equations.
- `black_hole`: people compare it to Interstellar.

Bench (strong visuals, lower click pull): brachistochrone race, Gabriel's horn, the falling Moon, Galton board
→ bell curve, Mandelbrot zoom.

## Workflow

```
python core/identity.py assign videos/<name>              # the look: palette, fonts, camera, voice, music...
python core/music_grid.py "music/<track>.mp3"            # tempo, bar grid, loud/quiet map: pick the anchors
python core/narrate.py videos/<name> [--freeze]          # Kokoro voice, solved timeline, captions (--freeze once)
python core/render.py videos/<name> --quality l|h        # parallel Manim render, then QA report + contact sheets
python core/finish.py videos/<name>                      # music fit, voice polish, SFX, grade, captions
python core/identity.py check|register videos/<name>     # variety gate, then record it
```
Full playbook: `cards/BUILD_CARD.md`. Script standard and gate: `cards/SCRIPT_CARD.md`.
