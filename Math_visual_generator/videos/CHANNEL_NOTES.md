# CHANNEL_NOTES: channel-wide history moved out of the guides (do not read by default)

## From SCRIPT_GUIDE.md
- Examples of Act 2 depth sections: "but why pi?" (colliding_blocks); "a second positive test" (bayes_test); "real cities that removed a road" (braess); "so what about a sphere?" (antipodes).
- Retired formulas, counts per authenticity audit 2026-12-13: "So next time you..." ends 6 videos; "Mathematicians (Physicists) call this..."/"It's called..." in 7; "By the end, you'll see..." in 5; "Think about it for a..." in 3; "Not roughly. Exactly." in 2; "Most people say..." more than once in a row of videos. Good closing gestures: coin_rotation "There's always one more turn", a callback (time_dilation), one plain line and silence (chaos_pendulum).
- Story shapes seen: scale_ladder (planets_gap), escalating_challenge (infinite_hotel), mystery (why muons reach the ground), myth_buster ("switching doesn't matter"), guess_first (23 people, birthdays), thought_experiment (card_shuffle), race (brachistochrone). Narration styles: awe, curious_friend, deadpan, storyteller, coach (defined in core/identity.py).
- Hard ai_phrases hits include "let's dive in", "here's the catch", "delve", "in this video", "ever wondered", "testament to". Warnings: repeated "not just X but Y", "But wait", one opener used 4+ times, too many "X, Y and Z" lists or questions. Viewers spot "AI slop" instantly; one stock line gets the channel called "fully AI". Prefer rough human phrasing ("That's a lot of paper.").
- Fragment example: "True sizes. True distance."; "Not quite."
- The five built videos (at the time) ranged 2.4-2.6 words/s while speaking.

## From NEXT_VIDEO.md
- Kokoro with `*word*` sounded like "...get a | Room." (a gap, then a one-word sentence), so narrate.py ignores `*` for kokoro.
- 3D prototype origin: Longform's heliosphere prototype. A 6 s 3D shot at 1080p60 takes about 2-3 min to render.
- Identities used so far live in `videos/identities.json`; if the music menu runs out, `assign` warns: add new royalty-free tracks to `music/` rather than reusing one.
- Thumbnail origin story: screen_yellow's lemon beat early dark flat thumbnails (see screen_yellow/NOTES.md).

## From REELS.md (v2 review, 2026-12-14)
- Verdict on the first 12 reels: great concepts and visuals but "as a viewer I expected more, some satisfaction is missing". Data: planets_gap reel 17k+ Shorts views; screen_yellow (opens with a guessing game) 1,300+. 8 of 12 reels ended on a *new* question; 7 of 12 shared one template (20 s, drop at 12 s); sound peaked at ~60% then sank to -20...-30 dB for the last 2 s to feed the seamless loop.
- Winners share: a bet or task in second one a child understands, visible progress toward the answer, an answer you can see (planets_gap, slice_einstein, screen_yellow opening). slice_einstein: stop the knife when you know who it is; 254 cuts on a sound's beat (measure onsets: 254 not 71).
- Reels finished before the variety rule (chaos_pendulum, planets_gap, monty_hall) are the baseline, not re-rendered unless asked.
- Kit checks: loop mean diff < 2/255; format 1080x1920, 60 fps; unbuilt reels of older videos go through `/reel`.

## Reel numbers kept as examples (REELS.md)
- planets_gap formula example: red "3,700 km TOO BIG" at 30%, "WAIT FOR THE MOON"; exact numbers that sparked comments: "384,400 km!", "Saturn's rings?".
- Beat grid: 120 BPM default, so trending sounds at 120 (or 60/240) line up.
