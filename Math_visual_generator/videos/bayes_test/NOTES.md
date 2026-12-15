# bayes_test: notes (history moved out of the big guides)

## Reel plan and build history (from REELS.md, entry #16)

#### 16. bayes_test: "You tested positive" · Manim · S · **viral 7**
- **Mechanic:** find the real one. A town of 1,000 dots scrolls past. 11 light up red ("positive"). Which one is actually sick?
- **Frame 0 (thumbnail):** a grid of white dots on navy with 11 bright red dots scattered through it.
- **First 3 s (review fix):** the reds must *pop* on beats from 0.3 s (a scan beam sweeps the town and the reds flash on as it passes), not sit still.
- **On-screen line:** "Which one is sick?"
- **Clarity (what the viewer reads):** the setup must be on screen by 3 s, or the red dots mean nothing: "1 in 1,000 people is sick. The test is 99% accurate." then "11 test positive." A small key: red = tested positive. Reveal caption: "Only 1 of 11 is sick."
- **Comment bait:** "Pick a red dot."
- **Reveal (26–28 s):** 10 reds fade to grey (false alarms). Only 1 stays.
- **Loop (seamless scroll):** the town scrolls up the whole time. The survivor scrolls off the top, and a fresh stretch of town with 11 new
  reds scrolls in (frame 0). The scroll speed and dot pattern repeat over the reel.
- **Beats:** the positives pop on 11 beats; the false alarms fade on 10 quick 16ths; the survivor lands on the drop.
- **Open question:** "A 99% test, and you're probably fine?"
- **Honest:** 1 in 1,000 sick, 99% sensitive and 99% specific: 1 true positive + ~10 false, so ≈ 9%. verify.py checks this.
- **Why 7:** personal and surprising, but a little abstract.
- **Built (2026-12-14, v2 from the start, 18 s, python light-buffer engine for real bloom on 1,000 lights):** a night skyline of exactly 1,000 windows (11 amber at frame 0, the scan flares each on 16ths). The 11 fly out into a two-row lineup ("Pick one."); 10 go grey on quarters → 8ths → 16ths; **the drop at 12.0 s (67%)**: the last one turns red, grows to the centre, shockwave, "Only 1 is sick.", then the why held to the end ("10 false alarms / 1% of 999 healthy people") on a D major landing at 16 s. Changed from the plan: no closing question (the answer is held), the reveal moved from 26–28 s to 12 s, and the loop is now an answer → bet hard cut instead of the seamless scroll.

## Script and build lessons (from SCRIPT_GUIDE.md, NEXT_VIDEO.md)

- v1 was sent back for its opening, then for its 0:25-0:45 stretch. Surprising answer landed at 0:31 (too late; target ~0:20); main world fully running at 0:58 (target ~0:40).
- It used a per-section `"rate"` override to keep the opening even.
- It made a full HD final, then the user sent the opening back twice: each round meant a rebuild, re-narration and re-render (about 15 min per HD render). A 480p draft costs a few minutes: show the draft first.
