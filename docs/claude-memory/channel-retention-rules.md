---
name: channel-retention-rules
description: YouTube data from 2026-12-15 (0:30 drop-off, screen_yellow dislikes, US/TV audience) and the opening gate + upload rules adopted from it
metadata:
  type: project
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
