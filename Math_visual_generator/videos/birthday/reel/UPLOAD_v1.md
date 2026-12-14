# Upload: birthday_reel (reel, 0:20, 1080×1920)

Two files, same picture:

| File | Sound | Use it for |
|---|---|---|
| `birthday_reel.mp4` | our own synthesized track: a hit on frame 0, an air pop and a date-roll ratchet per ball, a glassy clack per landing that climbs one note per person, a rising "almost" on the near miss, a held breath with a heartbeat, the drop on the match, the conveyor's whoosh (−14 LUFS) | **the default upload** (YouTube Shorts, Instagram, TikTok, X, the website) |
| `birthday_reel_trendsync.mp4` | only our own quiet cut sounds: the frame-0 hit, a clack per landing, the drop (−24 LUFS) | Instagram Reels / YouTube Shorts with a **trend sound attached in-app** |

The picture is cut to a 120 BPM grid (beat 0.5 s, bar 2 s), counted from **0:00**:
- **0:00** the hit on frame 0 (FEB 14 is already flying out of the drum)
- 0:00.5–0:11.0 one ball lands on every beat (people 1 → 22)
- **0:09.5** the near miss: SEP 5 lands one day from SEP 4
- a held breath at 0:11–0:12 (ball 23 hangs in slow motion in front of the drum)
- **the drop: ball 23 lands at 0:12.0** (DEC 24 = ball 7, DEC 24)
- 0:17.6–0:19.6 the conveyor carries the row out; the headline returns

The reel loops: 0:20 runs straight back into 0:00 (the next FEB 14 is already flying across the seam).

## Attaching a trend sound in-app (optional)

Pick a trending sound at **120 BPM** (60 and 240 BPM also line up) with a clear drop. Our drop is at 0:12, six bars in. A short break just before its drop suits our held breath at 0:11–0:12.

**Instagram (Reels)**
1. New Reel → pick `birthday_reel_trendsync.mp4`. Don't trim it; the full 20 s is the loop.
2. Tap **Audio** (♫) → search for the sound, or open a Reel that uses it → **Use audio** → choose this video.
3. Drag the sound's start so that **its drop lands at our 0:12**: start the sound 12 s before its drop. If it has no clear drop, start it on a downbeat at 0:00.
4. **Mix / Controls:** trend sound 100, "Camera audio" (our cut sounds) about 30–50.
5. **Check sync before posting:** the landings at 0:00.5–0:11 should sit on its beat, and ball 23's landing at 0:12 on its drop. If they drift, move the start point.
6. Cover: **Edit cover → Add from camera roll → `thumbnail.png`** (the drum mid-run: MAR 27 popping out, 11 balls on the rack, no match yet, under "When will two birthdays match?"). The headline sits inside the 3:4 grid crop (`build/cover_grid_3x4.png` shows it). If you can't upload a cover, pick the frame at 0:00. **Never pick 0:12–0:17:** the gold balls, the thread and "23 people. Same birthday." are the answer.

**YouTube Shorts**
1. In the YouTube app: Create → Short → upload `birthday_reel_trendsync.mp4` → **Sound** → pick the sound and set its start the same way (drop at 0:12).
2. **Volume:** "Original sound" about 30%, "Added sound" 100%.
3. Check sync at 0:00.5–0:11 and 0:12 before you post.
4. If you don't attach a sound, upload `birthday_reel.mp4` instead (self-contained).

## Title
1. **Random birthdays, one at a time. When do two match? 🎂** ← recommended
2. Guess the ball: when do two birthdays match?
3. 365 days. How many people until two share a birthday?

