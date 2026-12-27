# Upload: jump_space (standalone reel, 0:20, 1080×1920)

One file: `jump_space_reel.mp4`. It uses my own synthesized sound: the signature sting and chime, boot crunches heard through the suit, helmet breaths, a soft sub pulse with a glass arpeggio that climbs one step per world, a held breath at "ESCAPED?", a riser and an A-major landing as the jumper drifts away. Mastered to −14 LUFS. No trend sound.

The end cuts from the jumper drifting away from Bennu back to frame 0 (crouched on the Moon, the question back in the header): an answer → bet loop.

**Subscriber test (REEL_CARD, 1 of 3):** the "FAMOUS CLAIMS, TESTED" kicker is on screen until the payoff, and the pinned comment starts with the series line below.

## Title
1. **Can you jump into space? 🚀** ← recommended (a question, the same words as frame 0)
2. Where can you jump off a world and never come back?
3. The same jump on the Moon, Ceres, Deimos and Bennu

## Description (paste as is)
```
Can you jump into space? The same standing jump, 3 m/s straight up, on four worlds:
- On Earth it's a 46 cm hop.
- On the Moon: 2.8 m.
- On Ceres (the biggest body in the asteroid belt): 16 m.
- On Deimos, Mars's little moon: 2.4 km. You'd rise for half an hour, and then come back down an hour after you jumped.
- On asteroid Bennu: you never come back. Bennu's escape speed is only 20 cm/s, slower than a slow walk, so a 3 m/s hop is 15 times what it can hold. One hour later you're 10.8 km away; one day later, 259 km.

Smaller world, weaker pull: the height grows as the world shrinks, until it never stops.

How it was made: each jump is computed (gravity that weakens with height, each world's spin, and Mars's pull on Deimos, which changes the answer by 1.4%), then shown sped up, as labelled on screen. Deimos is drawn as a sphere of its 6.2 km mean radius, as in the maths. On tiny worlds you'd have almost no grip to push off (no grip: on Bennu a 100 kg astronaut weighs less than a gram), and a real jump would also drift sideways; the numbers here are the straight-up ideal.

Numbers: NASA planetary fact sheets (Earth, Moon), NASA Dawn (Ceres: GM 62.63 km³/s², radius 469.7 km), Jacobson (2010) for Deimos (mass 1.476 × 10¹⁵ kg, mean radius 6.2 km), and OSIRIS-REx (Bennu: GM 4.892 m³/s², radius ~245 m; Scheeres et al. 2019). Bennu's shape: NASA's OSIRIS-REx shape model (NASA 3D Resources); Deimos map: NASA 3D Resources; Earth: NASA Blue Marble; Mars texture: Solar System Scope (CC BY 4.0).

Animation made by me, every number double-checked. No AI-generated images or video. AI assists with production; the idea, design and final check are mine.

#space #physics #asteroid #Bennu #gravity #science #astronaut #shorts
```

## Hashtags
`#space #physics #asteroid #Bennu #gravity #science #astronaut #shorts`
Instagram: add `#reels #spacefacts #sciencefacts`; skip `#shorts`.

## Pinned comment
> A famous claim, tested every day. Which one should I test next?
> Where did you think the jump would never come back: the Moon, Ceres, Deimos or Bennu? 👇 The related video drops you through a tunnel in the Earth instead.

Ready replies:
- **"You'd escape Deimos, its gravity is tiny!"** Tiny, but 3 m/s is under its 5.6 m/s escape speed: you rise 2.4 km and fall back an hour after you jumped. The "ESCAPED?" moment is the trap.
- **"Why 3 m/s?"** That's a normal standing jump: 46 cm on Earth. Every world gets exactly the same push.
- **"Could you even jump on Bennu?"** A 100 kg astronaut weighs less than a gram there, so pushing off without floating away first is the hard part (no grip). Astronauts would need handholds. The numbers are the ideal straight-up jump.
- **"You'd still be orbiting the Sun."** Yes: "gone" means gone from Bennu. You'd circle the Sun on almost Bennu's own orbit.
- **"Deimos isn't round."** True (about 15 × 12 × 10 km). It's drawn as a sphere of its 6.2 km mean radius, the same one used in the maths, so the picture and the numbers agree.
- **"Mars pulls on you too."** Included: Mars's tide and Deimos's spin change the height by 1.4% (2.45 → 2.42 km).

## Cover frame
Use frame 0 (the suited jumper crouched on the Moon, Earth in the sky, "Can you jump into space?"). It doesn't give the answer away. Never use anything from 10.5 s on.

## Related video
This is a standalone reel; there's no long video on this topic. Set the Short's **Related video** to the closest one: *Fall Through the Earth and You Pop Out in 42 Minutes* (gravity_tunnel: the same idea of jumping into gravity and coming back). The pinned comment mentions it. On Instagram, link it in the bio or a story.

## What's checked (`python verify.py`)
- One take-off speed everywhere: 3.0 m/s straight up (46 cm on Earth).
- Closed form h = R / (2GM/(Rv²) − 1) vs the integrations (spin, and Mars's tide on Deimos): Moon 2.77 m → "2.8 m"; Ceres 15.9–16.4 m → "16 m"; Deimos 2,449 m alone, 2,415 m with Mars → "2.4 km", down again after 60.0 min; re-integrated at a 4× smaller step.
- Bennu: escape speed √(2GM/R) = 20.0 cm/s; it never lands; 10.8 km after 1 h (on the payoff beat), 259 km after 1 day (the last counter value).
- The time-lapse labels (×2, ×11, ×1100) are the solved cruise rates; each world's clock reaches its real flight time exactly on its landing frame.
- Watch list: "SAME JUMP, EVERY WORLD"; SIMULATION + speed on every shot; the Deimos fake-out lands; bet "CAN YOU JUMP INTO SPACE?" → answer "YOU CAN, FROM BENNU!"; kicker until the payoff.
- The payoff at 14.0 s (70%) is the loudest moment; no fade-out.
- Kit: cuts on the beat grid, onsets, format, −14 LUFS, safe zones (boulders/regolith at the edges excepted), frame 0 at feed size.

## Stylised (say so if asked)
The jumper is a stylised suit with no agency marks. The jump is the ideal one, straight up, with no grip problem and no sideways drift drawn (on Deimos the spin would carry you ~180 m sideways over the hour). Terrain on the Moon, Ceres and around the jump sites is procedural (crater and boulder counts modelled on real ones); Bennu's overall shape is NASA's real model; Deimos is a sphere of its mean radius with NASA's map. Earth and Mars are shown at their true size in those skies. Dust flies on true vacuum arcs for each world. Flashes, rings and the height bar are illustrative.
