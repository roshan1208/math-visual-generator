# rearrange_sum: script review

Identity: race / deadpan, kokoro:af_heart, plum + felt, Bodoni MT / Franklin Gothic Medium, verdana_box_caps, wipe_up,
camera kinetic, hits ring, steady music (YouTube Audio Library - Thunderstorm). Changed from the assignment: hits
flash→ring, camera locked→kinetic, trailer poster→under; the assigned set was TOO CLOSE to why_three/chaos_pendulum, and
ring+kinetic was the only fix that passed (see identity.json brief.note). `identity.py check`: IDENTITY OK.
~860 words, est. 6:15–6:45. `verify.py`: ALL PASS (23 checks). `ai_phrases.py`: PASS (0 hard, 0 warnings).
Infinite sums ep 2 (ep 1 = point_nine, named in the last line + end screen).

## Our angle (the topic is crowded)
Most videos show the rearranged sum on a blackboard and say "Riemann". Ours is a **race**: two racers, one list of moves,
different finish lines, so the claim is *seen*, not computed. Then three new things most versions skip:
1. **Why exactly half**, as a picture: in racer two's groups of three, each forward move loses half of itself to the
   move after it; what's left is racer one's trip shrunk to half (exact, checked).
2. **Why it can happen at all**: two piles (forward, backward) that each grow forever. A tug of war between two
   endless piles, where order picks the winner. This also says when you're safe (point nine nine nine, three plus five).
3. **Second layer, real world**: salt. The pull/push sum on one ion in a salt crystal is the same kind of sum: counted
   in growing cubes it settles near 1.75 (the Madelung constant); counted in growing balls it never settles
   (our numerics swing between about −11 and +13; Borwein, Borwein & Taylor 1985 proved it diverges).

## Central visual device (new to the channel)
**The felt race track**: two (later many) lanes on a plum felt table; each racer is a glowing puck that hops: forward hops
arc *above* the lane, backward hops arc *below*, so every lane leaves a visible stitch pattern of its order. Same moves
= same set of arcs, rearranged. A pink flag marks where each lane settles (accent = finish/answer only). Act 2 turns the
moves into **two endless coils of rope** (forward pile, backward pile) pulling a knot = the racer's position; salt is a
3D ion grid (real photo of cubic salt grains first, then 3D), counted shell by shell as a growing cube vs a growing ball.
Not used before: Benford's token walk was one token on a ruler with no arcs, no lanes, no race.
Colours: forward = LIME, backward = ICE, finish/answer = pink accent, everything else INK/DIM.

## Narration

**cold**  (hit: *trick*)
> Add the same numbers in a different order, and you get a different answer. [0.5] No trick.

**belief**
> That should be impossible. Three plus five is eight. Five plus three is eight. [0.3] You've trusted that since you were six. [0.4] A grain of salt breaks that rule. We'll get to salt.

**race**
> So, a race. Two racers, one list of moves. [0.3] Forward one. Back a half. Forward a third. Back a quarter. On forever, each move a little shorter. [0.4] Racer one goes in that order. [0.3] Racer two uses the same moves in a new order. One forward, two back.

**finish**  (hit: *half*)
> Racer one settles just short of seven tenths. [0.4] Racer two settles at exactly half that.

**doubt**
> So which racer cheated? [1.2] Neither. Every move racer one makes, racer two makes too. [0.3] Nothing left out. Nothing used twice. [0.5] Only the order changed.

**racer_one**
> Slow racer one down. [0.3] Forward one. Back a half, to point five. Forward a third, to point eight three. Back a quarter, to point five eight. [0.4] It overshoots, comes back, and overshoots a little less. [0.3] The swings shrink, and it closes in on one spot. [0.5] Point six nine three.

**racer_two**
> Racer two, slowly. Forward one, back a half, back a quarter. [0.3] It uses up the backward moves twice as fast. [0.3] But both lists go on forever, so it never runs out. [0.4] It closes in on point three four seven.

**proof**  (hit: *distance*)
> Why exactly half? [0.6] Cut racer two's moves into groups of three. One forward, two back. [0.3] First group: forward one, back a half. Together, a half forward. Then back a quarter. [0.4] Next group: forward a third, back a sixth. Together, a sixth. Then back an eighth. [0.4] Each forward move loses exactly half of itself to the move after it. [0.5] What's left is a half, back a quarter, a sixth, back an eighth. [0.6] That's racer one's trip, [0.3] with every move cut in half. [0.8] Same list. Half the distance.

