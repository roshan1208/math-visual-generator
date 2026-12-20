---
name: tools-evaluated
description: "2026-12-20 verdicts on yt-dlp, ClipsAI, Postiz, Hyperframes, Remotion skills, FFmpeg for the math pipeline: only Remotion official skills worth a trial"
metadata:
  node_type: memory
  type: project
  originSessionId: 2aef1ed1-a5f4-46bb-8753-17162f62ff39
  modified: 2026-12-20T08:05:34.710Z
---

On 2026-12-20 the user asked me to judge outside tools and adopt one only if confident. Goal: better 2D/3D animation and storytelling.

**Rejected:**
- **ClipsAI**: auto-cuts long videos into shorts. Built for talking heads. Our data says cuts of long videos flop (86–1.4k views) and REEL_CARD requires new footage. Unmaintained since Jan 2024.
- **Postiz**: self-hosted scheduler (Docker + Postgres + Redis). YouTube Studio already schedules; Instagram is a manual-post decision ([[shorts-factory-platform-decisions]]). Revisit only for regular TikTok/X/IG cross-posting.
- **yt-dlp**: NASA SVS already gives direct 4K masters, so no need. Downloading others' videos for reuse is a copyright risk.
- **Hyperframes** (HeyGen, HTML→MP4, Apache 2.0, has agent skills): overlaps Remotion. It would be a 4th engine next to Manim, Three and Remotion with no 3D or math gain.

**Already in use:** Remotion 4.0.548 (`Math_visual_generator/three`, `Longform_generator/studio`); FFmpeg.

**Worth a trial:** Remotion's official agent skills (`npx remotion skills add`, or `npx skills add remotion-dev/skills`; main skill `/remotion-best-practices`). INSTALLED 2026-12-20 (user OK), v4.0.550. Only `Math_visual_generator/three/.claude/skills/remotion-best-practices/` is kept, as a real folder: it already holds all the sub-skills (markup, render, maps/Cesium, multimedia, …) as references. The 11 other skills and `.agents/` were deleted. Note that `npx remotion skills update` would re-add all 12. Reviewed: markdown only; API_KEY mentions are map-example placeholders. Trial on the next Remotion reel build; keep it only if it cuts render bugs or chat turns.

**Why:** tools are not the bottleneck; script and visual cards are ([[math-series-content-first]]).
**How to apply:** don't re-research these unless the user's needs change (e.g., multi-platform posting).
