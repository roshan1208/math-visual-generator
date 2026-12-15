# CONTINUE: pick up the work on a new laptop

Use this if the old laptop is gone. The repo has all the code, scripts, plans, handoffs and Claude's memory.
Media is not in it: videos, renders, footage, music and models get rebuilt or downloaded again.

## 1. Set up the machine (about 1 hour)
Follow [SETUP.md](SETUP.md) steps 1–7: tools, `pip install`, `npm ci`, the node_modules link and secrets.

## 2. Restore Claude's memory (do this first, or new chats forget every decision)
1. Open this folder once in Claude Code. That creates `%USERPROFILE%\.claude\projects\<project-folder>\`
   (the folder name is the project path with `\` and `:` turned into `-`).
2. Copy the memory and the user skill back into place:
   ```
   mkdir %USERPROFILE%\.claude\projects\<project-folder>\memory
   copy docs\claude-memory\*.md  %USERPROFILE%\.claude\projects\<project-folder>\memory\
   xcopy /E /I docs\claude-user-skills\lean-tokens  %USERPROFILE%\.claude\skills\lean-tokens\
   ```
3. Check: start a new chat and ask "what do you remember about the math series?". It should mention the three-chat
   rule, the voices (am_michael / af_heart) and the variety rule.

Project skills (`/reel`, `/authenticity`, ...) are in `.claude/skills/` and come with the clone.

## 3. Find what was in progress
All in `Math_visual_generator/videos/`:
- **`<video>/HANDOFF.md`**: a video stopped mid-build. It says what's done, the next step and the prompt for the
  next chat. Find them with `dir /s /b Math_visual_generator\videos\HANDOFF.md`.
- **`SERIES.md`**: status of every video (`idea`, `rebuild`, `built`). The next new video is the first `idea` row.
- **`REELS_PLANS.md`**: reel plan for each video. Videos with no finished `reel/` still need their reel.
- **`FIX_QUEUE.md`**: waiting fixes. Clear them in one Sonnet chat.
- **`COST_LEDGER.md`**: spend so far. Old-laptop history is kept in `.cost_sessions.json`.

## 4. Get back missing media for an unfinished video
- **Footage and photos:** each video's `credits.json` lists source URLs. Its `prep_assets.py` (if there is one)
  rebuilds `real/` from them. Ask Claude to re-download from credits.json.
- **Music:** `Math_visual_generator/music/` (names in `docs/music_tracks.txt`) from YouTube Studio > Audio Library.
  A video's track is in its `identity.json`.
- **Renders** (`build/`, `media/`, `*.mp4`): re-render them. `script.json` + `scene.py` + `shots.json` + the
  `three/src/shots/*.tsx` files hold everything. Narration re-runs locally (Kokoro).

A finished video only needs its mp4, which you have on YouTube already. You don't need to rebuild it.

## 5. How to work (the cost rules)
Entry point: `Math_visual_generator/videos/START_HERE.md`. Model choice: `videos/cards/MODEL_GUIDE.md`.

**New video = three fresh chats**, each ending with `videos/<name>/HANDOFF.md`:

| Chat | Model, effort | Prompt | Stops when |
|---|---|---|---|
| A. Script | Opus 5.5, `/effort high` | `Model: Opus 5.5. Chat A for the next video in Math_visual_generator/videos following cards/BUILD_CARD.md. Keep it lean.` | You approve the script |
| B. Build | Opus 5.5 if `shots.json` has `"custom"` shots, else Sonnet 5.5 | `Model: <model>. Continue <name> from videos/<name>/HANDOFF.md (chat B, BUILD_CARD.md).` | HD passes preflight (stills and 480p draft approved on the way) |
| C. Finish | Sonnet 5.5, `/effort medium` | `Model: Sonnet 5.5. Continue <name> from videos/<name>/HANDOFF.md (chat C, BUILD_CARD.md).` | UPLOAD.md, thumbnails and authenticity check done |

- **Reel:** later, in its own fresh chat: `/reel <name>` (Opus 5.5; `/effort high` if it uses 3D).
- **Fixes:** add rows to `videos/FIX_QUEUE.md`, then one `Model: Sonnet 5.5. Clear videos/FIX_QUEUE.md following cards/MODEL_GUIDE.md.` chat.
- Run `/context` now and then. Past about 120k tokens, say "write HANDOFF.md and stop" and continue in a fresh chat.
- Send feedback on stills and drafts as one list in one message.
- After each video, run `python core/cost_report.py` from `Math_visual_generator/` to see what it cost.

## 6. Back up again from the new laptop
Before each push, copy the memory into the repo and stage without images or fonts:
```
copy %USERPROFILE%\.claude\projects\<project-folder>\memory\*.md docs\claude-memory\
git add -A -- . ":!*.jpg" ":!*.jpeg" ":!*.png" ":!*.webp" ":!*.gif" ":!*.bmp" ":!*.ttf" ":!*.otf"
git commit -m "..." && git push
```
Or just ask Claude: "push to my repo". The memory has the steps.
