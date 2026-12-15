# Black hole proof shot: "gravity switches on"

Files: `proof.mp4` (10 s, 1920×1080, 30 fps, silent) · `still_f45.png` (1.5 s, straight light) · `still_f150.png`
(5 s, mid-transition) · `still_f285.png` (9.5 s, end state) · `validation_bc.png` (√27 circle on the t = 9 s frame) ·
`checks/` (mask, diagnostics, JSON) · `tools/` (render, still, checks, overlay).
Renderer: `three/src/shots/black_hole_proof.tsx` (composition `black-hole-proof`).

## GPU or CPU
**GPU.** Headless Chrome via Remotion `--gl=angle` reports
`ANGLE (Intel, Intel(R) Iris(R) Xe Graphics (0x0000A7A0) Direct3D11 vs_5_0 ps_5_0, D3D11)`, with float render targets.
No Python fallback was needed.

## How it works
- **One WebGL2 fragment shader, one ray per sample.** Each pixel's photon is traced backwards in its own orbital plane
  with u = 1/r, d²u/dφ² = 3u² − u, using RK4 with dφ = 0.02. The camera is a static observer at finite r, so
  b = r sin α / √(1 − 2/r).
- **No lookup table needed.** Direct integration on the GPU is already fast. Disk crossings are found analytically in φ:
  the plane y = 0 cuts every orbital plane along one line, so only u at the crossing is interpolated (cubic Hermite).
- **Disk.**
  - Edges: inner edge at the ISCO (r = 6), ragged outer edge at about r = 22.
  - Shape: a thin Gaussian slab (σ = 0.014 r), marched with 14 samples on a short straight segment around each crossing.
  - Light: emission plus absorption, with the source function S = g⁴F(r) × blackbody(g·T).
  - Profiles: F ∝ r⁻³(1 − √(6/r)) and T ∝ F^¼ (Novikov–Thorne-like).
  - Motion: gas on Keplerian circular orbits, Ω = r^−3/2 and u^t = 1/√(1 − 3/r), so g = 1/(u^t(1 − Ωλ)) with λ = L_z/E
    of the photon. g includes the Doppler shift, gravitational redshift and the camera's own static-observer factor.
    Observed intensity is bolometric g⁴, and colour temperature is shifted by g.
  - Look: turbulence is procedural noise in co-rotating coordinates, sheared by Ω(r) and slowly re-forming, with:
    - local temperature fluctuations and ridged filaments;
    - two trailing logarithmic spiral density waves (pattern speed Ω(12));
    - nine compact hot spots, each orbiting at its own Keplerian Ω.
    Slab samples are jittered per pixel and per frame (this removes banding and reads as fine film grain).
- **Sky.** The real ESO/S. Brunier Milky Way panorama (eso0932a, **CC BY 4.0, credit "ESO/S. Brunier"**) is looked up with
  the bent ray directions, but only as diffuse glow and dust (mip level ≥ 3.4). Its stars are 0.1° blobs, and lensing
  smeared them into streaks across the frame. Stars are therefore **procedural point sources**: denser where the Milky Way
  is bright, splatted in the source plane using per-pixel ray differentials. A star's summed flux is F·μ, so
  magnification and lensed arcs are physical.
- **Post-processing.** HDR in 16-bit float, a dual-filter bloom pyramid (no threshold, so it acts as a lens PSF rather than
  a gimmick), ACES filmic tone mapping, and dither. No lens flare.
- **The transition is a visual device.** Between 3 and 7 s the bending strength s and the Doppler/redshift strength both
  blend 0 → 1 (smoothstep). With s = 0, rays are straight lines and the hole is a plain black sphere, the r = 2 horizon.
  Intermediate frames are not physical. **Only the end state (s = 1) is exact**, and every check below is run on it.

