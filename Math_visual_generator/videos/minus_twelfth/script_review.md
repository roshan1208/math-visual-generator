# minus_twelfth: script review

Infinite sums ep 2 (ep 1 = point_nine; named in the last line + end screen). rearrange_sum is folded in as Act 2
(user decision 2026-12-24: "amazing narration and best visual").
Identity: mystery / awe, kokoro:am_michael, mono_red + mottled, Century Gothic, georgia_soft captions, dip transitions,
camera scale_journey, hits flash, opening 4 (a counter racing upward from frame 0, stopping on the shocking number),
ending 1 (pull out to the whole picture), steady music (YouTube Audio Library - Thunderstorm). Changed from the
assignment: music (a Christmas carol → Thunderstorm), camera locked → scale_journey (the only camera that passes the
gate). `identity.py check`: IDENTITY OK. ~1,000 words, est. 7:15–7:50. `verify.py`: ALL PASS. `ai_phrases.py`: PASS (0/0).

## Our angle (the topic is crowded)
Most videos either sell the claim (the famous three-step proof) or wave it away ("divergent, analytic continuation").
Ours does both honestly, as a mystery with a verdict for each side:
1. **Act 1, the case for TRUE:** the famous proof, fair and step by step (lamp = ½, slid copy = ¼, subtract → −1/12).
2. **The catch:** the same moves prove 0 = 1. The viewer's own objection ("you can't take infinity away") is said aloud and
   becomes the reveal. As a sum, it's infinite. FALSE wins round one.
3. **Act 2, bigger version (folded rearrange_sum):** even a sum that *does* settle changes when shuffled: the racer
   (0.693 → 0.347, then any finish line, Riemann). Endless sums don't obey shopping-list rules.
4. **Act 3, the case for TRUE comes back:** fog over the road of numbers. Any smooth fog: the total follows a growing curve,
   and sits *exactly* 1/12 below it, every fog (checked numerically for three fog shapes: −0.08333 each). −1/12 is the
   sum's fingerprint, not its value. This is the honest mathematics behind it (smoothed sums / Euler–Maclaurin), and almost
   no popular video shows it as a picture.
5. **Real world:** the same peel-off, with cubes (1/120), sets the Casimir pull between metal plates: predicted 1948,
   measured 1997.
6. **Ending:** "Whichever you picked, you're half right" (planted at 0:25) is paid: as a sum false; as a fingerprint true.

