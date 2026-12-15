# VISUAL_STANDARD.md: maximum visual quality: 3D (1–8) and real footage (9) (decided 2026-12-14)

The user wants the highest visual quality we can make, in every video and every reel. This applies to every 3D shot
(`three/` + `core/shot3d.py`, reels on the Remotion engine, `core/still3d.py` stills). Render time is never a reason to
skip a step here; LLM turns are, so spend the effort on the shots the viewer sees longest (hook, payoff, finale, any
3D held for more than ~3 s). Flat explanations stay in Manim.

"4D" in practice: on a flat screen the extra dimension is **time driven by real physics**: 3D that moves the way the
real thing would, computed, never hand-keyed.

1. **Look-dev first (one stop for the user).** Before animating, render 3–4 hero stills at full size with
   `core/still3d.py`: frame 0, the payoff, the finale (and the thumbnail candidate). Show them to the user and wait for
   an OK on the look. Animating a weak look wastes the most time. The approved stills become the thumbnails.
2. **Real data, real objects.** Shapes and surfaces come from real measurements wherever they exist:
   - planets, moons, asteroids: NASA/USGS public-domain global maps and shape models (PDS, NASA SVS CGI Moon Kit,
     mission mosaics), at the highest resolution the shot can show (≥ 4k for anything that fills the frame);
   - Earth: NASA Blue Marble Next Generation, NOAA ETOPO 2022 relief (public domain), NASADEM, GEBCO (credit it);
   - everyday objects at their real dimensions (a pool ball is 57.15 mm, an Olympic pool 50 × 25 m).
   Credit every source in the description. Generic assets only from CC0 libraries (Poly Haven HDRIs and textures).
   Never another channel's assets, commercial packs, or anything with a logo.
3. **Real light.** Image-based lighting from a CC0 HDRI (Poly Haven) through three's `RGBELoader` + `PMREMGenerator`,
   plus a key light and a rim light; real shadows; contact shadows / ambient occlusion (`GTAOPass` from
   `three/examples/jsm/postprocessing`, which ships with three: no new npm packages). Physically based materials with
   measured values: metals at metalness 1 with their real reflectance (gold ≈ linear (1.00, 0.77, 0.34)), water IOR
   1.33, ice 1.31, glass 1.5; clearcoat, sheen, transmission or anisotropy where the real material has them.
   Space scenes: one hard sun, no fill, a faint bounce at most (real space has black shadows).
4. **Motion from physics.** Anything physical moves by computation: gravity, buoyancy, drag, collisions, packing,
   waves, dust in vacuum, a falling sea level. Compute it in Python (numpy; a small solver is fine), check it in
   `verify.py`, bake it to JSON under `three/src/shots/data/`, play it back in the shot. Time-lapse and slow motion are
   labelled on screen. If something is stylised (a planet-sized splash), the description says so.
5. **Camera and lens.** A real focal length (24–85 mm equivalent), eased moves, never a dead static frame. Depth of
   field (`BokehPass`) for a rack focus at the payoff. True motion blur on fast moves: render that shot at 4× fps and
   average each 4 frames in ffmpeg (`tmix=frames=4`, then `fps=60`), a real shutter, not a smear.
6. **Finish.** Tone mapping: AgX for very bright or saturated scenes (the Sun, molten metal, lava), ACES otherwise.
   Bloom only on truly bright things (emissive surfaces, specular glints). Subtle film grain and dither (kills banding
   in skies, fog, water and dark gradients), a gentle vignette, a grade toward the identity palette.
7. **Supersample hero shots.** Render at 2× (Remotion `--scale=2`) and downscale with lanczos to the delivery size:
   no shimmering edges, no crawling thin lines. If `core/shot3d.py` has no per-shot scale yet, add it as an option with
   the default unchanged, and test it on a 1 s clip first.
8. **Gate before the HD render.** Look at hero frames at 100% (crops, not only the contact sheet): aliasing, banding,
   z-fighting, blurry or stretched textures (poles of globes), visible texture seams, pop-in, blown highlights. Fix
   them first. Then `core/final_check.py` as usual.
9. **Real photos and footage: use them wherever the real thing exists (decided 2026-12-14).** Real footage makes
   the familiar thing instantly recognisable and shows the video isn't AI-made. Use it for the hook (the real thing
   the viewer knows), real evidence (the actual spacecraft, the actual pendulum), the try-it moment and the callback
   ending. Then **match-cut from the real image into its 3D replica or the diagram** (same framing, a short
   dissolve), so the viewer always knows what the diagram stands for. Real clips support; our animation explains: a
   video stays mostly our own animation, with real shots usually 2–8 s each.
   - **Allowed sources, best first:**
     1. the user's own phone footage (optional): when a real try-it clip would help, give the user a 3-line shot list
        (what, where, slow-mo or not). Real hands are the strongest proof of human work. Never block on it;
     2. US government works, public domain: NASA (images.nasa.gov, svs.gsfc.nasa.gov, photojournal.jpl.nasa.gov),
        NOAA (including Ocean Exploration video), USGS, NIH/NEI. Credit the agency, never show their logos or imply
        endorsement, and check each item's credit line (some NASA-hosted items belong to third parties);
     3. public domain and CC0 collections: Library of Congress items marked "no known restrictions", Smithsonian
        Open Access (CC0), the Met and Rijksmuseum open access, Wikimedia Commons files marked PD or CC0, works
        published before 1930;
     4. Pexels and Pixabay (their licences allow use in videos; credit them anyway). **Skip anything AI-generated**
        (check the tags and description; if unsure, skip), and anything with logos, brands or readable trademarks,
        or with identifiable people shown in a way they could object to;
     5. CC BY (attribution only), with the exact credit line (e.g. ESA/Hubble and ESA/Webb are CC BY 4.0).
   - **Never:** CC BY-SA, NC or ND licences (most ESA images and many Wikimedia files are BY-SA, so skip those);
     "royalty-free" that needs payment; anything from YouTube, TV, films, news, other creators, social media or
     image search. "Fair use" is never our basis.
   - **Record every file** in `videos/<name>/credits.json` (file, source page URL, author, licence, date checked)
     and keep the files in `videos/<name>/real/`. Check the licence on the item's own page. The description's
     credits come from credits.json.
   - **Make it ours without faking it:** grade it to the identity palette, crop and stabilise, conform the frame rate
     (frame doubling is fine), and match the light of the 3D replica at the cut. Never AI-upscale, AI-interpolate or
     AI-alter real footage: it must stay real.
