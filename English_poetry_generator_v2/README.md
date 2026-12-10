# English_poetry_generator

One idea in → a finished 9:16 poetry short out (YouTube Shorts / Instagram
Reels). Classic public-domain poems (Dickinson, Poe, Keats, Shelley, Blake,
Whitman, Wordsworth, Yeats...) recited line-by-line with real pauses, over
dark-academia visuals: candlelight, moody photos, Baskerville serif verse
text, falling leaves and fireflies. Runs locally and free — the script is
curated by Claude Code (your existing sign-in, no API key).

## One-time setup

```
pip install -r requirements.txt
```

Optional: add soft piano/strings `.mp3` files to `assets\music\` — each video
picks one automatically. `.env` already carries the Pexels photo key.

## Daily use — two commands

```
mkdir "videos\ozymandias by percy shelley"    REM 1. folder name = the poem/idea
.\poem                                        REM 2. produce everything pending
```

Each folder becomes a complete video inside itself: `final.mp4` +
`social_caption.txt` (paste-ready for YouTube & Instagram) + all working
files. Finished folders (containing `final.mp4`) are skipped on re-runs;
delete a folder's `final.mp4` to redo it. ~15–20 min per video, unattended —
queue ten folders and walk away. If a run is interrupted, just run `.\poem`
again; it resumes where it left off.

Per-folder extras (optional):
- a music file inside the folder → that video's soundtrack
- `idea.txt` → a longer brief than a folder name allows
- `script.json` → full manual control (skips AI curation)

## Other ways to run

```
.\poem "the tyger by william blake"           single video -> output\<slug>\
python poem.py --script path\to\script.json   render a pre-written script
python poem.py --dry-run                      keyless pipeline self-test
python poem.py --publish                      queue + auto-upload to YouTube
```

## Voice & style

- Narrator: kokoro `af_nicole` (soft, intimate) with `af_bella` as the
  rotating alternate — local, free, offline. Set in `config.yaml` under
  `voice:`; per-video overrides live in each video's `script.json` `style`.
- Verses are recited line-by-line with real silences between lines; captions
  sync to each recited line and always quote the poem exactly.
- Every video gets its own accent palette (5 dark-academia duos), hook style,
  background layers, and two bespoke AI-choreographed animation scenes —
  built-in anti-repetition keeps consecutive videos distinct.

## Rules baked in (don't fight them)

- Public-domain poets only — the curator refuses poets who died after 1940
  (no Frost, no Dylan Thomas). This keeps every video safe to monetize.
- Scene-change sound effects are intentionally silent — poetry breathes.
- Before publishing: skim the photos once and verify the poem's wording —
  you are the editor of record for the verse.
