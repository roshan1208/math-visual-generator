# Premium Reel Generator 2.0

## Complete Windows Setup and Run Guide

This guide records the full setup used for the Premium Reel Generator on Windows PowerShell, including the workaround for a company laptop where **Windows Package Manager / WinGet is disabled by Group Policy**.

The pipeline is:

```text
idea
  -> Claude Code script and shot plan
  -> Claude editorial review
  -> voice generation
  -> measured timing review
  -> captions
  -> stock / procedural / generated visuals
  -> video assembly
  -> audio mastering
  -> automated QC
  -> local final.mp4
  -> optional reviewed publishing
```

---

## 1. What must be installed

### System-level tools

| Tool | Required? | Purpose |
|---|---:|---|
| Python 3.11 | Yes | Runs the reel pipeline |
| FFmpeg | Yes | Encodes, mixes, trims, and masters audio/video |
| ffprobe | Yes | Inspects output duration, codecs, bitrate, and audio/video sync |
| Claude Code CLI | Required for live Claude generation | Generates and reviews the script and scene plan |
| Git for Windows | Optional | Helpful for source control and recommended by Claude Code on native Windows |

### Python packages installed by `requirements.txt`

The main installation command installs the following pinned packages:

```text
PyYAML
pydantic
python-dotenv
requests
moviepy
numpy
Pillow
soundfile
truststore
faster-whisper
kokoro-onnx
manim
edge-tts
google-api-python-client
google-auth-oauthlib
```

Do not try to solve the FFmpeg requirement with `pip install ffmpeg`. The project needs the actual `ffmpeg.exe` and `ffprobe.exe` programs.

---

## 2. Project path used in this setup

The examples below use this project location:

```text
C:\Users\RY38682\Documents\Personal\Learning\shorts-factory\OPENAI_CODE\premium-reel-generator
```

Set it once in the current PowerShell window:

```powershell
$ProjectRoot = "C:\Users\RY38682\Documents\Personal\Learning\shorts-factory\OPENAI_CODE\premium-reel-generator"
Set-Location $ProjectRoot
```

For a different location, replace the value of `$ProjectRoot`.

Confirm that you are in the correct folder:

```powershell
Get-Location
Get-ChildItem
```

You should see files such as:

```text
reel.py
config.yaml
requirements.txt
README.md
reel_generator\
tests\
```

---

# Part A: One-time installation

## 3. Install or verify Python 3.11

Verify that Python 3.11 is available:

```powershell
py -3.11 --version
```

Expected format:

```text
Python 3.11.x
```

Also inspect the available Python installations:

```powershell
py -0p
```

If the `py` launcher is unavailable, try:

```powershell
python --version
```

The recommended runtime for this project is **CPython 3.11**. Download Python from the official Python website if it is not installed:

```text
https://www.python.org/downloads/windows/
```

During a normal installer-based setup, enable the option that makes Python available from the command line.

---

## 4. Create the Python virtual environment

From the project root:

