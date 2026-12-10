# Premium Reel Generator 2.0

An end-to-end 9:16 reel pipeline for YouTube Shorts and Instagram Reels:

**idea → Claude script and shot plan → editorial review → voice → measured timing rewrite → captions → visuals → composition → audio mastering → QC → human approval → publish**

The default script provider uses the operator's authenticated **Claude Code** CLI. Open/local components handle voice, alignment, motion graphics, optional image generation, stock ranking, sound design, encoding, and QC.

This release is intentionally production-gated. It does not execute model-written code, does not package credentials, does not publish publicly by default, and does not allow a non-private upload without a completed approval record.

## What changed from the prototype

- Claude Code is used for three controlled editorial jobs:
  1. structured script and shot-plan generation;
  2. senior-editor red-team and rewrite;
  3. one post-TTS rewrite when the measured hook or total runtime misses target.
- Supported Claude Code versions receive a Pydantic-generated JSON Schema through `--json-schema`. The pipeline still validates every result locally.
- Claude runs in an empty temporary directory with built-in tools disabled, all tools denied, browser integration disabled, slash commands disabled, safe mode enabled, and session persistence disabled.
- The former model-generated `custom_manim` Python path is migration-only and discarded. It is never rendered or executed.
- Bespoke motion uses a closed JSON scene language with whitelisted objects, coordinates, colors, and timeline actions.
- Captions preserve the authoritative narration text; speech recognition is used only to estimate timing.
- The compositor is single-pass rather than one full-screen MoviePy layer per highlighted word.
- FFmpeg performs final audio mixing, ducking, loudness normalization, exact trimming, AAC encoding, and muxing.
- Automated QC checks format, duration, A/V sync, loudness, peak, captions, metadata, rights, and claims-review status.
- YouTube uploads are private by default. `unlisted` and `public` require `approval.json`.
- Every selected/generated asset is recorded in `asset_manifest.json` with source, creator, license, retrieval time, and hash when applicable.
- Releases are source-only, secret-scanned, and built from an explicit allowlist. No font, music, video, model, OAuth, or `.env` binaries are packaged.

## Claude Code safety boundary

`reel_generator/claude_cli.py` invokes Claude approximately as follows:

```text
claude -p
  --output-format json
  --json-schema <generated schema>
  --max-turns 1
  --tools ""
  --allowedTools "StructuredOutput"
  --disable-slash-commands
  --safe-mode
  --no-chrome
  --no-session-persistence
  --model sonnet
```

The prompt is sent on standard input, not placed on the command line. The subprocess receives only runtime/login variables required by Claude Code; application credentials such as Pexels, Fal, YouTube, OpenAI, and Anthropic API keys are removed. A narrowly scoped `CLAUDE_CODE_OAUTH_TOKEN` is retained when a controlled headless runner uses it.

`model_audit.jsonl` records timestamp, purpose, model/session metadata, cost when reported, and prompt/response hashes. It does **not** store prompt or response content.

Official Claude Code setup and CLI references:

- https://code.claude.com/docs/en/getting-started
- https://code.claude.com/docs/en/cli-usage

## Runtime stack

| Stage | Default | Optional/free-local alternative |
|---|---|---|
| Script and editorial passes | Authenticated Claude Code CLI | Ollama with `qwen3:8b` |
| Voice | Kokoro ONNX (`af_heart`) | Edge TTS or hosted Fal adapter |
| Word timing | faster-whisper observations aligned back to known text | deterministic scene spacing in dry-run |
| Stock | Pexels when a key and `photo_query` are present | generated/local procedural visual |
| Stock ranking | local heuristic | SigLIP 2 with ML extras |
| Motion graphics | trusted Manim templates and safe Hero JSON DSL | deterministic placeholder |
| Generated stills | local Diffusers + FLUX.1-schnell | hosted Fal adapter |
| Sound | procedural SFX + optional licensed music | voice + SFX only |
| Master/QC | FFmpeg/ffprobe | — |
| Publish | YouTube Data API | local master only |

“Free/local” describes the runtime option, not a blanket commercial-rights statement. Review every model, stock source, font, music file, and generated output under the terms that apply to your organization and territory.

## Prerequisites

Use **CPython 3.11**. The project metadata supports Python 3.11 through 3.12, but the Docker and CI reference environment is 3.11.

Required system tools:

- FFmpeg and ffprobe;
- Cairo/Pango/pkg-config for Manim;
- libsndfile;
- at least one installed bold system font, unless a licensed custom font is configured.

Ubuntu/Debian example:

```bash
sudo apt-get update
sudo apt-get install -y \
  build-essential ffmpeg fonts-dejavu-core \
  libcairo2-dev libpango1.0-dev pkg-config libsndfile1
```

macOS example:

```bash
brew install ffmpeg cairo pango pkg-config libsndfile
```

On Windows, install Python 3.11 and FFmpeg, then ensure `python`, `ffmpeg`, and `ffprobe` are on `PATH`. Manim's platform-specific dependencies must also be present.

## Install Claude Code and authenticate

