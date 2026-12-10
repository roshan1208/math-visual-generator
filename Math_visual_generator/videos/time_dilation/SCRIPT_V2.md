# time_dilation v2: script draft (for user review)

Story-first rebuild, following the rules in ../NEXT_VIDEO.md ("Script and story are the key"). The target is about 3:45
at 2.4 words/s. `[x]` is a pause in seconds. Music cues are in brackets: silent / low / full.

| # | Section | Text | Music |
|---|---|---|---|
| 1 | hook | Your watch and my watch tick at the same rate. That's so obvious, nobody ever checks. [0.5] But something is checking it right now. Right above your head. | faint |
| 2 | problem | Fifteen kilometers up, cosmic rays smash into the air and create tiny particles called muons. A muon lives for about two millionths of a second. Then it's gone. | faint |
| 3 | impossible | Even at the speed of light, that's enough time to fly about six hundred and sixty meters. Not fifteen kilometers. Six hundred and sixty meters. [0.5] Like a runner who can only run one lap, finishing a marathon. | faint |
| 4 | question | And yet, every second, dozens of them pass straight through your body. [0.6] How? | faint |
| 5 | wonder | Think about it. [1.2] They can't live any longer. Nothing can go faster than light. So something in this story has to give. | **silent** |
| 6 | turn (hit "time") | And what gives... is time itself. | **full** |
| 7 | clock | To see how, let's build the simplest clock there is. A flash of light, bouncing between two mirrors. Up, and back. That's one tick. | full |
| 8 | rule | Now the strangest rule in physics. Throw a ball forward from a moving train, and it goes faster: the train's speed adds on. But light doesn't do that. From the train or from the ground, light always moves at exactly the same speed. Every experiment ever done agrees. | full |
| 9 | moving | So put our clock on a fast spaceship, and watch it fly past. While the light climbs to the top mirror, the mirror moves forward. So from where you stand, the light travels on a slant. A longer path. | full |
| 10 | why | Longer path. Same speed. [0.4] So every tick takes longer. The clock isn't broken. Everything on board slows the same way: the engines, the heartbeats, the thoughts. On the ship, nothing feels different at all. | full |
| 11 | derive | How much slower? The tick is a right triangle. The light's slanted path is the long side. The ship's motion is the bottom. The tick at rest is the height. Pythagoras does the rest. | full |
| 12 | speeds | At half light speed, the clock is only fifteen percent slow. At ninety percent, it's over twice as slow. At ninety-nine percent, seven times. And the closer you get to light, the more it runs away. | full |
| 13 | back (hit "muon") | Now back to our muon. It flies at ninety-nine point eight percent of light speed. [0.4] So its clock runs about sixteen times slow. | **low** |
| 14 | reveal (hit "thirty-five") | Its two millionths of a second become thirty-five. [0.4] Enough to cross over ten kilometers. Enough to reach the ground. | **full** |
| 15 | twist | But wait. From the muon's point of view, its own clock is perfectly normal. So how does it explain making it? [1.0] For the muon, the distance shrinks. Fifteen kilometers of air, squashed to under one. | low |
| 16 | agree | Two different stories. One clock runs slow, or the road gets shorter. And both give exactly the same answer. The muon reaches the ground. | full |
| 17 | proof | And this isn't just about particles. GPS satellites move fast enough that their clocks fall behind by about seven microseconds every day. Left uncorrected, that alone would add up to errors of about two kilometers a day. Your phone's map works because engineers correct for it. | full |
| 18 | finale | So your watch and mine don't tick at the same rate. They never have. The faster you move through space, the slower you move through time. At our speeds it's tiny, but it's always there. [0.5] And the muons passing through you right now… are the proof. | full → end |

## What changed from v1, and why
- **The hook starts from something familiar** ("your watch and mine"), then the impossible problem with a
  concrete picture: a runner who can only run one lap, finishing a marathon. Then the question, and a silent
  "think about it" beat.
- **Each "why" is explained**: the train-and-ball contrast for the light-speed rule, why the path slants, and
  why nobody on board notices.
- **Raising the stakes, then a twist**: the muon's own point of view (length contraction). Two explanations give
  one answer, which is the satisfying "click".
- **The ending echoes the opening** (watch → muons passing through you), instead of a "gravity, another story"
  tease.

## New facts to add to verify.py before narrating
- **Dozens of muons per second pass through a body.** Sea-level flux is about 1 per cm² per minute (about 170 per
  m² per second). A body's top-down area is about 0.1–0.2 m², which gives roughly 17–35 per second.
- **"Squashed to under one".** 15 km / γ(0.998) ≈ 0.95 km.
- **"Fifteen percent slow" at 0.5c.** γ = 1.155.
- **"About two kilometers a day".** c × 7.2 µs ≈ 2.2 km.
- **"Over ten kilometers"** is already verified (10.4 km).
