# YouTube upload: monty_hall

> **LIVE: thumbnail test (overhaul 2026-12-13).** The video is already up; this is what to change in Studio.
> - **Title:** keep "The Game Show Question That Fooled Mathematicians" (no change).
> - **Studio steps:** Content → click the video → Details → Thumbnail → *Test & compare* → keep the current thumbnail (thumbnail_A.jpg) as the first one → add `thumbnail_v2_A.jpg` and `thumbnail_v2_B.jpg` from this folder → Done → Save. If a test is already running on this video, let it finish first.
> - New A: "STILL 50/50?": three stage doors, yours marked, a goat behind door 3. New B: "NOW SWITCH?": the video's 100 doors, 98 opened, two left shut.
> - Leave the test until Studio names a winner (up to 2 weeks), then keep the winner. If Studio doesn't offer Test & compare on this video, switch to `thumbnail_v2_A.jpg` and compare click-through rate over the next 14 days in Analytics → Reach.

- **File:** `monty_hall.mp4` (4:00, 1920×1080 landscape: a regular video, not a Short)
- **Playlist:** Probability Traps

## Title (pick one)
1. **The Game Show Question That Fooled Mathematicians** ← recommended
2. The Monty Hall Problem: Why Switching Wins 2 out of 3
3. Stick or Switch? The Puzzle That Fooled PhDs

## Description (paste as is)
```
Three doors. One car. Two goats. You pick a door, the host opens another to show a goat, and asks: do you want to switch? Most people say it's fifty-fifty. It isn't.

In 1990, Marilyn vos Savant said "always switch", and thousands of readers, many with PhDs, wrote in to tell her she was wrong. We play every way the game can go, open a hundred doors, and let a machine play a thousand games to settle it.

Chapters
0:00 Three doors, one car
0:10 The game
0:26 "It's fifty-fifty"
0:41 The letters from PhDs
1:03 Play every way it can go
1:49 Two out of three
2:01 Why switching works
2:21 A host who doesn't know
2:41 A hundred doors
3:17 A thousand games
3:33 Switch without blinking

The math in this video
• Your first pick is right 1 time in 3, and the host's reveal can't change that.
• So switching wins 2 times in 3.
• It only works because the host knows where the car is and always opens a goat door. A host who opens doors at random really would leave you at fifty-fifty.
The puzzle is named after Monty Hall, host of "Let's Make a Deal". Even Paul Erdős wasn't convinced until he saw a computer simulation.

HOW THIS VIDEO WAS MADE
• My part: I choose the topic, check the facts against the sources above, review and approve the script, and review every scene before it goes out.
• Visuals: every animation is made by me for this video. No AI-generated images or video.
• Maths: every number on screen is calculated and double-checked before it's animated.
• Where AI helps: drafting the script and assisting with production, all reviewed by me. The narration is a synthetic voice.

Music: Dyalla – GTA Type Beat

#math #probability #MontyHall
```

## Tags (Tags field)
monty hall problem, monty hall, three doors problem, switch or stay, probability puzzle, probability paradox, marilyn vos savant, paul erdos, game show math, conditional probability, counterintuitive math, math puzzle, math explained, math animation, numberstruck

## Thumbnail (A/B test)
- **`thumbnail_A.jpg`**: "STAY OR SWITCH?" (frame at 0:20)
- **`thumbnail_B.jpg`**: "NOT 50/50" (frame at 3:02)
- **Start with A** (CTR review 2026-12-10: already a good pair with the title), then click **Test & compare** and add B. YouTube shows both and keeps the one with more watch time (takes days to 2 weeks). Remake: edit `thumbs.json`, run `python core/thumbnail.py videos/monty_hall`.

## Pinned comment
`Would you have switched, before the 100 doors? Try it with three cups and a friend: twenty rounds is enough to see it.`

## Settings
Category **Education** · Audience **No, not made for kids** · Language English · Altered/synthetic content: **No**
· Licence Standard · End screen: subscribe + `card_shuffle`.

## Ready replies (likely comments)
- *"After the goat, it's two doors, so 50/50."* Only with a host who guesses. Ours is forced: two times in three, your pick was a goat, so he had to leave the car shut behind the other door.
- *"I simulated it."* Please share the result in the replies: it lands near 66.7% for switching every time.
