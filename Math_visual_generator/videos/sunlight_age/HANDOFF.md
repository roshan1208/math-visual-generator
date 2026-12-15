# sunlight_age: HANDOFF (chat B, part 1 → continue in a fresh chat B2, 2026-12-15)

## Done (this chat)
- **Narration frozen** (`narrate.py --freeze`): 387.41 s, unchanged. `build/layout_ref.json` written.
- **3D, new:**
  - `sunlight_age_hook.tsx` `mode: "ending"` (`HookEnding`): sunlight lands on a small Earth ("you", on "face"); the Sun
    opens on the whole tangle on "walk" ("set off before the pyramids"); closes on "Eight" → `8 MINUTES`; AMBER
    `THOUSANDS OF YEARS` on "Thousands"; in the last 2.2 s the labels and beam fade, the spin returns to 0 and the real
    SDO frame 0 (`three/public/sa_sdo0.png`, extracted from `sa_sdo.mp4`) fades in. **Checked: last frame = frame 0**
    (Sun disc and Earth match to the pixel).
  - `sunlight_age_tank.tsx` (registered in `index.ts`): our labelled replica, 1 unit = 10 m, 39.3 × 41.4 m cut in
    half, ~8k gold 50 cm bulbs (imperative InstancedMesh, matrices written during render: effects run too late for
    Remotion stills), rock cavern, parallel LIME neutrino streaks, 4 caught events → Cherenkov rings (41°, per-bulb
    instanceColor), our simulated counts map filling over "500 days counted", "our illustration, not the real data".
  - `script.json` `shots3d`: + `sunlight_age_tank` detector → detector:So (fade 0.5/0.5), + hook `ending` → 387.41
    (fade 0.5/0); `off` fade now 0.5/0.5, `loop` 0.5/0.4, `door` 0.5/0.5 (so the 2D dips cover the cuts).
  - Fixes: loop "AS IT WAS" now INK (DIM was unreadable on orange); the lone loop streak had a random 0–2.2 s launch
    offset (never appeared): `Streaks` with `n=1` now launches at t0, heading right.
- **2D `scene.py`, all sections written:** answer (2 seconds? struck → AMBER counter lands on "ten" with the hit;
  linear "light set off … years ago" axis, 10,000–170,000 bar; clay tablet at ~5,200 yr), coin (silver coin,
  heads/tails, 100-flip trace downward = thread, ICE distance on the row, "100 steps away?/50?" struck, 100-walker
  pile with ±10 ticks, "+1 −1 = 0"), root (tiles fill ring by ring to 100, "10 wide", walker at 10, hit on "root"
  ICE), real (rough-sum marker, 1 cm vs < 1 mm hop, AMBER model range, fog bands centre→surface), beam (escape tail:
  limb → Earth, "8 minutes", "you"), honest (violet→warm thread, swallowed/re-made, X-RAYS IN / SUNLIGHT OUT, ICE
  "the trip is real"), thumb (thumbnail + LIME streaks, "tens of billions every second"), night (Earth night side up,
  Sun below, streaks through). Dips at crowd, coin, sun, door. Tiles "from 10" row shortened (no clipping).
  Font has no "→" glyph (renders a box): don't use it in `label()`.
- **Stills sheet for the user:** `build/stills/STILLS_SHEET_B.jpg` (12 new 2D frames, tank, ending, loop).
  **Waiting for the user's OK before rendering.**

## Next (chat B2: `Model: Opus 5.5`)
1. User OK on `STILLS_SHEET_B.jpg` (fix what they flag).
2. **Escape: unverified edit.** Added a free beam from the walk's exit on "nothing" + exit glow, Note moved to the top
   right. Check with `python core/still3d.py videos/sunlight_age out.png 4 286.5 291.5 292.6 --w 960`. The camera
   (`camAround(exitW*0.72, 2.3, …)`) still shows the exit on the face edge; the "breaks the surface" read may need
   a camera from outside the limb.
3. BUILD_CARD step 4: `render.py --quality l --jobs 12` (background) → `core/shot3d.py` → `finish.py` 480p →
   `preflight.py` → draft to the user (ask about the first 45 s) → HD.
4. VISUAL_CARD items still not done: BokehPass rack focus at clock:Five, motion blur, `--scale=2` hero supersample,
   100% crop gate.

