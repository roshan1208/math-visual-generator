# YouTube upload: fourier_draw

> **Quick upload.** Title 1 · thumbnail first: `thumbnail_v2_A.jpg` ("CIRCLES DREW THIS": a chain of gold rings finishing a glowing pink cat, cobalt blue) · add `thumbnail_v2_B.jpg` in Test & compare ("CORNERS FROM CIRCLES": a chrome ring chain closing a glowing cyan square, tangerine). Leave the test running its full 1–2 weeks. Upload `fourier_draw_4k.mp4` (HD file `fourier_draw.mp4` is the master). Subtitles: `fourier_draw.en.srt` (English, exact script). Schedule the upload 2–3 h before the US audience peak (about 3:30–5:30 am IST).
> **Optional before upload:** subtitles: `python core/captions_srt.py videos/fourier_draw` writes `fourier_draw.en.srt` (not made yet). 4K master: `fourier_draw_4k.mp4` is already in the folder (3840×2160, 4:24, made 2026-12-21 12:46, not by this chat); remake it with `python core/master4k.py videos/fourier_draw` only if the HD file changes. Don't commit it.

- **File:** `fourier_draw_4k.mp4` (4:24, 3840×2160, 60 fps, landscape: a regular video, not a Short); HD master `fourier_draw.mp4`
- **Audio (measured 2026-12-21, not fixed):** integrated −13.9 LUFS (on target), true peak **+0.6 dBTP** (sample peak −0.3 dBFS), so a few inter-sample overs. Probably inaudible after YouTube's encode; a −1 dBTP limiter pass would remove them (ask before any re-render).
- **Playlist:** Shapes & Space (or Shapes & Paths, if that's the one made for moving_sofa; use one name)

## Title (pick one)
1. **Spinning Circles Can Draw Anything. Almost.** ← recommended (43 chars)
2. **How 300 Spinning Circles Draw a Cat (Fourier Series)** (52)
3. **Why Round Circles Can Draw a Sharp Square** (41)

## Description (paste as is)
```
Three hundred circles, each one just spinning at its own steady speed. Together, they drew a cat.
A circle has no corners. So how do round things make pointy ears, thin whiskers and a sharp little tail, and is there anything they can't draw?

We find out in three challenges: an oval, a square and a cat. Then we find the one thing the circles can't do: lift the pen.

Chapters
0:00 Three hundred circles, one cat
0:19 How do you get corners from circles?
0:42 Circles can draw almost anything
0:56 Challenge one: not a circle
1:19 Why: spinning arrows that add and cancel
1:37 Challenge two: a square
1:58 Big slow circles, small fast ones
2:16 The spin-art trick
2:40 Why it works: one circle freezes
2:55 Challenge three: the cat
3:11 Lift the pen
3:22 The spike that never shrinks
3:40 The honest answer
3:55 Fourier, and your phone

The math in this video
• One circle spinning forwards plus a smaller one spinning backwards at the same speed draws an oval: half-width = the two radii added, half-height = one minus the other.
• A square needs only the speeds 1, −3, 5, −7, 9, …; each new circle is smaller and faster. With 50 circles the drawing is never more than 0.3% of a side away from the square.
• To find a circle: spin the drawing backwards at that circle's speed and take the balance point (the average). That one circle stands still; every other one averages out to zero.
• The cat: 10 circles miss by 13.6% of its width, 50 by 2%, 300 by 0.3%.
• Lifting the pen makes a jump. Near a jump the circles overshoot by about 9% of the leap (the Gibbs phenomenon). More circles make the spike thinner, never shorter. Henry Wilbraham described it in 1848; J. Willard Gibbs again in 1899.
• Joseph Fourier presented his heat work in 1807. JPEG photos use the discrete cosine transform and MP3/AAC audio a modified version of it: cousins of the Fourier series.

HOW THIS VIDEO WAS MADE
• My part: I choose the topic, check the facts against the sources above, review and approve the script, and review every scene before it goes out.
• Visuals: every animation is made by me for this video. No AI-generated images or video.
• Maths: every number on screen is calculated and double-checked before it's animated.
• Where AI helps: drafting the script and assisting with production, all reviewed by me. The narration is a synthetic voice.

Music: Vibe Tracks – Faith

#math #FourierSeries #epicycles
```

## Tags (Tags field)
fourier series, fourier transform, epicycles, spinning circles drawing, circles draw anything, fourier drawing, drawing with circles, gibbs phenomenon, joseph fourier, square wave, complex numbers, math visualization, math explained, math animation, numberstruck

## Thumbnails (A/B test)
- **`thumbnail_v2_A.jpg`**: "CIRCLES DREW THIS": a chain of polished gold rings (the video's real circles for the cat, big to small) with its pen finishing a glowing hot-pink neon cat; cobalt-blue background, yellow accent.
- **`thumbnail_v2_B.jpg`**: "CORNERS FROM CIRCLES": chrome rings (the video's 50 circles for the square) closing a glowing cyan square at a sharp corner; tangerine background, cyan accent.
- **Start with A.** Test & compare with B for its full 1–2 weeks (48 h is noise at our view counts). Remake: edit `thumbs_v2.json` (shot: `three/src/shots/thumb_fourier_draw.tsx`, geometry from `thumb_hook.py`), run `python core/thumb_make.py videos/fourier_draw --final`.

## Pinned comment
`The whole trick is at 2:40: spin the paper along with one circle and that circle freezes, while every other one averages out to nothing. But the 9% spike at 3:22 never goes away. So can circles really draw anything, or does a drawing with a scar not count?`

## Settings
Category **Education** · Audience **No, not made for kids** · Language English · Altered/synthetic content: **No** (animated graphics, no realistic people or events) · Licence Standard · Subtitles: upload `fourier_draw.en.srt` as English.
**End screen (last ~20 s, 4:04+):** the closing line names no video, so one video element = `infinite_hotel` (published, the channel's best long-form performer), one subscribe element, nothing else. If `coin_rotation` (a coin rolling round a coin: circles on circles) is published by then, use it instead. Add a card at 3:55 pointing to the playlist.
**Schedule** (don't publish manually): 2–3 h before the peak in Studio > Audience > "When your viewers are on YouTube"; for our US-heavy audience that's about 3:30–5:30 am IST, not evening IST.

## Ready replies (likely comments)
- *"This is the Fourier transform."* Close: a fixed drawing that repeats uses a Fourier series (a list of separate speeds); the Fourier transform is the version for signals that don't repeat.
- *"Why exactly 9%?"* For a jump of size 1 the overshoot is about 0.0895, a fixed constant that comes from the shape of the sum near the jump, not from how many circles you use. It's called the Gibbs phenomenon.
- *"If the spike never shrinks, how is it 'exact'?"* The spike gets thinner and thinner, so its area goes to zero: the drawing as a whole gets as close as you like. It's only the very tip at the jump that keeps overshooting.
- *"Can't you just use two chains for the eyes?"* Yes, any separate piece can get its own chain. The video's point is one chain, one unbroken line.
- *"Does my phone really use this?"* JPEG photos are stored as sums of cosine waves (the discrete cosine transform), MP3 and AAC audio a variant of it: cousins of the same idea, not exactly these circles.
