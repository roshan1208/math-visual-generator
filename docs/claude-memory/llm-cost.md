---
name: llm-cost
description: "Pipeline LLM cost lessons (2026-12-05): claude -p harness overhead, stale CLI aliases, per-step model tiers; user cares about spend now"
metadata:
  node_type: memory
  type: project
  originSessionId: afd2218b-ad81-43ba-99cd-f6ffebe5193a
  modified: 2026-12-05T18:12:00.238Z
---

On 2026-12-05 the user saw ~$200 of Claude spend in 24 h and asked to cut cost without hurting quality.
Measured from ~/.claude/projects transcripts: the pipeline's Opus `claude -p` calls were the bulk (~$100+), then this
interactive chat (~$36/day, long context), then Haiku vision.

Causes found:
- Plain `claude -p` loads the whole Claude Code harness: about $0.074 of overhead per call before any work. The lean
  flags cut it to about $0.002: `--system-prompt`, `--tools` limited to what the step uses, `--disable-slash-commands`,
  `--strict-mcp-config`, `--setting-sources ""`.
- CLI aliases resolve to older, pricier models ("opus" → Opus 5, "haiku" → Haiku 4.5 at 10x Haiku 5.5's price).
  Always pin full model ids.
- The CLI on PATH was 2.1.220; Opus 5.5 needs 2.1.280+. The user must run `claude update`. Until then the code
  falls back to Opus 5.

Now in code: `longform.run_claude(prompt, tier, tools)`, with tiers configured in `config.yaml` `longform.llm`.
- write = Opus 5.5: research, outline, chapters, critic.
- structure = Sonnet 5.5 at medium effort: director, audit, treatment, next-episode tease, thumbnail idea.
- vision = Haiku 5.5, which passed a contact-sheet reading test.

**Why:** quality matters most in script facts and hooks. The structured JSON steps don't need Opus.
**How to apply:** any new LLM call goes through `run_claude` with a tier. Never call a bare `claude -p`. Keep my own
sessions short: start a fresh chat per batch, and don't babysit renders in an ever-growing context.

Related: [[longform-pipeline]], [[shorts-factory-platform-decisions]]

Measured 2026-12-08 (API-equivalent, from transcripts): one math-series video per fresh Opus 5.5 chat costs about $4.5–7.5 (sunflower $4.7, paper_fold $4.4, monty_hall $5.5, planets_gap $6.8, time_dilation $7.5); infinite_hotel with a v1+v2 rework cost $15. The pipeline-improvement chat ran about $59 over 3 days. Revision rounds are the main multiplier.

Measured 2026-12-10: the newer 5–8 min videos cost about $9.5–12 per chat (bayes_test $11.7, fourth_dimension $9.4,
coin_rotation $12.2, infinite_jar $10.3 and still running). 3D-core videos are expected to cost more. The pipeline
planning chat reached $73: start fresh chats for planning too. Recommendation given: Opus 5.5 for builds; Sonnet 5.5
only for mechanical follow-ups.

**Pipeline cost cuts (2026-12-14, user: "anything that saves cost without losing quality"):** no trailer for new videos (the reel is the one Short); one reel export (trendsync only on request); the reel is planned in its own /reel chat, not at the end of the huge video chat; reading budget in NEXT_VIDEO.md (grep own rows; don't read card_shuffle/paper_fold scenes whole); /reel reads only REELS.md rules + own entry; lean single-video /authenticity (scripts + grep); /effort medium for wrap-up text. Why: files read early are re-sent every turn, and late turns in a big chat cost the most.
