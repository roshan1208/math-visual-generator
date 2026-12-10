---
name: math-series-storytelling
description: User feedback on math videos — script/story is the key; hook must make viewer understand and wonder; slow pace; music only where it enhances; long-form OK
metadata:
  node_type: memory
  type: feedback
  originSessionId: a3f939bc-cf02-4881-9a10-4454f1edfa43
  modified: 2026-12-08T06:46:34.613Z
---

On 2026-12-08 the user reviewed infinite_hotel v1. Their verdict: the visuals were great, but the video "felt too fast". The hook gave no time to wonder, and there was no connection with the audience. They prefer planets_gap's storytelling narration and detail.

Rules from that review:
- **Script and content are the key.** The problem statement must be clearly understood before the answer: start from something familiar, ask the question, pause, and say why it seems impossible. Only then give the trick. Explain *why* each step works.
- **Pace:** about 2.3–2.5 words/s with real pauses. Never speed up on the hardest idea; v1 hit 3.3 w/s on its Cantor reveal.
- **Format:** regular YouTube videos (not Shorts) are fine. Length is my call; about 4 min for infinite_hotel.
- **Music:** use it only where it enhances the story, not as a constant bed. Leave silence for the questions and wonder beats, and bring the music in on payoffs.
- **Voice:** the user picked kokoro am_michael for infinite_hotel. It is a deliberate exception to the no-repeat voice rule in [[math-series-variety]], because they liked planets_gap's narration.

**Why:** retention comes from curiosity, and curiosity needs a problem the viewer feels.
**How to apply:** before building scenes, write the script with explicit wonder beats and have the user review it. See [[math-visual-pipeline]].

**Hook lesson (bayes_test v2, 2026-12-09):** the user judged v1's first 30 s the weakest part (a desk of UI text, choppy slow fragments then a fast lurch, the surprise only at 0:31) even though the second half was "top notch". Rules now: open inside the video's signature world with motion from frame one (never a "slide" intro); land the surprising answer by ~0:15–0:20; keep hook pacing even (2.3–2.8 w/s; avoid many [pause]-split fragments, Kokoro reads each as a flat sentence); move side facts (studies, dates) to the description. narrate.py now takes a per-section `"rate"` to even out pace.
