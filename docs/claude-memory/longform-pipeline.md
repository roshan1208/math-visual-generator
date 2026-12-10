---
name: longform-pipeline
description: "Longform_generator (6-20 min 16:9) engine v2 = Remotion studio + shared media library; env gotchas (portable Node, corporate TLS, GPU flag, MAX_PATH, Kokoro speed)"
metadata:
  node_type: memory
  type: project
  originSessionId: afd2218b-ad81-43ba-99cd-f6ffebe5193a
  modified: 2026-12-05T18:00:56.761Z
---

Long-form engine v2 (built 2026-12-04/05): `python long.py "<topic>" --minutes 10 --render` (default `--engine studio`).
Script engine (research → outline → critic loop) unchanged; rendering moved from PIL to a Remotion project at
`Longform_generator/studio/` driven by `reel_generator/lf_studio.py` (Director v2 `lf_director.py`, SFX `lf_sfx.py`,
QA `lf_qa.py`, sources `sources.py`, vision `vision.py`). Old PIL path still available via `--engine pil`.

User feedback that drove v2: v1 "felt like stock video", "animations start repeating", lost interest after ~1 min.
v2 answers: 17 scene types × style variants, real transitions, authentic sources (NASA/Wikimedia) before Pexels,
variety caps re-applied on every load, motif HUD, chapter journey cards, title sting, procedural SFX, end screen +
next-episode tease (work/next.json). First v2 episode: Voyager 1 one-light-day (series "Deep Signal"); EP2 queued:
Canberra DSS-43 / Deep Space Network.

Shared media library: `shorts-factory/library/` (SQLite+FTS5 index + media files), every downloaded asset stored once
with vision description/tags/quality/usage; searched first so later videos skip downloads + vision calls
(user explicitly asked for reuse of previously downloaded top-quality footage).

Always fact-check the finished script myself before voicing: the critic loop still let through a wrong light-day
figure, broken scale maths and a false "first press conference in 37 years" claim.

Picture authenticity is the main failure mode, not layout: the vision pick sees pixels, not which mission/person it is,
so it chose Artemis capsules, Cassini rooms, a random woman labelled as Ann Druyan, William Shatner as a DSN engineer.
Fixes now in code: archive captions are fed into the vision vote; `audit_media` (text-only, runs after media) flags
wrong person/mission/place/contradicting text and re-picks, re-audits, and falls back to a designed card on a second
rejection. Still review every chunk's contact sheet (scratchpad qa_chunks.py pattern) before calling a video final.
Final step masters to BT.709 tv-range + limiter (Remotion JPEG frames are full-range BT.601). NVENC is unusable
(driver API 12.0 < 12.2), x264 is used.

Per-episode looks (added 2026-12-05 after user said episodes "follow the same template"): `reel_generator/lf_look.py`
picks palette, fonts, bg texture, text entrance, chapter card, HUD, title sting, transition pack, director lean,
cold-open format and music per episode. Seeded by episode id and steered away from the last 3 entries in
`library/looks.json`. The series brand (name, end screen, voice, thumbnails) stays fixed on purpose. Studio reads
`timeline.look` via `applyLook` (mutates C/F/PAL). No look = classic, and episodes delivered before looks keep classic.
Visual QA of looks without rendering video: scratchpad looktest.py + `studio/tools/looksheet.mjs` (one shared
browser; per-still browsers took ~30 s/frame).

Environment gotchas (non-obvious):
- Node is a portable install at `%USERPROFILE%\tools\node-v24.23.0-win-x64` (no system Node). Corporate network
  re-signs TLS: Node needs `NODE_OPTIONS=--use-system-ca`; Python uses truststore (broll._http).
- Remotion `--gl=angle` (GPU) is ~4.5x faster than swangle here. Render in cached frame-range chunks (a single
  11-min render died on a delayRender timeout after 55 min). Don't edit studio/src while a render runs: each chunk
  re-bundles the current source.
- Windows MAX_PATH: staged media names must stay short (hashed) — long NASA ids broke staging.
- Kokoro int8 model is ~2.5x slower than fp32 on this laptop; long-form uses `models/kokoro/kokoro-v1.0.onnx`, 8 threads.
- Remotion is free for individuals (licence note if this ever becomes a company >3 people).

Related: [[reel-generator-upgrade]], [[shorts-factory-platform-decisions]], [[ask-before-touching-production]]