```powershell
py -3.11 -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

After activation, the PowerShell prompt normally begins with:

```text
(.venv)
```

### If PowerShell blocks activation

Allow scripts only for the current PowerShell process:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

This does not change the machine-wide policy.

If company policy still prevents activation, use the virtual environment directly without activating it:

```powershell
.\.venv\Scripts\python.exe --version
```

All later `python` commands can be replaced with:

```text
.\.venv\Scripts\python.exe
```

---

## 5. Install the Python dependencies

With the virtual environment active:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Verify that the installed packages have no declared dependency conflict:

```powershell
python -m pip check
```

Optional development/test dependencies:

```powershell
python -m pip install -r requirements-dev.txt
```

Optional local ML image-generation and ranking dependencies:

```powershell
python -m pip install -r requirements-ml.txt
```

The ML extras are not required for the initial pipeline test and can download large model/runtime packages. Start with `requirements.txt` only.

Optional hosted Fal adapters:

```powershell
python -m pip install -r requirements-hosted.txt
```

---

## 6. Install or verify Claude Code

Claude Code is already installed and authenticated in the current environment. Verify it with:

```powershell
claude --version
claude auth status
```

A detailed Claude diagnostic can also be run:

```powershell
claude doctor
```

### Install Claude Code when it is missing

Use Anthropic's native PowerShell installer:

```powershell
irm https://claude.ai/install.ps1 | iex
```

Then start authentication:

```powershell
claude
```

Or use the explicit authentication command when supported by the installed version:

```powershell
claude auth login
claude auth status
```

Update Claude Code when needed:

```powershell
claude update
```

Official setup documentation:

```text
https://code.claude.com/docs/en/setup
```

The pipeline invokes Claude Code non-interactively and validates the returned structured data locally before using it.

---

## 7. Install FFmpeg and ffprobe without WinGet or administrator access

WinGet produced this error on the company laptop:

```text
This operation is disabled by Group Policy: Enable Windows Package Manager
```

Use a portable FFmpeg ZIP instead.

### 7.1 Download the portable FFmpeg build

Open the official FFmpeg download page:

```text
https://ffmpeg.org/download.html
```

Choose the Windows builds link and download the ZIP version of the essentials build, typically named similar to:

```text
ffmpeg-release-essentials.zip
```

The setup used here extracted:

```text
ffmpeg-9.0.1-essentials_build
```

### 7.2 Create the local tools folder

From the project root:

```powershell
New-Item -ItemType Directory -Force .\tools\ffmpeg | Out-Null
```

### 7.3 Extract the downloaded ZIP

Adjust the ZIP filename when necessary:

```powershell
Expand-Archive -Path "$env:USERPROFILE\Downloads\ffmpeg-release-essentials.zip" -DestinationPath ".\tools\ffmpeg" -Force
```

The resulting structure should look similar to:

```text
premium-reel-generator\
  tools\
    ffmpeg\
      ffmpeg-9.0.1-essentials_build\
        bin\
          ffmpeg.exe
          ffprobe.exe
          ffplay.exe
```

### 7.4 Add the portable binaries to the current PowerShell PATH

Run this from the project root:

```powershell
$ffmpegExe = Get-ChildItem -Path "$PWD\tools\ffmpeg" -Recurse -File -Filter "ffmpeg.exe" | Select-Object -First 1

if (-not $ffmpegExe) {
    throw "ffmpeg.exe was not found under $PWD\tools\ffmpeg"
}

$ffmpegBin = $ffmpegExe.DirectoryName
$ffprobeExe = Join-Path $ffmpegBin "ffprobe.exe"

if (-not (Test-Path $ffprobeExe)) {
    throw "ffprobe.exe was not found in $ffmpegBin"
}

