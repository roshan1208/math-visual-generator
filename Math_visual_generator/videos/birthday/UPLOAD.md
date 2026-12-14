# YouTube upload: birthday

> **Quick upload (thumbnail overhaul 2026-12-13).** Use these when you upload.
> - **Title:** Just 23 People, and It's a Coin Flip Two Share a Birthday
> - **Thumbnail to upload first:** `thumbnail_v2_A.jpg` ("WHICH TWO?": a cake with 23 lit candles, two flames joined by a glowing thread)
> - **Add in Test & compare:** `thumbnail_v2_B.jpg` ("SAME DAY?": a year calendar on cork, 23 pins, two in the same square)
> - Title kept: it already says the number and the odds. A asks the question the title raises (which two?); B shows it on a calendar.
> - Old `thumbnail_A/B.jpg` are kept but superseded. The files are in this folder. Leave the test running 1–2 weeks.

- **File:** `birthday.mp4` (4:13, 1920×1080 landscape: a regular video, not a Short)
- **Playlist:** Probability Surprises (the same playlist as bayes_test and monty_hall: use one name for all three)

## Title (pick one)
1. **Just 23 People, and It's a Coin Flip Two Share a Birthday** ← recommended
2. The Birthday Problem: Why 23 People Is Enough
3. 23 People, 253 Handshakes: The Birthday Paradox

## Description (paste as is)
```
Twenty-three people in one room. What are the odds that two of them share a birthday? About fifty-fifty.

That sounds wrong, because a year has 365 days. But you're not looking for your own twin: any two people will do. Twenty-three people hide 253 handshakes, and every one of them is a chance for a match.

Chapters
0:00 23 people, a 50/50 chance
0:12 A calendar that's mostly empty
0:30 Your own odds: about 6%
0:48 The wrong question
0:57 Count the handshakes
1:12 253 chances
1:26 Why your odds looked so small
1:39 Why you can't just add chances
1:57 Flip the question: everyone different
2:27 Why the chances multiply
2:40 Watch the odds fall
2:53 Guest number 23
3:06 30, 50, 70 people
3:25 One honest catch
3:37 Your own birthday twin
3:49 Not really a paradox

The math in this video
• 23 people make 23 × 22 ÷ 2 = 253 pairs.
• The chance all 23 birthdays differ is 365/365 × 364/365 × … × 343/365 ≈ 49.3%, so a shared birthday ≈ 50.7%.
• 30 people: ≈ 71%. 50 people: ≈ 97%. 70 people: ≈ 99.9%. Certainty needs 366 people.
• For even odds that someone shares YOUR birthday, you need 253 other people.
• We assume 365 equally likely days (no 29 February). Real birthdays bunch up by season, which only makes a match more likely.

HOW THIS VIDEO WAS MADE
• My part: I choose the topic, check the facts against the sources above, review and approve the script, and review every scene before it goes out.
• Visuals: every animation is made by me for this video. No AI-generated images or video.
• Maths: every number on screen is calculated and double-checked before it's animated.
• Where AI helps: drafting the script and assisting with production, all reviewed by me. The narration is a synthetic voice.

Music: Musicas Para O Dia a Dia – Música para leitura

#math #probability #BirthdayParadox
```

## Tags (Tags field)
birthday paradox, birthday problem, 23 people same birthday, shared birthday probability, probability puzzle, probability explained, handshake problem, counting pairs, math paradox, math puzzle, statistics, math explained, math animation, numberstruck

## Thumbnail (A/B test)
- **`thumbnail_A.jpg`**: "NOT 23. 253." (frame at 1:18: the ring of 23 guests with all 253 handshakes drawn): **start with A**. The title says 23, and the thumbnail says the real number is 253, which makes people want to know why.
- **`thumbnail_B.jpg`**: "ALMOST SURE" (frame at 3:21: 70 people in the room, a 99.9% chance of a match): the test partner, which adds the escalation the title doesn't give.
- Upload A, then click **Test & compare** and add B. YouTube shows both and keeps the one with more watch time (takes days to 2 weeks). Remake: edit `thumbs.json`, run `python core/thumbnail.py videos/birthday`.

## Vertical trailer (a YouTube Short)
- **`birthday_vertical.mp4`** (56 s, `poster` layout): the hook through the turn (0:00–0:56), ending on "Anyone and anyone." and the WATCH IT ALL card.
- Upload it as a Short and set its **Related video** to the full video. Remake: `python core/trailer.py videos/birthday --layout poster`.

## Pinned comment
`Half of 365 is about 183, the number most people reach for. What was yours, before the handshakes?`

## Settings
Category **Education** · Audience **No, not made for kids** · Language English · Altered/synthetic content: **No**
(animated graphics, not realistic people or events) · Licence Standard · End screen: subscribe + `bayes_test`
or `monty_hall` · Add a card at 2:53 pointing to the Probability Surprises playlist.

## Ready replies (likely comments)
- *"That can't be right, 23 is way less than 365."* You'd be right if it were YOUR birthday: that needs 253 other people. Any two people is a different question: 23 people make 253 pairs, and each pair is a chance.
- *"What about leap years?"* We left out 29 February to keep the counting clean. Adding it changes the 23-person chance by about a tenth of a percentage point; it's still just over 50%.
- *"Birthdays aren't evenly spread."* True, they bunch up by season. Uneven birthdays make a match more likely, not less, so 23 is if anything a slight overestimate.
- *"Why can't you just add up the chances?"* Because they overlap: with 30 people, adding gives more than 100%. Multiplying the chance that everyone is different avoids double-counting.
