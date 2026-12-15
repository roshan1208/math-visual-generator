# MODEL_GUIDE: which model runs which chat

**Opus 5.5**: judgement and invention.
- Scripts and hooks.
- New visuals: a new hero, a new device, a new look preset.
- New engines or kit templates.

**Sonnet 5.5**: work that follows a spec.
- Fixes, remasters and reel fixes from a written list.
- Thumbnail batches and doc edits.
- Templated builds from an approved `shots.json` (core/SPEC.md) with no unwritten `custom` part.

**Haiku 5.5**: vision QA only. It reads contact, preflight and thumbnail sheets against a checklist, through
`run_claude(..., tier="vision")`.

**Rules**
- Batch similar mechanical jobs into one chat (five thumbnail fixes, every UPLOAD.md). Never mix in an Opus job.
- Run one video per fresh chat. Hand off at a stage boundary with a HANDOFF.md.
- Every handoff prompt names its model on line 1, for example `Model: Sonnet 5.5 (templated build)`. Then give
  the task, the files to read and where to stop.
- If a Sonnet chat needs a new design, it stops and writes an Opus handoff. It doesn't improvise one.
- A new video is three chats, A script (Opus), B build (Opus only for `custom` shots), C finish (Sonnet): see
  BUILD_CARD "Three chats per video". Past ~120k tokens (`/context`), any chat writes HANDOFF.md and stops.
- `/effort medium` is the default. `/effort high` only for scripts, hooks, new heroes and 3D.
- Fixes are batched. The user writes every fix for finished videos and reels into `videos/FIX_QUEUE.md` (video,
  what's wrong, the wanted result). One `Model: Sonnet 5.5` chat clears the queue; an item that needs a new
  design is marked `needs Opus` and left for an Opus chat. No single-fix Opus chats.
- The user gives draft feedback as one list per draft, not one point per message.
