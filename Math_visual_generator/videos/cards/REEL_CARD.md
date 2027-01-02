# REEL_CARD: reel rules (v4 picture first, plus v2 satisfaction and v3 proven opening rules)

Plans and Look register: `videos/REELS_PLANS.md` (Grep your entry); built history: `videos/<name>/NOTES.md`. Goals in order: (1) **the picture alone explains it** (no-text test); (2) stops the scroll with a visual question; (3) wow moments and a satisfying end; (4) premium, never template-made. Earlier goal wins.

## Reel v4 (2026-12-27): picture first, wow moments, varied structure (overrides anything below that conflicts)
Why (user, 2026-12-27, on the five #65–69 peeks): "every reel has the same text card" and "people need to read the reel to understand; no reel is visually self-explanatory". Both were true. Every payoff was carried by a counter or header, the mute test was judged with the text still on screen, and every reel used one structure (bet → build → payoff at 60% → hold → loop).

**1. The visual question (frame 0 → 1.5 s).** The picture asks the most crucial question before any text is read. Hide the header and a stranger should still sense the subject and the tension: who against whom, what is about to happen, will it fit. Use one of these question pictures, or invent a better one:
- **Face-off:** two rivals side by side, the same size and the same start (fired vs dropped bullet, tall vs wide tube).
- **On the brink:** the thing is about to happen (a plane rolling on a racing belt, a wall of fire about to reach an orbit).
- **Gap or target:** the empty space and the thing that should fill it, both in view (planets_gap).
- **Impossible setup:** something that looks wrong (Earth sitting inside the Sun).
- **Ghost target:** a faint outline of the end state that the hero must reach or fill.

The header then names the question in words. It never carries it alone.

**2. The no-text test (replaces judging the mute test on frames with text).** Every peek sheet gets a second row rendered with **all text off** (header, counter, chips, labels; frame.json overlay hidden, `hud:false`). At feed size, from that row only, write:
- the stranger's sentence at frame 0 (what's being asked);
- the stranger's sentence at the payoff (what happened).

Both must match the bet and the answer. Numbers and labels may confirm; they never carry. A reel that only makes sense with its text goes back before the draft. Fixes come from the picture, for example:
- a visible zig-zag for "random";
- one sheet laid on top of the other for "the same paper";
- fixed ground markers that the plane passes for "it moves through the air";
- the Moon visibly circling for "orbit";
- strobe ghosts with level lines for "the same time".

