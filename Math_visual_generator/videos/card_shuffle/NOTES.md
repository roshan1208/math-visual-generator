# card_shuffle: notes (history moved out of the big guides)

## Reel plan and build history (from REELS.md, entry #17)

#### 17. card_shuffle: "Higher or lower?" · 3D · M · **viral 7**
- **Mechanic:** higher or lower. A 3D riffle shuffle loops. Each beat, a huge number slams in to challenge it: seconds since the Big Bang (4.4×10¹⁷), sand grains on Earth (~10¹⁸), stars (~10²²), atoms in the Earth (~1.3×10⁵⁰). Is 52! bigger?
- **Frame 0 (thumbnail):** cards mid-riffle arching in a bridge on green felt.
- **On-screen line:** "Bigger or smaller?"
- **Clarity (what the viewer reads):** by 1.5 s: "Ways to shuffle 52 cards" with a big "52!" readout. Each challenger is labelled with its name and number ("Seconds since the Big Bang: 4.4×10¹⁷"). Rule: "Is 52! bigger?" Reveal caption with the digits: "Bigger than all of them."
- **Comment bait:** "Higher or lower, round 4?"
- **Reveal (27–29 s):** the 68 digits of 52! ≈ 8.07×10⁶⁷ fill the screen.
- **Loop (seamless wipe):** the riffle never stops. On the last beat a full cascade of cards sweeps across the screen, covering the digits, and
  lands in frame 0's bridge pose.
- **Beats:** one challenger per bar, the riffle on 16ths, the digits slamming in 16ths on the drop.
- **Open question:** "So has any shuffle *ever* repeated?"
- **Honest:** we only use well-sourced estimates, cited in the description. We don't use "atoms in the galaxy" (the estimates vary too much).
- **Why 7:** satisfying riffle ASMR plus a game, but the numbers are abstract.
- **Built (2026-12-14), `card_shuffle/reel/`, 20 s, Remotion 3D.** What the build changed:
  - **20 s, not ~29.** The deck riffles once per 2 bars (split, riffle, push, bridge, cascade), five times per loop, so the seam is the cycle's own start. Each card is a bendable slab (thumb curl for the riffle, an arch for the bridge); the riffle drops 26 + 26 cards in clumps of 1-3.
  - **Rounds come fast:** one challenger per bar at 1, 3, 5, 7 s (each lights a suit pip). The digits spin from 10 s and lock 4 per 16th on the 12 s drop; "Bigger than all of them." at 14.5 s, each pip then shows its power of ten.
  - **Frame 0** carries the subject label and the gold "52!" with "Bigger or smaller?" (subject named on frame 0, not at 1.5 s).
  - **Numbers:** sand ~7.5×10¹⁸ (Univ. of Hawaii estimate) instead of "~10¹⁸"; stars ~10²³ to match the long video's verify.py.
  - **Wipe:** the stream of cards flies across the lens in a second canvas above the text, so it really covers the digits; the overlays swap behind it.

## Depth/halo cost (from NEXT_VIDEO.md)

- Halos (`lit`/`grounded`) took render time from 75 s to 143 s at 480p. Its `win` per-part opacity scaler is the pattern for fading lit groups. Its scene.py is the depth/hits reference.
