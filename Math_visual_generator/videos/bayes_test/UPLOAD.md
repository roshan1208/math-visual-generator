# YouTube upload: bayes_test

> **LIVE: thumbnail test (overhaul 2026-12-13).** The video is already up; this is what to change in Studio.
> - **Title:** keep "A 99% Accurate Test Says You're Sick. You Probably Aren't." (no change).
> - **Studio steps:** Content → click the video → Details → Thumbnail → *Test & compare* → keep the current thumbnail (whichever thumbnail is live now) as the first one → add `thumbnail_v2_A.jpg` and `thumbnail_v2_B.jpg` from this folder → Done → Save. If a test is already running on this video, let it finish first.
> - New A: "TRUST IT?": a 99%-accurate rapid test showing positive. New B: "WHO'S SICK?": a town of 1,000, one truly sick, about ten false alarms.
> - Leave the test until Studio names a winner (up to 2 weeks), then keep the winner. If Studio doesn't offer Test & compare on this video, switch to `thumbnail_v2_A.jpg` and compare click-through rate over the next 14 days in Analytics → Reach.

- **File:** `bayes_test.mp4` (5:06, 1920×1080 landscape: a regular video, not a Short)
- **Vertical trailer:** `bayes_test_vertical.mp4`: upload it as a Short and set its **Related video** to the full video.
- **Playlist:** Probability Surprises

## Title (pick one)
1. **A 99% Accurate Test Says You're Sick. You Probably Aren't.** ← recommended
2. Why a Positive Test Usually Means You're Fine
3. The Medical Test Puzzle Most Doctors Got Wrong

## Description (paste as is)
```
A test for a rare disease is 99% accurate. It says you're sick. The chance you really are? About 9%.

A town of a thousand lights, a lighthouse that hands out letters, and one simple move that turns 9% into more than 90%.

Chapters
0:00 A 99% test says you're sick
0:16 The real answer: 9%
0:40 A town of 1,000 lights
1:09 Testing the whole town
1:29 Eleven letters, one sick
1:50 Why the test didn't fail
2:12 Same test, a different town
2:36 The second move
3:02 Positive twice?
3:37 Ten in eleven
4:10 The stadium scanner
4:32 Bayes' rule

The math in this video
• "99% accurate" here means: it catches 99 of 100 sick people, and gives a false alarm to 1 of 100 healthy people.
• 1 in 1,000 sick: in 1,000 people, 1 sick (caught) and about 10 false alarms, so 1 of 11 positives is sick: about 9%.
• 1 in 10 sick: 99 caught, about 9 false alarms, so about 92% of positives are sick. Same test, different town.
• A second, independent test of the 110 positives in a town of 10,000: about 10 sick and 1 false alarm remain, so 10 of 11: about 91%.
• A 99% face scanner looking for 1 person among 50,000 fans raises about 500 false alarms.
• In a 1978 study at Harvard Medical School hospitals, 11 of 60 doctors and students answered a question like this correctly (Casscells, Schoenberger & Graboys). Thomas Bayes' essay was published in 1763.

HOW THIS VIDEO WAS MADE
• My part: I choose the topic, check the facts against the sources above, review and approve the script, and review every scene before it goes out.
• Visuals: every animation is made by me for this video. No AI-generated images or video.
• Maths: every number on screen is calculated and double-checked before it's animated.
• Where AI helps: drafting the script and assisting with production, all reviewed by me. The narration is a synthetic voice.

Music: Cheel – Sunday Rain

#math #probability #BayesTheorem
```

## Tags (Tags field)
bayes theorem, bayes rule, false positive, base rate fallacy, medical test accuracy, 99 percent accurate test, conditional probability, probability paradox, why doctors retest, thomas bayes, statistics explained, math explained, math animation, numberstruck

## Thumbnail (A/B test)
- **`thumbnail_A.jpg`**: "PROBABLY FINE" (the town at night, your window lit amber with its POSITIVE letter, and the glowing 9%, 0:20)
- **`thumbnail_B.jpg`**: "ONLY ONE IS SICK" (the reveal: one glowing rose figure among ten blue ones, all holding letters, 1:45)
- **Start with B** (CTR review 2026-12-10: A/B test already ran on the live video: keep whichever Studio picked. If it was a draw, use B: A's "PROBABLY FINE" repeats the title), then click **Test & compare** and add A. Remake: edit `thumbs.json`, run `python core/thumbnail.py videos/bayes_test`.

## Pinned comment
`I rebuilt the first 30 seconds of this one after the first cut felt too slow. What made the 9% click for you: the town of 1,000, or the stadium?`

## Settings
Category **Education** · Audience **No, not made for kids** · Language English · Altered/synthetic content: **No**
(animated graphics, not realistic people or events) · Licence Standard · End screen: subscribe + `monty_hall`
or `birthday` · Add a card at 3:02 pointing to the Probability Surprises playlist.

## Ready replies (likely comments)
- *"So a positive test is meaningless?"* No: it raised your chance from 1 in 1,000 to about 1 in 11, a 90-fold jump. It just isn't the final word, which is why a second test follows.
- *"Real tests aren't exactly 99%/1%."* True: real tests have separate sensitivity and specificity. The numbers here are round so the counting is clean; the lesson (a rare condition makes false alarms dominate) holds for real tests.
- *"Doesn't the second test repeat the first one's mistakes?"* If it's the same test on the same sample, it might. That's why the video uses a different kind of test: the 91% assumes the two tests' errors are independent.
- *"I'm a doctor and we know this."* Good, and many do. The 1978 study is a famous wake-up call about how this question is easy to get wrong.
