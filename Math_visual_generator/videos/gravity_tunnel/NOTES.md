# gravity_tunnel: notes (history moved out of the big guides)

## Reel plan and build history (from REELS.md, entry #19)

#### 19. gravity_tunnel: "Bet on a ball" · 3D · M · **viral 7**
- **Mechanic:** bet on a lane. A cut-away Earth with three straight tunnels: through the centre, a medium chord and a short London–Paris chord. Three balls drop together, and the viewer bets which one comes out first.
- **Frame 0 (thumbnail):** a cut-away Earth with a glowing core, three tunnels and three coloured balls at their mouths.
- **On-screen line:** "Which ball wins?"
- **Clarity (what the viewer reads):** the setup must be stated by 3 s: "Tunnels through Earth. Drop a ball. No air, no friction." Lane labels with lengths ("through the centre: 12,742 km", "London–Paris: 344 km"). A live race clock. Reveal caption: "Dead heat: 42 minutes."
- **Comment bait:** "1, 2 or 3?"
- **Reveal (26–28 s):** all three pop out at the *same instant*. A photo-finish strip shows 42:12 for each.
- **Loop (seamless camera turn):** as the balls pop out, the camera orbits 180° round the Earth, so the exit side becomes frame 0's entrance view.
  The balls are momentarily at rest at the top of their swing, which is where frame 0 starts. The motion is physically the next half period.
- **Beats:** the oscillation's half-period maps to 8 bars; the mid-point (top speed) is the snare roll; the dead heat lands on the drop.
- **Open question:** "Why does every tunnel take 42 minutes?"
- **Honest:** this assumes a uniform-density Earth with no friction, stated in the description (the real Earth takes about 38 min through the centre).
- **Why 7:** a counter-intuitive tie, and the 3D assets exist.
- **Built (2026-12-13), `gravity_tunnel/reel/`, 22 s, Remotion 3D.** What the build changed:
  - **Geometry:** the Earth is cut along the great circle through London and Paris, so all three lanes lie in one face: ① London → Paris (344 km, to scale, shown in an in-place ×8 loupe), ② through the centre, ③ an 8,000 km off-centre chord. Lanes are numbered left to right. NASA Blue Marble skin, layers at PREM radii.
  - **Loop:** the full swing there and back, not a 180° camera orbit (a sliced Earth isn't symmetric, so the continents would jump). The balls fall back (the next half-period, sped up) and reach their mouths at the seam.
  - **Timing:** the race is 8 bars as planned, with half-way (top speed) at 8 s and the dead heat on the drop at 16 s. The reel is 22 s, not 28. Live speed readouts per lane; the playback speed varies (the clock stays true).
- **Rebuilt as v2 (2026-12-14, `/reel fix`), 20 s.** Graded against the satisfaction checklist: it failed 5 of 7 (one composition for 22 s, a caption payoff, no "why", a fading return swing, 8 small text items, a closing question). What changed:
  - **Bet:** coloured balls (① coral, ② cyan, ③ gold), 1.6× bigger, with big badges at their mouths for the first 4 s; the lane labels, km/h readouts, "RACE CLOCK" and ×8 are gone (lengths and speeds moved to the description).
  - **Four states:** wide (0–3.5 s) → pushed in and swung to the face, ball ② through a flaring core at top speed (8 s) → high and wide with speed streaks (a streak = the last 6 race minutes, so its length is true speed): "Longer tunnel = faster ball." → three photo-finish strips (13 s), each zoomed to its own tunnel so the balls move in lockstep toward one lime finish line.
  - **Payoff as an event (16 s, 80%):** all three touch the line in the same frame (white flash, lime bursts, "Dead heat." / "42 minutes"); the race clock freezes (a photo finish). Held 4 s; a resolving hit at 18 s; the A major chord rings to the cut (about −13 dB, above the groove).
  - **Loop:** the return swing is dropped; a hard answer → bet cut (like square_drill). v1 is kept as `*_v1.*`.
