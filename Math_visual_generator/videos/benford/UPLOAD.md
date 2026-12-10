# YouTube upload: benford

- **File:** `benford.mp4` (7:52, 1920×1080 landscape: a regular video, not a Short)
- **Playlist:** Impossible Numbers

## Title (pick one)
1. **Why Do 30% of Real Numbers Start With a 1?** ← recommended
2. The Digit 1 Is Everywhere. Here's Why.
3. The Math Trick That Catches Fake Numbers

## Description (paste as is)
```
Nine digits can start a number, so each should get one in nine. Real numbers don't care: about 30% start with a 1, and fewer than 1 in 20 start with a 9.

We climb a doubling ladder, follow a town as it grows, and bend a ruler into a wheel to see why. Then we use it to catch numbers that were made up.

Chapters
0:00 Nine digits, one winner
0:17 Where these numbers come from
0:38 What makes a 1 special?
0:58 Newcomb's grubby book (1881)
1:28 Benford counts 20,229 numbers
1:51 Climb: keep doubling
2:20 A thousand doublings
2:37 A growing town
3:04 Adding is fair, multiplying isn't
3:27 A ruler for growth
3:50 Bend it into a wheel
4:12 Why 30%
4:26 Not every pile obeys
4:58 Change the units
5:19 Why the count never moves
5:54 Rivers and sunflowers
6:17 Which report is fake?
6:44 How fraud examiners use it
7:03 A country that failed the test
7:29 Watch the ones

The math in this video
• Benford's law: a first digit d appears with share log10(1 + 1/d). That's 30.1% for 1, 17.6% for 2, down to 4.6% for 9.
• The first 1,000 powers of 2 (1, 2, 4, 8, …): 301 start with 1, and 45 start with 9.
• Convert those 1,000 numbers from dollars to yen (×150), or from km to miles: still exactly 301 ones.
• The first 1,000 Fibonacci numbers: 301 start with 1.
• A town growing 10% a year takes about 7.3 years to go from 1,000 to 2,000, and about 1.1 years from 9,000 to 10,000. Adding 100 a year, both take 10 years.
• Raffle tickets numbered 1 to 999: every first digit gets exactly one ninth.
Simon Newcomb noticed it in worn logarithm tables (1881). Frank Benford tested 20,229 numbers, including rivers, street addresses and baseball statistics (1938). Mark Nigrini made it popular for forensic accounting in the 1990s. Rauch, Göttsche, Brähler and Engel (German Economic Review, 2011) found that Greece's 1999–2009 deficit-related data strayed furthest from Benford's law of all EU countries; Eurostat had already reported misreporting of Greek deficit and debt data. The two expense reports and the company charts in the video are illustrations.

Every number is checked before it's animated. Narrated with a synthetic voice.
Music: Silent Partner – Dog and Pony Show

#math #benfordslaw #statistics
```

## Tags (Tags field)
benford's law, benfords law, first digit law, newcomb benford, why numbers start with 1, logarithmic scale, log scale explained, fraud detection, forensic accounting, scale invariance, powers of 2, fibonacci, math explained, math animation, statistics, numberstruck

## Thumbnail (A/B test)
- **`thumbnail_A.jpg`**: "THE 1 WINS" (frame at 4:23, the Digit Wheel with the 1-slice popped out at 30.1%)
- **`thumbnail_B.jpg`**: "CAUGHT BY A DIGIT" (frame at 7:26, the Greece card stamped MISREPORTED, the wheel pointing at it)
- Upload A as the thumbnail, then click **Test & compare** and add B. Remake: edit `thumbs.json`, run `python core/thumbnail.py videos/benford`.

## Vertical trailer (a YouTube Short)
- **`benford_vertical.mp4`**: the hook and the promise (0:00–0:37), ending on "a whole country's accounts fail the test".
- Upload it as a Short and set its **Related video** to the full video.

## Pinned comment
`What was your guess at 0:55: why would a 1 be special? 👇`

## Settings
Category **Education** · Audience **No, not made for kids** · Language English · Altered/synthetic content: **No**
(animated graphics, not realistic people or events) · Licence Standard · End screen: subscribe + `sunflower`
· Add a card at 5:54 pointing to `sunflower` (the Fibonacci seeds).

## Ready replies (likely comments)
- *"Phone numbers / my house number don't follow this."* Right, and the video shows why: Benford's law needs numbers that range across many sizes. Numbers with a fixed range or an assigned format (phone numbers, raffle tickets, heights) don't follow it.
- *"So it proves fraud?"* No. It flags data that strays from the pattern, so someone takes a closer look. Plenty of honest data doesn't follow it, and it never proves anything on its own.
- *"Why exactly 30.1%?"* On the multiplying ruler, 1 to 2 takes up log10(2) ≈ 0.301 of the stretch from 1 to 10. Steady growth spends that share of its time there.
- *"Is the Greece result real?"* Yes: Rauch et al., German Economic Review, 2011. They tested the deficit-related data that EU countries reported to Eurostat for 1999–2009; Greece strayed furthest. The test came after the misreporting was already known.
