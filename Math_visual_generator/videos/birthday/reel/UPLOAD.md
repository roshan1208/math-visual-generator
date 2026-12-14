# Upload: birthday_reel (reel v2, 0:16, 1080×1920)

One file: `birthday_reel.mp4`, self-contained, with my own synthesized track (−14 LUFS). It plays a hit on frame 0, an air pop and a date-roll ratchet per ball, and a glassy clack per landing that climbs one note per person, with a soft sparkle for its fan of threads. Then come a rising "almost" on the near miss, a held breath while ball 23's threads search, a gold snap, the clink (the drop) with sparks, the web's shimmer and a C-major button hit that rings to the end. Use it everywhere (YouTube Shorts, Instagram, TikTok, X, the website). It has no trendsync variant (one export per reel since 2026-12-14).

v1 (0:20, the conveyor loop) is kept as `birthday_reel_v1.mp4`, with its old upload notes in `UPLOAD_v1.md`. **If v1 is already posted**, v2 is a big enough change to go up as a new Short.

Timeline (120 BPM grid, beat 0.5 s, counted from **0:00**):
- **0:00** hit on frame 0: FEB 14 is already flying out of the drum
- 0:00.5–0:11.0 one ball lands on every beat (1 → 22 people). Each landing fires a thread to every earlier ball, one per new pair, so the fan grows from 1 thread to 21
- **0:09.5** the near miss: SEP 5 lands one day from SEP 4 (teal flash)
- 0:11–0:12 held breath: DEC 24 hangs in slow motion, its 22 threads search, and its twin warms up
- **0:12.0** ball 23 lands and one thread snaps gold
- **0:12.5 the payoff (the drop):** the gold thread pulls both DEC 24 balls out of the rack. They clink together big and gold in the middle (flash, shockwave, sparks)
- 0:12.6 "23 people. Same birthday." · 0:13.2 all 253 pairs light up as a web · 0:13.6 "253 pairs. A coin flip." · 0:14.4 "Full story → full video"
- **0:15.0** the button hit; the payoff is held to 0:16, then a hard loop onto frame 0's hit

**Cover:** `thumbnail.png` (the drum mid-run at 5.5 s, 11 balls on the rack with a fan of threads, no match yet, under "When will two birthdays match?"). The headline sits inside the 3:4 grid crop (`build/cover_grid_3x4.png`). If you can't upload a cover, pick the frame at 0:00. **Never pick 0:12–0:16:** the gold twins and the caption are the answer.

## Title
1. **Random birthdays, one at a time. When do two match? 🎂** ← recommended
2. Guess the ball: when do two birthdays match?
3. 365 days. How many people until two share a birthday?

## Description (paste as is)
```
Each ball is one person's random birthday. How many people until two share one?

In this run it took 23: ball 23 lands on December 24, the same day as ball 7. The reason it happens so early: you're not waiting for someone to match one particular day. Any two people will do, and 23 people make 253 pairs. With 23 people the chance of a shared birthday is 50.7%, a coin flip.

Full story (and the twists) in the full video on the channel.

The numbers: 365 equally likely birthdays (no Feb 29), as in the full video. 23 people make 23 × 22 / 2 = 253 pairs; the chance that at least one pair matches is 1 − (365 × 364 × … × 343) / 365²³ = 50.7%. This is one real random run (numpy, seed 53673), picked to land on 23, the median: I searched for the first seed whose run starts on Feb 14, first repeats at ball 23, and repeats a ball from the first half of the row. A run repeats at exactly 23 about 3% of the time; half of all runs repeat by 23. The near miss (Sep 4 / Sep 5) is part of the same run.

Sources: W. Feller, An Introduction to Probability Theory and Its Applications, Vol. 1 (3rd ed., Wiley, 1968), chapter II (the birthday problem). The exact formula above.
Sound: synthesized for this video.

Animation made by me, every number double-checked. No AI-generated images or video. AI assists with production; the idea, design and final check are mine.

#math #probability #birthdayparadox #birthdayproblem #statistics #mathfacts #science #shorts
```

## Hashtags
`#math #probability #birthdayparadox #birthdayproblem #statistics #mathfacts #science #shorts`
Instagram: add `#reels #mathtok #didyouknow`; skip `#shorts`.

## Pinned comment
> What was your guess before the clink? Most people say 100+. The full video (Related video above) shows why 23 is enough, and what happens with 30, 50 and 70 people 👇

## Link the full video
- YouTube: set the Short's **Related video** to *Just 23 People, and It's a Coin Flip Two Share a Birthday* (birthday). Add the Short to the **Probability Surprises** playlist (the long video's playlist, with bayes_test and monty_hall).
- Instagram: put the long video link in the bio or a story. The description says "full video", not "link".

## Settings
Category **Education** · Audience **No, not made for kids** · Altered/synthetic content: **No** (an animated diagram of one real random run; no realistic people or events).

## Ready replies (likely comments)
- *"A lottery drum can't draw the same ball twice."* Right, so these balls are blank: each one gets a random date as it pops out (that's the rolling number). Any date can come up again, like real birthdays.
- *"So 23 people always match?"* No. 23 is where it becomes a coin flip: 50.7% of groups of 23 have a shared birthday. Some groups match at 5 people, some need 50. I picked this run because it lands right on 23.
- *"That's rigged, you picked the seed."* Yes, and the description says so: I picked a run that lands on the median to show the typical case. "A coin flip" is the exact chance for any group of 23, not just this run.
- *"My class of 30 had no match."* That happens about 29% of the time. With 30 people a match is about 70% likely, not certain.
- *"What about Feb 29 / birthdays aren't spread evenly?"* Feb 29 barely changes anything. Uneven birthdays (more in some months) only make matches more likely, so 23 is the worst case. The full video checks this.
- *"253 pairs out of 365 days, shouldn't that be 69%?"* Nice instinct. The pairs overlap (Ann–Bob and Ann–Cat share Ann), so you can't just add them up. The exact count gives 50.7%; the full video works it out.

## What's checked (`python verify.py`)
- **The run:** the seed search is re-run and finds 53673 first. Balls 1–22 are all different, ball 23 = ball 7 = DEC 24, the frame-0 ball is FEB 14, and the only near miss is SEP 4 / SEP 5.
- **Every number on screen:**
  - 22 people = 47.6% (< 50%) and 23 = 50.7% ("a coin flip").
  - C(23, 2) = 253 pairs.
  - Ball n fires n − 1 threads, one per new pair.
  - The people readout counts every landing.
  - The model is the same as the long video's verify.py (365 equal days, no Feb 29).
- **Timing:** every landing, the clink (12.5 s) and the button (15.0 s) sit on the 120 BPM beats, and every flight ends in its slot at rest size.
- **The ending (v2):**
  - The payoff lands at 78% of the reel and is held for 3.5 s.
  - The twins end touching.
  - The clink is the loudest moment.
  - The last second doesn't fade: the button chord rings out. The loop is a hard cut onto frame 0's hit.
- **Safe zones:** no text in the top 220 px, the bottom 420 px or the right 140 px at any time. Flying balls and the twins stay in the safe band, and the rack ends at y 1496.
- **Kit checks:** the cut sounds land on the 26 beat events, colour round-trips as BT.709, and the export passes format and loudness. Frame 0 is saved at feed size in `build/thumb_200.png`.
