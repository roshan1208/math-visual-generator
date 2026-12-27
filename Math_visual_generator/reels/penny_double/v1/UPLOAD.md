# Upload: penny_double (standalone reel, 0:20, 1080×1920)

One file: `penny_double_reel.mp4`. It uses my own synthesized sound: stride piano in F (an oom-pah left hand, a right-hand run for every doubling), calendar page flips, coin clinks that turn into showers and rumbles, a cash-register ka-ching and a timber crack on day 28, an F major ragtime chord with a cymbal swell on day 30, and a stride vamp to the end. Mastered to −14 LUFS. No trend sound.

The end cuts from the coin column in orbit back to frame 0 (one coin on the kitchen table beside the briefcase, the question back in the header): an answer → bet loop.

## Title
1. **$1 million now, or 1¢ doubled for 30 days? 💰** ← recommended (a question, frame 0's words)
2. Would you take the penny?
3. 1 cent, doubled every day: when does it beat a million?

## Description (paste as is)
```
$1 million now, or 1 cent that doubles every day for 30 days? Day 1 is 1¢, day 2 is 2¢, day 3 is 4¢...

For weeks the penny looks like a joke:
- Day 20: $5,242.88.
- Day 27: $671,088.64. The million still wins.
- Day 28: $1,342,177.28. The penny pulls ahead.
- Day 30: $5,368,709.12.

That's day 30 alone. Add up all 30 days (the running total) and you get $10,737,418.23.

Every pile is drawn at its true volume, one day at a time (each day's pile alone, not the running total, as it says on screen). By day 27 the coins fill the kitchen to just under the ceiling; on day 28 they burst out of the house. Stacked in one column, day 30's coins would stand 816 km tall: about twice as high as the Space Station flies.

Coin size: a US cent is 19.05 mm across and 1.52 mm thick (US Mint). The coin drawn is a generic copper coin, not a real design.

Stylised: on the kitchen cutaway and the dome the coin pattern is drawn about 2.6× larger than real so you can see it, and the day-30 column is drawn as a glowing line where it is thinner than a pixel. The volumes themselves are at true scale.

Earth: NASA Blue Marble Next Generation. Clouds: Solar System Scope (CC BY 4.0).

Animation made by me, every number double-checked. No AI-generated images or video. AI assists with production; the idea, design and final check are mine.

#money #math #doubling #exponential #penny #puzzle #mathfacts #shorts
```

## Hashtags
`#money #math #doubling #exponential #penny #puzzle #mathfacts #shorts`
Instagram: add `#reels #moneyfacts #mathpuzzle`; skip `#shorts`.

## Pinned comment
> Day 30 alone is $5,368,709.12. Add up all 30 days and you get $10,737,418.23: exactly double, minus one cent. Can you see why? The related video doubles a sheet of paper until it reaches the Moon.

Ready replies:
- **"You forgot to add the earlier days."** On purpose: each day's pile is shown alone (it says so on screen at the start). The running total, all 30 days added, is $10,737,418.23, double day 30 minus a cent.
- **"Why double minus a cent?"** 1 + 2 + 4 + ... + 2²⁹ = 2³⁰ − 1 cents. Every doubling is one more than everything before it.
- **"Day 1 should be 2¢."** I count day 1 as the starting penny (day n = 2ⁿ⁻¹ cents). Start doubling on day 1 instead and every number doubles, so the penny wins a day earlier.
- **"Would the stack really reach space?"** Day 30's 536,870,912 coins at 1.52 mm each make 816 km. The Space Station flies about 420 km up. (It would fall over long before, of course.)
- **"The coins look too big on the dome."** Yes, the pattern there is drawn about 2.6× real size so it reads at phone size. The pile's volume is true.

## Cover frame
`cover.png` = frame 0: a macro of one copper coin on the warm kitchen table, "$1 MILLION NOW, OR 1¢ DOUBLED?" and "DAY 1 $0.01" (the chips and the briefcase come in a moment later). It doesn't give the answer away. Never use anything from 13.5 s on (day 28's burst).

## Related video
This is a standalone reel; there's no long video on this topic. Set the Short's **Related video** to the closest one: *Fold Paper 42 Times and It Reaches the Moon* (paper_fold: the same doubling). The pinned comment mentions it. On Instagram, link it in the bio or a story.

## What's checked (`python verify.py`)
- Day n = 2ⁿ⁻¹ cents for all 30 counter keys; day 20 $5,242.88; day 27 $671,088.64 < $1,000,000 < day 28 $1,342,177.28; day 30 $5,368,709.12; running total $10,737,418.23 (never on screen).
- Day 30 stacked: 2²⁹ × 1.52 mm = 816.04 km. Coin 19.05 mm × 1.52 mm (US Mint).
- Days 1–21: every drawn layout holds exactly 2ⁿ⁻¹ coins; days 22–27 fill the kitchen by volume (day 27: 2.786 m of a 2.8 m ceiling); day 28's 74 m³ can't fit the kitchen's 37.2 m³.
- Briefcase: 100 bundles of 100 $100 bills = $1,000,000.
- Watch list: no landmark ladder; a money world; a generic coin; "each day's pile alone, not a running total" once; number lines ≤ 6 words.
- Text test: "$1 MILLION NOW, OR 1¢ DOUBLED?" → "1¢ DOUBLED WINS!".
- Payoff at 15.0 s (75%), held 2.5 s. Kit: cuts, onsets, format, −14 LUFS, safe zones, frame 0 at feed size.

## Stylised (say so if asked)
The coin pattern on the kitchen cutaway and the dome is drawn about 2.6× real size; the day-30 column is a glow line where it is thinner than a pixel. Volumes are at true scale. The table top's 0.05 m³ is left out of the kitchen fill (3.5 mm of level). The kitchen, house, briefcase, bills and coins are procedural, made for this reel.
