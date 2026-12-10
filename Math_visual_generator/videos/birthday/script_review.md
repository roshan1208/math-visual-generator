# birthday: script review

Identity: thought_experiment / deadpan, am_michael, paper + grid, Rockwell / Consolas, kinetic camera, dip, steady
music (silent cold open until "wrong"). ~500 words, ~4:00. All 22 numbers pass `verify.py`.

Planned world: a party room seen from above, 23 guests seated in a ring, each with a birthday tag. Central device
(new to the series): a **handshake loom**: threads strung between guests, 253 of them, which later become the
"dodge" calendar: a 365-day dial around the ring where each arriving guest blacks out their day and the safe arc
shrinks. The no-match chance is a **draining coin** (a big coin whose face empties like a pie), crossing half on
"Below". Opening: the question typed word by word, answered by that coin dropping in, 50/50.

## Narration

**hook**: Twenty-three people in one room. [0.5] What are the odds that two of them share a birthday? [0.6] About fifty-fifty. [0.5] That sounds wrong. [0.3] It isn't.

**problem**: Think about it. [1.2] A year has three hundred sixty-five days. Twenty-three birthdays leave most of the calendar empty. [0.4] Picture a football match. Two teams, one referee. Twenty-three people. [0.5] Nobody expects two of them to share a cake.

**you**: So step into the room yourself. [0.3] Ask everyone their birthday. [0.4] Twenty-two other people. Each has a one in three hundred sixty-five shot at matching you. [0.5] Your odds of finding a twin: about six percent. [0.4] Low. As expected.

**turn** (hit: wrong): But you asked the wrong question. [0.6] The bet was any two people. [0.3] Not you and someone. Anyone and anyone.

**pairs**: So count the pairs. [0.3] Everyone shakes hands with everyone else, once. [0.4] The first guest shakes twenty-two hands. The next, twenty-one new ones. Then twenty. [0.3] All the way down to one.

**total** (hit: handshakes): Add them up. [0.8] Two hundred fifty-three handshakes. [0.4] That's twenty-three times twenty-two, halved, because Ana with Ben is Ben with Ana. [0.4] Every handshake is a chance for a match.

**contrast**: That's why your own odds looked so small. [0.3] You're in twenty-two of those pairs. [0.4] The other two hundred thirty-one don't involve you at all. [0.5] The room is doing most of the work.

**false**: So: two hundred fifty-three chances, and three hundred sixty-five days. About seventy percent. [0.5] Done? [0.8] Not quite. [0.4] Try that with thirty people, and you get more than a hundred percent. [0.4] Chances don't add up like that.

**flip** (hit: flip): So flip the question. [0.4] Don't hunt for a match. [0.3] Find the chance that everyone is different.

**walk**: Guests walk in one at a time. [0.4] The first can have any birthday. [0.4] The second must dodge one day. Three hundred sixty-four safe days, out of three hundred sixty-five. [0.4] The third must dodge two. The fourth, three. [0.5] Every new guest has more birthdays to avoid. So every new guest is a bigger risk.

**multiply**: And they all have to dodge, together. [0.3] So the chances multiply. [0.3] Like rolling a die, and dodging the six, again and again. [0.3] Each roll is probably safe. [0.3] A long streak is not.

**board**: Watch the chance that everyone is different. [0.3] Ten guests: eighty-eight percent. [0.4] Fifteen: seventy-five. [0.4] Twenty: fifty-nine. [0.6] It falls faster with every guest.

**payoff** (hit: Below): Guest twenty-two arrives. Fifty-two. [0.6] Then guest twenty-three. [1.0] Forty-nine. [0.5] Below half. [0.4] So a shared birthday is now more likely than not.

**more**: And it doesn't stop. [0.3] Thirty people: about a seventy percent chance of a match. Fifty people: ninety-seven. [0.6] Seventy people: [0.4] ninety-nine point nine. [0.4] To be certain, you'd need three hundred sixty-six. One more person than there are days.

**caveat**: One honest catch. [0.3] We pretended every day is equally likely. Real birthdays bunch up in some months. [0.4] That makes a match more likely, not less.

**twin**: And your own twin? [0.5] For even odds that someone shares your birthday, you'd need two hundred fifty-three other people. [0.8] The same number as the handshakes.

**finale** (hit: Mathematicians): Mathematicians call this the birthday paradox. [0.4] It isn't one. [0.5] Twenty-three people just hide two hundred fifty-three handshakes. [0.6] So next time you watch a football match, [0.3] count the people on the pitch. [0.5] Then flip a coin.

## Scores (gate: every score ≥ 4)

| # | Criterion | Score | Evidence |
|---|---|---|---|
| 1 | Hook | 5 | The impossible claim ("about fifty-fifty... that sounds wrong. It isn't.") lands by ~6 s, on the typed question. |
| 2 | Problem | 4 | "Think about it. [1.2]", then the empty calendar and a football match of 23 people; answer withheld for a minute. |
| 3 | Example | 5 | Every step leads with a picture: a football match, asking around the room, handshakes, guests walking in, dodging the six on die after die. |
| 4 | Why, not what | 5 | Contrast "you vs. the room" (22 vs 231 pairs); why adding fails (30 people → over 100%); why multiply (every guest must dodge together). |
| 5 | No leaps | 4 | Pairs come from handshakes before the formula; ÷2 is justified ("Ana with Ben is Ben with Ana"); "multiply" is earned by the die streak (5/6 per roll: likely each time, unlikely as a run). |
| 6 | Tension | 5 | Your own 6% feels like victory, "the wrong question" turns it; the 70% false finish, "Not quite"; the honest caveat that skew only helps. |
| 7 | Payoff | 5 | The scoreboard walks 88 → 75 → 59 → 52 → 49: "Below half" answers the hook's exact question. |
| 8 | Ending | 4 | Returns to the football match and the coin from the opening, now seen as 253 hidden handshakes; names the paradox only after it's understood. |
| 9 | Language | 4 | Short deadpan lines (one 15-word sentence, mostly number words); no banned words; pace to confirm at ~2.4–2.6 w/s after narration. |
| 10 | Shape & style | 4 | Second person throughout ("step into the room yourself", "your own twin"); dry understatement ("Low. As expected.", "It isn't one."). |

Approved by user: 2026-12-08

Post-approval fix (accuracy): multiply's coin analogy said each heads call is 'likely' (it's 50%); swapped for dodging the six on a die (5/6 each roll).
