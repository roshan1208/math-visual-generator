# Upload: monty_hall reel, "Pick a door" (0:28, 1080×1920, loops)

Two files, same picture:

| File | Sound | Use it for |
|---|---|---|
| `monty_hall_reel_trendsync.mp4` | only our own quiet cut sounds: slam, rattles, goat, landings, drop (−24 LUFS) | **Instagram Reels / YouTube Shorts with a trend sound attached in-app** |
| `monty_hall_reel.mp4` | our own synthesized music + the same cut sounds (−14 LUFS) | the default: anywhere you don't attach a trend sound (TikTok, X, the website, a backup upload) |

No trend sound is chosen for this reel. Its cuts sit on our own **120 BPM** grid from **0:00**: the slam at 0:00.5, the three door rattles at 0:01.0 / 0:01.5 / 0:02.0, the goat on the snare at 0:03.5, the players drop at 0:06.0, landings in quarters → 8ths → 16ths from 0:08.0, and the jars lock on the drop at **0:24.0**. Any trending sound at 120 BPM (or 60 / 240) lines up if one of its downbeats starts at 0:00. If you can, pick one whose drop can be placed at 0:24. The video loops seamlessly: the last frame runs straight into the first.

## Attaching a trend sound in-app (optional)

**Instagram (Reels)**
1. New Reel → pick `monty_hall_reel_trendsync.mp4`. Don't trim it: the full 28 s is the loop.
2. Tap **Audio** (♫) → choose a trending sound at 120 BPM → **Use audio**.
3. Set the song's start so that a **downbeat lands at 0:00** (best: its drop lands at 0:24, when the jars lock).
4. **Mix / Controls:** trend sound 100. Set "Camera audio" (our cut sounds) to about 40–60: the landing chimes (STAY left, SWITCH right) are part of the reel.
5. **Check sync before posting.** At 0:00.5 the door slam should hit on a beat, at 0:03.5 the goat should land on a snare, and from 0:12 the landings should tick with the 16ths. If it drifts, move the sound's start.
6. Cover: **Edit cover → Add from camera roll → `thumbnail.png`** (frame 0: the three doors, door 2 ajar with gold light, "…stay or switch?"). Its content sits inside the 3:4 grid crop. **Never use 0:24–0:27**: the settled jars give the answer away.

**YouTube Shorts**
1. In the YouTube app: Create → Short → upload `monty_hall_reel_trendsync.mp4`, or just upload `monty_hall_reel.mp4` (self-contained, recommended unless a trend is clearly better).
2. If attaching: **Sound** → pick the sound and set its **start** so a downbeat is at 0:00.
3. **Volume:** "Original sound" about 50%, "Added sound" 100%.
4. Check sync with the same three spots as above before you post.
5. Thumbnail: if your app offers an image upload for the Short's thumbnail, use `thumbnail.png`. Otherwise pick the frame at 0:00 (or 0:04, the goat behind door 3). Never 0:24–0:27.

## Title
1. **Stay or switch? 🚪 (most people get this wrong)** ← recommended
2. 2,000 players. Stay or switch?
3. The game show puzzle that fooled PhDs, played 2,000 times

## Description (paste as is)
```
Three doors: one car, two goats. You pick door 1. The host, who knows where the car is, opens door 3: a goat. Stay or switch?

We played it 2,000 times: 1,000 players who always stay, 1,000 who always switch. Gold = won the car. Stay won 355 cars, switch won 682, close to 1/3 and 2/3, as the maths says. Every game is a real, seeded simulation (seed 1990); the counts on screen are its counts.

The catch: this only works because the host knows where the car is and always opens a goat door. A host who opens a door at random really would leave you at 50/50.

But why does opening a goat door change anything? → full video on the channel.

Sources: S. Selvin, "A Problem in Probability" and "On the Monty Hall Problem", letters, The American Statistician 29(1):67 and 29(3):134 (1975). M. vos Savant, "Ask Marilyn", Parade, 9 September 1990.

#montyhall #stayorswitch #probability #puzzle #gameshow #math #brainteaser #shorts
```

## Hashtags
`#montyhall #stayorswitch #probability #puzzle #gameshow #math #brainteaser #shorts`
Instagram: add `#reels #mathpuzzle #riddle`; skip `#shorts`.

## Pinned comment
> Stay or switch? Explain. 👇

## Link the full video
- YouTube: set the Short's **Related video** to *The Game Show Question That Fooled Mathematicians* (monty_hall). That makes the end line "Why? See the full video." true.
- Instagram: put the long video link in the bio or a story link. The reel says "full video", not "link".

## What's checked (`python verify.py`)
Same game rules as the long video (play_game, 20,000 games on one random stream); exactly, staying wins 3 of the 9 (car, pick) cases and switching 6. The run (seed 1990, fixed before looking): stay 355/1,000 (+1.45σ from 1/3), switch 682/1,000 (+1.03σ from 2/3); switch beats stay by 14.6σ; "twice as often" is the exact ratio, and this run's 1.92 is consistent with it. One ball per game, gold iff that game was won; the counters equal the landed games at every frame; the settled gold tops sit at 355 and 682 of 1,000 slots, the 50/50 line at 500. Every landing batch is on the 16th grid; the camera only scrolls down and ends one tower lower at the same speed; the seam has the same text, doors and no shake. Our cut sounds land within 5 ms of the 136 beat events in both mixes. Manim's colour (BT.601) is converted to TV-range BT.709 within 2/255 (flat cards). The last frame matches the first; both exports are 1080×1920, 60 fps, 28 s, at −14 / −24 LUFS.
