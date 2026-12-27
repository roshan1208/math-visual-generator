# HANDOFF: pizza_size (chat B done 2026-12-22: 4K final + preflight; next = chat C wrap-up)

## Done (chat A)
Script approved 2026-12-21; identity.json (IDENTITY OK); verify.py ALL PASS; script_review.md; shots.json; look `core/looks/late_order.json`.

## Done (chat B part 1)
- Music: `"hit": "Nine"` added to `ending` (7 song parts, 7 hit words). Narration done and **frozen** (`build/layout_ref.json`), end 307.28 s, 2.41 w/s speaking.
- Geometry `pizza_geom.py` → `build/pizza_geom.json`; 3D hero `three/src/shots/pizza_table.tsx` (`open` / `crust` / `ending` + plates). Layout S = 0.27 units/inch, row y = 0.25, x = −5.15 / −1.75 / 3.75.

## Done (chat B2, 2026-12-21)
- **Plates** (`build/plates/make_plates.py`, re-run it if the 3D look changes): every plate comes from the **TOP camera itself**, so the 3D↔2D cuts match. `table_top.png` = an empty table, a 1.15× wider view of TOP (prop `over`), shown at true scale (world ±8.18 × ±4.6) so 2D camera moves have margin. `pizza_top_0..2.png` = each hero pizza alone (prop `which`), transparent, rendered at 4800×2700 from TOP and cropped to a 1.05 d square. Plate.tsx changed accordingly.
  - Lesson: a pizza plate shot from straight above itself had its own glossy hotspot (specular depends on the view) and didn't match; the 3D shots also draw a CapScrim (bottom 28%), now drawn in 2D too (`scene.scrim()`, stacked vector bands; an RGBA-gradient ImageMobject drew flat). Measured at the count:Cut: 3D 25.55 vs 2D 25.62, mean abs diff 5.7/255; pizzas and table within 1–4 levels (`build/stills/cut_compare.png`).
