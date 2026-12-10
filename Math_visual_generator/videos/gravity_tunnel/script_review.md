# gravity_tunnel: script review

Identity: escalating_challenge / curious_friend, kokoro:am_michael, slate_lime on paper, dip transitions, ring hits.
Opening: the traveller is already falling at frame 0 with the trip clock racing, and it stops on 42:12. Ending: pull out to
the whole cut-away Earth with every tunnel and the satellite orbit, then hold. (Opening and ending were swapped from
the assigned 4/0 because that set shared 6 axes with fourier_draw. IDENTITY OK.)
1021 words, about 47 s of pauses and gaps, so roughly 7:15 to 7:40. verify.py: ALL PASS (32 checks).

Act 1 (0:00 to about 3:15), the rule is born: hook (42 min) → promise (London–Paris, the satellite) → the fall →
"do you stop at the centre?" → overshoot, then stop exactly at the far surface → ball in a bowl → 7.9 km/s →
"why weightless at the centre?" → shell tug of war → halfway = half your weight → spring rule → 42.
Act 2 (about 3:15 to 7:30), escalating challenge, the rule under attack: elephant (survives) → London–Paris (survives:
42, "Again") → why the slope works → every tunnel arrives together → satellite shadow in step (survives, and explains
it) → shrink the planet (survives; the Moon is 54) → "survives everything... right? Not quite" → the real Earth's core:
38 → shallow tunnels still 42, plus an honest caveat → gravity train → loop line.

