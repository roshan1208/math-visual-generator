---
name: ask-before-touching-production
description: Confirm transfer direction and never modify Reel_generator/production folders on inference
metadata: 
  node_type: memory
  type: feedback
  originSessionId: e40819a9-5320-4dc5-8f0a-7951376bb965
  modified: 2026-08-18T15:39:54.124Z
---

On 2026-08-18 the user pointed at a tech video folder and said "in english voice is great use this"; I assumed they wanted the English-pipeline voice moved INTO the tech pipeline and modified dev + Reel_generator + batch-re-voiced their videos. They actually meant the reverse: take that video's voice (kokoro af_nicole) INTO the English poetry generator. They stopped the batch and were upset ("why you assume we need to change in shorts factory folder").

**Why:** "use this" with a file reference is direction-ambiguous — source vs destination changes everything, and production folders + finished videos are the user's assets.

**How to apply:** When an instruction points at an artifact and says "use this/apply this," confirm WHERE it should be applied before modifying anything — especially before overwriting finished `final.mp4`s in `videos/`. Batch operations over their content always get an explicit confirmation of scope first. Related: [[shorts-factory-platform-decisions]], [[poetry-pipeline]].

**HARD RULE (user-stated 2026-08-18): NEVER modify anything inside `Reel_generator/` unless the user explicitly says to.** It is the sealed, separate working code. Even bug fixes and "sync improvements" go only to the dev repo (`pipeline/`, `run.py`, root `config.yaml`); the user decides when Reel_generator gets updated. The same caution extends to the other production folders (`English_poetry_generator/`, `Hindi_poetry_genertor_WIP/`) — work in them only when the task is explicitly about them.