## Open issues
- **Word timing glitch:** detector "it made a picture of the Sun out of them alone" is aligned at 357.3–357.5 s
  (all 9 words within 0.2 s). Captions will flash; check preflight's CAPTION frames, and fix in narrate/captions if
  flagged (the tank's map timing uses `p.dur`, not that cue).
- Real photos still TODO (coin flip, hand/face in sunlight, thumbnail): drawn in Manim/3D for now; credits.json has
  no entries for them. Super-K licence still unknown → our map is labelled illustration.
- narrate.py WARNs: no re-hook 137–235 s and 234–320 s (script approved; a viewer question would need re-narration).
- Backup music "Positive Music - The Universe" if the old-timey track fights the awe beats.

## Files to read
`cards/BUILD_CARD.md`, this file, `script.json` (shots3d), Grep `scene.py` / `three/src/shots/sunlight_age_*.tsx`
as needed; `core/BASE_API.md` (Grep).

## Chat B2 (2026-12-15)
- User OK'd STILLS_SHEET_B; escape kept as is (exit glow sits just inside the cut face, not on the limb).
- Fixes: `core/shot3d.py` clamps a shot end < 1 frame past the render (ending 387.41 vs 387.40 at 30 fps);
  `core/narrate.py` `align()` + `collapsed()`: whisper's initial_prompt made it repeat the line past the speech,
  squeezing detector "it made a picture … alone" into 0.2 s; now re-aligned without the prompt (cached audio kept,
  only those 11 words moved, wav identical). Crowd opening (59.4–62.9 s was empty): dot shoots in and stalls, "?" on
  "down", glides into the core block on "middle"; lead brick on "lead". Cut shot hop count right-aligned (was clipped).
- **480p draft:** `videos/sunlight_age/draft_480p.mp4`, preflight FAIL only on format (480p, expected).
  QA flags justified: EDGE/CAPTION in 3D ranges = full-frame Sun / tank streaks by design; STILL in 3D = slow
  camera qa can't see. Weak spots to revisit after user feedback: loop 46–59 s (13 s near-static cutaway),
  tiles 160–171 s (11 s hold), real 252–264 s (thin axis, fill 1.5%), honest 297–301 s (lone dot), ladder
  189 s (headers before numbers), "NEUTRINOS" label enters at the top edge ~319.8 s.
- **Next:** user feedback on first 45 s → fixes → HD `render.py --quality h` + shot3d + finish + preflight.
- **User on draft:** first 45 s good; asked for easier explanation where possible, my fixes, music a bit lower, HD.
  Done: bet panel "IF NOTHING GOT IN THE WAY / ≈ 2 seconds ✓ / light: 300,000 km every second" (was "CLEAR ROAD 2.3 s");
  loop slow push-in + "light from thousands of years ago" + LIME "ONE WAY TO SEE IT LIVE"; tiles: T["ten"] was the
  first "ten" (131 s, row showed 30 s early) → 2nd; 10-wide square with +21/−19 rings and pulsing +1 at 161–171 s;
  real: bigger "5,000 years", 1 cm vs tiny-hop walks; honest opener title + track; NEUTRINOS label clamped; door
  head "NOTHING IN THE WAY". Music: new `mix.music_db` in finish.py (whole-bed trim), set −2 (duck_db −21 kept).
  HD chain running → `sunlight_age.mp4`, log `build/hd_chain.log`.
- **HD DONE (2026-12-15):** `videos/sunlight_age/sunlight_age.mp4`, 1920x1080/60, final_check PASS (0 fail, 0 warn).
  Fixes on the way: hop-walk labels raised out of the caption band; `finish.py` final alimiter 0.84 → 0.68 because
  final_check measures TRUE peak (ebur128 peak=true; its message said "sample peak", now "true peak"): samples were
  −2.0 dBFS but true peak 0.0. QA WARN (49): STILL/EDGE/CAPTION inside 3D ranges are slow cameras / full-frame Sun /
  tank streaks by design; 2D STILLs are short holds on narrated beats; captions.png clean.
- **Next: chat C** (`Model: Sonnet 5.5`, BUILD_CARD step 5 wrap-up: identity, UPLOAD.md, thumbnails v2, authenticity).

## Chat C (2026-12-15): DONE
- `identity.py check` → IDENTITY OK, registered. `UPLOAD.md` written (3 titles, chapters from narration.json, verified math, AUTHENTICITY block with the NASA/SDO real-footage bullet, SDO + music credit, tags, thumbnails, pinned question, settings, replies). `ai_phrases` PASS.
- Thumbnails v2: `thumb_sunlight_age.tsx` (registered in index.ts), `thumbs_v2.json`, `thumbnail_v2_A.jpg` ("NOT 8 MINUTES", cut-open Sun) and `_B.jpg` ("STUCK INSIDE", tangle macro). Start with A.
- Reel queued (#30 in `.claude/skills/reel/SKILL.md`); SERIES row 24 = built. Authenticity (lean): no re-render proposals.
- Open for the user: real photos (coin, face, thumbnail close-up) still drawn, not real; playlist name in UPLOAD.md is a guess. Next: `/reel sunlight_age` in a fresh chat.
