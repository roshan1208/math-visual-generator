# REEL_STATUS: every reel, built or planned (one board: what's posted, what's ready, what's next)

**Where reels live:**
- A reel of a long video: `videos/<video>/reel*/` (stays with its video).
- A standalone reel (no long video): `reels/<name>/` (same layout: reel.json, shots.json, verify.py, UPLOAD.md, `<name>_reel.mp4`).

**Status values:** `posted` · `ready to post` (built, not uploaded) · `building` · `todo`.
- `/reel` sets `building` when it starts and `ready to post` when it finishes.
- After uploading, change the row to `posted` with the date, or tell Claude "posted X".
- Results 72 h after posting go in `videos/REEL_LEDGER.md`.

## Posted
| Reel | Folder | Posted | Views (2026-12-21; * = 2026-12-18, not in the latest screenshot) |
|---|---|---|---|
| planets_gap | videos/planets_gap/reel | 2026-12-13 | 16,640 (plateaued) |
| saturn_float | reels/saturn_float | 2026-12-22 | ~1,400, stopped after the first hours (user report, 8 h after posting): fails the mute test on the frames |
| water_ball | reels/water_ball | 2026-12-22 (3:30 am IST) | ~9,500 in the first 24 h (user report, 2026-12-22): second-best start after planets_gap |
| orange_stack | reels/orange_stack | 2026-12-20 | ~5,000 in the first 6 h (user report); not in the 2026-12-21 YouTube Shorts list, so confirm the platform |
| paper_fold | videos/paper_fold/reel | 2026-12-15 | 4,104 |
| black_hole (proof Short) | videos/black_hole/reel | 2026-12-14 | 2,078 |
| time_dilation | videos/time_dilation/reel | 2026-12-13 | 1,902 |
| gravity_tunnel | videos/gravity_tunnel/reel | 2026-12-16 | 1,721 |
| chaos_pendulum | videos/chaos_pendulum/reel | 2026-12-17 | 2,550 (still growing: +936 in 3 days) |
| infinite_hotel | videos/infinite_hotel/reel | 2026-12-13 | 1,471 |
| slice_einstein (screen_yellow) | | 2026-12-12 | 1,445 |
| solar_motion | videos/that-famous-solar-system-animation-is-wrong/reel | 2026-12-14 | 1,525 |
| bayes_test v2 (reel_positive) | videos/bayes_test/reel_positive | | 1,261* |
| birthday | videos/birthday/reel | | 742* |
| monty_hall v2 (100 doors) | videos/monty_hall/reel_100doors | 2026-12-17 | 640* |
gravity_tunnel and birthday were rebuilt as v2 on 2026-12-14. Check which version is live before re-posting.

