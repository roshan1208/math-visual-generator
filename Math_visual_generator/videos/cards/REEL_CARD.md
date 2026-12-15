# REEL_CARD: reel rules (v2, satisfaction first)

Plans and Look register: `videos/REELS_PLANS.md` (Grep your entry); built history: `videos/<name>/NOTES.md`. Goals in order: (1) a stranger on mute understands; (2) stops the scroll; (3) premium, never template-made. Earlier goal wins.

## Build flow (spec-first, 2026-12-15)
1. Look: `python core/looks.py pick` (an unused preset, or a new one). 2. Write `<video>/reel/shots.json` (`core/SPEC.md`): events on the beat grid, templates from `core/SHOT_LIBRARY.md`, only the hero `"custom"`; `python core/spec.py <reel> check` clean. 3. **Stills first:** `spec.py timeline`, `core/reel/render.py <reel> peek` at frame 0, the payoff and 3 beats; the user approves the stills before any draft. 4. `spec.py audio`, draft, `mux.py`. 5. **Preflight gate:** `python core/preflight.py <reel>` must end PREFLIGHT PASS (or each WARN justified) before the user sees the draft. 6. HD, preflight again, `looks.py claim`. A Sonnet chat can run 3–6 when no new custom code is needed (`cards/MODEL_GUIDE.md`).

## Reel v2
Never end on a *new* question (give the full reward). Payoff = an event, not a caption. Never fade to −20…−30 dB at the end. Length 15–35 s set by the story.

## Famous-claim formula (planets_gap, 17k+ views)
Test a famous claim: yes/no on frame 0, whole puzzle visible, the tall frame as ruler; one piece per beat; fail once (~30%), offer a way out, pay off at ~60%; true-scale real objects; caveat *after* the answer; exact checkable numbers, ready replies.

## Satisfaction checklist (overrides conflicts)
Bet in second one (yes/no, pick or guess committed before 2 s, ≤ 5 big words). Visible progress: ≥ 3 states. Payoff = the biggest, brightest, loudest moment, works with no text; caption confirms in ≤ 5 big words. One-picture "why" when one picture can do it. Hold the payoff 2–3 s with a resolving sound. ≤ 3 text items at once; nothing under ~42 px tall at 1080 wide; one counter is fine. "Full story → full video": small, after the hold, never replacing the answer. Last-2-s feeling in one word: "wow"/"ha!"/"no way"/"oh, that's why" pass; "so?"/"huh?" fail: fix the payoff first.

## Every reel
- **Premium look:** one hero subject, big, centred in the safe band, clean background in the video's palette (not always dark). 3D: key + rim light, soft shadows; Manim: glow, gradients, grain. Every move eases; camera keeps moving; fast motion gets blur; no hard pop-ins except on a beat. Type: the video's two fonts, ≤ 2 weights, text fades up on a shadow or soft panel. Palette from `videos/identities.json`, boiled to one background, one main, one accent (accent only for what matters). Sound designed (hit on frame 0, whoosh per camera move, click per beat, real drop) mastered −14 LUFS, no clipping. 3D reels follow VISUAL_CARD (real footage welcome, match-cut into 3D).
- **Gate:** at the 480p draft, raise any frame that looks ordinary as a still before HD (full AA, high samples); kit format checks pass.
- **Frame 0** moves, no title card, no narration, works on mute; at most one main line of 3–5 words in the safe band; readable at 200 px tall, never the answer. By 0.5 s something surprising; by 1.5 s name the subject in plain words and the stakes; sound hit on frame 0. Games/puzzles: rules on screen by 3 s in ≤ 2 short lines.
- **Payoff at ~60–80%**, held 2–3 s. Loops are a bonus: seamless only if it doesn't dilute the ending; else hard cut answer → bet. Overlays leave before the seam. Kit loop check: last ≈ frame 0 (mean diff < 2/255) and motion continuity.
- **Variety:** look comes from the video's identity. Reel-only axes: setting, camera, sound palette, text animation. Differ from every finished reel on ≥ 2 of the 4, and from the last 3 on camera *and* sound; log a Look-register row. Variety never costs quality. Feed-row check: frame 0 beside every finished reel's at feed size; no siblings.
- **Format:** 1080×1920, 60 fps, 15–35 s. **Safe zones:** nothing in the top 220 px, bottom 420 px, right 140 px.
- **Beat:** cuts on a beat grid, default 120 BPM (0.5 s beat, 2 s bar); with a trend sound, measure onsets, never estimate. One export per reel: `*_reel.mp4` (our mix, −14 LUFS); `*_trendsync.mp4` (SFX at −24 LUFS) only if the user names a trend; never download or ship anyone else's audio.
- **Honest:** each reel has its own `verify.py` for maths plus kit checks; caveats in description and pinned comment. **New footage only**: never a cut of the long video (models may be reused). Set the Short's **Related video** to the long video; Instagram link via bio/story; text says "full video", never "link".
- **Effort:** S ≈ ½ day, M ≈ 1 day, L ≈ 2 days.
