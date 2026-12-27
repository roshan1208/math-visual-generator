# YouTube upload: pizza_size

> **Quick upload.** Title 1 · thumbnail first: `thumbnail_v2_A.jpg` ("WIDTH LIES": two 12-inch pizzas and one 18-inch in one row, bright teal) · add `thumbnail_v2_B.jpg` in Test & compare ("YOU PICKED WRONG": two 12s dropping onto the 18, hot pink). Leave the test running its full 1–2 weeks. Upload `pizza_size.mp4` (native 4K). Subtitles: `pizza_size.en.srt` (English, exact script). Schedule the upload 2–3 h before the US audience peak (about 3:30–5:30 am IST).
> **Reel:** `reel/pizza_size_reel.mp4` is built (see `reel/UPLOAD.md`). Post this long video first or on the same day, then set the reel's Related video to it. Title 1 is the title the reel's UPLOAD.md already links to.

- **File:** `pizza_size.mp4` (5:07, 3840×2160, 60 fps, landscape: a regular video, not a Short). Don't commit it.
- **Checked (preflight 2026-12-22):** final_check PASS (0 fail, 0 warn: loudness, peaks, dead air), verify.py ALL PASS (23 checks), captions PASS.
- **Playlist:** Everyday Maths (create it; screen_yellow and tv_4k fit too). Optional second home: none of the four starter playlists fits.

## Title (pick one)
1. **One 18-Inch Pizza Has More Pizza Than Two 12-Inch Ones** ← recommended (54 chars; the claim is the first line of the video, and the reel links to this title)
2. **Two 12-Inch Pizzas or One 18-Inch? Most People Pick Wrong** (57)
3. **The Pizza Size Trick Your Eyes Get Wrong** (40)

## Description (paste as is)
```
Two 12-inch pizzas add up to 24 inches of width. One 18-inch is only 18. Yet the single big one holds more pizza, plus a free quarter of a small one.
We count it square by square, then prove it with no π and no calculator: nine beats eight. Then the catch: when two smaller pizzas really are the better deal.

Chapters
0:00 One 18-inch vs two 12-inch pizzas
0:25 Count the squares
0:38 The big one wins, plus a free quarter
1:03 But how? Less width, more pizza
1:16 Twice as wide, four times the cracker
1:41 The whole secret
1:52 Quick test: 8-inch vs 16-inch
2:04 Put each pizza in its box
2:33 Nine beats eight
2:51 The counter trick: square each width
3:17 The crust makes the gap bigger
3:43 When it works against you
4:09 When two smaller pizzas win
4:39 Back to the table

The math in this video
• Area of a circle = π r². 12-inch pizza ≈ 113 sq in, two of them ≈ 226 sq in, one 18-inch ≈ 254 sq in. The difference, 9π ≈ 28 sq in, is exactly a quarter of a 12-inch pizza.
• Area grows with the width times the width: twice as wide holds 4 times as much, three times as wide holds 9 times. 18 is 1.5 times 12, so it holds 1.5 × 1.5 = 2.25 times the pizza. One 16-inch = four 8-inch pizzas.
• A round pizza fills the same share of its square box at every size (π/4 ≈ 78.5%). Cut the boxes into 6-inch blocks: each 12-inch box is 2 × 2 = 4 blocks, the 18-inch box 3 × 3 = 9. Two small boxes = 8 < 9.
• Counter check: square each width. 12² × 2 = 288 < 18² = 324. A 14-inch (196) is almost two 10-inch pizzas (200), 2% short.
• Assuming a 1-inch crust at every size: the crust is about 30% of a 12-inch and 21% of an 18-inch, so the 18-inch has about 28% more topping area than two 12s (201 vs 157 sq in).
• A 12-inch made one inch smaller loses about 8% of its width but 16% of its pizza.
• Example prices only (not a real menu): two 12s for $16 = 7.1¢ per sq in; one 18 for $20 = 7.9¢. Compare price per square inch, not width.
• Same thickness and toppings assumed throughout.
• The study: Krider, Raghubir & Krishna (2001), "Pizzas: π or Square? Psychophysical Biases in Area Comparisons", Marketing Science 20(4).

HOW THIS VIDEO WAS MADE
• My part: I choose the topic, check the facts against the sources above, review and approve the script, and review every scene before it goes out.
• Visuals: every animation and 3D pizza is made by me for this video. No AI-generated images or video.
• Maths: every number on screen is calculated and double-checked before it's animated.
• Where AI helps: drafting the script and assisting with production, all reviewed by me. The narration is a synthetic voice.

Music: YouTube Audio Library – Suspense Builder

#pizza #math #pizzamath
```

