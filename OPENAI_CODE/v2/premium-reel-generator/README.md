# Premium Reel Generator 4 — Studio Pipeline

This release replaces the old **one scene = one template** architecture with a shot-level
production system. A narration beat can contain several independent shots, and each shot can
use real vertical video, a generated image/video, compositional motion graphics, kinetic type,
a UI demonstration, or split-screen evidence. The original fixed-template approach is no
longer the foundation.

Aesthetic quality cannot be guaranteed by a model or a numeric score alone. Therefore, studio
mode does not claim that every generated reel is automatically “10/10.” It raises the minimum
production bar, requires stronger components, performs two visual reviews, and **blocks** an
output rather than quietly substituting a weak asset or flat voice.

## Production order

```text
Topic
  → Claude story and emotional delivery plan
  → claim research and source record
  → expressive phrase-level narration
  → measured narration timing
  → licensed music beat analysis
  → multi-shot edit decision list
  → stock/generated/procedural asset acquisition
  → local semantic ranking and face/saliency-aware portrait crops
  → pre-render storyboard + Claude visual review/revision
  → shot rendering, overlays, camera movement, transitions and captions
  → sound design, ducking and two-pass loudness master
  → technical QC + final contact sheet + Claude visual review
  → human approval
  → optional publishing
```

## Studio mode versus preview mode

| Capability | Studio | Preview / dry run |
|---|---|---|
| Claude editorial direction | Required by default | Optional |
| Expressive narration | Chatterbox required by default | Edge/Kokoro/diagnostic allowed |
| Music | Licensed track plus sidecar | Procedural diagnostic bed allowed |
| Stock relevance | Local SigLIP ranking can be required | Lightweight ranking allowed |
| Missing asset | Stops | May continue for diagnostics |
| Storyboard visual review | Required | Optional |
| Final visual review | Required | Optional |
| Failed QC | Blocks release | Reports failure without blocking diagnostics |

## 1. Extract into a clean folder

Do not copy the release over v2 or v3. Old Python files, cached assets, or configuration can
change behavior.

```powershell
Expand-Archive .\premium-reel-generator-v4.0.0.zip -DestinationPath .\v4
cd .\v4\premium-reel-generator
```

Copy only your local `.env`, portable FFmpeg folder, licensed music, approved font, and optional
ComfyUI workflows. Do not copy old renderer code into this folder.

## 2. Python environment

Use Python 3.11:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\setup-studio.ps1
```

Or run manually:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip setuptools wheel
python -m pip install -r requirements.txt
```

## 3. Install the strict expressive voice stack

Studio mode defaults to Chatterbox. This is intentional: Edge TTS and Kokoro remain useful for
previews, but rate/pitch changes alone are not treated as proof of premium emotional acting.

```powershell
python -m pip install -r requirements-expressive.txt
```

A CUDA-capable environment is faster, but the adapter also supports CPU execution when the
installed package supports it. The first model load can take longer because weights must be
available locally.

To use a consented brand voice, set a local reference recording:

```dotenv
CHATTERBOX_REFERENCE=C:\path\to\approved-reference.wav
```

Never clone a voice without permission and a retained rights record.

## 4. Install local visual semantic ranking

When Pexels footage is used, studio mode can require a local SigLIP image-text model so a sharp
but irrelevant clip cannot win solely on resolution.

```powershell
python -m pip install -r requirements-vision.txt
```

The configured model downloads on its first use unless already cached. Set
`require_semantic_ranker_in_studio: false` only after a deliberate production review, not simply
to bypass an installation problem.

## 5. Portable FFmpeg on a managed Windows laptop

WinGet is not required. Keep the portable build inside the project:

```text
tools\ffmpeg\ffmpeg-<version>-essentials_build\bin\ffmpeg.exe
tools\ffmpeg\ffmpeg-<version>-essentials_build\bin\ffprobe.exe
```

`reel.bat` discovers that folder automatically. To add it to the current PowerShell session:

```powershell
$ffmpegExe = Get-ChildItem "$PWD\tools\ffmpeg" -Recurse -File -Filter ffmpeg.exe | Select-Object -First 1
$env:Path = "$($ffmpegExe.DirectoryName);$env:Path"
ffmpeg -version
ffprobe -version
```

## 6. Claude Code

Confirm the account that will direct and review the reel:

```powershell
claude auth status
```

Claude runs in non-interactive structured-output mode. Planning has file, shell, and web tools
disabled. Claim research receives only WebSearch/WebFetch. Image review receives only Read and
runs inside a temporary folder containing the contact sheet and review JSON—never `.env` or
project credentials.

## 7. Environment configuration

```powershell
Copy-Item .env.example .env
notepad .env
```

For Pexels video:

```dotenv
PEXELS_API_KEY=your_key_here
```

The pipeline stores the Pexels page, creator, license reference, dimensions, duration, focal
point, and file hash in `asset_manifest.json`. Do not put `.env` in a release ZIP.

## 8. Licensed music

Place a commercially usable track under `assets\music` and add a matching sidecar. Example:

```text
assets\music\editorial-bed.mp3
assets\music\editorial-bed.mp3.license.json
```

