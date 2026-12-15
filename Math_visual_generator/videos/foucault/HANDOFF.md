# foucault HANDOFF (chat B DONE, 2026-12-15) → chat C (wrap-up) in a fresh chat

Prompt: `Model: Sonnet 5.5. Continue foucault from videos/foucault/HANDOFF.md (chat C, BUILD_CARD.md).`

## Chat C starts here
HD `videos/foucault/foucault.mp4` built; `core/preflight.py videos/foucault` → PREFLIGHT WARN: final_check PASS
(format, loudness, dead air), captions PASS; qa WARNs = the same list justified under 'chat B part 3' below (EDGE/
CAPTION in 3D spans, SPARSE line diagrams, HIT 'Only', 3–6 s STILL holds). Contact + captions sheets checked.
Do BUILD_CARD step 5 (identity check/register, UPLOAD.md with credits + expert lines from 'Open issues', two v2
thumbnails, queue the reel, authenticity check, SERIES.md → built). Chapters from `build/narration.json` (frozen).

## Done (chat A)
identity.json, script.json (approved 2026-12-15), verify.py ALL PASS, script_review.md, shots.json (plan).

## Done (chat B part 1)
Look `brass_dome` (claimed), real footage/photos in `real/` + `credits.json`, narration (`build/narration.json`, NOT
frozen, end 319.35 s), 3D comp `three/src/shots/foucault_globe.tsx`.

## Done (chat B part 2)
1. **foucault_globe polish:** brighter oceans (emissive map + additive `#24404c` lift sphere), proof labels lifted clear
   of each disc's on-screen radius (`labels[].disc`), TOP camera dist 3.2 on the pole + arc w 0.04 at lat 79, wire 0.25
   and tilted to the bob. **Bug fixed:** `camOf` now turns the look point with the globe when the camera rides it
   (`ground`); before, every riding close-up (hook, finale) slid off Paris.
   New branches: cold-open ends with a slanted AMBER-edged wipe into the hook footage's first frame (`Wipe`,
   `fc_hook0.png`); hook opens on the floor photo and dissolves into the Paris close-up (`CLOSE(dist)` view);
   pole opens with the scale_journey zoom (floor photo → Paris close-up → `MID` → pole); `finale` branch zooms WIDE →
   Paris close-up, AMBER '3/4 TURN A DAY', floor photo fades in at the end. loop/wonder: `ground 0.95` + spin offset so
   Paris and the '?' pins stay on the visible side; falsewin pull-back frames Paris; connect rises to el 72 (dist 6.6) so the whole
   latitude circle shows; check 'GAP: 0' is screen-fixed.
2. **New `three/src/shots/foucault_real.tsx`** (registered `foucault_real`): modes `hook` (footage → floor photo
   push-in), `history` (fc_wide footage → dome photo tilt-up → pull back to the whole column, ICE dashed wire line +
   '67 m OF WIRE'; corner note "Today's bob is a replica"), `finale` (floor photo → fc_close footage, AMBER ring hit on
   "Foucault", LIME 'FLOOR' arc arrow (near edge moves right = counterclockwise from above), title card
   'THE FLOOR IS TURNING', footage dims under it). Shared helpers `GRADE`, `Vignette`, `FloorPhoto`, `Wipe` live in
   foucault_globe.tsx (one-way import).
   Media in `three/public/`: `fc_hook.mp4` (src 61–66 s), `fc_close.mp4` (128–138.2 s), `fc_wide.mp4` (49–54 s), all
   cropped `crop=1200:675:360:54` (removes burnt-in date + FizFilm mark; picture is 4:3 pillarboxed at x 240–1680),
   lanczos 1920×1080, H.264 crf 16; `fc_hook0.png`; `fc_floor.jpg` (= floor_2023), `fc_dome.jpg` (dome_2016 cropped to
   1830 px wide, credit text removed).
3. **script.json shots3d: 12 spans** (0 cold, 1 real hook → hook:Its, 2 globe hook → myth, 3 real history
   history:Weeks → loop, 4 loop → twist, 5 pole → equator:Picture, 6 proof → curve, 7 area → connect,
   8 connect → paris2:floor, 9 check → finale, 10 globe finale → finale:Foucault, 11 real finale → 319.35).
