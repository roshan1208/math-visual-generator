# Upload: bayes_positive_reel, "You tested positive" (0:22, 1080×1920)

A **new Short**. The first bayes_test reel (`../reel/`, "Which one is sick?") stays up as it is. Post this one as a separate Short, not as a replacement.

**One file:** `bayes_positive_reel.mp4`. It's the default upload everywhere: YouTube Shorts, Instagram, TikTok, X and the website. No trendsync file was made (one export per reel; ask if you want one for a specific trend).

**Sound:** my own synthesized track, −14 LUFS. In order:
- a heartbeat thump on frame 0, then kitchen-timer ticks and a heartbeat under the bet;
- crowd murmur rising on the crane up out of the window;
- one plucked pop per positive, rising in pitch;
- a held-breath riser with the heartbeat coming back, louder;
- the drop on the green cascade, with F minor turning to F major;
- a glass crack and a warm chord as "9%" lands, then a music-box hold;
- the last beat lands on a ringing F major chord (a hit, not a fade).

**Timing:** the picture is cut to a 120 BPM grid counted from **0:00**:

| Time | Beat |
|---|---|
| 0:01 | the bet's chips |
| 0:02 | the ring settles on 99% |
| 0:03 | the crane up out of the window |
| 0:06.5 | the square (1 in 1,000 turns red) |
| 0:08–0:11.5 | the scan: the 11 positives on quarter beats |
| 0:12 | the 11 lift out to the group photo |
| 0:14 | YOU |
| **0:15.5** | **the drop: 10 turn green, 1 stays red** |
| 0:16 | 9% |
| 0:19 | "Test twice → 91%" |

The ending is a deliberate hard cut: the held answer cuts back to frame 0's test.

## Cover / thumbnail
- **Use `thumbnail.png`** (frame 0): a white home test with two red lines on a sunlit oak counter, "YOU TESTED POSITIVE" and "99% ACCURATE". It doesn't give the answer away.
- **Instagram:** Edit cover → Add from camera roll → `thumbnail.png`.
- **YouTube:** if the app offers an image upload, use `thumbnail.png`; otherwise pick 0:00 (or 0:02.5, with the bet's chips on screen).
- **Never use 0:15.5–0:22:** from the green cascade on, the frame gives the answer away.

## Title
1. **You tested positive. The test is 99% accurate. Are you sick? 🩺** ← recommended
2. Most doctors get this wrong 🩺
3. 99% accurate test, positive result. Real odds?

## Description (paste as is)
```
You tested positive on a test that's 99% accurate. What are the odds you're actually sick: 99%, 50% or 9%?

Picture a town of 1,000 people where 1 in 1,000 has the disease. Test everyone: the 1 sick person tests positive, and the test is wrong for 1% of the 999 healthy people, about 10 false alarms. That's 11 positives, and only 1 is sick. So a positive here means about a 9% chance (0.99 out of 10.98 expected positives), not 99%.

Fine print: these are expected counts. In a real town the false alarms vary (about 4 to 16). "99% accurate" here means the test catches 99% of the sick and clears 99% of the healthy. A real result also depends on your symptoms and why you were tested: a doctor who already suspects the disease starts from much better odds than 1 in 1,000. "Test twice → 91%" assumes the second test is independent of the first.

In 1978, a similar question was put to 60 people at Harvard Medical School; 49 got it wrong.

Full story, and why a second test changes everything → full video on the channel.

Sources: W. Casscells, A. Schoenberger & T. B. Graboys, "Interpretation by physicians of clinical laboratory results", New England Journal of Medicine 299:999–1001 (1978). T. Bayes, "An Essay towards solving a Problem in the Doctrine of Chances", Philosophical Transactions of the Royal Society 53 (1763).

Animation made by me, every number double-checked. No AI-generated images or video. AI assists with production; the idea, design and final check are mine.

#bayestheorem #probability #falsepositive
```

## Hashtags
`#bayestheorem #probability #falsepositive` (on YouTube add `#shorts`)
Instagram: add `#reels #mathfacts #health`.

## Pinned comment
> 99, 50 or 9: what did your gut say before the town showed up? 🏘️ The second-test trick is in the full video, linked above.

## Ready replies
- **"It's 99%, the test is 99% accurate!"** → Count it out: of 1,000 people, 1 is sick and 999 aren't. 1% of those 999 test positive anyway, about 10. So 11 positives, and only 1 is sick, which is 1 in 11 ≈ 9%. The 99% tells you how the test treats each person, not how likely a positive person is to be sick.
- **"Real tests aren't 99/99" / "depends on the test"** → True. The numbers are an example. The pattern holds whenever the disease is rare: the false alarms from the huge healthy group outnumber the real cases.
- **"I have symptoms though"** → Then your starting odds are far better than 1 in 1,000, and so is your result. The 9% is for someone tested at random.
- **"So tests are useless?"** → No: a second, independent positive takes you from 9% to about 91%. That's why doctors confirm.

## Link the full video
- **YouTube:** set the Short's **Related video** to *A 99% Accurate Test Says You're Sick. You Probably Aren't.* (bayes_test). That's what makes the pinned comment's "linked above" true.
- **Instagram:** put the long video's link in the bio or a story. The reel and the comment say "full video", never "link".
- **Schedule** the upload for 2–3 h before the audience's peak (US-heavy: about 3:30–5:30 am IST), as in the channel rules.

## What's checked (`python verify.py`)
- **The maths:**
  - 1 in 1,000 sick, test 99% sensitive and 99% specific: 0.99 true + 9.99 false positives = 10.98, so P(sick | positive) = 9.02% → "9%".
  - "ONLY 1 IN 11" = 9.09%, within 0.2 points.
  - "1% of 999 ≈ 10 false alarms" = 9.99.
  - "Test twice → 91%" = 90.75% for an independent second positive.
  - "About 4 to 16" false alarms covers 96.4% of real towns (exact binomial).
- **The picture's clock:**
  - Exactly 1,000 people at distinct spots. The crowd is rebuilt from the same seeded code that renders it.
  - 11 distinct positives, the sick one first, and the scan line is over each one exactly at its pop.
  - The pops in the picture and in the sound use the same times.
  - All 22 events sit on the half-beat grid.
  - The payoff comes at 15.5 s (70%) and is held 3.5 s before the landing line.
- **Text:**
  - At most 3 items at once, all ≥ 42 px.
  - Frame 0 is the bet and its tag only.
  - The last frames hold the answer and the helpful line, with no new question.
- **Kit checks:** see the run at the end of the build: cuts, format, −14 LUFS, safe zones, the drop as the loudest second, and an ending that lands on a hit. The loop is a deliberate hard cut, so the seamless-loop check is skipped.
