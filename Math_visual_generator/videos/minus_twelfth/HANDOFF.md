# minus_twelfth: HANDOFF (chat B done → chat C wrap-up)

Next prompt: `Model: Sonnet 5.5. Continue minus_twelfth from videos/minus_twelfth/HANDOFF.md (chat C, BUILD_CARD.md).`
Chat C = BUILD_CARD step 5 (identity register, UPLOAD.md, thumbnails v2, SRT, authenticity, SERIES.md built). See "FINAL" at the end.
Chat B3 = swap music to The Rising + lane upgrade (2:19–3:43) → 480p draft → user OK → 4K final (see the end of this file).
(Opus, /effort high while fixing the 3D look; the stills fixes below come first.)

## Done (chat B part 1, 2026-12-24)
- **Voice changed to `kokoro:af_heart`** (user request mid-chat; script.json + identity.json, identity check OK).
  Narration frozen on af_heart: **6:31** (end 390.61), step one 0:26, turn 2:14. One engagement WARN (64 s without
  a re-hook from 4:54 = any_fog → plates); script is user-approved, left as is.
- song.parts (6) + `mix.duck_db -21`. New core feature **`song.marks`** (core/narrate.py): a level change on a word
  inside a part (`{"at": "road:Watch", "gain": 0.05}` = near-silence on "Watch the gap … It never changes";
  `subtract:Step` low under the algebra). Part 5 from bar 174 (swell on "one twelfth below it").
- fog_data.py → three/src/shots/data/minus_twelfth_fog.json (3 fogs, gap → −1/12 asserted).
- 3D heroes, registered in shots/index.ts (direct comps like pizza_table; no kit/heroes adapters needed yet):
  `minus_twelfth_road.tsx` (modes open, fog, anyfog, print, ending, plate), `minus_twelfth_lamp.tsx` (lamp, letter),
  `minus_twelfth_plates.tsx`. script.json `shots3d` has all 8 ranges (ending ends at narration end 390.61: update
  if re-narrated).
- scene.py (MinusTwelfth, 2D, written by a sub-agent; clock-driven, all cue words): every section; hits on
  subtract:twelfth, zero_one:Zero, road:twelfth; dips doubt:So, plates:And, ending:So.
- Ramanujan photo real/ramanujan_opc.jpg, Commons PD-UK-unknown + PD-US-expired, credits.json logged.
- core/stills_multi.py: `--timeout=120000` (heavy 3D frames timed out at 30 s). **Its times are ABSOLUTE video times.**
- Stills: `build/stills_2d.png` (18 frames) + `build/stills_3d.jpg` (8 shots). **Approved by the user 2026-12-24,
  together with fixes 1–4 below** (no extra notes). After the fixes, re-check those frames yourself; no second user
  stop is needed before the render.

## Fix list from my own review of the stills (do these after the user's notes)
1. **Fog road (THE PROOF SHOT, road + any_fog) is too dark and murky**: numerals hard to read, fog a grey smear,
   no horizon. Look-dev: lower/longer view with the horizon glow in frame, brighter key + exposure, numerals' dimming
   must read (near bright, far ghosts), fog as soft layered banks, not one blob. Highest priority.
2. **Ending wide crane is too dark**, road a thin line, fingerprint tiny: crane lower (el ~40, dist ~30), brighter.
3. **Letter**: handwriting too faint; darker, thicker ink; the −1/12 must read red at 480p; paper slightly blown.
4. **2D gap graph (road from "But")**: the dots sit visibly off the curve on both sides, reads as "wrong data".
   Rethink: e.g. plot total − curve directly (dots settling on a red −1/12 line), or keep one dot + curve with the bracket.
5. Road split-screen left panel is a 2D placeholder: replace with a still of road `plate` mode (props N, shape).
6. 2D under the lamp/letter cuts: match the 3D end frames now that minus_twelfth_lamp.tsx exists (lamp ends top-down
   on the 1, −1, 1, −1, ½ row at x = −2.3 + k·1.15).
