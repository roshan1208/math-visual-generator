# SCRIPT_CARD: script rules (content is the user's #1 priority)

A curious 12-year-old must understand something surprising and feel it. References: `planets_gap/script.json`, `infinite_hotel/script.json`.

## Long-form v3: the definitive video (2027-01-02; overrides anything below that conflicts)
Why (user, 2027-01-02): "every video must be the BEST… if someone needs info on a similar topic, our video should cover it… okay to increase length". Data (DATA_LOG 2027-01-02): a long video lives or dies on its home-feed test, and CTR decides it (point_nine 5.0% → 10.6k impressions; minus_twelfth 3.8% → 1.6k; wagon_wheel 2.6% → 156). Watch hours = views × minutes watched, so a 15-min video at 35% earns about 3× the hours per view of a 6-min video at 30%. YPP needs 4,000 hours (8,000 from 1 Feb 2027).

1. **Packaging first (chat A, before any script).** Write 3 title + thumbnail concepts. Each title is the searched phrase plus the surprising claim, stated flat ("0.999… Isn't Almost 1. It IS 1." beat the softer title 54–46 in A/B). Each thumbnail is one bright real hero object plus ≤ 3 words that state the claim, never a vague question ("WHICH WAY?" got 2.6%). Judge them at 160×90 beside the top 6 YouTube results for the topic (the user pastes a screenshot, or use their titles). Pick one, plus a true alternative for Test & compare. The script's first 30 s must deliver exactly that promise.
2. **Coverage map (the "definitive" rule).** Research what people really ask: YouTube and Google autocomplete, "People also ask", the top 3 videos' comments, Reddit and Quora threads. List the 8–15 questions a curious viewer types about this topic. The video answers every one, or says plainly why not. Each becomes a chapter or a beat, **named as the searched question** ("Why does 1 + 2 + 3… equal −1/12?"). Record the map in `script_review.md` with its sources. If the topic can't fill 8 honest questions, it's a short long video (6–8 min) or a reel, not a flagship.
3. **Length from coverage, never padding: 10–20 min for a flagship**, 6–9 min for a focused video. Every minute must pass the boredom test. Longer is allowed only when the coverage map needs it.
4. **Three acts, each with its own payoff.**
   - Act 1 (0–25%): the famous claim, shown and proved. The opening gate below still applies.
   - Act 2 (25–70%): the deeper *why* and the real world, covering the misconceptions and the practical consequences from the coverage map.
   - Act 3 (70–100%): the biggest version: history, the frontier, or where it breaks. It ends on the callback image.
   - Re-hook at every chapter: open the next question before closing the current one.
5. **Wow map: one wow moment per chapter, plus 3–5 hero set pieces per video** (scale jump, cross-section, physics sim, true-scale comparison, bullet-time, transformation: REEL_CARD v4 §3 toolkit). Each is listed with its time, what it shows and why it's new, in `shots.json` and `script_review.md`. Judge every set piece at the stills stop: "would this alone make someone send the video to a friend?"
6. **Receipts on screen:** the real paper or record (title, author, year), real footage or photos where the real thing exists, and every number in `verify.py`. This is what makes the video the one people cite, and the clearest "a person researched this" signal (AUTHENTICITY.md).
7. **Narration for the ear:** a conversational voice, questions the viewer would ask said aloud, a varied rhythm (short punch lines between longer ones), a `[1.0]`+ beat after every payoff, and one voice per video (am_michael or af_heart). A read-aloud pass: the fresh-eyes subagent reads the whole narration and marks every line that sounds written, not spoken.
8. **Three independent reviews before the user sees the script**, each a fresh subagent given only the script and the coverage map: (a) **viewer** (a curious 14-year-old: where bored, where lost, per chapter); (b) **pedant** (an expert hunting errors and overclaims); (c) **competitor** (what the top 3 videos cover or show better than this). Fix or justify every finding in `script_review.md`.
9. **The bar, scored in `script_review.md` (all ≥ 4, as the gate below):** 16 Packaging (CTR concept) · 17 Coverage (every mapped question answered) · 18 Wow map (one per chapter, 3–5 set pieces) · 19 Three acts (each with its own payoff) · 20 Receipts · 21 Reviews (all three passed).
10. **Catalogue:** each video closes by naming one already-published video that answers the next natural question (end screen). Every video goes in a topic playlist (Space scale, Infinity, Probability, Perception, Geometry), so viewers keep watching our videos and those hours count.


## Opening gate (channel data 2026-12-15; overrides anything softer below)
Retention showed we lose 35–40 of 100 viewers by 0:30 (target ≥ 70% still watching), and screen_yellow got dislikes
because its title's promise (a yellow pixel) first appeared at 2:44. Check with `python core/opening_check.py videos/<name>`:
1. **First spoken sentence = the title's claim** (or the belief it breaks). The familiar problem comes after it, not before. No greeting, logo, channel intro or "in this video". Sound starts at frame 0 with the designed opening bed (never silence: final_check fails dead air).
1b. **0:03–0:15:** one sentence that makes the contradiction *felt* (why the claim sounds impossible to a normal person).
2. **0:00–0:03:** the thumbnail's hero image is on screen (real or photoreal, already moving).
3. **By 0:30:** the proof is visibly underway: the animation is doing something, not illustrating talk.
4. **By 0:40:** the title/thumbnail promise is *shown* (the what). The *why* stays the payoff at 55–75%.
5. **By 2:30:** the second layer starts (real-world consequence, common misconception, or the bigger version).
   It is the reason the video is longer than a Short. No honest second layer → reel/Short only, no long video.
   **Minimum length 6:00 since v3** (claim + proof + second layer); flagships 10–20 min from the coverage map; if the script can't honestly fill 6:00, it becomes a reel only.
