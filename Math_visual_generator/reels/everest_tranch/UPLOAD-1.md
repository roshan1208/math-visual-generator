# Upload: everest_trench (standalone reel, 0:17.5, 1080×1920)
One file: `everest_trench_reel.mp4`. The sound is my own synthesis (sonar pings that drop in pitch with depth, a deep
cello-like pad and brass, hull creaks, a landing thump, E minor turning E major at the payoff), mastered to −14 LUFS.
No trend sound.
The loop is a fast crane back up: Everest rises out of the trench to the surface and the cut lands on frame 0, on a hit.
Post at least 30 days from tallest_mountain and earth_smooth (both use Everest).
## Title
1. **Does Everest fit in the deepest ocean? 🌊** ← recommended (a question: Reel v3)
2. I dropped Everest into the Mariana Trench, at true scale
3. Mount Everest vs the Challenger Deep, heights to scale
## Description (paste as is)
```
Does Everest fit in the deepest ocean? I dropped it into the Mariana Trench at true scale.
Everest is 8,848.86 m tall (Nepal and China, 2020). The Challenger Deep, the deepest point of the ocean, is about 10,935 m deep (± 6 m). So with Everest sitting on the floor, its summit is still 2,086 m under the waves.
Surveys disagree by a few tens of metres (10,925 to 10,994 m), but every one leaves about 2 km of water above the summit.
SIMULATION · heights to scale. This compares heights only: Everest's real base is a whole mountain range and the trench is a narrow trough, so it is not a sideways fit. The sinking, the crane and the sediment puff are illustrative.
Sources: Everest height: Survey Department of Nepal and the Chinese government, joint announcement, 8 Dec 2020. Challenger Deep: Greenaway et al. 2021, Deep-Sea Research I 178:103644; also Stewart & Jamieson 2019, Gardner et al. 2014. Everest terrain: Copernicus DEM GLO-30 (© DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018, provided under COPERNICUS by the European Union and ESA). Trench terrain: GEBCO Compilation Group (2020) GEBCO 2020 Grid (doi:10.5285/a29c5465-b138-234d-e053-6c86abc040b9).
Animation made by me, every number double-checked. No AI-generated images or video. AI assists with production; the idea, design and final check are mine.
#everest #marianatrench #ocean #deepsea #geography #science #earth #shorts
```
## Hashtags
`#everest #marianatrench #ocean #deepsea #geography #science #earth #shorts`
Instagram: add `#reels #sciencefacts #oceanfacts`; skip `#shorts`.
## Pinned comment
> What did you guess? Depths differ by tens of metres between surveys, but every one leaves about 2 km.
Ready replies:
- **"Everest is way too wide to fit."** True, and the reel doesn't claim it would. It compares heights only: the
  trench is a narrow trough and Everest's base is a whole range. Stood on the deepest point, the summit would still be
  about 2 km under water.
- **"I read the trench is 11,034 m."** That's an older sounding (1957). Modern surveys measure 10,925–10,994 m. Even at
  11,034 m the summit would have about 2.2 km of water above it, so the answer doesn't change.
- **"Mauna Kea is taller than Everest."** From its base on the sea floor, yes (about 10.2 km). Everest is the highest
  above sea level, which is the height used here.
- **"Is it to scale?"** Yes, vertically: one pixel is about 12 m from the first frame to the last, and the terrain is
  real elevation data (Copernicus for Everest, GEBCO for the trench).
## Cover frame
Use frame 0: the question, Everest standing on the sea surface, the summit counter at 8,849 m. It doesn't give the
answer away. Never use anything from 13 s on.
## Related video
This is a standalone reel; there's no long video on this topic yet. Set the Short's **Related video** to the closest
one: *Fold paper 42 times and it reaches the Moon* (paper_fold, its tower passes Everest on the way up). Pin a second
comment linking it: "Everest is tiny next to this: [related video]". On Instagram, link it in the bio or a story.
## What's checked (`python verify.py`)
- 10,935 − 8,848.86 = 2,086.14 m of water above the summit ("2,086 m").
- With every published depth (10,925–10,994 m) the spare is 2,076–2,145 m, so "about 2 km" holds.
- The GEBCO grid's deepest cell on the drawn cut is 10,937 m, within the survey's ± 6 m.
- The counter is the summit: 8,849 → 0 (6.0 s) → −2,086 m (13.0 s), only falling, and the baked summit reaches every
  counter value on its beat.
- The drawn picture:
  - one fixed true scale from frame 0 to the end (1 px = 12.29 m); the camera only moves up and down;
  - at the payoff the surface is at 600 px, the summit at 770 px and the floor at 1,490 px, all in one frame;
  - the water gap above the summit is 170 px; Everest is 720 px tall (over a third of the frame);
  - the deepest floor stays under the bottom UI band until 12.6 s.
- Payoff at 13.5 s (77%), held 2.5 s, end 4.0 s after it, on a hit. The last frame returns to frame 0.
- Decisive difference: 2,086 m is 24% of Everest's height.
- Kit checks: cuts on the beat grid, onsets, format, −14 LUFS, safe zones, frame 0 at feed size.
## Stylised (say so if asked)
- **Heights only:** the cross-section puts Everest's real profile over the trench's real profile on one vertical
  scale. The widths are not a fit test.
- **Illustrative:** Everest standing on and sinking through the sea surface, the beat-by-beat sink, the sediment puff
  on landing, the marine snow and the rewind.
- **The surface line** is drawn as one hard edge; the water's colour fall-off with depth is softened so the floor still
  reads at 11 km.
