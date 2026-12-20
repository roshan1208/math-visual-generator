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
| orange_stack | reels/orange_stack | 2026-12-20 | ~5,000 in the first 6 h (the fastest start so far) |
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
| water_ball | reels/water_ball (famous-claim formula, like orange_stack: post first) |
| saturn_float | reels/saturn_float (same family: post second) |
| antipodes | videos/antipodes/reel |
| tv_4k | videos/tv_4k/reel |
| square_drill (v2) | videos/square_drill/reel |
| card_shuffle | videos/card_shuffle/reel |
| einstein_tile (v2) | videos/einstein_tile/reel |
| magenta | videos/magenta/reel |
| sunlight_age | videos/sunlight_age/reel |
| coin_rotation | videos/coin_rotation/reel |
| bayes_test v1 / monty_hall v1 | videos/bayes_test/reel, videos/monty_hall/reel (superseded by v2: probably skip) |

## To build: top 20 in priority (re-ranked 2026-12-20 against the Studio Research tab; plans in videos/REELS_PLANS.md)
| # | Reel | Type | Status |
|---|---|---|---|
| 1 | iss_falling | standalone → reels/iss_falling (#37); a similar Short got 3.8M views, so use our own angle | building |
| 2 | moving_sofa ("Can this sofa turn the corner?") | standalone → reels/moving_sofa (new; write its REELS_PLANS entry + fact check first; 11M + 2.7M outliers) | todo |
| 3 | rolling_race ("Ring, disc, ball or hollow ball: which wins?") | standalone → reels/rolling_race (#40); choice chips | todo |
| 4 | domino_chain | standalone → reels/domino_chain (#35) | todo |
| 5 | tallest_mountain ("Everest, Mauna Kea or Chimborazo?") | standalone → reels/tallest_mountain (#38); choice chips | todo |
| 6 | sunflower ("Can you stop the dial at the perfect angle?") | video reel (#3); niche outlier 82k | todo |
| 7 | earth_marble ("Squeeze Earth into a marble?") | standalone → reels/earth_marble (#44); skip until the black_hole proof is approved | todo |
| 8 | earth_smooth | standalone → reels/earth_smooth (#39) | todo |
| 9 | penny_drop | standalone → reels/penny_drop (#36; add the escalation ladder) | todo |
| 10 | jump_space | video reel (#27) → reels/jump_space | todo |
| 11 | all_gold | video reel (#29) → reels/all_gold | todo |
| 12 | antipodes ("Dig down from the US: China?") | video reel (#46) → videos/antipodes/reel | ready to post |
| 13 | wagon_wheel ("Which way is it spinning?") | video reel (#7) | todo |
| 14 | honeycomb ("Which shape uses the least wax?") | standalone → reels/honeycomb (#43); choice chips | todo |
| 15 | ice_glass ("Ice melts: does the glass overflow?") | standalone → reels/ice_glass (#41) | todo |
| 16 | thunder_count ("How far away is the storm?") | standalone → reels/thunder_count (#42) | todo |
| 17 | fourier_draw ("Can one line draw this?") | video reel (#8) | todo |
| 18 | why_three | video reel (#12) | todo |
| 19 | afterimage_colour | reel only (plan from its SERIES/IDEAS row; videos/afterimage_colour/ is not on disk; needs a question bet) | todo |
| 20 | infinite_jar ("How many at midnight?") | video reel (#11); exponential, so keep it 30+ days from any doubling reel | todo |
Video reels whose long video isn't built yet (orange_stack, water_ball, saturn_float, all_gold, jump_space) are built
as standalone reels in `reels/<name>/`. If the long video is made later, it links to them.