7. Sub-agent's known issues: small graph readouts/lane ticks (< 56 px), plain plates silhouette (doubt:Today),
   shuffle 0.693 label overlaps old arcs.
8. Number line (open): the road behind is still busy; maybe dim more.

## Chat B2 progress (2026-12-24)
Fixes 1–8 DONE and re-checked on stills (build/stills_3d.jpg regenerated; 2D peeks checked in chat):
1. Fog road: sky-dome shader (cool glow + thin band at the horizon, strongest down the road) with distance fog = HZ
   colour so the far road dissolves into it; exposure 1.3, key 3.4, hemi 0.85; matte ground (a 0.55-roughness ground
   blew a white key-light hotspot); fog = 3 flat layered banks per tile with gaps; FOGCAM low/long (el ~10) with the
   horizon in frame (fog + anyfog).
2. Ending crane: wide = look tz(10), dist 24, az 26, el 34; fingerprint printScale 1.9; racer arcs → RacerLane
   (12 alternating half-ring hops of 1 − 1/2 + 1/3 … on a side lane).
3. Letter: ink #0E0E16 fill+stroke; the −1/12 is a separate unlit red plane (redTex) so the warm lamp can't turn it
   orange; lamp 0.62 on the letter; envelope moved off the equation.
4. Gap graph rebuilt (L_graph): on "Watch" the curve is subtracted (curve flattens onto the axis, dots ride along), the
   y axis zooms about the zero line, dots settle onto a red dashed −1/12 line; window runs out to N = 24; bracket +
   "1/12" on "twelfth". Readouts removed.
5. Left panel = real 3D plates: `plates.py` renders build/plate_clear.png (= fog shot's last frame) + plate_fog.png
   (N 8) at 3840; scene `plates()` shows clear full-screen under the 3D fade, shrinks to GRAPH_L while fog dissolves in.
6. Lamp cut: 2D row starts on the 3D end geometry (dark slabs at x = −3.33 + 1.655k, 1.6 × 1.32), fully visible on
   the cut, eases into the 2D row, flips white once in place; backdrop window ends before the cut.
7. lane_line labels h 0.32; flag values on a dark pill (0.693/0.347 no longer cross arcs); plates_sil now has waves
   outside / standing waves inside.
8. Number line dim 0.6 → 0.78.
Backups of the pre-B2 3D files: scratchpad only (not kept).
QA pass after render l (2026-12-24): any_fog insets rebuilt in the same 'total minus curve' form (they had the old
scattered-dot look); riemann lane in at ri_and+0.35 (empty frame); road bracket lands on "twelfth" (music hit);
light pulses run down the three fog shapes (STILL 309); lamp stage fill (hemi 0.7, rim 1.1, env 0.22) so the lamp
reads with the bulb off (was the 16.8 s near-black); ending low shot creeps + slow orbit after the crane; fog and
plates cameras ease-out (moving from frame 0). Draft: build/preview_480p.mp4.
Accepted QA notes: EDGE/CAPTION inside 3D ranges (the road/plates run through the frame by design); EDGE 90.75 (push
toward the middle step crops the outer panels on purpose); EDGE 215.5 (riemann towers run off frame = infinite);
HIT 84.82/171.73/290.82 (cards/bracket land on the word; QA measures small area change); SPARSE on thin lanes.
Bridge 253–255.5 (into the 3D road): backdrop at full strength (was a faint empty frame).
**480p draft PREFLIGHT WARN, all justified** (build/preview_480p.mp4, 2026-12-24): 0 OVERRUN; final_check PASS
(loudness/peaks/dead air OK); near-black 16.5 s = the two red −1/12 cards (84–87, 292–294, lit card on a dimmed
picture) + end-screen dim 379.5–390; EMPTY 192.75 = riemann lane drawing in (1.5 s); STILL 375.5/380 = final card +
end screen. **Waiting for the user's verdict on the draft (first 45 s).** Then: render.py --quality k (4 jobs) →
shot3d.py → finish.py → preflight on the 4K file → stop at final PREFLIGHT PASS (chat C = wrap-up).

## Next (chat B2)
Fixes 1–4 (approved) + 5–8 → re-run stills for the changed shots → `render.py --quality l --jobs 12` → `shot3d.py` (check for 30 s
timeouts in the full render too) → finish 480p → preflight → show the 480p draft (ask about the first 45 s) → final 4K.

## Open issues (from chat A, still open)
- Plates: keep "NOT TO SCALE · GAP ~1 µm"; narration says "a cousin of it" (1/120), never that plates measure −1/12.
- Claim look preset core/looks/number_road.json when the video ships.

## User verdict on the 480p draft (2026-12-24)
"Background music is not fitting at all ... rest look good, but you judge if this is the best we have."
- Music: Thunderstorm (storm bed + thunder crashes) is out. Library has no usable unused track (Suspense Builder is
  20 s; Deck the Halls is Christmas). Candidates outside the last-10 rule, auditioned on the real 0:00–0:50 (picture +
  voice + track, sidechain-ducked): build/audition/1_The_Rising.mp4, 2_Our_last_moments.mp4, 3_Eyes_of_Glory.mp4.
  **User picked 1 = Aakash Gandhi - The Rising (2026-12-24).** (91 BPM; quiet intro to bar 7 ≈ 20.4 s, builds at 31 s; 179 s long, so loop parts like infinite_hotel v2.) Then: `music_grid.py` on it, rewrite script.json
  song.parts/marks (faint under the cold open, swell on the first −1/12 at 7.6 s, low under subtract, near-silence on
  "Watch the gap … It never changes", full from "one twelfth below it" 290.8), update identity music + `identity.py
  check`, `narrate.py` (TTS cache reused, do not --freeze a new voice), finish 480p, preflight.
- My visual verdict: 3D hero shots and the proof stretch (road/fog → gap graph → insets → fingerprint → plates) are at
  the channel's top level. Weakest = the 2D middle 2:19–3:43 (race/shuffle/riemann lanes: thin grey line art on
  near-black, QA SPARSE 20 s) and the 0:25–0:27 dim lamp before "Switch it on". Upgrade worth doing before 4K:
  brighter/thicker lane arcs with a glowing travelled path + a lit puck, lanes on a faint stone strip (the road's tile
  language); see L_race / L_riemann / Lane.draw.

