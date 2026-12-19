# tv_4k: HANDOFF

## Chat C (wrap-up, 2026-12-18): DONE. `tv_4k` is finished and built.
- `identity.py check` -> IDENTITY OK (same NOTE as chat B: steady structure, third in a row, justified) -> `identity.py register`.
- `captions_srt.py` -> `tv_4k.en.srt` (139 cues, exact script).
- Chapters derived from `build/captions.ass` (first caption of each section's opening word, cross-checked against
  the hit times already logged in chat B2) -> `UPLOAD.md`: 3 titles, description (2-line hook, 14 chapters,
  verified-math bullets from `verify.py`, HOW THIS VIDEO WAS MADE incl. the real Pexels photo as its own "Real
  photos" bullet per `videos/AUTHENTICITY.md`), tags, pinned question, settings, ready replies, playlist "Your
  Phone Is Lying to You" (ep 1; ep 2 = `qr_damage`, not yet built).
- **New 3D thumb comp** `three/src/shots/thumb_tv4k.tsx` (registered in `index.ts` as `thumb_tv4k` / `thumb-tv4k`),
  reusing `tv4k_common`'s `Room`/`Zone`/`Lens`/`usePx` instead of building a new hero from scratch. One gotcha:
  `Lens` renders an SVG overlay, so it must sit *outside* `<Stage>`'s children (sibling, not inside `<ThreeCanvas>`)
  or R3F throws "Circle is not part of the THREE namespace". `thumbs_v2.json`: A = wide room shot (giant TV, sofa
  far away, glowing 4K-zone patch on the floor), B = couch-view screen with the pixel magnifier. Built with
  `core/thumb_make.py videos/tv_4k --final` (note: pass `--final` alone first, not `--compose` too, or render is
  skipped and compose has nothing to read) -> `thumbnail_v2_A/B.jpg`, checked full-size and at 160x90.
- Authenticity check (lean, single-video): `core/ai_phrases.py videos/tv_4k/` -> PASS (0 hard, 0 warnings); title,
  pinned comment and ready replies compared against every other `UPLOAD.md` -> no repeated formula; credits.json
  photo already had source/licence/date, now also disclosed in the description's own bullet.
- `SERIES.md`: row 50 `built`; Build-queue entry 1 struck through (`built`, same style as `afterimage_colour`).
- Reel: not queued manually — `.claude/skills/reel/SKILL.md`'s queue auto-picks up "any video in SERIES.md marked
  built that isn't in the explicit list", so `tv_4k` is next after `foucault` (#32) once the user runs `/reel` fresh.
- **tv_4k is complete.** Nothing left in this folder. Next: the user runs `/reel tv_4k` (or `/reel next`) in a
  fresh chat for the Short, and schedules the long-form upload per `BUILD_CARD.md` §5 (Studio, 3:30-5:30am IST).

## Chat B2 progress (2026-12-17)
**Done**
- 3D: `tv4k_room.tsx` + shots `magnifier` (sofa POV -> 30 cm from the screen, Lens on the real pixels, 0.32 mm pin,
  back to the sofa (lens blends at 1.61-px holes), "same pixels" label, lesson panel "30 cm vs 9 ft: ~9x smaller angle",
  iris closes on the lens at 1080p px (1500, 370)) and `matters` (55 -> 75 inch on 'bigger', 4K line slides 5.5 -> 7.5 ft
  on 'moves', crane from the -x side (the lamp is +x), back to the sofa POV on 'contrast': a drawn night sky (canvas,
  noted "drawn, not a photo"), room dims, slow pull-back). Checked with still3d (scratchpad sheets; looked good).
- script.json shots3d: hook(0->case:fifty-five, fade 0) | magnifier(->thumb:Clue, [0.5,0]) | net(0.5) | walk([0.5,0]) |
  matters(->try_it, 0.5) | ending([0.6,0]).
- `scene.py` (class TV4K) written for all 2D sections, peeked at ~40 frames and fixed (layout, clipping, overlaps).
  Label font = "Franklin Gothic" (Pango has no "Franklin Gothic Medium"). Plan = TOP projection x0.8, shifted -0.3.
  Iris opens (Manim) at case/thumb/colour; recap iris is 2D-2D. 2D hits: not_quite:Not (ROSE), switch_off:nothing (AMBER).
- 480p draft: render (no OVERRUN) -> shot3d (6 shots spliced) -> `finish.py videos/tv_4k videos/tv_4k/build/render/silent.mp4
  videos/tv_4k/build/tv_4k_480p.mp4` (note: the spliced input is build/render/silent.mp4) -> preflight: only FAIL = 480p
  format (expected). Fixed on the way: caption-band label (recap TV smaller/higher), sfx note E5 (not in finish.py's
  NOTE_G: use D5 G5 A5 B5 D6 E6 G6), dead air 33.9 s (riser bed from case:test to magnifier:Clue; also patched into
  build/events.json, so no re-render was needed).
- QA WARN reasons: HOOK/CAPTION busy band = 3D room shots (captions read fine on captions.png); STILL 76.5 s (net shot
  holds on the pixel grid while narrated) and 218.8 s (matters crane hold, the line sliding) are slow 3D moves; SPARSE
  107-117 s = rail ILLUSTRATION on its lab card (deliberately simple).

- User reviewed the 480p draft 2026-12-17: "only change the font, rest good" -> on-screen LABEL font is now
  **Segoe UI Variable Display, semibold** (2D: scene.py LABEL + glyphs(weight=SEMIBOLD), new optional `weight` arg in
  core/base.py glyphs, default unchanged; 3D: tv4k_common.tsx LABEL + fontWeight 600). identity.json/script.json
  mono_font updated; `identity.py check` -> IDENTITY OK. Captions (Century Gothic) and numbers (Bodoni) unchanged.
- HD chain started in background: render h -> shot3d -> finish (defaults -> tv_4k.mp4) -> preflight (logs build/*_h.log).

- **HD DONE 2026-12-17:** videos/tv_4k/tv_4k.mp4 (1080p, 4:29). preflight: final_check PASS (0 fail, 0 warn: format,
  loudness, dead air), captions PASS, qa WARN 15 flags, all justified above (+ STILL 184 s = walk crane hold on the
  4K zone). HD contact sheet checked. **Chat B is finished; next is chat C (step 5 wrap-up, Sonnet 5.5).**

- **Mix fix 2026-12-18** (user: "background sound high while narrating"): script.json had no "mix" block (fell back to
  duck -15). Added `"mix": {"duck_db": -21, "music_db": -2}` (the approved channel standard). Extra music_levels dips
  written **by hand into build/narration.json** (lost if re-narrated; re-add them): walk start -> 0.5; ending 248.97
  -> 0.35, 258.66 -> 1.0 (the silent hold), 260.28 -> 0.35. Speech risers at gain 0.45 (new optional "gain" on
  finish.py riser events; scene.py + build/events.json). Music now 18-28 dB under the voice (ending avg 14.4, dragged
  by the "Back" hit). Old mix kept as build/tv_4k_mix15.mp4. HD final_check PASS.

**Next (chat C)**: BUILD_CARD step 5 (identity register, UPLOAD.md, two v2 thumbnails, captions_srt, authenticity
check, SERIES.md row built). The old B steps below are done.
1. (done) 480p reviewed.
2. HD: `render.py --quality h --jobs 12` (background), `shot3d.py`, `finish.py videos/tv_4k` (defaults ->
   tv_4k.mp4), `preflight.py videos/tv_4k`; fix FAILs; stop at HD PREFLIGHT PASS. Optional: supersample (scale 2)
   on hook/ending.

## Chat B progress (2026-12-17): stills APPROVED by the user 2026-12-17 (build/stills/STILLS_SHEET.png). Continue in a fresh chat B2 (context cap).
**Done**
- Real frame: Pexels 30861099 (Riomaggiore at dusk, Duc Tinh Ngo, Pexels License) -> real/; `credits.json` written.
- `prep_assets.py`: three/public/tv4k_frame.jpg, tv4k_px.png/.json (48x27 real pixels for the lens), assets/sw_*.png
  (switch_off proof: real 2391x1345 rebuild; eye = Lanczos resample to 94 ppd at 9 ft). Stats in assets/sw_stats.json:
  raw 4K vs rebuilt PSNR 28.7 dB (visibly different up close); eye-limited pair PSNR 40.6 dB, mean diff 1.6/255 ("SAME").
- Identity gate failed (9 shared axes with fourth_dimension after chat A's switch to steady). Re-picked visual-only axes,
  script text unchanged: texture plain, transition **iris**, camera **breathing**, hits **light**, ending 2 (callback), grade 0.
  identity.json + script.json style + shots.json updated. `identity.py check` -> IDENTITY OK (NOTE third steady, justified).
- Catchphrase gate: "about one and a half" reworded (switch_off "about a pixel and a half wide"; try_it "Above one and a half").
- Kokoro: "4K" -> "four K" OK; "2025" -> "two thousand twenty-five" (correct US reading, left as is).
- core/narrate.py `solve_steady`: now supports a hit in the first section (cold open: the bar grid shifts so the hook's
  hit word is a downbeat). Narrated + `--freeze`: end 269.10 s, cuts at wrong 8.47 / actually 25.35 / Clue 36.6 / Not 105.97 /
  nothing 158.47 / blurrier 188.47 / Back 248.47.
- opening_check: claim 0:00.5, thumbnail image at 0:00, promise (lens) by 0:11; proof starts 0:36.6 (keep case visually busy).
- 3D: three/src/shots/tv4k_common.tsx (real-scale room, Zone heatmap shader, Net, ScreenGrid, Lens over real pixels,
  Sticker, LightHit, Iris, Tag/Big/Note) + tv4k_room.tsx (props.shot: hook | net | walk | ending), registered in index.ts.
  script.json "shots3d": 4 entries (hook 0->case:fifty-five, net, walk->colour:your, ending->269.1), fade 0 (iris drawn in-shot).

**Next (after the user's OK on the stills)**
1. (done after approval: dots readable with a dark ring, lamp shade capped, eye dot 15 mm.)
2. Add the remaining 3D moves to tv4k_room: `magnifier` (walk up to 30 cm, ICE grid, 0.3 mm pin, back), `matters` (55->75 inch
   size swap, line slides to 2.33 m; night-sky contrast), and the case rise is already in hook (iris on the TV at case:fifty-five).
3. Write scene.py (scene_class TV4K) for the 2D sections per shots.json: case plan, thumb, old_rule, not_quite, recap,
   switch_off (use assets/sw_*.png; the sheet's frame 11 is a PIL layout mock from the real images), colour, try_it; iris
   transitions open at case/thumb/recap/colour (Manim side). Fixed times via R(t) on build/layout_ref.json.
4. render.py --quality l --jobs 12 (background), shot3d.py, finish 480p, preflight; then HD, preflight. Stop at HD PREFLIGHT PASS.

**Open:** VISUAL_CARD HDRI rule: used a procedural env matched to the room (TV panel + lamp) instead of a Poly Haven HDRI,
since the room is lit by its own TV at night. Supersample (scale 2) not yet tried for these shots.

(Chat A notes below.)

# tv_4k: HANDOFF (pre-chat-A evaluation, 2026-12-17)

**Done (chat A, 2026-12-17):** identity assigned+applied; script.json (14 sections, ~5:20, steady solver with silent part 0 = cold open, music hits wrong/actually/Clue/Not/nothing/blurrier/Back); verify.py ALL PASS; script_review.md scored, fresh-eyes fixed, **approved by user 2026-12-17**; shots.json written (look slate_signal for 3D light only; device = the eye's net; 4 scene hits; colour meanings; per-section plan).
**Next: chat B** (Opus 5.5: custom 3D hero `tv4k_room.tsx`). Read: BUILD_CARD §3–4, VISUAL_CARD, shots.json, script.json, core/BASE_API.md (Grep). Order: get a CC0 4K frame for the TV + credits.json → `narrate.py videos/tv_4k --freeze` → opening_check with real times → stills sheet (hook, net far-end, switch_off SAME, walk zone crane, ending) → **stop for the user's OK** → render, preflight, 480p, HD.
**Open:** audition Kokoro on "4K" (should say "four K") and "2025"; if wrong, spell out in text and add caption_subs. switch_off proof must be a real resample (2391×1345) + real 94-ppd blur, not a fake. Re-run `identity.py check` before narrating (expect NOTE: third steady in a row, justified in script_review.md).

(Pre-chat-A notes below.)

## Verdict: GO, with the new title
- Selection test: claim title anyone gets in 2 s ✓; concrete numbers provable with one formula (pixel angle = pixel size ÷ distance) ✓; plays to our strengths (3D living room, sight lines, pixel grids) ✓; thumbnail key frame (giant TV, a couch far away, the "4K zone" glowing on the floor near the screen) ✓.
- Useful to a real audience (buying decision, your own room) ✓; honest second layer ✓ (below).
- Risk: viewing-distance charts are old news to tech fans. The fresh angle is the **2025 measurement**, the **pixels-switching-off proof**, and the viewer computing **their own couch** answer.

## Why the title changed (pedant trap)
Old title "From your couch, your 4K TV is a 1080p TV" assumed 20/20 = 60 px/degree. Ashraf, Chapiro & Mantiuk,
*Resolution limit of the eye: how many pixels can we see?*, Nature Communications 2025 (doi 10.1038/s41467-025-64679-2)
measured **94 ppd** (black/white), 89 (red-green), **53 (yellow-violet)**. With 94 ppd, 1080p on a 55" at 2.7 m (76 ppd)
is *just* resolvable by sharp eyes, so the old claim is wrong for a smart audience. Their own example: UK living room,
sofa ~2.5 m, 44" TV, 4K/8K give no benefit over QHD (1440p); ~3 m from 60": 4K beyond almost everyone.
**New title:** "Your eyes can't see 4K from your couch" (alt: "Most of your 4K TV's pixels are invisible from the couch").

## Numbers (16:9; distance beyond which a resolution's extra detail is invisible; centre-of-screen approx)
| TV | width | 4K @94 ppd | 1440p @94 | 1080p @94 | 1080p @60 (old 20/20) |
|---|---|---|---|---|---|
| 43" | 0.95 m | 1.28 m | 1.96 m | 2.64 m | 1.66 m |
| 55" | 1.22 m | 1.63 m | 2.51 m | 3.38 m | 2.12 m |
| 65" | 1.44 m | 1.93 m | 2.97 m | 3.99 m | 2.51 m |
| 75" | 1.66 m | 2.23 m | 3.43 m | 4.61 m | 2.90 m |
55" at 2.7 m: screen spans 25.4°, 4K delivers 151 ppd vs eye 94 → you see (94/151)² ≈ 39% of the detail; **~60% of 4K's pixel detail is invisible** (~84% with the old 60 ppd rule). Couch distance: no solid national average found; use "2.5–3 m (8–10 ft)", Cambridge's 2.5 m UK example, and let the viewer measure their own.

## Wow moment (design in chat A, prove in chat B stills)
**The switch-off:** couch view of a 4K TV playing a real scene; a magnifier shows its pixels; 6 of every 10 pixels' detail is thrown away (re-render at the eye's limit) and the couch view doesn't change at all. Then walk toward the TV: at the "4K line" on the floor (1.6 m for 55") the difference appears. Floor heatmap: the 4K zone is a small patch in front of the screen, the couch far outside it. Payoff at ~55–75%, sound-off readable.

## Second layer (by 2:30)
1. The 2025 twist ("Not quite"): the old eye-chart rule (60 ppd) undersold your eye by ~50% (94 ppd), so 1440p-level detail is visible, but 4K still overshoots. Colour is far blurrier (53 ppd yellow-violet), which screens exploit (link to the jpeg_missing episode).
2. What *does* make a TV look better from the couch: size for your distance, contrast/HDR, stream bitrate (verify every figure).
3. Try-it: measure your couch distance + screen size, one formula (or the Cambridge calculator, cl.cam.ac.uk/research/rainbow/projects/resolution_limit).
4. Phone tie for the series ("Your phone is lying to you"): a ~460 ppi phone at 30 cm ≈ 95 ppd, right at the eye's limit (check the phone/distance figures in verify.py).

## Pedant list for verify.py
Size/distance dependency always stated; "sharp eyes" vs average; natural video vs test gratings (gratings are the hardest case, so the claim is conservative); 8K exception (100" at ≤2 m, per the study); off-axis seats/edges subtend differently (centre approx).

## Sources
- https://www.cam.ac.uk/research/news/is-your-ultra-hd-tv-worth-it-scientists-measure-the-resolution-limit-of-the-human-eye
- https://www.cl.cam.ac.uk/research/rainbow/projects/resolution_limit/
- https://www.which.co.uk/news/article/why-youre-probably-sat-the-wrong-distance-from-your-tv-aF8ts0A1HPLK (seating habits)
