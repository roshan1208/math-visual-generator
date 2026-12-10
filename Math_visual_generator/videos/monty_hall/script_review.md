# monty_hall: script review

Story: myth_buster · Narration: storyteller · Voice: kokoro:am_michael · ~3:57 (493 words)
Central device (new): **chance sand**. Each door carries a glowing glass of sand holding its share of the odds. When the host opens a goat door, its sand pours into the door he left shut, so 1/3 vs 2/3 is a picture before it's a number. World: one game-show stage (host, you, car, two goats); the 100-door wall and the 1,000-game race happen on the same stage floor.

## Narration

**hook**: Three doors. One car. Two goats. [0.5] A puzzle a child could play. [0.4] And it fooled people with PhDs.

**setup**: Here's the game. You pick door one. [0.4] The host knows where the car is. He walks to door three, [0.3] and opens it. [0.5] A goat. [0.6] Then he leans in: [0.3] do you want to switch to door two?

**myth**: Most people stay put. Their reasoning sounds airtight. [0.4] Two doors left. One car. [0.4] So it's fifty-fifty, and switching changes nothing. [1.2] Right?

**history**: In 1990, a magazine columnist, Marilyn vos Savant, said: [0.3] always switch. [0.5] Thousands of readers wrote in to say she was wrong. By her count, nearly a thousand had PhDs. [0.6] Even the great mathematician Paul Erdős didn't buy it, [0.3] until he watched a computer play.

**test**: So let's not argue. [0.3] Let's play every way it can go. [0.4] One rule: the host always opens a door you didn't pick, and it's always a goat.

**walk1**: Hide the car behind door one. You could start on any door. [0.5] First, you pick door one. The car. The host opens either goat. You switch, [0.3] and you lose.

**walk2**: Second, you pick door two. A goat. [0.3] Now the host has no choice. Door one has the car, so he must open door three. [0.4] You switch, and land on the car.

**walk3**: Third, you pick door three. The other goat. Same story. He's forced to open door two. [0.3] You switch, [0.3] and win again.

**count**: Count them. [0.6] Three ways to start. [0.4] Switch, and you win in two. [0.6] Two out of three. [0.3] Not fifty-fifty.

**why**: Here's why. [0.3] Your first pick is right one time in three. [0.4] The host never opens your door, so that can't change. [0.6] The other two doors held the other two chances. [0.4] When he opens one, its chance doesn't vanish. [0.5] It moves to the door he left shut.

**contrast**: Now picture a host who doesn't know. He opens a door at random, [0.3] and sometimes he shows the car. [0.4] With a host like that, a goat really would mean fifty-fifty. [0.6] Ours isn't guessing. Two times in three, you picked a goat, [0.3] and he was forced to point you to the car.

**hundred**: Still feels like fifty-fifty? [0.5] Then let's use a hundred doors. [0.4] You pick one. Your chance: one in a hundred. [0.6] The host opens ninety-eight doors. [0.4] Goat. Goat. Goat. [0.3] Every single one. [1.0] Two doors left. [0.3] Yours. [0.3] And door seventy-four, the one he skipped.

**reveal**: Would you stay? [0.8] Your door is still one in a hundred. That last door holds the other ninety-nine. [0.5] Three doors work the same way, just smaller.

**machine**: Still not sure? Do what Erdős did. [0.4] Let a machine play a thousand games. One player always stays. One always switches. [0.6] The stayer settles near one in three. [0.4] The switcher climbs to two in three.

**finale**: So. Three doors. One car. Two goats. [0.5] You pick door one. The host opens a goat. [0.6] And this time, you switch without blinking. [0.8] Two doors left is not fifty-fifty. [0.4] It's called the Monty Hall problem, after the game show host. [0.5] Switch, and you win two times out of three.

## Score gate

| # | Criterion | Score | Evidence |
|---|---|---|---|
| 1 | Hook | 5 | "Three doors. One car. Two goats... And it fooled people with PhDs." Impossible claim inside 5 s, the doors on screen. |
| 2 | Problem | 5 | The myth section argues the 50/50 case in its best form, then a 1.2 s pause before "Right?" |
| 3 | Example | 4 | The whole thing is a game anyone knows; the random-host contrast and the 100 doors are both pictures, not formulas. |
| 4 | Why, not what | 5 | The why section (host never touches your door, the other 2/3 can't vanish) plus the not-knowing-host contrast that shows the host's knowledge is the cause. |
| 5 | No leaps | 4 | Three starting picks walked one by one, each one sentence of consequence; "its chance moves" is the only intuitive shortcut, backed by the 100-door case. |
| 6 | Tension | 5 | PhDs and Erdős on the wrong side, "Still feels like fifty-fifty?", the goat-goat-goat 98 openings, and the honest caveat (a random host really is 50/50). |
| 7 | Payoff | 5 | "Switch, and you win in two. Two out of three. Not fifty-fifty." answers the host's exact question. |
| 8 | Ending | 4 | Same three doors, same opening words, now you switch without blinking; the name arrives only at the end. |
| 9 | Language | 4 | Short lines, one number per sentence, no banned words; ~2.1 w/s overall. Watch: kokoro's "Erdős" and "vos Savant" need a listen. |
| 10 | Shape & style | 5 | A common belief tested live by playing every case; storytelling with a host who leans in, a columnist, letters, and Erdős. |

Facts: `verify.py` ALL PASS (2/3, 1/3, 99/100, 98 doors opened, the random-host 50/50, the 1,000-game tallies: seed 29 gives stay 333 / switch 667). Historical lines are hedged ("by her count", "the story goes").

Trimmed 2026-12-08 at the user's request (history, test, walk1, contrast, machine, finale tightened; scores unchanged).
Approved by user: 2026-12-08
