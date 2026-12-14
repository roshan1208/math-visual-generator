# Script guide: content is the key (the user's top priority)

The visuals vary from video to video; the writing standard never does. Every script must make a curious
12-year-old understand something surprising, and feel it. The references the user liked:
`videos/planets_gap/script.json` and `videos/infinite_hotel/script.json`. Read both before writing.

## The spine every script follows
1. **Hook (first 5 s).** Open on something familiar the viewer already believes, then break it, or state the
   impossible claim outright. No greeting, no "in this video". The opening frame shows the hook.
   *"In most pictures, the Moon sits right next to the Earth. Like this. [0.5] That's wrong."*
   **The first 45 s are where the user is pickiest** (bayes_test v1 was sent back for its opening, then its
   0:25–0:45 stretch). Rules:
   - The world is on screen and moving from frame one. Never open on typed text alone.
   - The surprising answer or number lands by about 0:20. bayes v1 had it at 0:31, which was too late.
   - Nothing said twice, and no pause over 1 s, before 0:45.
   - The main world is fully running by about 0:40. bayes v1 got there at 0:58.
   - The pace stays steady through the opening, 2.3–2.8 words/s, with no lurch between sections.
   - **Open on the real thing (2026-12-14).** Frame one is the familiar object as it really is: a real photo or clip
     (VISUAL_STANDARD.md §9) or a photoreal 3D replica, already moving. Then the bet or task, in ≤ 12 spoken words.
   - **Promise a spectacle.** Where it doesn't give the answer away, flash ≤ 1 s of the payoff image, unexplained,
     inside the first 10 s, so the viewer knows something worth waiting for is coming.
2. **The problem.** Make the viewer *feel* why it seems impossible, before any answer. Pose the question, then
   **wait** (`[1.0]`–`[1.4]`) and list the reasons it can't work. Never answer within 2 s of asking.
   *"Nobody is checking out. There's no empty room anywhere. And there is no last room."*
3. **The explanation, as a ladder.** One idea per step. Each step:
   - starts with an **everyday example or picture** ("everyone, please step one door up"), and only then the math;
   - explains **why** it works, not just what happens, usually by **contrast with the normal case**
     ("In a normal hotel, this fails. The guest in the last room has nowhere to go.");
   - puts big numbers on a **human scale** ("eleven Earths wide", "thirty Earths in the gap");
   - keeps a **running scoreboard** when there's a quantity ("three planets in, and we've used six percent").
