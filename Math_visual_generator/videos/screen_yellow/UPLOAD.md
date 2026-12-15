# YouTube upload: screen_yellow

- **File:** `screen_yellow.mp4` (5:41, 1920×1080 landscape: a regular video, not a Short)
- **Playlist:** How pictures really work (episode 1 of 5)

## Title (pick one)
1. **Your Screen Has Never Shown You Yellow** ← recommended
2. 256 Flat Squares, and You Still Know the Face
3. Why Blurring a Picture Makes It Clearer

## Description (paste as is)
```
One block, the average colour of a famous picture. Then four, sixteen, sixty-four... say what it is the moment you know. Most people get it at 256 flat squares: no eyes, no smile, not one sharp line.

That's because your eye is an averaging machine, and your phone is built on the same trick: it shows you yellow without a single yellow light.

Chapters
0:00 Say what it is the moment you know
0:23 A colour your screen never made
0:35 How did you know?
0:48 What's inside one block
1:09 1, 4, 16, 64, 256
1:27 Squint
1:39 Soft shading + sharp edges
1:54 Harmon's Lincoln (1973)
2:11 How few blocks can a face survive?
2:27 Your eye is an averaging machine
2:44 Inside one yellow pixel
3:18 Back away: yellow appears
3:39 Two notes vs two lights
3:56 Three colour sensors
4:14 Same three numbers, same colour
4:37 The eye test that uses this
4:54 256 × 256 × 256
5:20 Back to the slab

The science in this video
• A block's colour is the average of the light inside it, taken in linear light (decoded from the image's gamma encoding, averaged, re-encoded), which is what a camera pixel or a patch of retina collects. Each slice cuts every block into four: 1, 4, 16, 64, 256.
• Leon Harmon blocked the Lincoln portrait from the US $5 bill for "The Recognition of Faces" (Scientific American, November 1973). With Béla Julesz (Science 180, 1973) he showed that the sharp block edges mask the face, and that blurring them away (or squinting) brings it back. The blocked Lincoln in this video is our own reconstruction from Alexander Gardner's 1863 photograph.
• "Roughly sixteen by sixteen": Sinha, Balas, Ostrovsky & Russell, "Face recognition by humans: nineteen results all computer vision researchers should know about", Proceedings of the IEEE 94 (2006), Result 1, citing Harmon & Julesz. Yip & Sinha (2002) found over half of familiar faces recognised at just 7×10 pixels. Unfamiliar faces need far more (Result 2). Thresholds vary with the face, the viewer and the test.
• Phone screens make each pixel from red, green and blue subpixels. A phone pixel at about 400–500 pixels per inch is 0.05–0.064 mm wide, about the width of a thin hair; at arm's length that is below what 20/20 vision resolves (about 1 arcminute, ≈0.09 mm at 30 cm). Many OLED phones use diamond or shared-subpixel layouts (still only red, green and blue). A few TVs did add a yellow subpixel (Sharp Quattron, 2010), and white-backlit LCD filters let some light near 580 nm through: "no yellow light" means no yellow emitter.
• Three cone types, peaking near 420, 534 and 564 nm (Bowmaker & Dartnall, 1980). Each reports one number: how strongly it is stimulated, not which wavelength did it. The curves shown are a standard pigment template (Govardovskii et al., 2000), approximate. A mix of red (620 nm) and green (530 nm) gives the long and middle cones exactly the numbers 580 nm yellow gives them; the short cone's response stays under 1% for both. Lights that look identical but differ in spectrum are called metamers.
• The eye test is the Rayleigh match on an anomaloscope: 670 nm red plus 545 nm green against 589 nm yellow. It is the standard clinical test for red-green colour deficiency.
• Standard 8-bit colour: 2⁸ = 256 levels per light, 256³ = 16,777,216 colours. 10-bit HDR panels use 1,024 levels (about 1.07 billion colours).
• Pictures: Leonardo da Vinci, Mona Lisa (c. 1503–1519, Louvre); Vincent van Gogh, Sunflowers (1888, National Gallery, London); Alexander Gardner, Abraham Lincoln (1863); Petrus Christus, Portrait of a Young Woman (c. 1470, Gemäldegalerie Berlin). All public domain, via Wikimedia Commons.

HOW THIS VIDEO WAS MADE
• My part: I choose the topic, check the facts against the sources above, review and approve the script, and review every scene before it goes out.
• Visuals: every animation is made by me for this video. The paintings and the Lincoln photo are public-domain works, credited above. No AI-generated images or video.
• Maths: every number on screen is calculated and double-checked before it's animated.
• Where AI helps: drafting the script and assisting with production, all reviewed by me. The narration is a synthetic voice.

Music: TrackTribe – The Thought of You

#science #colour #howitworks
```

