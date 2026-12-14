# YouTube upload: antipodes

> **Quick upload (thumbnail overhaul 2026-12-13).** Use these when you upload.
> - **Title:** Two Opposite Places on Earth Have the Same Temperature
> - **Thumbnail to upload first:** `thumbnail_v2_A.jpg` ("SAME PRESSURE TOO": the Earth with the video's skewer through it, matching tags at both ends)
> - **Add in Test & compare:** `thumbnail_v2_B.jpg` ("HOW RARE?": two thermometers, here and opposite, at exactly the same reading)
> - Title kept: it promises the temperature match; A adds the second, bigger surprise (pressure too); B asks the question the video answers (it isn't rare).
> - Old `thumbnail_A/B.jpg` are kept but superseded. The files are in this folder. Leave the test running 1–2 weeks.

- **File:** `antipodes.mp4` (6:22, 1920×1080 landscape: a regular video, not a Short)
- **Playlist:** Shapes & Space

## Title (pick one)
1. **Two Opposite Places on Earth Have the Same Temperature** ← recommended (54 characters)
2. Right Now, Opposite Ends of the Earth Match Exactly
3. The Borsuk–Ulam Theorem: Opposite Points on Earth Match

## Description (paste as is)
```
Right now, two places on exact opposite sides of the Earth have the same temperature. Not roughly. Exactly.
And I can prove it without checking a single thermometer, using one idea about two lifts in a building.

Chapters
0:00 Two opposite places, one temperature
0:38 What counts as opposite?
0:57 Opposite in almost everything
1:24 The lift puzzle
1:53 Turning a skewer around the equator
2:39 The two-pen weather drum
3:14 Any path, any moment
3:53 Temperature and pressure at once
4:21 The line of matching places
5:11 The double match
5:31 The Borsuk–Ulam theorem
6:01 Right now, somewhere

The math in this video
• Madrid's antipode (40.42° S, 176.30° E) is on New Zealand's North Island, 2.5 km from Weber. The antipode of the centre of the contiguous US (Lebanon, Kansas) is open Indian Ocean: 402 km from Amsterdam Island, 9,550 km from Beijing.
• Turn a skewer half a turn and its two ends swap places, so "this end minus that end" changes sign. Temperature has no jumps, so by the intermediate value theorem the difference hits zero in between: some opposite pair matches. This works on every great circle.
• The places that match their own antipode form lines that are symmetric through the centre and can't fit in one half of the globe. Slide a skewer along such a line from one point to its antipode: temperatures stay equal while the pressure difference flips sign, so both match somewhere.
• Borsuk–Ulam theorem (Karol Borsuk, 1933, conjectured by Stanisław Ulam): every continuous map from the sphere to the plane sends some pair of antipodal points to the same value. In general, from the n-sphere to n-dimensional space.
• Two is the limit: (temperature, pressure, a third quantity) can avoid every match, e.g. f(p) = p, the point's own x, y, z coordinates.

The weather in the video is illustrative: a smooth made-up field, not real data, so that every number on screen can be checked (27° → 22°, a crossing at 26.19° after a 125.5° turn, a double match at 20.05 °C and 1017.01 hPa between the South Pacific and Arabia). In that weather there are three double-match pairs, not one. An odd count is what the theorem's degree argument predicts for typical (generic) weather.

For the experts: the sliding picture assumes the matching set is a nice curve. The full proof (via mod-2 degree, or the combinatorial Tucker's lemma) needs only continuity. Cousins: the ham sandwich theorem, and Lyusternik–Schnirelmann's covering theorem (1930), an equivalent statement.
Sources: K. Borsuk, "Drei Sätze über die n-dimensionale euklidische Sphäre", Fundamenta Mathematicae 20 (1933) 177–190 · J. Matoušek, "Using the Borsuk–Ulam Theorem" (Springer, 2003) · NGS (geographic centre of the contiguous US) · LINZ (New Zealand place names).

HOW THIS VIDEO WAS MADE
• My part: I choose the topic, check the facts against the sources above, review and approve the script, and review every scene before it goes out.
• Visuals: every animation is made by me for this video. No AI-generated images or video.
• Maths: every number on screen is calculated and double-checked before it's animated.
• Where AI helps: drafting the script and assisting with production, all reviewed by me. The narration is a synthetic voice.

Music: Patrick Patrikios – The Awakening

#math #topology #BorsukUlam
```

## Tags (Tags field)
borsuk ulam theorem, antipodes, antipodal points, opposite side of the earth, same temperature, temperature and pressure, intermediate value theorem, topology, topology explained, math theorem, weather math, globe, antipode map, karol borsuk, stanislaw ulam, ham sandwich theorem, math explained, math animation, numberstruck

## Thumbnail (A/B test)
- **`thumbnail_A.jpg`**: "SAME PRESSURE TOO" (the cold-open globe with both tags at 20.0° / 1017.0 hPa, frame at 0:02)
- **`thumbnail_B.jpg`**: "NO DATA NEEDED" (the globe with "?°" tags at both ends, frame at 0:40)
- **Start with A.** Title 1 promises the same temperature; A adds the second, bigger surprise (pressure matches too) and shows it on the tags, so title and thumbnail don't repeat each other. B pairs the title with the "proof without measuring" angle: add it in **Test & compare**. Remake: edit `thumbs.json`, run `python core/thumbnail.py videos/antipodes`.

## Pinned comment
`Right now, some opposite pair on Earth matches in temperature and pressure. My bet is that at least one end is in the ocean, since only a few percent of land sits opposite other land. Where would you guess it is?`

## Settings
Category **Education** · Audience **No, not made for kids** · Language English · Altered/synthetic content: **No**
(animated graphics, not realistic people or events) · Licence Standard · End screen: subscribe + `coin_rotation`
or `fourth_dimension` · Add a card at 5:31 pointing to the Shapes & Space playlist.

## Vertical trailer (Short)
Upload `antipodes_vertical.mp4` (1080×1920, 41 s: the cold open up to "What counts as opposite?") as a Short and set its **Related video** to the full video.

## Ready replies (likely comments)
- *"Temperature jumps at a cliff or a fire."* At the scale of a weather map it changes smoothly, and the theorem needs only "no jumps". Any thermometer reading between two others is passed through on the way.
- *"Most antipodes are ocean."* Fine: the air over the ocean has a temperature too, and the pair can sit anywhere, sea or land.
- *"So where is the pair right now?"* The proof never says. Finding it needs global weather data (e.g. reanalysis grids), and the pair drifts as the weather moves.
- *"Why not three things?"* Take the point's own x, y, z coordinates as the "weather": opposite points always differ by 2 in length, so no pair ever matches.
- *"Is there only one double pair?"* Usually more. In the video's weather there are three, and for typical weather the count is odd.
