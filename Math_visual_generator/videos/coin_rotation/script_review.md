# coin_rotation: script review

Story: race · Narration: curious_friend · Voice: kokoro:am_michael (rate -8%; user switched from af_heart after the 480p draft) · ~5:30 estimated (697 words,
19 sections, ~46 s of pauses + gaps, ~2.1 w/s overall). Act 1 (0:00 to ~3:45): the 1982 SAT question, answer 4
(not 3) by ~0:15, then the race of two equal coins (road vs loop: 1 vs 2 turns), why (chair walk + centre's path),
back to the SAT (3 + 1 = 4), the rule, the turn ("Not quite": inside the ring, 2). Act 2 (~3:45 to ~5:30): the Earth is
a coin on a loop: 365 days, about 366 spins against the stars; seen from your window (stars rise ~4 min earlier);
the Moon is all loop; callback to the small coin.

Story shape fit: `race` is played literally. Two lanes on the felt, two coins leave the start together, a turn
scoreboard per lane. Later races: big coin 3x (edge 3 vs table 4), outside vs inside (4 vs 2), and day vs star-spin (365 vs 366).

Central device (new): **north stamps.** A brass compass "N" is inlaid at the top of the felt table, and every coin
carries a painted arrow. Each time a rolling coin's arrow points north, it presses a faint ghost stamp of itself
onto the felt, so turns are counted as a trail of stamps and nobody has to count spins by eye. The race lanes show
stamps side by side (road: 1 stamp, loop: 2). In Act 2 the "N" is replaced by a distant star, and the Earth's stamps
around the Sun are the star-spins. Colour roles: amber = the rolling coin and its stamps (accent), ice = the fixed
coin / Sun-side counts ("edge" turns), lime = the extra "+1" loop turn. Rose is held back for "wrong" (the SAT's 3).
Camera (scale_journey): opens on an extreme close-up of the coin's arrow and milled rim (opening 3), pulls out to
the table; in Act 2 one continuous pull-out from the table through the window to the Sun and the Earth's orbit.
Ending (callback, 2): back on the felt, the small coin finishes its 4-stamp lap beside a 366-stamp ring of the Earth.

## Narration

**hook**: A real test question. [0.3] A small coin rolls around a big coin, three times as wide. [0.4] How many times does the small coin turn? [1.0]

**wrong**: Most people say three. So did the people who wrote the test: the SAT, in May of nineteen eighty-two. [0.3] But three was wrong. The real answer is four. [0.4] Four wasn't even one of the choices.

**students**: Three students noticed, and wrote in. About three hundred thousand tests had to be scored again. [0.4] So where does that extra turn come from? And by the end, you'll see you've done it too. About three hundred sixty-six times this year.

**race**: Let's make it a race, with two coins the same size. [0.3] Coin one rolls along a straight road. Coin two rolls around a twin coin, glued to the table. [0.4] Both roll the same distance: exactly once around the twin's edge.

**bet**: Coin one finishes, and it has turned once. Its whole edge touched the road, one time. [0.4] Coin two travels the same distance, with the same edge. So it turns once too. [0.4] Right? [1.2]

**run**: Watch the arrow. [0.4] Halfway round, it's already pointing up again. One full turn. [0.6] And at the finish line, it has turned twice.

**problem**: That feels like cheating. Nothing slipped. Every bit of edge touched the twin exactly once. [0.4] So where did a whole extra turn come from? [1.2]

**chair**: Try it with your own body. Walk in a circle around a chair, always facing the chair. [0.4] You never turned your head. But on the way round, you faced every wall in the room. [0.3] Left, back, right, front. [0.4] Walking around the chair turned you, once.

**both**: The coin does both at the same time. Rolling turns it once, just like on the road. [0.3] Going around the loop turns it once more, just like you and the chair. [0.5] One plus one. Two.

**centre**: Still not convinced? [0.5] Then follow the coin's centre, not its edge. [0.4] The centre never touches the twin. It rides on a circle twice as wide. [0.3] Twice the trip, twice the turns. On the straight road, the centre's trip is the same as the edge's. That's the whole difference.

**sat**: Now, back to the test. The big coin is three times as wide. [0.4] Rolling along its edge gives three turns. That's the answer the test wanted. [0.4] But the trip around adds one more. [0.8] Four.

**rule**: It works for any two coins. Count how many small edges fit around the big one, then add one. [0.3] The plus one is the loop itself. It has a name: the coin rotation paradox.

**inside**: So the loop always adds a turn. [0.3] Right? [0.6] Not quite. Roll the same coin inside a ring that size instead. [1.0] Now the loop turns it the other way. Three, take away one. [0.4] Two. Same coin, same edge, four outside and two inside.

**earth**: Now a question that sounds too easy. How many times does the Earth spin in a year? [1.2] Three hundred sixty-five, surely. One spin a day.

**roll**: But the Earth is a coin on a loop. It travels around the Sun, spinning the same way it goes. [0.4] A day is one spin measured against the Sun. And the Sun is the coin in the middle.

**stars**: So measure against the distant stars instead, like the table under the coins. [0.6] In one year, the Earth spins about three hundred sixty-six times. [0.4] One more turn than days, every single year.

**window**: You can see that turn from your window. A spin against the stars takes about four minutes less than a day. [0.4] So each star rises about four minutes earlier every night. [0.4] After a year, those minutes add up to one whole day. One whole extra spin.

**moon**: And the Moon goes round the Earth like you round the chair, always showing us the same face. [0.4] Against the Earth, it never turns. [0.3] Against the stars, it turns once a month. That one turn is all loop.

**finale**: So, back to the small coin. The test counted the edge it rolled over: three. [0.4] The students counted what you'd see from the table: four. [0.6] Your calendar says three hundred sixty-five. The stars say three hundred sixty-six. [0.6] There's always one more turn. The loop gives it to you, for free.

## Facts
`verify.py`: 17/17 PASS. Turns come from a no-slip rolling simulation (not the formula): equal coins 2, ratio 3 → 4
(edge alone 3), inside the ring 2 (backwards), any ratio k → k+1. Earth: 365.2422 days → 366.24 star-spins; star day
86,164 s (23 h 56 m), about 3.9 min shorter; the shortfall adds to one day per year. SAT: May 1982, three students,
about 300,000 tests rescored, 4 was not among the choices (Education Week 1982, Scientific American, Wikipedia).

## Gate (every score must be ≥ 4)
| # | Criterion | Score | Evidence |
|---|---|---|---|
| 1 | Hook | 5 | A real test question in the first sentence; "three was wrong… four" lands by ~0:15; the race world is running by ~0:40; no repeats before 0:45. |
| 2 | Problem | 5 | "Right? [1.2]" after a fair argument for one turn, then "Nothing slipped… where did a whole extra turn come from? [1.2]". |
| 3 | Example | 5 | Every step leads with an everyday picture: a race on a road, walking round a chair, stars from your window. |
| 4 | Why, not what | 5 | The +1 is explained twice (the chair turn and the centre's longer path), each contrasted with the straight road. |
| 5 | No leaps | 4 | "Against the stars" is set up as "like the table under the coins" before it's used; the inside case may need the visual to carry "the other way". |
| 6 | Tension | 4 | False victory ("the loop always adds a turn… Right? Not quite"), then a bigger question (the Earth) that sounds too easy. |
| 7 | Payoff | 5 | "Four." answers the hook's exact question; the Act 2 payoff "about 366" answers the open loop from 0:25. |
| 8 | Ending | 5 | Returns to the small coin and the test, now set beside the calendar and the stars; the closing image is the free turn. |
| 9 | Language | 4 | Short sentences, one number each, no banned words; ~2.45 w/s while speaking is assumed and will be measured after narration. |
| 10 | Shape & style | 4 | Race: four head-to-head counts on lanes. Curious friend: "you", "Right?", "That feels like cheating", the chair. |
| 11 | Gripping | 4 | Open loop at 0:25 ("you've done it too, 366 times"), re-hooks ≤ 50 s apart (bet, run, problem, Not quite, Earth, window, Moon); Act 2 raises it from coins to the planet. |

Approved by user: 2026-12-09