## Checks (end state, t = 9 s, camera r = 82.6 M, vertical FOV 21°, 79.1° from the disk axis)
| # | Check | Result |
|---|---|---|
| 1 | Shadow radius vs b_c = √27 | 16-samples/pixel capture mask: area → radius **181.404 px**, predicted 181.404 px. Converted to b = **5.19616 M** vs 5.19615. **Error +0.0001 %** (limit 1 %). The centre is offset by 0.1 px. **PASS** |
| 2 | Photon ring and secondary image | The thin ring peaks at **b = 5.30 M**, measured at 7 angles over the shadow; that is 2 % outside the edge, all the way round. A secondary image of the disk wraps under the shadow (see the stills). **PASS** |
| 3 | Approaching vs receding brightness at r ≈ 7 | Tangent pixels (672, 528) and (1248, 524). Shader: I = 2.7754 vs 0.06439, so **ratio 43.1**, with g = 1.3623 vs 0.5303. (g_a/g_r)⁴ = 43.5, and × F(6.95)/F(6.97) = **43.1**, which matches. An independent float64 numpy tracer (5× finer step, different crossing method) gives I = 2.7772 / 0.06441 and g = 1.3625 / 0.5306, agreeing to half-float precision. Mean over the r = 6–8 band on each side: 11.0 (shader) vs 10.9 (numpy). g spans 0.481–1.401 at the ISCO. **PASS** |
| 4 | Comparison with Luminet 1979 / James et al. 2015 | Same topology as Luminet's 80° image and the Doppler-on images: the far side lifts over the top as a "hat", a secondary image hugs the bottom of the shadow, the near side crosses in front, a thin photon ring sits just outside the shadow, and one side is strongly brighter. Qualitative only; the source figures are not reproduced here. **PASS (qualitative)** |
| 5 | Render time | 300 frames at 1080p, 4 samples/pixel: **242 s wall time including bundling and x264 encode, about 0.8 s/frame** with the full disk texture (0.4 s/frame before the texture pass). 10 minutes = 18,000 frames, **about 4 hours** at 4 samples/pixel. A 16-sample final would be roughly 4× that (estimate, not measured), so **about 16 hours**: run in overnight chunks, or bake the disk texture once per frame (below). |

## What still looks CG-cheap, and how to fix it
1. **Disk texture: much improved, but still procedural.** The texture pass replaced the earlier "vinyl" bands with
   turbulent swirls, wisps, spiral waves and orbiting hot spots. Next step up: drive the density from a GRMHD snapshot
   such as the public EHT library. Speed: bake the co-rotating disk texture into a 2D (r, ψ) texture once per frame
   instead of evaluating noise per sample. That should bring the cost back towards 0.4 s/frame.
2. **The disk is still somewhat soft.** The photosphere is now sharper (κ 1.6 → 2.6), but there is no vertical
   structure. Fixes: a temperature-dependent height and edge-on limb darkening. There is also slight grain at the
   disk edges at 4 samples/pixel; 8–16 samples/pixel for finals removes it.
3. **The Milky Way is blurred,** a side effect of removing the blob stars. Fix: a star-subtracted panorama, or a star
   catalogue (Gaia/Tycho, positions and magnitudes) for real stars plus a crisper diffuse layer.
4. **Star twinkle in motion** is not yet verified by eye. Point stars are sub-pixel, and camera drift can make them
   shimmer at 4 samples/pixel. Fix: 16 samples/pixel for finals, or a temporal accumulation pass.
5. The bloom is subtle, and the approaching side clips to white. That is honest given the 43× contrast, but a grade with
   a softer shoulder would keep some colour in it.

## Recommended render path for the full video
Stay on this path: Remotion with a WebGL2 shader on the laptop GPU, with each beat as one composition driven by props
(s, dop, camera, look). The same shader can carry the whole "one law at a time" spine:
- s for lensing;
- dop for Doppler;
- a blur kernel for the EHT comparison;
- the camera for the fall-in.

Do drafts at 1 sample/pixel (about 0.15 s/frame) and finals at 8–16 samples/pixel overnight. Keep `tools/checks.py` as a
regression test: re-run the shadow and Doppler checks after any shader change. Splice into the edit like the other
`shots3d`.

## Kerr (spin) on this path
**Hard, but feasible.** Kerr geodesics are not planar, so the 1D u(φ) trick and the analytic plane crossing are lost. The
shader would need:
- the full geodesic equations, either in Hamiltonian form in Kerr–Schild coordinates or the Carter-constant form with
  turning points;
- adaptive steps near the horizon;
- an explicit plane-crossing search.

Expect **10–30× more work per ray**: a few seconds per frame at draft quality, so a 10-minute film needs a multi-day
render, or Kerr kept to short sequences. The physics changes are small: Ω = 1/(r^3/2 + a), ISCO(a), and the g formula
with the Kerr metric. Validation targets exist: the shadow shape from Bardeen's analytic curve, and the James et al.
figures. Main risks: shader complexity and compile time on ANGLE, and GPU watchdog limits (already handled with 60-row
strips).

## Go / no-go
**Physics and pipeline: GO.** All five checks pass with large margins (re-run after the texture pass: unchanged), the
shader agrees with an independent tracer, and render cost fits a laptop: about 4 hours for 10 minutes at draft
quality, finals overnight in chunks, or faster once the disk texture is baked per frame. **Look:** a convincing,
Interstellar-class image with the beaming asymmetry that Interstellar left out, and since the texture pass the disk looks like turbulent gas rather than CG rings. Whether it is a "wow" is your call.
