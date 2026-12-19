# Upload: monty_hall v2 reel, "Would you switch?" with 100 doors (0:23, 1080×1920)

A **new Short**. The v1 reel (`../reel/`, "Pick a door") stays posted as it is.

| File | Sound | Use it for |
|---|---|---|
| `monty_hall_100doors_reel.mp4` | our own synthesized score: door slams, crowd "ooh", drum roll, brass fanfare, applause (−14 LUFS) | everywhere (YouTube Shorts, Instagram Reels, TikTok) |

No trend-sound version (one export per reel). Cuts sit on our own 120 BPM grid from 0:00: the 98 door slams climb from 8ths (0:03) to 16ths (0:05) to pairs and groups (0:07–0:10), the crowd "ooh" lands at 0:10, and the car's fanfare at **0:14.5**.

The ending is a deliberate hard cut: the 3-door answer cuts straight back to frame 0's "WOULD YOU SWITCH?".

## Cover
Use `thumbnail.png` (frame 0: the wall of 100 doors, #37 ringed as YOU, "WOULD YOU SWITCH?"). It sits inside the 3:4 grid crop. **Never use 0:14.5–0:17.5** (the car) or 0:19–0:23 ("SWITCH WINS 2 IN 3"): both give the answer away.

## Title
1. **100 doors, 1 car. Would you switch? 🚪** ← recommended
2. The puzzle that fooled PhDs, made obvious
3. Stay or switch? This makes it obvious

## Description (paste as is)
```
100 doors: one car, 99 goats. You pick door 37. The host, who knows where the car is, opens 98 goat doors and leaves just one other door shut: #74. Stay or switch?

Your first pick had a 1-in-100 chance, and nothing the host does changes that. The other 99% has to go somewhere: the host has squeezed it all into the one door he skipped. Switch and you win 99 times in 100. The famous 3-door version is the same move: switching wins 2 times in 3.

The catch: this only works because the host knows where the car is, always opens goat doors and never yours. If he opened doors at random and just happened to show goats, it really would be 50/50.

Every number here is checked with a seeded simulation of 200,000 games: 100 doors → switch wins 99.0%; 3 doors → 66.5%; a random host → 50%.

Why even PhDs got this wrong → full video on the channel.

Sources: S. Selvin, "A Problem in Probability" and "On the Monty Hall Problem", letters, The American Statistician 29(1):67 and 29(3):134 (1975). M. vos Savant, "Ask Marilyn", Parade, 9 September 1990 (the 100-door version is hers).

Animation made by me, every number double-checked. No AI-generated images or video. AI assists with production; the idea, design and final check are mine.

#montyhall #stayorswitch #probability #puzzle #gameshow #math #brainteaser #shorts
```

## Hashtags
`#montyhall #stayorswitch #probability #puzzle #gameshow #math #brainteaser #shorts`
Instagram: add `#reels #mathpuzzle #riddle`; skip `#shorts`.

## Pinned comment
> Be honest: would you have switched with 3 doors? 👇
> Why even PhDs got it wrong: the full video is linked above (Related video).

## Ready replies
- **"It's 50/50, two doors are left!"** Only if the host picked doors at random. He knows where the car is and never opens it, so the door he skips carries all the chance of the 99 doors you didn't pick.
- **"Your door could be the car!"** Yes, 1 time in 100. That's exactly when switching loses.
- **"What if the host opened doors randomly?"** Then it really is 50/50, and in most games he'd reveal the car by accident. The rule that he knows is the whole trick.
- **"Does 3 doors really work the same way?"** Yes: your pick is right 1 time in 3, so switching wins 2 in 3.

## Link the full video
- YouTube: set the Short's **Related video** to *The Game Show Question That Fooled Mathematicians* (monty_hall). That makes "→ full video" true.
- Instagram: put the long video link in the bio or a story link. The reel says "full video", not "link".

## What's checked (`python verify.py`)
- **Maths:** seeded simulations of 200,000 games (seed 1208) under the host-knows rule. 100 doors: stay 0.99%, switch 99.01% (exactly 1% and 99%). 3 doors: switch 66.5% (exactly 2/3).
- **The objection:** with a random host who shows goats by luck, switching wins 50.1% with 3 doors and about 51% with 100 doors (431 lucky games of 20,000). Both are exactly 50%.
- **Door schedule:** the hero's schedule is rebuilt by a line-for-line port of its seeded generator. Exactly 98 doors open, #37 and #74 stay shut, the counter ends on 2, and the 16 neighbours of the two shut doors open last.
- **Sound vs picture:** the score's 48 slams sit on the hero's 48 door steps, on the 16th grid.
- **Layout and kit:** at most 3 text items at once, all ≥ 42 px; frame 0 shows the bet, never the answer; no new question at the end. Plus the kit checks: cuts, format, −14 LUFS, safe zones, the payoff is the loudest second, and the ending lands on a hit.
