# YouTube upload: chaos_pendulum

> **Quick upload (thumbnail overhaul 2026-12-13).** Use these when you upload.
> - **Title:** Two Pendulums, a Billionth of a Degree Apart. Then This.
> - **Thumbnail to upload first:** `thumbnail_v2_B.jpg` ("NOBODY TOUCHED IT": a thousand pendulums from one start, fanned into a rainbow (the video's own simulation))
> - **Add in Test & compare:** `thumbnail_v2_A.jpg` ("SAME START": two chrome double pendulums whose light trails have split)
> - Title kept: the number is the hook. B shows the result of the 'then this', A the two machines; neither repeats the title's words.
> - Old `thumbnail_A/B.jpg` are kept but superseded. The files are in this folder. Leave the test running 1–2 weeks.

- **File:** `chaos_pendulum.mp4` (3:13, 1920×1080 landscape: a regular video, not a Short)
- **Playlist:** Impossible Physics (the playlist time_dilation starts; use the same name)

## Title (pick one)
1. **Two Pendulums, a Billionth of a Degree Apart. Then This.** ← recommended
2. Why a Billionth of a Degree Ruins Every Weather Forecast
3. Chaos: Why a Tiny Difference Doesn't Stay Tiny

## Description (paste as is)
```
Two double pendulums. Same arms, same weights, same drop. One starts a billionth of a degree higher. For fifteen seconds they move as one. Then they go completely different ways.

No wind, no friction, nobody touched them. So where did all that difference come from? Three clues, one rule: the gap doesn't add. It multiplies.

Chapters
0:00 Two pendulums, a billionth of a degree apart
0:10 Fifteen seconds, then this
0:27 Clue 1: take away the second arm
0:47 Clue 2: the elbow
1:05 Clue 3: the gap doubles
1:19 Case closed: it multiplies
1:31 Start them a thousand times closer
1:49 A thousand pendulums
2:01 1961: Lorenz goes for coffee
2:26 Why forecasts fade at about two weeks
2:46 It's called chaos

The math and physics in this video
• On average, the gap between the two double pendulums doubles about every half second (from our simulation of these exact pendulums).
• 30 doublings is 2³⁰ ≈ 1.07 billion, so a billionth of a degree grows to whole degrees in about 30 half-seconds, or 15 seconds.
• Starting 1,000 times closer buys only about 10 doublings (2¹⁰ = 1,024): in our run, less than four extra seconds.
• A single pendulum is not chaotic: its gap grows a little each swing, not by doubling. After a minute it's still only about a ten-millionth of a degree.
• In 1961 Edward Lorenz re-ran a weather simulation, typing 0.506 instead of 0.506127, a difference of about 1 part in 4,000. The new run soon looked completely different (J. Gleick, Chaos, 1987; E. Lorenz, The Essence of Chaos, 1993).
• Daily weather forecasts lose their skill at roughly two weeks (Lorenz 1969; Zhang et al., Journal of the Atmospheric Sciences, 2019).
• The simulation is frictionless and fully deterministic: the same start always gives the same motion. Chaos isn't randomness.

HOW THIS VIDEO WAS MADE
• My part: I choose the topic, check the facts against the sources above, review and approve the script, and review every scene before it goes out.
• Visuals: every animation is made by me for this video. No AI-generated images or video.
• Maths: every number on screen is calculated and double-checked before it's animated.
• Where AI helps: drafting the script and assisting with production, all reviewed by me. The narration is a synthetic voice.

Music: Sonidos De Truenos y Lluvia – Chill Rain Music

#physics #chaos #ButterflyEffect
```

## Tags (Tags field)
double pendulum, chaos theory, butterfly effect, sensitive dependence on initial conditions, edward lorenz, why weather forecasts fail, weather forecast two weeks, chaotic system, exponential growth, physics explained, physics simulation, math animation, numberstruck

## Thumbnail (A/B test)
- **`thumbnail_A.jpg`**: "SAME START." (frame at 0:19: the teal and pink pendulums flung in opposite directions): **start with A**. The title says how tiny the starting gap is, and the thumbnail shows them completely apart, so the viewer wants to know how.
- **`thumbnail_B.jpg`**: "NOT RANDOM." (frame at 2:00: the 1,000 pendulums bursting into a flower of colour): the test partner. It's the prettiest frame in the video, and the words disagree with what the viewer sees.
- Upload A, then click **Test & compare** and add B. YouTube shows both and keeps the one with more watch time (takes days to 2 weeks). Remake: edit `thumbs.json`, run `python core/thumbnail.py videos/chaos_pendulum`.

## Vertical trailer (a YouTube Short)
- **`chaos_pendulum_vertical.mp4`** (27 s, `under` layout): the hook to the cliffhanger (0:00–0:27). It shows the pendulums split, asks "So where did all that difference come from?", ends on "Three clues." and shows the FULL STORY card.
- Upload it as a Short and set its **Related video** to the full video. Remake: `python core/trailer.py videos/chaos_pendulum` (its settings are in script.json under "trailer").

## Pinned comment
`A thousand times closer bought less than four extra seconds. How much extra time did you expect it to buy?`

## Settings
Category **Education** · Audience **No, not made for kids** · Language English · Altered/synthetic content: **No**
(animated simulation, not realistic people or events) · Licence Standard · End screen: subscribe + `time_dilation`
(the other Impossible Physics video; use `wagon_wheel` until time_dilation is up) · Add a card at 2:01 pointing to the Impossible Physics playlist.

## Ready replies (likely comments)
- *"Real pendulums have friction."* True. Friction slowly takes energy away, but while they're still swinging hard the gap keeps doubling. We left friction out so the rule is easy to see; with it, they still split.
- *"So this is the butterfly effect?"* Yes. The name comes from Lorenz's 1972 talk, "Does the flap of a butterfly's wings in Brazil set off a tornado in Texas?" The doubling gap is the part you can measure.
- *"Just use a more precise computer."* Each time you make the start 2 times more precise, you buy one more doubling time, about half a second here. Being 1,000 times more precise buys about 10 doublings. Precision runs out quickly.
- *"If weather is chaotic, how can anyone predict climate?"* Chaos limits a forecast for one particular day. Climate is the average over many years, like the odds of rain in July, and averages can still be predicted.
- *"So it's random?"* No. Run the same numbers twice and you get the same motion every time. The future is fixed by the rules, but you'd have to know the start perfectly to read it.
