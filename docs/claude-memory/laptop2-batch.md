---
name: laptop2-batch
description: 2026-12-21 parallel batch on a second laptop ($250): 15 standalone reels + 5 long videos on branch laptop2; main laptop must not build those items
metadata:
  type: project
---

Decided 2026-12-21: the user runs a parallel batch on a second laptop with about $250 of Claude credit. Instructions
are in `/LAPTOP2.md` at the repo root (setup, asset pack, rules, prompts, budget, Board).
- Laptop 2 owns 15 standalone reels (red_spot … ice_glass) and 5 long videos (blind_spot, qr_damage, crash_floors,
  jpeg_missing, missing_bass; pizza_size moved back to the main laptop 2026-12-21). They are marked `laptop 2` in reels/REEL_STATUS.md and videos/SERIES.md.
- The main laptop keeps jump_space, all_gold, sunflower, wagon_wheel, earth_marble, posting, fixes and data.
- Laptop 2 works on branch `laptop2`, doesn't edit the shared boards, and logs status in the LAPTOP2.md Board.

**Why:** run in parallel without collisions or merge pain.
**How to apply:** on the main laptop never build a `laptop 2` item. When the user says "merge laptop2": merge the
branch, move Board rows into REEL_STATUS/SERIES/the Look register, resolve identities.json and core/looks/*.json,
review the Board's Code changes, then push. Related: [[personal-repo-backup]], [[llm-cost]].
