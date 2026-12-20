# Upload: iss_falling (standalone reel, 0:22, 1080×1920)

One file: `iss_falling_reel.mp4`. It uses my own synthesized sound: the signature sting and chime, Quindar beeps, launch whooshes, three crash booms, a riser and doppler for the last throw, and an A-major landing. It's mastered to −14 LUFS. No trend sound.

The picture loops seamlessly: the end returns to frame 0's close-up (the apple floating beside the station over Earth's limb); only the header changes back from the answer to the question.

## Title
1. **Is there gravity on the ISS? 🍎** ← recommended (a question, as Reel v3 requires; the same words as frame 0)
2. If there's gravity on the ISS, why does the apple float?
3. How fast do you have to throw an apple so it never lands?

## Description (paste as is)
```
Is there gravity on the ISS? Yes: about 88% of what you feel on the ground. The ISS is only 420 km up, about 7% farther from Earth's centre than you are, and gravity weakens with the square of that distance.

So why does the apple float? Throw it sideways from that height (no air up there):
- at 3 km/s it hits the ground 985 km away,
- at 6 km/s, 2,940 km away,
- at 7.4 km/s it falls a quarter of the way round, 9,480 km away,
- at 7.66 km/s it never lands. It falls all the way around Earth and comes back to where it started, every 93 minutes.

That's an orbit, and it's exactly what the ISS is doing. Every second it falls about 4.3 m toward Earth, and over the 7.7 km it moves sideways in that second, Earth's surface curves away by the same 4.3 m. The station, the astronauts and the apple all fall together, so nothing presses on anything. They float because they're falling.

How it was made: the paths are computed (two-body gravity, frame by frame) for an apple thrown from an imaginary 420 km tower at Cape Canaveral; each throw is time-lapsed, and the apple and the ISS are drawn far bigger than life (as labelled on screen).

Earth: NASA MODIS true colour (21 March 2023, Florida and the Bahamas, via NASA Worldview) over NASA's Blue Marble; city lights: NASA Black Marble (VIIRS); clouds: Solar System Scope (CC BY 4.0). ISS model: NASA 3D Resources. Apple: Poly Haven (CC0). Numbers: NASA Earth Fact Sheet and NASA ISS facts.

Animation made by me, every number double-checked. No AI-generated images or video. AI assists with production; the idea, design and final check are mine.

#ISS #space #gravity #physics #science #astronaut #nasa #shorts
```

## Hashtags
`#ISS #space #gravity #physics #science #astronaut #nasa #shorts`
Instagram: add `#reels #spacefacts #sciencefacts`; skip `#shorts`.

## Pinned comment
> 0%, 50% or 90%: what did you guess? 👇 A trip straight through the Earth (related video) takes 42 minutes, exactly half of an orbit skimming its surface.

Ready replies:
- **"88% isn't 90%!"** Right: it's 88.0% at 420 km and 88.5% at 400 km. "Almost 90%" is how NASA rounds it too.
- **"Then why do astronauts float?"** They're in free fall with the station. A scale only reads your weight if something stops you falling. Up there nothing does, so the scale reads zero even though gravity is 88%.
- **"Why doesn't the ISS crash, then?"** It's moving sideways at 7.66 km/s. In one second it falls 4.3 m, and Earth curves away 4.3 m under it over that same 7.7 km. It keeps missing.
- **"Wouldn't air slow the apple?"** At 420 km there's almost no air, which is why the paths are pure gravity. (There's a tiny bit of drag up there: the real ISS fires its engines now and then to make up for it.)
- **"Could you build a 420 km tower?"** No material could hold its own weight that tall. It's Newton's thought experiment: he used a cannon on a mountain.

## Cover frame
Use frame 0 (the apple floating over Earth with "Is there gravity on the ISS?"). It doesn't give the answer away. Never use anything from 3.5 s on.

## Related video
This is a standalone reel; there's no long video on this topic. Set the Short's **Related video** to the closest one: *Fall Through the Earth and You Pop Out in 42 Minutes* (gravity_tunnel: the same physics of falling, and 42 min is exactly half the period of an orbit at the surface). The pinned comment mentions it. On Instagram, link it in the bio or a story.

## What's checked (`python verify.py`)
- Gravity at height h = (R / (R + h))², R = 6,371 km: the counter's 13 steps match 0–420 km (100 → 88%); 88.0% at 420 km, 88.5% at 400 km.
- Each throw is a two-body path from 420 km, re-integrated at a 5× smaller step: 3.0 km/s → 985 km, 6.0 → 2,940 km, 7.4 → 9,480 km; 7.5 km/s still lands (121°). At √(GM/r) = 7.66 km/s it stays 420 km up and returns after 92.8 min.
- Each throw uses one constant time-lapse, with its launch and crash on the beat; the circle closes on the 15.5 s payoff beat.
- 4.32 m fallen in 1 s = 4.32 m of curve drop.
- The payoff at 15.5 s (70%) is the loudest moment; no fade-out.
- Kit: cuts on the beat grid, onsets, format, −14 LUFS, frame 0 at feed size.

## Stylised (say so if asked)
The tower is imaginary and the throws are time-lapsed; the apple (55 km) and the ISS (40 km) are drawn enormous so you can see them (the screen says "not to scale"). Throws are drawn in one plane from Cape Canaveral, ignoring Earth's spin. Glows, flashes and the crash rings are illustrative. The close-up's ISS is NASA's model, out of focus behind the apple. The idea of the floating apple comes from NASA's real photos of fruit floating in the Cupola (e.g. ISS038-E-029068).
