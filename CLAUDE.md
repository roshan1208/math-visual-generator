# shorts-factory

Automated pipeline that turns a niche/config into a finished YouTube Short:
script → voiceover → captions → visuals → assembled video → (optional) publish.

**Primary entry point — the drop-folder queue:** create a folder inside
`videos/` named after your idea (optionally drop a music file and/or an
`idea.txt` or full `script.json` inside), then run `make_short` with no
arguments (= `python run.py --mode live --queue`). Every pending folder is
produced into itself (script.json, final.mp4, social_caption.txt, ...);
folders that already contain `final.mp4` are skipped. A music file inside a
job folder overrides `assets/music/` for that video only.

Single-video alternatives: `make_short "your video idea"` (or
`python run.py --mode live --idea "..."`) — the script is written headlessly
by the Claude Code CLI (`claude -p`) using the user's existing sign-in, no
API key; `--script path/to/script.json` renders a pre-written script; with
neither flag, the script comes from the template (dry-run) or fal (`live`,
needs `FAL_KEY`).

## Architecture

`run.py` is the CLI entry point. It reads `config.yaml`, then calls the
`pipeline/` modules in sequence:

1. **`pipeline/script_gen.py`** — generates the short's script/hook/beats from
   `config.yaml`'s `niche` block, using `model.script_model`.
2. **`pipeline/voice.py`** — turns the script into a voiceover audio file using
   `config.yaml`'s `voice` block.
3. **`pipeline/captions.py`** — generates timed caption/subtitle data from the
   script + voiceover audio (word-level timestamps).
4. **`pipeline/visuals.py`** — produces one visual per scene. Scenes with an
   `animation` field (template + params from the kit in
   **`pipeline/animations.py`**) are rendered locally with Manim — free,
   offline, deterministic, identical in dry-run and live. Scenes without one
   (or whose render fails) fall back to a static image per the dry-run/live
   contract below. Animations render at the scene's *measured* narration
   duration from `voice_timing.json`, not the script's estimate.
5. **`pipeline/assemble.py`** — composites voiceover + captions + visuals (+
   background music from `assets/music/`) into a final vertical video in
   `output/`.
6. **`pipeline/publish.py`** — uploads the assembled video to YouTube using
   `YOUTUBE_CLIENT_SECRET_FILE`. Only invoked when `--publish` is passed.

Each module should expose plain functions (not classes) that take explicit
arguments (config dict, script text, paths, etc.) and return data or file
paths — no hidden global state, no module-level side effects on import.

## Dry-run vs. live design

The pipeline must always be runnable **without any API keys** via
`pipeline.mode: dry-run` in `config.yaml` (or `--mode dry-run`). This is the
default mode and is what CI / local dev without secrets should use.

- **`pipeline/visuals.py` is the key module for this contract.** In dry-run
  mode it must not call any external API. Instead, for each scene it:
  - writes a placeholder visual (e.g. a solid-color or simple generated
    image/frame) to `output/<run_id>/visuals/scene_XX.png`, and
  - writes a `scene_prompts.json` file to `output/<run_id>/scene_prompts.json`
    containing the prompt(s) that *would* have been sent to the image/video
    model for each scene (scene index, prompt text, style modifiers, aspect
    ratio).
  - `scene_prompts.json` is the hand-off artifact: in live mode the same
    prompts are sent to the real model (`fal`, per `model.image_model`); in
    dry-run mode they're just recorded for inspection/iteration on prompt
    quality without spending API credits.
- In **live mode**, `visuals.py` reads `FAL_KEY` from the environment (via
  `.env`, see `.env.example`) and calls the configured `model.image_model`
  provider, using the same scene-prompt structure it would have written in
  dry-run mode. Scenes may also declare a `photo_query`; when
  `PEXELS_API_KEY` is set (optional, free), live mode fetches a real stock
  photo instead, with the animation/image as fallback.
- Other modules (`voice.py`, `publish.py`) follow the same contract: dry-run
  produces a clearly-labeled placeholder/no-op and logs what it would have
  done; live mode requires the corresponding key (`FAL_KEY` for voice with
  `voice.provider: fal`, `YOUTUBE_CLIENT_SECRET_FILE` for publish) and
  performs the real call.
- **Exception — local TTS:** `voice.provider: kokoro` uses the free, local
  Kokoro-82M model (kokoro-onnx) and produces a *real* voiceover in both
  modes — no API key involved. Its ~115MB model files auto-download once
  (from GitHub Releases, not HuggingFace, which is blocked on some managed
  networks) into `models/kokoro/`. If kokoro isn't installed or the download
  fails, dry-run falls back to the silent placeholder instead of erroring,
  preserving the zero-setup contract; live mode raises.
- Never require an API key to import a module or to run `run.py --mode
  dry-run` end-to-end.
- Before running `--mode live`, replace the `"default"` placeholders in
  `config.yaml` (`voice.voice_id`, `model.script_model`, `model.image_model`)
  with real fal model/voice IDs (e.g. `anthropic/claude-sonnet-4` via
  `fal-ai/any-llm` for scripts, a FLUX endpoint id for images). Live captions
  render faster-whisper's transcription of the voiceover, which can misspell
  niche terms — known V1 limitation.

## Coding conventions

- Python 3.10+. Keep functions small and pure where possible; isolate all
  network/API calls behind a single function per module (e.g.
  `generate_visual(...)`) so dry-run/live branching stays in one place.
- Config is the single source of truth: read values from the parsed
  `config.yaml`, don't hardcode niche/style/voice values in pipeline code.
- Secrets only via environment variables loaded from `.env`
  (`python-dotenv`) — never read `FAL_KEY` or `YOUTUBE_CLIENT_SECRET_FILE`
  from `config.yaml` or commit them.
- Prefer `pathlib.Path` over string paths; write outputs under
  `output/<run_id>/...` so runs don't clobber each other.
- No premature abstraction — these modules are currently empty stubs; add
  only the functions needed for the dry-run path first, then extend for live
  providers.
- Comments only where behavior is non-obvious (e.g. why dry-run writes
  `scene_prompts.json`); don't narrate what the code already says.
