# Upload: einstein_tile_reel (reel v2, 0:21, 1080×1920)

One file: `einstein_tile_reel.mp4`, with my own synthesized track (glass snapping onto glazed tiles, porcelain clatter as
the floors flip, a bowed cello, a dull glass "tunk" for every slide that doesn't fit, a glass crackle as the misfits flare,
porcelain cascades as the clusters light up, landing on a held D-major chord; −14 LUFS). Use it everywhere (YouTube Shorts,
Instagram, TikTok, X, the website). v1 (0:20, it ended on "Who found it?") is kept as `einstein_tile_reel_v1.mp4`.
**If v1 is already posted, post v2 as a new Short:** the ending changed completely (it now shows why).

The picture is cut to a 120 BPM grid (beat 0.5 s, bar 2 s), counted from **0:00**:
- **0:00** a glass sheet carrying an amber tracing of the floor hovers over sunlit square tiles: "Find where it repeats"
- 0:00.5 it lands and snaps: MATCH 100% · 0:01 slide one tile: snap · "Slide it till it fits"
- 0:01.5 the floor flips to hexagons (snap at 0:02) · 0:02.5 bricks (snaps at 0:03 and 0:03.5)
- **0:04 the floor flips to ONE SHAPE**, the hat (the dark tiles are its mirror image)
- 0:04.5–0:08 eight slides, one per beat, further each time: MATCH 7.9% → 37.7% → 54.0% → 64.0% → 75.0% → 80.0% → 87.0% → 88.4%
- 0:08–0:11.5 the best slide is checked across the whole floor while the camera cranes up to top-down
- **0:12 the payoff:** every tile that doesn't fit flares red at once, a bright front racing out to the edges, as the camera
  pulls back: "It never repeats. Ever." (held to 0:14.3)
- **0:14.5–0:17.5 the why:** the tracing fades and the floor's own clusters light up, one size per half bar, each made of
  the size below: "Shapes inside shapes, forever."
