---
name: youtube-api-report
description: Read-only YouTube API report for NUMBERSTRUCK (channel/yt_report.py): how to run, gotchas (wrong channel, SUBSCRIBER = browse)
metadata:
  type: reference
---
`python Math_visual_generator/channel/yt_report.py [--since YYYY-MM-DD]` → `Math_visual_generator/channel/yt_reports/<date>.md/.json`. Set up 2026-12-27.
- OAuth client: `secrets/client_secret_yt_analytics.json` (Desktop app, Google Cloud project in Testing mode; the channel owner's email is a test user). Token: `channel/.yt_analytics_token.json`. Both gitignored. Read-only scopes.
- The user's Google login owns two channels; the default is an old AI-facts channel. The script forces account choice and refuses any channel whose title lacks "number". Testing-mode tokens expire ~7 days: rerun and pick NUMBERSTRUCK at sign-in.
- API source SUBSCRIBER = Studio "Browse features" (mapped to "browse"). Analytics lag 1–3 days. No impressions/CTR or Shorts stayed-vs-swiped via API: ask the user for Studio screenshots for those.
- Use it before advising on posting/scheduling: on 2026-12-27 REEL_STATUS was stale and most "ready" reels were already posted. Related: [[channel-data-log]], [[shorts-week-data]]
