# Upload: minus_twelfth reel "New cup order: same level?" (0:19.5, 1080×1920; 3D)

One file: `minus_twelfth_reel.mp4`, my own synthesized sound (−14 LUFS). No trend sound, so nothing to attach in-app.
The long video (*Does 1 + 2 + 3 + … = −1/12?*) must be up first: it is the Related video.

## Title
1. **Same cups, new order: same level? 🤔** ← recommended (a guess bet on a school rule everyone knows)
2. Does order matter when you add? Watch the juice
3. The same cups, shuffled, end at half the level

## Description (paste as is)
```
You learned that order doesn't matter when you add: 3 + 5 = 5 + 3. So pour the same cups in a different order and the jar should end at the same level. Right?

Every cup is a fraction of the first: 1, 1/2, 1/3, 1/4, and on forever. Odd ones are full and pour juice in; even ones are empty and take juice out at the tap.

Left jar, in turn (in, out, in, out): it settles at 0.693 of a cup (ln 2).
Right jar, the SAME cups as in, out, out: it settles at 0.347, exactly half.

Shuffle the same endless line the right way and it can land on any level you pick. Bernhard Riemann proved it in the 1850s: an endless sum like this one has no fixed total; its answer depends on the order. That's also the catch behind the famous "1 + 2 + 3 + … = −1/12".

Every cup is used exactly once in every jar; the shuffled jars just reach the empty cups sooner. The fast-forward is the true running total, cup by cup, up to a million cups.

Sources: 1 − 1/2 + 1/3 − … = ln 2 (alternating harmonic series); the in, out, out order gives ln 2 / 2; B. Riemann, Habilitationsschrift (1854), the rearrangement theorem.

Animation made by me, every number double-checked. No AI-generated images or video. AI assists with production; the idea, design and final check are mine.

#math #infinity #mathfacts #riemann #shorts
```

## Hashtags
`#math #infinity #mathfacts #riemann #shorts`
Instagram: add `#reels #satisfying #mindblown`; skip `#shorts`.

## Cover
Frame at about 0:00.5 ("NEW CUP ORDER: SAME LEVEL?", SAME / DIFFERENT, both jars full, the right line of cups hopping into its new order). It asks the question and gives nothing away. Never use a frame after 0:08.3 (the half levels and "NO! HALF THE LEVEL").

## Pinned comment
> Did you say SAME or DIFFERENT? Be honest. Every cup is used exactly once in every jar: the shuffled one just reaches the empty cups sooner. (The full video shows how the same trick "proves" 1 + 2 + 3 + … = −1/12.)

## Ready replies
- *"You just used more empty cups."* After a million cups the right jar has used more empties so far, but every cup comes up exactly once and none is ever skipped. With an endless line, "so far" never ends, so the order decides the total.
- *"Order never matters in addition."* For a finite list, true. For an endless list whose in-cups and out-cups each add up to infinity on their own, Riemann proved the order sets the answer.
- *"You can't pour infinitely many cups."* Right, the fast-forward stops at a million and the level is already within a few millionths of a cup of where it settles. The maths covers the rest.
- *"Why 0.693?"* 1 − 1/2 + 1/3 − 1/4 + … = ln 2 = 0.6931…
- *"Isn't this the −1/12 thing?"* Same family: those "proofs" shuffle and shift endless sums, which is exactly what this shows you can't trust. The full video explains where −1/12 really comes from.

## Link the full video
- YouTube: set the Short's **Related video** to *Does 1 + 2 + 3 + … = −1/12?* (minus_twelfth). The pinned comment stays text only (links in Shorts comments aren't clickable).
- Instagram: long video link in the bio or a story link. The end line says "full video", not "link".

## What's checked (`python verify.py`)
In turn → ln 2 = 0.693; in, out, out → ln 2 / 2 = 0.347 (exactly half); the greedy order lands on each target line (0.14, 0.92). Each of the four queues (1,000,000 cups each) uses every cup exactly once, none skipped. After every cup on the beat the drawn level equals the running total; every fast-forward frame shows a level inside that frame's true running totals; final levels equal the totals after a million cups; no jar goes below empty or over the brim. Cup 1 holds one jar-cup (cups shrink as (1/k)^⅓ so they hold 1/k). The counter climbs 1 → 1,000,000+ and never says "infinity"; no −1/12 on screen. Plus: the payoff is the loudest moment and is held 3.5 s, no fade; headers reuse "level"; the kit checks (cuts on the beat, onsets, format, −14 LUFS, safe zones).