- A new visual or logical turn every 30–40 s; no stretch where the narration only describes what's already on screen.
- Titles: the claim, < 60 chars, the searched phrase in it. Absolute words ("never", "exactly", "no") only if they
  survive a pedant; otherwise soften ("only three lights", not "exactly three"). Over-promising costs likes.

## Spine
1. **Hook (first 5 s):** a familiar belief broken, or the impossible claim. No greeting, no "in this video". The opening frame shows it.
   - First 45 s (the user is pickiest): world on screen and moving from frame one, never typed text alone; surprising answer lands by ~0:20; nothing said twice and no pause over 1 s before 0:45; main world fully running by ~0:40; steady 2.3–2.8 words/s.
   - Open on the real thing (real photo/clip or photoreal 3D, already moving), then the bet or task in ≤ 12 spoken words.
   - Promise a spectacle: flash ≤ 1 s of the payoff image, unexplained, inside the first 10 s (if it doesn't give the answer away).
2. **Problem:** make it feel impossible. Ask, then wait `[1.0]`–`[1.4]` and list the reasons. Never answer within 2 s of asking.
3. **Ladder:** one idea per step; each starts with an everyday picture, then the math; says why (contrast with the normal case); big numbers at human scale; a running scoreboard when there is a quantity.
4. **Tension and turn:** escalate; a false victory, then "Not quite."; honest caveats as drama.
5. **Payoff:** answers the hook's exact question in one line, with the visual proving it. Hardest idea gets the most time, never faster.
   - The claim lands ~0:20; the *proof the viewer sees* is the biggest visual moment at ~55–75% of runtime, works with sound off, music lands on it, held beat `[1.0]`+ after.
   - Bet/task in the first 15 s; visible progress; open the title's promise in 15 s, pay it before ~40% of runtime; length from the coverage map (v3 §3); one try-it-yourself moment.
6. **Ending lands:** never a new unanswered question or teaser as the last beat (a one-line pointer may follow). Last 20 s add no new information; final image = opening image seen differently; last line pays the title in ≤ 12 words; music resolves on it (chord, not fade); hold 2–3 s before any end card. Closing gesture is topic-specific. After the hold, one spoken line may name an **already published** video's claim (its end-screen card); never "like and subscribe". End screen (last ~15 s): exactly one video element (that video) + one subscribe element, nothing else; outro music no longer than the end screen. Retired, never reuse: "So next time you…", "Mathematicians call this…", "By the end, you'll see…", "Think about it for a…", "Not roughly. Exactly.", repeated "Most people say…".

## Easy to follow (above style and spectacle)
One question per section, asked aloud. One new thing per picture. Cue picture to word within ~0.2 s; nothing moves that the narration ignores. One colour = one meaning all video; accent only for the answer. Picture before name; ≤ 3 new terms per video; maths one line at a time with its picture. Real before abstract (match-cut to the diagram). Breathe 1–1.5 s after each "aha"; never two new ideas back to back. One-picture recap (3–5 s) before Act 2 and every twist. Numbers one at a time, rounded. Fresh-eyes check before scene work: haiku subagent gets only narration + one-line picture descriptions, quotes every line where a curious 13-year-old gets lost; fix or justify each.

## Long and gripping (v3: 6–9 min focused, 10–20 min flagship; zero boring stretches)
Act 1 (hook→payoff, 2–4 min) + Act 2 that raises the stakes (not recap or fun facts); no honest Act 2 = stay short. Open loop in the first 30 s, paid in Act 2. Re-hook ≤ every 60 s. Something new on screen every ~8 s. Chapters 20–60 s. Recap ≤ 1 sentence. Boredom test every 30 s: "what is the viewer wondering?"

## Language
Sentences ≤ 14 words; "you"; active; concrete; one rounded number each; no jargon before an example. Banned: "basically", "simply", "obviously", "it turns out", "fascinating", "mind-blowing". Run `python core/ai_phrases.py videos/<name>`: fix every HARD hit in own words; fix or justify each warning. Pace 2.4–2.6 w/s speaking, 2.0–2.3 overall (Kokoro `"rate"` −8%…+0%); pauses `[0.3]` beat, `[0.6]` before reveal, `[1.2]`+ think. Every fact in `verify.py`; hedge estimates; original wording.

## Shape and style (from identity.json, on top of the spine)
Shapes and styles: see `identity.py`.

## Gate: `script_review.md`
Full narration + score each criterion 1–5 with one line of evidence; **all ≥ 4**; show the user, wait for OK, then add `Approved by user: <date>`.
1 Hook · 2 Problem · 3 Example · 4 Why-not-what · 5 No leaps · 6 Tension · 7 Payoff · 8 Ending · 9 Language (ai_phrases passes, 2.4–2.6 w/s) · 10 Shape & style · 11 Gripping · 12 Everyone-to-the-end (last third as easy as first; ONE big idea after the payoff; ≤ 2 named scientists; caveats one line) · 13 Satisfaction (bet early; payoff ~55–75%, held; ending lands; feel "wow", not "ok") · 14 Easy to follow (opens on real thing, fresh-eyes check passed) · 15 Opening gate (paste the `opening_check.py` output; all 5 points met, each with its time) · 16–21 Long-form v3 (Packaging, Coverage, Wow map, Three acts, Receipts, Reviews).