$env:Path = "$ffmpegBin;$env:Path"
Write-Host "Using FFmpeg from: $ffmpegBin"
```

Verify both programs:

```powershell
Get-Command ffmpeg
Get-Command ffprobe
ffmpeg -version
ffprobe -version
```

The working installation detected paths similar to:

```text
...\premium-reel-generator\tools\ffmpeg\ffmpeg-9.0.1-essentials_build\bin\ffmpeg.EXE
...\premium-reel-generator\tools\ffmpeg\ffmpeg-9.0.1-essentials_build\bin\ffprobe.EXE
```

This PATH change applies only to the current PowerShell window. The **Every new PowerShell session** section below contains the startup commands to repeat.

---

## 8. Create the local environment file

Create `.env` from the example:

```powershell
Copy-Item .env.example .env -ErrorAction SilentlyContinue
```

Open it in Notepad when needed:

```powershell
notepad .env
```

Default content:

```dotenv
PEXELS_API_KEY=
FAL_KEY=
YOUTUBE_CLIENT_SECRET_FILE=
YOUTUBE_TOKEN_FILE=
```

Rules:

- Keep `.env` local.
- Do not commit it to Git.
- Do not place credentials in Python files or `config.yaml`.
- A Pexels key is optional; the pipeline can fall back to local/procedural visuals.
- Fal and YouTube credentials are optional.
- Claude Code uses its own authenticated CLI session; an Anthropic API key is not required for this integration when Claude Code login works.

---

# Part B: Verify the installation

## 9. Run the environment doctor

Ensure all three conditions are true first:

1. You are in the project root.
2. The `.venv` environment is active, or you are using `.venv\Scripts\python.exe` directly.
3. The local FFmpeg `bin` folder is present in the current PowerShell PATH.

Run:

```powershell
python reel.py --doctor
```

The successful result obtained during setup was:

```text
OK      ffmpeg             required ...\tools\ffmpeg\ffmpeg-9.0.1-essentials_build\bin\ffmpeg.EXE
OK      ffprobe            required ...\tools\ffmpeg\ffmpeg-9.0.1-essentials_build\bin\ffprobe.EXE
OK      claude             optional installed and authenticated
OK      pydantic           required installed
OK      yaml               required installed
OK      moviepy            required installed
OK      PIL                required installed
OK      soundfile          required installed
OK      manim              optional installed
OK      kokoro_onnx        optional installed
OK      faster_whisper     optional installed
OK      edge_tts           optional installed
```

Required entries must show `OK`. Optional entries improve quality or provide fallback behavior.

---

## 10. Run the deterministic end-to-end dry run

The dry run tests rendering, captions, visuals, audio/video assembly, FFmpeg, ffprobe, and QC without calling Claude or external asset APIs:

```powershell
python reel.py --dry-run
```

This is the first command to run after a successful doctor check.

After it completes, locate generated videos:

```powershell
Get-ChildItem .\output -Recurse -Filter final.mp4
```

Open the newest generated reel:

```powershell
$video = Get-ChildItem .\output -Recurse -Filter final.mp4 |
    Sort-Object LastWriteTime -Descending |
    Select-Object -First 1

if ($video) {
    Start-Process $video.FullName
} else {
    Write-Host "No final.mp4 was found under the output folder."
}
```

Inspect the latest QC report:

```powershell
$qc = Get-ChildItem .\output -Recurse -Filter qc_report.json |
    Sort-Object LastWriteTime -Descending |
    Select-Object -First 1

if ($qc) {
    Get-Content $qc.FullName
}
```

---

# Part C: Generate real reels

## 11. Generate a live reel using Claude Code

Run:

```powershell
python reel.py "The hidden reason AI confidently gives wrong answers"
```

Another example:

```powershell
python reel.py "Why AI image generators struggle to write exact text"
```

The live flow performs:

```text
1. Claude Code script and shot-plan generation
2. Claude editorial review
3. Voice generation
4. Real narration-duration measurement
5. Optional Claude timing rewrite
6. Caption timing and layout
7. Visual retrieval/generation/rendering
8. Video composition and audio mastering
9. Automated QC
10. Local final.mp4 export
```

The first live use of some local models may download model assets into the configured local model/cache directories. These files are not included in the source ZIP.

### Use fewer Claude passes for a test

Skip the second editorial review:

```powershell
python reel.py "Your reel topic" --skip-editorial-pass
```

Skip the post-TTS timing rewrite:

```powershell
python reel.py "Your reel topic" --skip-timing-rewrite
```

The default full pipeline is recommended for quality evaluation.

---

## 12. Render an existing validated script

```powershell
python reel.py --script ".\path\to\script.json"
```

This skips initial idea-to-script generation and renders the supplied validated script.

---

## 13. Process multiple queued reels

Create one folder per video under `videos`:

```text
videos\
  why-ai-hallucinates\
    idea.txt
  how-ai-sees-images\
    idea.txt
