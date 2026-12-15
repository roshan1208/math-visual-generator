# START_HERE (build chats read this first)

**Read:** your workflow's card in `videos/cards/` (BUILD_CARD for a long video, REEL_CARD for a reel; they point to SCRIPT_CARD and VISUAL_CARD), your own `videos/<name>/` files (script.json, scene.py, verify.py, identity.json, NOTES.md), and memory. Grep `core/BASE_API.md`, `SERIES.md`, `IDEAS_NEXT15.md`, `REELS_PLANS.md` for your video's rows only.

**New-video flow:** a video is a spec (`core/SPEC.md`: script.json + shots.json), built from `core/SHOT_LIBRARY.md` templates and a `core/looks/` preset; stills approved first; `core/preflight.py` clean before the user sees anything. Model per chat: `cards/MODEL_GUIDE.md`.

**Do not open:** `videos/archive/` (old whole guides), other videos' NOTES.md, `CHANNEL_NOTES.md`, `COST_LEDGER.md`, or whole big docs. Everything you read is re-sent every turn.

**Cost:** one stage per fresh chat (BUILD_CARD "Three chats per video"); fixes go to `FIX_QUEUE.md`, never their own chat; `/effort high` only for script, scenes and 3D; look at contact sheets, not full frames. `python core/cost_report.py` refreshes `videos/COST_LEDGER.md`.
