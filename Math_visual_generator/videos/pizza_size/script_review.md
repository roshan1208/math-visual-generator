# script_review: pizza_size

Approved by user: 2026-12-21

Story shape **guess_first** (bet in 0:11: big or two small? → square count proves it → the why) · narration **coach** ("Pause and pick a side", "Watch the counter", "Quick test", "You can do this at the counter") · voice am_michael, rate −4% · 651 words, about 5:05 estimated (narrate.py will measure) · music Suspense Builder, steady, cuts on over / how / Four / against / Not.

Facts: `python videos/pizza_size/verify.py` → ALL PASS (23 checks; prices are made up and labelled, the crust width is a stated assumption, and the 2001 study is Krider, Raghubir & Krishna, *Marketing Science* 20(4)).
`ai_phrases.py` → PASS (0 hard, 0 warnings). `identity.py check` → IDENTITY OK. Fresh-eyes (haiku) → 14 notes; all fixed except the four marked "kept" below.

## Narration

**hook**: One eighteen-inch pizza has more pizza than two twelve-inch pizzas. [0.4] That sounds wrong. Twelve plus twelve is twenty-four inches of pizza. [0.3] Eighteen is less.

**bet**: So here's your bet. Same toppings, same table. [0.3] One big pizza, or two smaller ones: which is more pizza? [0.4] Pause and pick a side. [0.9] Got it? Let's check.

**count**: Cut every pizza into one-inch squares, edge bits included, and count them. [0.4] Each twelve-inch pizza: about a hundred and thirteen squares. [0.4] Two of them: two hundred and twenty-six.

**big** (hit: over): Now the eighteen-inch. Watch the counter. [0.5] Two hundred and fifty-four. [0.5] Move every small-pizza square onto it. [0.3] The small squares run out first. [0.4] Twenty-eight spots are left over.

**quarter**: Twenty-eight squares is a quarter of a twelve-inch pizza. [0.4] So it isn't close. The big one is two small pizzas, plus a free quarter.

**wonder** (hit: how): But how? [1.3] The small ones have more width. Twenty-four inches against eighteen. [0.4] So where does all that extra pizza come from?

**double** (hit: Four): Start with something easier: a square cracker. [0.3] Make one twice as wide. [0.4] How many small crackers fit inside it? [1.0] Not two. [0.3] Four. [0.4] It's twice as wide, and also twice as tall.

**triple**: Three times as wide? [0.4] Three rows of three. Nine crackers. [0.4] The width grew three times. The floor it covers grew three times three.

**secret**: That's the whole secret. [0.3] Area grows with the width, times the width. [0.4] Your eye watches one direction. The pizza grows in two at once.

**test**: Quick test. How many eight-inch pizzas make one sixteen-inch? [1.0] It's twice as wide, so it holds four times the pizza. [0.4] It takes four eight-inch pizzas, not two.

**boxes**: But pizzas aren't square. [0.4] So put each one in the square box it comes in. [0.3] A round pizza fills the same share of its box, whatever the size. Just over three quarters.

**blocks**: Now cut both boxes into six-inch blocks. Six fits both: twelve is two sixes, eighteen is three. [0.4] The twelve-inch box: two by two, four blocks. [0.5] The eighteen-inch box: three by three, nine blocks.

**reveal** (hit: against): So the two small boxes cover four plus four. [0.4] The big box covers nine. [0.6] Eight against nine. [0.6] Every box holds the same share of pizza, so the big pizza wins. [1.2] No pi, no calculator. Nine beats eight.

**counter**: You can do this at the counter. [0.3] Square each width. Twelve times twelve is a hundred and forty-four. Two of those: two eighty-eight. [0.4] Eighteen times eighteen: three twenty-four. [0.4] Bigger number, more pizza.

**fourteen**: Try a ten and a fourteen. [0.4] Ten squared is a hundred. Fourteen squared is a hundred and ninety-six. [0.4] One fourteen-inch holds almost two ten-inch pizzas.

**crust**: And for the part you actually want, the gap is even bigger. [0.4] Look at the crust. [0.4] Say every pizza has a one-inch rim of crust, whatever its size.

**toppings**: On a twelve-inch pizza, that rim is about thirty percent of the pizza. On the eighteen, about a fifth. [0.5] Count only the part with toppings, and the big pizza has more than a quarter more than the two small ones.

**shrink**: The same rule can work against you. [0.4] Picture a twelve-inch pizza, quietly made one inch smaller. [0.4] The width shrinks by about eight percent. [0.4] The pizza shrinks by about sixteen.

**eye**: And we're bad at seeing it. [0.3] A 2001 study of how people compare pizza sizes found we judge mostly by one direction, the width, [0.3] and don't adjust enough for the other.

