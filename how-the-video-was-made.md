# How “AI doesn’t understand a single word it says” was made

Everything was produced inside a plain Linux sandbox with Python, FFmpeg and one open-source speech model. No video-generation service, no plugin, no stock footage, no paid tools. The whole 80-second film is drawn by code, frame by frame.

**Output:** 1920×1080 · 24 fps · 1920 frames · 80.0 s · H.264 video + AAC audio · ~19 MB

---

## 1. Planning: script → shot list → timings

The starting point was the production pack written earlier: seven scenes, a narration line for each, and a caption file (SRT) already timed to the narration.

Every scene got a fixed time window. Those windows became the single source of truth that the animation, the captions, the music changes and the voiceover all key off:

| # | Window | Scene |
|---|--------|-------|
| 1 | 0:00–0:08 | Blinking cursor types a greeting |
| 2 | 0:08–0:18 | Phone with autocomplete suggesting “five / ten / a” |
| 3 | 0:18–0:30 | Phone shrinks; a library rises; text streams into a glowing sphere |
| 4 | 0:30–0:44 | Sphere emits code, a poem and a solved equation into three panels |
| 5 | 0:44–0:58 | Zoom inside the sphere: a lattice of numbers pulsing with light; hard cut to a strawberry |
| 6 | 0:58–1:12 | Two profile silhouettes — one full of photographs, one full of text — and a question mark assembles from letters between them |
| 7 | 1:12–1:20 | Question mark dissolves into a cursor; “What do you think?” types out; fade to black |

Two 0.5-second cross-dissolves were specified (into scene 3, into scene 7); every other change is a hard cut.

---

## 2. Visual design decisions

- **Palette:** deep navy background, cream text, one amber accent reserved for “the next word” — the thing the video is about. Blue is used only inside the machine (scene 5, the text silhouette).
- **One recurring motif:** text typing out letter by letter, with each new character glowing amber and settling to cream. It opens the film, appears in every scene, and closes it.
- **Typography:** Inter for all on-screen text (Medium for headlines, SemiBold for captions, Italic for the poem), DejaVu Sans Mono for code, glyph particles and the lattice numbers.
- **Finishing:** a soft vignette multiplies every frame so edges fall away and attention stays centred.

---

## 3. Rendering the frames (`render.py`)

A Python script with Pillow (drawing) and NumPy (compositing). The core is one function, `render(t)`, that returns the finished frame for any time *t* in seconds. The video is simply that function sampled 1920 times.

### Structure
- Each scene is its own function (`scene1(t)` … `scene7(t)`). It computes a local time `u = t − scene_start` so all animation inside it is written relative to zero.
- Everything moves through **easing curves** (smoothstep and ease-out), never linearly, which is most of what separates “animated” from “slideshow”.
- A `SCENES` table maps time windows to functions; an `XFADES` table lists the two dissolves, implemented by rendering both scenes and blending them.
- After the scene is drawn, the **caption layer** is added, then the vignette.

### Scene-by-scene techniques
1. **Typing cursor** — characters appear on a fixed per-character interval; the cursor blinks at 1 Hz only while idle. Newest letters are colour-interpolated from amber to cream over 0.45 s.
2. **Phone** — drawn entirely with rounded rectangles: body, screen, notch, two chat bubbles, a suggestion bar and a QWERTY grid. The suggestion “five” pulses with a sine wave once it appears. The headline text on the right fades in and out in three beats matched to the narration.
3. **Library + sphere** — 16 shelves of randomly sized, randomly coloured book rectangles rise from the bottom, each row staggered and darkened with depth; a navy haze gradient pushes the top rows back. The phone from scene 2 shrinks and glides to the centre, then fades. 260 glyph particles (letters, braces, λ, Σ, →) are each given a spawn time, a start position on the shelves and a duration; they ease toward the sphere and fade out on arrival. The sphere is 14 concentric translucent discs over a pre-computed radial glow sprite.
4. **Three panels** — code types character by character with keywords tinted blue; an original three-line poem appears word by word; the equation reveals one step at a time with arrows. Dotted “streams of light” wobble from the sphere to each panel.
5. **Inside the sphere** — 420 random points in a cube are rotated slowly in 3D and projected to the screen with depth-scaled size and brightness. Each point draws a two-digit number; a travelling plane-wave (`sin(dot(position, direction) − speed·t)`) raised to a high power makes narrow amber pulses sweep through the lattice. Each node is linked to its two nearest neighbours with thin lines. The scene opens with an amber ring collapsing inward to sell the “zoom in”. At 0:54 a hard cut to a strawberry built from a parametric heart-shaped curve, procedurally scattered seeds, seven leaf polygons, a highlight and a floor shadow, with a slow 12% push-in.
6. **Silhouettes** — a 23-point profile polygon, smoothed with three passes of Chaikin subdivision, used as a mask. Inside the left head, 26 tinted “photographs” drift upward on a loop; inside the right, 22 rows of random words scroll at different speeds. The question mark is made by rendering a “?” in Inter Bold to a mask, sampling it on a 24-px grid to get ~110 target points, assigning a random letter to each, and easing every letter from a random start to its target with a random delay. A glow fades up as the mark completes.
7. **Dissolve** — the same letters fly outward along individual vectors and fade; the cursor returns and types the closing line; a black overlay fades in over the last 1.2 s.

