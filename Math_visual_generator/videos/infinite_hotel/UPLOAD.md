# YouTube upload: infinite_hotel

> **LIVE: thumbnail test (overhaul 2026-12-13).** The video is already up; this is what to change in Studio.
> - **Title:** keep "The One Guest an Infinite Hotel Can't Fit" (no change).
> - **Studio steps:** Content → click the video → Details → Thumbnail → *Test & compare* → keep the current thumbnail (thumbnail_C.jpg) as the first one → add `thumbnail_v2_A.jpg` and `thumbnail_v2_B.jpg` from this folder → Done → Save. If a test is already running on this video, let it finish first.
> - New A: "ALWAYS ROOM?": an endless hotel corridor, every door taken. New B: "FULL. STILL ROOM?": a key rack running off forever, every hook empty.
> - Leave the test until Studio names a winner (up to 2 weeks), then keep the winner. If Studio doesn't offer Test & compare on this video, switch to `thumbnail_v2_A.jpg` and compare click-through rate over the next 14 days in Analytics → Reach.

- **File:** `infinite_hotel_v2_final.mp4` (4:05, 1920×1080 landscape: a regular video, not a Short)
- **Playlist:** Infinity & Beyond

## Title (pick one)
1. **The One Guest an Infinite Hotel Can't Fit** ← recommended (CTR review 2026-12-10: the live title "Hilbert's Hotel: The Hotel That's Full, and Still Has Room" opened with jargon and repeated the thumbnail; change it in Studio)
2. Some Infinities Are Bigger Than Others (Hilbert's Hotel)
3. The Hotel That's Full, and Still Has Room (Hilbert's Hotel)

## Description (paste as is)
```
Every room is full. A new guest walks in. And the manager says: no problem.

Hilbert's infinite hotel can fit one new guest, a million, even a bus with infinitely many passengers. But there is one bus it can never fit, and finding it proves something astonishing: some infinities are bigger than others.

Chapters
0:00 A hotel with no vacancy
0:12 The infinite hotel is full
0:49 The trick: everyone moves one door up
1:24 A bus with infinitely many passengers
1:57 Infinitely many buses
2:09 The one bus that can't fit
2:41 The diagonal trick
3:11 The passenger with no room
3:31 Two sizes of infinity

The math in this video
• Room n → room n + 1 frees room 1. Room n → room 2n frees every odd room.
• Cantor's diagonal argument (1891): any list of endless 0/1 strings misses at least one, so they can never be counted.
• The counting numbers are "countable". Endless 0/1 strings (like the real numbers) are "uncountable".
The hotel is David Hilbert's thought experiment (1924); the diagonal argument is Georg Cantor's.

HOW THIS VIDEO WAS MADE
• My part: I choose the topic, check the facts against the sources above, review and approve the script, and review every scene before it goes out.
• Visuals: every animation is made by me for this video. No AI-generated images or video.
• Maths: every number on screen is calculated and double-checked before it's animated.
• Where AI helps: drafting the script and assisting with production, all reviewed by me. The narration is a synthetic voice.

Music: Aakash Gandhi – The Rising

#math #infinity #HilbertsHotel
```

## Tags (Tags field)
hilbert's hotel, hilbert hotel paradox, infinite hotel, infinity, sizes of infinity, bigger infinity, countable vs uncountable, cantor's diagonal argument, georg cantor, david hilbert, infinity paradox, math paradox, set theory, real numbers, math explained, math animation, numberstruck

## Thumbnail (A/B test)
- **`thumbnail_A.jpg`**: "FULL. STILL ROOM?" (frame at 0:05)
- **`thumbnail_B.jpg`**: "∞>∞" (frame at 0:50)
- **`thumbnail_C.jpg`**: "ONE GUEST CAN'T FIT" (the endless corridor, frame at 0:50): pairs with title 1
- Live now: `hilbert_thumbnail.jpg` (hand-made, off the channel template: replace it)
- **Start with C** (CTR review 2026-12-10: matches the new title; then add B as well (Test & compare takes up to 3)), then click **Test & compare** and add B. YouTube shows both and keeps the one with more watch time (takes days to 2 weeks). Remake: edit `thumbs.json`, run `python core/thumbnail.py videos/infinite_hotel`.

## Pinned comment
`Still my favourite of the ones I've made. Did the diagonal trick convince you, or does a bigger infinity still feel wrong?`

## Settings
Category **Education** · Audience **No, not made for kids** · Language English · Altered/synthetic content: **No**
(animated graphics, not realistic people or events) · Licence Standard · End screen: subscribe + `card_shuffle`
or `planets_gap` · Add a card at 3:31 pointing to the Infinity & Beyond playlist.

## Ready replies (likely comments)
- *"Infinity isn't a number."* Right, and no guest is ever sent to "room infinity": every move uses a real room number.
- *"How do infinitely many buses fit?"* Prime powers: bus 1 goes to rooms 2, 4, 8…, bus 2 to 3, 9, 27…, bus 3 to 5, 25, 125…; no two collide.
- *"Reorder the list and it's fine."* Any order fails the same way: the diagonal always builds a name that isn't on the list.
