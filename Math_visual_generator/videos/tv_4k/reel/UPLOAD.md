# Upload: tv_4k reel "See 4K from 9 ft?" (0:20.5, 1080×1920)

One file: `tv_4k_reel.mp4`, my own synthesized sound (−14 LUFS). No trend sound, so nothing needs attaching in-app.

## Title
1. **Can you see 4K from 9 ft? (most couches are too far) 📺** ← recommended (the bet-question + dare form of the two best performers, planets_gap and paper_fold)
2. I deleted 6 in 10 pixels. Can you tell from your couch? 📺
3. Where you have to sit to actually see 4K

## Description (paste as is)
```
A 55-inch 4K TV, a sofa 9 feet away. I deleted 6 of every 10 pixels: the frame was rebuilt from 2391×1345 pixels instead of 3840×2160, and from the sofa it looks the same.

Why: your eye splits about 94 dots per degree (2025 Cambridge study, average eyes, black and white detail). From 9 ft a 4K screen sends about 151 per degree, so each smallest spot your eye can see covers 2–3 pixels and blends them into one.

Walk closer and that spot shrinks. At 5.6 ft one spot = one pixel: that's where 4K starts to show on a 55-inch. On a 75-inch the line moves back to about 7.6 ft. Sharp eyes do better than average; colour detail is far blurrier (about 53 per degree). Measured at the screen centre, the strictest case; the holes in the animation are drawn much bigger than real.

What really makes a TV look better from the sofa → full video on the channel.

Source: M. Ashraf, A. Chapiro, R. K. Mantiuk, "Resolution limit of the eye: how many pixels can we see?", Nature Communications, 2025. doi:10.1038/s41467-025-64679-2
Calculator: cl.cam.ac.uk/research/rainbow/projects/resolution_limit
TV picture: Riomaggiore at dusk, photo by Duc Tinh Ngo / Pexels (Pexels License).

Animation made by me, every number double-checked. No AI-generated images or video. AI assists with production; the idea, design and final check are mine.

#4k #tv #hometheater #eyes #vision #science #math #shorts
```

## Hashtags
`#4k #tv #hometheater #eyes #vision #science #math #shorts`
Instagram: add `#reels #techfacts #tvsetup`; skip `#shorts`.

## Cover
`cover.png` (the frame at 0:01.5: "SEE 4K FROM 9 FT?", the glowing TV, the lens on the real pixels, the tape at 9 FT). It asks the question and gives nothing away. Never use a frame after 0:13.5 (the 5.6 FT line and the zone are the answer).

## Pinned comment
> How far is your couch from your TV? Feet or metres, I'll tell you if you can see 4K from there.

## Ready replies
- *"I can totally see the difference on my TV."* Up close, yes, and sharp eyes beat the average. Check your distance: on a 55-inch, the extra 4K detail starts to show inside about 5.6 ft. Store demos are usually watched from 2–3 ft.
- *"So 4K is a scam?"* No. It pays off on big screens, close seats, and monitors. A bigger screen moves the line back (75-inch: about 7.6 ft). And most of what makes a TV look great from the sofa is contrast, HDR and stream quality, not the pixel count.
- *"Isn't 20/20 vision the limit?"* 20/20 is an eye-chart standard (60 per degree). The 2025 study measured real eyes on a real screen and found about 94, so the eye is sharper than the chart says, and 4K still overshoots it from 9 ft.
- *"What about phones?"* A ~460 ppi phone at 30 cm sits right around the eye's limit, which is why phones stopped racing for more pixels.
- Distance replies (55-inch 4K line ≈ 5.6 ft; 43-inch ≈ 4.4 ft; 65-inch ≈ 6.6 ft; 75-inch ≈ 7.6 ft). Farther than the line = 4K's extra detail is past your eye.

## Link the full video
- YouTube: set the Short's **Related video** to *Your Eyes Can't See 4K From Your Couch* (tv_4k). Pin a comment linking it too, if the pinned slot isn't used for the distance question (then put the link in a reply to it).
- Instagram: long video link in the bio or a story link. The end card says "full video", not "link".

## What's checked (`python verify.py`)
55-inch width 1.2176 m, 4K pixel 0.317 mm; from 9 ft 151 pixels per degree vs the eye's 94, so a hole is 1.61 px wide (2.6 px in area); the rebuild keeps 2391×1345 = 38.8% of the pixels ("6 in 10" deleted), a real Lanczos resample (eye-limited PSNR 40.6 dB vs 28.7 dB up close); the lens shows the real rebuilt pixels; hole width at each tape stop (9/8/7/6 ft → 1.61/1.43/1.25/1.07 px) and exactly 1 px at 1.708 m = 5.6 ft; the sofa is 3.4 ft past it; 75-inch line 7.6 ft. Plus: payoff at 76%, held 2.5 s, the loudest moment, no fade; the kit checks (cuts on the beat, onsets, format, −14 LUFS, safe zones, frame 0).