**3. Wow moments (≥ 2 per reel, planned with times).** A wow is a frame that looks unlike anything before it and would stop a scroll on its own as a still.
- **Escalation wow:** by about 40%.
- **Payoff wow:** the biggest, brightest, loudest moment.
- **Bonus wow:** optional, inside the hold (all_gold's gold core).

Toolkit:
- scale jump (a pull-back across orders of magnitude);
- bullet-time (a freeze and a camera orbit around the frozen moment);
- cutaway or x-ray reveal;
- transformation (one object becomes the other);
- strobe or ghost trail (motion turned into one picture);
- split → merge (two views snap into one);
- impossible camera (through the glass, inside the object, riding the hero);
- true-scale surprise;
- chain reaction;
- the perfect fit or click;
- a light change (dawn breaks, lights out, the sun flares) on the beat.

Each plan lists its wows as `t — what — why it's new`. At the peek stop, show each wow frame big and judge it: "would this alone stop a scroll?"

**4. Structure: choose per reel, never the same as the last 3 built.** Log it in the Structure register (REELS_PLANS.md).

| Structure | Shape | Suits |
|---|---|---|
| A. Bet → build → payoff | question, one thing builds, answer at 55–75% | famous scale claims |
| B. Race / photo-finish | two rivals start together; the finish decides | "which first?" |
| C. Fake-out | the obvious answer seems to win (~35%), then the reversal | myths everyone gets wrong |
| D. On the brink | fill to the limit; tension at the edge; does it fit or overflow? | capacity, fit |
| E. Reveal pull-back | tight on a mystery detail; the pull-back reveals the scale, and the reveal is the answer | size and scale |
| F. Transformation | one object turns into the other; the answer lives in the change | geometry, "same stuff, different shape" |
| G. Ladder | 3 rising tests; the third breaks the pattern | comparisons |
| H. Slow-mo dissection | the event at real speed (≈1 s, too fast to judge), then the slow-motion replay shows the truth | fast physics |
| I. Impossible result first | an absurd-looking end state as the question ("how?"); never the answer at frame 0, only the mystery | counter-intuitive results |

**Exception, from the data (2026-12-27):** famous scale claims ("Does X fit in Y?") may repeat A or E, the proven winners' shape (6 of 7 scale questions cleared 1.5k). Pass only `--fits A,E`, and the dice varies the text form, wows and wildcard instead.

The payoff may sit at 55–80% to fit the structure. The answer still comes before the last 20%, and it's held.

**5. Viral elements (≥ 3 per reel, named in the plan):**
- a famous claim or myth (comment war);
- a guess committed before 2 s (chips, or two rivals);
- a familiar real object at true scale;
- a checkable number that starts arguments;
- a reversal of intuition;
- a "you" anchor (your hand, a street, a phone);
- satisfying process ASMR (a pour, a stack, a click, a fit);
- a rewatch hook (a seamless loop, or a detail that rewards a second look);
- a share line in the pinned comment ("send this to the friend who said…").

**6. The satisfying end (last 3–4 s).**
- The answer is an event in the picture.
- A resolution beat follows: motion eases to rest, the object settles or clicks, the light warms.
- The sound resolves on a held chord or a hit, never a fade.
- The answer text in the scene is held 2–3 s.
- A bonus wow (optional), then the loop or the cut back to the bet.
- The last-2-s word stays the gate: "wow" / "ha!" / "no way" / "oh, that's why".

**7. Text lives in the scene (changes the Signature frame below).**
- **Still fixed:** the N mark, the sound logo, the question → answer swap in one place, the safe band, size (≥ 90 px header cap height, story labels ≥ 60 px) and ≤ 6 words.
- **No longer fixed:** the dark plate, the white-sans form and the orange counter. The text takes a form from the reel's world: a cinema marquee board, an engraved plaque, a stencilled sign, a camera REC/timecode overlay, a mission display, chalk on a board, a scoreboard.
- **The counter is optional and preferably in the scene:** a gauge, a ruler, a scoreboard, a level line. It must not read as the same card as the last 3 reels.
- **Implementation:** set `frame.json` "type.form": "scene", and the hero draws the header and counter in the world (frame.json keeps the header steps, so the text test and the checks still run). If `frame.tsx` lacks the field, the first build adds it, off by default.
- **Feed-row check:** at 200 px, the text form must not look like a sibling's.

**8. The plan template gains:**
- Visual question (frame 0 with no text);
- Structure (A–I, and the last 3 used);
- Wows (≥ 2, timed);
- Viral elements (≥ 3);
- Ending (the resolution beat);
- No-text sentences (frame 0 and payoff);
- Text form.

A plan missing any of these isn't ready.

**9. Not a template: the idea decides, a dice breaks the habit (user, 2026-12-27: "should not follow exactly same template, need some random based on video idea").** The lists above are a menu, not a recipe. For each reel:
1. **Start from the idea.** Ask: "what is the single most amazing picture of this fact, and what shape of story does it naturally have?" List every structure, text form and wow tool that genuinely fits this idea (usually 2–4 structures). Never force a menu item that doesn't fit.
2. **Roll the dice:** `python core/reel/variety_draw.py <reel> --fits <letters> [--forms ...] [--wows ...]`. It picks at random, seeded by the reel's name, among the fitting options, skipping anything the last 3 reels used (from `core/reel/variety_register.json`). It also deals one **wildcard**: a convention this reel deliberately breaks (e.g. no header for the first 2 s, one unbroken shot, a split screen, a top-down only view, the camera as the hero's eyes, a silent beat before the payoff, a colour-to-mono shift, a hand-made prop look). Use the draw unless it clearly makes the reel worse; then re-roll once with `--reroll` and say why in the plan.
3. **Register it:** once the plan is approved, `variety_draw.py <reel> --claim` writes the choice to the register (the Structure register in REELS_PLANS.md mirrors it).
4. **Length, pacing and payoff time follow the idea too:** a slow-mo dissection may be 16 s, a ladder 24 s; the beat grid may be 100–140 BPM. Only the hard limits stay (15–25 s, the answer held before the last 20%, safe zones).

