---
name: personal-repo-backup
description: shorts-factory is backed up to the user's private GitHub repo (code+docs only); how to update it
metadata:
  type: reference
---

Whole shorts-factory folder pushed 2026-12-10 to https://github.com/roshan1208/math-visual-generator (private),
branch `main`, repo-local identity `roshan1208 <roshan1208@users.noreply.github.com>`. Code and docs only: the
.gitignore drops media, models, music, node_modules, logs, bundled .exe and secrets. SETUP.md rebuilds a new laptop;
docs/claude-memory/ and docs/claude-user-skills/ hold copies of memory and skills (refresh them before each push).

**Why:** company laptop; the user wants one secure copy in their personal account.
**How to apply:** when the user says "push to my repo": refresh docs/claude-memory, check `git add -A -n` for
secrets or big files, then commit and push. Never put the work email in commits.