Use the current command from Anthropic's official setup page. At the time this release was prepared, the documented native installers were:

macOS/Linux:

```bash
curl -fsSL https://claude.ai/install.sh | bash
```

Windows PowerShell:

```powershell
irm https://claude.ai/install.ps1 | iex
```

The npm installer is also supported by Anthropic:

```bash
npm install -g @anthropic-ai/claude-code
```

Then authenticate and verify the login:

```bash
claude auth login
claude auth status
```

Update an older CLI before using structured output:

```bash
claude update
```

The adapter automatically drops back to local Pydantic validation when an older CLI does not recognize `--json-schema`.

## Install the Python project

Linux/macOS:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
cp .env.example .env
```

Windows PowerShell:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Optional local ML visual stack:

```bash
# Install the PyTorch wheel appropriate for your CPU/CUDA environment first.
python -m pip install -r requirements-ml.txt
```

Optional hosted Fal adapters:

```bash
python -m pip install -r requirements-hosted.txt
```

The main requirements are pinned. `Pillow==11.3.0` is intentional because MoviePy 2.2.1 requires Pillow below version 12.

## Configure secrets

Only place secrets in a local `.env` file or your secret manager:

```dotenv
PEXELS_API_KEY=
FAL_KEY=
YOUTUBE_CLIENT_SECRET_FILE=
YOUTUBE_TOKEN_FILE=
```

The repository contains only `.env.example`. `.env`, OAuth client files, token caches, models, media, fonts, and generated outputs are ignored and excluded from release archives.

## Readiness check

Dry-run readiness needs only the core renderer and FFmpeg toolchain:

```bash
python reel.py --doctor --dry-run
```

Live readiness checks the configured Claude, voice, and alignment providers:

```bash
python reel.py --doctor
```

A live Claude configuration is considered ready only when the CLI is installed and `claude auth status` succeeds.

## Generate one reel

```bash
python reel.py "Why AI image models struggle with exact text"
```

On Windows:

```powershell
.\reel.bat "Why AI image models struggle with exact text"
```

The default flow runs Claude script generation, Claude editorial review, TTS, the measured timing gate, visuals, mastering, QC, and local export. Publishing is not automatic.

Useful variants:

```bash
# Render an already validated script.
python reel.py --script path/to/script.json

# Network/model-free renderer and QC test with deterministic placeholders.
python reel.py --dry-run

# Skip the second Claude editorial pass.
python reel.py "idea" --skip-editorial-pass

# Keep the first TTS result even if it misses timing.
python reel.py "idea" --skip-timing-rewrite

# Upload only after successful QC; default privacy remains private.
python reel.py "idea" --publish
```

## Queue mode

Create one folder per pending video under `videos/`, then run without an idea:

```text
videos/
  why-ai-cant-draw-hands/
    idea.txt              optional longer brief
    script.json           optional manual script; skips generation
    licensed-bed.mp3      optional
    licensed-bed.mp3.license.json
```

```bash
python reel.py
```

Each job is isolated. One failure is recorded in `videos/batch_failures.json` and does not stop later jobs. A folder is skipped only when both `final.mp4` and a passing `qc_report.json` exist.

## Output package per reel

A completed run directory can contain:

```text
output/<slug>/
  script.json
  model_audit.jsonl
  editorial_review.json
  revisions/
  voice.wav
  voice_timing.json
  captions.json
  scene_prompts.json
  visuals/
  asset_manifest.json
  credits.md
  sfx.wav
  final.mp4
  social_caption.txt
  qc_report.json
  approval_template.json
```

Set `pipeline.keep_intermediates: true` to retain `visual_master.mp4` and `audio_premaster.wav` for diagnostics.

## Human approval and publishing

A private YouTube upload may proceed after QC when `--publish` is used. An unlisted or public upload additionally requires a human-created `approval.json` in the reel's output directory.

Start from `approval_template.json` and complete every release gate:

```json
{
  "approved": true,
  "reviewer": "Responsible editor name",
  "reviewed_at_utc": "2026-08-21T12:00:00Z",
  "release_privacy": "public",
  "facts_verified": true,
  "rights_verified": true,
  "visual_qc_passed": true,
  "audio_qc_passed": true,
  "notes": "Sources, rights and final master reviewed."
}
```

Then publish the already-rendered job through the normal run/queue command with the matching privacy setting:

```bash
python reel.py --publish --privacy public
```

The pipeline blocks the upload when:

- QC is absent or failing;
- metadata exceeds platform limits;
- requested privacy differs from the approval;
- facts, rights, visual QC, or audio QC are not explicitly approved;
- reviewer name or timezone-aware review timestamp is missing.

The YouTube OAuth token cache defaults to the user's configuration directory rather than the project. Override it with `YOUTUBE_TOKEN_FILE` when needed.

## Asset rights and provenance

### Music

No music is bundled. A track is used only when a license sidecar exists. For `bed.mp3`, create `bed.mp3.license.json` or `bed.license.json`:

```json
{
  "title": "Track title",
  "creator": "Creator or library",
  "creator_url": "https://source.example/creator",
  "source_url": "https://source.example/track",
  "license_name": "Exact license or purchase grant",
  "license_url": "https://source.example/license",
  "acquired_at_utc": "2026-08-21T00:00:00Z",
  "notes": "Invoice, account, attribution, territory and platform restrictions"
}
```

A track without a valid sidecar is skipped.

### Fonts

No font binary is bundled. Leave `captions.font_path` empty to use an installed system font, or point it to a font your organization has cleared for commercial use.

### Stock and generated visuals

Pexels assets retain photo ID, creator, creator page, source page, query, retrieval date, dimensions, ranking method, license URL, and local hash. Generated images retain provider, model, prompt, license metadata, and hash. Final responsibility for suitability, releases, trademarks, model terms, and platform policy remains with the approving editor.

## Local/open alternatives

### Ollama + Qwen3 fallback

Install Ollama separately, then pull the configured model:

```bash
ollama pull qwen3:8b
```

Enable fallback in `config.yaml`:

```yaml
model:
  script_provider: "claude"
  fallback_script_provider: "ollama"
  ollama_url: "http://127.0.0.1:11434"
  ollama_model: "qwen3:8b"