## Central visual device (new to the channel)
**The road of numbers**: one endless 3D road of glowing number tiles (1, 2, 3, …) running to a horizon. It is the
anchor of every act and the camera's scale_journey: it opens under the racing counter; in Act 1 rows of tiles lift off it,
stack, slide one place and subtract column by column; in Act 2 it becomes the racetrack (forward hops arc above, backward
below); in Act 3 fog rolls over the same road, far tiles dim, and a graph beside it shows the total hugging its curve with a
fixed red gap; the ending pulls up above the whole road (lamp, racers, fog in one frame). mono_red: the single red accent
always means −1/12 (or the leftover); everything else is warm greys. 3D/real objects: a real desk lamp (step one), two
metal plates with standing waves (Casimir), and an old letter (an illustration, not a copy of Ramanujan's letter).
Checked: no earlier video uses a tile road or fog device (sunlight_age only uses the word "foggy").

## Narration

**cold**  (hit: *twelfth*)
> One plus two plus three plus four, and on, forever. [0.4] Add them all, and the famous answer is [0.6] minus one twelfth.

**impossible**
> Every number you add is positive. The total climbs past a million, past anything you can name. [0.4] And it lands below zero?

**stakes**
> A famous proof gets there in three steps. [0.4] So, true or false? Pick one. [1.0] Whichever you picked, you're half right.

**lamp**
> Step one is a lamp. [0.3] Switch it on, off, on, off, forever. On is one, off is zero. [0.3] One, minus one, plus one, minus one. [0.4] After forever, is the lamp on or off? [1.0] The proof says: it's on half the time. Call it one half.

**slide**
> Step two. One minus two plus three minus four. [0.3] Write it twice, and slide the lower copy over by one place. [0.4] Now add the columns. One. Minus one. Plus one. Minus one. [0.4] It's the lamp again, worth a half. [0.3] So two copies make a half, and one copy is worth a quarter.

**subtract**  (hit: *twelfth*)
> Step three. All the counting numbers on top. Call that the sum. The quarter sum underneath. Subtract, column by column. [0.4] Zero. Four. Zero. Eight. Zero. Twelve. [0.4] Four, eight, twelve. That's four times the very sum we want. [0.5] So the sum, minus a quarter, is four times the sum. [0.4] Then minus a quarter is three times the sum. [0.4] Divide by three, [0.8] and out comes minus one twelfth.

**suspect**
> Three steps, each one fair. [0.5] So where's the catch? [1.2] Try the same moves on a sum nobody argues about.

**zero_one**  (hit: *Zero*)
> One plus one plus one, forever. Call it T. [0.4] Slide a copy over by one place, just like step two. [0.3] Top row: T. Bottom row: a one, then all of T. [0.4] So T is one plus T. [0.4] Take T away from both sides. [0.8] Zero equals one.

**broken**
> You might object: T is infinite. You can't just take it away. [0.4] Exactly. [0.4] And step three did the same thing, with a sum that's also infinite. [0.5] These moves work for lists that end. [0.3] On a list that never settles, they aren't adding. They're inventing. [0.6] And one plus two plus three never settles. [0.4] As a sum, it's infinite.

**turn**
> But surely the rules hold for a sum that does settle? [1.0] Watch.

**race**
> One, minus a half, plus a third, minus a quarter, on forever. [0.4] Picture each number as a move. Forward one. Back a half. Forward a third. [0.4] A racer making those moves zigzags. One. Point five. Point eight three. Point five eight. [0.4] The swings shrink, and it settles here. [0.4] Point six nine three.

**shuffle**  (hit: *half*)
> Now give a second racer the very same moves, in a new order. One forward, two back. [0.4] Nothing left out. Nothing used twice. [0.8] It settles at point three four seven. [0.4] Exactly half.

**why_half**
> Here's why. [0.3] Pair each forward move with the backward move right after it. Forward one, back a half: a half is left. Forward a third, back a sixth: a sixth is left. [0.4] Every forward move loses exactly half of itself. [0.4] So the whole trip shrinks to half size. Half of point six nine three.

**riemann**
> And it gets stranger. Want the racer to finish at two? [0.3] Take forward moves until it passes two. Then backward moves until it drops below. Then forward again. [0.4] The moves keep shrinking, so the misses shrink, and it closes in on two. [0.5] Minus one works the same way. So does pi. [0.6] Bernhard Riemann proved this in the 1850s. [0.3] The forward moves alone add up to infinity. So do the backward ones. [0.4] Two infinities, pulling against each other, and the order decides who wins.

**lesson**
> So an endless sum isn't a very long addition. [0.4] Every rule you trust for a shopping list has to be earned again, one sum at a time.

**doubt**
> So is minus one twelfth just a mistake? [1.0] In 1913, a young clerk in India mailed it to a professor in Cambridge, and warned he'd be taken for a madman. [0.5] The professor took him seriously. [0.4] Today it shows up in physics books, and a cousin of it in a real experiment. [0.5] Something real is hiding in there. Here's how to find it, honestly.

**road**  (hit: *twelfth*)
> Lay the numbers out as a road of tiles. One, two, three, running to the horizon. [0.4] Now roll in some fog. Near tiles count fully. Farther tiles fade, a little more with every step, until the far ones count for almost nothing. [0.5] With fog, the total stops at a real number. [0.4] Thin the fog, and the total grows. Thinner, and it grows faster. No fog at all, and it's infinite again. [0.5] But the growth follows a simple curve. [0.4] Watch the gap between the total and the curve. [1.0] It never changes. [1.2] The total always sits exactly one twelfth below it. [0.6] Minus one twelfth.

**any_fog**
> Try a different fog. One that fades evenly. One that lingers, then drops. One that fades slowly. [0.4] The curve changes every time. [0.4] The leftover never does. [0.8] Minus one twelfth. [0.3] Every fog. Every time. [0.6] As long as the fog fades smoothly, the sum leaves the same mark.

**fingerprint**
> That's what the clerk saw. [0.3] One plus two plus three is not minus one twelfth. [0.4] Minus one twelfth is what's left when you peel the infinity away. [0.4] Like a fingerprint: a mark left behind, that belongs to this sum alone.

**plates**
> And physics measures marks like this. [0.4] Between two metal plates, held much closer than a hair's width, empty space hums with waves. [0.3] Add up the energy of every wave, and you get an infinite sum. [0.4] Peel the infinity away with the same fog trick, and a tiny number is left, built from one over a hundred and twenty. [0.4] It predicts a real pull between the plates. [0.4] Predicted in 1948. [0.3] Measured in 1997.

**ending**
> So, true or false? [0.8] As a sum, false. It climbs forever, past every number. [0.5] But under that infinity sits one number that never changes, whatever fog you use. [0.6] If you picked true, you were half right. If you picked false, so were you. [1.0] The sum is infinite. Its fingerprint is minus one twelfth. [1.6] And point nine nine nine, from the last video? No fog needed. That one really is one.

## Gate scores

| # | Criterion | Score | Evidence |
|---|---|---|---|
| 1 | Hook | 5 | First sentence is the claim; the counter races from frame 0 and lands on −1/12 at ~0:08; nothing repeated before 0:45. |
| 2 | Problem | 5 | "Every number you add is positive… And it lands below zero?" then the TRUE/FALSE bet and a [1.0] pause. |
| 3 | Example | 5 | A lamp flicking forever; sliding a row of tiles; a racer; fog over a road; metal plates. |
| 4 | Why, not what | 5 | Why the proof fails (the same moves give 0 = 1; you can't take an infinity away); why a shuffle halves (pairs lose half); where −1/12 really comes from (the gap under the fog curve). |
| 5 | No leaps | 4 | The algebra is now one line at a time (sum − ¼ = 4·sum → −¼ = 3·sum → ÷3). The fog graph must show total and curve together with the gap marked as she says it. |
| 6 | Tension | 5 | TRUE/FALSE bet; "where's the catch?"; 0 = 1; "surely the rules hold for a sum that settles?"; "just a mistake?"; the clerk's letter. |
| 7 | Payoff | 5 | "The total always sits exactly one twelfth below it." Then the fingerprint line answers the bet. |
| 8 | Ending | 5 | Pull out over the whole road; "The sum is infinite. Its fingerprint is minus one twelfth." (10 words), hold 1.6 s, then one pointer line to point_nine. |
| 9 | Language | 4 | Short sentences, no banned words; awe pauses on the big moments. A few lines run 15–18 words (plates, doubt). Pace is checked after narration. |
| 10 | Shape & style | 5 | mystery: the suspect steps, the clue (0 = 1), a second suspect (shuffling), the real culprit (infinity), the hidden truth (fingerprint). awe: [1.0]–[1.4] holds on "It never changes." |
| 11 | Gripping | 4 | Open loop at ~0:25 ("half right") paid in the last 30 s; a turn every ~30–40 s; Act 2 raises the stakes (even settled sums break), Act 3 flips the verdict. Risk: 7:30+ is long; every section has a new picture. |
| 12 | Everyone-to-the-end | 4 | One big idea after the payoff (the plates); two named people (Riemann; Ramanujan unnamed as "a young clerk"); caveats one line. |
| 13 | Satisfaction | 5 | Bet in 25 s; promise shown at 0:08 (−1/12 on the counter); the biggest picture (fog + constant gap) at ~68–74% of runtime, music full there; ending lands on the bet. |
| 14 | Easy to follow | 4 | Fresh-eyes check run (haiku): 9 of 14 points fixed, 5 kept on purpose (see below). |
| 15 | Opening gate | 4 | 1 claim at 0:00 ✓; 1b positive numbers → below zero, 0:10–0:20 ✓; 2 hero (counter + tile road, moving) at 0:00 ✓; 3 proof underway: counter racing from 0:00, step one at ~0:31 (estimate; trim `impossible` if real timing is late); 4 promise shown at ~0:08 ✓; 5 second layer: "surely the rules hold for a sum that settles?" at ~2:37–2:47 (estimate). The debunk of the proof (a common misconception) runs from ~1:58, so the video changes gear before 2:30. Chat B checks real timing and trims `broken`/`subtract` if the turn lands past 2:35. |

### opening_check.py
```
== minus_twelfth: Does 1 + 2 + 3 + ... = -1/12?   [script.json @ 2.4 w/s (estimate)]
  0:00.0  One plus two plus three plus four, and on, forever.
  0:04.6  Add them all, and the famous answer is
  0:08.5  minus one twelfth.
  0:09.8  Every number you add is positive.
  0:12.2  The total climbs past a million, past anything you can name.
  0:17.2  And it lands below zero?
  0:19.3  A famous proof gets there in three steps.
  0:23.0  So, true or false?
  0:24.7  Pick one.
  0:26.5  Whichever you picked, you're half right.
  0:29.0  Step one is a lamp.
  0:31.4  Switch it on, off, on, off, forever.
  0:34.3  On is one, off is zero.
  0:37.1  One, minus one, plus one, minus one.
  0:40.5  After forever, is the lamp on or off?
  0:44.8  The proof says: it's on half the time.
```

### Fresh-eyes check (haiku, narration + picture lines only)
Fixed: the lamp's ½ now has the proof's own reason ("it's on half the time"); slide says "the lamp again, worth a half";
the algebra is one step at a time; the child's objection "you can't subtract infinity" is now said aloud and becomes the
reveal; the racer's positions 1, .5, .83, .58 are spoken; why_half ends on "half of point six nine three"; Riemann's recipe
is spoken step by step (how a shuffle steers the racer); the fog section now says what "the curve" is and points at the
gap ("Watch the gap… It never changes"); fingerprint explained; plates now say why there's a sum (add up every wave's
energy, peel off the infinity with the same fog trick); ending names point_nine as "the last video".
Kept on purpose: disbelief at the cold claim (it's the hook); "half right" sounds odd at 0:25 (open loop, paid at the end);
the lamp's ½ feels made up (that is the proof's flaw, exposed at 2:00); "cubes" now dropped from the narration (only 1/120
remains); "hair's width" is a common phrase.
The child would comment: yes ("Loved the racer zigzag…").

Facts: every number is in `verify.py` (exact Fractions for the proof's algebra and the halving; numerics for the
racer, the recipe, three fog shapes, and the cubes' 1/120 via mpmath). Sourced, not computed: Ramanujan's 1913 letter to
Hardy ("lunatic asylum" line, paraphrased as "taken for a madman"); Hardy took him seriously (brought him to Cambridge
1914); Riemann's theorem (1850s); Casimir 1948, Lamoreaux 1997; −1/12 printed in string-theory textbooks. Hedged: "a
cousin of it in a real experiment" (the plates use the cubes' 1/120, not −1/12 itself).


Approved by user: 2026-12-24