**notquite** (hit: Not): So, always order the biggest? [1.0] Not quite. [0.4] Some menus sell two mediums for less than one large.

**menu**: Here's a made-up menu. Two twelve-inch pizzas for sixteen dollars, or one eighteen for twenty. [0.5] Divide each price by the pizza you get. [0.3] Per square inch, the two small ones now cost about ten percent less. [0.4] So don't compare widths. Compare price per square inch.

**ending**: Back to the table. [0.4] Twenty-four inches of width, against eighteen. [0.4] Less width, more pizza, because a pizza grows both ways. [0.8] One eighteen beats two twelves. Nine beats eight. [2.4] Squaring fools your eye. Doubling fools it more: fold paper forty-two times, and it reaches the Moon.

## Scores (all ≥ 4)
| # | Criterion | Score | Evidence |
|---|---|---|---|
| 1 | Hook | 5 | First sentence is the title claim; "12 + 12 = 24 > 18" is the felt contradiction by 0:06, stamped WRONG (opening 5). |
| 2 | Problem | 4 | The 24-vs-18 width gap is restated at "wonder" with a [1.3] wait before the reasons. It's a single reason, though: the problem is simple by nature. |
| 3 | Example | 5 | Real objects throughout: pizzas, crackers, pizza boxes, a menu, a crust rim. Every number is in inches you can picture. |
| 4 | Why-not-what | 5 | The what (254 vs 226) lands at 0:40; the why is built from crackers (2→4, 3→9), then boxes cut into 6-inch blocks: 8 vs 9 with no π. |
| 5 | No leaps | 4 | The box step ("same share whatever the size") is shown by scaling one box onto the other, not argued. A pedant might want π/4; the visual carries it. |
| 6 | Tension | 4 | Twist at "Not quite": a deal can beat going big. The crust layer escalates the gap. |
| 7 | Payoff | 5 | "Eight against nine" at about 2:45 (~54%), with one AMBER block left glowing, the same glow as the 28 squares. A [1.2] hold, and the music goes full. |
| 8 | Ending | 4 | Callback to the opening table with "24 > 18" crossed out; the last line pays the title ("One eighteen beats two twelves. Nine beats eight."). The pointer to Fold Paper follows the 2.4 s hold. |
| 9 | Language | 4 | ai_phrases PASS; sentences ≤ 14 words except the toppings and eye lines (about 18 and 16 words; kept for meaning). Rate −4%, measured w/s comes in chat B. |
| 10 | Shape & style | 5 | guess_first (bet → count → why); coach voice ("Pause and pick", "Watch the counter", "Quick test", "You can do this at the counter"). |
| 11 | Gripping | 4 | A turn every 30–40 s: count, pile-on, wonder, crackers, 16-inch test, boxes, 8 v 9, counter trick, crust, shrink, eye, deal, ending. |
| 12 | Everyone-to-the-end | 4 | After the payoff there is ONE idea, "order by area". Crust, shrink and price are three faces of it. No named scientists; caveats are one line each. |
| 13 | Satisfaction | 5 | Bet at 0:11; leftover squares at 0:47; the payoff is held; the try-it-yourself moment is "square each width". |
| 14 | Easy to follow | 4 | Opens on photoreal 3D pizzas. Colour means one thing each (AMBER big/answer, ICE small, ROSE wrong/loss, LIME money). Fresh-eyes notes fixed. |
| 15 | Opening gate | 4 | See below. Second layer: the 16-vs-two-8s misconception at ~1:55; the ordering layer (crust/price) at ~3:20. |

### opening_check.py (estimate at 2.4 w/s)
```
0:00.0  One eighteen-inch pizza has more pizza than two twelve-inch pizzas.   ← 1 claim first
0:05.8  Twelve plus twelve is twenty-four inches of pizza.                    ← 1b contradiction felt
0:00–0:03 hero: photoreal 3D table, two 12s + one 18, camera moving           ← 2
0:24.0  Cut every pizza into one-inch squares ... count them.                  ← 3 proof underway (< 0:30)
0:39.4  Two hundred and fifty-four.                                            ← 4 promise shown (< 0:40)
~1:55   16-inch vs two 8-inch (misconception)                                  ← 5 second layer (< 2:30)
```

### Fresh-eyes notes kept (with reasons)
- "Eight against nine is a small gap / rough blocks": every box holds the same share of pizza, so 8 vs 9 is exact (9/8 = 254/226), not rough. The visual scales one box onto the other to show it.
- "Long run of numbers at the counter": this is the try-it-yourself moment, with one number per beat and each one animating in.
- "No name for the study": the year stays and the names don't (≤ 2 named scientists rule, and names add nothing here). Source is in verify.py.
- "Abrupt paper jump": this is the end-screen pointer after the 2.4 s hold, bridged with "Squaring fools your eye. Doubling fools it more".