```

Example PowerShell commands:

```powershell
New-Item -ItemType Directory -Force .\videos\why-ai-hallucinates | Out-Null
Set-Content .\videos\why-ai-hallucinates\idea.txt "Explain why AI can sound confident while being wrong."

New-Item -ItemType Directory -Force .\videos\how-ai-sees-images | Out-Null
Set-Content .\videos\how-ai-sees-images\idea.txt "Explain how an AI model converts an image into numbers."
```

Process the queue by omitting the idea:

```powershell
python reel.py
```

A failed job is written to:

```text
videos\batch_failures.json
```

Other queued jobs continue independently.

---

## 14. Main commands reference

```powershell
# Show all CLI options.
python reel.py --help

# Check system tools, Python modules, and Claude readiness.
python reel.py --doctor

# Complete offline/deterministic integration render.
python reel.py --dry-run

# Generate a full live reel with Claude Code.
python reel.py "Your video idea"

# Render a prepared script.
python reel.py --script ".\path\script.json"

# Skip the second Claude editorial pass.
python reel.py "Your video idea" --skip-editorial-pass

# Skip the timing-rewrite pass.
python reel.py "Your video idea" --skip-timing-rewrite

# Use a different configuration file.
python reel.py "Your video idea" --config ".\my-config.yaml"

# Process folders under videos\.
python reel.py
```

---

# Part D: Optional services

## 15. Enable Pexels stock images

Add the API key to `.env`:

```dotenv
PEXELS_API_KEY=your_key_here
```

Do not add quotation marks unless the credential itself requires them.

After changing `.env`, run a live reel normally:

```powershell
python reel.py "How AI learns patterns from millions of examples"
```

Selected stock assets and provenance are recorded in the reel output folder.

---

## 16. Optional local ML visual stack

Install only after the core pipeline works:

```powershell
python -m pip install -r requirements-ml.txt
```

This enables optional components such as local image generation, semantic image ranking, and computer-vision-assisted crops when configured.

Review `config.yaml` before enabling large local models. CPU-only execution can be resource intensive, and GPU-specific PyTorch installation may require a platform-specific wheel.

---

## 17. Optional YouTube publishing

Publishing is intentionally not automatic. The default upload privacy is `private`.

Configure these values in `.env`:

```dotenv
YOUTUBE_CLIENT_SECRET_FILE=C:\secure-path\youtube-client-secret.json
YOUTUBE_TOKEN_FILE=C:\secure-path\youtube-token.json
```

Run a private upload only after the local master and QC report are reviewed:

```powershell
python reel.py "Your video idea" --publish --privacy private
```

An `unlisted` or `public` release requires a completed `approval.json` matching the requested privacy. Start with the generated `approval_template.json` in the reel output folder.

Never place OAuth client secrets or token files inside a release ZIP or Git repository.

---

# Part E: Every new PowerShell session

## 18. Startup commands to run each time

The virtual environment activation and local FFmpeg PATH are session-specific. Run this block whenever a new PowerShell window is opened:

```powershell
$ProjectRoot = "C:\Users\RY38682\Documents\Personal\Learning\shorts-factory\OPENAI_CODE\premium-reel-generator"
Set-Location $ProjectRoot

if (Test-Path ".\.venv\Scripts\Activate.ps1") {
    .\.venv\Scripts\Activate.ps1
} else {
    throw "Virtual environment not found. Run: py -3.11 -m venv .venv"
}

$ffmpegExe = Get-ChildItem -Path "$PWD\tools\ffmpeg" -Recurse -File -Filter "ffmpeg.exe" | Select-Object -First 1

if (-not $ffmpegExe) {
    throw "ffmpeg.exe was not found under $PWD\tools\ffmpeg"
}

$ffmpegBin = $ffmpegExe.DirectoryName
$ffprobeExe = Join-Path $ffmpegBin "ffprobe.exe"

if (-not (Test-Path $ffprobeExe)) {
    throw "ffprobe.exe was not found in $ffmpegBin"
}

$env:Path = "$ffmpegBin;$env:Path"

