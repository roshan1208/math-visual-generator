# Upload: australia_moon (standalone reel, 0:20, 1080×1920)

One file: `australia_moon_reel.mp4`. It uses my own synthesized sound: a didgeridoo-style drone, clapsticks on every beat, a kalimba motif that climbs one step per country, tape-zip sweeps as each width is measured, a soft thud as the Moon lands, a held breath before Australia, a riser, and a D minor → D major landing that is still ringing at the loop. Mastered to −14 LUFS. No trend sound.

The picture loops seamlessly: the Moon lifts back up the sunbeam to exactly where frame 0 has it, and the header cuts from the answer back to the bet.

## Title
1. **Is the Moon wider than Australia? 🌏** ← recommended (a question, the same words as frame 0)
2. Lower the real Moon onto Earth: which country is wider?
3. The Moon vs the UK, India and Australia, at true scale

## Description (paste as is)
```
Is the Moon wider than Australia? I lowered a true-scale Moon onto a true-scale globe, country by country:
- The UK: 695 km wide. The Moon swamps it.
- India: 2,963 km. The Moon is still wider.
- Australia: 3,995 km, from Steep Point in the west to Cape Byron in the east. The Moon (3,474.8 km across) fits inside, with about 260 km to spare on each side.

Why it surprises people: flat maps stretch some countries and shrink others, so on a globe it's the only fair test. The Moon and Earth here share one scale.

How it was measured: each width is the shortest path over the Earth's surface (a WGS84 geodesic) between the country's west and east extremes. Australia: Steep Point → Cape Byron, 3,994.5 km. India: its outline's extremes (Gujarat → Arunachal Pradesh) give 2,963 km; the Government of India's official figure is 2,933 km, 1% less. The UK: Co. Fermanagh → Lowestoft Ness, 695 km. The Moon: NASA's mean diameter, 3,474.8 km.

The lighting is stylised: the sunlight follows the camera so every country is lit, and the Moon's shadow edge is softened while it hangs high.

Earth: NASA Blue Marble Next Generation (topography and bathymetry, July 2004). Moon: NASA LRO colour map (NASA SVS CGI Moon Kit). Country outlines: Natural Earth (India drawn with its India point-of-view outline).

Animation made by me, every number double-checked. No AI-generated images or video. AI assists with production; the idea, design and final check are mine.

#moon #australia #geography #space #scale #science #maps #shorts
```

## Hashtags
`#moon #australia #geography #space #scale #science #maps #shorts`
Instagram: add `#reels #geographyfacts #spacefacts`; skip `#shorts`.

## Pinned comment
> Which country should I lower the Moon onto next? 🌕 The related video fits every planet between the Earth and the Moon at the same true scale.

Ready replies:
- **"India is 2,933 km wide, not 2,963."** 2,933 km is the Government of India's official figure. I measured between the westernmost and easternmost points of the outline I drew (Natural Earth's), which gives 2,963 km, 1% more. Either way, the Moon (3,474.8 km) is wider.
- **"Is the Moon really that big?"** Yes: same scale as the Earth under it. Its diameter is 3,474.8 km: just under Australia's 3,995 km.
- **"Australia looks smaller on maps."** Flat world maps (Mercator) stretch land near the poles a lot more than land near the equator, so Europe, Canada and Russia look bigger next to Australia than they are. A globe has no stretch, which is why this is drawn on one.
- **"Why is the shadow coming from that side?"** The lighting is stylised so every country is lit: the sunlight follows the camera, and the high Moon's shadow edge is softened.
- **"How much room is left?"** About 260 km on each side along the ground (520 km in all): 3,995 − 3,475 km.

## Cover frame
`cover.png` = frame 0: the Moon hanging above a sunlit Australia, "IS THE MOON WIDER THAN AUSTRALIA?". It doesn't give the answer away. Never use anything from 9.5 s on (the Moon lowering into Australia).

## Related video
This is a standalone reel; there's no long video on this topic. Set the Short's **Related video** to the closest one: *Every Planet Fits Between the Earth and the Moon* (planets_gap: the same true-scale Earth and Moon). The pinned comment mentions it. On Instagram, link it in the bio or a story.

## What's checked (`python verify.py`)
- Widths as WGS84 geodesics (Vincenty, checked on its published test pair): Australia 3,994.5 km → "3,995 km" (cross-check from the outline's own extremes: 3,993.4 km); India 2,962.8 km → "2,963 km" (official 2,933 km, +1.0%); UK 695.3 km → "695 km"; every width within 0.5% of a plain haversine.
- Moon 3,474.8 km: wider than the UK and India, narrower than Australia, also in straight-line widths seen from above.
- Same scale on screen: the Moon is drawn +0.58% vs the ground at the site; on screen Moon/Australia = 0.892 vs true 0.886 (+0.7%); room to spare 224 km each side in the picture (260 km along the ground).
- Every counter key, every sweep only climbs; the Moon rests on the ground at the payoff; the last frame = frame 0 (seamless loop).
- Watch list: a 3D globe only, no Mercator; one scale for both; no "km" in the headers; no black space strip (≤ 0.8% near-black over 22 stills).
- Text test: "IS THE MOON WIDER THAN AUSTRALIA?" → "AUSTRALIA IS WIDER!"; story labels 64 px, each ≥ 1 s.
- Payoff at 12.0 s (60%), held 5.0 s. Kit: cuts, onsets, format, −14 LUFS, safe zones, frame 0 at feed size.

## Stylised (say so if asked)
The sunlight follows the camera, so each country is lit from the same angle, and the Moon's shadow edge is softened while it hangs high above the ground. The camera is a very long lens far above the site, so the Moon's height barely changes its size (perspective makes it 2.5% larger at the top of frame 0). India's outline is Natural Earth's India point-of-view version. The measuring line, posts and the gap columns are illustrative.
