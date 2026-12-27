---
name: reel-v4-picture-first
description: "User 2026-12-27: reels all had the same text card, needed reading to understand, and followed one template; Reel v4 = picture-first, wows, structure menu + seeded variety draw"
metadata:
  node_type: memory
  type: feedback
  originSessionId: bf9d27fa-0a2e-4bbf-ab2b-2d112f3c4eac
  modified: 2026-12-27T16:17:16.970Z
---

On the five #65–69 peeks (2026-12-27) the user said:
- "why every reel has same text card";
- "people need to read the reel to understand, no reel is visually self-explanatory";
- "update our main reel pipeline: different structure, viral elements, most amazing visuals and wow moments, start with the most crucial question visually, end with satisfaction";
- "should not follow exactly same template, need some random based on video idea".

**Why:**
- The signature frame fixed the plate and the counter.
- The mute test was judged with the text still on screen.
- Every reel used bet → build → payoff at 60%.

**How to apply:** REEL_CARD now opens with "Reel v4":
- the visual question;
- a no-text row in every peek sheet (the no-text test);
- ≥ 2 timed wows;
- a structure menu A–I;
- ≥ 3 viral elements;
- the satisfying end;
- text that lives in the scene: frame.json `type.form: "scene"` makes frame.tsx draw only the N mark.

§9: the idea picks what fits, then `core/reel/variety_draw.py` makes a seeded random pick that avoids the last 3 (register `core/reel/variety_register.json`; one re-roll allowed, with a reason). Judge peeks on the no-text row, and never accept a payoff carried by a number or a header. Related: [[reel-purpose-curiosity]], [[math-series-variety]], [[reel-quality-bar-delegated]], [[mixed5-batch]].
