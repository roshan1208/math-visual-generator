# Upload: chaos_pendulum_reel (reel, 0:20, 1080×1920)

Two files, same picture:

| File | Sound | Use it for |
|---|---|---|
| `chaos_pendulum_reel.mp4` | our own synthesized track: clock ticks, pad, the drop, the beat, the rewind (−14 LUFS) | **the default upload** (YouTube Shorts, Instagram, TikTok, X, the website) |
| `chaos_pendulum_reel_trendsync.mp4` | only our own quiet cut sounds: ticks, the split snare, bar pulses, the drop hit, the beats, the tape stop (−24 LUFS) | Instagram Reels / YouTube Shorts with a **trend sound attached in-app** |

The picture is cut to a 120 BPM grid (beat 0.5 s, bar 2 s), counted from **0:00**:
- ticks on every beat from 0:00 to 0:04
- the first split on the snare at 0:04.0
- one pulse per bar at 0:06, 0:08 and 0:10
- **the drop (the burst) at 0:12.0**
- beats every 0.5 s through the chaos
- the tape stop and rewind at 0:18.0

The reel loops: 0:20 runs straight back into 0:00.

## Attaching a trend sound in-app (optional)

Pick a trending sound at **120 BPM** (60 and 240 BPM also line up) with a clear drop. Our drop is at 0:12, six bars in.

**Instagram (Reels)**
1. New Reel → pick `chaos_pendulum_reel_trendsync.mp4`. Don't trim it; the full 20 s is the loop.
2. Tap **Audio** (♫) → search for the sound, or open a Reel that uses it → **Use audio** → choose this video.
3. Drag the sound's start so that **its drop lands at our 0:12**: start the sound 12 s before its drop. If it has no clear drop, start it on a downbeat at 0:00.
4. **Mix / Controls:** trend sound 100, "Camera audio" (our cut sounds) about 30–50.
5. **Check sync before posting:** the ticks at 0:00–0:04 should sit on its beat, and the burst at 0:12 on its drop. If they drift, move the start point.
6. Cover: **Edit cover → Add from camera roll → `thumbnail.png`** (frame 0: one white pendulum under "THERE ARE 1,000 PENDULUMS HERE"). Its text sits inside the 3:4 grid crop. If you can't upload a cover, pick the frame at 0:00–0:01. **Never pick 0:12–0:18:** the burst is the payoff.

**YouTube Shorts**
1. In the YouTube app: Create → Short → upload `chaos_pendulum_reel_trendsync.mp4` → **Sound** → pick the sound and set its start the same way (drop at 0:12).
2. **Volume:** "Original sound" about 30%, "Added sound" 100%.
3. Check sync at 0:00–0:04 and 0:12 before you post.
4. If you don't attach a sound, upload `chaos_pendulum_reel.mp4` instead (self-contained).

## Title
1. **There are 1,000 pendulums here. Wait for it… 🌈** ← recommended
2. 1,000 pendulums, a billionth of a degree apart
3. They start a billionth of a degree apart. Then this.

## Description (paste as is)
```
These are 1,000 double pendulums, released from rest. Each one starts a billionth of a degree (0.000000001°) higher than the one before. They overlap so closely that they look like a single white pendulum. That's 1,000 colours adding up to white. For a few seconds nothing tells them apart. Then they split.

The gap doesn't add, it multiplies: it doubles about every half second. That's chaos, and it's why nobody can forecast the weather more than about two weeks ahead.

Why a billionth of a degree ruins every forecast → full video on the channel.

How it's made: a real simulation of frictionless double pendulums (equal arms and masses, released from 120°), 4th-order Runge–Kutta at 4,800 steps per simulated second. It's the same model as the full video. The playback speed changes (about 2.6× at the start, slow motion between the split and the burst, 1.35× for the burst), but every frame shows the true simulated state. The pendulums hang side by side on one axle, so the camera can circle them. The rewind plays the same simulation backwards: the equations work in both directions. Honest caveat: after about 0:13 even the computer can't pin down the exact paths. Halving the time step changes them, as any tiny change does. That's chaos too. The split and the burst don't change.

Sources: E. N. Lorenz, "Deterministic Nonperiodic Flow," Journal of the Atmospheric Sciences 20 (1963); F. Zhang et al., "What Is the Predictability Limit of Midlatitude Weather?", Journal of the Atmospheric Sciences 76 (2019).
Sound: synthesized for this video.

#chaos #doublependulum #physics #butterflyeffect #satisfying #simulation #math #science #shorts
```

## Hashtags
`#chaos #doublependulum #physics #butterflyeffect #satisfying #simulation #math #science #shorts`
Instagram: add `#reels #physicsfun #mesmerizing`; skip `#shorts`.

## Pinned comment
> Which colour ends up on top? 👇

## Link the full video
- YouTube: set the Short's **Related video** to *Two Pendulums, a Billionth of a Degree Apart. Then This.* (chaos_pendulum). That makes the end card's "→ FULL VIDEO" true. Add the Short to the **Impossible Physics** playlist.
- Instagram: put the long video link in the bio or a story. The end card says "full video", not "link".

## Settings
Category **Education** · Audience **No, not made for kids** · Altered/synthetic content: **No** (an animated simulation, not realistic people or events).

## Ready replies (likely comments)
- *"It's just one pendulum."* It's 1,000. Watch from 0:02, when the camera turns: 1,000 thin pendulums on one axle, each in its own colour. From the front they overlap, so the colours add up to white.
- *"How did they come back together?"* That's the same simulation played backwards. The physics works both ways, so un-mixing is exactly what the rewind looks like. In a real run you'd never see it, because nobody can set 1,000 starts back to a billionth of a degree.
- *"It's sped up."* Yes: about 2.6× at the start, slow motion between the split and the burst, 1.35× for the burst. The speed changes how fast you watch, not what happens.
- *"Real pendulums have friction."* True. Friction slowly drains energy, but while they swing hard the gap keeps doubling, and they still split.

## What's checked (`python verify.py`)
- **Same model:** the same equations, g, arm length and 120° release as the long video.
- **Starting gap:** 1,000 lower arms exactly 1e-9° apart, released from rest.
- **Accuracy:** energy is conserved to about 1e-12. RK4 converges: at half the step, 28 of the pendulums agree to 0.5 px past the fork. The hairline and fork times don't move at all; the late chaotic paths do.
- **Reversible:** flipping every velocity runs the same motion backwards.
- **The on-screen numbers:** the gap reads 0.000000001° at 0:00. The hairline (1.4 px) lands on the 0:04 snare. The fork lands on the 0:12 drop: the upper arms are 6° apart there and 75° apart 0.3 s later.
- **Retiming only:** simulated time rises to the tape stop and falls back to 0 at the seam.
- **The seam:** it's the release from rest, so the tip moves under 2 px across it.
- **Kit checks:** our cut sounds land on the 25 beat events (within 4 ms). The loop passes on position and motion. Colour round-trips within 2/255 as BT.709. Both exports pass format and loudness.
