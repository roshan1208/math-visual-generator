# chaos_pendulum: script review

Story shape **mystery**, narration **deadpan** (override of the assigned guess_first/coach, see identity.json brief).
Voice kokoro:af_heart, rate -8%. 421 words, about 41 s of pauses: about 2.5 w/s speaking, about 2.0 overall, roughly 3:30.
All numbers checked in `verify.py` (ALL PASS): 120 deg release, 1 m arms, gap < 1 deg until 15.06 s;
mean doubling 0.50 s; single pendulum gap after 60 s 1.2e-7 deg; 1000x closer buys +3.73 s; 0.506 vs 0.506127 = 1 in 3985.

## Narration

**hook**  
Two pendulums. [0.3] Same arms. Same weights. Same drop. [0.5] One starts a billionth of a degree higher. [0.6] Watch them.

**problem** (hit: this)  
For fifteen seconds, nothing. [0.4] They move as one. [0.8] Then this. [1.2] No wind. No friction. Nobody touched them. [0.4] Same rules. A head start too small to measure. [0.6] So where did all that difference come from? [0.4] Three clues.

**clue1**  
Clue one. [0.3] Take away the second arm. Two plain pendulums, the same billionth of a degree apart. [0.6] A minute later, they're still in step. [0.4] The gap did grow. A little each swing, like coins dropped in a jar. [0.4] After a minute, it's about a ten-millionth of a degree. [0.3] Still invisible.

**clue2**  
Clue two. [0.3] The elbow. [0.4] On a double pendulum, the top arm flings the bottom one. [0.3] And the bottom one yanks the top one back. [0.5] Arrive a hair early, and the yank lands a hair harder. [0.3] Which makes you even earlier next time. [0.6] The mistake feeds itself.

**clue3**  
Clue three. [0.3] Put a ruler on the gap. [0.5] It doesn't grow by the same amount each time. [0.4] It doubles. [0.4] Twice as big. Four times. Eight. Sixteen. [0.5] On average, it doubles about every half second.

**rule** (hit: multiplies)  
Thirty doublings make about a billion. [0.6] Thirty half-seconds make fifteen seconds. [0.8] Case closed. [0.4] The gap doesn't add. [0.5] It multiplies.

**closer** (hit: four)  
So start them closer. [0.4] A thousand times closer. A trillionth of a degree. [0.5] That should buy a lot more time. [0.4] Right? [1.2] Less than four seconds. [0.6] A thousand is only about ten doublings. [0.4] And doublings come fast.

**thousand** (hit: everything)  
Now drop a thousand of them, [0.3] each one a hair from its neighbour. [0.6] For a while, a single ribbon. [0.5] Then the hairs start to double. [1.0] And everything goes its own way.

**lorenz**  
This isn't only about pendulums. [0.4] In 1961, a weather scientist named Edward Lorenz re-ran a forecast on his computer. [0.4] To save time, he typed one number short: [0.3] point five oh six, instead of point five oh six one two seven. [0.5] About one part in four thousand. [0.4] He went for coffee. [0.6] An hour later, his weather had a different sky.

**forecast**  
The air is a pendulum with billions of elbows. [0.4] Every forecast starts a little wrong: a thermometer a fraction off, a gust nobody measured. [0.5] And the error doubles. [0.4] So forecasts are good for days, [0.3] and fade out at about two weeks. [0.6] Not bad computers. [0.4] Chaos.

**finale**  
So. Two pendulums. Same arms. Same weights. Same drop. [0.5] A billionth of a degree apart. [0.6] Fifteen seconds as one. [0.4] Then strangers. [0.8] It's called chaos. [0.3] Rules simple enough to write on a napkin, [0.3] and a future you can't read. [0.8] Not because anything is random. [0.4] Because the gap multiplies.

## Scores

| # | Criterion | Score | Evidence |
|---|---|---|---|
| 1 | Hook | 5 | Two identical pendulums already swinging at frame 0, "one starts a billionth of a degree higher. Watch them." The claim of identical twins is broken on screen within 20 s. |
| 2 | Problem | 5 | "Then this. [1.2]" then the impossibility list (no wind, no friction, nobody touched them, a head start too small to measure) before any answer. |
| 3 | Example | 4 | Coins dropped in a jar (adding), an arm flinging and yanking (the elbow), a ruler on the gap, Lorenz's coffee break; the double pendulum itself is everyday enough. |
| 4 | Why, not what | 5 | Clue one is the contrast case (single pendulum: the gap adds); clue two gives the mechanism (the mistake feeds itself); clue three measures it. |
| 5 | No leaps | 4 | "Doubling" is shown (x2, x4, x8, x16) before the 30-doublings arithmetic; the jump from pendulum to atmosphere is bridged by "billions of elbows". |
| 6 | Tension | 5 | "So start them closer... a thousand times closer... Right? [1.2] Less than four seconds." is the false victory and turn. |
| 7 | Payoff | 5 | "The gap doesn't add. It multiplies." answers "where did all that difference come from?" with the 30-doublings = 15 s arithmetic proving it. |
| 8 | Ending | 5 | Repeats the opening line by line ("Two pendulums. Same arms...") now ending in "Then strangers", names chaos only after it's understood, final picture: rules on a napkin, a future you can't read. |
| 9 | Language | 4 | Short deadpan lines, one number per sentence, no banned words; overall pace sits at the low end (2.0 w/s) by design for the pauses. |
| 10 | Shape & style | 5 | Mystery: strange observation, "Three clues", "Clue one/two/three", "Case closed". Deadpan: fragments, understatement ("Not bad computers. Chaos."). |

Approved by user: 2026-12-08
