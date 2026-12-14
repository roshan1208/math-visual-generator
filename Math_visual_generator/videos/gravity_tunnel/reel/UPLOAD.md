# Upload: gravity_tunnel_reel (reel v2, 0:20, 1080×1920)

One file: `gravity_tunnel_reel.mp4`, with our own synthesized track (−14 LUFS): the steel release clack, a whirr that follows
the balls' true speed, a snare roll and a core boom at top speed, a shutter snap as the photo-finish strips slide in, ticking
16ths and a riser into the finish, the dead heat on the drop, then an A major chord that rings to the end with a resolving
hit at 0:18. Use it everywhere (YouTube Shorts, Instagram, TikTok, X, the website). There is no trendsync variant (one
export per reel since 2026-12-14). v1 (22 s, seamless return swing) is kept as `gravity_tunnel_reel_v1.mp4` until v2 is approved.

The picture is cut to a 120 BPM grid (beat 0.5 s, bar 2 s), counted from **0:00**:
- **0:00** the bet: "Which ball wins?" over the cut-away Earth; the three coloured balls let go (the clack on frame 0)
- 0:01 the setup: "Tunnels through Earth. No friction."
- 0:03.5 the camera pushes in toward the cut face
- **0:08 ball ② flies through the core at top speed** (the core flares, the snare roll lands)
- 0:10 high and wide: speed streaks (their length is each ball's true speed), "Longer tunnel = faster ball."
- 0:13 three photo-finish strips slide in, one per exit, each scaled to its own tunnel so the balls move in lockstep
- **0:16 the drop: all three touch the finish line in the same frame.** "Dead heat." / "42 minutes"
- 0:16–0:20 held; a resolving hit at 0:18 and a quiet "Full story → full video"
- 0:20 a hard cut back to frame 0's bet (the reel loops answer → bet)

## Cover
**Edit cover → Add from camera roll → `thumbnail.png`** (frame 0, moved down 60 px so the headline sits inside the 3:4 grid
crop: the sliced Earth, three tunnels, three coloured balls at their mouths under "Which ball wins?"). It doesn't give the
answer away. If you can't upload a cover, pick the frame at 0:00. **Never pick 0:13–0:20:** the strips and "Dead heat" are the answer.

## Title
1. **London → Paris or straight through the Earth: which ball wins? 🌍** ← recommended
2. 344 km vs 12,742 km. Same time.
3. Drop a ball through the Earth. Then guess again.

## Description (paste as is)
```
Three straight tunnels through the Earth: London to Paris (344 km), one straight through the centre (12,742 km) and one 8,000 km off-centre. Drop a ball into each at the same moment. No air, no friction. Which comes out first?

None. All three arrive at the same instant: 42 minutes 12 seconds. The longer the tunnel, the steeper it dives and the harder gravity pulls the ball along it, and the two effects cancel exactly. The ball through the centre peaks at 28,460 km/h; the London–Paris ball at 767 km/h.

The full video on the channel shows why the two effects cancel, and what changes on the real Earth.

The numbers: Earth's mean radius 6,371 km and surface gravity 9.81 m/s² give π√(R/g) = 2,532 s = 42:12 one way, for any straight tunnel. This assumes a uniform-density Earth and no air or friction. The real Earth is denser toward its core: the trip through the centre would take about 38 minutes, while short, shallow tunnels like London–Paris stay near 42. So on the real Earth it's a near-tie, not an exact one. The clock and the balls are true at every frame, but the playback speed changes (fast off the line, slow into the finish), and the clock stops at the finish for the photo finish. The tunnels are to scale (London–Paris dips only 2.3 km below the surface), so its lane is shown 8× in a magnifier; each photo-finish strip is zoomed to its own tunnel, which is why the three balls line up. The Earth is cut along the great circle through London and Paris; its layers are drawn at their real radii (PREM).

Sources: P. W. Cooper, "Through the Earth in Forty Minutes", American Journal of Physics 34, 68 (1966). A. R. Klotz, "The gravity tunnel in a non-uniform Earth", American Journal of Physics 83, 231 (2015). Dziewonski & Anderson, Preliminary Reference Earth Model (1981). Earth imagery: NASA Blue Marble Next Generation (NASA Earth Observatory / GIBS).
Sound: synthesized for this video.

Animation made by me, every number double-checked. No AI-generated images or video. AI assists with production; the idea, design and final check are mine.

#physics #gravity #earth #gravitytrain #science #maths #space #shorts
```

## Hashtags
`#physics #gravity #earth #gravitytrain #science #maths #space #shorts`
Instagram: add `#reels #physicsfacts #sciencefacts`; skip `#shorts`.

## Pinned comment
> 1, 2 or 3? Be honest 👇 Why the long tunnel keeps up is in the full video: *Fall Through the Earth and You Pop Out in 42 Minutes*.

## Link the full video
- YouTube: set the Short's **Related video** to *Fall Through the Earth and You Pop Out in 42 Minutes* (gravity_tunnel). Add the Short to the **Physics you can feel** playlist (the long video's playlist).
- Instagram: put the long video link in the bio or a story. The description says "full video", not "link".

