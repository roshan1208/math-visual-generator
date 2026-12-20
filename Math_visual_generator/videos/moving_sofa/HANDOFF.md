# HANDOFF: moving_sofa (chat B3: stills OK'd, 480p draft done + preflight clean; WAITING for the user's notes on the first 45 s)

## Done in chat A (2026-12-20)
Script approved (`script_review.md` stamped), `verify.py` ALL PASS, `shots.json` plan (device = THE CARVING, colours,
4 scene hits, 3 shutters, corner notes, per-section beats). Look paper_lab claimed (3D hero only). Baek's proof was
still not formally peer-reviewed in May 2026; the narration hedges this. Re-check before upload.

## Done in chat B part 1 (2026-12-20)
1. **`sofa_geom.py` → `build/sofa_geom.json`** (about 4 min, re-run only if the geometry changes). Hammersley is exact
   (π/2 + 2/π = 2.2074). Gerver is solved numerically (Kallus–Romik: maximise the area of strip ∩ 60 or 120 hallway
   poses, L-BFGS with an analytic edge gradient): N = 15/30/60/120 gives 2.2584 / 2.2391 / 2.2293 / 2.2244, an excess
   that halves as N doubles. **Richardson extrapolation gives 2.21955 against Gerver's 2.21953 (asserted).** Plan
   views match: both are symmetric, x spans ±1.637 (Hammersley) and ±1.62 (Gerver), 0 ≤ y ≤ 1.
   - JSON: `hammersley.poly` (71 pts), `hammersley.corner_path` (61 pts, the bite arc), `gerver.poly` (263 pts from
     N=120, about 0.2% over the true area: draw it, but always *display* 2.219), `gerver.poly_n60`,
     `gerver.poses` (60 × {a, c}: the carve ghosts), `gerver.corner_path` (120 pts, the "smarter path"),
     `hallway_local`.
   - **Frame convention:** the sofa frame is the strip 0 ≤ y ≤ 1, with the flat side and bite on y = 0 (the inner
     wall). Pose = hallway L (local: horizontal arm x ≤ 1, 0 ≤ y ≤ 1; vertical arm 0 ≤ x ≤ 1, y ≤ 1; inner corner at
     the origin) rotated CCW by a, then shifted so its inner corner is at c. In the **world** (fixed hallway) the sofa
     at angle a is p ↦ R(−a)(p − c): it turns clockwise, moving along the horizontal arm, then down the vertical arm.
     Hammersley motion: c(a) = (2/π)(cos 2a, sin 2a). Slide phases are pure translations at a = 0 and a = π/2.
