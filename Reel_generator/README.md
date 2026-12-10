# Reel_generator

Idea in → finished 9:16 short out (YouTube Shorts / Instagram Reels).
Everything runs locally and free: AI-written script (via your Claude Code
sign-in — no API key), human-like female voiceover, word-synced pop captions,
branded Manim animations + two bespoke AI-choreographed scenes per video,
real graded photos, procedural sound design, music bed. Every video gets its
own colors, narrator, background and animations — no two look the same.

## Setup (one time)

```
pip install -r requirements.txt
```

`.env` is included (Pexels photo key). Optional: set
`YOUTUBE_CLIENT_SECRET_FILE` there for auto-publish. Add more `.mp3` files to
`assets\music\` — each video rotates to a different track.

## Daily use — two commands total

```
mkdir "videos\why ai cant draw hands"     REM 1. folder name = your idea
.\reel                                    REM 2. make everything pending
```

Each folder becomes a complete video *inside itself*: `final.mp4` +
`social_caption.txt` (paste-ready for YouTube & Instagram) + all working
files. Finished folders are skipped on re-runs; delete a `final.mp4` to redo
it. ~15–20 min per video, fully unattended — queue five folders and walk away.

Per-folder extras (all optional):
- drop a music file → that video's soundtrack
- `idea.txt` → longer brief than a folder name allows
- `script.json` → full manual control (skips AI script writing)

## Other ways to run

```
.\reel "one specific idea"                 single video -> output\<slug>\
python reel.py --script path\to\script.json
python reel.py --dry-run                   keyless pipeline self-test
python reel.py --publish                   queue + auto-upload to YouTube
```

## Tuning

`config.yaml` — niche/topic, brand palette, caption colors, length limits.
Per-video identity (accent duo, narrator af_bella/af_nicole, speaking pace,
animation mix, background layers, bespoke scenes, photos, music track) is
decided automatically per video with built-in anti-repetition.

Before publishing any video: skim its photos once (auto-picked stock can
occasionally include an off-brand subject) and listen to the first 5 seconds.
