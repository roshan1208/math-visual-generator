# benford: script review

Identity: scale_ladder / coach, kokoro:am_michael, mono_red on grid, Cambria/Consolas, wipe_up transitions, sparks hits,
locked camera (cuts, not glides; objects do the moving). Opening 4: a counter racing from frame 0, stopping on 30%.
Ending swapped 0 -> 2 (callback): with the seamless loop the set shared 5 axes with time_dilation and fourier_draw. IDENTITY OK.
Narrated: 7:52 (471.7 s). Six re-hook questions were added after approval (narrate.py's 60 s rule), with no other changes. verify.py: ALL PASS (22 checks).

Act 1 (0:00 to about 3:50), the climb: hook (30%, fewer than 1 in 20 for 9) -> promise (catch a liar; a whole country
fails) -> challenge ("what makes 1 special?", wait, units seed) -> Newcomb's grubby first pages -> Benford's 20,000
numbers -> doubling ladder with a live scoreboard ("you call it") -> 301 of 1000 -> the town: 7 years wearing a 1, one
year wearing a 9 -> contrast: adding is fair, multiplying isn't -> the growth ruler -> bend it into the wheel -> payoff.
Act 2 (about 3:50 to 7:30), stakes up: "every pile obeys... right? Not quite" (heights, raffle) -> the hardest idea: change
the units, guess, still 301 -> why: converting is a spin, only an even crowd survives every spin = Benford -> Fibonacci,
same score -> the liars game (which report is fake?) -> fraud examiners -> Greece (hit) -> callback ending.

Central device (new to the channel): **the Digit Wheel**, a dial cut into nine slices sized by Benford (1 = 30.1% of the
circle, 9 = 4.6%). Numbers are small mono-font chips that drop in. Hook: chips pour into nine glass columns (the
scoreboard), and the counter for the 1s races up to 30%. Climb: the doubling ladder stacks chips, and each new digit
lands with a red 1. Town: a token walks a growth ruler at a steady pace and lingers on the long 1-stretch. Wheel: the
ruler bends round into the dial. Units: the whole crowd of 1000 chips spins together and the 1-count doesn't flicker.
Liars: two reports side by side, their bars against the wheel's slice heights. Ending: the columns return beneath the
wheel, now matching the slices. Red (#FF3B30) is the 1 only: the accent everywhere. Corner note on the fake report and the
town: "ILLUSTRATION". 2D only (IDEAS_NEXT15: numbers and bar charts read best flat).

Sources for the non-computed facts: Benford 1938 (20,229 numbers: rivers, addresses, baseball); Rauch et al., German
Economic Review 12(3), 2011 (Greece's 1999-2009 deficit data deviate most); Tim Harford, "Look out for No. 1", 2011.

## Narration

**hook**: A number can start with nine different digits. So each one should lead about one time in nine. Fair's fair. [0.4] Now watch real numbers pour in. [0.8] Thirty percent start with a 1. [0.3] And a 9? Fewer than one in twenty.

**promise**: These are river areas, town populations, house prices, the sizes of the files on your laptop. Nobody arranged them. [0.3] Stay to the end, because you'll use this lopsided pattern to catch someone making numbers up. [0.3] We'll even watch a whole country's accounts fail the test.

**challenge** (hit: special): So here's your challenge. What makes a 1 special? [1.2] A river doesn't know our digits. A town doesn't count in tens. [0.3] Measure in miles instead of kilometres, and every single number changes. [0.4] There's no reason for any digit to win. [0.4] Pause, and take a guess.

**newcomb**: Here's your first clue. In 1881, an astronomer named Simon Newcomb was using a book of logarithm tables, the pocket calculator of his day. [0.3] Its first pages were grubby, worn soft by thumbs. The back pages looked almost new. [0.4] People were looking up numbers that start with 1 far more often than numbers that start with 9. [0.4] Why would page one wear out first?

**benford**: He wrote a short note, and the world forgot it. [0.3] Fifty-seven years later, an engineer named Frank Benford counted for himself. Was it a fluke? [0.4] Over twenty thousand numbers, from rivers to street addresses to baseball stats. [0.4] About thirty percent ones. Again. [0.4] So the pattern is real. Now let's find out why.

**climb**: We'll climb, and keep score. Start at 1, and keep doubling. [0.3] 2, 4, 8. 16, 32, 64. 128, 256, 512. [0.4] Watch what happens each time the number grows a digit longer. 1024. It starts with a 1. Every single time. [0.4] Now you call it. After a thousand doublings, which digit wins? And by how much?

**tally** (hit: hundred): Let's run the rest. [0.6] Out of a thousand, three hundred and one start with a 1. [0.3] Thirty point one percent. The nines? Forty-five. Under five percent. [0.4] Doubling isn't a river. But it gives the same lopsided answer.

**town**: Here's why. Picture a town of a thousand people, growing ten percent every year. [0.3] To get from one thousand to two thousand, it has to double. How long does that take? [0.6] About seven years. [0.4] Later, the town reaches nine thousand. To hit ten thousand, it only needs to grow by a ninth. About one year. [0.4] Seven years wearing a 1. One year wearing a 9.

**adding**: Now compare a town that adds the same hundred people every year. One thousand to two thousand, ten years. Nine thousand to ten thousand, ten years. Every digit gets a fair turn. [0.4] Adding is fair. Multiplying isn't. [0.3] And at ten thousand, the growing town wears a 1 again, for another seven years.

**ruler**: So let's build a ruler for growth. On a normal ruler, every step adds one. On this one, every step multiplies by the same amount. [0.3] Steady growth walks along it at a steady pace. [0.4] So where does the walker linger? [0.6] One to two takes thirty percent of the way to ten. Nine to ten, a sliver. Under five.

**wheel**: And after ten, the ruler repeats. Ten to twenty sits right on top of one to two. So bend it into a wheel. [0.4] Any number at all has a spot on this wheel, and its first digit is the slice it lands in. [0.3] Mathematicians call this a logarithmic scale. The size of each slice is Benford's law.

**payoff** (hit: slice): So why do thirty percent of real numbers start with a 1? [0.6] Because real things grow by multiplying. And when you multiply, the 1 gets the biggest slice.

**turn** (hit: Not): So every pile of numbers in the world obeys it. Right? [1.0] Not quite. [0.4] Measure every adult's height in centimetres. Nearly all of them start with a 1. [0.3] Number raffle tickets from 1 to 999. Every digit gets exactly one ninth. [0.4] Heights live in a narrow band. Raffle tickets stop at a ceiling. Benford's law needs numbers that range across many sizes, from tens to thousands to millions.

**units**: Which leaves the hardest part of your challenge. Change the units, and every number changes. [0.3] So let's do it. Take our thousand doubled numbers, and call them dollars. Convert every one to yen. [0.4] Pause and guess. How many ones now? [1.2] Three hundred and one. Not one more, not one less.

**spin**: Here's why. Converting multiplies every number by the same amount. And on our wheel, multiplying is a turn. [0.4] So converting spins the whole crowd around the wheel together. [0.4] If the crowd were bunched up, the bunch would swing into a new slice, and the count of ones would change. [0.4] So which crowd survives every spin unchanged? [0.8] Only one spread evenly around the wheel. [0.6] And spread evenly around the wheel means Benford's slices. Thirty percent ones, in any units you like.

**nature**: That's the real answer to your challenge. A river can't know whether you measure in miles or kilometres. So its numbers can't favour either, and the only pattern that never cares is this one. [0.4] Try the first thousand Fibonacci numbers, the ones that grow in a sunflower's seeds. Three hundred and one ones. Same score.

**liars**: Now the promise. Catching liars. [0.4] Two expense reports. One comes from real receipts. The other was typed up by someone inventing numbers at a desk. Which one is fake? [1.2] The fake has too few ones. [0.3] When people invent numbers, they tend to spread the first digits out evenly, because that feels random. Real money grows. It doesn't spread out.

**auditors**: Fraud examiners run this check on purpose. An accountant named Mark Nigrini made it popular in the nineteen nineties. [0.3] If a company's first digits stray far from the wheel, someone takes a closer look. [0.4] It never proves fraud on its own. It tells you where to dig.

**greece** (hit: Greece): In 2011, a team of economists ran the test on the budget numbers every European Union country had reported for a decade. [0.4] One country strayed further from the wheel than any other. [0.8] Greece. [0.4] The same country whose deficit figures Europe had already caught being misreported. [0.3] A test about first digits pointed at the same place.

**finale**: So next time someone hands you a pile of numbers, check the first digits. Rivers, stars, prices, towns. Anything that grows by multiplying. [0.4] Benford's law. [0.6] A number can start with nine different digits. [0.6] Watch the ones.

## Gate

| # | Criterion | Score | Evidence |
|---|---|---|---|
| 1 | Hook | 5 | The familiar "each digit gets one in nine" is broken by "thirty percent" at about 0:08, with the counter moving from frame 0; nothing repeats before 0:45. |
| 2 | Problem | 4 | "What makes a 1 special? [1.2]", then three reasons no digit should win (rivers, towns, units), and "pause and guess". |
| 3 | Example | 5 | Grubby library pages, doubling, a growing town, a town adding 100 a year, raffle tickets, dollars to yen, expense reports. |
| 4 | Why, not what | 5 | Seven years versus one year, contrasted with adding, where every digit gets ten years; units as a spin, contrasted with a bunched crowd. |
| 5 | No leaps | 4 | "Logarithmic scale" is named only after the ruler is built; the spin step is the densest and gets the most time and pauses. |
| 6 | Tension | 5 | False victory ("every pile obeys... right? Not quite"), honest limits (heights, raffle), then the stakes rise to a country. |
| 7 | Payoff | 5 | "Because real things grow by multiplying. And when you multiply, the 1 gets the biggest slice." This answers the title's exact question. |
| 8 | Ending | 4 | It returns to the opening line ("nine different digits... Watch the ones"), now with the wheel under the columns. |
| 9 | Language | 4 | Short lines, round numbers ("about seven years", "under five percent"), no banned words; the spin section's long sentences are broken by pauses. |
| 10 | Shape & style | 5 | Scale ladder: a running scoreboard climbs to 301/1000 and is re-run after the units change. Coach: "you call it", "pause and guess", "which one is fake?". |
| 11 | Gripping | 4 | Open loop by 0:25 (catch a liar, a country fails); a re-hook about every 40–60 s (clue, you call it, Not quite, guess the yen, the liars game, Greece); Act 2 raises the stakes from a curiosity to fraud. |

Approved by user: 2026-12-10