4. **Tension and the turn.** Escalate the stakes step by step. Give a false sense of victory ("it can take
   anything... right?"), then turn it ("Not quite."). Use honest caveats as drama: planets_gap's "Neptune
   doesn't fit... but the Moon doesn't sit still" is the best moment in that video.
5. **The payoff.** The reveal answers exactly the question the hook asked, in one clear line, with the visual
   proving it. Give the hardest idea the most time; never speed up there.
   **Satisfaction (2026-12-14, from the reel review: "I expected more, some satisfaction is missing").** The
   surprising *claim* lands by ~0:20 (it's the stake), but the *proof the viewer can see for themselves* is the
   payoff: the biggest visual moment of the video, at ~55–75% of the runtime (Act 1's end), shown in the picture so
   it works with the sound off, with the music landing on it and a held beat (`[1.0]`+) after it. The title and
   thumbnail promise must be paid by that moment, not by a sentence. Ways in: give the viewer a bet or a task in the
   first 15 s that the payoff settles (screen_yellow's "say who it is the moment you know", planets_gap's "will they
   all fit?"); make the build-up visible progress toward it (a scoreboard, a stack growing, a picture sharpening).
   **First Studio data (2026-12-14):** screen_yellow (5:42) keeps viewers 1:51 on average (32%), and its title's
   payoff ("yellow appears") only comes at 3:18, so most viewers leave before the promise is kept. planets_gap (1:53)
   keeps 58%. Likes run at ~0.6–0.8% of views and shares at 0 on both. So: **open the title's promise in the first
   15 s and keep it the spine; pay it off before ~40% of the runtime (or keep a stronger hook running until it
   lands); make the runtime as short as the story allows (4–6 min unless every minute earns its place)**; and give
   one **try-it-yourself moment** viewers can do with what they have (zoom a phone camera into a screen, close one
   eye), which is what people share and comment on.
6. **The satisfying ending.** It lands, it doesn't fade or redirect: never end on a new unanswered question or on a
   "next episode" teaser as the last beat (a one-line pointer to the next episode may follow *after* the ending has
   landed). Echo the opening image or words, now changed by what we learned, and give the idea
   its proper name only after it's understood, in this video's own way (Benford's ending just says "Benford's
   law." over the chart). The final line should leave a picture in the viewer's head ("remember what fits in
   *between*").
   **How it lands (2026-12-14):** the last 20 s add no new information. The final image is the opening image (often
   the real photo or clip), now seen differently because of what we learned. The last spoken line pays off the
   title in ≤ 12 words. The music resolves on that image (a landing chord, not a fade), and the image holds 2–3 s
   before any end card.
   **Retired formulas (authenticity audit 2026-12-13).** Earlier videos used these so often that the same
   wording now repeats across the channel. Don't use them in a new script:
   - "So next time you…" / "Next time you see…" as the sign-off (6 videos already end this way);
   - "Mathematicians (or Physicists) call this…" / "It's called…" to name the idea (7 videos);
   - "By the end, you'll see…" as the promise (5 videos), "Think about it for a…" (3), and "Not roughly. Exactly." (2);
   - "Most people say…" more than once in a row of videos.
   Find this topic's own closing gesture: an action for the viewer that only fits this topic (coin_rotation's
   "There's always one more turn"), a callback (time_dilation), or one plain line and silence (chaos_pendulum).

## Showing it: how the picture explains (learned from infinite_hotel v2, the user's favourite)
The narration and the picture explain together. These principles carry over to any topic and any look:
- **One persistent world.** The whole story happens in one place built for this topic (the corridor of doors,
  the gap between Earth and Moon), and the camera travels inside it. Avoid a sequence of disconnected slides.
- **Characters with roles.** Give the key things a consistent colour and role (the orange newcomer, the black
  residents). The viewer should always know who is who without being told.
- **Show the action, then the rule.** The symbols arrive *after* the viewer has watched it happen, as a small
  rule card (`n → n+1`, `n → 2n`). Math is the summary of what they just saw.
- **Contrast inset.** When the narration says "in a normal hotel, this fails", show the normal case small and
  alongside, not instead.
- **Guided walk through the proof.** A highlight steps through it in time with the words ("first digit... second
  digit..."), one step per spoken phrase.
- **Callback ending in the same world.** Return to the opening place, now labelled with what we learned.

## Easy to follow: never lose the viewer (2026-12-14: "top notch, easy to follow, not confusing")
A confused viewer leaves, however beautiful the picture. These rules sit above style and above spectacle:
- **One question at a time.** Each section answers one question the viewer could say in their own words, and the
  narration asks it out loud at the start of the section. They always know what we're trying to find out right now.
- **One new thing per picture.** A shot introduces one new object or idea; everything else on screen is already
  known. If two things are new, split the shot (einstein_tile's "felt complicated" was fixed this way).
- **Say it when you show it.** The word and its picture arrive together (cue to the word, within ~0.2 s), and the
  thing being talked about is the one highlighted. Nothing moves on screen that the narration ignores.
- **Colour means one thing, all video long.** One colour per role; the accent only for the answer.
- **Picture before name.** Show the thing working, then name it. At most 3 new terms per video. A symbol appears next
  to its picture in the same colour; maths one line at a time, never a line of maths without its picture.
- **Real before abstract.** Start each idea from the real thing (a real clip or photoreal 3D), then strip it down to
  the diagram with a match-cut, so the diagram always stands for something the viewer has seen.
- **Breathe after every "aha".** 1–1.5 s with no new information after each key step (the picture settles, the
  music carries). Never stack two new ideas back to back.
- **Recap in one picture before every turn.** Before Act 2 and before any twist, one frame that holds everything so
  far, for 3–5 s.
- **Numbers one at a time,** rounded, each with a human-scale comparison; exact values go in the description.
- **Fresh-eyes check (cheap, before scene work).** Spawn a subagent on the smallest model (haiku) with only the
  narration text and a one-line description of each picture, nothing else, and ask: "Quote every sentence where a
  curious 13-year-old would get lost or bored, and say why." Fix each hit or write down why it stays.

## Long and gripping: 5–8 minutes with zero boring stretches (the user won't trade quality for length)
Length comes from **more story**, never from slower telling. A 7-minute video is two connected mysteries, not one
mystery explained slowly.
- **Two acts.**
  - Act 1 is the spine above: hook → problem → ladder → payoff, in 2–4 min.
  - Act 2 is the **depth section**: a second, bigger question that the first payoff opens up. Examples: "but why
    π?" (colliding_blocks); "a second positive test" (bayes_test); "real cities that removed a road" (braess);
    "so what about a sphere?" (antipodes).
  - It must raise the stakes. A recap, a list of applications, or "fun facts" is not a depth section.
  - If a topic has no honest Act 2, keep it short.
- **Open loop in the first 30 s.** Promise something the viewer only gets later ("by the end, you'll see why
  this works for any shape at all"), and pay it off in Act 2.
- **Re-hook at least every 60 s.** Ask the viewer a question, make a prediction challenge ("pause and guess"), use
  a turn ("But..."), or land a hit moment. narrate.py warns about any longer gap (infinite_hotel's longest gap is 48 s).
- **Something new on screen every ~8 s:** a new object, a camera move, a reveal or a number. Never two explaining
  sections in a row without an action beat between them.
- **Chapters.** Sections of 20–60 s, each with its own small question, so the YouTube chapters read like a list
  of mysteries.
- **Recaps:** one sentence at most, and only as a springboard into the next question.
- **Boredom test (read it aloud):** at every 30-second mark, ask "what is the viewer wondering right now?" If
  there's no answer, that stretch gets cut or rewritten.

## Language rules
- Short sentences (aim for ≤ 14 words). Fragments are welcome: "True sizes. True distance."
- Talk to "you". Active voice. Concrete nouns. One number per sentence; round it ("about 376,000 km").
- Never use jargon before an example has earned it. Banned: "basically", "simply", "obviously", "it turns out",
  "fascinating", "mind-blowing" (show it instead of saying it).
- **Never sound machine-written.** Viewers now spot "AI slop" phrasing instantly, and one stock line is enough to get
  the whole channel called "fully AI". Run `python core/ai_phrases.py videos/<name>` on every draft: any HARD hit
  ("let's dive in", "here's the catch", "delve", "in this video", "ever wondered", "testament to"...) is rewritten in
  this video's own words, and each warning (repeated "not just X but Y", "But wait", one sentence opener used 4+
  times, too many "X, Y and Z" lists or questions) is either fixed or kept on purpose. Prefer specific, slightly
  rough human phrasing ("That's a lot of paper.") over polished generic lines.
- Pace: about 2.4–2.6 words/s while speaking, 2.0–2.3 overall with pauses (Kokoro `"rate": "-8%"` to `"+0%"`).
  Pauses are a tool: `[0.3]` for a beat,
  `[0.6]` before a reveal, `[1.2]`+ for "think about it".
- Every fact is checked in `verify.py`. Hedge estimates ("about", "roughly"). Original wording only.
- Length: **aim for 5–8 min when the topic has depth** (see "Long and gripping" below); short topics stay short.
  Never pad. Cut every line that doesn't move the viewer toward the payoff.

## Story shape and narration style vary: the spine doesn't
`identity.json` assigns a **story shape** and a **narration style**, so videos don't feel alike even with the
same two narrators. Apply them on top of the spine above.

| Story shape | How it plays | Example |
|---|---|---|
| `scale_ladder` | Measure, fill or climb, with a running scoreboard to a surprising total | planets_gap |
| `escalating_challenge` | A rule survives harder and harder tests, then one test breaks it | infinite_hotel |
| `mystery` | A strange observation, clues gathered one by one, the case solved | why muons reach the ground |
| `myth_buster` | The common belief, tested live, overturned with evidence | "switching doesn't matter" |
| `guess_first` | The viewer is challenged to guess, intuition is shown far off, then the reason | 23 people, birthdays |
| `thought_experiment` | "You" are inside the scenario, step by step, in second person | card_shuffle |
| `race` | Two approaches or objects compete, and we learn why the winner wins | brachistochrone |

| Narration style | Feel |
|---|---|
| `awe` | Documentary wonder: slower, long pauses, big images |
| `curious_friend` | Conversational, "you", light humour, questions to the viewer |
| `deadpan` | Dry understatement, very short lines, the facts do the shouting |
| `storyteller` | Characters and scenes (a manager, a guest), mini-drama, dialogue |
| `coach` | Direct: "pause and guess", "watch this", challenges the viewer |

## Gate: score the script before any scene work
Write `videos/<name>/script_review.md`: the full narration, then score each line of this table 1–5, with one
sentence of evidence for each. **Every score must be ≥ 4.** Rewrite until it is, then show the user the script
and the scores, and wait for their OK before building scenes (the user reviews every script). Then add the
line `Approved by user: <date>` to script_review.md (narrate.py warns without it).

| # | Criterion | 5 means |
|---|---|---|
| 1 | Hook | Familiar belief broken, or an impossible claim, within 5 s; you'd stop scrolling; answer by ~0:20, world running by ~0:40, no repeats before 0:45 |
| 2 | Problem | The viewer feels why it's impossible before any answer; a real pause to think |
| 3 | Example | Every step leads with an everyday picture a 12-year-old already knows |
| 4 | Why, not what | Each step says why it works, with a contrast to the normal case |
| 5 | No leaps | Read it aloud: no step needs a pause to work out; no undefined term |
| 6 | Tension | Stakes rise; there's a turn or an honest caveat used as drama |
| 7 | Payoff | The reveal answers the hook's exact question, in one clear line |
| 8 | Ending | Echoes the opening, changed by what we learned; leaves a picture |
| 9 | Language | Short sentences, human-scale numbers, no banned words, `core/ai_phrases.py` passes (warnings fixed or justified), 2.4–2.6 words/s while speaking |
| 10 | Shape & style | The assigned story shape and narration style are clearly felt |
| 11 | Gripping | Open loop in the first 30 s; a re-hook every ≤ 60 s; an Act 2 that raises the stakes; passes the boredom test |
| 13 | Satisfaction | The viewer gets a bet or task early; the title/thumbnail promise is paid by a big visual moment they can see for themselves at ~55–75%, held, with the music landing; the ending lands (no fade-out, no closing cliffhanger). One word for how a viewer feels at the payoff: "wow" / "no way" / "oh, that's why" passes, "ok" / "so?" fails |
| 14 | Easy to follow | One question per section, one new thing per picture, picture before name, ≤ 3 new terms, a recap before every turn; opens on the real thing; the fresh-eyes check passed (every hit fixed or justified) |
| 12 | Everyone, to the end | The last third is as easy to follow as the first: every Act 2 step starts from an everyday picture; once the hook's promise is paid off, at most ONE more big idea; ≤ 2 named scientists in the narration; expert caveats are one confident line each, and the rest goes in the description. No run of abstract "why it's really true" sections at the end |

Why #12 exists (why_three, 2026-12-11): the visuals were loved, but after the orbit, flat-animal and knot payoffs
the script stacked four expert layers (a proof by stacking flat worlds, Huygens/Hadamard, Tegmark's time dial,
string theory). General viewers, who are most of the audience, leave there. Experts are won by exactness and one
sharp honest line, not by extra sections.
