# Future ideas: everything we've thought of (collected 2026-12-11)

One place for every video idea discussed so far, for later. Nothing here is started. When you pick one, its
ready-to-paste prompt is in **PROMPTS.md** (or use the "any future idea" prompt there), and its full row (world,
payoff, Act 2, facts to pin, 3D) is in **IDEAS_NEXT15.md** or **SERIES.md**.

**Already built** (don't re-plan): monty_hall, bayes_test, infinite_hotel, paper_fold, benford, card_shuffle,
coin_rotation, fourth_dimension, gravity_tunnel, infinite_jar, planets_gap, point_nine, sunflower, time_dilation,
wagon_wheel, birthday, chaos_pendulum, fourier_draw, why_three, plus the 3 long-form space videos.

---

## Rules every new idea must pass
1. The title is a question anyone gets in 2 seconds, and it sounds impossible or wrong.
2. It has a concrete number or image, and the answer can be shown on screen.
3. Its key frame works as a thumbnail on its own.
4. **General viewer first, experts satisfied:** everyday pictures right to the end, at most one big idea after the
   payoff, expert depth in single exact lines (the rest in the description). This is the lesson from why_three.
5. Original: never borrow another creator's framing or look (3Blue1Brown, Veritasium, Vsauce, viral Shorts).
6. 3D only where depth is the explanation or the wow.
7. Every claim is checked in verify.py; estimates are hedged.

---

## A. The main queue (prompts ready in PROMPTS.md, in this order)

| Order | Folder | Title | The idea in one line | 3D | Effort |
|---|---|---|---|---|---|
| 1 | `square_drill` | A drill that makes square holes | A Reuleaux triangle turning inside a square; constant width; Barbier's theorem (perimeter = π × width) | core | high |
| 1b | `screen_yellow` | Your screen has never shown you yellow | Your eye averages: a guessing game of averaged blocks, then red + green lights blending into yellow | core | high |
| 2 | `cicada_primes` | Why some insects count in prime numbers | 13- and 17-year cycles dodge predators (the leading hypothesis, not proven); the 2024 double emergence | 2D | medium |
| 3 | `lagrange_points` | Five places in space where a spacecraft parks for free | Gravity plus spin makes five flat spots; L4/L5 are hilltops yet stable | core | high |
| 4 | `line_universe` | A 1 cm line has as many points as the whole universe | Same-size infinities (calls back to infinite_hotel); a curve that fills a square | 2D | medium |
| 5 | `antipodes` | Two opposite places on Earth have the same temperature right now | The opposite-points argument; temperature and pressure at once (Borsuk–Ulam) | core | high |
| 6 | `einstein_tile` | The shape mathematicians hunted for 60 years | David Smith's 2022 "hat": one tile that never repeats; the spectre | 2D | medium |
| 7 | `sunlight_age` | The sunlight on your skin is thousands of years old | A photon's random walk out of the Sun (hedge: ~10,000 to ~170,000 years) | hero shot | medium |
| 8 | `braess` | Adding a road made traffic worse | Braess's paradox with car dots; the spring version (Cohen & Horowitz, 1991) | 2D | medium |
| 9 | `turing_spots` | How the leopard gets its spots | Real reaction–diffusion simulations; one number changes spots to stripes | 2D | medium |
| 10 | `falling_slinky` | Drop a slinky, and its bottom floats in mid-air | The release travels down as a wave; simulated slow motion | core | high |
| 11 | `brachistochrone` | The fastest slide isn't a straight line | The cycloid race; Bernoulli's light trick; the tautochrone | 2D | medium |
| 12 | `foucault` | The pendulum that proves the Earth spins | Swing planes drifting at pole, Paris and equator; the sin(latitude) rule | core | high |
| 13 | `coastline` | How long is Britain's coastline? Infinite. | Shorter rulers, longer coast; fractal dimension (hedge ≈ 1.25) | hero shot | medium |
| 14 | `orange_stack` | A grocer's orange pyramid took 400 years to prove | Kepler's 74%; Hales's computer proof; Viazovska's 8 and 24 dimensions as a closing surprise | core | high |

---

## B. Image & movie mini-series (5 videos, one idea each)
Spread these between other topics. Episode 1 (screen_yellow) is in the queue above; each episode keeps its own idea.

| # | Folder | Title | The one idea | 3D |
|---|---|---|---|---|
| 1 | `screen_yellow` | Your screen has never shown you yellow | A pixel is an average (a face reads at ~16×16 blocks); a screen makes every colour from red, green and blue lights too small to separate | core: a light-sliced glass slab; the dive into a phone screen's subpixels |
| 2 | `jpeg_secret` | Your photos throw away 90% of themselves | JPEG rebuilds 8×8 blocks from a few smooth waves; what it discards and why you can't tell | hero shot: a photo peeling apart into its wave layers |
| 3 | `camera_guess` | Your camera sees in black and white | The Bayer filter: each sensor pixel sees one colour; two thirds of every photo's colour is a guess | core: light falling through a colour-filter grid onto a sensor |
| 4 | `movie_frames` | A movie never moves | 24 still frames a second; why the brain fills the gaps; why games want 60 | hero shot: a film strip unspooling into a flipbook. Stay clear of wagon_wheel (it covers aliasing) |
| 5 | `ray_tracing` | How a game draws one frame | Light traced backwards from your eye: every pixel is a ray asking "what do I see?" | core: rays fired through a pixel grid into a scene |

Where it started: a viral "guess the animal" Short where a knife slices a block into averaged pixels. Borrow
nothing of its look (no board, knife, animal or caption style).

---

## C. Benched: good ideas, ready to build later

| Folder | Title | Payoff | Act 2 | 3D | Why benched |
|---|---|---|---|---|---|
| `colliding_blocks` | Two blocks collide, and count the digits of π | Mass ratios 1, 100, 10,000, 1,000,000 give 3, 31, 314, 3141 collisions (simulated) | Why π: energy and momentum turn each collision into an equal step around a circle | no | 3Blue1Brown's signature video: only with a clearly different angle |
| `rope_earth` | Add 1 metre of rope around the Earth. How high does it lift? | About 16 cm, for the Earth and a football alike (1 m ÷ 2π) | Pull the extra metre up at one point instead: about 121 m, taller than a 30-storey building | core | Too slight for experts; works well as a Short |
| `dvd_corner` | Will the bouncing logo ever hit the corner? | Unfold the screen into mirrored copies: corners come at a common multiple of the two widths | Whether it ever hits exactly depends on the start; otherwise it only gets closer | no | Variety |
| `galton_board` | Random balls always make the same shape | Each ball is random, yet the pile is a bell (10 rows: the middle 5 of 11 bins catch ~89%) | Why bell curves are everywhere: many small random nudges add up | hero shot | Probability was overused |
| `friendship_paradox` | Your friends have more friends than you | Popular people sit in many friend lists (~77% in our test networks had fewer friends than their friends' average) | Friends of random people spot outbreaks earlier (Christakis & Fowler, 2010; hedge) | no | Probability was overused |
| `block_stack` | Stack blocks past the table edge, as far as you like | Overhang = 1/2 + 1/4 + 1/6 + …: 4 blocks clear a full length, 31 clear 2, 227 clear 3 | It grows forever but painfully slowly; smarter stacks lean much further | hero shot | Variety |

Use logo shapes of our own: no real brands (dvd_corner).

---

## D. Next in line (scored just below the cut)
- **Stacked ball drop:** a tennis ball on a basketball bounces ~9× higher in theory, ~7× with real masses; three
  balls give 49×. First in line; it was held back only because it's close to colliding_blocks.
- Hexagon honeycomb: why bees use hexagons.
- Great-circle flight routes (needs accurate map data).
- 100 prisoners riddle (hard to explain without leaps).
- Prince Rupert's cube (a cube through a smaller cube; our 3D engine now makes this possible).
- Olbers' paradox: why the night sky is dark.
- Bus-waiting paradox (close to friendship_paradox).

## E. Rejected: don't revisit
- Banach–Tarski, 1+2+3+… = −1/12: can't be explained honestly to a 12-year-old.
- Mandelbrot zoom (complex numbers), Gabriel's horn (calculus).
- Prime spirals (too close to sunflower); a rolling wheel's bottom standing still (too close to coin_rotation).
- Falling Moon (the Moon is in three videos); doubling puzzles like rice on a chessboard (paper_fold did doubling).
- Mercator/Greenland (saturated); Collatz (no proof, no payoff); pigeonhole, missing square (not amazing enough).
- Sphere eversion was rejected for needing 3D. With the 3D engine it could be reconsidered, but it's very hard to
  explain.

---

## F. Optional improvements to finished videos (only if you decide to)
- **why_three:** the second half is expert-heavy. A light edit with no new narration: cut the "line" section and
  most of "odd" (about 7 min, with no quality loss). A deeper fix: shrink "time" and "curled" to a line or two each.
- **The moon long-form video:** its thumbnails A and B are nearly the same; make a real alternative for B.
- **Altered/synthetic content:** the 3 space videos' sheets say YES, the math videos say No. Pick one rule
  (recommended: No, since they're animated graphics, not realistic people or events).
- **Playlists:** monty_hall says "Probability Traps", bayes_test and birthday say "Probability Surprises". Use one name.
- **A/B tests:** once they're running, check the winners after 1–2 weeks: infinite_hotel (title "The One Guest an
  Infinite Hotel Can't Fit" + thumbnail C) and paper_fold (thumbnail B), and later time_dilation (C vs D) and
  birthday (A vs B) after they're uploaded.
