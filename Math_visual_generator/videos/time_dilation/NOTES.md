# time_dilation: notes (history moved out of the big guides)

## Reel plan and build history (from REELS.md, entry #23)

#### 23. time_dilation: "It should die" · 3D · M · **viral 6**
- **Mechanic:** a doomed countdown. A muon is born 15 km up with a 2.2 µs life timer. At that lifetime, without relativity, it should die after ~660 m. Watch the timer and the altitude: it reaches the ground.
- **Frame 0 (thumbnail):** a bright streak falling from a dark-blue sky towards a glowing horizon.
- **On-screen line:** "It shouldn't make it"
- **Clarity (what the viewer reads):** a muon is unfamiliar: by 1.5 s, "A muon. Lives 2.2 µs." Live readouts: its own timer and the altitude. A dashed line "should die here (660 m)". Reveal caption at the beep: "Its clock runs slow."
- **Comment bait:** "Does it reach the ground?"
- **Reveal (26–28 s):** a detector beeps at sea level.
- **Loop (seamless rain):** the camera holds the whole 15 km column, and muons arrive once per reel length. As one hits the detector, the next
  is entering at the top, exactly as in frame 0. Each timer rides with its own muon, so nothing resets.
- **Beats:** the altitude marks tick on beats and the detector beep lands on the drop.
- **Open question:** "How does a particle cheat its own clock?"
- **Honest:** a population of muons with v ≈ 0.998c (γ ≈ 16). Show that many survive, not all of them.
- **Why 6:** a great story, but the hook isn't familiar.
- **Built (2026-12-13), `time_dilation/reel/`, 22 s, python engine.** What the build changed:
  - **Speed:** 99.95% c (γ ≈ 32, a typical ~3.3 GeV sea-level muon) instead of 99.8%. At γ ≈ 16 its own clock would read 3.2 µs at the ground, more than its "2.2 µs" life, which confuses a stranger. At γ ≈ 32 it reads 1.58 µs (0.7 lifetimes). The description explains why the long video's example uses ×16.
  - **Readouts:** "Earth's clock" rides with the muon, turns red at the line and counts lifetimes (22.8 at sea level). "Its own clock" is hidden until the landing; that reveal is the payoff.
  - **Camera:** a close-up at the top (the 660 m line is big), then it rides down with the muon, lands on the detector at 0:18 (the drop), pulls out to the whole column (the trail vs the tiny 660 m mark), and pushes back in to the top. The next cosmic ray hits on frame 0. The playback speed varies (the clocks stay true), so the km marks land on beats.

## QA lesson (from NEXT_VIDEO.md)

`SPARSE` QA flags usually mean thin lines on a big empty background (time_dilation's graphs): give the frame a subject with mass (filled shape, glow, card) or push the camera in.
