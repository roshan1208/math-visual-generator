---
name: poetry-pipeline
description: "Poetry_generator (pipeline #2) — Hindi poetry shorts; key decisions and hard-won gotchas"
metadata: 
  node_type: memory
  type: project
  originSessionId: e40819a9-5320-4dc5-8f0a-7951376bb965
  modified: 2026-08-19T17:56:01.670Z
---

Second pipeline `Poetry_generator/` (2026-08-18), cloned from Reel_generator and specialized for classical Hindi poetry. Related: [[shorts-factory-platform-decisions]].

Decisions (user-confirmed): ONLY public-domain poets (Kabir, Rahim, Meera Bai, Tulsidas, Ghalib) — modern poets (Gulzar, Bachchan) are copyrighted in India (life+60y). Presentation = Devanagari verse hero + one-line English essence. Entry: `poetry.bat` / `poetry.py` (sets PYTHONIOENCODING=utf-8 — Windows console is cp1252 and crashes printing Devanagari).

Stack facts:
- Kokoro speaks Hindi natively: voices hf_alpha/hf_beta (female, used), hm_omega/hm_psi, lang="hi". Poetry rate 0.85-0.96 (ScriptStyle bounds ge=0.8 le=1.05 — the tech pipeline's ge=0.95 would reject poetry rates).
- Fonts: Rozha One (display Devanagari hero text) + Mukta-Bold (captions/meanings), both OFL from google/fonts (static files exist; Noto Sans Devanagari only ships variable). Montserrat REMOVED from poetry assets — alphabetically it would win the caption-font glob and render tofu.
- **whisper-base transcribes Hindi speech in URDU/ARABIC script even with language="hi" forced** → poetry captions NEVER use whisper; they use canonical narration text spread across measured per-scene durations (also guarantees exact verse quotes). All three pipelines now force whisper language from config (auto-detect is unsafe).
- Templates: theme_hook, verse_reveal (workhorse), poet_card, diya_glow, petal_fall, moon_night, ink_reveal, word_soul, cta_follow. Warm ambient pool: fireflies+gold frame always; wash/petals/embers/bokeh/stars/mandala/diya-glow drawn 4-6 by seed. Palette: plum-charcoal bg #160B10, gold #F4B942, terracotta #E2725B.
- slugify in poetry keeps Devanagari (\w+UNICODE) — ASCII-only slugify collapsed Hindi titles to "untitled".
- First video verified end-to-end (Kabir, ahankar theme). Photo-kicker font fix (glob instead of hardcoded Montserrat) applies to renders after 2026-08-18.
- assets/music is EMPTY — user must add Indian instrumental (bansuri/sitar/santoor) mp3s.
- Voice v2 (user: kokoro Hindi "very robotic"): provider "edge" = Microsoft edge-tts, voice hi-IN-SwaraNeural (male alt: hi-IN-MadhurNeural) — free, no key, needs network + truststore; kokoro is the offline fallback. Verse scenes recite LINE-BY-LINE: split at danda/newline, 0.6s pauses between misras, rate -6% and pitch -6Hz vs connective lines; per-line segments recorded in voice_timing.json and captions sync to them.
- Mehfil format (user: "tell the poetry, don't explain it"): prompt requires 60-70% of narration = the verses themselves, max ONE meaning beat, shers numbered via kickers (पहला शेर...). Scene-change SFX REMOVED for poetry (only soft riser + closing chime; flash opacity 0.06) — user found whoosh/thump annoying here.
- John Elia video = private test only (copyright until ~2052); channel-safe equivalents with same melancholy register: Mir Taqi Mir, Ghalib.
- **HINDI ON HOLD (2026-08-18):** user judged Madhur/Swara/kokoro all "not poetry worthy — no feeling"; free Hindi TTS ceiling reached. Folder renamed... actually COPIED to `Hindi_poetry_genertor_WIP` (user's exact spelling); original `Poetry_generator/` was file-locked and the user must delete it manually. Revive path: ElevenLabs key or user's own recitation.
- **v2 archival edition (2026-08-19): `English_poetry_generator_v2/`** — adds `archival.py`: real poet portraits (Wikidata P18 → Commons, 5/5 poets tested) and original manuscript/book pages (Commons search, fallback chain: poem manuscript → poet manuscript → first-edition title page → None). poet_card scene becomes a framed real portrait with engraved name/era; first verse_reveal gets the manuscript page (archival=True light grade so ink stays readable). Cached in assets/archival/; credits file → "Art: Wikimedia Commons (public domain)" auto-appended to social captions. English voice LOCKED to kokoro af_nicole only (user chose it over Edge for poetry). `_call_claude_code` now catches TimeoutExpired (a timed-out claude -p killed a run once). v1 kept as the pre-archival working version; user runs batches from their own terminal.
- **English pipeline (2026-08-18): `English_poetry_generator/`**, entry `poem.bat`/`poem.py`, package still named poetry_generator. PD poets menu: Dickinson, Poe, Keats, Shelley, Blake, Whitman, Wordsworth, Yeats (+Victorian Rumi translations); prompt forbids poets who died after 1940. Voices: en-GB-SoniaNeural / en-US-AriaNeural (edge). Fonts: Libre Baskerville Bold+Italic — google/fonts GitHub 404s for it; fetched via legacy fonts.googleapis.com/css API (no UA → direct TTF urls). Dark-academia palette (bg #14110C, gold #D4B483, sage #8A9B6E), diya_glow renamed candle_glow, recitation splitter also breaks at .!?;: for English. First video (Dickinson "Hope") verified — quality strong. Bespoke-code font instruction must say Libre Baskerville (was Mukta → Pango Sans fallback in video 1's bespoke scene, fixed).
