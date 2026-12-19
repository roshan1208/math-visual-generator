# Upload: saturn_float (standalone reel, 0:21, 1080×1920)

One file: `saturn_float_reel.mp4`, with my own synthesized sound (planet plunges, bubble trains, steel-pan notes, a held breath, a bright bloop and a G-major chord), mastered to −14 LUFS. No trend sound.

The loop is a hard cut: the held answer (Saturn floating, "ONLY SATURN FLOATS") cuts back to frame 0's bet ("SINK OR FLOAT?" with Earth hanging over the water).

## Title
1. **Which planet would float in water? 🪐** ← recommended (a question: Reel v3)
2. I dropped every planet into one ocean. Only one floats.
3. Sink or float: all 8 planets in water

## Description (paste as is)
```
Sink or float? I dropped all 8 planets, at their true sizes, into one giant (imaginary) ocean.

Whether something floats depends on its average density compared with water's, 1.00 g/cm³. Earth 5.51, Mercury 5.43, Venus 5.24, Mars 3.93: they plunge. Neptune 1.64, Jupiter 1.33, Uranus 1.27: they sink too, just slower (Uranus barely beats water, so it lags its near-twin Neptune). Saturn is 0.69 g/cm³, lighter than water. It dives under, turns around and comes back up, floating with about 69% of it below the surface.

How the motion was made: each planet is a ball of its real average density, dropped into the same ocean with the same gravity and the same water drag, computed frame by frame (buoyancy, drag and wave damping). That's why Earth sinks fastest and Uranus slowest. The clock is a time-lapse, and the splashes and bubbles are stylised.

Honest caveat: Saturn is a ball of gas and liquid with a dense rocky core. Dropped into real water, its core would sink and its gas would mix in and bubble away. "Saturn would float" means its average density is less than water's. And no ocean that big exists.

Sources: NASA Planetary Fact Sheets (mean densities and radii) and the NASA Saturnian Rings Fact Sheet. Planet maps: Solar System Scope (solarsystemscope.com/textures), CC BY 4.0, based on NASA mission imagery. Earth: NASA Earth Observatory, Blue Marble Next Generation.

Animation made by me, every number double-checked. No AI-generated images or video. AI assists with production; the idea, design and final check are mine.

#saturn #planets #space #science #physics #solarsystem #astronomy #shorts
```

## Hashtags
`#saturn #planets #space #science #physics #solarsystem #astronomy #shorts`
Instagram: add `#reels #spacefacts #sciencefacts`; skip `#shorts`.

## Pinned comment
> Guess the one that floats before 0:14 👇 (no peeking at the title)

Ready replies:
- **"Saturn is a gas giant, it wouldn't float, it would fall apart!"** True. Its core would sink and the gas would mix with the water. "Float" means its average density (0.69 g/cm³) is below water's (1.00), the same reason NASA says "Saturn could float in a bathtub big enough".
- **"Why does Uranus sink slower than Jupiter?"** Uranus (1.27) is only 27% denser than water and smaller; Jupiter (1.33) is a bit denser and much bigger. With the same drag on both, terminal speed goes as √(density excess × size).
- **"69%? It looks like more than half is out."** About 69% of its *volume* is under water; the waterline sits a quarter of its radius above its centre, so most of the height you see above water is the narrow top cap.
- **"Aren't the rings made of ice? Would they float?"** Mostly water ice (0.92 g/cm³), so yes, they'd float too.

## Cover frame
Use frame 0 (the question, Earth hanging over the water). It doesn't give the answer away. Never use anything from 12 s on.

## Related video
This is a standalone reel; there's no long video on this topic yet. Set the Short's **Related video** to the closest one: *Every planet fits between the Earth and the Moon* (planets_gap: the same planets at true scale). Pin a second comment linking it: "All the planets at true scale: [related video]". On Instagram, link it in the bio or a story.

## What's checked (`python verify.py`)
- The eight densities match the NASA fact sheets (labels to 2 decimals); only Saturn is below 1.00.
- Floating Saturn: 0.687 of its volume under water → waterline 0.255 of its polar radius above its centre ("about 69%"); in the last 2 s it rides at that depth.
- One g and one drag coefficient for all: terminal speed = √(8c(ρ−1)g / 3Cd); Earth fastest, Uranus slowest; Uranus stays above Neptune; Saturn goes fully under and breaks back out on the 14.5 s beat.
- True sizes (Earth 6,371 km; Jupiter 71,492 × 66,854 km; Saturn 60,268 × 54,364 km; rings to 136,775 km).
- The payoff at 14.5 s (69%), held 6.5 s; it's the loudest moment; no fade-out.
- Kit: cuts on the beat grid, onsets, format, −14 LUFS, label safe zones, frame 0 at feed size.

## Stylised (say so if asked)
The ocean is imaginary and uniform; gravity and drag are one shared pair of constants chosen for a watchable time-lapse (the ranking doesn't depend on them). Each planet is lowered in and hangs before it's dropped. Splashes, bubbles, caustics and light shafts are illustrative. The planets are tilted and spun for the picture; Saturn's tilt is ignored in the buoyancy.
