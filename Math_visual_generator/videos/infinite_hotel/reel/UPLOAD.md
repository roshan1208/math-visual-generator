# Upload: infinite_hotel_reel (reel, 0:20, 1080×1920)

Two files, same picture:

| File | Sound | Use it for |
|---|---|---|
| `infinite_hotel_reel.mp4` | my own synthesized track: the elevator's ding, a pizzicato line over a plucked upright bass, the front-desk bell, one plucked note per hopping guest (a rising run), the wave's accelerating shimmer, a held breath, the drop with the sign's NO buzzing off, the new guest's footsteps (−14 LUFS) | **the default upload** (YouTube Shorts, Instagram, TikTok, X, the website) |
| `infinite_hotel_reel_trendsync.mp4` | only my quiet cut sounds: the ding, the suitcase, the text stamps, the bell, a wooden knock per hop, the drop, the sign's click (−24 LUFS) | Instagram Reels / YouTube Shorts with a **trend sound attached in-app** |

The picture is cut to a 120 BPM grid (beat 0.5 s, bar 2 s), counted from **0:00**:
- **0:00** the elevator dings (the hit on frame 0); a new guest steps out with a red suitcase
- 0:01 "New guest" · 0:02 "Where does he go?"
- **0:04 the bell: "Everyone: move one room up."** Rooms 1–16 hop one door up, one per 16th note
- 0:06 the wave races down the corridor; the readout counts to 1,000,000,000 by 0:08
- 0:08 "every guest: room n → room n + 1"; the camera pulls back
- **the drop at 0:10: room 1 is empty**, the sign's NO goes dark (VACANCY), "Room 1 is free."
- 0:12 the new guest takes room 1 · 0:13 NO lights again · 0:13.5 the open question · 0:17.5 "Still…"

The reel loops: "Still…" runs into frame 0's "…every room is full", and the corridor at 0:20 is the corridor at 0:00.

## Attaching a trend sound in-app (optional)

Pick a trending sound at **120 BPM** (60 and 240 BPM also line up) with a clear drop. Our drop is at 0:10, five bars in.

**Instagram (Reels)**
1. New Reel → pick `infinite_hotel_reel_trendsync.mp4`. Don't trim it; the full 20 s is the loop.
2. Tap **Audio** (♫) → search for the sound, or open a Reel that uses it → **Use audio** → choose this video.
3. Drag the sound's start so that **its drop lands at our 0:10**: start the sound 10 s before its drop. If it has no clear drop, start it on a downbeat at 0:00.
4. **Mix / Controls:** trend sound 100, "Camera audio" (my cut sounds) about 30–50.
5. **Check sync before posting:** the hop knocks at 0:04–0:06 should run on its 16ths, and NO going dark at 0:10 on its drop. If they drift, move the start point.
6. Cover: **Edit cover → Add from camera roll → `thumbnail.png`** (frame 0: the endless corridor, a guest at every door, "HOTEL ∞ · NO VACANCY", "…every room is full"). It doesn't give the answer away. If you can't upload a cover, pick the frame at 0:00. **Never pick 0:10–0:13:** the empty room 1 and the VACANCY sign are the answer.

**YouTube Shorts**
1. In the YouTube app: Create → Short → upload `infinite_hotel_reel_trendsync.mp4` → **Sound** → pick the sound and set its start the same way (drop at 0:10).
2. **Volume:** "Original sound" about 30%, "Added sound" 100%.
3. Check sync at 0:04 and 0:10 before you post.
4. If you don't attach a sound, upload `infinite_hotel_reel.mp4` instead (self-contained).

## Title
1. **Every room is full. Infinite rooms. One more guest. 🏨** ← recommended
2. The hotel with infinite rooms has no vacancy. Where does he go?
3. A full hotel that can always fit one more