- **scene.py** (class `PizzaSize`, 1263 lines, first pass): clock-driven `redraw` layers with z-order (plate −20, pizza images −6…−5 with per-pizza box/corner layers just under/over, scrim 0.5, tiles 1, text 3, cards 4, HUD 6). Pizzas are keyframed `Track`s (x, y, d, o, m) driving one ImageMobject each (A, B, C + four 8-inch E's for the test).
  - Tile pile: grid cuts, edge-bit flash, count wave, ICE/AMBER count tints tied to the counters, the 226-tile pour (holes left behind, arcs, lift shadows), the 57 leftover rim cells glowing, the slivers flying into a quarter of a ghost 12-inch, reset for the wonder. Generic `pile()` + `pour()` also drive 8→16 (test, two waves) and 10→14 (overflow tiles to the side).
  - Crackers 1×/2×/3× (drops, ROSE empty row, ×2/×3 arrows, counter, "3 × 3 = 9"); secret: one cracker grows, "the eye's guess" 3 wide × 1 tall (ROSE dashed) vs the real square, AREA = WIDTH × WIDTH.
  - Boxes (kraft, corner shade), the 12-inch box flying 1.5× onto the 18 ("same share", "≈ 79% of its box"), 6-inch rulers, 2×2 / 3×3 blocks, the 8 ICE blocks flying onto the 9, lone AMBER block glow, 8 < 9 → NINE BEATS EIGHT, "no π, no calculator".
  - Counter card, 10 vs 14 pour, 1-inch ROSE crust rings (dimension mark in the gap), 30% / 21%, topping counts 79 / 157 / 201, +28%, shrink (ghost 12, ROSE lost ring, WIDTH −8% / PIZZA −16% bars), eye (width arrows, the vertical arrow stops short, "looks 1.5× wider / but holds 2.25× the pizza", study credit top-left), ALWAYS GO BIG? (? turns ROSE on "Not"), deal tag, menu card (EXAMPLE PRICES, ÷ area, LIME 7.1¢ / 7.9¢, −10%, PRICE ÷ AREA).
  - Corner notes: COUNTING PARTIAL SQUARES AS PIECES (count/big), ASSUMES A 1-INCH CRUST (crust/toppings), EXAMPLE PRICES (menu); "BOXES 8 < 9" reminder pill during crust/toppings.
  - Hits: big:over and reveal:against (light, no sparks, punch + chime); double:Four calm (no punch). SFX: slices, riffles on pours, thuds on drops/boxes, whooshes. No transitions (identity: hard cuts).
  - Camera: kinetic push-ins clamped to the plate (`cf()`); pushes that cropped labels were removed (blocks, fourteen).
- **Stills sheet: `build/stills/STILLS_SHEET.png`** (27 frames, 2D via peek + 3D via still3d, labelled). **Stopped here for the user's OK.**

## Done (chat B3, 2026-12-21)
- Stills: no notes from the user. Fixed from the sheet/QA: "SQUARE EACH WIDTH" (en spaces; MONO ate the space), held beat (gentler push `cf(2.0, 0.6, 1.12)`, "no π, no calculator" moved right of 8<9), reference cracker x −5.2 → −4.4 (CLIP during the rows push), "Not" = ROSE strike across ALWAYS GO BIG + ROSE pill border (HIT flag), slice note C6 → D6 (finish.py has only G-pentatonic notes; patched `build/events.json` too), wonder music part gain 0 → 0.12 (3.1 s dead air at 73.4 s; patched `build/narration.json` music_levels too, since narration is frozen).
- 480p draft: `build/pizza_size_480p.mp4`. Preflight: final_check PASS, verify PASS, captions PASS. Remaining WARNs, with reasons: draft format; CAPTION "busy band" = scrim zone, captions read fine on captions.png; HOOK 0 s and HIT "Nine" 291 s are inside 3D shots (checked in the spliced video: a moving camera / boxes + 8<9 + glow appear).
- **After the draft render (not in it yet):** test pizzas (C + first two E) enter 0.45 s earlier, so no bare table at 112.4–112.8 s. The next render picks it up.
- **Waiting on:** the user's notes on the first 45 s of the 480p draft (+ music loop listen, crust close-up look).

## Done (chat B3 final, 2026-12-22)
- The user OK'd the 480p draft ("go ahead"). Final: `pizza_size.mp4` = native 3840x2160 (2D `--quality k --jobs 4` + shot3d 4K + finish). Don't commit it.
- Final preflight: final_check PASS (0 fail, 0 warn), verify PASS, captions PASS. qa WARNs, with reasons: CAPTION "busy band" = the CapScrim zone, captions read fine; HOOK 0 s / HIT "Nine" 291 s are inside 3D shots (looked at the spliced frames).
- One-time 4K 3D frame check done (sharp, sized right); BUILD_CARD line replaced.
- Crust close-up left as is (the user didn't ask for a look pass).
- The 4K render took ~2.5 h of active time (the laptop slept overnight mid-render: keep it awake for 4K finals).

## Next (chat C: `Model: Sonnet 5.5. Continue pizza_size from videos/pizza_size/HANDOFF.md (chat C, BUILD_CARD.md).`)
BUILD_CARD step 5: `identity.py check` → register; UPLOAD.md (3 titles, chapters from narration.json, credits, end screen = the published video the closing line names); two v2 thumbnails (3D hero pizza, ≤ 3 words); `captions_srt.py`; authenticity check; SERIES.md row `built`.

## Open issues
- **Crust close-up (3D, 203 s) is the weakest frame:** plastic-looking rim, the dough base shows as a pale lip under it. Look-dev with the user (darker/charred underside, a little bevel, lower camera). Only 1.6 s on screen.
- Engagement WARNING from narration: 91 s without a re-hook (160–252 s). Visuals change every few seconds there; optional script line in shrink ("…made one inch smaller. [0.4] How much pizza do you lose?"), then re-narrate without `--freeze` (R(t)/cue keep times).
- Music loops a 12.8 s span for 5 min: listen once on the 480p draft.
- `boxes` is 2D on the plate (kraft squares); a 3D box mode is optional later.
- Box corner shade makes the boxes read dark (by design: "the corners hold no pizza"); lighten if the user finds it heavy.
- Overflow tiles in 10 vs 14 (196.9 s) are small slivers by the 14; fine for "almost", could get a tiny "spare" label.
- peek renders frames with the plates downsized (420 px pizzas, 1472 px table) at < 1900 px width; 4K uses 1800 / full size.
- BUILD_CARD 4K check line: open one spliced 3D frame at 100% after shot3d.py at 4K.

## Done (chat C part 1, 2026-12-24)
- `UPLOAD.md` (3 titles, chapters from narration.json, math, authenticity block, end screen = paper_fold, pinned comment, ready replies).
- v2 thumbnails: `thumbs_v2.json` + `three/src/shots/thumb_pizza_size.tsx` (reuses the exported `Pizza` from pizza_table.tsx); A "WIDTH LIES" (teal), B "YOU PICKED WRONG" (pink). Thumb sheet checked against the channel row.
- `pizza_size.en.srt` written (132 cues).
- Still to do from BUILD_CARD step 5: `identity.py check` → `register`, authenticity check, SERIES.md row `built`.