```json
{
  "source": "Library or creator",
  "source_url": "Original asset page",
  "license": "Exact license or permission",
  "retrieved_at": "2026-08-22",
  "commercial_use": true,
  "attribution_required": false,
  "attribution_text": ""
}
```

Studio mode stops if it cannot find this evidence. Preview mode can synthesize a rights-clean
but intentionally diagnostic music bed.

## 9. Optional local image/video generation through ComfyUI

The engine is model-agnostic and does not force one large model onto every workstation. Start a
local ComfyUI server, export an API workflow, and save it as:

```text
assets\workflows\image_api.json
assets\workflows\video_api.json
```

Supported workflow tokens are documented in `assets\workflows\README.md`. Claude is only told
that generated media is available when the corresponding workflow exists. You remain
responsible for the model and workflow licenses.

## 10. Run every preflight check

### Environment

```powershell
.\reel.bat --doctor
```

For the default strict configuration, the important studio rows are:

```text
OK ffmpeg
OK ffprobe
OK claude and claude_auth
OK expressive_voice (Chatterbox)
OK licensed_music
```

Pexels is recommended but not mandatory; Claude can create an edit using generated and
procedural sources when they are available.

### Visual grammar calibration

```powershell
.\visual-lab.bat
```

Review:

```text
visual_lab\visual_lab_contact_sheet.jpg
visual_lab\lab-*.mp4
```

This is not a gallery of twelve fixed templates. It exercises combinations of visual sources,
purposes, camera moves, grades, overlays, and dynamic diagram variants.

### Emotional voice calibration

```powershell
.\voice-lab.bat
```

Listen to:

```text
voice_lab\narration.wav
```

It contains curiosity, intimacy, urgency, surprise, concern, confidence, playfulness,
inspiration, reflection, and authority. Do not proceed until the voice, reference, emotion
strength, and pronunciation are approved.

### Offline integration render

```powershell
.\reel.bat --dry-run
```

This validates the whole renderer without consuming Claude, Pexels, or generation services. Its
tone narration and procedural music are diagnostics, not a sample of final studio audio.

## 11. Plan before spending render time

```powershell
.\reel.bat "Why AI confidently gives the wrong answer" --plan-only --target-seconds 36
```

Review the newest output folder:

```text
story.final.json
claim_research.json
voice_report.json
music_report.json
edit_plan.json
```

## 12. Generate the studio reel

```powershell
.\reel.bat "Why AI confidently gives the wrong answer" --target-seconds 36
```

The run may deliberately stop with exit code 3. That means the quality gate did its job. Read:

```text
run_state.json
error.txt
storyboard_review_round_*.json
final_claude_review.json
qa\qc_report.json
```

Do not switch to preview merely to make a red gate disappear. Correct the asset, voice, plan,
source, crop, caption, music, or quality threshold for an editorially defensible reason.

## Output structure

```text
output\<slug>-<timestamp>\
  story.initial.json
  claim_research.json
  story.final.json
  voice\narration.wav
  voice\voice_report.json
  music\music.wav
  music\music_report.json
  edit_plan.json
  asset_manifest.json
  storyboard\storyboard_clean.jpg
  storyboard\storyboard_contact_sheet.jpg
  storyboard_review_round_*.json
  shots\*.mp4
  picture.mp4
  captions.ass
  picture-captioned.mp4
  sfx.wav
  master.wav
  final.mp4
  final_claude_review.json
  qa\final_contact_sheet.jpg
  qa\visual_metrics.json
  qa\qc_report.json
  approval.template.json
```

## Main quality gates

The default studio configuration checks:

- real audio/video duration agreement;
- portrait dimensions, frame rate, and codecs;
- source resolution and upscaling limits;
- semantic stock relevance when SigLIP is required;
- source diversity and maximum stock ratio;
- average shot duration, first-shot duration, and cut-to-beat alignment;
- black/washed-out frames, edge density, motion, and near-duplicate frames;
- face/saliency-aware crop focal points;
- caption phrase structure, minimum size, and safe placement;
- emotional-delivery range and approved voice provider;
- integrated loudness, true peak, and excessive silence;
- asset rights metadata;
- Claude storyboard and final visual scores;
- unresolved factual claims;
- explicit human approval before publishing.

## Publishing gate

Publishing is intentionally separate from generation. Complete
`approval.template.json`, save it as `approval.json`, and verify every field. The optional
`studio_engine.publish.publish_youtube` function defaults to private and refuses to upload when
machine QC or human approval is incomplete.

Install only when needed:

```powershell
python -m pip install -r requirements-publish.txt
```

## Important limits

- A contact-sheet review cannot fully replace a human watching the reel with sound on a phone.
- Local generative video quality depends on the selected model, workflow, GPU, prompts, and
  licenses. This repository does not bundle model weights.
- Pexels can supply excellent B-roll, but not every abstract subject has a literal stock shot.
  Explanatory motion graphics should be used where they communicate better.
- Chatterbox emotion settings still require a listening review for pronunciation, restraint,
  and brand fit.
- Numeric gates reject obvious defects; they do not make taste objective.

The final approval step is therefore a product requirement, not an optional disclaimer.
