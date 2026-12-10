---
name: shorts-hooks-retention
description: Hook, pacing and retention rules for writing or reviewing shorts-factory script.json scripts. Use whenever the user asks to write, tighten, punch up or critique a script, hook, narration, title, description or hashtags, or asks why viewers drop off or how to improve watch time.
---

# Hooks & retention

`script.json` fields: `title`, `hook_text`, `scenes[]` (`narration_text`, `visual_prompt`, `duration_seconds`, `animation`, `photo_query`), `youtube_title`, `youtube_description`, `hashtags`, `style`.

## Hook (first 2–3s decide retention)
- Scene 1 narration states the surprising claim or open loop immediately; no greeting, no "in this video".
- `hook_text` ≤6 words, concrete and specific ("It remembers zero of your messages"), not generic.
- Scene 1 animation should be high-motion (`hook_text`, `counter_scale`).

## Pacing
- Total 30–45s; 7–10 scenes of 3–6s; a visual change at least every ~4s.
- ~2.5 words/second narration; short sentences (≤14 words); one idea per scene.
- Escalate: claim → why it's surprising → evidence/number → implication → payoff. Withhold the payoff until the later scenes.
- Vary templates; don't repeat the same one back-to-back.

## Ending
- Last scene lands the payoff, then a light `cta_follow`. End so it loops cleanly into the hook (a Shorts replay boosts retention).

## Metadata
- `youtube_title` ≤60 chars, curiosity + keyword; 3–5 hashtags incl. #Shorts; description 1–2 lines + keywords.
- Facts must be accurate; hedge uncertain stats rather than invent numbers. Original wording only for quoted/PD material.

## Review pass
Report: hook strength, longest sentence, slowest scene, any repeated template, weakest payoff — then give edited JSON fields, not a rewrite of the whole file.