## Chat B3 progress (2026-12-24)
- **Music = Aakash Gandhi - The Rising**, bpm 91 (bar 2.637 s). song.parts: 0 = own faint intro (src 9.89) under the cold
  open; 1 = bar-11 build (30.989) cut on the first −1/12 (fade 0.3), mark low 0.28 on subtract:Step; 2 = finale section
  (136.485) on the proof result; 3 = bar-27 full entry (73.19) on "Zero"; 4 = lighter mid section (52.09–73.19 looped,
  0.4) from "Exactly half", mark 0.05 on road:Watch; 5 = end_at 170.772 → finale_bars 37 puts bar 27 (73.19) exactly
  on "one twelfth below it" (289.76), breakdown under the plates, finale section from ~353 into the ending.
  Re-narrated (cache, no freeze): **end 387.34** (was 390.61); shots3d last end updated.
- **Identity:** music shared with infinite_hotel → 5 axes (TOO CLOSE). No transition alone passes (each hits another
  video); fixed with transition dip → **shutter** (accent RED, scene's 3 transitions) + texture mottled → **lines**
  (5% scanlines, near-invisible on black). identity.json brief note says why. IDENTITY OK.
- **Lane upgrade** (Lane.draw + lane_line): lanes on a strip of stone slabs (0.42 high, 1.0 slabs), engraved line
  #9A9A9A 3 px, ticks/labels brighter, labels below the strip; recent 8 hops 4.6 px + 14 px glow underlay, older hops
  3.2 px at 0.62; lit puck (halo 0.48/0.29, core 0.15) + a light pool on the strip that fades as it hops.
- Lamp 0:25–0:27 checked on the old draft: reads (lamp on lit wall from "Step one"); only the 0.5 s cross-fade is dim. Left.
- **480p draft v2 (The Rising + lanes): build/preview_480p.mp4, 6:27.** render l 0 OVERRUN; shot3d spliced 8; PREFLIGHT
  WARN, all justified: final_check PASS (loudness/peaks/dead air), verify PASS; near-black 15 s = the red −1/12 cards +
  end screen; CAPTION/SPARSE inside 3D ranges (25, 35, 238, 300–323, 328 plates, 374 end screen) as accepted before;
  HIT 84.05/289.76 (card/bracket on the word); SPARSE 191.75 = single riemann lane (now on its stone strip).
  Contact sheet checked: lanes read, shutter at doubt:So shows the red lips.
  **Waiting for the user's verdict on the music + lanes.** Then: render.py --quality k --jobs 4 → shot3d.py → finish.py
  → preflight on the 4K file → stop at final PREFLIGHT PASS (chat C = wrap-up).

## FINAL (chat B3, 2026-12-24): user OK'd draft v2 ("go ahead")
- **videos/minus_twelfth/minus_twelfth.mp4 = native 4K final** (3840×2160/60, 2.13 GB, 6:27; render k 51 min, 4 jobs).
  Don't commit it.
- **Final PREFLIGHT WARN, all justified:** final_check PASS (0 fail; loudness/peaks/dead air OK), verify PASS,
  captions PASS. WARNs: near-black 18.2 s = the two red −1/12 cards + end screen (lit card on a dimmed picture);
  SPARSE/CAPTION inside 3D ranges or on the single riemann lane (as accepted before); STILL 46.25 (3.0 s: the slid
  rows held while "Now add the columns" is said), STILL 93.75 (3.2 s: the 1-row hold before zero_one's per-word glows),
  STILL 202.0 (3.8 s: the racer closing in on 2 in tiny hops = the narration); HIT 84.05/171.08/289.76 (card / bracket
  slides lane 1 → lane 2 / road bracket land on the word; QA measures a small area). The new 4K STILLs were under the
  threshold at 480p; frames checked.
- For chat C: music credit = Aakash Gandhi - The Rising (YouTube Audio Library; check the library's credit line).
  Ramanujan photo credit in credits.json. Claim core/looks/number_road.json when registering. Plates note stays
  ("NOT TO SCALE · GAP ~1 µm"; narration: plates measure a cousin, 1/120, never −1/12).

## Chat C DONE (2026-12-24): wrap-up complete, video `built`
- identity.py check → IDENTITY OK (note: steady structure 3rd in a row, fine); `register` done; look core/looks/number_road.json
  already claimed (used_by minus_twelfth).
- UPLOAD.md: titles (1 = "Does 1 + 2 + 3 + … = −1/12?"), description (16 chapters, all ≥ 10 s; math bullets incl. ζ(−1) and
  the hard-cutoff note, checked with mpmath; sources; HOW THIS VIDEO WAS MADE + real-photo bullet; music The Rising), tags,
  pinned comment (0:20 bet + 4:42 gap), settings (end screen point_nine from 6:07, card 3:42 → infinite_hotel), 6 replies.
- Thumbnails v2: three/src/shots/thumb_minus_twelfth.tsx (registered in index.ts) + thumbs_v2.json → thumbnail_v2_A.jpg
  ("NOT A TYPO", road of numbers on grass/sky, red −1/12 tile) and _B.jpg ("HE WASN'T MAD", the 1913 letter on violet).
  Start with A. Sheet checked at phone size and in the channel row.
- minus_twelfth.en.srt (214 cues). ai_phrases PASS. Authenticity (single-video): OK, no proposals.
- No reel: the answer needs the fog/leftover concept (REEL_CARD gate). SERIES.md Done + IDEAS_NEXT15 row → built.
- After upload: 48-hour check into videos/minus_twelfth/NOTES.md (BUILD_CARD "End screen + 48-hour check").