```

To use Ollama as the primary provider, set `script_provider: "ollama"`. Claude-specific editorial and timing passes run only when Claude Code is enabled and available.

### Local FLUX and SigLIP

After installing `requirements-ml.txt`:

```yaml
model:
  image_provider: "diffusers"
  image_model: "black-forest-labs/FLUX.1-schnell"

visuals:
  stock_ranking: "siglip"
  siglip_model: "google/siglip2-base-patch16-384"
```

These models can require substantial memory and initial downloads. Trusted Manim templates, safe Hero JSON scenes, and Pexels remain the preferred low-cost paths for most scenes.

## Main configuration controls

`config.yaml` contains:

- niche, audience, tone, and editorial rules;
- Claude model, retries, structured output, editorial pass, and timing rewrite;
- local/hosted provider selection;
- target runtime, hook limits, word budgets, and pacing gates;
- palette, resolution, caption safe area, font-size floor, and transition intensity;
- voice, pauses, music/SFX balance, loudness, and true-peak target;
- stock candidate count, ranking, smart crop, and generated-image model;
- rights policy, publish privacy, approval policy, and QC tolerances.

Per-video style decisions from the validated script can override accent colors, voice ID, and speaking rate without mutating the base configuration.

## Docker

Build and run the source image:

```bash
docker build -t premium-reel-generator .
docker run --rm premium-reel-generator
```

The default container command runs the dry-run readiness check. Claude Code is intentionally not bundled into this source image. For a controlled containerized production runner, install the current Claude Code CLI in that runner and provide its authentication through your organization's normal secret/auth mechanism. Do not bake credentials into the image. A simpler local-container option is to configure Ollama as the script provider and connect it through an explicitly controlled network path.

## Tests and release packaging

```bash
# Unit/security tests.
python -m pytest

# Reduced-resolution, network-free, complete pipeline render plus QC.
python scripts/smoke_test.py

# Source secret scan.
python scripts/scan_secrets.py .

# Source-only release archive with a SHA-256 manifest.
python scripts/package_release.py \
  --output ../premium-reel-generator-v2.0.0.zip
```

CI performs dependency installation, secret scanning, compilation, unit tests, the end-to-end dry-run smoke test, `pip check`, and a release-packaging smoke test.

## Troubleshooting

### `claude` is missing or not authenticated

```bash
claude auth login
claude auth status
claude doctor
```

Then rerun:

```bash
python reel.py --doctor
```

### Claude rejects `--json-schema`

Run `claude update`. The adapter will also retry without that flag and rely on local Pydantic validation when it detects an older CLI.

### Kokoro fails on first use

Kokoro model assets are downloaded once into `models/kokoro/`. Verify network access for the first run and write access to that directory. Models are ignored by Git and excluded from releases.

### Manim is unavailable

The renderer falls back to a local image path, but the doctor reports Manim as optional. Install the required Cairo/Pango platform dependencies to restore trusted templates and safe Hero JSON motion scenes.

### No Pexels visual appears

Set `PEXELS_API_KEY` in `.env`. A scene also needs a concrete `photo_query`. When stock retrieval or ranking fails, the pipeline uses the next local visual option.

### Public upload is blocked

Inspect `qc_report.json`, complete `approval_template.json` as `approval.json`, verify the approved privacy matches the command, then rerun with `--publish --privacy ...`.

### QC reports loudness failure

A real/live render treats loudness as blocking. Inspect `audio_premaster.wav` by enabling `keep_intermediates`, check the voice/music source levels, and rerender. A silent dry-run reports integrated loudness only as a warning because it does not contain production narration.

## Production responsibility

Automated generation and QC reduce routine errors but do not replace editorial judgment. Before non-private release, a human should verify every factual claim, inspect every selected/generated visual, confirm music/font/stock/model rights, listen on speakers and headphones, review caption placement on the target platform, and approve the exact final master.
