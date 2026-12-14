# Upload: paper_fold reel "Ride the paper to the Moon" (0:28, 1080×1920, 60 fps)

Two files, same picture:

| File | Sound | Use it for |
|---|---|---|
| `paper_fold_reel_trendsync.mp4` | only our own quiet paper snaps and hits (−24 LUFS) | **Instagram Reels / YouTube Shorts with a trending 120 BPM sound attached in-app** |
| `paper_fold_reel.mp4` | our own synthesized track: paper snaps, a rising bell on every fold, the beat (−14 LUFS) | anywhere you can't or don't want to attach a trend sound (TikTok without it, X, a backup upload); **the default** |

No trend sound is measured for this reel (REELS.md names only our 120 BPM grid). Every fold lands on that grid
(beats and 8th notes), counted from **0:00**, so any trending sound at 120 BPM (or 60/240) that starts on a downbeat
lines up. Big hits: 0:06 (through the roof), 0:10 (Eiffel Tower), 0:12 (above the clouds), 0:14 (space), 0:18 (the
Moon comes into view), 0:24 (fold 42 passes the Moon).

## Attaching a trend sound in-app (optional)

**Instagram (Reels)**
1. New Reel → pick `paper_fold_reel_trendsync.mp4`. Don't trim it: the full 28 s is the loop.
2. Tap **Audio** (♫) → pick a trending sound at 120 BPM → set its start to a **downbeat at 0:00** of the video.
3. **Mix / Controls:** trend sound 100, "Camera audio" (our paper snaps) about 40–60.
4. **Check sync before posting.** The first folds snap at 0:00.5, 0:01.0, 0:01.5 and 0:02.0; then eight fast folds
   run on 8th notes to 0:04. They should sit on the sound's beat. Then 0:06: the stack bursts through the roof on a
   downbeat. If it drifts, move the sound's start.
5. Cover: **Edit cover → Add from camera roll → `thumbnail.png`** (frame 0: the sheet mid-fold and the Moon in the
   window; it doesn't give the answer away). Its text sits inside the 3:4 grid crop.

**YouTube Shorts**
1. Upload `paper_fold_reel.mp4` (self-contained). To use a trend sound instead: upload
   `paper_fold_reel_trendsync.mp4` → **Sound** → pick it, start at 0:00 → "Original sound" about 40%, "Added sound" 100%.
2. Check the same spots (0:00–0:04 and 0:06) before posting.
3. Thumbnail: if the app offers an image, use `thumbnail.png`; otherwise frame 0.

## Title
1. **Guess which fold reaches the Moon 🌕 (most people are way off)** ← recommended
2. Fold paper until it hits the Moon. Which fold?
3. 0.1 mm of paper. How many folds to the Moon?

## Description (paste as is)
```
One sheet of paper is 0.1 mm thick. Every fold doubles it. Which fold reaches the Moon?

Fold 42: 0.1 mm × 2⁴² = 439,805 km, past the Moon (384,400 km away, centre to centre). Fold 41 only gets 57% of the way: the last fold covers more than half the trip.

Every height on the counter is exact (0.1 mm × 2ⁿ), and each landmark is passed on the fold that really passes it: the Eiffel Tower on fold 22 (419 m), the Space Station on fold 32 (429 km), Earth's width on fold 37 (13,744 km). The Earth–Moon view is to scale.

Drawn, not real: after 4 folds the stack keeps a small square footprint so you can see it (really, each fold halves it: by fold 42 it would be narrower than a bacterium). The Moon in the window is drawn larger, like a telephoto shot. Nobody can fold paper 42 times: the record is 12 folds (Britney Gallivan, 2002, with a strip over a kilometre long).

Why only 42 steps? → full video on the channel.

Images: city lights, NASA Earth Observatory "Black Marble" 2016 (NASA/NOAA Suomi NPP VIIRS); Earth's clouds, NASA Goddard Space Flight Center; the Moon, NASA LRO Camera colour map (NASA/GSFC/Arizona State University), via the NASA SVS CGI Moon Kit. All public domain. Paris, the room and the paper are 3D models made for this video.
Sound: synthesized for this video.

#math #paperfolding #exponentialgrowth #moon #space #science #shorts
```

## Hashtags
`#math #paperfolding #exponentialgrowth #moon #space #science #shorts`
Instagram: add `#reels #mathfacts #didyouknow #physics`; skip `#shorts`.

## Pinned comment
> Which fold did you guess? 👇 (Most people say thousands.)

## Link the full video
- YouTube: set the Short's **Related video** to *Fold Paper 42 Times and It Reaches the Moon* (paper_fold). That makes
  the end card's "→ full video" true.
- Instagram: put the long video link in the bio or a story link. The end card says "full video", not "link".
- Playlist: **Impossible Numbers** (paper_fold's playlist).

## Ready replies (likely comments)
- *"You can't fold paper more than 7 times."* The record is 12 (Britney Gallivan, 2002). Past that the stack gets too
  thick for its length; the reel is about the doubling, and the description says so.
- *"The stack would be thinner than that."* Yes: each fold halves the footprint, so after 42 folds it would be narrower
  than a bacterium. We keep it visible on purpose, and the description says so.
- *"The Moon isn't straight up from Paris."* True (the Moon never reaches the zenith that far north). The height is
  what's being measured: 439,805 km against 384,400 km.

## What's checked (`python verify.py`)
0.1 mm × 2⁴¹ = 219,902 km is short of the Moon; 0.1 mm × 2⁴² = 439,805 km passes it. Each landmark fold is the first
fold past its landmark (ceiling 15, Eiffel Tower 22, cloud deck 25, jets 27, 100 km 30, Space Station 32, Earth's width
37), and the stack crosses each one exactly on its beat. Every number on screen (counter readouts, 7/14/29/57%,
440,000 km) is recomputed. In the 3D scene the Moon is 384,400 km from Earth's centre and the stack passes 600 km from
its limb. 42 folds on the 120 BPM grid; our cut sounds land within 1 ms of all 44 beat events; the last frame matches
frame 0; both exports' format and loudness.