2. **Music swapped** (the handoff's open issue): Suspense Builder is a 20 s riser, silent for its first 7 s, and
   would loop 14 times. Now **Patrick Patrikios – Away** (154 s, 84.5 bpm; 1 earlier use, gravity_tunnel; not in the
   last 10). `script.json` now has `bpm` plus an 8-part `song` (faint intro → 0.6 on rules/champion → 0.3 from
   "twice" through the tries → 0.3 at the bite (hardest step) → 0.42 tradeoff/carve → 0.7 on "nine" → 0.8 on
   "best" → the song's own ending from "Back"). The reason is in `identity.json` brief.music.
3. **Narrated** (`core/narrate.py`, then `--freeze` → `build/layout_ref.json`). The video is **4:15** (end 255.41 s).
   The second layer, biggest, starts at **2:06** (gate 2:30 OK). Engagement OK: the longest stretch without a
   question or hit is 51 s. Section voice starts: hook 0.5, rules 13.4, champion 24.3, wonder 38.6, longbox 48.2,
   halfcircle 58.9, split 77.3, bite 96.2 (a 3.9 s gap after split, there to land the cut on the grid: the rewind
   animation must fill it), tradeoff 113.9, biggest 126.4, carve 139.7, gerver 156.8, phone 178.7, proof 189.0,
   baek 213.3, ending 232.7.
4. **Identity check failed, now fixed → IDENTITY OK.** card_shuffle, infinite_jar and point_nine shared 5–6 axes,
   because structure `steady` is shared by nearly everything. These were the only passing combos: **grade 1 → 4**
   (muted, bloom 0.15, saturation 0.9), **fonts → Rockwell / Consolas**, **trailer → under**. Hits are still sparks.
   Applied to identity.json and script.json. Fonts in the scene come from STYLE (MATH_FONT/MONO), so nothing is
   hard-coded.

## Done in chat B2 (2026-12-20)
1. **`scene.py` (class `MovingSofa`), 2D first pass, every section.** All frames are pure functions of the clock
   (redraw), so `peek.py` shows them exactly as they render. Stations along world x: rules 0, long 20, half 40, split 60,
   trade 80, carve 100, proof 120. Hallway stations: `sv(st, local)` (S = 1.5, inner corner at y = -0.9). **The screen
   mirrors y**, so the hallway turns UP, away from the caption band, and the sofa's flat side and bite face up. Carving
   station: `cv(sofa_frame)` (SC = 1.9, flat side at y = 1.0); shading = stacked translucent wall regions per pose
   (`pose_data`: box minus pose, precomputed with shapely) + ICE ghost walls. HUD (screen space): the FLOOR scoreboard
   (`score(t)`; Gerver's value **truncates** to 2.219, as verify.py checks), TRY 1–4 titles, recap tiles, corner notes
   (top right). Hits: twice, bite, nine, best. Shutters: rules:A, longbox:Let's, biggest:Here. Not rendered yet.
2. **`build/stills_2d.png`**: 15 key frames at 1600 px (rules tip, square, long box jam, hinge, split hit, bite trail,
   best gap, carve mid-stack, carve done, gerver 2.219, phone, proof ?, baek lock, two paths, champion > 2x).
   **Not yet shown to the user.**
3. **"Eighteen pieces":** the numeric boundary can't be split into Gerver's 18 real sections: grouping its edges by
   carving wall and motion phase gave 21–92 noisy runs. So the scene draws no breakpoints: the outline traces while a
   "1 → 18 pieces" count ticks. Don't fake the breaks.
4. **`script.json` `shots3d`** wired for `moving_sofa_hall`: hook 0 → 13.33 s (cut inside the rules:A shutter's
   covered window, 13.27–13.39), swing champion:watch → champion:About, wonder → wonder:Cutting, ending → 255.41.
   Hook and ending ends are fixed seconds: re-check them after any re-narration.

## Done in chat B3 (2026-12-20)
1. **`bake3d.py` → `three/src/shots/data/moving_sofa.json`**: furniture split of the exact Gerver plan (shapely): back band
   0.17 m along the outer edge, 3 seat cushions (cut at x = ±0.98), base + piping ring, 10 legs, the bite polyline, 62
   poses (GPOSES with a = 0 and a = π/2 end poses added, so `poses[31]` = GPOSES[30]), corner_path. Pieces are pre-shrunk
   by their bevel size (three's bevel grows them back), with convex corners rounded. Re-run after sofa_geom.py.
2. **`three/src/shots/moving_sofa_hall.tsx`** (registered in index.ts; typechecks clean). The hallway is a **1 m trench
   cut into a dark slab** (#2A3036 top, pale plaster sides, oak floor), not free-standing walls: from above it reads as a
   plan like the 2D, and 3/4 views stay readable. **All 3/4 cameras sit on the OUTER side (az ≈ 45–60°)** looking back
   over the sofa's back into the bite. From the inner side the corner block hides the bite (tried, rejected). Daylight
   from above/+X, soft PCF shadows, RoomEnvironment at 0.35. Modes: `hook` (close-up on the bite edge → hero by 3 s →
   "bite" glow + "the bite" pill → swing glimpse on "smaller" → rise to TOP_RULES = the 2D rules frame at 13.3 s, checked
   to match), `swing` (slide in on "It", swing ending on "slides", slide out), `wonder` (poses[31], glow, push),
   `ending` (hero → top-down in the sofa frame (bite up, like the carving station), slab sinks, dusk; "path": 60 ICE
   ghost hallways + corner trace (SVG, projected); "needs": card "The bite is the corner's path"; "One": dims 50%).
3. **`build/stills_sheet.png`** (1600 px): 8 3D frames on top + `stills_2d.png` below. **Shown to the user; waiting for OK.**
   Stills tool: `python core/still3d.py videos/moving_sofa out.png <shot#> t... --w 800` (about 1.5 min a call; parallel
   calls are fine, the webpack cache warnings are harmless).

## Done in chat B3, after the stills OK (2026-12-20)
- 480p draft: `build/moving_sofa_480.mp4` (render l → shot3d → `finish.py <dir> build/render/silent.mp4 build/moving_sofa_480.mp4`
  → preflight --video). Preflight: qa 0 flags, captions PASS; the only FAIL is the 480p format (expected for a draft).
  The HOOK/SPARSE/HIT lines printed before it come from the 2D-only render under the 3D shots (0–13.3, 28–33.9,
  232.7+) and don't apply to the spliced video.
- Fixes from the first preflight: a caption scrim (`CapScrim`) in every 3D mode; the carving-station floor fill (CBOX,
  INK 0.07) now fades on "phone" (its edge showed as a light rectangle at 186–190 s); "Joseph Gerver, 1992" moved above
  the sofa (cv(0, −0.95)); proof ruler `ry` = −1.45 + (v − 2)·8.6 and Gerver's sofa lifted to −0.35 (out of the
  caption band); punch on "hits" 0.05.

## Next
Apply the user's notes on the 480p draft → HD: `render.py --quality h --jobs 12` → `shot3d.py` → `finish.py videos/moving_sofa`
→ `preflight.py videos/moving_sofa` → fix every FAIL, justify every WARN → HD PREFLIGHT PASS → stop (chat C wraps up).

## Known 3D nits (fix at QA if the user agrees)
- Hook 0:00 close-up is mostly flat lime fabric (no weave texture); the slab top is plain matte.
- Swing frame: the bottom ~35% is empty slab (it's where captions go, so it's acceptable).
- Ending: ghost lines are drawn at seat height (0.42 m), so they sit a few px off the 0.72 m back edge in perspective.

## Known 2D nits (fix after the user's review, or at QA)
- Phone frame: the "phone, to scale" label sits tight against the sofa edge; the Gerver-minus-Hammersley sliver flash
  is hard to see at zoom 2.0.
- Baek lock: "Gerver's sofa 2.219" and "the best possible" stack close together.
- Carve shading: far from the sofa only a few poses cover a spot, so it stays light; consider more alpha per pose.
- The tip-up ghost is a plain stood-on-end rectangle; ok for a calm beat.

## Open issues
- The half circle pivots on the **inside** corner (flat side on the inner wall). verify.py checks this.
- The 3D sofa uses the Gerver poly, accurate in plan view (or Hammersley where the script means the bitten sofa
  from the build-up: champion is Gerver's).
- End pointer: infinite_hotel (published) → the end screen's video element.
- Reel = reel #2 in REEL_STATUS (its own `/reel moving_sofa` chat later).
- `shapely` was pip-installed in chat B (sofa_geom.py and bake3d.py need it). matplotlib isn't installed (use PIL).