4. **scene.py first pass** (class `Foucault`, all redraw/clock-driven): dials (myth guess dial + ROSE stamp → three bust
   dials 32/24/NEVER, stamp cracks on "never"), history (1851, Léon Foucault, invitation card "REPLICA"), twist (star
   field turns with the swing, then floor turns, AMBER ring hit on "floor"), keys (top-view figure turns, swing stays,
   TRY IT), log_ant (ant + ICE arrow on a rolling log, then equator floor NO TURN), recap (record | ? | log), split
   (spin arrow slides to Paris, UP/FLAT parts with record/log icons), share (quarter globe + bar, 75% ≈ 3/4 = sin),
   payoff (floors at full / 3/4 speed, 24 h bar + 1/3 → 32 h), curve (flat square loop ✓ | ball octant 90°, fill on
   "wraps"), dial2 (paris2: floor 1 turn LIME, swing 1/4 ICE, AMBER 3/4 wedge, ≈ 32 HOURS). Wipes at keys:Try and
   recap:The (the other two planned wipes fall inside 3D spans). peek checked: frames read, nothing in the caption band.
5. Stills: `build/stills/` (peek1–5.png 2D, shot*.jpg 3D). New helper `core/stills_multi.py` (one bundle, many
   shots): `python core/stills_multi.py videos/foucault videos/foucault/build/stills "1:3.0,6.0;5:85.7,99.8"`.

## Done (chat B part 3, 2026-12-15)
- User OK'd the stills sheet (after fixes: share bar block moved left so '= sin(latitude)' fits, ant 2.3× + back-side
  0.4, 'PARIS · 3/4 SPEED' spacing, log 'NEVER SPINS' / 'EQUATOR FLOOR' fades staggered).
- Pace 2.78 w/s kept (user). Re-hook approved: paris2 now opens "And Paris? Its loop wraps…". Narration FROZEN
  (`build/layout_ref.json`), end 319.35 s, engagement ok (56 s max).

- 480p draft `build/draft_480.mp4` built (render l → shot3d → finish). Fixes after the first draft: walk sections get a
  follow camera (`followV`, dist 4.4, blends in from walk1:'Walk', walk3 still ends on TOP) + walker/arrow ~1.6× (ghost
  arrow too) — was a 23 s static wide with a pixel-size arrow; proof slow orbit after 'degree' (−2.2°/s); 2D split
  globe and curve flat floor sit centred until their partner arrives; split 'PARIS' moved inside the globe, 'YOUR
  FLOOR' right of the line.
- Draft preflight: only FAIL = 480p format (expected). WARN reasons (qa): EDGE/CAPTION all in 3D spans (full-bleed
  footage, globe close-ups; captions.png PASS). SPARSE 66/74 (twist star field + dial, sky is the reference), 125
  (split) / 223 (curve) = thin line diagrams, now centred; 158 payoff dials before bars. HIT 'Only' 100.6 (3D: the
  other two discs fade out, the change is the point). STILL 3–6 s: 139.8 split flat-part beat, 192.8 stranger "just a
  round Earth", 203.5 walk2 turn-left pause, 218 walk3 end, 238/242 area labels, 249.8 connect "its swing is that arrow".
- User approved the 480p draft incl. first 45 s ("its good", 2026-12-15). HD render started (render h → shot3d →
  finish → preflight; logs `build/*_h.log`).

## Old next list (chat B, all done)
1. **User's OK on the stills sheet** (`build/stills/STILLS.jpg`) + these questions (asked in chat, record the answers):
   - narration pace 2.78 w/s voiced (above SCRIPT_CARD 2.4–2.6, same as sunlight_age at the approved −2%): keep?
     Then `python core/narrate.py videos/foucault --freeze`.
   - narrate.py warns 79 s without a re-hook from 231 s: proposed line (needs approval before changing the script).
2. Fix whatever the user flags, then BUILD_CARD 4: `render.py --quality l --jobs 12`, `shot3d.py`, `finish.py` 480p,
   `preflight.py --video <480p>` → show the draft, ask about the first 45 s → HD → preflight PASS. Stop (chat C next).
3. Known soft spots to look at in the 480p draft: hook floor photo shows the glass table (the 3D close-up has none, a
   dissolve covers it); area → connect and check → finale are hard/dip cuts between globe views (no wipe); equator 3D
   ends with the disc at the limb before the log; keys has no real clip (Manim figure only, allowed by shots.json);
   2D split/share leave the lower third empty (captions sit there, fine).

## Open issues (unchanged)
- Description credits: footage CC BY 4.0 (Zátonyi Sándor ifj.), dome photo CC BY 2.0 (Willem van Valkenburg), floor
  photo CC0 (Benoît Prieur), Earth texture gtr_earth.jpg (confirm source in sunlight_age/credits.json). Note in the
  description that today's Panthéon bob is a replica (on screen too).
- Song gains are first guesses; tune after narration freeze.
- Expert lines for the description: sidereal day 23 h 56 min, 360°·sin(lat) per sidereal day, parallel transport /
  holonomy, cap area 2π(1 − sin lat), southern hemisphere counterclockwise.