## If v1 is already posted
v2 is a big change (a new payoff, a new ending, a new structure), so post it as a **new Short** and leave v1 up (don't delete:
it keeps its views). Use title 2 or 3 for v2 so the two don't look like duplicates.

## Settings
Category **Education** · Audience **No, not made for kids** · Altered/synthetic content: **No** (an animated diagram with true-scale tunnels and a true clock, not realistic people or events).

## Ready replies (likely comments)
- *"The short one should obviously win."* It has 37× less distance, but its tunnel is almost flat, so gravity barely pulls it along: its top speed is 767 km/h against 28,460 for the centre ball. The two effects cancel exactly in a uniform Earth.
- *"Wouldn't it burn up / hit the walls?"* Yes, in reality. The puzzle assumes a vacuum tunnel with frictionless walls; the walls only steer the ball, they never slow it.
- *"The real Earth isn't uniform."* Right: through the centre it's about 38 minutes, because gravity actually grows on the way down to the core. Shallow tunnels like London–Paris still take about 42. The description says so.
- *"What happens after?"* Nothing stops them at the far end: they arrive at rest and fall back, forever (84 min there and back).
- *"42? Hitchhiker's Guide!"* A happy coincidence: it's π√(R/g) = 42.2 minutes.

## What's checked (`python verify.py`)
- **The physics, independently:** each ball is integrated from rest (RK4, gravity g·r/R inside a uniform Earth): all three arrive at 2,531.7 s = 42:12, and their integrated top speeds equal the description's 767, 28,460 and 17,869 km/h. The long video's g = GM/R² gives the same 42 min (within 2 s).
- **Every number:** London–Paris 344 km (straight chord 343.5 km, 2.3 km deep), 12,742 km, 8,000 km; the cut face really is the London–Paris great circle.
- **True readouts:** race time rises every frame to the finish and never passes the exits; half-way (21:06, ball ② at the core) lands on the beat at 0:08; the dead heat (42:12) on the drop at 0:16, frozen to the cut; every cut on the 120 BPM grid.
- **The photo finish:** the three strips keep the balls in lockstep from 0:13 (spread below 1e-9 of a half-lane).
- **The ending:** the payoff is held 4 s; the full-video line comes 2 s after it; the drop is the loudest moment and the last second rings above the groove (no fade).
- **Safe zones** (measured on the export's pixels every 0.25 s): nothing bigger than a star in the top 220 px, the bottom 420 px or the right 140 px.
- **Kit checks:** our cut sounds land on the 8 beat events; format and −14 LUFS loudness. The loop is a deliberate hard cut (answer → bet), so the seamless-loop check is skipped. Frame 0 is saved at feed size in `build/thumb_200.png`.
