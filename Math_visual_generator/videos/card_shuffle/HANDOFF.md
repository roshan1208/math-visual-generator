# card_shuffle: handoff for a fresh session

Status: script.json, verify.py (all pass) and the narration are DONE (`build/narration.json`, 112.0 s).
**To do:** write `scene.py` (class `CardShuffle`), render, finish, then check with contact sheets.

```
python core/render.py videos/card_shuffle --quality l --jobs 12   # test render
python core/contact_sheet.py videos/card_shuffle/build/render/silent.mp4 videos/card_shuffle/build/sheet.png 2 8 14 ...
python core/render.py videos/card_shuffle --quality h --jobs 12 && python core/finish.py videos/card_shuffle
```

Copy the patterns from `videos/paper_fold/scene.py`: `from base import *`, `cue(section, word)`, `self.till()`,
`self.timed()`, `self.sfx()`, `redraw()` + `glyphs()` for anything redrawn per frame, `finish_stage()`.

## Series rule (the user asked for this)
Each video must feel different in look, fonts, voice, music, captions, animation and structure. This one is
already set apart in script.json: green felt, Palatino and Bahnschrift, the Andrew voice, lo-fi Sunday Rain,
uppercase Trebuchet captions, the `"structure": "steady"` solver, and a warm low-bloom grade. Do not reuse the
paper_fold or time_dilation visual devices (zoom-out column, readout panel top-left, epic quote card, rewind loop).

## Look (base.py palette slots → meaning here)
- BG/felt: the background image is generated. AMBER = gold `#E9C46A` (accents and the number). ROSE = card red
  `#D9534F`. INK = card cream `#F4EBDD`. DIM = sage `#86A898`. ICE = mint `#8FD3C1`.
- MATH_FONT = Palatino Linotype (titles, italic lines). MONO = Bahnschrift (numbers). Suit glyphs need
  font "Segoe UI Symbol" (♠ ♥ ♦ ♣).
- Cards: RoundedRectangle (w≈0.8, h=1.4w), cream fill, thin `#CBBFAE` stroke. The rank and suit sit in the
  top-left corner, with a big suit in the centre. Use red for ♥♦ and `#1B1B1F` for ♠♣. The back is deep red
  `#7A1F2B` with a gold inner border and lattice.
- Build the 52 cards ONCE as static VGroups and move them with `.animate`. That keeps renders fast and
  chunk-safe. Avoid dt-updaters.
- Use one fixed permutation (np.random.default_rng(52)) for "your shuffle".

## SFX (new in finish.py)
- `flick`: one card snap. Use it per card landing; not every card in fast fills.
- `riffle` (with `dur`): a whole riffle shuffle.
- `thud`: the deck set down on felt.
- `chime`, `tick` and `pop` are still available, but keep `impact` and `whoosh` rare. This video should sound
  tactile, not EDM.

## Timeline (solved; word cues come from narration.json)
Music parts: an intro of soft keys from 0 s; the beat enters at **37.33** on "sixty-eight"; the breakdown at
**66.67** on "Okay"; the beat returns at **80.0** on "Still"; the soft outro at **98.67** on "One"; the end at 112.0.

| Section | ~Time | Visual |
|---|---|---|
| hook | 1.5–12.9 | A squared deck (backs) at centre under the spotlight. "shuffle": a riffle animation (split the halves left and right, interleave back in with LaggedStart), with `riffle` SFX. "holding": the deck spreads face-up into a gentle arc ribbon of 52 overlapping cards, corners visible. "never existed before": a gold Palatino italic line. "casino" / "card game" / "history": three small words appear, each struck through in turn |
| trick | 13.8–16.3 | Ribbon fades. "counting": a 13×4 grid of empty dashed slots (rows y≈1.9, 0.65, −0.6, −1.85; captions own y<−3) |
| count | 17.1–28.4 | Slot 1 glows and cycles rapidly through card faces (redraw by time). Label "52" under it. "fifty-one": slot 2, "×51". Product readout at top centre: "52 × 51 = 2,652" |
| five | 29.2–31.7 | Slots 3–5 fill (×50 ×49 ×48). The readout shows "311,875,200" |
| all | 32.6–38.7 | Cards fly into the remaining 47 slots (LaggedStart, flicks). The readout races in scientific form plus "n digits". **On "sixty-eight" (37.33, beat enters)** the grid dims and the full 68-digit 52! slams in, gold, over 3 lines with comma groups, with a "52! =" label and "68 digits". Use a soft thud plus chime, not an EDM impact |
| name | 40.4–46.0 | A small italic "eighty unvigintillion" under the number; "nobody" makes it shrug and fade. "feel it" clears the table |
| everyone | 47.3–56.0 | An Earth disc whose population dots sparkle (each sparkle = a shuffle). A timeline bar "Big Bang → now" fills over 13.8 billion years, and the counter climbs to "3.5 × 10²⁷ shuffles" |
| fraction | 57.2–65.2 | A long gold-outlined bar, "all 8 × 10⁶⁷ orders". The human share is an invisible sliver at its left edge. A magnifier lens zooms in steps (×10¹², ×10²⁴, ×10³⁶) and the sliver is still invisible: "still nothing" |
| bigger | 66.7–77.1 | **Breakdown: darker and calmer.** A starfield; one star gets orbiting planets; tallies stack up: 10²³ stars × 10⁹ planets × 8×10⁹ people × 4.4×10¹⁷ s ≈ 3.5×10⁵⁹ |
| still | 80.0–83.2 | **The beat returns on "Still".** Back to the bar, with "< 1 in 100,000,000" in big gold |
| repeat | 85.6–96.3 | Two ribbons (rows of 13), compared card by card: the 1st matches (mint ✓), the 2nd doesn't (red ✕). Text: "chance any two shuffles in history ever matched: < 1 in 10 trillion" |
| finale | 98.7–112 | Back to the felt and the deck. "seven riffles": 7 quick riffles with a counter 1…7. "every deal is a first": the ribbon spreads, then a gold tag "a first. every time." "You just made history": a gold Palatino italic line. End on the squared deck (a soft loop to the opening frame) |

Caveats to keep in the on-screen text: the star count is "roughly 10²³" (estimates span 10²²–10²⁴), and
"properly shuffled" means about seven riffles (Bayer–Diaconis).
