# REELS_PLANS.md: reel plans not yet built, plus registers

Rules live in `cards/REEL_CARD.md`. Built reels (entry + build notes) moved to `videos/<name>/NOTES.md`; the index line says where. Original whole file: `videos/archive/REELS.md`.

## Plans and index (ranked, reviewed 2026-12-12)

- #1 chaos_pendulum: built, see `videos/chaos_pendulum/NOTES.md`
- #2 square_drill: built, see `videos/square_drill/NOTES.md`

### 3. sunflower: "Stop the dial at the perfect angle" · Manim · S · **viral 9**
- **Mechanic:** tune the dial. A turn-angle dial sweeps, and a 500-seed flower re-forms live at each angle: spokes, gaps, spirals. The viewer tries to stop where there are no gaps.
- **Frame 0 (thumbnail):** golden seeds on deep green in a striking wrong pattern (140°: curved arms with dark gaps), with a big brass dial and a red needle.
- **On-screen line:** "Stop it at zero gaps"
- **Clarity (what the viewer reads):** frame 0 needs a subject label, "Sunflower seeds, each turned by:", above a big live angle readout ("140.0°") that changes with the dial. Rule by 1.5 s: "Stop it at zero gaps". At the lock: "137.5° = a real sunflower" (a small inset photo of a real sunflower head, public domain or our own render, so it reads as *the* flower).
- **Comment bait:** "What angle did you stop at?"
- **Reveal (26–28 s):** the dial settles at 137.5°. The flower locks into a perfect sunflower.
- **Loop (seamless):** the needle never reverses. It sweeps forward the whole time (140° → 360° wraps to 0° → 90° → 120° → 135° → 137.5°), holds
  the lock for 2 s, then *slips* on through 138° and 139° to 140°, which is frame 0. The slip is the joke ("missed it again"), so the rewatch
  is a second attempt.
- **Beats:** one angle "snap" per beat (90°, 120°, 135°, 137°, …); near-misses shimmer on the off-beats; the lock lands on the drop.
- **Open question:** "Why 137.5° and not 137°?" ("most irrational", answered in the long video)
- **Why 9:** pure satisfying ASMR with a hidden game. We have the seed code.

- #4 planets_gap: built, see `videos/planets_gap/NOTES.md`
- #5 paper_fold: built, see `videos/paper_fold/NOTES.md`
- #6 monty_hall: built, see `videos/monty_hall/NOTES.md`

### 7. wagon_wheel: "Which way is it spinning?" · Manim · S · **viral 8**
- **Mechanic:** a perception poll. A spoked wheel truly spins *forward* faster and faster, but at our 60 fps it appears to stop, crawl back and race backwards.
- **Frame 0 (thumbnail):** a chrome spoked rim on black, sharp, lit from one side. The spokes are frozen mid-turn, so you can't tell which way it is moving.
- **On-screen line:** "…which way it's spinning?" (the second half of a sentence loop)
- **Clarity (what the viewer reads):** 'left or right' is unclear for a spinning wheel. Replace the sentence loop with "Still think you know…" → "…which way it's spinning?", and add a small ↻ / ↺ poll icon pair. No speed readout before the reveal (it would give the answer away). In the split screen, a small "true speed →" readout, and, labels "What the camera sees" / "What the wheel really does". Reveal caption: "Always forwards."
- **Comment bait:** "Which way did it spin at 0:12?"
- **Loop (seamless + sentence loop):** the true speed follows one smooth periodic curve (up, then down), so the wheel keeps turning forward
  through the seam with no jump. The red spoke and the tick strip fade out by 28.6 s. The last words "Still think you know…" run into "…which way it's spinning?".
- **Beats:** the apparent reversals land on downbeats (we choose the rpm so the alias speed changes on the beat).
- **Open question:** "So what is the camera actually doing?"
- **Honest:** the aliasing is real at 60 fps, and verify.py computes the apparent speed per frame. The risk is that platforms re-encode at 30 fps, which changes the alias. Fix (review): bake the aliasing in. Render the wheel through a virtual 30 fps camera (sample at 30 fps, hold each sample for 2 frames of the 60 fps file), so a 30 fps re-encode (Instagram) shows exactly the same motion. Check both rates.
- **Reveal (review fix):** a split screen. Left is what the camera shows (backwards); right is the same wheel in slow motion with a red spoke, clearly turning forward.
- **Why 8:** "I saw it go backwards" rewatch loops, and it's familiar from car adverts.


### 8. fourier_draw: "One line, no lifting" · Manim · M · **viral 8**
- **Mechanic:** a single unbroken line. A chain of spinning circles draws one continuous stroke. It wanders and looks random for 20 s, then snaps into a famous face: the Mona Lisa, as a single-line contour of the public-domain painting.
- **Frame 0 (thumbnail):** a big gold chain of spinning circles on black, with a bright pen tip and one elegant stroke leading off it.
- **On-screen line:** "What is it drawing?"
- **Clarity (what the viewer reads):** by 1.5 s: "Only circles. One line. No lifting." Small readout: "200 spinning circles". Reveal caption with the face: "Mona Lisa, drawn by circles."
- **Comment bait:** "When did you know?" (different from guess-who: you track one moving pen, not a picture getting sharper)
- **Reveal (26–28 s):** the last stroke closes the smile. The circles fade and the face stays.
- **Loop (seamless infinite zoom):** after the face closes, the camera dives into the smallest circle at the pen tip. Inside it is the whole
  circle chain again, at frame 0's pose (circles within circles, which is the topic itself). No erase.
- **Beats:** the main circle's period is 4 bars; each bar is a recognisable sub-shape (hands, then hair, then eyes); the smile lands on the drop.
- **Open question:** "How can circles draw *anything*?"
- **Why 8:** a famous face and the satisfying "it's drawing *that*?" moment.


