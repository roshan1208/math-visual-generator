---
name: gita-pipeline
description: "Gita_generator (pipeline #4) — Bhagavad Gita shloka explainers in English; key decisions and gotchas"
metadata: 
  node_type: memory
  type: project
  originSessionId: e40819a9-5320-4dc5-8f0a-7951376bb965
  modified: 2026-08-20T06:54:14.080Z
---

`Gita_generator/` (2026-08-19/20), cloned from English_poetry_generator_v2, package `gita_generator`, entry `gita.bat`/`gita.py`. Related: [[poetry-pipeline]], [[shorts-factory-platform-decisions]].

User decisions: **Sanskrit is ON-SCREEN ONLY** (shloka_reveal template: Devanagari + transliteration + chapter.verse ref) — narration is ENGLISH ONLY via locked af_nicole (avoids the "not poetry worthy" Hindi TTS entirely). "No compromise on audio and visual."

Key facts:
- Copyright: Sanskrit original is ancient/PD; **published English translations are copyrighted (Prabhupada/Easwaran/Mascaró)** — prompt hard-requires ORIGINAL plain-English paraphrase, never quoted translations.
- Archival (verified on Commons): 16th-c. palm-leaf Gita manuscripts, 1800 CE copies, 19th-c. illustrated Gita, Raja Ravi Varma Krishna paintings (PD). gita_card scene → Krishna painting with भगवद्गीता engraved; first shloka scene → **shloka text baked OVER the manuscript photo** (`_save_shloka_on_page`: readability panel + auto-fit font size loop — fixed 84px overflowed long shloka lines).
- Font gotcha (recurring): any PIL text that may contain Devanagari MUST use RozhaOne/Mukta explicitly — `sorted(fonts)[0]` picks LibreBaskerville → tofu boxes (bit us in _save_branded_portrait engraving).
- Palette: midnight blue #0D1220 + saffron #F2A143/gold; duos: saffron-gold, peacock-gold, moonsilver, marigold-crimson, sandalwood. Trilingual font stack: Rozha One (shloka), Mukta (translit), Libre Baskerville (English/captions).
- Templates: shloka_reveal (new), gita_card/diya_glow aliases to poet_card/candle_glow builders. Formats: verse-of-the-day, life-problem, concept, story-moment.
- First video verified: gita-2-47 (51.4s) — Ravi Varma card, shloka-on-manuscript, EFFORT/OUTCOME bespoke scene.
- assets/music empty — user should add bansuri/tanpura instrumentals.
