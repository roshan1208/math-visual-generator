---
name: black-hole-longform
description: "Planned ~10-min NUMBERSTRUCK black hole video (2026-12-14) — angle, spine, and proof-shot-first gate"
metadata:
  node_type: memory
  type: project
  originSessionId: 2aef1ed1-a5f4-46bb-8753-17162f62ff39
  modified: 2026-12-14T15:17:36.786Z
---

User wants a ~10-min black hole video that wows general viewers AND could be cited by scientists/filmmakers (2026-12-14).

Agreed so far:
- Topic is heavily covered; novelty = angle + accuracy. Working title "Interstellar's black hole is wrong — on purpose" (James/von Tunzelmann/Franklin/Thorne 2015 omitted Doppler/beaming; verify in paper before scripting).
- Spine: build the black hole one law at a time in one accurate render (flat disk → lensing → photon ring → Doppler → blur to EHT M87* match → spin → fall in → singularity is a moment, not a place).
- Gate: a single full-quality 10 s "gravity switches on" proof shot (Schwarzschild ray tracer, volumetric disk, lensed real Milky Way) BEFORE any script or full build; handed off to a fresh chat. User judges wow; renderer must pass number checks (shadow √27 M, photon sphere 3M, ISCO 6M).
- Recommend a physicist review the script before publish. Kerr (spin) is the riskier part.

**Why:** user wants honest feasibility; biggest risks are "CG-procedural" gas look and laptop render time.
**How to apply:** don't start script/full build until proof shot is approved. Related: [[longform-pipeline]], [[longform-3d-scenes]], [[math-series-content-first]].

**Proof shot (2026-12-14):** done; REPORT.md + proof.mp4 in videos/black_hole/proof/, awaiting user's wow verdict. Path = GPU
(ANGLE D3D11 Iris Xe) raw WebGL2 tracer three/src/shots/black_hole_proof.tsx; ~0.4 s/frame 1080p 4 spp; all checks pass
(shadow +0.0001 %, ring b=5.30, r~7 beaming 43x = g^4, independent numpy tracer tools/checks.py agrees). Lessons:
- dFdx/dFdy inside a for-loop with break returns 0 on ANGLE/D3D11: take ray differentials outside loops.
- ESO panorama stars are 0.1 deg blobs that lensing smears into streaks: use it as blurred glow only + procedural point stars.
- Farther camera + longer lens makes star lensing WORSE (Einstein radius ~ sqrt(M/D) vs framing ~ M/D).
- Vinyl-ring look fixed (2026-12-14) with spiral waves + Keplerian hot spots + evolving noise + jittered slab; cost rose to ~0.8 s/frame
  (bake disk texture per frame to speed up). Awaiting user's wow verdict on the new proof.mp4.

- Reel kit gotcha (2026-12-14): core/reel/render.py ran Remotion without --gl=angle, so Chrome fell back to software GL and the shader reel ran ~1 h on CPU with no frames. Fix: reel.json "remotion_flags": {"gl":"angle","concurrency":"1"} (render.py `_flags`). GPU draft 540x960 spp2 = 2m22s for 28 s at 60 fps.
