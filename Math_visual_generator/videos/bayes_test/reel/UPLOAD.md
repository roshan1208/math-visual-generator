# Upload: bayes_test_reel, "Which one is sick?" (0:18, 1080×1920)

One file: `bayes_test_reel.mp4`. Its sound is my own synthesized track (−14 LUFS): a hospital-monitor palette. There's a low boom and a beep on frame 0, then 11 rising "positive" beeps as the scan passes the city. Heartbeats come under the rules, plucked notes as the lineup forms, and ten falling "negative" blips. A riser leads into the biggest hit on the payoff (a sub boom and a B♭ chord), and a last heartbeat lands on a ringing D major chord. It's the default upload everywhere: YouTube Shorts, Instagram, TikTok, X and the website. No trendsync file was made (one export per reel since 2026-12-14; ask if you want one for a specific trend).

The picture is cut to a 120 BPM grid counted from **0:00**: the scan beeps on 16ths from 0:00.125, the rules at 0:01 and 0:02, the lineup landing on 8ths from 0:04.5, "Pick one." at 0:07, the grey-outs from 0:08 (quarters, then 8ths, then 16ths), **the drop at 0:12** and the landing at 0:16. The ending is a deliberate hard cut: the held answer cuts back to frame 0's question.

## Cover / thumbnail
- Use `thumbnail.png` (frame 0: a night skyline of 1,000 lit windows, 11 of them amber, "Which one is sick?"). It doesn't give the answer away. Its content sits inside the 3:4 grid crop.
- Instagram: Edit cover → Add from camera roll → `thumbnail.png`. YouTube: if the app offers an image upload, use `thumbnail.png`; otherwise pick 0:00 (or 0:03, with the rules on screen).
- **Never use 0:08–0:18**: from the grey-outs on, the frame gives the answer away.

## Title
1. **A 99% accurate test. Which one is sick? 🩺** ← recommended
2. 11 people tested positive. Only 1 is sick.
3. You tested positive on a 99% test. Are you sick?

## Description (paste as is)
```
A disease hits 1 in 1,000 people. The test is 99% accurate. In a town of 1,000, about 11 people test positive. Which one is actually sick?

Only 1. The other 10 are false alarms: the test is wrong 1% of the time, and 1% of the 999 healthy people is about 10. So a positive result here means about a 9% chance you're sick (0.99 out of 10.98 expected positives), not 99%.

The counts are the expected ones: in a real town the number of false alarms varies around 10 (anything from about 4 to 16 is common), and "99% accurate" here means it catches 99% of the sick and clears 99% of the healthy. A real result also depends on why you were tested: a doctor who suspects the disease starts from much better odds than 1 in 1,000.

Full story, and the one move that turns 9% into more than 90% → full video on the channel.

Sources: W. Casscells, A. Schoenberger & T. B. Graboys, "Interpretation by physicians of clinical laboratory results", New England Journal of Medicine 299:999–1001 (1978). T. Bayes, "An Essay towards solving a Problem in the Doctrine of Chances", Philosophical Transactions of the Royal Society 53 (1763).

Animation made by me, every number double-checked. No AI-generated images or video. AI assists with production; the idea, design and final check are mine.

#bayestheorem #probability #math #statistics #medicaltest #falsepositive #brainteaser #shorts
```

## Hashtags
`#bayestheorem #probability #math #statistics #medicaltest #falsepositive #brainteaser #shorts`
Instagram: add `#reels #mathfacts #science`; skip `#shorts`.

## Pinned comment
> Which one did you pick? 👀 Full story (and how to get from 9% to 90%): the full video, linked above.

## Link the full video
- YouTube: set the Short's **Related video** to *A 99% Accurate Test Says You're Sick. You Probably Aren't.* (bayes_test). That's what makes the pinned comment's "linked above" true.
- Instagram: put the long video's link in the bio or a story. The reel and the comment say "full video", never "link".

## What's checked (`python verify.py`)
- **The maths:** Bayes with 1 in 1,000 sick and a test that is 99% sensitive and 99% specific: 0.99 true positives + 9.99 false positives per 1,000 = 10.98, so P(sick | positive) = 9.02%. The reel's 1 of 11 (9.09%) is within 0.2 points of it. "1% of 999 healthy people" = 9.99 → 10. A 200,000-town simulation shows the false-alarm count's spread (mean 9.98, sd 3.15), which is why the description says "about".
- **The picture's clock:** exactly 1,000 distinct windows (one per person); 11 distinct positives, one of them sick; each of the other 10 goes grey exactly once. All 43 beat events sit on the 16th grid, and the scan band is over each positive at its beep. The payoff comes at 12.0 s (67%) and is held 6 s.
- **Text:** at most 3 items at once, all ≥ 42 px. Frame 0 has the bet only; the question is gone before the answer comes in; the last frame holds the answer and its why, with no new question. Text, positives and figures clear the safe zones at every frame.
- **Kit checks:** our cut sounds land on the cut times; 1080×1920, 60 fps, 18 s, −14 LUFS. The drop is the loudest second, and the ending lands on a hit and rings (no fade). The loop is a deliberate hard cut, so the seamless-loop check is skipped.
