# Changelog

## 2.0.0 — 2026-08-21

### Security

- Removed packaged `.env` credentials and added an empty `.env.example`.
- Replaced unrestricted execution of model-written Python with a closed, validated Hero JSON motion language.
- Kept legacy `custom_manim` only as a discarded migration field; it is excluded from Claude output schemas and saved scripts.
- Added a hardened Claude Code adapter that runs in an empty temporary directory with tools, browser integration, commands, customizations, and session persistence disabled.
- Scrubbed application secrets from the Claude subprocess environment while retaining only required runtime/login variables.
- Added source secret scanning, an explicit release allowlist, forbidden binary checks, and a SHA-256 release manifest.
- Moved YouTube token caching outside the project and changed upload privacy to private by default.

### Claude/editorial workflow

- Made authenticated Claude Code the default script provider.
- Added Claude Code structured output using Pydantic-generated JSON Schema, with safe fallback for older CLIs.
- Added a senior-editor audit/rewrite pass with a stored scorecard.
- Added a measured post-TTS rewrite when hook, scene, or total timing misses target.
- Added local Ollama/Qwen3 and hosted Fal provider adapters.
- Added prompt/response hash-only model audit logs.

### Visuals and captions

- Added narrative beat types and format rotation.
- Added safe bespoke Hero scenes plus the existing trusted Manim templates.
- Added per-scene ambient seeds instead of one repeated run seed.
- Added Pexels candidate retrieval, semantic/technical ranking, smart face/saliency crop, and full provenance.
- Added optional local FLUX still generation and SigLIP stock ranking.
- Added authoritative-text alignment so ASR cannot silently change captions.
- Added phrase-aware caption grouping, pixel-width fitting, font-size floors, and scene-boundary checks.
- Replaced many stacked MoviePy caption layers with a single-pass frame compositor for materially lower render time and memory use.
- Added beat-aware still motion and varied transition accents.

### Audio and mastering

- Generated voice one scene at a time and made measured TTS duration authoritative.
- Removed the former half-second SFX tail.
- Added phrase-synchronized procedural effects.
- Added license-sidecar-only music selection and side-chain ducking.
- Added FFmpeg loudness analysis/normalization, true-peak target, exact trimming, AAC 48 kHz stereo, and fast-start muxing.

### QC, rights, and publishing

- Added ffprobe validation for resolution, frame rate, H.264, yuv420p, AAC, sample rate, duration, A/V sync, and bitrate.
- Added loudness/peak, caption, metadata, rights, and factual-claim review gates.
- Added `asset_manifest.json`, `credits.md`, and SHA-256 hashes for local assets.
- Added `approval_template.json` and mandatory human approval for unlisted/public uploads.
- Added YouTube title and description validation before network calls.

### Reliability and delivery

- Pinned direct dependencies and resolved the MoviePy/Pillow incompatibility.
- Added Python project metadata, Dockerfile, CI, unit/security tests, and a network-free end-to-end smoke render.
- Added provider-aware `--doctor` checks; dry-run no longer requires live TTS/alignment/model packages.
- Added queue failure isolation and batch failure reports.
- Added reproducible deterministic seeds for generated local visuals.
- Added comprehensive installation, rights, approval, testing, and troubleshooting documentation.
