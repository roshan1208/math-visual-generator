# YouTube upload: tv_4k

- **File:** `tv_4k.mp4` (4:29, 1920×1080 landscape: a regular video, not a Short)
- **Playlist:** Your Phone Is Lying to You (ep 1; ep 2 is `qr_damage`, not yet built)

## Title (pick one)
1. **Your Eyes Can't See 4K From Your Couch** ← recommended (claim title, matches the thumbnails, gives nothing away)
2. Your 4K TV Is Secretly a 1080p TV (From the Couch)
3. I Measured How Many of Your TV's Pixels You Can Actually See

## Description (paste as is)
```
The box promised four times the detail of Full HD. From the couch, most of that promise never reaches your eye.

A 55-inch 4K TV has eight million pixels. A 2025 Cambridge study measured exactly how sharp the human eye really is, and the number settles an argument that's older than 4K itself: how many of those pixels can you actually see from nine feet away, and where would you have to sit to see them all?

Chapters
0:00 The claim: your eyes can't see 4K
0:14 The case: a 55" TV, a couch nine feet away
0:36 Clue one: pixels up close vs. from the couch
0:52 Clue two: your eye measures angle, not size
1:05 The eye as a net of angles
1:26 The old rule: 20/20 vision
1:45 2025: the real number is higher
2:08 Recap: holes vs. pixels
2:22 Switch off 6 of every 10 pixels — nothing changes
2:45 Walking to the 4K line
3:08 Your eye is even blurrier for colour
3:31 What actually makes a TV look better
3:51 Try it on your own couch
4:08 Back to the couch

The maths in this video
• Pixel angle = pixel size ÷ viewing distance; your eye can split about 1/94° (Ashraf, Chapiro & Mantiuk, Nature Communications 2025).
• The old eye-chart rule (20/20 vision) assumes 60 pixels per degree — about 36% too coarse for real eyes.
• On a 55-inch 4K TV at 9 ft, pixels arrive at about 150 per degree; your eye keeps roughly 2 in 5 of them, around 3 million of the screen's 8 million.
• The 4K line (where one eye-hole covers exactly one pixel) is about 5.5 ft for a 55-inch, and about 7.5 ft for a 75-inch.
• Colour is blurrier still: about 53 per degree for yellow-violet, which is why 4K video keeps only 1 colour sample per 2×2 block of pixels (4:2:0) and you never notice from the couch.
• Rule of thumb: divide your couch distance by your screen's width. Above about 1.5, 4K's extra detail is past your eye.
Source: Ashraf, Chapiro & Mantiuk, "Resolution limit of the eye: how many pixels can we see?", Nature Communications (2025), doi 10.1038/s41467-025-64679-2; University of Cambridge press release.

HOW THIS VIDEO WAS MADE
• My part: I choose the topic, check every number against the source above (see verify.py in the repo), review and approve the script, and review every scene before it goes out.
• Visuals: the living room is a 3D scene I built for this video. No AI-generated images or video.
• Real photos: the TV's on-screen picture is a real, unaltered photo from Pexels (credited below), used as the actual test image for the pixel math. Never AI-made or AI-altered.
• Maths: every number on screen is calculated and double-checked before it's animated.
• Where AI helps: drafting the script and assisting with production, all reviewed by me. The narration is a synthetic voice.

Photo: Duc Tinh Ngo / Pexels (Riomaggiore at dusk) · Music: Vibe Tracks – Alternate

#4K #TV #science
```

## Tags (Tags field)
4k vs 1080p, is 4k worth it, 4k tv viewing distance, human eye resolution, pixels per degree, resolution limit of the eye, cambridge eye study 2025, tv viewing distance calculator, how many pixels can you see, 4k resolution explained, pixel density, chroma subsampling, color resolution, screen resolution, tv buying guide, science explained, numberstruck

## Thumbnail (A/B test)
- **`thumbnail_v2_A.jpg`**: "YOUR TV IS LYING" — wide room shot: a huge TV, the sofa far away, the glowing 4K-zone patch on the floor
- **`thumbnail_v2_B.jpg`**: "SEE THE PIXELS?" — couch-view screen with a magnifier revealing the real pixel grid
- **Start with A** (the room shot sells the whole premise at a glance), then **Test & compare** and add B. Different concepts: A is the premise, B is the proof.
- Remake: edit `thumbs_v2.json`, run `python core/thumb_make.py videos/tv_4k --final`.

## Pinned comment
`Grab a tape measure: divide your couch distance by your screen's width. Above about 1.5, does the 4K line (2:45) land past your sofa too?`

## Settings
Category **Education** · Audience **No, not made for kids** · Language English · Altered/synthetic content: **No**
(animated graphics and an unaltered real photo, not realistic people or events) · Licence Standard · End screen:
subscribe + the latest video.

## Ready replies (likely comments)
- *"My TV looks way sharper in 4K than 1080p though."* It usually is — most comparisons are made close up in a store, or on content mastered differently. From a normal couch distance, the raw pixel count stops being the reason it looks better; contrast, bitrate and colour grading are.
- *"20/20 vision isn't the eye's real limit?"* Right — that's the whole twist. 20/20 is a reading-chart standard (60 pixels/degree); a 2025 study measuring real eyes on a real screen found about 94, nearly 60% sharper.
- *"So should I buy 4K or not?"* If you sit close, or buy an 8K-ready future-proof set, yes. If your couch is 8–10 ft from a 55-inch, size and contrast will matter more to how it looks than the extra pixels.
