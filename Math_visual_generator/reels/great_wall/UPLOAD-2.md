# Upload: great_wall (standalone reel, 0:16.5, 1080×1920)
One file: `great_wall_reel.mp4`. The sound is my own synthesis (guzheng and pipa plucks, wind that thins as the camera
climbs, a falling cello line, a tam-tam with a low brass chord at the payoff, D minor turning D major), mastered to
−14 LUFS. No trend sound.
The loop is a reverse whip: the camera dives from 420 km back down to the wall and the cut lands on frame 0, on a hit.
## Title
1. **Can you see the Great Wall from space? 🛰️** ← recommended (a question: Reel v3)
2. I zoomed out from the Great Wall to the ISS with 20/20 eyes
3. The Great Wall from 420 km, as sharp as your eye can see
## Description (paste as is)
```
Can you see the Great Wall from space? I zoomed out from the wall to the height of the ISS, with every frame only as sharp as a 20/20 eye.
20/20 vision resolves about 1 arcminute. From the ISS (about 420 km up) that is a patch of ground 122 m wide. The wall is about 6 m wide, so it fills 1/20 of what your eye can resolve. The gold line is the wall drawn at its true width: it fades exactly as fast as the real wall's contrast against the hills allows, and it is gone long before 420 km. Beijing's lights at night are easy to see.
Caveat: long, high-contrast lines can sometimes be seen a little below the eye's acuity, but the wall is built from local stone and earth and is close in colour to the land around it. China's first astronaut, Yang Liwei, said in 2003 that he could not see it.
REAL IMAGERY · gold = the wall at true width. The camera move, the gold line, the day-to-night flip and the blur in the fast zooms are illustrative.
Imagery: frame 0 photo by Tom Fisk (Pexels), Huairou, 2018. Day: contains modified Copernicus Sentinel data 2024. Night: NASA Earth Observatory images by Joshua Stevens, using Suomi NPP VIIRS data from Miguel Román, NASA's Goddard Space Flight Center (Black Marble 2016). Wall line: © OpenStreetMap contributors (ODbL).
Sources: Yang Liwei's account: Xinhua / China Daily, October 2003. NASA Earth Observatory on seeing the wall from orbit. Beijing at night from the ISS: ISS026-E-10155, image courtesy of the Earth Science and Remote Sensing Unit, NASA Johnson Space Center.
Animation made by me, every number double-checked. No AI-generated images or video. AI assists with production; the idea, design and final check are mine.
• Real photos: from Pexels, Copernicus Sentinel-2 and NASA, public domain or openly licensed, credited above. Never AI-made or AI-altered (the gold line is drawn by my own code).
#greatwall #china #space #iss #nasa #science #earth #shorts
```
## Hashtags
`#greatwall #china #space #iss #nasa #science #earth #shorts`
Instagram: add `#reels #sciencefacts #spacefacts`; skip `#shorts`.
## Pinned comment
> What did you guess? (A 6 m wall from 420 km is 1/20 of what your eye can resolve.)
Ready replies:
- **"Astronauts say they've seen it."** Some reports turned out to be rivers, roads or canals, which are wider or
  contrast more with the land. From low orbit, under perfect light and knowing exactly where to look, a few sections
  may be glimpsed in photos taken with long lenses; the naked eye at 420 km has 1/20 of the resolution needed.
- **"Why does the line disappear so early?"** It fades by the real wall's contrast: the wall is only about 16 levels
  (of 255) different from the hills around it. Once it covers a tenth of a pixel, that is under 2 levels: invisible.
- **"Is the gold line to scale?"** Yes. It is 6 m wide at every height (344 px in the first frame, 1 px at 20 km,
  1/20 px at 420 km), and never drawn wider than that.
- **"You can see cities but not the wall?"** Yes: Beijing at night covers thousands of km² and glows hundreds of times
  brighter than the dark land around it. The wall is a 6 m strip of stone.
## Cover frame
Use frame 0: the question over the gold-painted wall in the forest, counter at 60 m. It doesn't give the answer
away. Never use anything from 12.5 s on (the night frame is the answer).
## Related video
This is a standalone reel; there's no long video on this topic yet. Set the Short's **Related video** to the closest
one: *Fold paper 42 times and it reaches the Moon* (paper_fold: a real place climbing to space). Pin a second comment
linking it: "Another climb to space: [related video]". On Instagram, link it in the bio or a story.
## What's checked (`python verify.py`)
- One eye-pixel (1 arcminute) from 420 km = 122.2 m; a 6 m wall fills 0.0491 of it = 1/20 (4-7 m: 1/31 to 1/17).
- The lens: the centre pixel is 1 arcminute, so the 420 km frame shows 132 × 235 km of ground.
- Frame 0 is at 60 m (photo scale measured from people and steps: 0.019 m per photo px); the wall is 344 px wide.
- Fake-out: at 20 km the gold wall is 1.03 px wide; Sentinel-2 is upsampled 1.72× there (≤ 2).
- The fade: below 1 px the gold's opacity is w^1.772, so the thread is never fainter than the real wall (15.6 levels
  above the hills, measured on Sentinel-2) would be; it drops below 2 levels at 244 km and adds 0.77 at 420 km.
- Night: 6,227 km² of the payoff frame is lit; Beijing's centre is 255 vs the wall's ridge 12 levels.
- Beijing's centre sits 59 km S and 13 km W of the wall, in the lower third of the payoff frame.
- The counter is the camera's altitude on every key (worst 0.22%); it only rises until the payoff.
- Payoff at 12.5 s (76%), held 2.5 s, end 4.0 s after it, on a hit. The last frame returns to frame 0.
- Decisive difference: 95.1% of one eye-pixel at 420 km is not wall.
- Kit checks: cuts on the beat grid, onsets, format, −14 LUFS, frame 0 at feed size. The safe-zone check flags the
  imagery's own texture (villages and roads at the top, Beijing's lights at the bottom); no text sits in those bands.
## Stylised (say so if asked)
- **The gold line** is the OSM wall line painted at its true 6 m width. On the frame-0 photo the wall's own stone is
  tinted gold through a brightness ramp (the steps, people and trees stay as photographed).
- **The 0.5-10 m gap** has no licence-clean imagery, so it is crossed by a fast zoom with motion blur (1.5-2.5 s).
- **The day-to-night flip** puts NASA's 2016 night map in the same frame; the day imagery is from July 2024.
- **The reverse dive** at the end is the same camera in reverse, back to frame 0.