**turn**
> So one shuffle cut the finish in half. [0.4] Could another shuffle do more? [1.0]

**recipe**
> Pick a finish line. Any one. Say, two. [0.4] Here's a recipe. Take forward moves, in order, until you pass two. [0.3] Then backward moves, until you drop below it. [0.3] Then forward again. [0.4] Every crossing uses smaller moves, so every miss is smaller. [0.5] It closes in on two. [0.6] Minus one? Start with backward moves. [0.3] It lands on minus one. [0.4] Pi? It lands on pi.

**riemann**  (hit: *anything*)
> One list of moves, and any finish line you name. [0.4] With the right shuffle, it can total anything.

**million**
> Even a million. [0.3] It would need more moves than there are atoms in the universe. [0.4] But the moves never run out. [0.6] And that's the strange part. [0.3] Why don't they?

**piles**
> Split the moves into two piles. Forward moves here. Backward moves there. [0.4] Stack the forward pile. One, a third, a fifth, a seventh. [0.3] The pieces shrink, but the stack never stops growing. [0.3] It passes two after eight pieces. Three after fifty-seven. [0.4] Ten takes about sixty-eight million. [0.3] Slow. But it never stops. [0.5] The backward pile never stops either.

**fight**  (hit: *fight*)
> So this isn't one small sum. It's two endless piles, pulling against each other. [0.5] The order decides who's ahead, and for how long. [0.4] Lead with forward moves, and you finish high. Lead with backward moves, and you finish low. [0.6] A shuffle doesn't change the numbers. [0.3] It picks the winner of the fight. [0.6] Bernhard Riemann proved it in the 1850s. Any sum built from two endless piles like these can be shuffled to any total.

**safe**
> Does that break point nine nine nine? [0.8] No. It's nine tenths, plus nine hundredths, plus nine thousandths. [0.3] All forward moves, and they stack up to exactly one. One pile, and it stops growing. [0.4] When the piles stop growing, every shuffle lands in the same place. [0.3] So does any list that ends, like three plus five. [0.5] Trouble needs two endless piles.

**salt**
> Which brings us to salt. [0.3] A grain of salt is a grid of two kinds of atoms, taking turns. [0.3] Opposite charges pull. Matching charges push. [0.4] Pick one atom. Its six nearest neighbours pull on it. The next twelve push. The next eight pull. [0.4] The farther away an atom is, the weaker its pull or push, like our shrinking moves. [0.4] A grain holds about a billion billion atoms, so physicists treat the grid as endless. [0.4] Pulls count forward, pushes count back. Two endless piles.

**salt_order**
> Count the atoms in growing cubes, the shape salt crystals grow in, and the total settles near one point seven five. That number sets how strongly salt holds together. [0.6] Count them in growing balls, and the total swings wildly. It never settles at all. [0.6] The same atoms, counted in a different order. [0.4] So physicists can't just add them up. Since 1921, they've used a careful way of counting, so everyone gets the same answer.

**ending**
> Back to the race. [0.3] One list of moves. Racer one, point six nine three. Racer two, half that. [0.4] The right shuffle, any finish at all. [0.6] For numbers that stop, order never matters. [0.4] For endless sums, the order is the answer. [1.6] And point nine nine nine is still exactly one. The last video shows why.

## Gate scores

