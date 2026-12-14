# YouTube upload: time_dilation

> **LIVE: thumbnail test (overhaul 2026-12-13).** The video is already up; this is what to change in Studio.
> - **Title:** keep "Your Watch Ticks Slower When You Run" (no change).
> - **Studio steps:** Content → click the video → Details → Thumbnail → *Test & compare* → keep the current thumbnail (thumbnail_D.jpg) as the first one → add `thumbnail_v2_A.jpg` and `thumbnail_v2_B.jpg` from this folder → Done → Save. If a test is already running on this video, let it finish first.
> - New A: "ONE IS BEHIND": two identical wristwatches, one a little behind. New B: "7 µs LATE EVERY DAY": a GPS satellite over the Earth (the video's proof).
> - Leave the test until Studio names a winner (up to 2 weeks), then keep the winner. If Studio doesn't offer Test & compare on this video, switch to `thumbnail_v2_A.jpg` and compare click-through rate over the next 14 days in Analytics → Reach.

- **File:** `time_dilation.mp4` (4:22, 1920×1080 landscape: a regular video, not a Short)
- **Playlist:** Impossible Physics (new playlist; chaos_pendulum joins it later)

## Title (pick one)
1. **Your Watch Ticks Slower When You Run** ← recommended (2026-12-13: four other titles opened with "Why")
2. Why Moving Clocks Run Slow (and How Muons Prove It)
3. The Particle That Shouldn't Reach the Ground

## Description (paste as is)
```
Your watch and mine don't tick at the same rate. They never have. And tiny particles passing through your body right now are the proof.

Muons are born 15 km up and live only about two millionths of a second, far too short to reach the ground. Yet dozens pass through you every second. We build the simplest clock there is, a flash of light between two mirrors, and show why moving clocks must run slow.

Chapters
0:00 Do all clocks tick the same?
0:12 The muon problem
0:51 Something has to give
1:06 The light clock
1:18 Light's strangest rule
1:38 A moving clock
2:11 How much slower? (Pythagoras)
2:42 Back to the muon
3:06 The muon's point of view
3:35 GPS: the proof in your pocket
3:56 The faster you move through space…

The math in this video
• Slow-down factor: 1 / √(1 − v²/c²), straight from the light clock's right triangle.
• 50% of light speed: about 15% slow. 90%: over twice as slow. 99%: about 7 times.
• A muon at 99.8% of light speed: its 2.2 µs lifetime stretches to about 35 µs, enough to cross over 10 km.
• GPS satellites: their speed alone makes their clocks fall behind by about 7 µs a day.

HOW THIS VIDEO WAS MADE
• My part: I choose the topic, check the facts against the sources above, review and approve the script, and review every scene before it goes out.
• Visuals: every animation is made by me for this video. No AI-generated images or video.
• Maths: every number on screen is calculated and double-checked before it's animated.
• Where AI helps: drafting the script and assisting with production, all reviewed by me. The narration is a synthetic voice.

Music: Reflective Realm Retreat – Our Last Moments

#physics #relativity #timedilation
```

## Tags (Tags field)
time dilation, special relativity, why moving clocks run slow, muon experiment, muons, light clock, einstein relativity explained, speed of light, lorentz factor, length contraction, gps relativity, physics explained, physics animation, numberstruck

## Thumbnail (A/B test)
- **`thumbnail_A.jpg`**: "TIME SLOWS DOWN" (frame at 1:45)
- **`thumbnail_B.jpg`**: "IT SHOULD BE DEAD" (frame at 0:20)
- **`thumbnail_C.jpg`**: "ONE IS SLOWER" (the two wristwatches, frame at 4:04): the test partner (review 2026-12-11: A and B were too abstract at phone size)
- **`thumbnail_D.jpg`**: "THEY SHOULDN'T REACH YOU" (muons raining through a person, frame at 0:46): **start with D** (2026-12-13: under the new title, C's "slower" would repeat it; D adds the muons)
- Upload D, then click **Test & compare** and add C. C and D come from `time_dilation.mp4` (`src`), with the burned caption masked. YouTube shows both and keeps the one with more watch time (takes days to 2 weeks). Remake: edit `thumbs.json`, run `python core/thumbnail.py videos/time_dilation`.

## Pinned comment
`If time slows when you move, why don't you feel it? (Hint: you would, at 99% of light speed.) 👇`

## Settings
Category **Education** · Audience **No, not made for kids** · Language English · Altered/synthetic content: **No**
· Licence Standard · End screen: subscribe + `planets_gap`.

## Ready replies (likely comments)
- *"GPS clocks actually run FAST."* Both are true. Speed slows them by about 7 µs a day (this video's effect); weaker gravity up there speeds them up by about 45 µs a day (general relativity). Net: about 38 µs a day fast, and engineers correct for both.
- *"Then the muon sees our clocks slow down."* Yes, motion is relative. From the muon's side, the 15 km of air shrinks instead, and both stories agree it reaches the ground.
