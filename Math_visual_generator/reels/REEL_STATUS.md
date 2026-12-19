# REEL_STATUS: every reel, built or planned (one board: what's posted, what's ready, what's next)

**Where reels live:**
- A reel of a long video: `videos/<video>/reel*/` (stays with its video).
- A standalone reel (no long video): `reels/<name>/` (same layout: reel.json, shots.json, verify.py, UPLOAD.md, `<name>_reel.mp4`).

**Status values:** `posted` · `ready to post` (built, not uploaded) · `building` · `todo`.
- `/reel` sets `building` when it starts and `ready to post` when it finishes.
- After uploading, change the row to `posted` with the date, or tell Claude "posted X".
- Results 72 h after posting go in `videos/REEL_LEDGER.md`.

## Posted
| Reel | Folder | Posted | Views (2026-12-18) |
|---|---|---|---|
| planets_gap | videos/planets_gap/reel | 2026-12-13 | 16,479 |
| paper_fold | videos/paper_fold/reel | 2026-12-15 | 3,852 |
| black_hole (proof Short) | videos/black_hole/reel | 2026-12-14 | 2,066 |
| time_dilation | videos/time_dilation/reel | 2026-12-13 | 1,886 |
| gravity_tunnel | videos/gravity_tunnel/reel | | 1,688 |
| chaos_pendulum | videos/chaos_pendulum/reel | | 1,614 |
| infinite_hotel | videos/infinite_hotel/reel | 2026-12-13 | 1,457 |
| slice_einstein (screen_yellow) | | 2026-12-12 | 1,438 |
| solar_motion | videos/that-famous-solar-system-animation-is-wrong/reel | | 1,321 |
| bayes_test v2 (reel_positive) | videos/bayes_test/reel_positive | | 1,261 |
| birthday | videos/birthday/reel | | 742 |
| monty_hall v2 (100 doors) | videos/monty_hall/reel_100doors | 2026-12-17 | 640 |
gravity_tunnel and birthday were rebuilt as v2 on 2026-12-14. Check which version is live before re-posting.

## Ready to post (built, not uploaded): post these first, as free views
Before posting, make sure the title and the on-screen bet are a question (REEL_CARD "Reel v3").
| Reel | Folder |
|---|---|
| tv_4k | videos/tv_4k/reel |
| square_drill (v2) | videos/square_drill/reel |
| card_shuffle | videos/card_shuffle/reel |
| einstein_tile (v2) | videos/einstein_tile/reel |
| magenta | videos/magenta/reel |
| sunlight_age | videos/sunlight_age/reel |
| water_ball | reels/water_ball |
| bayes_test v1 / monty_hall v1 | videos/bayes_test/reel, videos/monty_hall/reel (superseded by v2: probably skip) |

## To build (in order; plans in videos/REELS_PLANS.md)
| # | Reel | Type | Status |
|---|---|---|---|
| 1 | orange_stack | video reel (#30) → reels/orange_stack | ready to post |
| 2 | water_ball | video reel (#28) → reels/water_ball | ready to post |
| 3 | saturn_float | video reel (#26) → reels/saturn_float | ready to post |
| 4 | domino_chain | standalone → reels/domino_chain (#35) | todo |
| 5 | all_gold | video reel (#29) | todo |
| 6 | jump_space | video reel (#27) | todo |
| 7 | earth_marble ("Squeeze Earth into a marble?") | standalone → reels/earth_marble (#44; after the black_hole proof is approved) | todo |
| 8 | tallest_mountain | standalone → reels/tallest_mountain (#38) | todo |
| 9 | earth_smooth | standalone → reels/earth_smooth (#39) | todo |
| 10 | sunflower ("Can you stop the dial at the perfect angle?") | video reel (#3) | todo |
| 11 | iss_falling | standalone → reels/iss_falling (#37) | todo |
| 12 | fourier_draw ("Can one line draw this?") | video reel (#8) | todo |
| 13 | penny_drop | standalone → reels/penny_drop (#36; add the escalation ladder) | todo |
| 14 | rolling_race | standalone → reels/rolling_race (#40) | todo |
| 15 | coin_rotation ("How many turns?") | video reel (#10) → videos/coin_rotation/reel | ready to post |
| 16 | afterimage_colour | reel only (2026-12-17; SERIES.md says its script was kept, but videos/afterimage_colour/ is not on disk: plan from its SERIES/IDEAS row; needs a question bet) | todo |
Video reels whose long video isn't built yet (orange_stack, water_ball, saturn_float, all_gold, jump_space) are built
as standalone reels in `reels/<name>/`. If the long video is made later, it links to them.