python reel.py --doctor
```

After doctor passes, run either:

```powershell
python reel.py --dry-run
```

or:

```powershell
python reel.py "Your reel topic"
```

---

## 19. Optional launcher for easier daily use

Place the accompanying `run-reel.cmd` file in the project root. It automatically:

1. changes to the project root;
2. finds the project-local `.venv` Python;
3. finds portable `ffmpeg.exe` and `ffprobe.exe` below `tools\ffmpeg`;
4. adds their directory to PATH for the process;
5. forwards all arguments to `reel.py`.

From PowerShell:

```powershell
.\run-reel.cmd --doctor
.\run-reel.cmd --dry-run
.\run-reel.cmd "The hidden reason AI confidently gives wrong answers"
```

The launcher does not modify the permanent Windows PATH and does not require administrator access.

---

# Part F: Tests and maintenance

## 20. Run automated tests

Install development dependencies if they are not already present:

```powershell
python -m pip install -r requirements-dev.txt
```

Run unit and security tests:

```powershell
python -m pytest
```

Run the reduced-resolution complete smoke test:

```powershell
python scripts\smoke_test.py
```

Run the source secret scanner:

```powershell
python scripts\scan_secrets.py .
```

Check Python package consistency:

```powershell
python -m pip check
```

---

## 21. Update Python dependencies cleanly

Use the project virtual environment rather than global Python:

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip check
python reel.py --doctor
python reel.py --dry-run
```

Do not arbitrarily upgrade individual pinned packages unless the application is retested afterward.

---

## 22. Clean generated outputs and caches

Remove generated reels only:

```powershell
Remove-Item .\output -Recurse -Force -ErrorAction SilentlyContinue
```

Remove and recreate the virtual environment:

```powershell
deactivate
Remove-Item .\.venv -Recurse -Force
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If the `deactivate` command is unavailable, close the PowerShell window, open a new one, return to the project directory, and then remove `.venv`.

Do not remove model caches unless a model download is corrupt or disk cleanup is necessary.

---

# Part G: Troubleshooting

## 23. `MISSING ffmpeg` or `MISSING ffprobe`

Cause: the portable `bin` directory is not in the PATH of the current PowerShell session.

Fix:

```powershell
$ffmpegExe = Get-ChildItem -Path "$PWD\tools\ffmpeg" -Recurse -File -Filter "ffmpeg.exe" | Select-Object -First 1
$env:Path = "$($ffmpegExe.DirectoryName);$env:Path"
python reel.py --doctor
```

Confirm:

```powershell
where.exe ffmpeg
where.exe ffprobe
```

---

## 24. WinGet is disabled by Group Policy

Error:

```text
This operation is disabled by Group Policy: Enable Windows Package Manager
```

Do not depend on WinGet. Use the portable FFmpeg ZIP under:

```text
tools\ffmpeg\<build-name>\bin
```

No administrator installation is required for this project-local approach.

---

## 25. PowerShell shows `>>`

`>>` is PowerShell's continuation prompt. It usually means a quote, bracket, parenthesis, or multiline command was not completed.

Press:

```text
Ctrl+C
```

Then run the command again one complete block at a time.

---

## 26. Virtual environment does not activate

Try:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Or bypass activation entirely:

```powershell
.\.venv\Scripts\python.exe reel.py --doctor
.\.venv\Scripts\python.exe reel.py --dry-run
```

---

## 27. Claude is installed but doctor says it is not authenticated

Run:

```powershell
claude auth status
claude
```

Complete the login flow, then rerun:

```powershell
python reel.py --doctor
```

For additional diagnostics:

```powershell
claude doctor
```

---

## 28. Claude command is not found

Verify:

```powershell
Get-Command claude -ErrorAction SilentlyContinue
```

Install with the official native PowerShell installer:

```powershell
irm https://claude.ai/install.ps1 | iex
```

Close and reopen PowerShell after installation if the command is not immediately detected.

---

## 29. Python package installation fails on the company network

Common causes include a corporate proxy, SSL inspection, blocked package indexes, or endpoint security policy.

First collect useful diagnostics:

```powershell
python --version
python -m pip --version
python -m pip config list
python -m pip install -r requirements.txt -v
```

Use the company-approved proxy/certificate process or internal Python package mirror when required. Avoid disabling TLS verification globally.

---

## 30. Manim is unavailable

Doctor treats Manim as optional. The pipeline can use fallback visuals, but trusted procedural motion graphics may be reduced.

Verify:

```powershell
python -c "import manim; print(manim.__version__)"
```

Reinstall the pinned dependencies:

```powershell
python -m pip install -r requirements.txt
```

Then rerun:

```powershell
python reel.py --doctor
```

---

## 31. Kokoro, faster-whisper, or Edge TTS is unavailable

Verify each import:

```powershell
python -c "import kokoro_onnx; print('kokoro_onnx OK')"
python -c "import faster_whisper; print('faster_whisper OK')"
python -c "import edge_tts; print('edge_tts OK')"
```

Repair the environment:

```powershell
python -m pip install -r requirements.txt
python -m pip check
python reel.py --doctor
```

---

## 32. Find the most recent output and logs

Latest video:

```powershell
Get-ChildItem .\output -Recurse -Filter final.mp4 |
    Sort-Object LastWriteTime -Descending |
    Select-Object -First 1 FullName, LastWriteTime, Length