- **0:17.5 the biggest clusters land** on a held chord; 0:18.5 a quiet "Full story → full video"; held to 0:21, then the
  reel starts again at frame 0 (a hard cut on frame 0's tap; no seamless loop: the ending lands first)

Cover: `thumbnail.png` (frame 0: the glass tracing hovering over the square tiles, "Find where it repeats"). It doesn't give
the answer away. If you can't upload a cover, pick the frame at 0:00. **Never pick 0:08 or later:** the red tiles, 88.4% and
the clusters are the answer.

## Title
1. **Slide it until it fits. This floor never lets you. 🧩** ← recommended
2. Find where this floor repeats (you can't)
3. Squares repeat. Hexagons repeat. This one tile never does.

## Description (paste as is)
```
Trace a tiled floor onto a sheet of glass, then slide the glass. On squares, hexagons or bricks, every line lands back on a joint after one tile: the floor repeats. That's what repeating means: the whole floor lines up with itself.

Now the floor is a single shape, the "hat". I tried every slide that could possibly work on this 54,289-tile floor (1,918 of them). The best one lines up 88.4% of the tiles. None reaches 100%, and on a floor that runs forever none ever will: that was proved in 2023.

Why? The hats group into clusters, the clusters into bigger clusters, and so on without end. A slide that lined up the whole floor would have to line up the clusters of every size at once, and they keep getting bigger. Small patches of a hat floor do turn up again and again; the whole floor never lines up with itself.

The shape was found in 2022 by David Smith, a retired print technician, after mathematicians had searched for about 60 years. Full story → full video on the channel.

About the picture: every floor is generated, never drawn: square, hexagon and brick lattices, and the hat floor from the authors' own building rules (54,289 tiles; the dark ones are mirror images of the light ones). Each MATCH figure is calculated over the whole floor, not just what's on screen: a tile counts when its traced outline lands exactly on a tile of the same shape and turn. Only tiles inside the complete part of the floor are compared, which is why the last slide checks 21,954 of them. The cluster outlines are the floor's real clusters (from the same building rules), drawn along the joints between tiles; four sizes are shown.

Sources: "An aperiodic monotile", D. Smith, J. S. Myers, C. S. Kaplan, C. Goodman-Strauss (2023): arxiv.org/abs/2303.10798
Sound: synthesized for this video.

#maths #einsteintile #tiling #geometry #math #puzzle #science #shorts

Animation made by me, every number double-checked. No AI-generated images or video. AI assists with production; the idea, design and final check are mine.
```

## Hashtags
`#maths #einsteintile #tiling #geometry #math #puzzle #science #shorts`
Instagram: add `#reels #mathfacts #satisfying`; skip `#shorts`.

## Pinned comment
> There has to be a repeat somewhere… right? 👀 I checked all 1,918 slides that could work: the best fits 88.4%. Small patches do come back, but the whole floor never lines up, because its clusters keep nesting inside bigger ones. Who found the shape, and how the proof works: full video → *One Tile That Never Repeats* (linked above).

## Link the full video
- YouTube: set the Short's **Related video** to *One Tile That Never Repeats* (einstein_tile). That makes "full video on the channel" true. Add the Short to the **Shapes & Space** playlist (the long video's playlist).
- Instagram: put the long video link in the bio or a story. The description says "full video", not "link".

## Settings
Category **Education** · Audience **No, not made for kids** · Altered/synthetic content: **No** (an animated diagram of a real tiling, not realistic people or events).

## Ready replies (likely comments)
- *"I can see the same bit twice!"* You're right, small patches repeat, over and over. What never happens is the whole floor lining up with a shifted copy of itself. That's what the glass tests: it carries the tracing of the entire floor.
- *"Maybe it repeats further out."* The 2023 proof covers every distance: no slide, however long, ever lines up a hat floor with itself. For the reel I tested every slide that could work, up to about 40 tiles away, on a 54,289-tile floor.
- *"88% is close!"* Close, but the red bands never go away: some part of the floor always refuses to line up. The full video shows the proof.
- *"How do you know the clusters go on forever?"* Each size is built from the size below by the same rule, so the rule can always be applied once more. The full video walks through it.
- *"The dark tiles are a different shape."* They're the same tile flipped over (a mirror image). The spectre, which needs no flipping, is in the full video.
- *"Who found it?"* David Smith, a retired print technician from Yorkshire, in 2022. Full video on the channel.

## What's checked (`python verify.py`)
- **The floor:** it's the long video's (54,289 hats, 6,912 mirrored), built from the authors' metatile rules.
- **The periodic floors:** every square, hexagon and brick slide is a lattice vector, so every traced tile lands on a tile (MATCH 100%).
- **Every hat slide, recomputed independently** (a k-d tree per tile pose, not the timeline's hashing): 7.9% → 37.7% → 54.0% → 64.0% → 75.0% → 80.0% → 87.0% → 88.4%, none 100%, each better than the last, and the readouts show these figures.
- **No slide fits:** all 1,918 slides that move the centre hat onto a hat of the same pose (up to 121 units, about 40 tiles) are tested; the best is 88.36%, the reel's last slide.
- **The counter** ends on 21,954 tiles checked and 88.4%.
- **What the viewer sees:** red tiles show in the clear part of the picture at every landing; from 0:12 to the end every corner of the top-down view is on the complete floor (no edge of the generated floor shows).
- **The clusters:** levels 1–3 group exactly the same hats as the long video's export; every border is recomputed from that export's tiles (75,192 / 36,342 / 17,652 joints, an exact match), lies on a real joint, and every level-4 border lies on a level-3 border.
- **The ending:** frame 0 shows only its line and floor label; the payoff lands at 0:12 (57%) and is held 2.5 s; the why lands at 0:17.5 and is held 3.5 s; the loudest moments are the payoff and the landing, and the last 2 s hold (a chord, not a fade).
- **Text:** at most 3 items on screen at once; everything ≥ 42 px; every caption measured in its real font (Baskerville Old Face, Tahoma) at its size and position, and the "mirror image" label along its projected path, all clear of the top 220 px, the bottom 420 px and the right 140 px.
- **Kit checks:** my cut sounds land on every beat event; format, −14 LUFS loudness; frame 0 saved at feed size in `build/thumb_200.png`.