## Ready to post (built, not uploaded): post these first, as free views
Before posting, make sure the title and the on-screen bet are a question (REEL_CARD "Reel v3").
Post in this order (re-ranked 2026-12-22 after saturn_float flopped; mute test judged on each reel's contact sheet where marked "seen").
| # | Reel | Folder | Famous claim? | Mute test |
|---|---|---|---|---|
| 1 | coin_rotation | videos/coin_rotation/reel | yes (the famous test question) | pass, seen: two big coins, one counter 0 → 1 → 2 |
| 2 | pizza_size (v2) | videos/pizza_size/reel (post after the long video is up: the open loop "When? → full video" needs it as the Related video) | yes ("two small or one big") | pass, seen: one big 18-inch fills up as the 12s pour into it, counter 0 → 44 → 89%, gold leftover ring |
| 3 | antipodes | videos/antipodes/reel | yes ("dig to China") | v2 2026-12-22: post `antipodes_reel_15s.mp4` (ends on "ARGENTINA CAN!", map ending cut; headers + labels pass the text test) |
| 4 | moving_sofa | videos/moving_sofa/reel (re-check Baek's proof status before upload) | no | partial, seen: the bite is clear, but the hallway is small, dark and keeps rotating |
| 5 | iss_falling | reels/iss_falling | yes ("no gravity in space") | partial, seen: big apple at first, then thin throw arcs on a huge Earth |
| 6 | square_drill (v2) | videos/square_drill/reel | no | not seen yet: check the sheet before posting |
| 7 | magenta | videos/magenta/reel | no | not seen yet (likely partial) |
| 8 | tv_4k | videos/tv_4k/reel | no | not seen yet (likely partial) |
| 9 | einstein_tile (v2) | videos/einstein_tile/reel | no | fail (abstract) |
| 10 | sunlight_age | videos/sunlight_age/reel | no | fail (abstract) |
| 11 | card_shuffle | videos/card_shuffle/reel | yes, but the answer is a number | fail |
| 12 | point_nine v2 | videos/point_nine/reel (post after the long video is up: it is the Related video) | yes ("0.999… = 1", the famous comment war) | pass, seen at feed size: one gold gap shrinks with a real object per level, the atom bounces off, one solid bar stamped 1; risk: a sceptic may still feel "so?" |
| - | bayes_test v1 / monty_hall v1 | videos/bayes_test/reel, videos/monty_hall/reel | superseded by v2: skip | |
The "fail" reels go last: they are built (free views), but expect baseline (~1.5k).
## To build: top 20 in priority (`laptop 2` rows are built on the second laptop, see /LAPTOP2.md; `/reel next` here skips them) (re-ranked 2026-12-21: famous-claim family first, after orange_stack made it 2 for 2; plans in videos/REELS_PLANS.md)
| # | Reel | Type | Status |
|---|---|---|---|
| 0d | benford v2 ("Which digit starts most numbers?") | video reel (#22, re-planned blind 3D 2026-12-26: coin press + 9 sorter tubes, real World Bank money, yen flip; user top priority) → videos/benford/reel | ready to post (2026-12-26; videos/benford/reel/benford_reel.mp4) |
| 0c | minus_twelfth ("New cup order: same level?") | video reel (#61, planned blind 3D: Riemann rearrangement with juice dispensers) → videos/minus_twelfth/reel | ready to post (2026-12-24; videos/minus_twelfth/reel/minus_twelfth_reel.mp4) |
| 0b | point_nine v2 ("Is 0.999… less than 1?") | video reel (#15, re-planned 3D) → videos/point_nine/reel | ready to post (2026-12-23; videos/point_nine/reel/point_nine_reel.mp4) |
| 0 | pizza_size ("Which is more pizza?") | video reel (#56) → videos/pizza_size/reel; famous claim; trending (pizza math Short 19k in 1 day) | ready to post (2026-12-22; videos/pizza_size/reel/pizza_size_reel.mp4) |
| 1 | jump_space ("Can you jump into space?") | video reel (#27) → reels/jump_space; famous claim; subscriber test 1 of 3 | ready to post (2026-12-26; reels/jump_space/jump_space_reel.mp4) |
| 2 | all_gold ("Will all the gold ever mined fill this stadium?") | standalone winner sibling of water_ball (#29) → reels/all_gold; famous claim; subscriber test 2 of 3 | building: Reel v4 rework (2026-12-27); v1 kept as reels/all_gold/all_gold_reel_v1.mp4 and still postable |
| 2a | australia_moon ("Is the Moon wider than Australia?") | standalone winner sibling of planets_gap (#62) → reels/australia_moon | building: Reel v4 rework (2026-12-27); v1 kept as reels/australia_moon/australia_moon_reel_v1.mp4 and still postable |
| 2b | betelgeuse_suns ("Put Betelgeuse where the Sun is?") | standalone winner sibling of orange_stack (#63) → reels/betelgeuse_suns | building: Reel v4 rework (2026-12-27); v1 kept as reels/betelgeuse_suns/betelgeuse_suns_reel_v1.mp4 and still postable |
| 2c | penny_double ("$1 million now, or 1¢ doubled?") | standalone winner sibling of paper_fold (#64) → reels/penny_double | building: Reel v4 rework (2026-12-27); v1 kept as reels/penny_double/penny_double_reel_v1.mp4 and still postable |
| 3 | red_spot ("Does Earth still fit in the Great Red Spot?") | standalone → reels/red_spot (#48, new); Jupiter outlier 832k | laptop 2 (see /LAPTOP2.md) |
| 4 | everest_trench ("Does Everest fit in the deepest ocean?") | standalone → reels/everest_trench (#49, new); 30+ days from tallest_mountain / earth_smooth | laptop 2 (see /LAPTOP2.md) |
| 5 | great_wall ("Can you see the Great Wall from space?") | standalone → reels/great_wall (#50, new) | laptop 2 (see /LAPTOP2.md) |
| 6 | rolling_race ("Ring, disc, ball or hollow ball: which wins?") | standalone → reels/rolling_race (#40); choice chips | laptop 2 (see /LAPTOP2.md) |
| 7 | domino_chain | standalone → reels/domino_chain (#35) | laptop 2 (see /LAPTOP2.md) |
| 8 | sunflower ("Can you stop the dial at the perfect angle?") | video reel (#3); niche outlier 82k | todo |
| 9 | tallest_mountain ("Everest, Mauna Kea or Chimborazo?") | standalone → reels/tallest_mountain (#38); choice chips | laptop 2 (see /LAPTOP2.md) |
| 10 | eclipse_400 ("400× bigger and 400× farther: exactly?") | standalone → reels/eclipse_400 (#52, new); can also post near the 2 Aug 2027 eclipse | laptop 2 (see /LAPTOP2.md) |
| 11 | saturn_rings ("Are Saturn's rings thinner than paper?") | standalone → reels/saturn_rings (#53, new) | laptop 2 (see /LAPTOP2.md) |
| 12 | earth_smooth | standalone → reels/earth_smooth (#39) | laptop 2 (see /LAPTOP2.md) |
| 13 | penny_drop | standalone → reels/penny_drop (#36; add the escalation ladder) | laptop 2 (see /LAPTOP2.md) |
| 14 | earth_marble ("Squeeze Earth into a marble?") | standalone → reels/earth_marble (#44); skip until the black_hole proof is approved | todo |
| 15 | summer_closer ("Is Earth closer to the Sun in summer?") | standalone → reels/summer_closer (#54, new) | laptop 2 (see /LAPTOP2.md) |
| 16 | dead_stars ("Are the stars you see already dead?") | standalone → reels/dead_stars (#55, new) | laptop 2 (see /LAPTOP2.md) |
| 17 | sugar_cube ("All of humanity in a sugar cube?") | standalone → reels/sugar_cube (#51, new); 30+ days from earth_marble | laptop 2 (see /LAPTOP2.md) |
| 18 | wagon_wheel ("Which way is it spinning?") | video reel (#7) | todo |
| 19 | honeycomb ("Which shape uses the least wax?") | standalone → reels/honeycomb (#43); choice chips | laptop 2 (see /LAPTOP2.md) |
| 20 | ice_glass ("Ice melts: does the glass overflow?") | standalone → reels/ice_glass (#41) | laptop 2 (see /LAPTOP2.md) |
| 21 | moon_orbit_sun ("Does the Moon's whole orbit fit inside the Sun?") | standalone → reels/moon_orbit_sun (#65); sibling of planets_gap; ≥ 14 days from betelgeuse_suns | building (2026-12-27) |
| 22 | galton_board ("3,000 random balls: what shape?") | standalone → reels/galton_board (#66) | building (2026-12-27) |
| 23 | plane_treadmill ("Can a plane on a treadmill take off?") | standalone → reels/plane_treadmill (#67) | building (2026-12-27) |
| 24 | paper_tube ("Roll one sheet tall or wide: which holds more?") | standalone → reels/paper_tube (#68) | building (2026-12-27) |
| 25 | bullet_drop ("Fire one, drop one: which lands first?") | standalone → reels/bullet_drop (#69) | building (2026-12-27) |
| 26 | orange_star ("Sun as an orange: where's the next star?") | standalone → reels/orange_star (#70) | todo |
| 27 | peg_hole ("Round peg in a square hole, or square in round?") | standalone → reels/peg_hole (#71) | todo |
| 28 | missing_square ("Same pieces: where's the hole from?") | standalone → reels/missing_square (#72); not within 14 days of pi_four | todo |
| 29 | light_earth ("Light: how many laps of Earth in 1 s?") | standalone → reels/light_earth (#73) | todo |
| 30 | roulette_streak ("10 blacks in a row: bet red?") | standalone → reels/roulette_streak (#74) | todo |
After these: thunder_count (#42), fourier_draw (#8), why_three (#12), afterimage_colour, infinite_jar (#11).
Video reels whose long video isn't built yet (orange_stack, water_ball, saturn_float, all_gold, jump_space) are built
as standalone reels in `reels/<name>/`. If the long video is made later, it links to them.
