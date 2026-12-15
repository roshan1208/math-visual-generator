# infinite_hotel: notes (history moved out of the big guides)

## Reel plan and build history (from REELS.md, entry #14)

#### 14. infinite_hotel: "Full hotel. New guest." · 3D · M · **viral 7**
- **Mechanic:** a domino wave. An endless glowing corridor in which every door is lit as occupied. A bell rings, and every guest steps one door right in a wave that runs off to infinity. Room 1 goes dark: free.
- **Frame 0 (thumbnail):** an endless corridor of glowing doors running to a vanishing point. One-point perspective reads at any size.
- **On-screen line:** "…every room is full" (the second half of a sentence loop)
- **Clarity (what the viewer reads):** "every room is full" doesn't say *infinite*. Put a sign "HOTEL ∞ · NO VACANCY" over the corridor from frame 0 (it is in every frame, so the loop is safe). Room numbers on the near doors. When the bell rings: "Everyone: move one room up." Reveal caption: "Room 1 is free."
- **Comment bait:** "Where does the new guest go?"
- **Reveal (26–28 s):** room 1 is empty and the new guest walks in.
- **Loop (seamless + sentence loop):** the guest fills room 1, so every door is lit again, as at frame 0. The camera dollies exactly one door
  spacing per loop, so the corridor is identical. The last word "Still…" runs into "…every room is full".
- **Beats:** the wave moves one door per 16th; the bell lands on bar 1; the dark door lands on the drop.
- **Open question:** "And the one guest it can *never* fit?"
- **Why 7:** it's our best long video, so the reel feeds a proven funnel.
- **Built (2026-12-13), `infinite_hotel/reel/`, 20 s, Remotion 3D.** What the build changed:
  - **Look:** the first light reel (paper palette: cream walls, teal doors and runner, brass). The corridor is lit analytically (downlights, the warm spill through every doorway, wall washers, corner occlusion, haze) so it runs 330 m deep. Guests are faceless figures in bowler hats, each with a suitcase at his door; the new guest's suitcase is the amber accent until he checks in.
  - **Hook:** the elevator dings on frame 0 and the new guest steps out by 0.8 s. The sign flips NO VACANCY → VACANCY on the drop, as the visible payoff beside "Room 1 is free."
  - **Wave:** rooms 1–16 hop on 16ths from the bell at 4 s, then the front accelerates to room 10⁹ exactly on the 8 s beat (a readout counts it); "room n → room n + 1" at 8 s. The description says the maths moves everyone at once.
  - **Camera:** not one door per loop (the room numbers would jump at the seam). It pushes in through the wave, pulls back for the drop at 10 s, and returns to frame 0's pose with the same push-in speed.
  - **Sentence loop:** "Still…" lands at 17.5 s on its own row; "…every room is full" lands at 19.5 s and runs across the seam, so frame 0 shows it whole.

## Script and build lessons (from SCRIPT_GUIDE.md, NEXT_VIDEO.md)

- v1 feedback: "too fast, no hook connection". v2 is the user's favourite: one persistent world (corridor of doors), characters with roles (orange newcomer, black residents), rule cards (`n -> n+1`, `n -> 2n`) after the action, contrast inset ("in a normal hotel, this fails"), guided proof walk, callback ending in the same world.
- Longest re-hook gap 48 s. Source of the shared helpers now in base.py.
- Main flaw left in v2: text cropped by the frame edge (NO VACANCY sign at 16, 104 and 215 s, the ledger at 166 s, the "new name" row under the captions at 180 s). QA now names such text: frame it fully, pin it, or shrink it.
- Dialogue example: "everyone, please step one door up"; "Nobody is checking out. There's no empty room anywhere. And there is no last room."