## Tags (Tags field)
why screens have no yellow, rgb subpixels, how screens make colour, pixels explained, mona lisa pixel, leon harmon lincoln, blocked lincoln, face recognition low resolution, squint trick, cone cells, trichromacy, metamerism, rayleigh match, anomaloscope, 16777216 colours, 8 bit colour, how your eye sees colour, numberstruck

## Thumbnail (A/B test)
- **`thumbnail_A.jpg`**: "WHO IS IT? 256 BLOCKS" (frame at 0:13: the glass slab at 256 blocks, the counter on the left)
- **`thumbnail_B.jpg`**: "ZOOM IN: RED + GREEN" (frame at 2:57: inside one yellow pixel, red and green lit, blue dark)
- **Start with A.** The title promises the yellow mystery; A adds a second surprise (a face from 256 squares) instead of repeating it, and the blocked Mona Lisa reads at phone size. B is the visual answer to the title, so it's the stronger test variant once the title has done its work.
- Upload A as the thumbnail, then click **Test & compare** and add B. Remake: edit `thumbs.json`, run `python core/thumbnail.py videos/screen_yellow`.

### LIVE: thumbnail test (2026-12-15)
- The lemon thumbnail is live and won its last test (37% vs 25%). Keep it.
- New challenger: **`thumbnail_v2_A.jpg`**, "NO YELLOW IN HERE": a phone showing a lemon, with a loupe revealing only
  red and green lights. Remake: `python core/thumb_make.py videos/screen_yellow` (`thumbs_v2.json`,
  `three/src/shots/thumb_screen_yellow.tsx`).
- Studio > the video > Thumbnail > **Test & compare**: the live lemon + `thumbnail_v2_A.jpg`. Keep whichever wins.

## Vertical trailer (a YouTube Short)
- **`screen_yellow_vertical.mp4`** (23 s): the guessing game from one block to "Not one sharp line" (stack layout), title "Who is it? Say it the moment you know".
- Upload it as a Short and set its **Related video** to the full video.

## Pinned comment
`At how many blocks did you know her: 16, 64 or 256? (Squinting at the screen counts.)`

## Settings
Category **Education** · Audience **No, not made for kids** · Language English · Altered/synthetic content: **No**
(animated graphics, not realistic people or events) · Licence Standard · End screen: subscribe + the latest video.

## Ready replies (likely comments)
- *"My TV has a yellow subpixel."* A few did: Sharp's Quattron sets (2010) added one. Phones and almost every other screen use only red, green and blue, and the video says "your phone".
- *"My phone isn't RGB stripes, it's PenTile."* Right, many OLED phones use diamond or shared layouts (shown at 3:10). Still only red, green and blue lights.
- *"Yellow light is 580 nm, so red + green isn't really yellow."* That's exactly the point: it's a different light that your three cones can't tell apart (a metamer). Your eye reports three numbers, not a spectrum.
- *"Averaging colours should be done in linear light."* It is: every block here was averaged in linear light, then re-encoded.
- *"I'm colour-blind and the yellow looked different."* That's the anomaloscope at 4:37: with different cones, a different red–green mix matches.
