---
name: shorts-week-data
description: "Shorts views 11–20 Dec 2026: bet-title A/B on planets_gap, baseline ~1.4–2k, viral scores validated; orange_stack 5k in 6 h (famous-claim 2 for 2)"
metadata:
  node_type: memory
  type: project
  originSessionId: 2aef1ed1-a5f4-46bb-8753-17162f62ff39
  modified: 2026-12-18T07:40:07.268Z
---

Shorts views as of 2026-12-18 (from the user's Studio screenshot):
- planets_gap reel, 21 s, "…Will they fit?": 16,479
- paper_fold, 29 s, "Guess which fold reaches the Moon (most people are way off)": 3,843 (posted 15 Dec, the fastest per day)
- black hole proof Short, 29 s, "Every black hole drawing is wrong": 2,066, 4 comments
- time_dilation 1,886 · solar_motion (51 s) 1,521 · slice_einstein 1,438 · infinite_hotel 1,455
- planets_gap trailer, 57 s, statement title "Every Planet Fits…": 1,417

Takeaways:
- About 1.4–2k is the feed's test-batch baseline. Only two Shorts broke out.
- On the same topic, the purpose-built reel (21 s, a bet title, its own visuals) got 11.6× the 57 s trailer cut from
  the long video (statement title). This is NOT a title-only A/B: visuals, length and structure all differ. It does
  back the "no trailers" decision.
- The winners have familiar objects, a guess the viewer commits to, an escalation they can see and a near-miss.
- The viral scores predicted it: planets_gap 9 → top, paper_fold 8 → 2nd, time_dilation 6 → baseline.
- Comments are near zero, except on "X is wrong" claims.

planets_gap reel insights (2026-12-18):
- Stayed to watch 74.8%, swiped 25.2%: our benchmark to beat.
- Traffic: Shorts feed 77%, YouTube search 18%.
- 59.4 watch hours, so about 13 s per counted view.
- Retention starts about 160% (loops) and falls to about 130% by 0:18, then about 50% leave in the last 2 s.
- Growth plateaued 2–3 days after posting; 335 views in the last 48 h.
- +17 subscribers (0.1%), 104 likes (0.6%), 0 comments.

paper_fold reel (29 s) insights (2026-12-18):
- Stayed 69.0%, swiped 31.0%.
- Still growing: 1,004 views in the last 48 h.
- Traffic: feed 94%, search 3%.
- About 13.8 s per view.
- Retention leaks steadily through the middle (about 150% down to about 95% by 0:24).
- +2 subscribers, 35 likes.
Takeaway: about 6 points less "stayed" than planets_gap means about 4× fewer views, so the swipe rate is the gate.
Target 75%+, 22 s or less, and a striking frame 0 (planets_gap opens on big colourful planets; paper_fold on a grey
room and a white sheet).

Baseline reels (2026-12-18):
- infinite_hotel (21 s): stayed 52.5%, 1.4k views, about 9 s per view, 0 subscribers.
- time_dilation (23 s): stayed 56.8%, 1.8k views, about 9 s per view.
- Both were cut off after the first test batch (flat from day 1). Both frame 0s are dark, with small text and an
  abstract or unfamiliar subject.

The ladder is clear: stayed 75% → 16.5k, 69% → 3.8k, 57% → 1.8k, 52% → 1.4k. Below about 65% the feed stops after
the test batch, so frame 0 decides everything.

Added 2026-12-18:
- black_hole Short (29 s): stayed 56.6%, 2.0k views, best like rate (1.5%), +3 subscribers.
- solar_motion (51 s): stayed 48.9%, 1.5k views, 28% from search.
- So 6 of 6 fit the pattern: question/guess + bright familiar hero gave 69–75%; statement + dark frame gave 49–57%.
- A stunning visual (the black hole) alone didn't stop the swipe.
- slice_einstein (30 s, question on a darkish frame): stayed 67.2% but only 1.4k views and few rewatches (retention
  starts about 115%). So the question bet is the strongest swipe factor, and the push also needs rewatches (the loop)
  plus a satisfying payoff.

**Revised 2026-12-18 (the user asked: change only what's clearly seen).** REEL_CARD v3 now applies only the proven
rules:
- a question/guess bet on frame 0, never a statement;
- a familiar subject, viral ≥ 8;
- log every reel in the ledger.
These are hypotheses, logged but not enforced: bright frame 0, length, hold/loop timing, rewatch target, packaging
extras, cadence. The v2 length (15–35 s) and the 2–3 s hold were restored. The hook check is report-only.
The earlier "decided" lines below are superseded where they conflict.

Decided 2026-12-18:
- Reel v3 is written into cards/REEL_CARD.md: the gate, a bright frame 0, 18–22 s, a ladder of wow beats, and a loop
  within about 1 s.
- REELS_PLANS has a v3 build order (famous-claim #26–30 first). `/reel next` follows it.
- Results are logged in videos/REEL_LEDGER.md 72 h after each upload.
- Don't wait for more data. Review the rules after 5–6 v3 reels (about 2 weeks).
- core/reel_hook_check.py (with the hook_feed.png feed mock) is to be built by a fresh Sonnet chat.

**orange_stack reel (2026-12-20):** about 5k views in its first 6 h, the fastest start on the channel. It is the second
famous-claim reel ("DO 1.3 MILLION EARTHS FIT?", NASA's number, true-scale Sun + Earths, a 752k → 938k → 1.30M counter,
22 s, hard-cut loop, calm opening). Famous-claim formula is now 2 for 2. Both winners are true-scale space objects
with a famous NASA number (a pattern, not yet a rule). Applied: REEL_CARD formula heading says "prefer famous claims";
water_ball and saturn_float (same family) moved to the top of "Ready to post". A hard cut and a calm opening didn't
block a fast start, so the seamless loop stays a hypothesis. The 72-h stayed %, rewatch level and traffic are still
needed for the ledger. The long orange_stack video stays parked: the reel's draw was the Sun/Earth claim, not Kepler.
2026-12-21 (user said yes): 8 new famous-claim reels planned as REELS_PLANS #48–55 (red_spot, everest_trench,
great_wall, sugar_cube, eclipse_400, saturn_rings, summer_closer, dead_stars); REEL_STATUS top 20 re-ranked with
jump_space, all_gold, red_spot, everest_trench, great_wall first.

**Review 2026-12-21 (user's hypothesis "great visual + informative gets pushed"):** partly true. Visual + info is the
entry ticket, not the trigger. The proof is the planets_gap pair: the same visuals and facts got 16.6k as a 21 s question
reel and 1.4k as a 57 s statement trailer. black_hole (the most stunning visual, informative, statement) stayed at
baseline at 2.1k. Questions on dark or abstract frames (slice_einstein 1.4k, gravity_tunnel 1.7k) also stayed at
baseline. Breakouts need all of: a bet in second 1, a familiar bright hero, ≤ 30 s, and a visible payoff. No card change
made. New: chaos_pendulum ("1,000 pendulums. Wait for it…", pure spectacle) is growing late, 1.6k → 2.55k. orange_stack
was NOT in the YouTube Shorts list on 2026-12-21; the user was asked which platform the 5k came from.

**Why:** this evidence drives the Reel v3 plan (2026-12-18).
**How to apply:** build "will it fit" / "guess which" bets first. Still missing: viewed-vs-swiped and traffic source.
Related: [[trend-reels]], [[channel-retention-rules]].

**water_ball (2026-12-22):** ~9.5k views in its first 24 h (posted 3:30 am IST): second-best start after planets_gap. Famous-claim formula now 3 for 3. Same day the user's film-expert friend said the winners are the reels a viewer understands with no voice; data agrees (breakouts pass, black_hole/time_dilation/infinite_hotel/solar_motion fail), so REEL_CARD v3 rule 2 gained the **mute test** at plan approval. Logged in channel/DATA_LOG.md.
**saturn_float (2026-12-22):** famous claim but ~1.4k and stopped in 8 h; the user found it unclear. Frames fail the mute test (small planets in empty sky/sea, 7 similar sinks = a list, the float looks like the sinks, answer in g/cm³). Famous claim now 3 of 4: not enough alone. REEL_CARD mute test now has 4 visual checks (one hero big, one thing builds, payoff looks different, no unit needed), judged on feed-size frames, never from the plan text — I had rated saturn_float "pass" from memory and was wrong.
**Reels are standalone ideas (2026-12-22, user decision):** the user felt reels made after a long video "follow the same template, feel ordinary"; data agreed (video reels 2 of 12 over 3k, standalone 2 of 3). REEL_CARD rule 3 + /reel skill now: a video gets a reel only if its topic passes the reel gate on its own; plan blind from verified facts (not the video's scenes); new hero, own look, no reused models. Also a **text test** (headers alone tell the story; labels ≥ 60 px, ≥ 1 s) from the antipodes v2 fix (posted as a 15 s cut ending on the payoff). Re-check after 5 more standalone reels.
**Header type test (2026-12-23):** user saw every reel's text as the same template (true: signature frame). Winners and flops share it, so not a views cause. Test on the next 3 reels: header font/colour/entrance follow the reel's world; position, size ≥ 90 px, ≤ 6 words, answer swap stay fixed. Compare stayed % after 3, keep or revert.

**2026-12-27 API check:** reels 15–25 s (all 39–58 s Shorts flopped, partly because they were the earliest posts); ≥ 100% average viewed is NOT a predictor (birthday 108.9% got 759 views); 3.4k Shorts views came from search, so titles = the search query; reels send < 1% of long-video views. Details in channel/DATA_LOG.md.

**2027-01-02 (week later):** daily views fell 9.9k → 2.4k; 12 new reels averaged ~1.2k (best everest_trench and wagon_wheel at 2.4k); winner siblings 0 of 4, so no more siblings; the subscriber kicker is heading for "drop" (verdict 7 Jan); long videos after point_nine stuck at 29–285 views, so get CTR from Studio.

**2027-01-02 Studio CTR:** long videos live or die on home-feed impressions, which CTR decides (point_nine 5.0% → 10.6k impressions; minus_twelfth 3.8% → 1.6k; wagon_wheel 2.6% → 156). betelgeuse_suns 38% stayed → 98 views (dark frame 0). Queue moved to alternate days as a test.
