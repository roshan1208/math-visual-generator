---
name: personal-repo-backup
description: "shorts-factory is backed up to the user's private GitHub repo (code+docs only); how to update it"
metadata:
  node_type: memory
  type: reference
  originSessionId: 79bacc10-e450-4e2c-a10c-da4f77173473
  modified: 2026-12-14T14:12:31.759Z
---

Whole shorts-factory folder pushed 2026-12-10 to https://github.com/roshan1208/math-visual-generator (private),
branch `main`, repo-local identity `roshan1208 <roshan1208@users.noreply.github.com>`. Code and docs only: the
.gitignore drops media, models, music, node_modules, logs, bundled .exe and secrets. SETUP.md rebuilds a new laptop;
docs/claude-memory/ and docs/claude-user-skills/ hold copies of memory and skills (refresh them before each push).

**Why:** company laptop; the user wants one secure copy in their personal account.
**How to apply:** when the user says "push to my repo": refresh docs/claude-memory, check `git add -A -n` for
secrets or big files, then commit and push. Never put the work email in commits.

**Code and docs only, no images (user, 2026-12-14): "don't push NASA images or caches, only the code, .md and other
necessary files".** .gitignore now drops images, fonts, .npy/.tif caches, `assets/src/` and `real/`. About 94 images
and 16 fonts from the first push are still tracked, so stage with exclusions:
`git add -A -- . ':!*.jpg' ':!*.jpeg' ':!*.png' ':!*.webp' ':!*.gif' ':!*.bmp' ':!*.ttf' ':!*.otf'`.
Also exclude (2026-12-21): `':!*.glb' ':!*.gltf' ':!*.bin' ':!*.wasm' ':!*.srt' ':!Math_visual_generator/three/public/draco'`,
`':!numberstruct_v2'` (unknown copy of Math_visual_generator that appeared 2026-12-21; user said ignore for now: never push,
never delete) and `':!Math_visual_generator/v2' ':!Math_visual_generator/v3'` (deletions not confirmed by the user).
Second push: dcf093d (2026-12-14).

**CONTINUE.md (2026-12-15):** a root-level guide for picking up work on a new laptop (setup, memory restore,
finding HANDOFF.md / SERIES / FIX_QUEUE, re-getting media, the three-chat workflow, how to back up again). Linked
from README and SETUP. Keep it current when the workflow changes. Third push 2026-12-15.
