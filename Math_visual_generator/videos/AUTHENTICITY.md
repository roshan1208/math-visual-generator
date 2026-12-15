# Keeping the channel authentic (decided 2026-12-10)

YouTube's monetization rule on "generic or repetitive" content (renamed from "inauthentic" in July 2026) judges
the **whole channel**: content that looks made from a template with little variation, or easy to mass-produce.
AI narration and stylised visuals are allowed; what counts is original insight. Reviewers mostly look at the
channel's main theme, its most-viewed and newest videos, and those with the most watch time, so every new upload
is on show. Re-read the live policy in YouTube Studio once a quarter; YPP terms change on 2027-02-01.

**Quality comes first.** Variety is enforced at the identity and script stage, where it costs nothing. A finished
video is never re-rendered just to dodge a repeat.

## What the pipeline enforces (automatic)
- `identity.py assign`: 16 axes per video (look, fonts, captions, camera, story, opening, ending, narration,
  music, trailer layout...), always the least-used option and never the previous video's. The next track is one
  not heard in the last 10 videos.
- `identity.py check` (run right after `apply`, and again at wrap-up):
  - no more than 4 axes shared with any earlier video;
  - no visible axis used three videos in a row;
  - no run of 5+ identical 5-word phrases shared with an earlier script;
  - warnings for a phrase forming a catchphrase in the opening or closing, and for a track heard in the last 10
    videos.
- `trailer.py`: three Short layouts (stack, poster, under), rotated by identity. Retired for new videos on 2026-12-14: each video's one Short is its reel, which varies by the reel rules in cards/REEL_CARD.md.
- `UPLOAD.md` per video: a description in its own words, verified facts with sources and dates, a synthetic-voice
  note, a music credit, its own pinned question and replies.

## Rules for every build chat
- Find this topic's own angle and Act 2; no shared intro, outro or sign-off line between videos.
- Every number is checked in verify.py; credit the people behind the idea in the description.
- Never borrow another channel's framing or visuals (3Blue1Brown, Veritasium, Vsauce...).
- Altered/synthetic content: **No** (animated graphics, not realistic people or events).
- **End every description with the "HOW THIS VIDEO WAS MADE" block below** (decided 2026-12-13). It says plainly
  what the user does, what is made by the user, and where AI helps, so nobody can fairly call the channel "fully AI". Keep it
  true: if a video differs (stock or NASA photos, no verify.py, a human voice), change the matching bullet.
  ```
  HOW THIS VIDEO WAS MADE
  • My part: I choose the topic, check the facts against the sources above, review and approve the script, and review every scene before it goes out.
  • Visuals: every animation is made by me for this video. No AI-generated images or video.
  • Maths: every number on screen is calculated and double-checked before it's animated.
  • Where AI helps: drafting the script and assisting with production, all reviewed by me. The narration is a synthetic voice.
  ```
  **When the video uses real photos or footage** (cards/VISUAL_CARD.md §9; decided 2026-12-14), add this bullet after
  "Visuals", naming the real sources: `• Real photos and footage: from NASA, NOAA and Pexels (for example), public
  domain or openly licensed, credited above. Never AI-made or AI-altered.` The credits themselves come from the
  video's `credits.json`.
  Reels (no narration) end with the short form: `Animation made by me, every number double-checked. No AI-generated
  images or video. AI assists with production; the idea, design and final check are mine.`
- Scripts pass `core/ai_phrases.py` (no stock "AI slop" phrasing; see cards/SCRIPT_CARD.md Language rules) and avoid
  the retired openings and sign-offs listed under "The satisfying ending" in cards/SCRIPT_CARD.md.
- **Viewer-facing text is first person** ("made by me", "my own calculation"), never "we", "our" or "the channel".
- **Pinned comments don't share a template** (audit 2026-12-13: 15 of 25 had been `Before …: what did you guess? 👇`
  and 6 more `Be honest: …`). Each one is about something only this topic has; rotate the form (challenge, the
  viewer's own life, which step convinced them, a *true* note about making it). Never invent a personal anecdote.
- **Thumbnail words vary in shape, not just content.** The shared Segoe type is the brand (cards/BUILD_CARD.md); the
  words aren't. 8 thumbnails open with "NOT …": a new one doesn't, unless no other hook works.
- **One video, one upload.** A re-voiced or re-cut version of a video (fourth_dimension / fourth_dimension_michael)
  replaces the old one; never upload both.
- **Long-form episodes** (`Longform_generator`, series "Deep Signal") follow the same rules: a hook in the
  episode's own words (not "By the end you'll know…"), named chapters (never "0:00 Intro"), credits for every
  photo used, the music credit, Altered/synthetic **No**, and an episode-specific pinned comment. Since 2026-12-13
  the `youtube.json` writers (`lf_studio.py write_youtube`, legacy `lf_render.py`) produce all of this, except the
  pinned comment: it says "WRITE BY HAND" until you write it (or until the script gives a `pinned_question`).

## Your part (the pipeline can't do these)
1. **Music:** 50 videos need about 25 more tracks in `music/`. YouTube Studio > Audio Library is safe for
   monetization; keep credits in UPLOAD.md.
2. **Cadence:** a full video every other day, its vertical Short on the day between. Go daily only while 5+
   finished videos are waiting. Never upload a batch at once.
3. **One Short per video: its reel** (since 2026-12-14; trailers are no longer made for new videos). Don't cut the same video into several Shorts.
4. **Be present:** pin the question from UPLOAD.md and reply to comments yourself in the first days.
5. **About section** (paste, edit freely; `channel/CHANNEL.md` has the full channel description built around it):
   > NUMBERSTRUCK turns the most surprising ideas in math and physics into animated stories. I pick every
   > topic, check every fact against real sources, and review every script and scene before it goes out. Every
   > animation is made by me from scratch for its topic (no AI-generated images or video), and every number is
   > double-checked before it's animated. AI helps me draft scripts and assists with production; the narration
   > is a synthetic voice. New video every other day.
