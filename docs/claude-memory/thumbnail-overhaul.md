---
name: thumbnail-overhaul
description: "NUMBERSTRUCK thumbnail/title overhaul (started 2026-12-13): evidence, bar, tooling (thumb3d), progress per batch"
metadata:
  node_type: memory
  type: project
  originSessionId: b2131989-d9cb-4690-849c-ad0cd16bd809
  modified: 2026-12-13T14:07:52.544Z
---

On 2026-12-13 the user asked for a v2 thumbnail pair (A/B) and a best title for every built math video.
- **Evidence:** screen_yellow's lemon thumbnail got 847 views in a day; the others got 6–235. It was the only bright one with a real-looking object. The dark purple/navy flat thumbnails all look alike in a row.
- **Live (2026-12-13):** paper_fold, time_dilation, screen_yellow, planets_gap, monty_hall, bayes_test, infinite_hotel. Leave screen_yellow alone; it's winning.
- **Upload order next:** square_drill, wagon_wheel, chaos_pendulum, sunflower, fourth_dimension, coin_rotation, why_three, then the rest.
- **Planned videos too:** the user wants every future planned video's title and thumbnail checked and updated as well, not only the built ones.
- **Rules:** never overwrite old files. New files are thumbnail_v2_A/B.jpg + thumbs_v2.json, plus the UPLOAD.md quick box. Work in batches of ~5 and stop for the user's OK per batch, with the sheet from core/thumb_sheet.py (live row + new ones).
- **Tooling:**
  - core/thumb3d.py: batched Remotion stills, bundle cached in three/.thumb_bundle, spin blur, depth of field, backdrop.
  - Per-video three/src/shots/thumb_<video>.tsx renders with a transparent background.
  - Per-video videos/<v>/make_thumbs_v2.py composes the result.
  - core/thumbnail.py render(img=...) does the lettering; v["accent"] overrides the accent colour.
- **Gotchas:**
  - topCam `px` is relative to the render height, so scale it with resolution.
  - Airborne chips' shadows read as black scribbles; turn chip shadows off.
  - A wheel-arch hole crossing the panel's outer edge breaks the triangulation; cut the arch as a notch in the outline instead.
- **Batch 1 (square_drill, wagon_wheel):** approved by the user on 2026-12-13.
- **Batch 2 (chaos_pendulum, sunflower, fourth_dimension_michael, coin_rotation, why_three):** approved by the user on 2026-12-13.
  - Each video only needs a `thumbs_v2.json` (+ an optional thumb_props.py hook) and a `thumb_<v>.tsx` on top of the three/ thumb_common.tsx kit; `core/thumb_make.py` renders all of them in one go.
  - Check every UPLOAD.md for a "DON'T UPLOAD" note before building: `fourth_dimension` is an archive, and `fourth_dimension_michael` is the version to post.
- **Batch 3 (birthday, card_shuffle, gravity_tunnel, point_nine, infinite_jar):** built 2026-12-13, all titles kept, approved by the user on 2026-12-13.
- **Batch 4 (antipodes, benford, cicada_primes, lagrange_points, line_universe):** built 2026-12-13, all titles kept, approved by the user on 2026-12-13.
- **Batch 5 (the 3 long-form solar videos, one scene in thumb_solar.tsx):** built 2026-12-13, titles kept, approved by the user on 2026-12-13.
- **Live batch (paper_fold, time_dilation, planets_gap, monty_hall, bayes_test, infinite_hotel; scenes in thumb_live1/2.tsx):** built 2026-12-13. Each UPLOAD.md has a "LIVE: thumbnail test" box with Studio steps (keep the current thumbnail + add v2 A/B in Test & compare). Awaiting the user's OK.
- **House style for v2:** white text with a dark stroke on every thumbnail (`light: false` in thumb_make). Glass must not use transmission, because the backdrop is painted in later; use a thin clear shell instead. gtr_earth.jpg has near-black oceans, so use the baked three/public/thumb_earth_day.jpg (useEarth). Keep texture-dependent meshes always mounted (`key` swap); a mesh mounted when its texture arrives can miss the frame capture.
- **Still to do at the end:** cards/BUILD_CARD.md thumbnail step, the shorts-thumbnails skill, and the authenticity skill's thumbnail check.

Related: [[math-visual-pipeline]], [[math-series-variety]]
