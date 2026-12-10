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
- `trailer.py`: three Short layouts (stack, poster, under) with different end cards, rotated by identity.
- `UPLOAD.md` per video: a description in its own words, verified facts with sources and dates, a synthetic-voice
  note, a music credit, its own pinned question and replies.

## Rules for every build chat
- Find this topic's own angle and Act 2; no shared intro, outro or sign-off line between videos.
- Every number is checked in verify.py; credit the people behind the idea in the description.
- Never borrow another channel's framing or visuals (3Blue1Brown, Veritasium, Vsauce...).
- Altered/synthetic content: **No** (animated graphics, not realistic people or events). Keep the
  "Narrated with a synthetic voice" line in the description.

## Your part (the pipeline can't do these)
1. **Music:** 50 videos need about 25 more tracks in `music/`. YouTube Studio > Audio Library is safe for
   monetization; keep credits in UPLOAD.md.
2. **Cadence:** a full video every other day, its vertical Short on the day between. Go daily only while 5+
   finished videos are waiting. Never upload a batch at once.
3. **One Short per video** (its trailer). Don't cut the same video into several Shorts.
4. **Be present:** pin the question from UPLOAD.md and reply to comments yourself in the first days.
5. **About section** (paste, edit freely):
   > NUMBERSTRUCK turns the most surprising ideas in math and physics into animated stories. Every script is
   > researched and reviewed before it's made, every number is checked in code before it's animated, and every
   > animation is built from scratch for its topic. Narration uses a synthetic voice. New video every other day.
