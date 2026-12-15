# Rebuild shorts-factory on a new Windows laptop

**To continue unfinished work after setup, read [CONTINUE.md](CONTINUE.md).**

This repo holds **code and docs only**. Videos, renders, models, music, node_modules and secrets are left out on
purpose. Everything below either re-downloads, rebuilds, or must be copied by hand.

## 1. Install the tools
| Tool | Version used | Notes |
|---|---|---|
| Git for Windows | 2.48+ | Includes Git Bash; the Bash tool and the scripts assume it |
| Python | 3.11.9 | Tick "Add to PATH" |
| Node.js (portable) | 24.23.0 | Unzip to `%USERPROFILE%\tools\node-v24.23.0-win-x64` (`core/shot3d.py` and Longform look there) |
| Claude Code | latest | `npm i -g @anthropic-ai/claude-code`, then `claude update`. Opus 5.5 needs CLI 2.1.280+ |
| VS Code + Claude Code extension | latest | Optional |

ffmpeg needs no install: the code uses the binary that ships with `imageio-ffmpeg`. SoX is optional (manim warns
about it; ignore).

## 2. Clone and install Python packages
```
git clone <this repo> shorts-factory
cd shorts-factory
python -m pip install -r requirements-lock.txt      # exact versions from the old laptop (manim 0.21.0, kokoro-onnx 0.5.0, ...)
```
If a pinned version fails to install, fall back to `pip install -r requirements.txt` and each pipeline folder's own
`requirements.txt`.

## 3. Node packages (Remotion + three.js for 3D shots and Longform)
```
cd Longform_generator/studio
npm ci                     # versions from package-lock.json (remotion 4.0.548, three 0.178, @react-three/fiber 9.1.2)
cd ../../Math_visual_generator/three
mklink /J node_modules ..\..\Longform_generator\studio\node_modules     # in cmd.exe: three/ shares studio's packages
```
Only on a corporate network with TLS inspection: set `NODE_OPTIONS=--use-system-ca` (shot3d.py already does it for
its own calls). Remotion downloads its headless Chrome on the first render.

## 4. Models (auto or manual)
- **Kokoro TTS** (~115 MB to 426 MB): downloads by itself on the first narration into `models/kokoro/` (from GitHub
  Releases). Files: `kokoro-v1.0.onnx` (fp32, which Longform uses), `kokoro-v1.0.int8.onnx`, `voices-v1.0.bin`.
- **faster-whisper**: downloads its model on first use.

## 5. Copy by hand (not in the repo)
- **Music:** `Math_visual_generator/music/` holds 30 tracks; their names are in `docs/music_tracks.txt`. Re-download
  them from YouTube Studio > Audio Library (or copy the folder over). Other pipelines read `assets/music/`.
- **Secrets:** copy each `.env.example` to `.env` and fill in only what you use (`FAL_KEY`, `PEXELS_API_KEY`,
  `YOUTUBE_CLIENT_SECRET_FILE`). None are needed for the math series (Manim + Kokoro are local and free).
- **Finished videos and renders** (`*.mp4`, `build/`, `media/`, `output/`): copy them over separately if you want
  them. Every video can also be re-rendered from its `script.json` + `scene.py` + `verify.py`.

## 6. Restore Claude's memory and skills
Claude Code keeps per-project memory outside the repo. Copy it back so new chats know every decision:
```
# the folder name comes from the project path; open the project once in Claude Code to create it, then:
copy docs\claude-memory\*.md  %USERPROFILE%\.claude\projects\<project-folder>\memory\
xcopy /E docs\claude-user-skills\lean-tokens  %USERPROFILE%\.claude\skills\lean-tokens\
```
The project skills in `.claude/skills/` come with the repo.

## 7. Check it works
```
cd Math_visual_generator
python core/identity.py check videos/coin_rotation      # needs videos/coin_rotation from the old laptop, or any built video
python run.py --mode dry-run                            # (from the repo root) the original shorts pipeline, no keys
```
Then follow `Math_visual_generator/videos/cards/BUILD_CARD.md` and `PROMPTS.md` for the next video.

## Where things are
- `Math_visual_generator/`: the NUMBERSTRUCK math/physics series (Manim `core/`, 3D shots in `three/`, one folder
  per video in `videos/` with script.json, scene.py, verify.py, UPLOAD.md). Start with `videos/cards/BUILD_CARD.md`,
  `SERIES.md`, `IDEAS_NEXT15.md`, `PROMPTS.md`, `AUTHENTICITY.md`.
- `Longform_generator/`: long-form episodes (Remotion studio engine; read `HANDOVER.md`).
- `Gita_generator/`, `Poetry_generator/`, `English_poetry_generator*/`, `Reel_generator*/`: the other channels.
- `pipeline/`, `run.py`, `config.yaml`: the original Shorts pipeline (see `CLAUDE.md`).
