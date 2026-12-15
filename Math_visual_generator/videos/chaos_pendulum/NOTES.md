# chaos_pendulum: notes (history moved out of the big guides)

## Reel plan and build history (from REELS.md, entry #1)

#### 1. chaos_pendulum: "1,000 pendulums, one line" · 3D · M · **viral 9**
- **Mechanic:** wait for it. 1,000 double pendulums start a billionth of a degree apart, so they look like *one* pendulum. On the drop they burst into a rainbow fan. It is not a game: the split is a jaw-dropping moment people rewatch, and that beats a guessing game here.
- **Frame 0 (thumbnail):** one bright white double pendulum mid-swing on black. A long glowing arc trails behind it, edged with a thin rainbow fringe.
- **First 3 s (review fix):** at 0.4 s a fast macro push-in on the arm shows it is not one line but a bundle of 1,000 hair-thin coloured arms; the line "1,000 pendulums. 0.000000001° apart." lands by 1.5 s. Without this, the opening is 8 s of plain swinging and people swipe.
- **On-screen line:** "1,000 pendulums. Wait for it…"
- **Clarity (what the viewer reads):** the frame-0 line names it ("THERE ARE 1,000 PENDULUMS HERE"); "started 0.000000001° apart" must be on screen by 3 s, or the split means nothing. A small sim clock (0:00 → 0:30, "real time") shows how fast it falls apart. Reveal caption at the bloom: "A billionth of a degree." Rewind caption: "Same physics, run backwards."
- **Comment bait:** "At what second did they split?" (makes people rewatch and scrub).
- **Reveal:** the first hairline split at ~9–10 s (a split that early is honest: the fan is 1,000 × 1e-9 rad wide), the full rainbow bloom by ~13 s, then ~10 s of mesmerising chaos (the part people watch on repeat). The rewind is the second payoff in the last 3 s. verify.py measures the real split and bloom times from the sim; the beats follow them, not the other way round.
- **Loop (rewind, kept on purpose):** the 1,000 trails fold back into one pendulum at 3× reverse. We keep it because un-mixing chaos is a
  second jaw-drop that rewards a rewatch ("how did it come back?"). It is also honest: the equations are time-reversible, so this is the same
  simulation run backwards. A seamless version is impossible, because chaos never returns to a single line by itself.
- **Beats:** the push-in on beat 1; tick-tock swings on beats to bar 4; the first split on the snare at bar 5 (~9–10 s); the bloom on the drop (~13 s); the rewind (26–29 s) on a reverse riser into frame 0.
- **Open question:** "Why can't anyone forecast this, or the weather?"
- **Why 9:** this kind of chaos clip already goes viral organically. It's mesmerising, needs no setup, and is honest (a real RK4 sim with ε = 1e-9 rad).
- **Built (2026-12-12), `chaos_pendulum/reel/`, 20 s.** What the measurements and the draft review changed:
  - **Timing:** the visible split comes late (1 px at sim 10.5 s, the fork at 13.77 s), so the reel is retimed. The opening plays at 2.6×, with the split on the 0:04 snare. Bullet time runs 0.27×→0.08×, and the fork lands on the 0:12 drop. The chaos plays at 1.35× until 0:18. The rewind takes 18–20 s and lands on the release from rest, so the seam is a natural turning point.
  - **Frame 0:** "THERE ARE 1,000 / PENDULUMS HERE" (the user: the first seconds must hook). The camera orbit starts at 1.5 s and opens the white pendulum into a rainbow stack.
  - **Look:** light bloom only, with a flash on the drop.
  - **Engine:** the kit's new `python` engine (numpy light buffer).