## Signature frame (2026-12-20; **form changed by Reel v4 §7, 2026-12-27**: text lives in the scene, the plate/orange counter are no longer fixed)
Why: 99.6% of our viewers are new and 0% return. The niche's breakout Shorts, and our best reel (planets_gap), share one frame, and the top channels reuse one template so viewers recognise them.

**Fixed in every reel (the brand):**
1. **Question header**, top of the safe band (y ≈ 230–420 px).
   - 3–6 words (it is the frame-0 line), ≤ 2 lines, the reel's bet as a question.
   - One brand font and weight: white with a soft shadow. **Test from 2026-12-23 (next 3 reels, user: "every reel's text looks the same"):** the font, colour and entrance follow the reel's world (pizza: a menu-board face; coin: engraved; space: thin cold type), with a shadow or plate strong enough for feed contrast. Position, size (≥ 90 px), ≤ 6 words and the question → answer swap in the same place stay fixed. Winners and flops shared the same text form, so this is for premium feel, not views. Log each reel's type choice in the Look register and REEL_LEDGER; after 3 reels, compare stayed % with the baseline and keep or revert. Set it in `frame.json` "type": `font` (CSS family), `weight`, `color`, `accent` (#RRGGBB, the *word* colour and swap glow), `spacing`, `plate` (rgba contrast plate), `entrance` (`rise` default, `stamp`, `wipe`); omitted = the brand look.
   - It stays on screen from frame 0 until the payoff. At the payoff it **turns into the answer in the same place**; that swap is the reward.
2. **Live counter** (optional since v4; preferably in the scene as a gauge, ruler or scoreboard): a short label plus a number.
   - Tabular digits, so the number doesn't jitter. It ticks on the beat, with a click.
   - Every value shown is checked in verify.py.
   - Leave it out only when the reel has nothing to count, and log why.
3. **Choice chips (optional):** 2–3 options under the counter, for "which one first/last?" reels.
   - They show in the first 2 s, so the viewer commits.
   - The winning chip lights up at the payoff.
4. **Sound logo:** the same short sting on frame 0 and the same resolving chime on the payoff. The music bed under them still changes per reel.
5. **Brand mark:** the small N logo beside the header, low contrast. The answer is held 2–3 s in the same end layout.

**Changes in every reel:**
- the subject and simulation
- the setting and background palette (from the identity)
- the camera
- the music bed
- the question and the numbers

**One implementation for every engine:**
- `three/src/kit/frame.tsx` is driven by `<reel>/frame.json`: the question, counter keyframes, chips and answer.
- It renders as an alpha overlay, composited over Manim, Three.js or Remotion footage.
- The first reel built after this date builds it. Look-dev stills of the frame (frame 0, mid-count, payoff) go to the user for approval once; every later reel reuses it unchanged.
- **Built 2026-12-20 (iss_falling, approved):**
  - `three/src/kit/frame.tsx`, drawn by SpecShot from `<reel>/frame.json` (core/spec.py inlines it).
  - frame.json may give `header` steps `[t, text]` (bet → answer → second bet …), counter keys `[t, value, label?, unit?, decimals?]` and a list of chip sets.
  - `*word*` = gold. The `signature-frame` comp renders the overlay alone (transparent) for Manim and python reels.
  - Sound logo: `logo_sting()` on frame 0 and `logo_chime()` at the payoff (core/reel/sfx.py), the same in every reel.

**Authentic, not mass-produced** (YouTube's "inauthentic content" monetisation rule, July 2025):
- Each reel is a **different phenomenon** with its own simulation, script, numbers and verify.py.
- Never post two reels in the same 30 days that share a mechanic and change only a parameter (for example a second "how many folds" reel).
- Animated and rendered reels need no AI label. Tick "altered or synthetic content" only if a photoreal render could be mistaken for real footage of a real event; also put "SIMULATION" in a corner note.
- The UPLOAD.md "HOW THIS VIDEO WAS MADE" line stays.

## Subscriber test (2026-12-21, an experiment, not a rule): the next 3 reels built (jump_space, all_gold, red_spot)
Why: Shorts give about 1 subscriber per 1,000 views (planets_gap: 16.6k views, +17 subscribers). Viewers like a reel but have no reason to follow.
- **On screen:** a small series kicker above the question header, "FAMOUS CLAIMS, TESTED" (no number, so posting order doesn't matter), part of the signature frame (`frame.json` "kicker"), inside the safe zone, at least 42 px tall, in the frame's ink colour (the logo orange stays for the counter). Visible from frame 0 until the payoff. If `three/src/kit/frame.tsx` has no optional "kicker" field yet, the first of the 3 builds adds it (off by default, so older reels are unchanged) and shows it in the stills.
- **Pinned comment:** first line "A famous claim, tested every day. Which one should I test next?", then the reel's usual pinned question.
- **Built 2026-12-26 (jump_space, reel 1 of 3):** `frame.json` "kicker": {"text", "out"} in `three/src/kit/frame.tsx` (off by default; when set the header moves down 66 px and the kicker takes its old place).
- **Ledger:** log "subscriber test" as a hypothesis for each of the 3. Judge 7 days after the third is posted: subscribers per 1,000 views vs the posted reels without it (baseline about 1 per 1,000). Keep it if it's at least 2× the baseline, drop it otherwise, and tell the user either way.

## Reel v3 (channel data 2026-12-18): only what the data clearly shows
Data from 7 posted reels, in `videos/REEL_LEDGER.md`. "Stayed to watch" decides the push: the two reels with 69–75% got 3.8k–16.5k views; every reel at 49–57% stopped at the ~1.5k test batch.
**Proven, apply now:**
1. **The bet is a question or guess on frame 0 and in the title, never a statement.** All 3 question/guess openings kept 67–75%; all 4 statement openings 49–57%. **Write the title as the words people type into search** ("Does Earth fit in Jupiter's Great Red Spot?"), plain nouns, no clever wording (2026-12-27: 3,401 Shorts views came from YouTube Search; planets_gap 1,402, water_ball 466, orange_stack 342).
2. **A familiar subject with no word to learn first** (planets, paper, a face; not a muon or an abstract hotel). Plan only ideas with viral score ≥ 8: the scores predicted every result. **Every plan carries a Watch list (2026-12-24):** the pedant risks, the words that must appear on screen (e.g. "unproven"), and overlaps with other reels or videos. Each item becomes a check in the reel's `verify.py` or at the peek stop; a plan without one isn't ready.
   **Mute test (2026-12-22, applied at plan approval; since 2026-12-27 judged on the no-text row, Reel v4 §2):** sound off, a stranger can say *what happened* in one sentence at the payoff; the picture shows the event, and the header only names things and asks the question (user 2026-12-23: "visual should be enough to explain, text just helping") ("Every planet fits in the gap", "The paper reaches the Moon"). If the point needs an explanation (why it looks like that, relativity, infinity, probability), it's a long-video topic, not a reel. Data: the breakouts (planets_gap, orange_stack, paper_fold) pass it; the stunning-but-baseline reels (black_hole, time_dilation, infinite_hotel, solar_motion) fail it. Reels have no narration, so the picture is the whole explanation. **Judge it on the frames at feed size (360×640), never from the plan text** (saturn_float was rated "pass" from its plan and failed). Four visual checks, all must pass:
   - **One hero, big:** one subject (plus at most one rival) fills about a third of the frame width or more. Fail: saturn_float's small planets in a wide empty sky and sea.
   - **One thing builds to one moment:** a gap fills, a stack grows, a ball grows, a counter climbs. Fail: a parade of separate, similar events (saturn_float: seven planets sinking one after another reads as a list).
   - **The payoff looks unlike every earlier frame:** a stranger sees the difference without labels. Fail: saturn_float's float looked like the sinks (Jupiter sat half-under at the surface before it sank).
   - **No unit or concept needed to read the answer:** g/cm³, m², km/s may confirm it, never carry it.
   **Text test (2026-12-22, user: "most of the reel text can be better"; found on antipodes at feed size):** read only the headers, in order, aloud: they must tell the whole story with no picture. Checks, on the 360×640 frames:
   - **The bet names who/what and where in plain words:** "DIG FROM THE USA TO CHINA?", not "DIG DOWN… CHINA?" (from where?). ≤ 6 words.
   - **The answer uses the question's own words:** "WHO CAN DIG TO CHINA?" → "ARGENTINA CAN!", not "ARGENTINA → CHINA." No arrows, ≈, ratios or units in headers.
   - **Labels the story needs are ≥ 60 px tall (of 1920) and on screen ≥ 1 s**; the place/object a step starts from stays labelled while it happens. Under ~50 px is unreadable on a phone: decoration only, never information. No sub-lines under labels.
   - **Nothing collides or runs off-frame:** labels vs counter, labels vs safe zones; check every label's start and end frame, not only the hero frames.
3. **New footage, never a cut of the long video:** the purpose-built planets_gap reel got 16.5k; cuts of long videos got 1,417, 1,148 and 86.
   **Reels are standalone ideas, never a by-product of a long video (2026-12-22, user: reels made after a video "follow the same template and feel ordinary"; data agrees):** reels planned from a finished long video: 2 of 12 passed 3k views (planets_gap, paper_fold), the other 10 got 640–2.5k; standalone reels: 2 of 3 (water_ball ~9.5k in 24 h, orange_stack ~5k in 6 h; saturn_float failed the mute test). A long video gets a reel only if its topic would be picked as a standalone reel (viral ≥ 8, mute test on the planned payoff frame); otherwise none. Plan it blind: take only the verified facts (verify.py / UPLOAD.md numbers), not the long video's scenes, frames or script, and answer "if the video didn't exist, what is the most exciting 20-second picture of this fact?". Build it fresh: a different hero object or setting from the long video's main shots, its own look (not the video's identity palette), no reuse of the video's 3D models or shots (shared generic assets like the Earth texture are fine).
4. **Measure every reel:** log stayed %, views, rewatch (retention at 0:00) and search share in REEL_LEDGER.md 72 h after upload. Success = ≥ 70% stayed (Studio "Viewed vs swiped away").
**Hypotheses, NOT rules yet** (v2 rules below stand until the review point): a bright frame 0 (slice_einstein got 67% on a darkish frame); shorter length; payoff hold and loop timing; rewatches driving the push (planets_gap ~165% vs slice_einstein ~115% at 0:00; 2026-12-27: average viewed ≥ 100% is **not** a predictor: birthday got 108.9% and 759 views, water_ball 93.5% and 9.8k); emoji, series name, searchable words, cadence. Note them per reel in the ledger.
- **Preflight:** `core/reel_hook_check.py` measures and **reports** (no FAIL until a measure is proven): frame-0 motion, the audio hit, brightness/contrast, bet text size, the answer before 60%, last frame vs frame 0, length. It also writes `<reel>/hook_feed.png` (frame 0 at 360×640 beside planets_gap's and the last 3 reels'), which the build chat looks at and shows the user with the stills.
- **Upload:** Related video = the long video (standalone: the closest published video): mandatory. Links in Shorts comments and descriptions aren't clickable, so the pinned comment is text only ("What did you guess?" + what the full video adds). End on the quiet "full video" line, never a spoken call-to-action over the loop.
- **Review point:** after 5–6 new reels are logged (about 2 weeks), promote a hypothesis to a rule only if the ledger clearly supports it.

## Build flow (spec-first, 2026-12-15)
1. Look: `python core/looks.py pick` (an unused preset, or a new one). 2. Write `<video>/reel/shots.json` (`core/SPEC.md`): events on the beat grid, templates from `core/SHOT_LIBRARY.md`, only the hero `"custom"`; `python core/spec.py <reel> check` clean. 3. **Stills first:** `spec.py timeline`, `core/reel/render.py <reel> peek` at frame 0, the payoff and 3 beats; the user approves the stills before any draft. 4. `spec.py audio`, draft, `mux.py`. 5. **Preflight gate:** `python core/preflight.py <reel>` must end PREFLIGHT PASS (or each WARN justified) before the user sees the draft. 6. HD, preflight again, `looks.py claim`. A Sonnet chat can run 3–6 when no new custom code is needed (`cards/MODEL_GUIDE.md`).

## Reel v2
Never end on a *new* question (give the full reward). Payoff = an event, not a caption. Never fade to −20…−30 dB at the end. Length 15–25 s (see Format).

## Famous-claim formula (**2027-01-02: no winner siblings.** 0 of 4 worked: australia_moon 1.9k, all_gold 0.8k, penny_double 0.7k, betelgeuse_suns 0.1k vs parents at 4–17k. Every reel's question must be new to the channel, not a re-skin of a winner. 2026-12-27 API: 6 of 7 scale questions cleared 1.5k: planets_gap, water_ball, orange_stack, red_spot, saturn_float 3.5k, great_wall; the miss was a 47 s cut. Posting: at least one reel a day is a scale question ("Does X fit in Y?"); the other can be maths or physics. Earlier note, 3 of 4: planets_gap 17k+; orange_stack ~5k in its first 6 h; water_ball ~9.5k in its first 24 h; but saturn_float stopped at ~1.4k, 2026-12-22: the claim alone isn't enough, the picture must pass the mute test)
When choosing the next reel, prefer a famous claim with a checkable number over other bet types.
Test a famous claim: yes/no on frame 0, whole puzzle visible, the tall frame as ruler; one piece per beat; fail once (~30%), offer a way out, pay off at ~60%; true-scale real objects; caveat *after* the answer; exact checkable numbers, ready replies.

## Satisfaction checklist (overrides conflicts)
Bet in second one (yes/no, pick or guess committed before 2 s, ≤ 5 big words). Visible progress: ≥ 3 states. Payoff = the biggest, brightest, loudest moment, works with no text; caption confirms in ≤ 5 big words. One-picture "why" when one picture can do it. Hold the payoff 2–3 s with a resolving sound. ≤ 3 text items at once; nothing under ~42 px tall at 1080 wide; one counter is fine. "Full story → full video": small, after the hold, never replacing the answer. Last-2-s feeling in one word: "wow"/"ha!"/"no way"/"oh, that's why" pass; "so?"/"huh?" fail: fix the payoff first.

## Every reel
- **Premium look:** one hero subject, big, centred in the safe band, clean background in the video's palette (not always dark). 3D: key + rim light, soft shadows; Manim: glow, gradients, grain. Every move eases; camera keeps moving; fast motion gets blur; no hard pop-ins except on a beat. Type: the video's two fonts, ≤ 2 weights, text fades up on a shadow or soft panel. Palette from `videos/identities.json`, boiled to one background, one main, one accent (accent only for what matters). Sound designed (hit on frame 0, whoosh per camera move, click per beat, real drop) mastered −14 LUFS, no clipping. 3D reels follow VISUAL_CARD (real footage welcome, match-cut into 3D).
- **Gate:** at the 480p draft, raise any frame that looks ordinary as a still before HD (full AA, high samples); kit format checks pass.
- **Frame 0** moves, no title card, no narration, works on mute; at most one main line of 3–5 words in the safe band; readable at 200 px tall, never the answer. By 0.5 s something surprising; by 1.5 s name the subject in plain words and the stakes; sound hit on frame 0. Games/puzzles: rules on screen by 3 s in ≤ 2 short lines.
- **Payoff at ~60–80%**, held 2–3 s. Loops are a bonus: seamless only if it doesn't dilute the ending; else hard cut answer → bet. Overlays leave before the seam. Kit loop check: last ≈ frame 0 (mean diff < 2/255) and motion continuity.
- **Variety (inside the signature frame):** the look comes from the video's identity. Reel-only axes: setting, camera, music bed, plus (v4) structure, text form and the wildcard, from `core/reel/variety_draw.py`. The counter, header position/size and sound logo are the fixed frame; the header's font, colour and entrance are a variety axis under the 2026-12-23 test (see Signature frame).
  - Differ from every finished reel on ≥ 2 of the 3 axes, and from the last 3 reels on both camera and music bed.
  - Log a Look-register row. Variety never costs quality. Feed-row check: frame 0 beside every finished reel's at feed size. The shared frame is intended; the subject and scene must not look like a sibling's.
- **Format:** 1080×1920, 60 fps, **15–25 s** (2026-12-27 API data: every Short of 39–58 s got 39–1,432 views; the 16–24 s ones got 759–16.7k. The long ones were also the earliest, so this is partly a confound, but every reel built since is 16.5–24 s and it costs nothing). Over 25 s needs a reason written in the plan; never over 30 s. **Safe zones:** nothing in the top 220 px, bottom 420 px, right 140 px.
- **Beat:** cuts on a beat grid, default 120 BPM (0.5 s beat, 2 s bar); with a trend sound, measure onsets, never estimate. One export per reel: `*_reel.mp4` (our mix, −14 LUFS); `*_trendsync.mp4` (SFX at −24 LUFS) only if the user names a trend; never download or ship anyone else's audio.
- **Honest:** each reel has its own `verify.py` for maths plus kit checks; caveats in description and pinned comment. **New footage only**: never a cut of the long video (models may be reused). Set the Short's **Related video** to the long video; Instagram link via bio/story; text says "full video", never "link".
- **Effort:** S ≈ ½ day, M ≈ 1 day, L ≈ 2 days.
