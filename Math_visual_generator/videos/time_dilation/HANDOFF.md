# time_dilation v2: handoff for a fresh chat

Start prompt: `Build time_dilation v2 following videos/time_dilation/HANDOFF.md`

## Status (2026-12-08)
- The user approved the script: **SCRIPT_V2.md** (18 beats, about 3:45). Use its text as written. Small wording
  fixes are fine only if a fact fails verify.py.
- The v1 files are kept as `build/time_dilation_v1.mp4`, `build/script_v1.json` and `build/scene_v1.py`. They are
  reference only; write the new scene fresh.
- Nothing else is done yet.

## Decisions already made by the user
- **This is a long-form YouTube video, not a Short**: about 3:45, with a story-first pace.
- **The target is to feel like infinite_hotel v2** (the user "liked it"). Use `videos/infinite_hotel/` as the
  reference build: `script.json` (steady structure with music gain parts) and `scene.py` (helpers: `screen()`,
  `card()`/`hud()`, `R()`, `win()`, `gate()`).
- **Voice:** `"kokoro:am_michael"`, `"rate": "-8%"`. It's a deliberate repeat, because the user likes this
  narrator. Never use `*word*` emphasis with Kokoro: emphasise with `[pause]` beats instead.
- **Music only where it helps** (see the SCRIPT_V2 table): faint under the hook, **silent** on "Think about it",
  **full** on "time itself", **low** on "back to our muon", **full** on "thirty-five", full to the end. Use
  `"structure": "steady"` with `song.parts[k].gain`. The hit words are "time", "muon", "thirty-five" and, if
  you want a calmer twist, "wait" (low).

## Steps
1. Follow `../NEXT_VIDEO.md` step 0 for a `rebuild`: run `python core/identity.py assign videos/time_dilation`.
   Then override the voice to kokoro:am_michael, and pick a music track with a clear build, breakdown and
   return. Check `python core/music_grid.py`. A candidate is "Reflective Realm Retreat - Our last moments"
   (70.5 BPM, 5:03; builds at ~100 s, breakdown ~134–151 s, return ~250 s). "The Rising" is taken by
   infinite_hotel.
2. **verify.py:** keep the existing checks; they all pass. Run with `PYTHONIOENCODING=utf-8` on Windows. Add the
   five new facts listed at the bottom of SCRIPT_V2.md. Hedge the muon flux ("dozens") and the GPS error
   ("about").
3. **script.json:** write the 18 sections (ids from the table) with gaps of about 1.0–1.3 s and generous
   `[pauses]`. Then run `identity.py apply` and `narrate.py`. Check the pace is about 2.3–2.5 words/s.
4. **scene.py:** a new design in the assigned identity. Story visuals per beat:
   - **Hook:** two wristwatches side by side ticking in sync (your watch / my watch). Then the camera tilts up
     the sky.
   - **Problem / impossible:** the atmosphere as a tall column, with a 15 km scale. A muon is born at the top;
     a lifetime bar drains; it fades out at about 660 m. Then the runner analogy: a lap track vs a marathon
     line.
   - **Question / wonder:** a person at the bottom with muon streaks passing through. In the silent beat, show
     slow streaks and a "?"; avoid text slides.
   - **Clock:** a light clock (two mirrors, a bouncing photon, a tick counter) built step by step on the words.
   - **Rule:** a train throws a ball (speeds add: v + u), then shines a light (c stays c), side by side.
   - **Moving / why:** the clock on a ship flying past, with the photon's slanted path traced. Then the ship's
     clock vs the ground clock ticking out of sync. On "heartbeats", small on-board icons (engine, heart).
   - **Derive:** a right triangle built side by side from the path (ct, vt, ct₀), then the γ formula appearing
     piece by piece (the only equation in the video).
   - **Speeds:** a γ dial or curve rising steeply as v → c, with markers at 50 / 90 / 99 %.
   - **Back / reveal:** the muon's lifetime bar stretches ×16. 2.2 µs → 35 µs counts up; the muon reaches the
     ground (hit).
   - **Twist / agree:** a split view. The ground frame (slow clock, 15 km) vs the muon frame (normal clock,
     atmosphere squashed to under 1 km). Both arrive together.
   - **Proof:** a GPS satellite orbiting, its clock drifting −7 µs/day, and a map pin drifting about 2 km.
   - **Finale:** back to the two watches, now visibly out of sync by a hair. The muon streaks keep passing.
     Pull out and hold.
   - Avoid v1's devices (readout panel top-left, zoom-out column, epic quote card, rewind loop) and the hotel's
     perspective corridor.
5. Render low, look at every QA sheet, fix, then render high and run finish.
   - **Run `finish.py` as its own command.** A render that exits non-zero (on a warning) silently skips a
     `&&`-chained finish.
   - **Then confirm the mp4's duration and timestamp** before telling the user it's done.
   - If ffmpeg returns −13 (access denied), the user has the file open: write to another name (finish.py's
     third argument).
6. Wrap up: `identity.py check` and `register` (the voice-repeat warning is expected), set SERIES.md's
   time_dilation row to built (v2), and update the memory notes briefly.
