# Upload: square_drill_reel (reel, 0:24, 1080×1920)

Two files, same picture:

| File | Sound | Use it for |
|---|---|---|
| `square_drill_reel.mp4` | my own synthesized track: deep wood-shell drums, the drill's motor whine tuned to the bit's spin (it dives two octaves on the drop and climbs back), a maple clack each time the plank lands, a thunk as the bit bites, sawdust hiss, glass chimes for the x-ray (−14 LUFS) | **the default upload** (YouTube Shorts, Instagram, TikTok, X, the website) |
| `square_drill_reel_trendsync.mp4` | only my quiet cut sounds: the frame-0 drum, the plank clacks, the bit-drop thunks, the type-on keys, the x-ray hit (−24 LUFS) | Instagram Reels / YouTube Shorts with a **trend sound attached in-app** |

The picture is cut to a 120 BPM grid (beat 0.5 s, bar 2 s), counted from **0:00**:
- **0:00** the bit rises out of a fresh square hole (the drum on frame 0); "…makes square holes"
- 0:00.5 the bit drops into the oak, then a bore on every bar: the plank clacks forward on the 16th before, the bit bites on the beat
- 0:04 "Fake or real?"
- 0:08 double time: a bore every second, the riser
- **the drop at 0:12: x-ray.** Wood and steel turn to glass, the spin slows down, the camera moves overhead
- 0:13.5 the triangle's outline leaves a trail that fills the square · 0:15 "A triangle cuts the square." · 0:16 "corners: 98.8% cut"
- 0:17.5 back to wood · 0:18 "Why a triangle? / Full video" · 0:20 two more bores · 0:22 "This triangle…"

The reel loops: "This triangle…" runs into frame 0's "…makes square holes", and the plank, the bit and the camera at 0:24 are exactly where they are at 0:00.

## Attaching a trend sound in-app (optional)

Pick a trending sound at **120 BPM** (60 and 240 BPM also line up) with a clear drop. Our drop is at 0:12, six bars in.

**Instagram (Reels)**
1. New Reel → pick `square_drill_reel_trendsync.mp4`. Don't trim it; the full 24 s is the loop.
2. Tap **Audio** (♫) → search for the sound, or open a Reel that uses it → **Use audio** → choose this video.
3. Drag the sound's start so that **its drop lands at our 0:12**: start the sound 12 s before its drop. If it has no clear drop, start it on a downbeat at 0:00.
4. **Mix / Controls:** trend sound 100, "Camera audio" (my cut sounds) about 30–50.
5. **Check sync before posting:** the bit-drops at 0:00.5, 0:02.5, 0:04.5 should land on its beats, and the glass on its drop at 0:12. If they drift, move the start point.
6. Cover: **Edit cover → Add from camera roll → `thumbnail.png`** (frame 0: the drill head over a pale oak plank, a crisp square hole beside it, "…makes square holes"). It doesn't give the answer away. If you can't upload a cover, pick the frame at 0:00. **Never pick 0:12–0:17.5:** the triangle in the square guide is the answer.

**YouTube Shorts**
1. In the YouTube app: Create → Short → upload `square_drill_reel_trendsync.mp4` → **Sound** → pick the sound and set its start the same way (drop at 0:12).
2. **Volume:** "Original sound" about 30%, "Added sound" 100%.
3. Check sync at 0:00.5 and 0:12 before you post.
4. If you don't attach a sound, upload `square_drill_reel.mp4` instead (self-contained).

## Title
1. **This drill makes square holes. Fake or real? 🟧** ← recommended
2. A drill that cuts a square hole (it's real)
3. How does a spinning bit cut a square?

## Description (paste as is)
```
A drill that makes square holes. It only spins, so how?

It's real. The bit isn't round: it's a Reuleaux triangle, a "triangle" with curved sides that is the same width in every direction. Spin it inside a square guide and it touches all four sides at every moment, so it sweeps out a square. Its centre has to wobble on a small path as it turns (a floating chuck lets it), and the corners come out very slightly round: it cuts 98.8% of the square.

Why does a triangle make a square, and which other shapes can do it? → full video on the channel.

About the picture: the x-ray is slowed down, and the drill head is simplified (the square guide sits inside the round housing). The bit's path, the trail and the rounded corners are calculated exactly, not drawn by eye.

Sources: Harry J. Watts, US patents 1,241,175 ("Floating tool-chuck") and 1,241,176 ("Drill or boring member"), both 25 September 1917 (Watts Brothers Tool Works). Swept area 2√3 + π/6 − 3 ≈ 98.77% of the square: see Bryant & Sangwin, "How Round Is Your Circle?" (2008), ch. 10. Constant width: Barbier, J. Math. Pures Appl. (2) 5 (1860).
Sound: synthesized for this video.

Animation made by me, every number double-checked. No AI-generated images or video. AI assists with production; the idea, design and final check are mine.

#maths #geometry #engineering #reuleauxtriangle #math #satisfying #science #shorts
```

## Hashtags
`#maths #geometry #engineering #reuleauxtriangle #math #satisfying #science #shorts`
Instagram: add `#reels #mathfacts #woodworking`; skip `#shorts`.

## Pinned comment
> Fake or real? 👇 (It's real: a 1917 patent.) Why a triangle makes a square is in the full video.

## Link the full video
- YouTube: set the Short's **Related video** to *The Drill That Makes Square Holes* (square_drill). That makes "→ full video on the channel" true. Add the Short to the **Shapes that shouldn't work** playlist (the long video's playlist).
- Instagram: put the long video link in the bio or a story. The description says "full video", not "link".

## Settings
Category **Education** · Audience **No, not made for kids** · Altered/synthetic content: **No** (an animated diagram of a real tool, not realistic people or events).

## Ready replies (likely comments)
- *"Fake."* It's real: Harry Watts patented it in 1917 and Watts Brothers sold the bits for decades. The bit is a Reuleaux triangle running in a square guide.
- *"The corners aren't really square."* Right, and the reel shows it: the triangle cuts 98.8% of the square and leaves the corners very slightly round.
- *"Why doesn't it just cut a circle?"* A round bit cuts a circle because its centre stays put. This one's centre wobbles on a small path (the floating chuck lets it), and its constant width keeps it touching all four walls.
- *"Is that the same shape as a 50p coin?"* Same idea: the 50p is a Reuleaux heptagon, constant width, so it rolls through coin slots like a circle.
- *"Can it drill other shapes?"* Yes, with other constant-width bits and guides: Watts' own brochure covers hexagon, octagon and pentagon holes. The full video races them.

## What's checked (`python verify.py`)
- **The maths:** the bit is a curve of constant width 1; at every angle it touches all four sides of the 1 × 1 guide; one 120° step sweeps 98.79% of the square (rasterised), against the exact 2√3 + π/6 − 3 = 98.770%, so the label "98.8% cut" is right.
- **The machine:** the plank only feeds while the bit is clear of the wood; the housing never touches the plank; the hole being bored is exactly as deep as the bit has gone.
- **The seam:** the plank feeds exactly 10 spacings (two grain tiles), the bit turns a whole number of 120° steps (79), its height and spin rate are continuous, and the camera has the same pose and drift on both sides. Every overlay except frame 0's line has gone before that line types on.
- **Safe zones:** every main line measured in Candara Bold at its size and position clears the top 220 px, the bottom 420 px and the right 140 px.
- **Kit checks:** my cut sounds land on all 29 beat events in both mixes. Both exports pass format, loudness and the loop check. Frame 0 is saved at feed size in `build/thumb_200.png`.
