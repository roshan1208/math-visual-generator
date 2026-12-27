# SIBLINGS_HANDOFF (2026-12-27): 4 winner-sibling reels, batch 3 DONE (all 4 ready to post)

**Batch 3 done (2026-12-27):** HD (2x, lanczos) + mux at -14 LUFS, hook check, full verify ALL PASS (australia 57, betelgeuse 56, penny 46, all_gold 48), preflight WARN only (hook WARNs: no shots.json bet layer, answer -> bet seams; betelgeuse: its deliberate dark frame 0), cover.png, UPLOAD.md, REEL_STATUS ready to post, REEL_LEDGER rows. Fixes on the HD export: australia verify judges the loop seam below the header (the header cuts answer -> bet by design); penny safe_scenery adds y 220-300 and 1200-1300 (window frame / table edge, 72-73/255 at HD). Not committed.

Reels: `reels/australia_moon` (#62), `reels/betelgeuse_suns` (#63), `reels/penny_double` (#64), `reels/all_gold` (#29).
Plans: `videos/REELS_PLANS.md` ("Winner siblings" + #29). Rules: `.claude/skills/reel/SKILL.md`, `videos/cards/REEL_CARD.md`.
Don't commit or push. Don't touch pizza_size or the laptop-2 reels (penny_drop, red_spot, ...).

## Done (all 4)
- Each reel has make_spec.py (writes shots.json, frame.json and cuts.json from one timeline), reel.json, verify.py, sheets.py and credits.json.
- Each hero is `three/src/shots/<name>_reel.tsx` and is registered in `three/src/kit/heroes.tsx` and the HEROES set in `core/spec.py`.
- Each reel's voices sit in its own section at the end of `core/reel/sfx.py`. betelgeuse's are `bg_`-prefixed; no duplicate names.
- Look presets: `core/looks/{outback_orbit,red_giant,retro_kitchen,night_stadium}.json`.
- STOP 1 (peek) and STOP 2 (480p draft with sound, `build/preview_480p.mp4`, `build/DRAFT_SHEET.jpg`) are done.
- Full verify on the draft: australia 46/0, betelgeuse 46/0, penny 37/0, all_gold 38/0.
- Look register rows are filled in REELS_PLANS.md (2026-12-27).
- REEL_STATUS.md: all 4 rows are set to `building`.
- Shared-kit change: `core/preflight.py` accepts an optional reel.json `safe_floor`, and `core/spec.py timeline` copies it. It is off by default.

| Reel | Length | Payoff | Satisfaction | Sound end |
|---|---|---|---|---|
| australia_moon | 20 s | 12.0 s (60%), held 5 s | "ha!" | D major bed still ringing |
| betelgeuse_suns | 20 s | 12.0 s (60%), held 4 s | "whoa" | B major choir rings, a hit |
| penny_double | 20 s | 15.0 s (75%), held 2.5 s | "no way" | stride vamp to the end |
| all_gold | 21 s | 12.5 s (60%), held 3 s | "whoa" | held chord |

## Next step (batch 3, after the user's OK at STOP 2)
For each reel, one HD render at a time, run in the background, without polling:
1. Run `python core/reel/render.py reels/<name> hd`. reel.json has scale 2, so it renders at 2160x3840.
2. Run `hd_finish.py` to downsample with lanczos to 1080x1920. Copy it from `reels/jump_space/hd_finish.py` if the reel lacks one.
3. Run `core/reel/mux.py` hd to make `<name>_reel.mp4` at −14 LUFS.
4. Run `core/reel_hook_check.py reels/<name>` (writes `hook_feed.png`), then `verify.py` (full) to ALL PASS, then `core/preflight.py`.
5. Make `cover.png`, a frame that doesn't give the answer away.
6. Write UPLOAD.md in slice_einstein's format:
   - titles as questions, a description with sources, hashtags and a pinned comment;
   - Related video = the closest published video, and say which;
   - end with the reel "HOW THIS VIDEO WAS MADE" line from `videos/AUTHENTICITY.md`;
   - verify.py already checks the numbers UPLOAD quotes.
7. Set the row in `reels/REEL_STATUS.md` to `ready to post` with the folder path.
8. Add the ledger lines below to `videos/REEL_LEDGER.md`.

Under load, Chrome launches timed out during penny's drafts, so render HD strictly one at a time and retry on timeout.

## Open issues per reel
- **australia_moon**
  - Header spacing is −2 (+2 wraps at the kit's 82 px).
  - India's outline is Natural Earth's India point-of-view version.
  - UPLOAD.md must state the stylised lighting (the sun follows the camera; the high Moon's shadow edge is softened).
  - Widths, all WGS84 geodesics: Australia 3,994.5 km, India 2,962.8 km (+1% vs the official 2,933), UK 695.3 km, Moon 3,474.8 km.
- **betelgeuse_suns**
  - UPLOAD.md must give the full range: 640–900 R☉ = 262–729 million suns by volume (the screen shows 764 R☉ = 446 million).
  - As solid balls, about 330 million would fit.
  - Orion's stars use catalogue values; the faint field is illustrative.
  - The plan's header was reworded: "PUT BETELGEUSE WHERE THE SUN IS?", with a middle step "DOES IT SWALLOW EARTH?".
- **penny_double**
  - Preflight ended FAIL only on the generic safe-zone scan (scenery: walls, hedges, Earth). Set reel.json `safe_floor`/`safe_scenery` to the same windows verify.py declares, so preflight passes.
  - UPLOAD.md must state the stylisation: the coin pattern on the kitchen cutaway and dome is about 2.6× size, and the column is drawn as a glow line where it is thinner than a pixel.
  - Volumes are drawn at true scale. Day 30 alone is $5,368,709.12; the running total is $10,737,418.23.
  - From 13.9 to 15.0 s the header still reads "DAY 28: 1¢ PULLS AHEAD" while the counter already shows day 30. Optionally swap the answer exactly at 15.0.
- **all_gold**
  - WGC total: 224,200 t (end-Q3 2026, goldhub "How much gold has been mined", dated 3 Nov 2026). The cube is 22.6 m.
  - Era values are estimates, and before 1848 has a weak source. Say so in the description; the screen says "ERAS ESTIMATED".
  - UPLOAD's pinned comment starts "A famous claim, tested every day. Which one should I test next?" (subscriber test 2 of 3).
  - Cosmetic: frame 0's pitch is still bright green where the four beams overlap, and the top-down cube top at 16 s is pale tan.

## REEL_LEDGER hypotheses (paste in batch 3)
- **australia_moon:** a true-scale comparison on a real globe (a ladder of 3 tests, payoff at 60%), does it hit ≥ 70% stayed like planets_gap? Also tests a serif header in the reel's world (Palatino, ochre), a seamless picture loop with the header cutting from answer to bet, and a live measuring counter.
- **betelgeuse_suns:** a dark real-sky frame 0 (against the bright-frame-0 idea), a two-step header (bet → "DOES IT SWALLOW EARTH?" → answer), a counter that starts at "?", held breath before the payoff, and header type test (Agency FB, drift).
- **penny_double:** a famous money puzzle as a guess bet, with true-volume piles. Does a light, warm money world (not space or sea) hold ≥ 70%? Also header type test (Gill Sans Ultra Bold Condensed, rise), and a payoff that jumps in scale to orbit.
- **all_gold:** a famous claim with a true-scale build (water_ball's formula); subscriber test 2 of 3; header type test (Copperplate gold, stamp); a bright green frame 0 with a close falling bar; payoff = a pull-back reveal; a second wow after the hold (the gold core); an answer → bet hard cut.
