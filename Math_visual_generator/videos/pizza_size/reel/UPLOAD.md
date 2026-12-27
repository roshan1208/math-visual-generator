# Upload: pizza_size reel "Two 12-inch or one 18-inch?" (0:16.5, 1080×1920; v2)

One file: `pizza_size_reel.mp4`, my own synthesized sound (−14 LUFS). No trend sound, so nothing to attach in-app.
Post the long video first (or the same day): the Related video must exist. Its wrap-up (UPLOAD.md, thumbnails) is still to do (see `../HANDOFF.md`, chat C); if its final title differs from the one below, update the "Link the full video" line.

## Title
1. **Two 12-inch pizzas or one 18-inch? 🍕** ← recommended (a bet question, like planets_gap and water_ball)
2. Which is more pizza? Most people pick wrong 🍕
3. Is one 18-inch pizza more than two 12s?

## Description (paste as is)
```
Two 12-inch pizzas are 24 inches wide together. One 18-inch is only 18. So two small ones are more pizza... right?

Cut the two small pizzas into 1-inch squares and lay them on the big one. One small pizza fills only 44% of it. Both together: 89%. The 28 square inches left over are exactly a quarter of a 12-inch pizza, free.

Why: area grows with the width times the width (π r²). 12-inch = 113 sq in, two of them = 226, 18-inch = 254. The width only grows 1.5×, but the pizza grows 1.5 × 1.5 = 2.25×. Our eyes judge the width, so big pizzas look smaller than they are.

Same thickness and toppings assumed; edge pieces are counted by their area.

But sometimes two small pizzas ARE the better buy. When, and how to check at the counter (no π, no calculator) → full video on the channel.

Sources: area of a circle, π r². Krider, Raghubir & Krishna (2001), "Pizzas: π or Square? Psychophysical Biases in Area Comparisons", Marketing Science 20(4).

Animation made by me, every number double-checked. No AI-generated images or video. AI assists with production; the idea, design and final check are mine.

#pizza #math #pizzamath #foodfacts #shorts
```

## Hashtags
`#pizza #math #pizzamath #foodfacts #shorts`
Instagram: add `#reels #mathfacts #satisfying`; skip `#shorts`.

## Cover
Frame at about 0:01.4 ("Two 12-inch or one 18-inch?", the blue "24 in" bracket across the two small pizzas, longer than the orange "18 in" on the big one). It asks the question and leans the wrong way, so it gives nothing away. Never use a frame between 0:10.0 and 0:13.5 (the gold ring and the answer header).

## Pinned comment
> Which did you pick: two 12s or one 18? Be honest. (So when do two win? The full video shows the counter trick, and why nine beats eight.)

## Ready replies
- *"But the crust!"* It makes the gap bigger: with a 1-inch crust, the 18-inch has more than a quarter more topping area than the two 12s together (the full video works it out).
- *"Two pizzas = two toppings."* Fair, variety is a real reason. In pure pizza, one 18 wins.
- *"Edge pieces aren't full squares."* Right, they're counted by their area (they add up to exactly π r²): the counter shows area, and every number is checked.
- *"What about price?"* Divide the price by the area. Example: two 12s for $16 vs one 18 for $20 is 7.1¢ vs 7.9¢ per sq in, so that deal favours the two small ones. Always compare per square inch.
- *"Is it really exactly a quarter?"* Yes: 18² − 2 × 12² = 324 − 288 = 36, and a quarter of a 12-inch is 12² / 4 = 36 (all times π/4).

## Link the full video
- YouTube: set the Short's **Related video** to *One 18-inch pizza has more pizza than two 12-inch ones* (pizza_size). Pinned comment stays text only (links in Shorts comments aren't clickable).
- Instagram: long video link in the bio or a story link. The end line says "full video", not "link".

## What's checked (`python verify.py`)
Areas 113.10 / 226.19 / 254.47 sq in; the difference 9π = 28.27 is exactly a quarter of a 12-inch; the long video's 1-inch cells add up to π r² for both sizes; all 264 pieces of both 12s are poured (226.19 sq in) and the 18-inch lights centre-out; the gold ring is the 57 cells never lit (9π uncovered); the free quarter is 33 cells, 28.27 sq in; the counter 18-INCH FILLED runs 0 → 44% (one 12) → 89% (both) in 46 strict steps, each = round(100 × landed / 254.47), stopping on the payoff with the last piece. Plus: payoff at 61%, answer held 3.5 s before the open loop, loudest moment, no fade; the kit checks (cuts on the beat, onsets, format, −14 LUFS, safe zones).
