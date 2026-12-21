---
name: channel-retention-rules
description: "YouTube data from 2026-12-15 (0:30 drop-off, screen_yellow dislikes, US/TV audience) and the opening gate + upload rules adopted from it"
metadata:
  node_type: memory
  type: project
  originSessionId: 2aef1ed1-a5f4-46bb-8753-17162f62ff39
  modified: 2026-12-20T08:13:01.348Z
---

On 2026-12-15 the user shared a week of YouTube data. Only about 60–65% of viewers were still watching at 0:30, and
retention after that was healthy. screen_yellow's likes were 85.7%, because its title promise (a yellow pixel) first
appears at 2:44. The audience is US/CA/UK, and 46–54% of watch time is on TV. Claim-style thumbnails got 3.8–6.5% CTR.

Adopted, now in cards/SCRIPT_CARD.md ("Opening gate", review item 15) and in BUILD_CARD step 5:
- The first sentence is the claim. The thumbnail's image is on screen at 0:00–0:03. The proof is underway by 0:30.
  The promise is shown by 0:40. A second layer starts by 2:30, and with no second layer it's a Short only.
- Tools: `core/opening_check.py` gives a timed view of the opening (`--all` covers every video).
  `core/captions_srt.py` writes `<name>.en.srt`, the exact script, for upload.
- Schedule uploads 2–3 h before the US peak (about 3:30–5:30 am IST). Let Test & compare run its full course.
  Judge the like ratio only after 50+ votes.

Rejected from the user's pasted rules: posting at 6:30 pm IST (wrong timezone for a US audience); dropping the
thumbnail loser at 48 h; one fixed thumbnail style for every video (it conflicts with [[math-series-variety]]); a
second hook-cut Short.

Review on 2026-12-15: every verify.py passes. Openings that fail the gate: screen_yellow (live), card_shuffle,
Decision (user, 2026-12-15): built videos stay as they are, with no opening rewrites. The gate applies to new videos only. Built videos get only cheap packaging fixes: pinned comment with a timestamp, captions, a title that matches the opening.
time_dilation (live), infinite_hotel (live), sunflower, cicada_primes. Related: [[math-series-storytelling]],
[[math-series-opening-buildup]], [[thumbnail-overhaul]].

**Everyday track (user, 2026-12-15):** the goal is a real audience and earning as a second income. New ideas favour
everyday maths and physics that help people. SERIES.md now opens with a "Build queue" that chat A follows:
1. braess
2. phantom_jam
3. crash_floors
4. afterimage_colour
5. gps_relativity
6. compound_72
7. blind_spot
8. noise_cancel
9. jpeg_missing
10. microwave_spots
11. battery_lie
12. wifi_room
13. turing_spots

**2026-12-19 (an external checklist, judged against our data):**
- Adopted:
  - no greeting/logo/"in this video" (keep the opening sound bed);
  - the contradiction is felt by 0:15;
  - minimum 4:00, otherwise reel only;
  - end screen with one video + subscribe;
  - 48-hour checks in BUILD_CARD;
  - one-time Studio setup in channel/CHANNEL.md (trailer, featured video, playlists).
- Rejected:
  - Shorts cut from the long video (cuts got 86–1,417 views vs the reel's 16.5k);
  - statement claims and claim titles for Shorts;
  - two Shorts per video;
  - a spoken "link below" at the end (and Shorts links aren't clickable);
  - fixed IST posting times;
  - "New proof every day".
- Also on 2026-12-19, videos/cards/ and videos/fourth_dimension/ were found deleted (cause unknown). The cards were
  restored from git (15 Dec) and Reel v3 re-applied. fourth_dimension was left for the user to decide.

**Long-form data, 2026-12-20 (since published):**

| Video | Length | Views | Impressions | CTR | At 0:30 | Avg viewed | Likes | Traffic |
|---|---|---|---|---|---|---|---|---|
| screen_yellow | 5:42 | 1.6k | 13.4k | 3.7% | 64% | 31% | 83% | browse 75% |
| monty v2 | 4:01 | 211 | 1.3k | 2.9% | 73% | 58% | 100% | |
| bayes v2 | 5:07 | 115 | 1.2k | 3.5% | 74% | 60% | 83% | |
| planets long | 1:53 | 345 | | 5.2% | 55% | 50% | | suggested 81% (from the reel) |
| card_shuffle | 3:10 | 17 | 109 | 7.3% | | | | sample tiny |

screen_yellow's curve leaks steadily with no plateau; monty and bayes go flat after 0:30.

Conclusion: the story engine holds viewers (58–60% avg viewed on 4–5 min is strong). The bottleneck is reach (topic and CTR), plus broad-topic videos paying off their promise late. That confirms the 0:40 promise rule. No card change was needed. Goal: a screen_yellow-style topic with a monty/bayes-style structure.

**Superseded 2026-12-17:** the queue was re-ranked to a top 20 (goal: educate). The screen_yellow sequels and the
phone series lead. stop_distance is merged into crash_floors. New rows: pizza_size, wait_paradox, coriolis_drain,
percent_trap. Max 1 more probability video (6 are built). The later pool is in IDEAS_NEXT15.md. SERIES.md is the
live list; don't restate it here.

On 2026-12-17 the "Your phone is lying to you" series (the screen_yellow formula: a claim about the viewer's own
device, plus a test they run right now) was inserted as queue #10–14: tv_4k, qr_damage, missing_bass, phone_ir,
polarized_screen. That moved microwave_spots, battery_lie, wifi_room and turing_spots to #15–18. SERIES.md is the
live source.

falling_slinky and brachistochrone are Short/reel only. coastline and orange_stack are parked. The second layer for
each idea is in IDEAS_NEXT15.md under "Everyday track".

**Long-video views 2026-12-21 (Studio list):** screen_yellow 1,608 · planets 346 · gravity_tunnel 331 · infinite_hotel 262 ·
time_dilation 228 · monty 211 · paper_fold 130 · bayes 115 · birthday 96 · solar 50. Only the everyday "your device" topic
broke out, which confirms the everyday track leading the queue. A/B tests run until about 27–30 Dec. planets and
infinite_hotel had no A/B running, though their v2 thumbnails exist. The planets reel (16.6k) gave its long video only
~346 views, so check the Related video link. No card change (2026-12-21).

