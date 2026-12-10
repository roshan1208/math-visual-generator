# Handover: Deep Signal long-form batch (state as of 2026-12-05)

## Goal
Five finished episodes in the "Deep Signal" series. Each must be fact-checked, monetisation-safe and wear its own
visual look. Delivered earlier and not to be touched: Voyager 1 (EP1) and the DSN antenna (EP2).

## Episode state (all folders are under `output/`)
| Episode | Folder | State |
|---|---|---|
| Hubble | `hubble-s-flawed-mirror-how-a-2-micron-mistake-nearly-ended` | Rendered in the OLD classic look. Re-render it with its new look; before that, rename the current `final.mp4` to `final_classic.mp4`. |
| Pale Blue Dot | `the-pale-blue-dot-why-nasa-almost-never-took-the-most` | Media and timeline ready. Not rendered. |
| Pioneer 10 | `pioneer-10-s-last-signal-and-the-pioneer-anomaly-the` | Media and timeline ready. Not rendered. |
| Golden Record | `the-voyager-golden-record-what-humanity-chose-to-tell` | Media and timeline ready. Not rendered. |
| New Horizons | `new-horizons-and-pluto-the-spacecraft-that-went-silent-ten` | Media and timeline ready. Not rendered. |

- All five scripts are already fact-checked.
- Each episode's look is fixed in `work/look.json`, and the history is in `library/looks.json`.
- Rendering rebuilds the timeline with the look. Directing and media come from cache, so no re-download happens.

## Render one episode (about 1 h of GPU time; keep the laptop awake)
```
python -c "import yaml;from pathlib import Path;from reel_generator import lf_studio as S;r=Path('output/<folder>');S.render(r/'script.json',yaml.safe_load(open('config.yaml',encoding='utf-8')),r)"
```
Run these one at a time, never in parallel: they share the GPU.

## After each render
1. QA every chunk with `reel_generator/lf_qa.py`: wrong-person or wrong-mission media, text overflow, layout.
2. Fix problems by patching `work/media2.json` or `work/directing2.json`, then re-render. Only the changed chunks
   re-render.
3. Check the thumbnails: no real faces, and the background matches the topic.
4. Confirm `UPLOAD.md` exists. On YouTube, always set "altered or synthetic content" = YES (AI voice).

## Recent changes (already built and tested)
- **Per-episode looks:** `reel_generator/lf_look.py`, plus the studio's `applyLook`. Switch off with
  `longform.looks: false` in `config.yaml`.
- **Cheaper LLM calls:** `longform.run_claude` runs lean `claude -p` calls with a model tier per step, set in
  `config.yaml` under `longform.llm`.
  - Opus 5.5 writes the scripts. Sonnet 5.5 handles structured steps. Haiku 5.5 handles vision.
  - Opus 5.5 needs Claude CLI 2.1.280+ (`claude update`). On an older CLI it falls back to Opus 5 automatically.
- **Look QA without rendering video:** scratchpad `looktest.py` plus `studio/tools/looksheet.mjs`.

## Rules
- Ask before modifying finished videos or production folders.
- Kill only specific process trees, never broad kills.
- Quality over cost, but every LLM call goes through `run_claude`.