### 9. fourth_dimension (+ _michael): "Follow the red cube" · 3D · M · **viral 8**
- **Mechanic:** a shell game. A glass tesseract rotates through 4D. One of its 8 cubes glows red. Keep your eye on it as it swells, passes through the centre and turns inside out.
- **Frame 0 (thumbnail):** a glass tesseract on black, with its outer cube glowing as a bold red cage.
- **On-screen line:** "Keep your eye on red"
- **Clarity (what the viewer reads):** a rotating tesseract is unfamiliar, so name it by 1.5 s: "A 4D cube, seen in 3D" (and frame 0's line "Keep your eye on red"). A small label "one of its 8 cubes" on red. During the pass-through: "It isn't breaking. It's turning in 4D." Reveal caption with the ribbon: "Red went through the middle."
- **Comment bait:** "Did red ever go inside?"
- **Reveal (26–28 s):** a ghost ribbon of every place red has been: it went *through the middle* and back out without breaking. The ribbon fades by 28.7 s.
- **Loop (seamless):** the reel is exactly one 2π rotation in the XW plane, so the shape and red's place match frame 0 exactly. The motion is one
  constant rotation, so there is no seam. Red starts outside, goes through the centre at the midpoint and comes back out.
- **Beats:** each quarter-turn (π/2 in the XW plane) is 2 bars; the cube "passes through" on the snare.
- **Open question:** "How does a cube turn inside out?"
- **Note:** only `fourth_dimension_michael` is uploaded (2026-12-13: never both). Link the reel to it, unless the af_heart version went live first.
- **Why 8:** a hypnotic object plus a tracking game that sticks.


### 10. coin_rotation: "Count the turns" · Manim · S · **viral 8**
- **Mechanic:** count along. A coin with a face rolls once around an identical coin, and the viewer counts how many times the face turns upright.
- **Frame 0 (thumbnail):** two gold coins touching on dark felt. The rolling coin has an embossed profile face tilted mid-turn.
- **On-screen line:** "Count the turns"
- **Clarity (what the viewer reads):** "Count the turns" is vague. Rule by 1.5 s: "Roll it once around the other coin. How many spins?" A small live counter "spins: 1 … 2" appears only in the reveal (no spoiler before). Reveal caption: "2 spins, not 1."
- **Comment bait:** "1 or 2?" (nearly everyone says 1)
- **Reveal (26.5–28.5 s):** a big **2** stamps in beside the coins, then slides off with the roll.
- **Loop (seamless):** one lap is the whole reel and the roll speed is constant, so the coin is at frame 0's pose. The "2" is gone by 28.6 s.
- **Beats:** the face is upright on beats 1 and 2 of each 4-beat cycle, which makes "2" audible as two clicks if you listen.
- **Open question:** "Then why was the 1982 SAT answer wrong?"
- **Why 8:** a simple, verifiable, argued-about answer with a 0-second learning curve.


### 11. infinite_jar: "How many at midnight?" · Manim · S · **viral 8**
- **Mechanic:** predict the number. A clock races towards midnight in halving steps. At each step, 10 numbered balls drop into a glass jar and 1 leaves. The count climbs to 90, 900, 9,000…
- **Frame 0 (thumbnail):** a tall empty glass jar with ten bright numbered balls in mid-air above it, and a clock beside it at 11:00.
- **On-screen line:** "How many at midnight?"
- **Clarity (what the viewer reads):** the rules are the whole trick, so state them by 3 s in two lines: "Each step: 10 balls in, the lowest ball out." and "Each step takes half the time." Live readouts: "in the jar: 90" and the clock. Each leaving ball shows its number ("#1 out", "#2 out"). Reveal caption: "Every ball left. Empty."
- **Comment bait:** "Guess the number left."
- **Reveal (27–29 s):** the clock hits 12:00. The jar is empty.
- **Loop (seamless):** the jar starts and ends empty, so it matches. The clock never runs backwards: after midnight the hands sweep *forward*
  11 hours in one beat to tomorrow's 11:00, and the next ten balls are already in the air (frame 0).
- **Beats:** the steps halve with the beat (1 per bar → 1 per beat → 8ths → 16ths → roll). The empty jar lands on the cymbal choke.
- **Open question:** "How can it be empty if the count only grew?"
- **Honest:** the Ross–Littlewood rule (ball n leaves at step n), so we show the *same* ball numbers leaving. verify.py checks that each ball's exit step equals its label.
- **Why 8:** the answer is "impossible", so the comments will explode.


### 12. why_three: "Settings: Dimensions 3 → 4" · 3D · M · **viral 8**
- **Mechanic:** a game settings menu. A video-game style "Universe settings" panel with the Earth orbiting the Sun behind it. A cursor slides Dimensions from 3 to 4 on the beat, and the Earth spirals into the Sun.
- **Frame 0 (thumbnail):** a blue Earth on a bright orbit round a yellow Sun, with a game-style slider reading "Dimensions 3" and a cursor on it.
- **On-screen line:** "…change one setting" (the second half of a sentence loop)
- **Clarity (what the viewer reads):** the slider panel names itself ("Universe settings · Dimensions 3"). Labels "Sun" and "Earth". When the slider moves: "Gravity in 4D". Reveal caption: "No stable orbits in 4D."
- **Comment bait:** "Which setting next?" (Gravity? Speed of light?)
- **Reveal (26–28 s):** the Earth falls in, and the screen flashes white from the Sun.
- **Loop (hidden cut + sentence loop):** the camera follows the Earth into the Sun. The screen goes white with glare, then the camera pulls
  back out of the Sun onto frame 0's orbit. The slider is reset inside the white, where nobody can see it. The impact line "Never…" runs into
  "…change one setting".
- **Beats:** menu clicks on beats, the slider tick on the snare, the spiral tightening on a riser, the impact on the drop.
- **Open question:** "So why does space have exactly 3?"
- **Honest:** in D = 4 gravity falls off as 1/r³ and circular orbits are unstable (Ehrenfest 1917). Show the *tiny nudge* that starts the spiral (no instant collapse). We reuse why_three_orbits.
- **Why 8:** it's playful and a format people know from games.

- #13 birthday: built, see `videos/birthday/NOTES.md`
- #14 infinite_hotel: built, see `videos/infinite_hotel/NOTES.md`

### 15. point_nine: "Find the gap" · Manim · S · **viral 7**
- **Mechanic:** an infinite zoom hunt. A magnifier dives between 0.999… and 1, deeper on every beat, with the digits stacking up. The viewer hunts for the gap.
- **Frame 0 (thumbnail):** a huge "0.999…" and "1" on a glowing number line with a brass magnifier between them.
- **On-screen line:** "Find the gap"
- **Clarity (what the viewer reads):** labels on the two marks, "0.999…" and "1", stay readable at every zoom. A live zoom readout ("×10⁸"). Reveal caption with the "=": "No gap. Same number."
- **Comment bait:** "Is 0.999… = 1? Yes/No"
- **Reveal (27–29 s):** the two marks sit on the *same* point at every zoom (they never separate, because there is no gap); at the end the hunt gives up and "=" stamps between them. Never draw them apart and then merge them: that would show a gap that doesn't exist.
- **Loop (seamless infinite zoom):** the zoom never reverses. Each ×10 step looks identical, so the reel is a whole number of steps. The "=" is
  pinned to the line, so it grows and flies past the camera as the zoom continues, and it is gone by the seam.
- **Beats:** ×10 zoom per beat.
- **Open question:** "Then why does it *feel* smaller?"
- **Why 7:** the comment war is guaranteed, and the visual is simple.

- #16 bayes_test: built, see `videos/bayes_test/NOTES.md`
- #17 card_shuffle: built, see `videos/card_shuffle/NOTES.md`

### 18. the-moon-doesn-t-orbit…: "A, B or C?" · Manim · S · **viral 7**
- **Mechanic:** a multiple-choice quiz. Three candidate paths of the Moon around the Sun: loops, wiggles, or a smooth near-circle. The viewer picks.
- **Frame 0 (thumbnail):** three glowing curves on a starfield, labelled A (loops), B (waves) and C (smooth arc).
- **On-screen line:** "Which is the Moon?"
- **Clarity (what the viewer reads):** labels "Sun" (an arrow to it, off-frame is fine), "Earth's path" (faint), and the three candidates "A", "B", "C" as "the Moon's path around the Sun?". Reveal caption: "C. It never loops."
- **Comment bait:** "A, B or C?" (most people pick the loops)
- **Reveal (26–28.5 s):** a ring pulses on C: at true scale the real path never loops and always curves towards the Sun. The ring is gone by 28.6 s.
- **Loop (seamless scroll):** three moons draw comet-length trails while the camera tracks along the orbit at constant speed. The paths are
  periodic (one lunar month per reel), so the picture at the seam is frame 0. Nothing undraws.
- **Beats:** the A/B/C draws on beats 1–3, a bar of "thinking", the answer on the drop.
- **Open question:** "Then who does the Moon really orbit?"
- **Honest:** the Sun's pull on the Moon is about 2.2× Earth's, so the path is everywhere concave towards the Sun.
- **Why 7:** a misconception almost everyone holds, but space quizzes are a common format.

- #19 gravity_tunnel: built, see `videos/gravity_tunnel/NOTES.md`

### 20. the-closest-planet…: "Who's really closest?" · Manim · S · **viral 6**
- **Mechanic:** a leaderboard race. Venus, Mars and Mercury, with a live "average distance to Earth" leaderboard over 100 simulated years. Venus leads early, then Mercury overtakes.
- **Frame 0 (thumbnail):** the Sun with Mercury, Venus and Earth on bright orbits, glowing distance lines from Earth to each.
- **First 3 s (review fix):** start fast (a year per beat from frame 0, the distance lines stretching and snapping), and show the leaderboard with Venus at #1 by 1.5 s, so the stakes are clear at once.
- **On-screen line:** "Closest to Earth?"
- **Clarity (what the viewer reads):** the leaderboard header must say what it measures: "Average distance from Earth". Planet labels on the orbits. A live "years simulated" readout. Reveal caption: "Mercury. On average."
- **Comment bait:** "Venus or Mars?"
- **Reveal (27–29 s):** Mercury takes #1 for good.
- **Loop (seamless motion, overlay exits):** the orbits never stop. The leaderboard slides off the edge on the last beat, before the seam, so frame 0
  has no board. We pick the orbit phases so the planets are in frame 0's positions after a whole number of simulated years.
- **Beats:** one simulated year per beat (accelerating), the overtake on the drop.
- **Open question:** "And why is Mercury closest to *every* planet?"
- **Honest:** real orbital elements; time-averaged distances (Stockman et al., Physics Today 2019).
- **Why 6:** a good bait, but a leaderboard is a quieter visual.


### 21. cicada_primes: "Prime rhythm" · Manim · S · **viral 6**
- **Mechanic:** a rhythm game. The cicadas *are* the beat. A 12-year and a 17-year brood are drum lanes against predator lanes of 2, 3, 4 and 6
  years. Every collision flashes red. The 12-lane is lit constantly; the 17-lane is almost never hit.
- **Frame 0 (thumbnail):** neon rhythm-game lanes on black, with a glowing cicada striking the 17-lane.
- **On-screen line:** "Which one survives?"
- **Clarity (what the viewer reads):** the lanes are abstract, so name them by 1.5 s: "Cicadas vs predators". Each lane labelled ("12-year cicadas", "17-year cicadas", "predator: every 6 years"). A red flash = "eaten". A live year counter. Reveal caption: "17: met twice in 204 years."
- **Comment bait:** "12 or 17?"
- **Reveal (26–28 s):** the tallies over 204 years: the 17-year brood meets the 6-year predator twice (every 102 years), while the 12-year brood meets it 17 times.
- **Loop (seamless):** the reel scrolls exactly 204 years, the lcm of 12, 17, 2, 3, 4 and 6, so every lane is back in phase. The 13-year brood
  is left out for this reason (with 13 the period would be 2,652 years).
- **Beats:** literally the lanes. This is the most sound-native reel.
- **Open question:** "So why do real cicadas pick 13 and 17?"
- **Why 6:** a clever sound idea, but insects make a weaker visual hook.


### 22. benford: "Pick a digit" · Manim · S · **viral 6**
- **Mechanic:** a bar-chart race. Real numbers (city populations, river lengths, share prices) rain down and stack by their first digit. The viewer picks the digit they think wins.
- **Frame 0 (thumbnail):** a rain of real numbers on dark, with a big glowing "1" falling in front.
- **On-screen line:** "Pick a digit"
- **Clarity (what the viewer reads):** by 1.5 s: "First digits of real numbers" plus a small source tag on the rain ("city populations · rivers · prices"). Bars labelled 1–9 with live %. Reveal caption: "1 wins. 30%."
- **Comment bait:** "Which digit did you pick?"
- **Reveal (27–29 s):** 1 wins with 30.1%, and 9 is last at 4.6%.
- **Loop (seamless fall):** everything moves down the whole time. On the last beat the floor opens and the stacked tiles drop out of the bottom,
  while the next numbers are already falling in from the top (frame 0).
- **Beats:** the numbers fall on 16ths and the bars overtake on beats.
- **Open question:** "And how does this catch fraud?"
- **Honest:** real datasets from the long video, with the counts shown. verify.py checks the frequencies.
- **Why 6:** bar races are proven but common.

- #23 time_dilation: built, see `videos/time_dilation/NOTES.md`
- #24 that-famous-solar-system… (solar_motion): built, see `videos/that-famous-solar-system-animation-is-wrong/NOTES.md`
- #25 einstein_tile: built, see `videos/einstein_tile/NOTES.md`

### 26. saturn_float: "Sink or float?" · 3D · M · **viral 9** (famous-claim formula; planned 2026-12-14, before its video)
- **Claim tested:** NASA's own line, "Saturn could float in a bathtub if there were one big enough".
- **Frame 0:** a vast, calm, sunlit ocean under a bright sky (the opposite of planets_gap's black space), Earth hanging just above the water, its reflection below. Line: "SINK OR FLOAT?"
- **Build (one planet per beat, all at one true scale):** Earth, Venus and Jupiter plunge fast (a deep thud and a splash crown each), then Neptune, Mercury and Mars. The underwater camera follows each one down through light shafts.
- **Fake-out (~0:10):** Uranus sinks slowest of all, hovering just under the surface ("…float?"), then slides down.
- **Payoff (~0:14, ~65%):** Saturn hits the water, goes under, and **bobs back up**, floating with about 69% of it submerged (waterline a quarter of its radius above the centre). The biggest splash. Held 2–3 s on a landing chord. Caption ≤ 5 words: "ONLY SATURN FLOATS".
- **Bonus image:** its rings (mostly water ice) float up and spread into a ring on the surface: "It leaves a ring."
- **Physics (computed, VISUAL_STANDARD §4):** sink speeds from a drag model in an imaginary uniform ocean (terminal speed ∝ √(Δρ/ρ_water × diameter)); this makes Earth fastest and Uranus slowest, so the fake-out is real, not staged. The float depth comes from Saturn's mean density 0.687 g/cm³. Splash size and timing are stylised (said in the description).
- **Look:** daylight sea and sky (three's Sky shader, real sun angle), Gerstner/FFT ocean with real reflections (HDRI), underwater caustics and light shafts, NASA maps for every planet. Sound: plunges, glugs, a held breath before Saturn, a bright bloop on the bob-up.
- **Honest (description + ready replies):** densities from the NASA Planetary Fact Sheet. Saturn is a fluid: in reality its dense core would sink and its gas would mix with the water; "float" means its average density is below water's. The ocean is imaginary.
- **Comment bait:** "Guess the one that floats before 0:14."
- **Full-video line (quiet, after the hold):** "Why ice floats → full video".


### 27. jump_space: "Can you jump into space?" · 3D · M · **viral 9** (famous-claim formula; planned 2026-12-14, before its video)
- **Frame 0:** a suited figure (stylised, no agency logos) crouched on grey regolith, hard sunlight, Earth in the black sky. Line: "CAN YOU JUMP INTO SPACE?"
- **Build (the same standing jump everywhere, 3 m/s take-off = a 46 cm jump on Earth):** Earth 46 cm → Moon 2.8 m → Ceres 16 m (the camera tilts to follow) → **Deimos: 2.4 km up** ("ESCAPED?"), a time-lapse of an hour, and it lands again (fake-out).
- **Payoff (~0:17, ~70%):** asteroid Bennu (real OSIRIS-REx shape model and mosaic): one gentle hop and the figure never comes back. Bennu shrinks to a dot below. Held on the figure drifting among stars: "GONE. FOREVER." Escape speed there is about 20 cm/s.
- **Physics (computed):** jumps integrated with each body's real gravity (falling off with height; for Deimos include Mars's pull and Deimos's spin or show they change the answer by < 5%). Kicked-up dust flies in true vacuum arcs for that world. Time-lapse labelled.
- **Look:** low, wide-angle shots on real terrain (LRO Moon kit, Dawn Ceres, Viking/HiRISE Deimos, OSIRIS-REx Bennu), one hard sun, black shadows, Earth/Mars in the sky. Sound: boot crunch, take-off whoosh, silence in space, one low note on the escape.
- **Honest:** the same take-off speed on every world (stated). On tiny worlds you couldn't run (no grip); the description says so.
- **Full-video line:** "How fast to leave Earth? → full video".


### 28. water_ball: "Bigger than the Moon?" · 3D · M · **viral 9** (famous-claim formula; planned 2026-12-14, before its video)
- **Claim tested:** the USGS figure: all of Earth's water would make a ball about 1,385 km across. We re-render from the numbers, never the USGS illustration.
- **Frame 0:** a true-scale Earth, sunlit, oceans glittering, the Moon in the corner of the frame. Line: "ALL EARTH'S WATER: BIGGER THAN THE MOON?"
- **Build (the sea level falls on the beats, computed from NOAA ETOPO 2022):** −100 m (continents grow), −1 km, −3 km (the mid-ocean ridges surface), then the last basins empty. The water flows up into one wobbling ball above the Pacific.
- **Payoff (~0:15, ~65%):** the Moon slides in beside the ball: the ball is less than half the Moon's width. "1,385 km. THAT'S ALL OF IT." Held over the drained, ridged planet.
- **Bonus image:** the fresh-water ball (273 km), then the lakes-and-rivers ball (56 km), a bead.
- **One-picture why:** the ocean is a film: 3.7 km deep on a 12,742 km planet, thinner than paper on a basketball.
- **Look:** Blue Marble Earth, real seafloor shaded at low sun so ridges and trenches read at true scale (no vertical stretch), water with real refraction. Sound: a long draining roar, a deep gulp as the ball forms, a clean tone for each smaller ball.
- **Honest:** volumes from USGS (Shiklomanov's estimates); true scale throughout; the ball's position is illustrative.
- **Full-video line:** "The ocean is thinner than you think → full video".


### 29. all_gold: "Will it fill this stadium?" · 3D · M · **viral 8** (famous-claim formula; planned 2026-12-14, before its video)
- **Claim tested:** the World Gold Council: all the gold ever mined would form a cube about 22 m on each side.
- **Frame 0:** an empty floodlit football stadium at night, one gold bar falling toward the centre spot. Line: "ALL THE GOLD EVER MINED: WILL IT FILL THIS?"
- **Build (era by era on the beats, from USGS historical production):** the ancient world (a small pile) → 1849 gold rush → 1950 → today. About two-thirds was mined since 1950, so the last beats make the cube surge.
- **Payoff (~0:14, ~60%):** the finished cube, 22.4 m (seven storeys), standing small on the centre circle. "THAT'S ALL OF IT." A deep metal thunk, held.
- **Twist (~0:18):** the camera dives through the pitch and the crust to Earth's core, which glows gold: "Most of Earth's gold is down here" (hedged: estimates say over 99%).
- **Look:** the most premium of all: real gold (metalness 1, measured reflectance, anisotropic brushed bars, AgX tone mapping), night stadium HDRI, light glinting on the cube's edges, a slow orbit. Sound: metal clinks per beat, heavy pours, a stadium-sized echo on the thunk.
- **Honest:** about 216,000 t (World Gold Council, end of 2024; use the newest figure), density 19.32 g/cm³; the core share is an estimate.
- **Full-video line:** "Your gold is older than the Sun → full video".


### 30. orange_stack: "Do 1.3 million Earths fit in the Sun?" · 3D · M · **viral 9** (famous-claim formula; planned 2026-12-14, before its video)
- **Claim tested:** NASA's "about 1.3 million Earths could fit inside the Sun".
- **Frame 0:** the Sun cut open like a fruit (glowing layers, granulated surface, limb darkening), one Blue Marble Earth dropping in. Line: "DO 1.3 MILLION EARTHS FIT?"
- **Build:** Earths pour in, a big counter climbing; the pile settles and stops at about **810,000** with dark gaps everywhere: "FULL?" (fake-out). A shake: they lock into a perfect pyramid stack: about **938,000**. Still short.
- **Payoff (~0:17, ~70%):** the Earths melt and the level rises exactly to the brim: **1,300,000**. "ONLY IF YOU MELT THEM." Held on the full, glowing Sun.
- **One-picture why:** the glowing gaps between stacked balls: a quarter of the space is always empty (74% at best, Kepler's stack).
- **Physics (computed):** the counts come from actually packing spheres inside a sphere 109.2 Earth-radii wide (the random pour by a real packing algorithm, the stack as the best lattice), not from 0.64 × and 0.74 × the volume; verify.py reports the true counts.
- **Look:** fiery cutaway, molten metal and glowing gaps (AgX), instanced Earths. Sound: marble clacks, a rumble, a molten pour, a deep chord at the brim.
- **Full-video line:** "Why stacking took 400 years to prove → full video".


### 31. sunlight_age: "Is sunlight 8 minutes old?" · 3D · M · **viral 8** (famous-claim formula; planned 2026-12-15 from the finished video)
- **Mechanic:** fast-forward the clock (new): a time-lapse clock races seconds → days → years → millennia while the photon's straight-line progress barely creeps.
- **Frame 0:** the real SDO Sun (NASA, `sa_sdo.mp4`, already moving), one warm beam reaching a small Earth. Line: "IS SUNLIGHT 8 MINUTES OLD?" (the bet: yes/no). Not a cutaway (orange_stack's frame 0 is the Sun cut open; keep them apart in the feed).
- **First 3 s:** 0–1.5 s the beam lands, "8 MIN" ticks beside it; 1.5–3 s the camera plunges through the surface to a glowing dot at the core: "STARTS HERE".
- **Build (≥ 3 states, on the bar):** a ghost straight line flies core → surface: "CLEAR ROAD: 2 SECONDS". The real photon starts bouncing, a tangled thread with the straight progress line beside it; the clock hits 2 s and the photon has gone nowhere: "2 SECONDS? NO." (the fail, ~25%). One-picture why (~35%): the thread is 100 hops long, the progress line only 10: "100 HOPS → 10 AWAY". Then the clock fast-forwards: 1 DAY · 1 YEAR · 1,000 YEARS ("not even halfway"), the progress line creeping through the layers.
- **Payoff (~0:17, ~70%):** the photon breaks the surface in a flare, the clock slams to **10,000+ YEARS** with the biggest hit; then the escape takes 8 minutes in a blink, back along frame 0's beam to Earth. Held 2–3 s on the warm Earth: "THOUSANDS OF YEARS OLD." Resolving warm chord, ends on a hit.
- **Clarity:** one subject (the photon), one counter (the clock), the thread vs the straight line explained by its two colours only. ≤ 3 text items; no "random walk" or "square root" words on screen.
- **Physics (computed, verify.py):** R = 7×10^10 cm, N = (R/ℓ)² hops, t = N·ℓ/c. Generous ℓ = 1 cm gives ~5,000 yr; the clock lands on the models' floor, 10,000 yr (10k–170k in the description). The 100-hop picture is a real seeded 3D random walk whose end distance is checked against √100. Clock stops are true for the plotted walk scaled to the Sun.
- **Honest (description + ready replies):** "the photon" is a simplification: light is absorbed and re-emitted countless times (X-rays in, sunlight out), the energy does the walking; the outer third convects (faster), included in the models; estimates range 10,000–170,000 years. SDO footage credited to NASA/SDO.
- **Comment bait:** "Guess the number on the clock before 0:15."
- **Loop:** seamless: the held Earth-and-beam shot is frame 0's composition; the caption leaves before the seam, the SDO Sun fades back (the long video's hook already proves the match).
- **Look:** 3D, reuse `sunlight_age_hook.tsx` models (SDO Sun, Earth, beam) + a new interior plunge (felt palette: deep green → amber core, layered fog bands). Sound: a bright beam ping on frame 0, a deep plunge whoosh, soft ticks per bounce rising in density with the clock, a long riser through the fast-forward, a sun-flare boom at the payoff, warm chord.
- **Full-video line (quiet, after the hold):** "The one way to see the core live → full video".
- **Built (2026-12-15):** spec-first (`reel/shots.json`, hero `three/src/shots/sunlight_age_reel.tsx`, look ember_forge over the felt identity), 26 s. Changes from the plan: the why became "the same 100 hops pulled straight reach the surface, the real walk is only ~10 away" (the rope); the clear-road clock reads the true 2.3 s; the clock lands on 10,000 with "AT LEAST"; the photon carries an ICE ring marker so it reads over the bright core; the question fades back in over the last 0.3 s for a truly seamless loop.

### 32. magenta: "Find this pink" · 3D · M · **viral 8** (planned 2026-12-15 from the finished video)
- **Mechanic:** eyedropper hunt (new): a colour-picker ring slides along the rainbow, its sampled chip sitting beside the target chip; the viewer watches for the match that never comes.
- **Frame 0:** the dark room, the rainbow already shimmering on the wall (the prism glinting at the right edge), and a hot-pink chip with the line "FIND THIS PINK" (3 words, the bet: "where is it?"). The whole puzzle is in view; no other reel's frame 0 has a rainbow.
- **First 3 s:** 0–0.5 s the white beam flares through the prism and the band snaps wider on the hit. By 1.5 s the eyedropper ring lands on red, and its chip (red) sits beside the pink target. 1.5–3 s the second line: "IN THE RAINBOW?"
- **Build (≥ 3 states, one band per beat):** red ✗ · orange ✗ · yellow ✗ · green ✗ · blue ✗ · violet (the chip turns purple, closest yet; tension) · past violet: the dark wall, and the chip goes black. "NOT THERE." (the fail, ~33%). The way out (~40%): "TRY TWO LIGHTS". A red beam and a violet beam leave the two ends of the band and cross on one spot. Magenta blooms there, the chips match, and the line reads "RED + VIOLET" (first win, ~50%, a modest two-note chime).
- **Payoff (~0:15.5, ~65%), one-picture why:** the camera pulls back and the straight band bends into a ring. The red and violet ends meet and the gap floods magenta with the biggest hit and the brightest frame. Held 2–3 s: "YOUR BRAIN MADE IT." (≤ 5 words). The feeling should be "oh, that's why" (why a colour wheel is a wheel).
- **Clarity:** one subject (the band), one device (two chips: target vs sampled), ≤ 3 text items. No "wavelength", "cone" or "extra-spectral" on screen; the ring says it.
- **Sound (the idea as sound):** one rising synth note per band (red low → violet high); a dull "no match" thud on the dark wall. Two lights mixing = the lowest and highest notes together with the **middle note missing** (long + short, no middle). When the ring closes, the chord completes with a deep bass and resolves, ending on a hit.
- **Honest (description + ready replies):** magenta is an extra-spectral colour: no single wavelength gives the long + short cone response without the middle one (the long video's measured cone curves; verify.py reruns that check on magenta_ss2.json). The spread is exaggerated for the picture. Sunset rainbows can look pinkish overall because the sunlight is reddened, but no magenta band appears. Screens make magenta from red + blue subpixels.
- **Comment bait:** "Where did you look for it first?" (most will say "past violet").
- **Loop:** answer → bet cut: the held ring with its magenta gap hard-cuts back to frame 0's straight rainbow and "FIND THIS PINK". A seamless unbend would dilute the ending.
- **Look:** 3D, reusing `magenta_room` (prism, beam, wall band) and `magenta_ring` (the bend). New: the eyedropper ring, the two chips, a pull-back for the bend. Indigo palette, accent magenta #FF3FD2 used only for the target and the answer.
- **Full-video line (quiet, after the hold):** "Brown doesn't exist either → full video".
- **Built (2026-12-15):** spec-first (`reel/shots.json`, hero `three/src/shots/magenta_reel.tsx`, look plum_velvet over the indigo identity), 20.5 s, payoff 14.5 s (71%), held 3 s. Changes from the plan: the bet reads pink ≠ ? (empty chip until the picker lands); a "≠" sign between the chips jolts each step and pops to "="; the way out says "RED + VIOLET = PINK", and "NOW BEND THE RAINBOW" announces the bend; the band is 2.2× thicker than the long video's; the gap's magenta is the reel's own soft arc (`GapArc`), feathered into both rainbow ends (the long video's `RingBand` gap showed hard radial seams at this ribbon width); lamp bodies dropped (the beams enter from off-frame).


### Dropped (score under 6)
- **lagrange_points (5):** the honest mechanic is a 3-body sim in the rotating frame. A marble-on-a-sheet game would be wrong, because L4 and L5 are potential *hills* kept stable by the Coriolis force. Honest version: weak hook.
- **antipodes (5):** "two opposite places with the same temperature" needs a weather field and an argument. No first-second image grabs.
- **line_universe (4):** Cantor's digit interleaving is elegant but too abstract for a feed.
- **that-famous-solar-system (dropped in review; re-judged 2026-12-13, see #24 above):** its hook only works if viewers know the viral vortex animation, and recreating that look, even in our own render, comes too close to borrowing it. The moon-path quiz already covers "what does the real path look like".
  **Re-judge requested (2026-12-13).** Allowed only with an original mechanic and look: never recreate the viral helix/vortex animation, not even as a "wrong" version. Show what's wrong through our own idea (e.g. the true motion built up one fact at a time: tilt, speed, the galactic plane), with our own palette. Must not overlap the moon-path quiz (#18). It already has `short_final.mp4`, a cut of the long video, so the reel must be new footage.
- **screen_yellow:** already has its reel (slice_einstein). Nothing new is needed.

## Look register (fill one row when a reel is built; backfill missing finished reels first)
| Reel | Palette / texture (from identity) | Setting | Camera | Sound palette | Text animation |
|---|---|---|---|---|---|
| chaos_pendulum | navy_cyan / plain | void | orbit | mechanical: clock tick-tock, swish, pad | fade-up |
| planets_gap | ember / lines | sky or space (true-scale Earth–Moon gap) | zoom (punch-ins about a point) | marimba + sized thuds | fade-up |
| monty_hall | indigo / mottled | real place (game-show stage) | scroll (down a tower) | game-show stinger, wooden rattles, chimes | fade-up |
| paper_fold | mono_red / mottled | real place → sky → space (desk to Moon) | rise (one climbing shot) | endless rising pentatonic bells | fade-up |
| time_dilation | plum / grid | sky (a 15 km column) | dolly (vertical: rides down with the muon) | synth blips, glassy pings, warning tone | fade-up |
| birthday | paper / grid (reel graded navy) | tabletop (lottery drum + shelf) | zoom (slow push, punch on the drop) | glassy clacks, ratchet | fade-up |
| gravity_tunnel (v2) | slate_lime / plain (balls coral / cyan / gold) | sky or space (cut-away Earth) → photo-finish strips | orbit + dolly push-in, then split-screen strips | steel clack, speed whirr, core boom, shutter snap, snare roll, ringing A major chord | fade-up + punch on the payoff |
| solar_motion | navy / ice / gold (reel) | sky or space | zoom-dive (log zoom); v2 ends on a top-down hold | engine rev, mechanical clunks, rev limiter; v2 lands on a G-major chord | fade-up + slide |
| infinite_hotel | paper / paper (the first **light** reel: cream, teal, brass) | real place (an endless hotel corridor) | dolly (horizontal: along the corridor and back) | plucked strings (pizzicato, plucked bass), wooden footsteps, one desk bell | stamp (lands on the beat with a soft press) |
| square_drill | ember / lines (reel: pale oak + brushed steel on the dark ember bench; amber only for the triangle) | tabletop (a workbench: an oak plank fed under a drill head) | locked (bench cam; the plank feeds through like a press; small push-ins, one crane to top-down for the x-ray; v2 ends top-down, following the fed hole) | deep drums + tuned drill whine (wood thunks, sawdust hiss, a glass shimmer for the x-ray; v2: the payoff turns the chord major) | type-on (word by word on 16ths) |
| einstein_tile | paper / paper (reel: ivory + teal glaze, soft terracotta joints, amber tracing; red only for "doesn't fit") | real place (a sunlit glazed floor under one glass sheet) | crane (low drift; cranes up to top-down for the check, then pulls straight back over the floor for the payoff and the why; v2) | porcelain clinks, glass-on-glaze snaps, tile-flip clatter, glass crackle, porcelain cascades, bowed cello landing on D major | trace-on (revealed left to right behind an amber underline) |
| card_shuffle | felt / felt (reel: deep baize under one warm lamp; red-backed cards with cream edges; gold only for 52! and its digits) | tabletop (a card table under a lamp) | orbit (slow low arc on a long lens; a push-in on the drop) | paper riffle purrs, clay-chip clacks, felt thuds, soft Rhodes chords | card-flip (each line flips up into place on its X axis) |
| bayes_test | midnight / lines (reel: a night skyline of exactly 1,000 ice-blue windows and its reflection; amber = tested positive; red only for the one truly sick) | real place (a city at night) | truck (slow side-pan along the skyline), a push as the lineup forms, a punch on the drop | hospital monitor: test beeps, heartbeat thumps, a scan sweep, falling 'negative' blips, a warm analog pad that turns D minor into D major | flicker-on (each line switches on like a window light) |
| black_hole (backfilled 2026-12-15) | event_horizon / plain (reel: GPU-traced disk on black, warm white-gold gas) | sky or space (a black hole) | orbit (slow arc on the bent disk, one push-in, small jolts) | glass pings, low drone, soft kicks, bell chord on the reveal | fade-up |
| sunlight_age | felt / stars (reel: ember_forge light over deep felt-green space; real SDO Sun; ICE only for the photon and its distance, AMBER for the answer) | inside a star (the real Sun, then cut open to the core) | plunge-through (push into the Sun, zoom into the core, pull back out along the beam; the tail returns to frame 0) | solar furnace: plasma drone, a fizz of bounce ticks, rising plucks, a 6.5 s riser, sun-flare boom + sub drop, C minor turning C major | fade-up + a slamming clock |
| magenta | indigo / lines (reel: plum_velvet look over the indigo identity; the long video's dark room, a thickened rainbow on the wall; MAG #FF3FD2 only for the target and the answer) | real place (a dark room, one wall) | follow (an eyedropper ring walks the band; the camera trails it into the dark), then a pull-back to the ring and a slow push | music box: one tine per colour rising, reverse swells, a dull thud for "not there", an open octave (red + violet, the middle missing) that completes into Eb major at the payoff | fade-up + chip swap ("≠" jolts each step, pops to "=") |

## Loop summary
| Loop type | Reels |
|---|---|
| **Seamless** (motion continues, no visible seam) | sunflower, planets_gap, paper_fold, monty_hall, wagon_wheel, fourier_draw, fourth_dimension, coin_rotation, infinite_jar, infinite_hotel, point_nine, card_shuffle, moon path, closest planet, cicada_primes, benford, time_dilation, sunlight_age (the tail returns to the real SDO frame 0) |
| **Hidden cut** (the cut sits inside glare) | why_three (white glare) |
| **Answer → bet cut** (v2: the held answer cuts back to frame 0's question) | square_drill ("Real." → "Fake or real?"), gravity_tunnel v2 ("Dead heat." → "Which ball wins?"), solar_motion v2 ("Fastest in June." → "How fast are you going?"), bayes_test ("Only 1 is sick." → "Which one is sick?") |
| **Visible rewind, kept** | chaos_pendulum (un-mixing chaos is a second wow, and it is the same physics run backwards) |
| **Sentence loop** | monty_hall ("So… / …stay or switch?"), wagon_wheel ("Still think you know… / …which way it's spinning?"), why_three ("Never… / …change one setting"), infinite_hotel ("Still… / …every room is full") |

## Mechanic check (no two reels share one)
stop-the-knife (done) · wait-for-the-split · x-ray reveal · tune-the-dial · Tetris fit · ride-the-stack · pick-then-tally ·
perception poll · single-line draw · shell game · count-along · predict-the-number · settings toggle · lottery drum ·
domino wave · infinite zoom · find-the-real-one · higher-or-lower · A/B/C quiz · bet-on-a-lane · leaderboard race ·
rhythm game · bar-chart race · doomed countdown · redline the speedometer · snap the stencil · fast-forward the clock · eyedropper hunt.

## Shared kit: `core/reel/` (extract after approval)
| From slice_einstein | Becomes | Generalised to |
|---|---|---|
| `onsets.py` | `core/reel/onsets.py` | any wav; band, threshold and min-gap as arguments; writes onsets.json plus a plot |
| `fit_cuts.py` | `core/reel/beats.py` | (a) fit periodic runs to measured onsets (grid search + per-hit snap); (b) **no trend:** build cuts from a BPM grid (120 by default) with bar and drop markers; writes `cuts.json` + the shot's copy |
| `audio.py` (bp/lp/hp, env, place, knife, kick, pluck, pad, riser, hit) | `core/reel/synth.py` | a library of voices + `build_mix(cuts, timeline)` → `audio_a.wav` (quiet SFX) / `audio_b.wav` (full mix); each reel keeps only its own sound design |
| `mux.py` | `core/reel/mux.py` | two-pass loudnorm, the full→TV-range BT.709 fix, duration from the picture, both exports from one call |
| `render.py` | `core/reel/render.py` | `peek / overview / draft / hd` for a Remotion comp **or** a Manim scene (comp, dur and props as arguments) |
| `verify.py` (sound + loop parts) | `core/reel/checks.py` | `check_onsets(wav, cuts)`, `check_loop(mp4)` (position: last ≈ frame 0; motion: last→0 matches 0→1, so the seam doesn't stutter), `check_format(mp4)` (1080×1920, 60 fps, 15–30 s), `check_loudness`, plus `thumb(mp4)`, which saves frame 0 at 200 px tall for a feed-size check; each reel's `verify.py` keeps its maths and imports these |
| `sheet.py` | none (use `core/contact_sheet.py`) | |
| `prep_assets.py` | stays per-reel | (public-domain image prep is specific to each reel) |

Each reel lives in `videos/<video>/reel_<name>/` (like `screen_yellow/slice_einstein/`), with its own `UPLOAD.md` that sets the Related video.

**Suggested build order:** the kit first, then reels 1–4 (the top tier, a mix of 3D and Manim), with a storyboard → 480p draft → HD for each one, as for slice_einstein.

