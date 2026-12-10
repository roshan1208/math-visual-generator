---
name: shorts-thumbnails
description: Create or improve YouTube Shorts thumbnails and cover frames for shorts-factory videos. Use whenever the user mentions thumbnail, cover, cover frame, preview image, click-through, or CTR, or wants a thumbnail generated for a finished video folder.
---

# Shorts thumbnails

The pipeline has no thumbnail step yet. Shorts' cover is usually a chosen frame (or a custom image uploaded via YouTube Studio / `thumbnails().set` in `pipeline/publish.py`), so make one 1080x1920 PNG per video.

## Recipe (Pillow, local, free)
1. Source: `hook_text` from `script.json` (≤5 words, punchy) + a frame from `final.mp4` (e.g. ffmpeg `-ss` at the first animated peak, ~1.5–3s) or the scene's visual.
2. Layout: subject in the middle third, hook text upper third in Montserrat Bold (`assets/fonts/Montserrat-Bold.ttf`), white with dark outline/shadow; accent from brand palette (cyan `#00E5FF`, purple `#7B2FFF`, navy `#0A0F28`). Keep text off the bottom ~20% and right edge (YouTube UI overlays).
3. One idea only: a single number, object or contrast. High contrast, readable at phone-thumbnail size (~150px wide).
4. Save as `thumbnail.png` inside the job folder (`videos/<idea>/`); never overwrite `final.mp4`.

## Check
View the image at reduced size before reporting. If text isn't legible when shrunk, enlarge or shorten it.
Devanagari text (Gita/Poetry pipelines) needs a Devanagari-capable font in PIL — Montserrat will render boxes.