## Tags (Tags field)
pizza math, pizza size, 18 inch pizza vs two 12 inch, which pizza is bigger, pizza area, is a large pizza better value, pizza deal, price per square inch, area of a circle, pi r squared, area grows with the square, everyday math, math explained, math animation, numberstruck

## Thumbnails (A/B test)
- **`thumbnail_v2_A.jpg`**: "WIDTH LIES": the video's own 3D pizzas (two 12-inch, one 18-inch at true scale) in one row seen from the diner's side, bright teal background, yellow accent. The 18 looks only a little bigger, which is the point.
- **`thumbnail_v2_B.jpg`**: "YOU PICKED WRONG": the two 12s falling onto the 18 (the video's pour), low angle with their shadows on it, hot-pink background, yellow accent. A claim about the viewer, the screen_yellow form.
- **Start with A.** Test & compare with B for its full 1–2 weeks (48 h is noise at our view counts). Neither shows the title or the answer. Remake: edit `thumbs_v2.json` (shot `three/src/shots/thumb_pizza_size.tsx`, which reuses `Pizza` from `pizza_table.tsx`), then `python core/thumb_make.py videos/pizza_size --final`.

## Pinned comment
`Square the widths at your local pizza place: does their large beat two mediums per square inch, or is it one of those deals where the smaller ones win? Post the sizes and prices. (The nine-beats-eight proof is at 2:33, the counter trick at 2:51.)`

## Settings
Category **Education** · Audience **No, not made for kids** · Language English · Altered/synthetic content: **No** (animated graphics; the 3D pizzas are a stylised render, not footage of a real event) · Licence Standard · Subtitles: upload `pizza_size.en.srt` as English.
**End screen (last ~20 s, 4:47+):** the closing line names paper folding ("fold paper forty-two times, and it reaches the Moon"), so one video element = `paper_fold` (published: "Fold Paper 42 Times and It Reaches the Moon"), one subscribe element, nothing else. Add a card at 4:09 pointing to the Everyday Maths playlist.
**Schedule** (don't publish manually): 2–3 h before the peak in Studio > Audience > "When your viewers are on YouTube"; for our US-heavy audience that's about 3:30–5:30 am IST, not evening IST.

## Ready replies (likely comments)
- *"But the crust!"* It makes the gap bigger, not smaller. With a 1-inch crust, the 18-inch has about 28% more topping area than two 12s (3:17).
- *"Two pizzas = two kinds of toppings."* Fair, variety is a real reason to order two. In pure pizza, one 18 wins.
- *"Edge pieces aren't full squares."* Right: the count adds up the edge bits by their area, so the totals are exactly π r² (113 and 254 sq in).
- *"My place sells two mediums cheaper."* Then check price ÷ area. In the video's example, two 12s for $16 come out about 10% cheaper per square inch than one 18 for $20 (4:18).
- *"Is it really exactly a quarter?"* Yes: 18² − 2 × 12² = 324 − 288 = 36, and a quarter of 12² is 36 (all times π/4).
- *"Pizzas aren't measured that way / mine are smaller."* Pizza sizes are the diameter; real ones vary by an inch or so, which is exactly the shrink the 3:43 section shows: 1 inch off a 12-inch takes about 16% of the pizza.