## Description (paste as is)
```
A hotel with infinitely many rooms, and every one is taken. One more guest arrives. Where does he go?

The manager rings the bell: everyone moves one room up. The guest in room 1 goes to room 2, room 2 to room 3, room n to room n + 1. Nobody is left without a room, because there is no last room to fall off the end. And room 1 is now free. The hotel was full, it took one more guest, and it's still full.

But there is one kind of guest this hotel can never fit, however it shuffles. Who? → full video on the channel.

About the picture: in the maths every guest moves at the same moment. The reel shows the move as a wave (one guest per beat, then racing to a billion and beyond) so you can watch it happen; the rule is the same for every n. The readout counts the wave honestly: each number it shows is a guest who has already moved.

Sources: David Hilbert's infinite-hotel thought experiment (lecture "Über das Unendliche", 1924; popularised by George Gamow, "One Two Three... Infinity", 1947). Georg Cantor, "Über eine elementare Frage der Mannigfaltigkeitslehre" (1891), for the guest who never fits.
Sound: synthesized for this video.

Animation made by me, every number double-checked. No AI-generated images or video. AI assists with production; the idea, design and final check are mine.

#maths #infinity #hilbertshotel #math #paradox #puzzle #science #shorts
```

## Hashtags
`#maths #infinity #hilbertshotel #math #paradox #puzzle #science #shorts`
Instagram: add `#reels #mathfacts #brainteaser`; skip `#shorts`.

## Pinned comment
> Where does the new guest go? Answer before 0:10 👇 And the one guest this hotel can never fit is in the full video.

## Link the full video
- YouTube: set the Short's **Related video** to *The One Guest an Infinite Hotel Can't Fit* (infinite_hotel). That makes "→ full video on the channel" true. Add the Short to the **Infinity & Beyond** playlist (the long video's playlist).
- Instagram: put the long video link in the bio or a story. The description says "full video", not "link".

## Settings
Category **Education** · Audience **No, not made for kids** · Altered/synthetic content: **No** (an animated diagram of a thought experiment, not realistic people or events).

## Ready replies (likely comments)
- *"Just put him in the last room."* There is no last room: after every room n comes room n + 1. That's exactly why everyone can move up and nobody falls off the end.
- *"Then it wasn't really full."* It was: every room had a guest. With infinitely many rooms, "full" and "room for one more" stop being opposites. That's the whole surprise.
- *"Moving everyone would take forever."* In the thought experiment everyone moves at the same moment. The reel draws it as a wave so you can see it; the description says so.
- *"Could it fit infinitely many new guests?"* Yes: send room n to room 2n and every odd room is free. The full video does it with a whole bus.
- *"So it can fit anyone?"* No. Some infinities are bigger, and there is a guest list it can never fit. That's the full video.

## What's checked (`python verify.py`)
- **Hilbert's move:** room n → n + 1 plus the new guest in room 1 gives every room exactly one guest (checked for rooms 1–100,000).
- **The readout:** rooms 1–16 leave on 16ths from the bell at 0:04; the wave reaches room 1,000,000,000 exactly on the 0:08 beat; every number shown is a guest who has already left, and it rises every frame.
- **The picture's motion:** no two hopping guests ever collide; room 1 is empty from 0:04.5 until the new guest arrives at 0:12; he never walks through a wall, and the camera never comes near him or the sign.
- **The seam:** the camera has the same pose and the same push-in on both sides; the last frame has the new guest in room 1, facing the corridor, suitcase no longer highlighted, which is frame 0. Every overlay except frame 0's line is gone by 17.15 s, and "Still…" by 19.75 s.
- **Safe zones:** every caption measured in Century Gothic Bold at its size and position, the "New guest" label along his projected path, and room 1's spot on the drop, all clear of the top 220 px, the bottom 420 px and the right 140 px.
- **Kit checks:** my cut sounds land on all 28 beat events in both mixes. Both exports pass format, loudness and the loop check. Frame 0 is saved at feed size in `build/thumb_200.png`.