### Captions
The SRT is parsed into cues. For each active cue the text is wrapped to 1500 px, centred at y = 912, and revealed **word by word** across 90% of the cue’s duration; the current word is amber, settled words are cream, with a soft drop shadow. The cue fades in and out over 0.15 s.

### A fix worth knowing
Pillow’s drawing calls don’t blend when the canvas is RGBA — a 20%-alpha rectangle *replaces* the pixels instead of tinting them, which produced dark holes in the first test frames. The solution: keep the frame as RGB and create the drawing context with `ImageDraw.Draw(img, "RGBA")`, which enables true alpha blending. Glow sprites are pasted with their own alpha channel as mask.

### Encoding
Frames are streamed as raw RGB bytes straight into FFmpeg’s stdin (no PNGs on disk) and encoded with libx264 at CRF 18. The 80 seconds were rendered in three chunks of 640 frames and concatenated losslessly. Per-frame render time was 0.04–0.14 s; the whole render took about three minutes on one CPU core.

---

## 4. Music bed (`music.py`)

Synthesised from scratch with NumPy and SciPy:

- **Harmony:** a four-chord loop (D minor → B♭ → F → C), one chord every four beats at 80 BPM. Each chord tone is a pad built from a sine, its 2nd and 3rd harmonics and a slightly detuned copy for width, with 1.2 s attack and 1.5 s release so chords overlap and breathe. A bass root sits an octave below.
- **Pulse:** a soft “thump” on every beat (a sine whose pitch drops from 110 Hz to 48 Hz with an exponential decay) and a faint filtered-noise tick on off-beats.
- **Dynamics follow the story:**
  - 0:30–0:44 — plucked arpeggios an octave up fade in for the “something strange happens” lift.
  - 0:44–0:58 — an extra sub-octave bass for weight inside the machine.
  - 0:58–1:12 — the pulse drops out and the pad falls to 35% so the final question sits in near-silence.
  - 1:12 — the pad returns gently; a 2 s fade-out ends the piece.
- A gentle 6.5 kHz low-pass warms the whole mix; peak normalised to −5 dBFS.

---

## 5. Voiceover (`voice_mix.py`)

- **Model:** Kokoro-82M, an open-weights text-to-speech model, run locally through `kokoro-onnx` (CPU). The ONNX model (~325 MB) and voice pack were downloaded from the project’s GitHub releases.
- **Voice:** `af_heart`, Kokoro’s flagship American-English narrator.
- **Process:** each of the seven narration lines is synthesised separately and placed at the start of its scene. Lines are first rendered at natural speed; if one overruns its scene window, it is re-rendered at a speed factor just large enough to fit (four lines needed 7–14%; three were untouched). Em-dashes are converted to commas so the model pauses correctly.
- **Mix:** the voice is normalised, and a smoothed envelope of where speech is present is used to **duck the music by 55%** under narration, recovering over ~0.4 s in the gaps. The combined track is normalised to −0.45 dBFS and muxed onto the unchanged video stream — no frames were re-rendered for the voiced version.

---

## 6. Files

| File | What it is |
|------|------------|
| `AI_doesnt_understand_a_word.mp4` | Video with music only |
| `AI_doesnt_understand_a_word_voiced.mp4` | Video with music + Kokoro narration |
| `captions.srt` | Caption file (also burned in) |
| `source/render.py` | Frame renderer, all seven scenes, captions, compositing |
| `source/music.py` | Music synthesiser |
| `source/voice_mix.py` | Kokoro narration + ducked mix |
| `source/segs.json` | The seven narration lines |

**To reproduce:** `python music.py` → `python render.py video partN.mp4 START END` (concatenate the parts) → `python voice_mix.py` → mux `final_mix.wav` onto the video with FFmpeg.

---

## 7. What would change with the mixed-style plan

The original plan used AI-generated footage for the two human moments (the phone in scene 2, the silhouettes in scene 6). Because plugins aren’t permitted in this organization, those became animation too. Everything else — the script, timings, captions, music and narration — is identical to what that version would use, so if the plugin is ever enabled, only those two shots need replacing.