```

Latest QC report:

```powershell
Get-ChildItem .\output -Recurse -Filter qc_report.json |
    Sort-Object LastWriteTime -Descending |
    Select-Object -First 1 FullName, LastWriteTime
```

Latest Claude model audit:

```powershell
Get-ChildItem .\output -Recurse -Filter model_audit.jsonl |
    Sort-Object LastWriteTime -Descending |
    Select-Object -First 1 FullName, LastWriteTime
```

---

# Recommended operating sequence

Use this order for a clean first validation:

```powershell
# 1. Enter the project.
$ProjectRoot = "C:\Users\RY38682\Documents\Personal\Learning\shorts-factory\OPENAI_CODE\premium-reel-generator"
Set-Location $ProjectRoot

# 2. Activate the virtual environment.
.\.venv\Scripts\Activate.ps1

# 3. Add portable FFmpeg to this session.
$ffmpegExe = Get-ChildItem -Path "$PWD\tools\ffmpeg" -Recurse -File -Filter "ffmpeg.exe" | Select-Object -First 1
$env:Path = "$($ffmpegExe.DirectoryName);$env:Path"

# 4. Confirm all dependencies.
python reel.py --doctor

# 5. Test the complete renderer without Claude/API calls.
python reel.py --dry-run

# 6. Open the newest dry-run video.
$video = Get-ChildItem .\output -Recurse -Filter final.mp4 | Sort-Object LastWriteTime -Descending | Select-Object -First 1
Start-Process $video.FullName

# 7. Generate a real reel with Claude Code.
python reel.py "The hidden reason AI confidently gives wrong answers"

# 8. Inspect the newest final video and QC report before using it.
```

---

# Security and production reminders

- Never commit `.env`, OAuth files, API keys, or token caches.
- Keep generated uploads private until the final video, claims, rights, captions, and QC results are reviewed.
- Verify every factual claim before publishing.
- Keep the provenance and license record for stock, music, fonts, and generated assets.
- Do not execute model-generated Python or shell code.
- Run `python scripts\scan_secrets.py .` before creating a release package.
- Review `qc_report.json` for every completed reel.

---

# Official references

```text
Claude Code setup:
https://code.claude.com/docs/en/setup

FFmpeg downloads:
https://ffmpeg.org/download.html

Python for Windows:
https://www.python.org/downloads/windows/

Python virtual environments:
https://docs.python.org/3/library/venv.html
```
