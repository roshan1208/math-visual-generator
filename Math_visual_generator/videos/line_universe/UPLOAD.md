# YouTube upload: line_universe

> **Quick upload (thumbnail overhaul 2026-12-13).** Use these when you upload.
> - **Title:** This Centimetre Holds as Many Points as the Universe
> - **Thumbnail to upload first:** `thumbnail_v2_A.jpg` ("SAME SIZE?": a steel ruler with one centimetre glowing, against the night sky)
> - **Add in Test & compare:** `thumbnail_v2_B.jpg` ("ONE LINE FILLS THIS": one unbroken gold wire filling a square (the video's finale))
> - Title kept: it makes the claim; A asks it as a question; B is the second impossibility the video delivers.
> - Old `thumbnail_A/B.jpg` are kept but superseded. The files are in this folder. Leave the test running 1–2 weeks.

- **File:** `line_universe.mp4` (7:20, 1920×1080 landscape: a regular video, not a Short)
- **Playlist:** Infinity, explained (with infinite_hotel, infinite_jar, point_nine)

## Title (pick one)
1. **This Centimetre Holds as Many Points as the Universe** ← recommended
2. One Unbroken Line That Fills a Whole Square
3. Why a Square Has No More Points Than a Line

## Description (paste as is)
```
One centimetre of ruler holds exactly as many points as the entire universe: the same infinity, with nothing left over. Cantor proved it in 1877 and wrote that he saw it but couldn't believe it.

Then it gets stranger: a single unbroken line, drawn without lifting the pen, that passes through every point of a square. And why it has to cross itself to do it.

Chapters
0:00 One centimetre vs the universe
0:24 Why your gut says no
0:39 Bigger and bigger spaces
0:51 What is a point?
1:15 Comparing without counting
1:28 A short stick and a long one
1:51 A line that never ends
2:19 Surely a square has more?
2:32 Cantor's question
2:46 Every point has an address
3:00 The digit zipper
3:17 Unzip: a perfect pairing
3:35 One honest snag
3:49 "I see it, but I don't believe it"
4:00 All of space
4:24 The zipper tears the line
4:45 One unbroken stroke?
5:03 A paper with no picture
5:17 Building Hilbert's curve
5:38 A 10 km path on a postage stamp
5:57 Every point
6:19 The price: points visited twice
6:30 Why you can't have both
6:57 What one centimetre holds

The math in this video
• "As many points" means a one-to-one pairing (a bijection), the same idea as the infinite hotel. The points of a segment are uncountable: no hotel list can hold them all (Cantor's diagonal argument).
• Short stick → long stick: a central projection from the lamp pairs the points of segments of any two lengths. Bowl → endless line: projecting a half circle from its centre gives x = tan θ, pairing the open half circle with the whole line. The two rim endpoints are absorbed with the hotel trick (send 0 → 1/2, 1 → 1/3, 1/n → 1/(n+2), everything else stays), so a closed centimetre also matches the line.
• Square → line: interleave the decimal digits of (x, y). Across 0.251461…, up 0.739682… zip to 0.275391466812…. Dedekind pointed out (22 June 1877) that some numbers have two expansions (0.4999… = 0.5); grouping each run of zeros with the next non-zero digit ("chunks") repairs the map, as does Cantor–Bernstein. Space: interleave three coordinates at a time; stretch each axis to the whole line with the bowl map. So the unit interval, the square, the cube and ℝ³ all have the cardinality of the continuum.
• The observable universe is about 93 billion light-years across, about 8.8 × 10²⁶ m: 8.8 × 10²⁸ cm, a 29-digit number.
• The zipper map is not continuous: 0.49990000… and 0.50010000… are 0.0002 apart, but unzip to (0.49, 0.99) and (0.50, 0.01).
• Peano (1890) gave the first continuous map of a segment onto a square, in a paper with no figures; Hilbert (1891) gave the geometric construction drawn here. Step n of Hilbert's path visits 4ⁿ cells and has length (4ⁿ − 1)/2ⁿ side lengths: for a 1 cm square, step 20 is about 10.5 km long and every point lies within about 6.7 millionths of a millimetre of it (half a cell diagonal). The limit map is continuous (in fact Hölder-continuous with exponent ½) and onto.
• It cannot be one-to-one: a continuous bijection from [0, 1] onto the square would be a homeomorphism (compact to Hausdorff), but removing one interior point disconnects the segment and not the square (Netto, 1879). In Hilbert's curve, the first quarter of the segment fills the bottom-left quarter of the square and the last quarter fills the bottom-right, so the shared edge is visited twice.
• Cantor to Dedekind, 29 June 1877: "Je le vois, mais je ne le crois pas!" He was asking his friend to check the proof (see Gouvêa).
Sources: G. Cantor, "Ein Beitrag zur Mannigfaltigkeitslehre", J. reine angew. Math. 84 (1878) 242–258; Cantor–Dedekind letters, June 1877 (Noether & Cavaillès, Briefwechsel Cantor–Dedekind, 1937); E. Netto, J. reine angew. Math. 86 (1879) 263–268; G. Peano, Math. Ann. 36 (1890) 157–160; D. Hilbert, Math. Ann. 38 (1891) 459–460; H. Sagan, Space-Filling Curves (Springer, 1994); F. Q. Gouvêa, "Was Cantor Surprised?", Amer. Math. Monthly 118 (2011) 198–209.

The scale journey is drawn to true scale except where marked; on screen the stamp's curve is drawn at step 6.

HOW THIS VIDEO WAS MADE
• My part: I choose the topic, check the facts against the sources above, review and approve the script, and review every scene before it goes out.
• Visuals: every animation is made by me for this video. No AI-generated images or video.
• Maths: every number on screen is calculated and double-checked before it's animated.
• Where AI helps: drafting the script and assisting with production, all reviewed by me. The narration is a synthetic voice.

Music: Silent Partner – How it Began

#math #infinity #cantor
```

## Tags (Tags field)
cantor, same number of points, cardinality of the continuum, line and square same size, space filling curve, hilbert curve, peano curve, infinity explained, bigger infinities, bijection, je le vois mais je ne le crois pas, netto theorem, infinite hotel, math animation, numberstruck

## Thumbnail (A/B test)
- **`thumbnail_A.jpg`**: "ONE LINE FILLS *THIS*" (frame at 6:12: the square lit gold by Hilbert's curve)
- **`thumbnail_B.jpg`**: "SAME *SIZE*?" (frame at 0:22: the gold centimetre, "=", and the universe with gold points streaming into it)
- **Start with A.** Pair test: the title already says the centimetre matches the universe, so B's words mostly repeat it. A adds the second surprise (one line covers a whole square) and shows the proof frame. Remake: edit `thumbs.json`, run `python core/thumbnail.py videos/line_universe`.

## Vertical trailer (a YouTube Short)
- **`line_universe_vertical.mp4`** (57 s): the hook (0:00–0:57): the fingernail, the pull-back to the universe, the claim (under layout).
- Upload it as a Short and set its **Related video** to the full video.

## Pinned comment
`Cantor wrote that he saw it but couldn't believe it. Did the zipper convince you, or are you with Cantor?`

## Settings
Category **Education** · Audience **No, not made for kids** · Language English · Altered/synthetic content: **No**
(animated graphics, not realistic people or events) · Licence Standard · End screen: subscribe + infinite_hotel.

## Ready replies (likely comments)
- *"Interleaving digits fails because 0.4999… = 0.5."* Right, and the video says so: Dedekind caught it in 1877. Zip in chunks (a run of zeros rides with the next digit), or use Cantor–Bernstein; either gives a true bijection.
- *"So are all infinities the same?"* No: the hotel video shows the points of a line are a bigger infinity than the counting numbers, and the set of all subsets of a line is bigger still. Space just isn't bigger than a line.
- *"The Hilbert curve isn't a curve, it's a limit of curves."* The limit is a genuine continuous map from [0, 1] onto the square; each step drawn is an approximation.
- *"Why can't it be smooth?"* It can't even be one-to-one and continuous (Netto 1879, the string-and-paper argument). Hilbert's map is also nowhere differentiable.
- *"Is the universe infinite?"* Unknown; the video covers both: the observable universe, and space that goes on forever. The point count is the same either way.
