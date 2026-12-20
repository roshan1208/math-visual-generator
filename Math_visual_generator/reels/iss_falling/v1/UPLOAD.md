# Upload: iss_falling (standalone reel, 0:22, 1080×1920)

One file: `iss_falling_reel.mp4`. It uses my own synthesized sound: the signature sting and chime, Quindar beeps, a cabin fan, a lift motor whining up the tower, counter clicks, a doppler pass and an A-major landing. It's mastered to −14 LUFS. No trend sound.

The loop is a hard cut: the held answer (NASA's real photo of the floating apple, "Yes. Almost 90%.") cuts back to frame 0's split bet ("Is there gravity on the ISS?").

## Title
1. **Is there gravity on the ISS? 🍎** ← recommended (a question, as Reel v3 requires; the same words as frame 0)
2. How much gravity is there on the space station?
3. Why do astronauts float if there's gravity up there?

## Description (paste as is)
```
Is there gravity on the ISS? Most people guess zero. It's 88%.

Gravity weakens with height, but slowly: it falls with the square of your distance from Earth's centre. The ISS orbits about 420 km up, only 7% farther from the centre than you are, so gravity there is (6,371 / 6,791)² ≈ 88% of what you feel on the ground. If you rode a lift up an (imaginary) 420 km tower, you'd still weigh almost 90% of your normal weight at the top.

So why does the apple float? Because the station is falling. It's also moving sideways at 7.66 km/s (about 27,600 km/h). Every second it falls about 4.3 m toward Earth, and over those 7.7 km Earth's curved surface drops away by the same 4.3 m. It keeps falling and keeps missing: that's an orbit, once around every 93 minutes. The apple, the astronauts and the station all fall together, so nothing presses on anything. That's why they float.

How it was made: the counter is the inverse-square law evaluated at the lift's height (100.0% → 88.0%), the ISS is on its real 420 km orbit, and the ground apple's drop is free fall computed frame by frame. The tower is imaginary and the clock is sped up (as labelled on screen).

Real photo: NASA, ISS038-E-029068, an apple floating at the Cupola window (Expedition 38, January 2014). Earth: NASA MODIS true colour (21 March 2023, Florida and the Bahamas, via NASA Worldview) over NASA's Blue Marble; clouds: Solar System Scope (CC BY 4.0). ISS model: NASA 3D Resources. Apple: Poly Haven (CC0). Lawn: Martin Banov / Pexels. Numbers: NASA Earth Fact Sheet and NASA ISS facts.

Animation made by me, every number double-checked. No AI-generated images or video. AI assists with production; the idea, design and final check are mine.

#ISS #space #gravity #physics #science #astronaut #nasa #shorts
```

## Hashtags
`#ISS #space #gravity #physics #science #astronaut #nasa #shorts`
Instagram: add `#reels #spacefacts #sciencefacts`; skip `#shorts`.

## Pinned comment
> 0%, 50% or 90%: what did you guess? 👇 The full story of falling through the Earth is in the related video (a trip through the planet takes exactly half an orbit skimming its surface: 42 minutes).

Ready replies:
- **"88% isn't 90%!"** Right: it's 88.0% at 420 km and 88.5% at 400 km. "Almost 90%" is how NASA rounds it too.
- **"Then why do they float?"** Because they're in free fall with the station. A scale only reads your weight if something stops you falling. Up there, nothing does, so the scale reads zero even though gravity is 88%.
- **"Why doesn't it crash, then?"** It's moving sideways at 7.66 km/s. In one second it falls 4.3 m, and Earth curves away 4.3 m under it over that same 7.7 km. It keeps missing.
- **"So is there 'zero gravity' anywhere?"** Not near Earth. Even at the Moon's distance, Earth's pull is still about 0.03% of what you feel here. "Zero-g" really means free fall.
- **"Could you build a 420 km tower?"** No material we have could hold its own weight that tall. It's a thought experiment (Newton used a cannon on a mountain).

## Cover frame
Use frame 0 (the split: the floating apple over the falling apple, "Is there gravity on the ISS?"). It doesn't give the answer away. Never use anything from 13 s on.

## Related video
This is a standalone reel; there's no long video on this topic. Set the Short's **Related video** to the closest one: *Fall Through the Earth and You Pop Out in 42 Minutes* (gravity_tunnel: the same physics, falling under gravity, and 42 min is exactly half the period of an orbit at the surface). The pinned comment mentions it. On Instagram, link it in the bio or a story.

## What's checked (`python verify.py`)
- Gravity at height h = (R / (R + h))², R = 6,371 km: 88.01% at 420 km (88.3–88.5% at 400–410 km); every one of the counter's 121 steps matches the lift's height; it stops at 88.0% before the payoff; the tower marks read 100 / 97 / 94 / 91 / 88%.
- ISS: v = √(GM/r) = 7,661 m/s (27,581 km/h), one orbit in 92.8 min, 4.32 m fallen in 1 s = 4.32 m of curve drop.
- The ground apple falls freely from 1.48 m, lands on the 0.5 s beat and hops once (restitution 0.15).
- The ISS crosses the tower top on the 13.0 s payoff beat, 15 km behind it.
- Payoff at 13.0 s (59%), held 2.5 s, the loudest moment; no fade-out.
- Kit: cuts on the beat grid, onsets, format, −14 LUFS, frame 0 at feed size.

## Stylised (say so if asked)
The tower and its lift are imaginary; the lift's climb and the ISS's motion are time-lapsed (the screen says so). The pull-out turns the camera with the station so its motion always points right and gravity always points down. The ISS model is NASA's simplified mesh with my own materials. Bloom, grass and light are illustrative; the photo of the floating apple is real and unaltered (cropped).
