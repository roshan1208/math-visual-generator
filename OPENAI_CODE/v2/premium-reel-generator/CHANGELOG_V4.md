# Version 4.0.0

## Architecture

- Replaced one-template-per-scene planning with a continuous, multi-shot edit decision list.
- Moved visual planning after measured narration and music-beat analysis.
- Added pre-render storyboard review and revision through a restricted Claude Code session.
- Added final rendered contact-sheet review and fail-closed studio threshold.

## Visuals

- Added Pexels video, Pexels photo, local generated image/video, compositional motion graphics,
  kinetic typography, UI mockups, split screens, and legacy-compatible Manim source types.
- Added composable overlays: callouts, glass cards, arrows, diagrams, counters, progress,
  spotlights, particles, light sweeps, and selective kinetic words.
- Added camera moves, focal-aware crop, photo parallax, controlled speed changes, grading,
  motivated transitions, visual-source diversity rules, and repeated-transition checks.
- Added optional local SigLIP ranking for stock thumbnails.
- Added a visual calibration lab that tests combinations rather than a fixed template count.

## Voice and sound

- Added emotional delivery beats with intensity, pace, pitch, volume, pauses, emphasis, and
  delivery notes.
- Made Chatterbox the default approved studio provider; Edge/Kokoro remain preview options.
- Added a ten-emotion listening lab.
- Added beat-aware procedural SFX, licensed-music analysis, voice/music side-chain ducking,
  two-pass EBU R128 loudness normalization, true-peak limiting, and exact end trimming.

## Captions and edit

- Added authoritative-text word alignment with optional faster-whisper timing assistance.
- Added phrase-aware ASS captions, safe lower placement, karaoke timing, and a maximum of three
  large emphasis punches.
- Added multi-shot hook pacing and beat snapping.

## Safety, provenance, and quality

- No model-generated code execution.
- Claude planning has tools disabled; research receives web tools only; visual review receives
  Read only inside a temporary review folder.
- Added claim research with unresolved-claim blocking.
- Added asset creator/source/license/hash/focal metadata.
- Added black-frame, luma, edge, motion, duplicate-frame, source-diversity, stock-ratio,
  beat-alignment, loudness, peak, silence, caption, voice, and A/V checks.
- Added mandatory machine and human approval gates before optional publishing.