| # | Criterion | Score | Evidence |
|---|---|---|---|
| 1 | Hook | 5 | First sentence is the title claim; pucks already racing at frame 0; "No trick." lands the music; nothing repeated before 0:45. |
| 2 | Problem | 4 | 3 + 5 = 5 + 3 makes it feel impossible; "which racer cheated? [1.2] Neither." lists why (nothing left out, nothing used twice). Short, on purpose: the race result already proves the problem. |
| 3 | Example | 5 | Two racers on one track; positions 1, 0.5, 0.83, 0.58; ropes in a tug of war; salt crystals as real cubes. |
| 4 | Why, not what | 5 | "Why exactly half?" gets a grouping proof; "why don't they run out?" gets the two endless piles; "safe" contrasts with finite piles. |
| 5 | No leaps | 4 | Piles come after the recipe, as the answer to "why don't they run out?" (open loop, paid 30 s later). The proof's groups of three need the tiles on screen as she says them. |
| 6 | Tension | 4 | "Which racer cheated?", "Could another shuffle do more?", "Even a million… Why don't they?", "Does that break point nine nine nine?". |
| 7 | Payoff | 5 | "Same list. Half the distance." proves the hook; "For endless sums, the order is the answer." pays the title in 8 words. |
| 8 | Ending | 5 | Back on the same felt track and racers (seamless loop to frame 0); recap in one line each; one pointer line to point_nine after a 1.6 s hold. |
| 9 | Language | 4 | Short sentences, no banned words, one number each; deadpan understatement ("Slow. But it never stops."). Two salt sentences run 15–17 words. Pace is checked after narration. |
| 10 | Shape & style | 5 | race: two racers, then a third with a recipe, then many lanes. deadpan: flat statements, the absurd said plainly ("A grain of salt breaks that rule. We'll get to salt."). |
| 11 | Gripping | 4 | Open loop at ~0:18 (salt) paid in Act 2; turns at ~0:45 (finish), 1:44 (proof), 2:25 (any total), 3:24 (piles), 4:22 (safe), 4:52 (salt). Risk: racer_one is a slow replay; the scene must show the shrinking swings, not repeat the race. |
| 12 | Everyone-to-the-end | 4 | One big idea after the payoff (two endless piles); one named scientist (Riemann); caveats are single lines. Salt is the hardest stretch; "Pulls count forward, pushes count back" bridges it to the race. |
| 13 | Satisfaction | 4 | Bet in the first 15 s; promise shown by ~0:40 (racer two's flag visibly at half before the voice names it, ~0:44); the biggest picture is the rope fight (55–60%) then salt balls swinging; ending lands on a line, not a teaser. |
| 14 | Easy to follow | 4 | Opens on the racers; fresh-eyes check done (below), 8 of 12 points fixed, 4 justified. |
| 15 | Opening gate | 4 | See output below. 1 claim at 0:00 ✓. 1b "impossible… 3 + 5" 0:07–0:16 ✓. 2 hero (racing pucks) at 0:00 ✓. 3 proof underway by 0:30 (racers hopping from 0:24, the list read as they hop) ✓. 4 promise shown by 0:40 on screen (flags), spoken ~0:44 (one-word late; justified: the picture leads the voice). 5 second layer: "Could another shuffle do more?" ~2:25, recipe ~2:32 (estimate; chat B checks against real timing and trims if past 2:30). |

### opening_check.py
```
== rearrange_sum: Same numbers, different order, different answer   [script.json @ 2.4 w/s (estimate)]
  0:00.0  Add the same numbers in a different order, and you get a different answer.
  0:06.3  No trick.
  0:07.2  That should be impossible.
  0:08.8  Three plus five is eight.
  0:10.9  Five plus three is eight.
  0:13.3  You've trusted that since you were six.
  0:16.6  A grain of salt breaks that rule.
  0:19.5  We'll get to salt.
  0:21.2  So, a race.
  0:22.5  Two racers, one list of moves.
  0:25.3  Forward one.
  0:26.1  Back a half.
  0:27.3  Forward a third.
  0:28.6  Back a quarter.
  0:29.8  On forever, each move a little shorter.
  0:33.1  Racer one goes in that order.
  0:35.9  Racer two uses the same moves in a new order.
  0:40.1  One forward, two back.
  0:41.8  Racer one settles just short of seven tenths.
```

### Fresh-eyes check (haiku, narration + picture lines only)
Fixed: "every move is the same size" contradicted the shrinking moves (now "Only the order changed"); "A grain of salt
doesn't" dangled (now "breaks that rule"); racer two's order now said aloud; "reaches" → "uses up"; groups of three now
explicit (forward + first back combine, then the second back); "a sum like this" now defined in `fight` (two endless
piles, Riemann); point nine nine nine now spoken as nine tenths + nine hundredths…; salt now says why it's our race
(weaker with distance like the shrinking moves, pulls forward, pushes back); 1.75 now says what it sets; racer_two trimmed
(it repeated the race).
Justified: "atoms in the universe" (a deadpan scale line, verified: 10^868,588 moves vs 10^80 atoms, and it opens the
"why don't they run out?" question); "68 million" (the counter on screen ticks to it); 1921 method left unnamed (fewer
names; it's one line); "the last video" is the allowed one-line pointer to a published video.
Liked most: "Pi? It lands on pi."

Facts: every spoken number is checked in `verify.py` (exact Fractions for the halving proof; numerics for the limits, the
recipe, the pile counts and the salt cube/ball sums). Hedged: "about a billion billion atoms" (0.3 mm grain ≈ 1.2×10¹⁸),
"near one point seven five" (Madelung constant 1.7476), Riemann "in the 1850s" (Habilitationsschrift 1853–54, published 1868).
