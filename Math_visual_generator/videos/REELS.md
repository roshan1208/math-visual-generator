# REELS.md: one standalone reel per finished video (plan, awaiting approval)

**What slice_einstein taught us.** It beat the trailers because the viewer *plays* it (stop the knife when you know who it is),
it moves at frame 0, it works on mute, its 254 cuts sit on a sound's beat, it hides the answer until the last seconds, and its
last frame is its first frame. Every reel below copies that recipe. None copies its mechanic.

## Reel v2: satisfaction first (review of the first 12 reels, 2026-12-14)
**The user's verdict:** great concepts, good visuals, but the reels feel *incomplete*: "as a viewer I expected more, some
satisfaction is missing". **Data:** the planets_gap reel has 17k+ Shorts views; screen_yellow, whose video opens with a guessing
game, has 1,300+. A frame-by-frame and loudness review of all 12 found five causes. The rules below are rewritten to fix them.
1. **The reel takes its answer away.** Eight of the twelve end by asking a *new* question ("Why? → full video", "Why can't anyone
   forecast this?", "Every straight tunnel. Why?", "And the guest it can *never* fit?"). The viewer gets a cliffhanger instead of
   the reward they waited for, so it feels like an advert. → **Give the full reward. The long video is a bonus, never the missing piece.**
2. **The payoff is a caption, not an event.** gravity_tunnel ends on "Dead heat: 42 minutes." over the same globe, time_dilation on a
   tiny glow at the horizon, einstein_tile on a falling percentage, birthday on a thin thread between two small balls. square_drill
   never shows the square being *cut*: the hole is already there at frame 0. → **The payoff must be the biggest visual moment on screen.**
3. **The scene barely changes.** Several reels hold one composition for 20 s while numbers tick (gravity_tunnel, birthday,
   time_dilation, card_shuffle). There's nothing new for the eye, so there's no build-up to release. → **At least 3 visibly different
   states that escalate toward the payoff.**
4. **The ending fades instead of landing.** In every reel the sound peaks at ~60% (the drop) and then sinks to −20…−30 dB for the last
   2 s, to feed the seamless loop. The ear hears "it petered out". → **End on a hit and a held, resolved moment; loop second.**
5. **Too much small text.** The clarity labels became many tiny readouts (lane labels, µs clocks, "tiles checked") that nobody can
   read on a phone. → **Clarity comes from the picture first; few words, all big.**
Also, 7 of the 12 share one template: 20 s with a drop at 12 s. Let the story set the length and shape (15–35 s).

**What the winners share** (planets_gap reel, slice_einstein, the screen_yellow opening): the viewer gets **a bet or a task in second
one** that a child understands ("Will they all fit?", "Say who it is the moment you know"), the build-up is **visible progress toward
the answer** (planets stacking up, a face getting clearer), and the answer is **something you can see for yourself** (they fit; it's
Einstein). Real, beautiful objects (NASA planets, glass, cards) beat diagrams.

**The famous-claim formula (why planets_gap reached 17k+, analysed 2026-12-14):** test a claim people have already
heard, so they arrive with an opinion. Ask a yes/no on frame 0 with the whole puzzle visible (Earth bottom, Moon top,
planets waiting). Make the phone's tall frame the ruler, so progress is obvious. Build it one piece per beat (a thud
each: the urge to see the last piece). Fail once (Neptune jams, red "3,700 km TOO BIG" at 30%), offer a way out ("WAIT
FOR THE MOON"), and pay off at ~60% ("IT FITS!"). Use real objects at true scale (NASA maps), and add a bonus caveat
*after* the answer ("only some nights"). Exact, checkable numbers start comment arguments ("384,400 km!", "Saturn's
rings?"); have the ready replies. Its weak spots (small labels, a text-only payoff, ending on a question card) are what
v2 fixes. Reuse the mechanic, never the look: #26–30 below use this formula, each in a different world.

### The satisfaction checklist (every reel, planned and built; it overrides any rule below that conflicts)
- **Bet in second one:** a yes/no, a pick or a guess the viewer commits to before 2 s, in ≤ 5 big words.
- **Visible progress:** ≥ 3 distinct, escalating visual states (a scale change, a transformation, a camera move into something new);
  never 20 s of one composition with ticking numbers.
- **The payoff is an event:** the biggest, brightest, loudest moment, shown in the picture so it works with no text at all
  (it snaps into place, the hole is cut, the balls burst out together, the wall of digits fills the screen). The caption only
  confirms it, in ≤ 5 big words.
- **Show a one-picture "why"** when one picture can do it (the rolling triangle tracing the square; the guests stepping one room
  up). The long video keeps the full story, the proof and the extra twists.
- **Hold the payoff 2–3 s** with a resolving sound (a final hit, a chord that lands, a satisfying click or thunk). The last second
  feels like an ending, even if the reel then loops.
- **Few words, all big:** at most 3 text items on screen at once; nothing under ~42 px tall at 1080 wide; only the readouts the
  viewer needs to follow the bet (one counter is fine; five tiny labels are not).
- **The full-video line is a quiet extra:** after the payoff has been held, a small "Full story → full video" (or the Related
  video link alone). Never replace the answer with a new question.
- **Satisfaction test (at the peek sheet and at the draft):** answer honestly in one word: "how does a stranger feel in the last 2 s?"
  "Wow", "ha!", "no way" or "oh, that's why" pass. "So?", "huh?" or "wait, what's the answer?" fail: fix the payoff before anything else.

## Rules every reel follows (this is the build checklist)
**The three goals, in this order:** (1) **easy to understand**: a stranger on mute gets it at once; (2) **stunning to look at**: someone stops scrolling for the image alone; (3) **premium quality**: nothing looks cheap, rushed or template-made. If a choice helps one goal but hurts an earlier one, the earlier goal wins.

- **Premium look (the bar for goal 3):**
  - **One hero subject per shot,** big and centred in the safe band, on a clean, uncluttered background in its video's palette (not always dark). No clutter: if something doesn't help understanding, remove it.
  - **Light and material:** 3D shots use real lighting (key + rim light, soft shadows, reflections where they fit: glass, metal, wood grain). Manim shots use depth (glow, soft gradients, subtle grain), never flat default shapes on a plain background.
  - **Motion:** every move eases in and out. The camera keeps moving slowly (push-ins, orbits). Fast motion gets motion blur. Nothing pops in on a hard cut unless the cut sits on a beat.
  - **Type:** its video's two fonts (from `videos/identities.json`), at most two weights; labels are small and quiet, the main line is big and bold. Text animates in (a quick fade-up), never just appears. Every text item has shadow or a soft panel, so it reads over any background.
  - **Colour:** each reel takes its palette, texture and grade from its long video's identity (`videos/identities.json`), boiled down to one background colour, one main colour and one accent colour. The accent colour is only for the thing that matters (the answer, the red cube).
  - **Sound:** designed sound, not stock beeps: a hit on frame 0, a whoosh with every camera move, a satisfying click per beat, a real drop for the payoff, mastered to −14 LUFS with no clipping.
  - **Gate:** at the 480p draft, if any frame would look ordinary as a still, raise its quality before the HD render. The HD render gets the full settings (anti-aliasing, high sample count), and the kit's format checks must pass.
  - **Maximum quality (2026-12-14):** every 3D reel follows `VISUAL_STANDARD.md` (look-dev stills approved before animating, real data, HDRI light, physics-computed motion, true motion blur, 2× supersampling, 100% crop check). Real public-domain footage is welcome where the real thing exists (§9: a real Apollo jump, real ocean, real gold), match-cut into the 3D.

- **Frame 0 moves.** No title card and no narration. It works on mute. At most one main on-screen line of 3–5 words, in the safe band (small labels and readouts are allowed; see Clarity).
- **The payoff lands at ~60–80% of the reel and is held 2–3 s** (see the satisfaction checklist), then the reel ends on a resolved moment. A loop back to frame 0 is welcome (the kit's loop check, mean diff < 2/255) but never at the cost of the payoff or the landing.
- **Loops are a bonus, not the goal (v2):** a clean, satisfying ending comes first. A seamless loop is great when it doesn't fade or dilute the ending; otherwise end on the held payoff and cut straight to frame 0 (a hard loop on a hit reads fine). When seamless: Ways to do it: a periodic motion
  (an orbit or a full rotation), a self-similar zoom, a scroll or conveyor, a camera move that maps the end pose onto the start, or a cut
  hidden inside motion or glare. A visible reset (rewind, undo, tip back, drain) is allowed only when the reset is itself satisfying, and the plan
  says why. Any overlay used for the reveal (a counter, a ring, a label) must leave the frame before the last frame, so nothing pops at the seam.
  The kit checks both position (last frame ≈ frame 0) and motion (last → frame 0 changes as much as frame 0 → frame 1).
- **Sentence loop, where it fits:** the last on-screen words run straight into the first frame's words ("Never…" → "…change one setting").
- **The first 3 s win or lose the viewer:** by 0.5 s something surprising happens (a hit, a snap, a split, a zoom: never a slow build-up); by 1.5 s the viewer knows the challenge or the stakes (the on-screen question or the impossible thing is visible); a sound hit lands on frame 0. Test: shown only the first 3 s on mute, would a stranger want to see what happens next? If not, rework the opening before anything else.
- **Clarity: a stranger on mute must know what they are looking at and what the ending means.** The first 3 s hook and the clarity rule work together, they don't compete:
  - **By 1.5 s, name the subject** in plain words ("1,000 pendulums", "A 4D cube's shadow", "Every room is full. ∞ rooms."). Never assume the viewer knows the puzzle's name.
  - **If it's a game or a puzzle, the rules are on screen by 3 s**, in at most two short lines (e.g. "A car behind one door. Goats behind two."). If a rule can't fit in two lines, the mechanic is too complex for a reel.
  - **Label only what the bet needs**, big enough to read on a phone (≥ ~42 px tall at 1080 wide): planet names, "STAY" / "SWITCH". One live readout for the number that matters (fold count, height); no rows of tiny readouts. At most 3 text items on screen at once.
  - **The payoff is shown first and confirmed in words**: a big reveal caption of ≤ 5 words ("Same time. All three.", "Only 1 is sick."). Show a one-picture *why* when one picture can carry it; the full story stays for the long video.
  - Frame 0 keeps at most one main line of 3–5 words. Labels and readouts are extra, smaller and quieter. Anything that isn't on frame 0 must leave before the seam.
  - **Stranger test at the peek sheet:** for the 3 s still and the payoff still, write the one sentence a stranger would say about it. If that sentence is wrong or vague, add or fix a label before the draft.
- **Every reel looks different (variety).** Viewers see our reels side by side in the feed and on the Shorts shelf, so no two may look like siblings.
  - **Look comes from the long video.** Each reel uses its video's identity (palette, texture, fonts, grade from `videos/identities.json`; the long videos are already checked to differ). That also makes the reel recognisably "the trailer's sibling" when people click through. Where an entry says "on black" or "on dark", read it as the darkest tone of that palette and texture, not pure black. Light palettes (paper, felt) stay light.
  - **Reel-only axes must vary too:** setting (void / real place / tabletop / sky or space / diagram page), camera (locked / orbit / dolly / zoom-dive / scroll), sound palette (e.g. mechanical clicks, glassy chimes, deep drums, plucked strings, synth pulses) and text animation (fade-up / type-on / stamp / slide). Each reel's choice is logged in the **Look register** below. A new reel must differ from every finished reel on at least 2 of these 4 axes, and from the last 3 finished reels on camera *and* sound.
  - **Variety never costs quality.** If the different choice would look or sound worse, pick a different axis to vary instead, never a weaker look. The three goals (clear, stunning, premium) always come first; variety is how we reach them without repeating ourselves.
  - **Applies to every reel, old and future:** every unbuilt reel of an older video goes through `/reel`, which enforces this. New videos get their identity at build time (`core/identity.py`, which is already checked for difference), plan their reel at wrap-up, and are built with `/reel`. Reels finished before this rule (chaos_pendulum, planets_gap, monty_hall) are the baseline and are not re-rendered unless the user asks.
  - **Feed row at the peek sheet:** put this reel's frame 0 beside the frame 0 (`reel/thumbnail.png` or the first frame of `*_reel.mp4`) of every finished reel, at feed size. If it reads as a sibling of any of them (same colours, same composition), change it before the draft.
- **Frame 0 is the feed thumbnail:** one striking image, readable at 200 px tall. One subject, high contrast, no clutter, and never the answer.
- **Format:** 15–35 s (the story sets the length; don't default to 20 s), 1080×1920, 60 fps. **Safe zones:** no text or key action in the top 220 px, the bottom 420 px or the right 140 px (the like and comment rail).
- **Beat:** cuts sit on a beat grid. The default is 120 BPM (beat 0.5 s, bar 2 s), so most trending sounds at 120 (or 60/240) line up. If we choose a trend, the kit measures its onsets and re-fits the cuts (the 254-not-71 lesson: measure, never estimate).
  **One export per reel (2026-12-14, cost):** `*_reel.mp4`, our own synthesized mix at −14 LUFS. Make the `*_trendsync.mp4` variant (our quiet SFX at −24 LUFS for a trend sound attached in-app from 0:00) only when the user asks for a specific trend. We never download or ship anyone else's audio.
- **Honest:** each reel has its own `verify.py` for its maths, plus the kit checks (onsets, loop, loudness). Any caveat goes in the description and the pinned comment.
- **Funnel (v2):** the reel gives its full reward; the long video is a bonus ("Full story → full video", small, after the held payoff). Never end on a new unanswered question instead of the answer. Set the Short's **Related video** to the long video. On Instagram, put the link in the bio or a story. The end text says "full video", never "link".
- **New footage only.** No reel is a cut of its long video. We may reuse a long video's *models* (a 3D globe, a slab) in new shots.

Effort: **S** ≈ half a day (Manim, assets exist) · **M** ≈ 1 day (new sim or new 3D shot) · **L** ≈ 2 days (several new 3D shots or a heavy sim).

---

## Ranked plan (23 reels; reviewed 2026-12-12)

### 1. chaos_pendulum: "1,000 pendulums, one line" · 3D · M · **viral 9**
- **Mechanic:** wait for it. 1,000 double pendulums start a billionth of a degree apart, so they look like *one* pendulum. On the drop they burst into a rainbow fan. It is not a game: the split is a jaw-dropping moment people rewatch, and that beats a guessing game here.
- **Frame 0 (thumbnail):** one bright white double pendulum mid-swing on black. A long glowing arc trails behind it, edged with a thin rainbow fringe.
- **First 3 s (review fix):** at 0.4 s a fast macro push-in on the arm shows it is not one line but a bundle of 1,000 hair-thin coloured arms; the line "1,000 pendulums. 0.000000001° apart." lands by 1.5 s. Without this, the opening is 8 s of plain swinging and people swipe.
- **On-screen line:** "1,000 pendulums. Wait for it…"
- **Clarity (what the viewer reads):** the frame-0 line names it ("THERE ARE 1,000 PENDULUMS HERE"); "started 0.000000001° apart" must be on screen by 3 s, or the split means nothing. A small sim clock (0:00 → 0:30, "real time") shows how fast it falls apart. Reveal caption at the bloom: "A billionth of a degree." Rewind caption: "Same physics, run backwards."
- **Comment bait:** "At what second did they split?" (makes people rewatch and scrub).
- **Reveal:** the first hairline split at ~9–10 s (a split that early is honest: the fan is 1,000 × 1e-9 rad wide), the full rainbow bloom by ~13 s, then ~10 s of mesmerising chaos (the part people watch on repeat). The rewind is the second payoff in the last 3 s. verify.py measures the real split and bloom times from the sim; the beats follow them, not the other way round.
- **Loop (rewind, kept on purpose):** the 1,000 trails fold back into one pendulum at 3× reverse. We keep it because un-mixing chaos is a
  second jaw-drop that rewards a rewatch ("how did it come back?"). It is also honest: the equations are time-reversible, so this is the same
  simulation run backwards. A seamless version is impossible, because chaos never returns to a single line by itself.
- **Beats:** the push-in on beat 1; tick-tock swings on beats to bar 4; the first split on the snare at bar 5 (~9–10 s); the bloom on the drop (~13 s); the rewind (26–29 s) on a reverse riser into frame 0.
- **Open question:** "Why can't anyone forecast this, or the weather?"
- **Why 9:** this kind of chaos clip already goes viral organically. It's mesmerising, needs no setup, and is honest (a real RK4 sim with ε = 1e-9 rad).
- **Built (2026-12-12), `chaos_pendulum/reel/`, 20 s.** What the measurements and the draft review changed:
  - **Timing:** the visible split comes late (1 px at sim 10.5 s, the fork at 13.77 s), so the reel is retimed. The opening plays at 2.6×, with the split on the 0:04 snare. Bullet time runs 0.27×→0.08×, and the fork lands on the 0:12 drop. The chaos plays at 1.35× until 0:18. The rewind takes 18–20 s and lands on the release from rest, so the seam is a natural turning point.
  - **Frame 0:** "THERE ARE 1,000 / PENDULUMS HERE" (the user: the first seconds must hook). The camera orbit starts at 1.5 s and opens the white pendulum into a rainbow stack.
  - **Look:** light bloom only, with a flash on the drop.
  - **Engine:** the kit's new `python` engine (numpy light buffer).

### 2. square_drill: "How is this hole square?" · 3D · M · **viral 9**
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

### 4. planets_gap: "Will they all fit?" · 3D · M · **viral 9**
- **Mechanic:** a Tetris-style packing tension, following the long video's twist. True-scale planets drop one per beat into the Earth–Moon gap (average distance, ~376,000 km surface to surface). Neptune comes last and *doesn't fit*: it jams, ~4,000 km too big. Then the Moon drifts out to its farthest point and Neptune slides in.
- **Frame 0 (thumbnail):** a huge banded Jupiter dropping into the black gap between a small blue Earth and a grey Moon.
- **On-screen line:** "Will they all fit?"
- **Clarity (what the viewer reads):** every body is labelled as it enters: "Earth", "Moon", then each planet's name on its drop. A ruler along the gap reads "Earth → Moon: 376,000 km". At the jam: "~4,000 km too wide". At the fit: "Fits, with 17,000 km to spare". At the start of the pinch-out: "…only on some nights."
- **Comment bait:** "Fit or no fit?"
- **Reveal:** Neptune jams at ~20 s (the "no fit" fake-out), the Moon drifts out over 21–25 s, and Neptune drops in at ~26 s with the true gap to spare (~17,000 km, about 4% of the row: a visible sliver, not a hairline).
- **Loop (seamless, and it shows the caveat):** after the fit, the Moon keeps orbiting and swings in towards its nearest point (time compressed).
  The gap shrinks, the row is squeezed and the planets pop upward out of frame one by one. Jupiter, first out, falls back in, which is frame 0.
  The loop *is* the "only on some nights" answer, which makes the pinned question land.
- **Beats:** 7 planets on 7 downbeats, a held breath (half a bar of silence) before Neptune, the hit on the drop.
- **Open question (pinned):** "But only on some nights. Why?"
- **Honest:** they fit only when the Moon is near its farthest point (~397,000 km surface to surface). The diameters add to ~380,000 km, and Saturn's rings are left out. All of this goes in the description, and every gap shown is to scale.
- **Why 9:** a famous claim, a tension curve, and the "some nights" twist sends viewers to the long video.

### 5. paper_fold: "Ride the paper to the Moon" · 3D · M · **viral 8**
- **Mechanic:** a fold counter on the beat while the camera rides the *top* of the stack. Each fold doubles the stack and the world drops away: desk → house → Eiffel Tower → clouds → ISS → Earth's curve → the Moon arrives.
- **Frame 0 (thumbnail):** a white sheet mid-fold on a dark desk with a sharp crease. Through the window behind it, a full Moon glows, so the goal is in the picture.
- **On-screen line:** "Guess the fold"
- **Clarity (what the viewer reads):** rule by 1.5 s: "Fold it in half. Again. Again." Two live readouts: "Fold 12" and the stack height ("40 cm" → "3.4 km" → "440,000 km"). Each landmark gets a small label as it passes ("Eiffel Tower", "ISS", "Moon"). Reveal caption: "Fold 42. The Moon."
- **Comment bait:** "Which fold reaches the Moon?" (most people guess thousands or millions)
- **Reveal (27–29 s):** fold 42 touches the Moon (0.1 mm × 2⁴² ≈ 440,000 km; fold 41 is only ~220,000 km).
- **Loop (seamless infinite zoom):** when the stack touches the Moon, the camera keeps pushing into the top sheet until its paper fills the frame.
  That sheet *is* frame 0's sheet on the desk. The top of the tower becomes the first fold, and the counter rolls from 42 to 1 as an odometer
  inside the zoom.
- **Beats:** 42 folds over 24 s. They start slow (1 per beat) and accelerate (2–4 per beat), so the doubling *feels* like the beat speeding up.
- **Open question:** "How does 0.1 mm reach the Moon in just 42 steps?" (Not "why can't you fold past 7": the long video says a student folded 12 times in 2002.)
- **Why 8:** a famous claim with a number everyone guesses wrong. We already built the long video's landmarks.

### 6. monty_hall: "Pick a door" · Manim · S · **viral 8**
- **Mechanic:** pick, then a live tally. Three doors; the viewer picks (pause to choose). One goat is shown. Then 1,000 "stay" and 1,000 "switch" contestants pour down two chutes into two jars, with cars glowing gold.
- **Frame 0 (thumbnail):** three bold doors (red, blue, green) with big numerals 1 2 3, one door ajar with a gold glow leaking out.
- **On-screen line:** "…stay or switch?" (the second half of a sentence loop)
- **Clarity (what the viewer reads):** the rules must be on screen by 3 s, because many viewers don't know the puzzle: "A car behind one door. Goats behind two." then "Host opens a goat door." The chutes and jars are labelled "STAY" and "SWITCH", with live win counts and % readouts. Reveal caption: "Switching wins 2 out of 3."
- **Comment bait:** "Stay or switch? Explain." (this sparks the famous comment war)
- **Reveal (26–28 s):** the switch jar ends at 2/3 gold and the stay jar at 1/3.
- **Loop (seamless vertical scroll + sentence loop):** the scene is a tower: doors → chutes → jars → doors again. The camera scrolls down without
  stopping. Below the jars the next three doors scroll in, which is frame 0. The last words "So…" run into "…stay or switch?".
- **Beats:** the three door rattles are three beats, the goat reveal is the snare, the contestants pour in 16ths, and the jar totals lock on the drop.
- **Open question:** "But why does opening a goat door change anything?"
- **Honest:** a real seeded simulation, with the counts shown. verify.py checks 2/3 ± 3σ.
- **Why 8:** the most-argued probability puzzle on the internet. Comment wars feed the algorithm.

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

### 13. birthday: "The birthday drum" · Manim · S · **viral 7**
- **Mechanic:** a lottery drum. Birthday balls (1–365, shown as dates) pop out of a spinning drum, one per beat, and line up. The viewer bets on which ball brings the first repeat.
- **Frame 0 (thumbnail):** a glass lottery drum full of bright date balls, with one ball mid-air reading "FEB 14".
- **On-screen line:** "First repeat at ball…?"
- **Clarity (what the viewer reads):** the drum needs its meaning by 1.5 s: "Random birthdays. When does one repeat?" A live readout "people: 17". Reveal caption with the thread: "23 people. Same birthday."
- **Comment bait:** "Your guess?" (most people say 100+)
- **Reveal (26–28 s):** ball 23 matches an earlier date. Both glow and a thread connects them.
- **Loop (seamless conveyor):** the balls land on a conveyor that drifts left the whole time. After the match glows, the conveyor speeds up and
  carries the row out of frame on the last beat. The drum never stops, and the next run's first ball is already flying (frame 0).
- **Beats:** one ball per beat; a rising "near-miss" tone when a date is within a day of another; the match lands on the drop.
- **Open question:** "Why so early? There are 365 days."
- **Honest:** one *real* seeded run whose first repeat is at 23 (23 is the median, 50.7%). The description says "one random run; half of all rooms repeat by 23."
- **Why 7:** a classic, but less visual than the top tier.
- **Built v2 (2026-12-14, `/reel fix birthday`; v1 kept as `*_v1.*`):** 16 s, hard loop. Each landing fires a fan of threads to every earlier ball (one per new pair: 1 → 21), which is the visible progress. Ball 23's threads search, one snaps gold, and the gold thread pulls both DEC 24 balls out to clink together big and gold in the middle on the drop (12.5 s, 78%). Then the 253-pair web lights up (the one-picture why): "23 people. Same birthday." + "253 pairs. A coin flip." + a quiet "Full story → full video". A C-major button hit at 15.0 s rings to the end. The open question, the chance bar, its tiny labels and the conveyor exit are gone; one big counter ("16 people") sits beside the drum.

### 14. infinite_hotel: "Full hotel. New guest." · 3D · M · **viral 7**
- **Mechanic:** a domino wave. An endless glowing corridor in which every door is lit as occupied. A bell rings, and every guest steps one door right in a wave that runs off to infinity. Room 1 goes dark: free.
- **Frame 0 (thumbnail):** an endless corridor of glowing doors running to a vanishing point. One-point perspective reads at any size.
- **On-screen line:** "…every room is full" (the second half of a sentence loop)
- **Clarity (what the viewer reads):** "every room is full" doesn't say *infinite*. Put a sign "HOTEL ∞ · NO VACANCY" over the corridor from frame 0 (it is in every frame, so the loop is safe). Room numbers on the near doors. When the bell rings: "Everyone: move one room up." Reveal caption: "Room 1 is free."
- **Comment bait:** "Where does the new guest go?"
- **Reveal (26–28 s):** room 1 is empty and the new guest walks in.
- **Loop (seamless + sentence loop):** the guest fills room 1, so every door is lit again, as at frame 0. The camera dollies exactly one door
  spacing per loop, so the corridor is identical. The last word "Still…" runs into "…every room is full".
- **Beats:** the wave moves one door per 16th; the bell lands on bar 1; the dark door lands on the drop.
- **Open question:** "And the one guest it can *never* fit?"
- **Why 7:** it's our best long video, so the reel feeds a proven funnel.
- **Built (2026-12-13), `infinite_hotel/reel/`, 20 s, Remotion 3D.** What the build changed:
  - **Look:** the first light reel (paper palette: cream walls, teal doors and runner, brass). The corridor is lit analytically (downlights, the warm spill through every doorway, wall washers, corner occlusion, haze) so it runs 330 m deep. Guests are faceless figures in bowler hats, each with a suitcase at his door; the new guest's suitcase is the amber accent until he checks in.
  - **Hook:** the elevator dings on frame 0 and the new guest steps out by 0.8 s. The sign flips NO VACANCY → VACANCY on the drop, as the visible payoff beside "Room 1 is free."
  - **Wave:** rooms 1–16 hop on 16ths from the bell at 4 s, then the front accelerates to room 10⁹ exactly on the 8 s beat (a readout counts it); "room n → room n + 1" at 8 s. The description says the maths moves everyone at once.
  - **Camera:** not one door per loop (the room numbers would jump at the seam). It pushes in through the wave, pulls back for the drop at 10 s, and returns to frame 0's pose with the same push-in speed.
  - **Sentence loop:** "Still…" lands at 17.5 s on its own row; "…every room is full" lands at 19.5 s and runs across the seam, so frame 0 shows it whole.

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

### 16. bayes_test: "You tested positive" · Manim · S · **viral 7**
- **Mechanic:** find the real one. A town of 1,000 dots scrolls past. 11 light up red ("positive"). Which one is actually sick?
- **Frame 0 (thumbnail):** a grid of white dots on navy with 11 bright red dots scattered through it.
- **First 3 s (review fix):** the reds must *pop* on beats from 0.3 s (a scan beam sweeps the town and the reds flash on as it passes), not sit still.
- **On-screen line:** "Which one is sick?"
- **Clarity (what the viewer reads):** the setup must be on screen by 3 s, or the red dots mean nothing: "1 in 1,000 people is sick. The test is 99% accurate." then "11 test positive." A small key: red = tested positive. Reveal caption: "Only 1 of 11 is sick."
- **Comment bait:** "Pick a red dot."
- **Reveal (26–28 s):** 10 reds fade to grey (false alarms). Only 1 stays.
- **Loop (seamless scroll):** the town scrolls up the whole time. The survivor scrolls off the top, and a fresh stretch of town with 11 new
  reds scrolls in (frame 0). The scroll speed and dot pattern repeat over the reel.
- **Beats:** the positives pop on 11 beats; the false alarms fade on 10 quick 16ths; the survivor lands on the drop.
- **Open question:** "A 99% test, and you're probably fine?"
- **Honest:** 1 in 1,000 sick, 99% sensitive and 99% specific: 1 true positive + ~10 false, so ≈ 9%. verify.py checks this.
- **Why 7:** personal and surprising, but a little abstract.
- **Built (2026-12-14, v2 from the start, 18 s, python light-buffer engine for real bloom on 1,000 lights):** a night skyline of exactly 1,000 windows (11 amber at frame 0, the scan flares each on 16ths). The 11 fly out into a two-row lineup ("Pick one."); 10 go grey on quarters → 8ths → 16ths; **the drop at 12.0 s (67%)**: the last one turns red, grows to the centre, shockwave, "Only 1 is sick.", then the why held to the end ("10 false alarms / 1% of 999 healthy people") on a D major landing at 16 s. Changed from the plan: no closing question (the answer is held), the reveal moved from 26–28 s to 12 s, and the loop is now an answer → bet hard cut instead of the seamless scroll.

### 17. card_shuffle: "Higher or lower?" · 3D · M · **viral 7**
- **Mechanic:** higher or lower. A 3D riffle shuffle loops. Each beat, a huge number slams in to challenge it: seconds since the Big Bang (4.4×10¹⁷), sand grains on Earth (~10¹⁸), stars (~10²²), atoms in the Earth (~1.3×10⁵⁰). Is 52! bigger?
- **Frame 0 (thumbnail):** cards mid-riffle arching in a bridge on green felt.
- **On-screen line:** "Bigger or smaller?"
- **Clarity (what the viewer reads):** by 1.5 s: "Ways to shuffle 52 cards" with a big "52!" readout. Each challenger is labelled with its name and number ("Seconds since the Big Bang: 4.4×10¹⁷"). Rule: "Is 52! bigger?" Reveal caption with the digits: "Bigger than all of them."
- **Comment bait:** "Higher or lower, round 4?"
- **Reveal (27–29 s):** the 68 digits of 52! ≈ 8.07×10⁶⁷ fill the screen.
- **Loop (seamless wipe):** the riffle never stops. On the last beat a full cascade of cards sweeps across the screen, covering the digits, and
  lands in frame 0's bridge pose.
- **Beats:** one challenger per bar, the riffle on 16ths, the digits slamming in 16ths on the drop.
- **Open question:** "So has any shuffle *ever* repeated?"
- **Honest:** we only use well-sourced estimates, cited in the description. We don't use "atoms in the galaxy" (the estimates vary too much).
- **Why 7:** satisfying riffle ASMR plus a game, but the numbers are abstract.
- **Built (2026-12-14), `card_shuffle/reel/`, 20 s, Remotion 3D.** What the build changed:
  - **20 s, not ~29.** The deck riffles once per 2 bars (split, riffle, push, bridge, cascade), five times per loop, so the seam is the cycle's own start. Each card is a bendable slab (thumb curl for the riffle, an arch for the bridge); the riffle drops 26 + 26 cards in clumps of 1-3.
  - **Rounds come fast:** one challenger per bar at 1, 3, 5, 7 s (each lights a suit pip). The digits spin from 10 s and lock 4 per 16th on the 12 s drop; "Bigger than all of them." at 14.5 s, each pip then shows its power of ten.
  - **Frame 0** carries the subject label and the gold "52!" with "Bigger or smaller?" (subject named on frame 0, not at 1.5 s).
  - **Numbers:** sand ~7.5×10¹⁸ (Univ. of Hawaii estimate) instead of "~10¹⁸"; stars ~10²³ to match the long video's verify.py.
  - **Wipe:** the stream of cards flies across the lens in a second canvas above the text, so it really covers the digits; the overlays swap behind it.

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

### 19. gravity_tunnel: "Bet on a ball" · 3D · M · **viral 7**
- **Mechanic:** bet on a lane. A cut-away Earth with three straight tunnels: through the centre, a medium chord and a short London–Paris chord. Three balls drop together, and the viewer bets which one comes out first.
- **Frame 0 (thumbnail):** a cut-away Earth with a glowing core, three tunnels and three coloured balls at their mouths.
- **On-screen line:** "Which ball wins?"
- **Clarity (what the viewer reads):** the setup must be stated by 3 s: "Tunnels through Earth. Drop a ball. No air, no friction." Lane labels with lengths ("through the centre: 12,742 km", "London–Paris: 344 km"). A live race clock. Reveal caption: "Dead heat: 42 minutes."
- **Comment bait:** "1, 2 or 3?"
- **Reveal (26–28 s):** all three pop out at the *same instant*. A photo-finish strip shows 42:12 for each.
- **Loop (seamless camera turn):** as the balls pop out, the camera orbits 180° round the Earth, so the exit side becomes frame 0's entrance view.
  The balls are momentarily at rest at the top of their swing, which is where frame 0 starts. The motion is physically the next half period.
- **Beats:** the oscillation's half-period maps to 8 bars; the mid-point (top speed) is the snare roll; the dead heat lands on the drop.
- **Open question:** "Why does every tunnel take 42 minutes?"
- **Honest:** this assumes a uniform-density Earth with no friction, stated in the description (the real Earth takes about 38 min through the centre).
- **Why 7:** a counter-intuitive tie, and the 3D assets exist.
- **Built (2026-12-13), `gravity_tunnel/reel/`, 22 s, Remotion 3D.** What the build changed:
  - **Geometry:** the Earth is cut along the great circle through London and Paris, so all three lanes lie in one face: ① London → Paris (344 km, to scale, shown in an in-place ×8 loupe), ② through the centre, ③ an 8,000 km off-centre chord. Lanes are numbered left to right. NASA Blue Marble skin, layers at PREM radii.
  - **Loop:** the full swing there and back, not a 180° camera orbit (a sliced Earth isn't symmetric, so the continents would jump). The balls fall back (the next half-period, sped up) and reach their mouths at the seam.
  - **Timing:** the race is 8 bars as planned, with half-way (top speed) at 8 s and the dead heat on the drop at 16 s. The reel is 22 s, not 28. Live speed readouts per lane; the playback speed varies (the clock stays true).
- **Rebuilt as v2 (2026-12-14, `/reel fix`), 20 s.** Graded against the satisfaction checklist: it failed 5 of 7 (one composition for 22 s, a caption payoff, no "why", a fading return swing, 8 small text items, a closing question). What changed:
  - **Bet:** coloured balls (① coral, ② cyan, ③ gold), 1.6× bigger, with big badges at their mouths for the first 4 s; the lane labels, km/h readouts, "RACE CLOCK" and ×8 are gone (lengths and speeds moved to the description).
  - **Four states:** wide (0–3.5 s) → pushed in and swung to the face, ball ② through a flaring core at top speed (8 s) → high and wide with speed streaks (a streak = the last 6 race minutes, so its length is true speed): "Longer tunnel = faster ball." → three photo-finish strips (13 s), each zoomed to its own tunnel so the balls move in lockstep toward one lime finish line.
  - **Payoff as an event (16 s, 80%):** all three touch the line in the same frame (white flash, lime bursts, "Dead heat." / "42 minutes"); the race clock freezes (a photo finish). Held 4 s; a resolving hit at 18 s; the A major chord rings to the cut (about −13 dB, above the groove).
  - **Loop:** the return swing is dropped; a hard answer → bet cut (like square_drill). v1 is kept as `*_v1.*`.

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

### 23. time_dilation: "It should die" · 3D · M · **viral 6**
- **Mechanic:** a doomed countdown. A muon is born 15 km up with a 2.2 µs life timer. At that lifetime, without relativity, it should die after ~660 m. Watch the timer and the altitude: it reaches the ground.
- **Frame 0 (thumbnail):** a bright streak falling from a dark-blue sky towards a glowing horizon.
- **On-screen line:** "It shouldn't make it"
- **Clarity (what the viewer reads):** a muon is unfamiliar: by 1.5 s, "A muon. Lives 2.2 µs." Live readouts: its own timer and the altitude. A dashed line "should die here (660 m)". Reveal caption at the beep: "Its clock runs slow."
- **Comment bait:** "Does it reach the ground?"
- **Reveal (26–28 s):** a detector beeps at sea level.
- **Loop (seamless rain):** the camera holds the whole 15 km column, and muons arrive once per reel length. As one hits the detector, the next
  is entering at the top, exactly as in frame 0. Each timer rides with its own muon, so nothing resets.
- **Beats:** the altitude marks tick on beats and the detector beep lands on the drop.
- **Open question:** "How does a particle cheat its own clock?"
- **Honest:** a population of muons with v ≈ 0.998c (γ ≈ 16). Show that many survive, not all of them.
- **Why 6:** a great story, but the hook isn't familiar.
- **Built (2026-12-13), `time_dilation/reel/`, 22 s, python engine.** What the build changed:
  - **Speed:** 99.95% c (γ ≈ 32, a typical ~3.3 GeV sea-level muon) instead of 99.8%. At γ ≈ 16 its own clock would read 3.2 µs at the ground, more than its "2.2 µs" life, which confuses a stranger. At γ ≈ 32 it reads 1.58 µs (0.7 lifetimes). The description explains why the long video's example uses ×16.
  - **Readouts:** "Earth's clock" rides with the muon, turns red at the line and counts lifetimes (22.8 at sea level). "Its own clock" is hidden until the landing; that reveal is the payoff.
  - **Camera:** a close-up at the top (the 660 m line is big), then it rides down with the muon, lands on the detector at 0:18 (the drop), pulls out to the whole column (the trail vs the tiny 660 m mark), and pushes back in to the top. The next cosmic ray hits on frame 0. The playback speed varies (the clocks stay true), so the km marks land on beats.

### 24. that-famous-solar-system… (solar_motion): "How fast are you going?" · 3D · M · **viral 7** (re-judged and approved 2026-12-13)
- **Mechanic:** redline the speedometer. A ring gauge sits around the hero subject. Each zoom-out adds one true motion, and the needle jumps on the drop: Earth's spin, then the orbit round the Sun, then the Sun's orbit round the galaxy. Then the camera rides along with the Sun, and the needle keeps *swinging* through the year. Never shows a vortex, a comet-Sun or a helix cone, not even as the "wrong" version; the viral animation isn't mentioned on screen.
- **Frame 0 (thumbnail):** a big night-side Earth (city lights, thin blue atmosphere rim) sitting *inside* a thin chrome speedometer ring, with the needle at 0 and a single red redline tick. The palette is deep navy, ice-blue and solar gold (the accent, used only for the June peak).
- **First 3 s:** a hit on frame 0 and the needle flicks off 0 at 0.3 s, reaching **1,670 km/h** with the label "Earth's spin" by 1.0 s. A whoosh pull-back starts at 1.5 s (Earth shrinks to a dot on its orbit).
- **On-screen line:** "How fast are you going?"
- **Clarity (what the viewer reads):** each step is labelled as it lands, small, at the gauge's hub: "Earth's spin · 1,670 km/h" → "Around the Sun · 107,000 km/h" → "Around the galaxy · 828,000 km/h". The labels "Earth", "Sun" and "Milky Way centre" are on the objects. When the camera rides along, a faint grid shows the galaxy's disk and a thin arc reads "solar system tilted 60°" (fact: the tilt), plus a live month ticker (JAN…DEC) beside the gauge. Reveal caption: "Fastest in June. Slowest in December."
- **Comment bait:** "What month were you born? That's your speed." (each month is a different number on the gauge).
- **Reveal (25–28 s):** the ride-along shows Earth swinging ahead of the Sun, then behind it, on its slanted orbit; the needle swings 774,000 ↔ 882,000 km/h. At JUN the ring flashes gold, at DEC it dims to ice-blue, then the caption lands. Overlays leave by 28.6 s.
- **Loop (seamless camera dive):** a fast push-in back down to Earth (with motion blur and a whoosh) lands on frame 0's exact pose; the needle sweeps down with the dive like an ignition sweep and settles at 0 as frame 0's slow push-in carries on. The camera move maps the end pose onto the start, and the kit checks position and motion at the seam.
- **Beats:** 120 BPM. The three needle jumps sit on the bar-1, bar-3 and bar-5 drops; the months tick on beats during the ride (2 per beat); the June flash lands on the main drop; the dive is a reverse riser into frame 0.
- **Open question:** "Why June? (It's the tilt.) Full video."
- **Honest:** speeds are relative to Earth's axis, the Sun and the galactic centre in turn (stated in small type). Sun ≈ 230 km/s (estimates range 220–250). Earth's 29.8 km/s orbit projects ≈ ±15 km/s onto the Sun's direction because of the ~60° tilt, so 215–245 km/s; the peak falls around 2 June (the annual modulation used in dark-matter searches, Freese et al. 1988/2013). The spin speed is at the equator ("up to"). Orbit radii are compressed on screen; we say so in the description, as the long video does.
- **Overlap check:** not the moon-path quiz (#18: no path-shape question, no Moon) and not the leaderboard (#20). "Redline the speedometer" is a new mechanic.
- **Build:** 3D. It reuses the long video's SolarMotion geometry (the 59.5° travel direction, the ecliptic normal in galactic coordinates, the compressed radii) in new shots; all footage is new.
- **Why 7:** "how fast are you really moving" is a proven feed topic, and the birthday-month speed is a fresh twist that makes people comment. It loses a point because speed zoom-outs are a familiar format.
- **Built (2026-12-13), `that-famous-solar-system-animation-is-wrong/reel/`, 22 s, python engine.** What the build changed:
  - **Length:** 22 s, not ~30: the steps land at 0.3, 3 and 6 s, the ride starts at 8.5 s (Nov 2026 → Jun 2028, one month per beat), June at 12 s, December at 15 s, and the payoff on the drop at 18 s.
  - **Numbers:** the swing comes from the vector sum: 779,000 ↔ 886,000 km/h (peak 8 Jun, low 9 Dec in the pure-rotation model; 2 Jun with the Sun's peculiar motion). The caption says only "June".
  - **Gauge:** a gear-shifting dial (0–2,000 → 0–120K → 0–1M; the needle drops back at each shift) so every step lands just under the redline; the ride's swing stays readable.
  - **Look:** one orthographic true-scale world with a log zoom. Earth from Blue Marble + Black Marble. Our own procedural Milky Way. A diagram plane for the galaxy's disk with stars streaming past at the true 48 AU per year. No vortex, no helix trail.
  - **Seam:** a quintic dive with zero braking left, so its zoom speed equals frame 0's push-in (a cubic left it 4× faster on the last frame).
- **Rebuilt v2 (2026-12-14, `/reel fix`), 17 s; v1 kept as `*_v1.*`.** v1 failed the satisfaction checklist: the 18 s payoff repeated the 12 s June picture, the year's swing was ~10 % of the dial, there were six labels under 42 px, and it ended on the dive back to "How fast are you going? 0 km/h". What changed:
  - **One year, one payoff:** the ride runs Sep → December (10 s, the low) → the calendar slows into the true peak (8 Jun) at 14.0 s on the drop. The payoff is the only gold moment (flood, shockwave, number pop, rev-limiter release) and is held 3 s to the end. The landing chord sits at 16 s, then a **hard loop** to frame 0's hit; frame 0 is unchanged.
  - **Fine gear:** at 8.5 s the dial shifts to 750K–900K, so December sits low and June pushes into the red (880K+). The digits always show the true value.
  - **One-picture why:** the ride camera looks down onto Earth's orbit with the Sun's path straight up the screen. From there Earth's June motion projects exactly along it (0.4°) and December's exactly against it (178.8°). The caption is "Fastest in June. / Earth runs with the Sun."
  - **Words:** sub-notes, "SUN'S PATH", "you are here", the orbit and disk labels and the disk guide are gone; every text item is ≥ 42 px; the dial shows only its two ends; "Full story → full video" comes in small at 15.4 s.
  - **Verified:** verify.py cross-checks the speeds against Lee, Lisanti & Safdi 2013 (JCAP), a published formula that shares no code with ours: peak within ~1 day and both speeds within 1,000 km/h.

### 25. einstein_tile: "Find where it repeats" · 3D · M · **viral 8** (planned 2026-12-13; built 2026-12-14)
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

## Loop summary
| Loop type | Reels |
|---|---|
| **Seamless** (motion continues, no visible seam) | sunflower, planets_gap, paper_fold, monty_hall, wagon_wheel, fourier_draw, fourth_dimension, coin_rotation, infinite_jar, infinite_hotel, point_nine, card_shuffle, moon path, closest planet, cicada_primes, benford, time_dilation |
| **Hidden cut** (the cut sits inside glare) | why_three (white glare) |
| **Answer → bet cut** (v2: the held answer cuts back to frame 0's question) | square_drill ("Real." → "Fake or real?"), gravity_tunnel v2 ("Dead heat." → "Which ball wins?"), solar_motion v2 ("Fastest in June." → "How fast are you going?"), bayes_test ("Only 1 is sick." → "Which one is sick?") |
| **Visible rewind, kept** | chaos_pendulum (un-mixing chaos is a second wow, and it is the same physics run backwards) |
| **Sentence loop** | monty_hall ("So… / …stay or switch?"), wagon_wheel ("Still think you know… / …which way it's spinning?"), why_three ("Never… / …change one setting"), infinite_hotel ("Still… / …every room is full") |

## Mechanic check (no two reels share one)
stop-the-knife (done) · wait-for-the-split · x-ray reveal · tune-the-dial · Tetris fit · ride-the-stack · pick-then-tally ·
perception poll · single-line draw · shell game · count-along · predict-the-number · settings toggle · lottery drum ·
domino wave · infinite zoom · find-the-real-one · higher-or-lower · A/B/C quiz · bet-on-a-lane · leaderboard race ·
rhythm game · bar-chart race · doomed countdown · redline the speedometer · snap the stencil.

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