## Description (paste as is)
```
Each ball is one person's random birthday. How many people until two share one?

In this run it took 23: ball 23 lands on December 24, the same day as ball 7. That's not luck. With 23 people the chance of a shared birthday is 50.7%: half of all groups of 23 have one.

Why so early, with 365 days in a year? → full video on the channel.

The numbers: 365 equally likely birthdays (no Feb 29), as in the full video. The "chance of a match" readout is the exact formula, 1 − (365 × 364 × … × (365 − n + 1)) / 365ⁿ, for the number of people on screen. This is one real random run (numpy, seed 53673), picked to land on 23, the median: we searched for the first seed whose run starts on Feb 14, first repeats at ball 23, and repeats a ball from the first half of the row. A run like this repeats at exactly 23 about 3% of the time; half of all runs repeat by 23. The near miss (Sep 4 / Sep 5) is part of the same run.

Sources: W. Feller, An Introduction to Probability Theory and Its Applications, Vol. 1 (3rd ed., Wiley, 1968), chapter II (the birthday problem). The exact formula above, computed for every readout.
Sound: synthesized for this video.

#math #probability #birthdayparadox #birthdayproblem #statistics #mathfacts #science #shorts
```

## Hashtags
`#math #probability #birthdayparadox #birthdayproblem #statistics #mathfacts #science #shorts`
Instagram: add `#reels #mathtok #didyouknow`; skip `#shorts`.

## Pinned comment
> Why only 23, when a year has 365 days? 👇

(Comment bait if you want a second one: "What was your guess before 0:12? Most people say 100+ 👇")

## Link the full video
- YouTube: set the Short's **Related video** to *Just 23 People, and It's a Coin Flip Two Share a Birthday* (birthday). That makes "→ full video on the channel" true. Add the Short to the **Probability Surprises** playlist (the long video's playlist, with bayes_test and monty_hall).
- Instagram: put the long video link in the bio or a story. The description says "full video", not "link".

## Settings
Category **Education** · Audience **No, not made for kids** · Altered/synthetic content: **No** (an animated diagram of one real random run, with exact readouts; no realistic people or events).

## Ready replies (likely comments)
- *"A lottery drum can't draw the same ball twice."* Right, so these balls are blank: each one gets a random date as it pops out (that's the rolling number). Any date can come up again, like real birthdays.
- *"So 23 people always match?"* No. 23 is where it becomes a coin flip: 50.7% of groups of 23 have a shared birthday. Some groups match at 5 people, some need 50. This run was picked to land right on 23.
- *"That's rigged, you picked the seed."* Yes, and the description says so: we picked a run that lands on the median to show the typical case. The readout on screen is the exact chance for any group, not this run.
- *"My class of 30 had no match."* That happens about 29% of the time. With 30 people a match is about 70% likely, not certain.
- *"What about Feb 29 / birthdays aren't spread evenly?"* Feb 29 barely changes anything. Uneven birthdays (more in some months) only make matches more likely, so 23 is the worst case. The full video checks this.
- *"Why is it so low?"* You're not looking for someone with *your* birthday: any two people will do. 23 people make 253 pairs. The full video counts them.

## What's checked (`python verify.py`)
- **The run:** the seed search is re-run and finds 53673 first; balls 1–22 are all different; ball 23 = ball 7 = DEC 24; the frame-0 ball is FEB 14; the only near miss is SEP 4 / SEP 5.
- **Every number on screen:** the chance readout settles on the exact formula after every landing (0.0% → 50.7%); 22 people = 47.6% (< 50%), 23 = 50.7%; the people readout counts every landing. Same model as the long video's verify.py (365 equal days, no Feb 29).
- **Timing:** balls 1–22 land on the 120 BPM beats, ball 23 on the drop at 12.0 s; every flight ends in its slot at rest size.
- **The seam:** the belt moves a whole number of cups; the camera ends at frame 0's zoom; the readouts reset; ball 1 is already flying across the seam; the last frame's text equals frame 0's (headline back, payoff gone).
- **Safe zones:** no text in the top 220 px, the bottom 420 px or the right 140 px at any time; flying balls stay inside x 854 / y 568; the rack ends at y 1496; the payoff caption is 4 words.
- **Kit checks:** our cut sounds land on the 24 beat events. Colour round-trips as BT.709. Both exports pass format, loudness and the loop check. Frame 0 is saved at feed size in `build/thumb_200.png`.
