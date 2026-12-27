# Upload: benford reel "Which digit starts most numbers?" (0:26, 1080×1920; 3D)

One file: `benford_reel.mp4`, my own synthesized sound (−14 LUFS). No trend sound, so nothing to attach in-app.
The long video (*Why Do 30% of Real Numbers Start With a 1?*) is already up: it is the Related video.

## Title
1. **Which digit starts the most numbers? 🤔** ← recommended (a guess bet; everyone thinks "they're all equal")
2. 1 to 9: which first digit wins? (real money numbers)
3. I stamped 2,778 real numbers into coins

## Description (paste as is)
```
Nine digits can start a number, so each should get about 1 in 9 (11%). Do they?

I took 2,778 real money numbers from the World Bank: GDP, exports, imports, spending, reserves and more, for 208 countries and territories, all for 2023. The press stamps only each number's first digit into a coin, and the coin drops into its tube.

1 starts 28.4% of them. 9 starts just 4.0%.

Then the same money in yen (140.49 yen per dollar, the 2023 average). Every number changes, so every coin is tossed and lands in its new tube. 1 still wins: 29.1%. No tube moves by 1.5 points or more.

This is Benford's law: in data that spans many sizes, a first digit d turns up about log10(1 + 1/d) of the time, 30.1% for 1 down to 4.6% for 9. Not every list works: heights of adults or raffle tickets 1 to 999 don't, because they don't spread across many sizes. Fraud examiners use it because made-up numbers usually don't follow it.

Sources: World Bank, World Development Indicators (api.worldbank.org), 15 money indicators in current US$, year 2023, downloaded 26 Dec 2026; yen rate: World Bank PA.NUS.FCRF (Japan, 2023). S. Newcomb (1881); F. Benford (1938). The coin press and the toss (slow motion) are an animation; every coin is one real number.

Animation made by me, every number double-checked. No AI-generated images or video. AI assists with production; the idea, design and final check are mine.

#math #benfordslaw #mathfacts #statistics #shorts
```

## Hashtags
`#math #benfordslaw #mathfacts #statistics #shorts`
Instagram: add `#reels #satisfying #money`; skip `#shorts`.

## Cover
Frame at about 0:00.5 (the press stamps the USA's "2", the nine empty tubes, "WHICH DIGIT STARTS MOST NUMBERS?"). It asks the question and gives nothing away. Never use a frame after about 0:04 (tube 1 is already ahead) or after 0:18 (the answer).

## Pinned comment
> Try it on your own money: open your banking app and look at your last 30 payments. How many start with a 1, and how many with a 9? (It works for amounts that range from small to large; a list of identical subscriptions won't.) The full video shows why 1 wins: it's about how numbers grow.

## Ready replies
- *"Isn't this just because of small countries / big countries?"* It's 2,778 numbers spread from $250 (Burundi's GDP per person) to $27.8 trillion (the USA's GDP), eleven powers of ten. When numbers spread across many sizes like that, 1 wins. The full video shows why with a growing town.
- *"Changing to yen is cheating, it's the same data."* That's the point: the numbers all change (USA $27.8 trillion becomes ¥3,907 trillion, a 2 becomes a 3), but the pattern doesn't care which unit you use. That's how you know it's real and not a quirk of dollars.
- *"My heights / phone numbers / lottery numbers don't do this."* Right, those don't spread across many sizes (or are assigned evenly), so they don't follow it. Benford's law is for numbers that grow or spread over several powers of ten.
- *"So 1 should be exactly 30.1%?"* Close, not exact: 28.4% here in dollars, 29.1% in yen. Real data wobbles around the law; the bigger and more spread out the data, the closer it gets.
- *"How do auditors use it?"* People who invent numbers tend to spread first digits evenly. If a company's expense claims have far too few 1s, that's a reason to look closer. It's a red flag, not proof.

## Link the full video
- YouTube: set the Short's **Related video** to *Why Do 30% of Real Numbers Start With a 1?* (benford). The pinned comment stays text only (links in Shorts comments aren't clickable).
- Instagram: long video link in the bio or a story link. The end line says "full video", not "link".

## What's checked (`python verify.py`)
From the frozen snapshot (`data/wdi_2023_money.json`, fetched 2026-12-26): 2,778 numbers, 208 economies, 15 indicators, 204 GDPs; the yen rate 140.49. Tallies in dollars [790, 481, 369, 283, 246, 199, 158, 141, 111] and yen [808, 471, 330, 279, 224, 204, 177, 165, 120]: 1s 28.4% / 29.1%, 9 rarest (4.0% / 4.3%), both staircases fall 1 → 9, no tube moves 1.5 points or more (tube 3: 1.40). The 5 opening plates equal the 2023 GDPs of the USA, China, Germany, Japan and India; their coins are their first digits (2, 1, 4, 4, 3); the USA yen plate is ¥3,907,270,617,732,470 (starts with 3). All 24 flood plates are real values. Every coin's two faces match the tallies; every tube fills bottom-up in landing order; the tallest stack fits; all 98 counter values equal the share of 1s among the coins in the tubes at that moment (held at 28.4% through the toss, 29.1% once every coin has landed); the fair-share line is coins landed ÷ 9. No "unchanged/exactly" on screen; the answer reuses the question's words. Plus: the payoff is the loudest moment and is held 4 s; the kit checks (cuts on the beat, onsets, format, −14 LUFS, seamless loop, safe zones).