Central device (new to the channel): **the cut-away Earth as a clock face**. The tunnel is the hand: the traveller's
trip clock fills a ring around the planet as they fall, and in Act 2 several chords and the satellite fill the same ring
together. 3D (three.js): the opening fall, the overshoot to the far side, the angled tunnels with travellers released
together, the satellite and its shadow, the core reveal. 2D (Manim): the shell tug of war, the 1/8 × 4 ball, the
spring, the slope sliver, and the timing graph (position vs time: every tunnel's curve has the same period; the real
Earth's curve arrives early). Corner notes: "NO AIR · NO SPIN · NOT TO SCALE" where they apply.

Music (Away): faint under the hook, silence for the "centre?" wonder beat, full on 7.9 km/s, low under shell/half/spring,
build into Act 2, full on "Again" and the satellite's "step", a breakdown at "Not quite", return on "thirty-eight".

## Narration

**hook**: Dig a hole straight through the Earth. Jump in. [0.4] How long until you pop out on the other side? [0.6] Forty-two minutes. [0.3] Twelve thousand kilometres. No engine, no brakes, no fuel. Just you, and gravity.

**promise**: That number is stranger than it looks. Stick around, because a short tunnel from London to Paris takes the same forty-two minutes. [0.4] And a satellite overhead has been keeping time with you all along.

**setup**: Here's our tunnel. Straight down, through the very centre, and out the far side. No air inside, so nothing slows you. [0.3] And for now, pretend the Earth is the same rock all the way through. We'll come back to that. [0.4] Ready? Step off.

**fall**: The first second feels like any fall. Then faster. Much faster. [0.4] So here's my question. What happens when you reach the centre? [1.2] Do you stop? Do you get stuck, floating in the middle of the planet forever? [0.4] Have a think.

**overshoot**: You don't stop. At the centre nothing pulls you, but you're at full speed, so you sail straight through. [0.3] Now gravity is behind you, tugging back. You slow all the way up, like a skateboard climbing the far side of a ramp. [0.4] And you stop exactly at the surface, on the other side of the world.

**swing**: Grab the edge, quick. Miss it, and you fall all the way back home. Then back again, forever.

**speed** (hit: seven): So how fast are you going at the centre? [0.6] About seven point nine kilometres every second. [0.3] At that speed, London to Paris would take you under a minute. And you never pressed a pedal.

**weightless**: But wait. Something about the middle should bother you. [0.3] I said nothing pulls you at the centre. Why not? [0.8] You're surrounded by six trillion trillion kilograms of rock, and you weigh nothing at all.

**shell**: Picture yourself halfway down. Rock below you, and a thick shell of rock above. [0.3] That shell is a tug of war, pulling you from every side. Rock close by pulls hard, but there isn't much of it. The far side pulls gently, but there's far more of it. [0.4] They balance perfectly. Nobody wins. Newton proved it.

**half**: So only the ball of rock beneath you counts. [0.3] How heavy are you here? [0.8] That ball is half as wide, so it holds an eighth of the rock. But you're twice as close to its centre, so its pull is four times stronger. [0.3] An eighth, times four. [0.3] Half your weight. At the centre, zero.

**spring**: And that's the secret of the forty-two. Your pull grows with your distance from the centre. Twice as far, twice the pull. [0.4] That's a spring. Pull a weight on a spring down a little, or a lot, and let go. The big stretch travels farther, but gets yanked harder, so it moves faster. [0.4] Either way, it bounces back in the same time.

**formula**: You, falling through the planet, are that weight. [0.3] Your time depends on just two things, how big the Earth is, and how hard it pulls at the surface. [0.3] Put them in, and one trip comes out at forty-two minutes.

**attack**: A rule that neat sounds fragile. So let's try to break it. [0.3] Test one. Send an elephant. [0.4] More weight means a bigger pull, but it's also harder to get moving. The two cancel. It's why a hammer and a feather, dropped on the Moon, landed together. The elephant pops out right beside you.

**paris** (hit: Again): Test two. Forget the centre. Dig a straight tunnel from London to Paris instead. About three hundred and forty kilometres, and barely two kilometres deep in the middle. [0.3] Let go at one end. [0.4] How long until Paris? [1.2] A few minutes, surely? [0.6] Forty-two minutes. [0.3] Again.

**slope**: Here's why. Gravity points at the Earth's centre, not along your tunnel, so only a sliver of it pushes you forward. You creep off slowly. [0.4] But that sliver grows the farther you are from the middle, in step with the distance. The spring rule again. A gentler spring, a shorter trip, the same time.

**everywhere**: Top speed under the Channel? About seven hundred and seventy kilometres an hour, close to an airliner. [0.4] So pick any two places. New York to Tokyo. Cairo to Cape Town. [0.3] Drop a traveller into each at the same moment, and they all arrive together.

**satellite** (hit: step): Now look up. [0.3] Picture a satellite skimming the ground, just above the rooftops, with no air to slow it. It circles the Earth in about eighty-four minutes. [0.6] Half a lap? Forty-two. [0.4] Shine a light from the side and watch its shadow on your tunnel. It moves in perfect step with you, all the way through.

**circle**: Seen edge-on, anything going round a circle looks like a weight on a spring. Fast through the middle, slow at the ends. [0.3] You and the satellite are one motion, seen two ways.

**shrink**: Test three, the hardest. Shrink the planet. [0.3] A ball of Earth rock the size of a city. Its pull is tiny, but so is the trip. [0.4] They cancel. Forty-two minutes. [0.3] The time ignores size. It only cares how heavy the rock is. Through the lighter rock of the Moon, about fifty-four.

**turn**: So the rule survives everything. Right? [1.0] Not quite. Remember our shortcut? The same rock, all the way through. [0.4] The real Earth isn't built like that. At its heart is a core of metal, several times as dense as the ground under your feet.

**real** (hit: thirty-eight): So as you fall, that heavy core keeps getting closer, and the light rock you pass barely mattered. [0.3] Your weight doesn't fade at first. It grows, by nearly ten percent, all the way to the core. [0.4] You pick up speed sooner. [0.6] The real trip through the centre? About thirty-eight minutes.

**shallow**: And London to Paris? Too shallow to feel the core. Still about forty-two. [0.4] To be fair, nobody's digging this. The core is about as hot as the surface of the Sun, air would leave you floating at the centre, and Earth's spin would shove you into the wall. [0.4] Strip that away, and the swing is real.

**finale**: Physicists call it a gravity train. A planet-sized spring that runs on time. [0.4] Any straight line, any two cities, the same ride. [0.4] So dig a hole straight through the Earth, and jump in. [0.6] Forty-two minutes.

## Gate

| # | Criterion | Score | Evidence |
|---|---|---|---|
| 1 | Hook | 5 | An impossible claim in 5 s ("dig a hole... jump in"), the answer "forty-two minutes" at about 0:07, the traveller falling from frame 0, the world running by about 0:35, nothing repeated before 0:45 |
| 2 | Problem | 5 | "What happens when you reach the centre?" [1.2], then two wrong guesses voiced ("stop? stuck forever?") and "Have a think" before any answer; a second felt puzzle: weightless while surrounded by 6 trillion trillion kg |
| 3 | Example | 4 | A skateboard ramp, a ball in a bowl, a tug of war, a weight on a spring, an elephant, the hammer and feather on the Moon, London to Paris |
| 4 | Why, not what | 5 | Every rule comes with its why: the shell balances (near = strong but small, far = weak but big); 1/8 × 4; a big stretch gets yanked harder; only a sliver of gravity along a slope |
| 5 | No leaps | 4 | "Pull grows with distance" is built from halfway = half before the spring; "dense" comes in as "heavy rock" first; the satellite projection gets its own short section |
| 6 | Tension | 5 | Three tests the rule survives, rising (elephant → London–Paris → a city-sized planet), then a false victory ("survives everything. Right?"), "Not quite", the core, and an honest caveat used as a coda |
| 7 | Payoff | 5 | The hook's question is answered at once (42), then explained in one line ("one trip comes out at forty-two minutes"); Act 2's payoff (38) answers "does it ever break?" |
| 8 | Ending | 5 | The last lines are the opening lines ("dig a hole straight through the Earth, and jump in... forty-two minutes"), now meaning any tunnel; the pull-out leaves the picture of every tunnel and the orbit |
| 9 | Language | 4 | Short lines, one number per sentence, human scale (London to Paris in under a minute, airliner speed); no banned words. The longest sections are spring and shell (57 and 55 words) |
| 10 | Shape & style | 5 | Escalating challenge stated outright ("let's try to break it", Test one/two/three, "Not quite"); curious friend: "you", "Have a think", "Grab the edge, quick", "you never pressed a pedal", "To be fair" |
| 11 | Gripping | 4 | Open loop at about 0:12 (London–Paris and the satellite) paid off at about 4:00 and 4:50; re-hooks at the centre question, 7.9 km/s, weightless, halfway?, test one, Paris?, satellite, shrink, Not quite, 38; no gap over about 50 s |

Approved by user: 2026-12-10
