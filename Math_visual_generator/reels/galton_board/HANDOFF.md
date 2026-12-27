# galton_board: handoff (2026-12-27, STOP 1 reached)

**Reel:** #66 "3,000 random balls: what shape?" (REELS_PLANS "65–74. Mixed ten"), standalone, 3D Remotion, 21 s, 120 BPM.
**State:** built to STOP 1 (peek sheet + feed row). Look pass 2 done after the coordinator's review; waiting for the user's OK on the stills. No 480p draft yet.
A first audio mix exists (build/audio_b.wav) only as a smoke test of the gb_ voices; judge it at STOP 2.

## Files
- `make_spec.py`: the seeded sim (numpy default_rng(66): 3,000 balls x 12 pegs, p = 0.5, ballistic hops at real g for
  8 mm balls, arrival-order stacking in 13 bins), the formula curve (3000·C(12,u)/2^12 via the gamma function, same
  packing rule as the pile), counter keys, frame.json, shots.json (incl. the sound score). Run it after any change.
- `three/src/shots/galton_board_reel.tsx`: the hero (playback only). `three/src/shots/data/galton_board_reel.json`: baked.
- `core/looks/museum_board.json`: the look preset. `core/reel/sfx.py`: gb_ voices at the end of the file.
- `verify.py` (maths + Watch + layout now; ending/kit checks switch on when the draft and audio exist), `sheets.py`
  (PEEK_SHEET / FEED_ROW from build/overview.mp4; `python sheets.py draft|hd` later), `credits.json`.
- Shared edits: `three/src/kit/heroes.tsx` (GaltonBoardReel import, adapter, HEROES entry), `core/spec.py` HEROES.

## Timeline (events)
bet 0 · rule 0.5 ("50/50 AT EVERY PEG" label to 3.0) · first 1.0 · pour 3.0 (counter in) · wide 5.0 · mid 7.5 ·
last 10.0 (last ball released) · settle 11.5 (last lands 11.85) · curve 12.0 (traces L→R, gallery spots dim) ·
**payoff 13.0** (62%: header → "RANDOM BALLS MAKE A BELL CURVE!", CURVE chip lights, blue light from the curve,
vibes chord) · hold 15.0 · drain 17.0 (bin gate opens left→right, piles fall away) · back 18.5 (question returns,
camera rises to frame 0; pre-roll balls replay = seamless loop at 21.0).

## Look pass 2 (coordinator review: "flat, 2D diagram; balls are specks; frame 0 a red rectangle")
- Camera: 12° long lens from a 3/4 angle. K0 (frame 0) is tight on the spout and first rows (26 px/unit, 32° yaw,
  10° pitch): a dense cascade of chrome balls mid-bounce with motion blur. 0.15–1.6 s: pull-back reveal of the whole
  machine (KW, 30° yaw). 1.5–3.3 s: down to the bins (K1, 22° yaw, 12.5 px/unit). Squares up through the pour (K2,
  16°) to near square for the curve and payoff (K3, 7°, 13.4 px/unit). From 18.5 s it rises back off-axis to K0 while the
  next pour's balls start (the loop frame is never a static hold).
- The channel is now two balls deep (glass and back panel at ±1.1): the same 12 rows and 3,000 balls stack half as
  high (dividers 52), so the bins can be framed ~1.6x closer: balls ~6.5 px across at 540 wide during the pour.
  Packing: 7 + 6 across x 2 deep per pair of layers (PAIR 26); the curve uses the same rule (verify checks it).
- Light: two warm spots raking down the velvet (~55° from its normal): every brass peg gets a highlight and a long
  shadow. Env: a dark room with a big softbox and a row of small gallery spots, so the chrome has dark edges and
  crisp warm speculars. Glass: more reflective, polished bright edges, a sheen streak.
- Pre-roll is denser (R0 45/s from −2.0 s: 120 balls in flight at frame 0). Counts, seed and curve are unchanged.
- The hero uses its own LongLensRig (near/far from the camera distance): the shared Rig's near = 0.05 made the velvet
  z-fight through the balls. `balls.frustumCulled = false` is required (the instanced mesh's bounds sit at the origin).

## Open issues
- Honest noise: seed 66 gives a centre bin of 634 vs 676.8 expected (−1.9 sd), so the curve's peak sits ~2.8 ball
  diameters above the centre pile while bins 4 and 7 sit 1.2–1.5 above it (two-deep packing halves these). Kept (a principled seed, no cherry-picking);
  if the user wants a closer visual match, choose another seed and disclose that in UPLOAD.md.
- Overlapping balls in the stream at full pour (per-ball paths ignore ball–ball collisions; the dense part near the
  spout is off-screen during the flood). Disclose "each ball's path is simulated independently" in UPLOAD.md.
- Multi-still `render.py peek a b c` hung on angle here; use single-time peeks or `overview 4`.

## Next steps (after the user approves the stills)
1. `python core/reel/render.py reels/galton_board draft` (under the render lock, background), then
   `python core/spec.py reels/galton_board audio`, `python core/reel/mux.py reels/galton_board draft` (see another
   reel's HANDOFF/NOTES for the exact mux args), `python sheets.py draft`, `python verify.py`, `python core/preflight.py reels/galton_board`.
2. STOP 2: satisfaction test, payoff place (13.0 s, 62%), hold (4.0 s), ending on the held chord / loop.
   Mix to check: rain level vs hand-pan, payoff the loudest moment, the gate clunk at 17.0.
3. HD: `render.py ... hd` (scale 2), write `hd_finish.py` (copy reels/all_gold/hd_finish.py: lanczos 2160→1080),
   `mux.py hd`, verify.py, preflight.
4. UPLOAD.md in slice_einstein's format: title as the search query ("What shape do 3,000 random balls make?" /
   "Galton board: 3,000 balls"), description with sources (credits.json) and the stylisation notes above, pinned
   comment, cover frame without the curve, Related video = the closest published maths video (pick and say which),
   "HOW THIS VIDEO WAS MADE" reel line from videos/AUTHENTICITY.md. Then REEL_STATUS → ready to post (coordinator).
