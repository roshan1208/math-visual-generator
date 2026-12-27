---
name: authenticity
description: Audit NUMBERSTRUCK videos so nothing reads as "AI slop" or "fully AI generated" and the user's own effort shows — all finished videos, or one video at wrap-up. Use when the user types /authenticity, "/authenticity all", "/authenticity <video>".
argument-hint: "[all | <video folder>]"
disable-model-invocation: true
---

# /authenticity: make sure every video reads as made by a person, with AI help

Goal: a viewer, a commenter or a YouTube reviewer looking at any video, its description or the channel as a whole
should see **one person's work, assisted by AI**. They should never see a template channel or "fully AI generated".
Quality first: never make a video worse to make it look "less AI". The rules live in `videos/AUTHENTICITY.md`,
`videos/cards/SCRIPT_CARD.md` and `channel/CHANNEL.md`; read them first.

Argument: `all` (every folder in `Math_visual_generator/videos/` that has a final video and UPLOAD.md, **plus every
standalone reel in `Math_visual_generator/reels/<name>/` with an UPLOAD.md**), or one video
folder name. cards/BUILD_CARD.md's wrap-up runs the single-video form for every new video.

## Hard limits
- **Text fixes are fine to apply** (UPLOAD.md titles, description, pinned comment, ready replies, youtube.json
  description, script_review notes). Back up every file you change first, to the scratchpad.
- **Never re-render, re-narrate or overwrite a finished video, thumbnail or Short without asking.** List these
  as proposals with the reason, the exact fix and the cost, and stop for the user's yes, one by one.
- **Never overclaim.** The "HOW THIS VIDEO WAS MADE" block must stay true: visuals "made by me", AI "drafting the
  script and assisting with production", a synthetic voice. Never mention code or tools in viewer-facing text
  (the user's rule).
- Keep the chat lean. Use the scripts below and low-resolution contact sheets; don't watch whole videos frame by
  frame.

## Checks
**Single-video mode is lean (cost, 2026-12-14):** compare this video against the others with scripts and Grep only
(`core/ai_phrases.py`, `core/identity.py check`, Grep over `videos/*/UPLOAD.md` for titles, the first description
line, the pinned comment and reply openings), and the thumbnail sheet already made in the wrap-up. Don't read other
videos' files whole. For check D use `core/final_check.py` (already run) plus the QA sheets you've already looked at.
For `all`, run them across the whole channel, because a reviewer judges the channel and not one video. For a single
video, compare it against all the others.

**A. Script wording** (`python core/ai_phrases.py videos/*/`, then read the scripts that get warnings)
- No HARD hits in videos that aren't published yet. For a published video, a HARD hit changes only text around
  it (the description, replies); re-narrating is a proposal.
- Read each opening (first ~40 words) and each closing (last ~40 words) side by side across all videos. Flag a
  shared formula (the same kind of first line, a repeated sign-off, "And that's why…" endings), generic hype, or
  a sentence with no concrete picture.

**B. Sameness across videos (the template-channel signal)**
- `python core/identity.py check videos/<name>` for every video; list the failures and the warnings.
- **Titles:** no repeated formula across more than 2 videos ("X Is Wrong", "Why X…", "The Truth About…").
- **Descriptions:** the 2-line hooks are each in their own words; chapter names aren't copy-pasted between videos.
- **Pinned comments and ready replies:** none reused word for word, and none generic ("Great question! 😊"). Each
  sounds like this person on this topic: first person, specific, sometimes a small personal note ("this one
  took me three tries to get right").
- **Thumbnails:** the text style and layout vary (look at all `thumbnail_A/B.jpg` on one sheet with
  `core/contact_sheet.py` or PIL); no single formula on every one.
- **Openings and end cards:** no identical intro or outro card, sting or sign-off line in all videos.
- **Reels (2026-12-27):** frame 0 of every posted and ready reel on one feed-size sheet (`build/FEED_ROW.jpg` style); flag a
  shared text card, layout or structure. `core/reel/variety_register.json`: no structure or text form 3 reels in a row
  (the REEL_CARD v4 scale-claim exception may repeat A/E only if the text form and wows differ). Reel titles and pinned
  comments: no formula shared by more than 2.
- **Original angle:** each video's `script_review.md` has its original-angle line (AUTHENTICITY.md); flag any missing.

**C. Honest disclosure and the user's part**
- Every description ends with the right "HOW THIS VIDEO WAS MADE" block (the maths-video or long-form version, or
  the reel form), adjusted where the video differs: stock or NASA photos, no verify.py, a different voice.
- Sources are real, specific and dated; the people behind each idea are credited by name.
- "Altered or synthetic content" is set as AUTHENTICITY.md says.
- The music credit is present and correct.
- Real photos and footage (cards/VISUAL_CARD.md §9): every file is in `credits.json` with source URL and licence
  (PD, CC0, Pexels/Pixabay or CC BY only; no BY-SA/NC/ND, nothing AI-generated), is credited in the description, and
  the block carries the "Real photos and footage" bullet.
- Nothing in viewer-facing text says "AI-generated video", "auto-generated", or a tool or model name.

**D. Look (sample, don't watch)**
For each video, make one contact sheet of ~12 frames (the hook, each section start, the payoff, the end) at
~480 px wide. Flag:
- default-looking frames (stock Manim shapes and fonts, plain flat backgrounds with no grade);
- on-screen typos or wrong numbers;
- leftover placeholder or debug text;
- clipped or overlapping text;
- anything that looks AI-image-like (warped shapes, garbled text);
- a frame that looks like another video's frame.

**E. Channel level** (for `all`)
- `channel/CHANNEL.md` and the About text in AUTHENTICITY.md match the "made by me" wording.
- The upload cadence advice is still followed: no batch uploads.
- List the human-presence ideas the user hasn't done yet (own voice for the hook and ending, a few seconds of
  real-world footage, replying to comments personally). Report them; don't do them.

## Output
1. A table: video × (A wording, B sameness, C disclosure, D look) → ✅, or the issue in ≤ 8 words.
2. **Fixed now:** every text change, file by file (with the backup path).
3. **Needs your OK:** each re-render, re-narration or thumbnail proposal: what, why, the fix, the effort.
4. **Channel-level:** top 3 things that would most raise "made by a person" signals, ranked.

If a check found a gap in the pipeline itself (a rule future videos would also miss), add the rule to
AUTHENTICITY.md, cards/SCRIPT_CARD.md or cards/BUILD_CARD.md and say so.
