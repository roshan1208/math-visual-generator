# shorts-factory

> **Lost the old laptop?** Read [CONTINUE.md](CONTINUE.md): set up, restore Claude's memory, find in-progress work.

Turns a one-line idea into a finished 9:16 short (YouTube Shorts / Instagram
Reels): AI-written script → human-like voiceover → word-synced captions →
animated visuals + real photos → music & SFX → `final.mp4` + ready-to-paste
caption text. Runs locally and free (script writing uses your Claude Code
sign-in; no API keys required).

## One-time setup

```
pip install -r requirements.txt
copy .env.example .env        # optional: add PEXELS_API_KEY for real photos
```

Drop one or more music tracks (`.mp3`) into `assets\music\` — each video
picks one automatically.

## Ways to run

### 1. The queue (recommended, batch-friendly)

Create a folder per idea inside `videos\` — the folder name IS the idea:

```
mkdir "videos\why ai cant draw hands"
mkdir "videos\the job ai created from nothing"
.\make_short
```

Every pending folder becomes a video **inside that same folder**
(`final.mp4`, `social_caption.txt`, `script.json`, ...). Folders that already
contain `final.mp4` are skipped — re-run anytime. To redo a video, delete its
`final.mp4` first. Budget ~15–20 min per video.

Optional per-folder extras:
- a music file → that video's soundtrack (instead of `assets\music\`)
- `idea.txt` → a longer brief than the folder name
- `script.json` → full manual control, skips AI script writing

### 2. Single video from an idea

```
.\make_short "why ai cant draw hands"
```

Output goes to `output\<slug>\`.

### 3. Render a pre-written script

```
python run.py --mode live --script path\to\script.json
```

### 4. Dry-run (no network, no keys, fast placeholder test)

```
python run.py --mode dry-run
```

Verifies the whole pipeline with template script, silent-fallback voice and
placeholder visuals. Used by CI / after dependency changes.

### 5. Auto-publish to YouTube (optional)

Set `YOUTUBE_CLIENT_SECRET_FILE` in `.env` (OAuth client secret JSON), then:

```
python run.py --mode live --queue --publish
```

Instagram has no auto-publish — post `final.mp4` + `social_caption.txt`
manually.

## Where things are configured

- `config.yaml` — niche, brand palette, caption style, video length limits.
- Per-video identity (accent colors, narrator voice, speaking rate, animation
  mix, background layers, bespoke scenes) is chosen automatically per video —
  no two videos look or sound the same.
- Deeper docs for development: `CLAUDE.md`.
