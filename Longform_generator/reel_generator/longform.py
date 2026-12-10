"""Long-form (6-20 min) script engine: research -> outline -> chapters -> checks -> critic rewrite.

Why this shape: a long video lives or dies on retention structure, not on the edit. So the script is built
from verified research, a promise-and-open-loops outline, and chapter writing that must close or re-open a
loop every 30-60 s. Everything is deterministic-checked, then LLM-critiqued, before any render is spent.
Output (output/<slug>/): research.json, outline.json, script.json (beats), report.md.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

WPM = 150                     # narration pace at speaking_rate ~1.0
MAX_BEAT_WORDS = 42           # one beat = one shot group (~8-14 s); keeps the cut rhythm
BANNED = ["in today's video", "let's dive in", "dive into", "without further ado", "buckle up", "in this video",
          "welcome back", "don't forget to", "smash that", "game-changer", "delve", "in conclusion",
          "it's important to note", "at the end of the day", "in the world of", "let's get started"]


# ---------------------------------------------------------------- LLM plumbing
# Each pipeline step runs `claude -p` (the user's Claude Code sign-in, no API key). Cost notes, measured 2026-12-05:
# - the default Claude Code harness (system prompt + every tool definition + settings/MCP) costs ~$0.07 per call before
#   any work; these steps need none of it, so calls run lean (own short system prompt, only the tools they use): ~$0.002.
# - CLI aliases ("opus", "haiku") resolve to older, pricier models; pin current ids per tier instead.
LLM = {
    "write": {"model": "claude-opus-5-5"},                         # research, outline, chapters, critic: facts + hooks
    "structure": {"model": "claude-sonnet-5-5", "effort": "medium"},  # shot lists, media audit, treatment, next episode
    "vision": {"model": "claude-haiku-5-5"},                       # contact-sheet picks / descriptions
}
FALLBACK = {"claude-opus-5-5": "claude-opus-5", "claude-sonnet-5-5": "claude-sonnet-5", "claude-haiku-5-5": "claude-haiku-4-5"}
SYSTEM = ("You are a precise specialist inside an automated documentary-video pipeline. Follow the instructions exactly, "
          "never invent facts, and reply in exactly the requested format with no extra prose.")
_too_old: set = set()                                              # models this CLI version rejects (until `claude update`)


def configure_llm(config: dict):
    """Optional per-tier overrides from config.yaml (longform.llm.<tier>.model / effort)."""
    for tier, v in ((config.get("longform") or {}).get("llm") or {}).items():
        if isinstance(v, dict):
            LLM.setdefault(tier, {}).update({k: v[k] for k in ("model", "effort") if v.get(k)})


def run_claude(prompt: str, tier: str = "write", tools: tuple[str, ...] = (), add_dir: Path | None = None,
               timeout: int = 900, retries: int = 3) -> str:
    exe = shutil.which("claude") or shutil.which("claude.cmd")
    if exe is None:
        raise RuntimeError("Claude Code CLI not found on PATH")
    spec = LLM.get(tier, LLM["write"])
    model = spec["model"]
    err = ""
    for attempt in range(retries):
        if model in _too_old:
            model = FALLBACK.get(model, model)
        cmd = [exe, "-p", prompt, "--model", model, "--system-prompt", SYSTEM, "--disable-slash-commands", "--strict-mcp-config",
               "--setting-sources", ""]
        if spec.get("effort"):
            cmd += ["--effort", spec["effort"]]
        cmd += ["--tools", *tools] if tools else ["--tools", ""]
        if tools:
            cmd += ["--allowedTools", *tools]
        if add_dir:
            cmd += ["--add-dir", str(add_dir)]
        r = subprocess.run(cmd, capture_output=True, timeout=timeout)
        out = r.stdout.decode("utf-8", "replace")
        if r.returncode == 0 and "does not support this model" not in out:
            return out
        if "does not support this model" in out + (r.stderr or b"").decode("utf-8", "replace") and model in FALLBACK:
            _too_old.add(model)                                    # CLI predates this model: use the previous one, no wait
            continue
        err = (r.stderr or r.stdout).decode("utf-8", "replace")[:300]
        time.sleep(8)
    raise RuntimeError(f"claude -p failed: {err}")


def _claude(prompt: str, web: bool = False, timeout: int = 900, tier: str = "write") -> str:
    return run_claude(prompt, tier, ("WebSearch", "WebFetch") if web else (), timeout=timeout)


def _json(text: str):
    text = re.sub(r"^```(?:json)?|```$", "", text.strip(), flags=re.M).strip()
    m = re.search(r"(\{.*\}|\[.*\])", text, re.S)
    if not m:
        raise ValueError("no JSON in reply: " + text[:200])
    return json.loads(m.group(1))


def _ask_json(prompt: str, web: bool = False, tries: int = 3, tier: str = "write"):
    note = ""
    for _ in range(tries):
        try:
            return _json(_claude(prompt + note, web=web, tier=tier))
        except Exception as exc:                                 # bad JSON -> ask again with the error
            note = f"\n\nYour last reply was not valid JSON ({str(exc)[:120]}). Reply with ONLY valid JSON."
    raise RuntimeError("could not get valid JSON")


# ---------------------------------------------------------------- 1. research
RESEARCH_ASK = """You are the researcher for a YouTube explainer channel for English-speaking viewers.
TOPIC: {topic}
Use web search to find what is TRUE, SURPRISING and CHECKABLE. Prefer primary sources: papers, official reports,
reputable journalism, books by the researchers. Never invent a number, quote, date or name.

Reply with ONLY JSON:
{{"working_title": str,
 "core_question": "the one question the whole video answers",
 "surprising_angle": "the counter-intuitive truth that makes this worth a click",
 "common_misconception": "what most viewers wrongly believe",
 "facts": [{{"claim": "one precise, checkable claim", "detail": "number/date/name that makes it vivid",
            "source": "publication + title", "url": "https://...", "confidence": "high|medium"}}],
 "stories": ["a concrete real human story or incident with names/dates, 2-3 sentences each"],
 "analogies": ["an everyday analogy that makes the hard part click"],
 "open_questions": ["things experts still disagree on - honesty builds trust"]}}
Give at least 14 facts and 3 stories. Drop anything you cannot source (confidence below medium)."""


def research(topic: str) -> dict:
    return _ask_json(RESEARCH_ASK.format(topic=topic), web=True)


# ---------------------------------------------------------------- 2. outline
OUTLINE_ASK = """You are a top YouTube explainer showrunner (think the retention craft of Veritasium, Vox and Kurzgesagt).
Plan a {minutes}-minute video for English-speaking viewers.

RESEARCH (the only facts you may use):
{research}

Design for RETENTION:
- cold_open: 15-25 s. FORMAT for this episode: {cold}. No greeting, no channel intro.
- promise: one sentence of what the viewer will understand by the end, plus a tease of the best moment (the payoff).
- {n_chapters} chapters. Each chapter: a clear job, ONE open loop it raises (a question the viewer needs answered)
  and where it gets closed (later chapter number or this one). Every chapter ends by raising or answering something -
  never a flat summary. Mix: story, mechanism, evidence, twist, implication.
- Escalate: each chapter should feel more surprising or more personal than the one before.
- payoff chapter closes the main loop with something that recontextualises the opening.
- ADVERTISER-FRIENDLY: YouTube limits ads on suicide/self-harm detail, graphic violence, sexual content, hate,
  dangerous acts and medical claims. Plan chapters so the story lands without them; end on insight, not tragedy.
- title options must be honest (no lies the video cannot pay off), curiosity-driven, <= 60 characters.

Reply with ONLY JSON:
{{"title_options": [5 strings], "thumbnail": {{"concept": str, "text": "<= 3 words"}},
 "cold_open": {{"goal": str, "facts_used": [indexes into research.facts]}},
 "promise": str,
 "chapters": [{{"title": str, "job": str, "open_loop": str, "closes_loop_in": int,
               "facts_used": [indexes], "story_used": int|null, "seconds": int, "visual_mood": str}}],
 "payoff": str, "ending": "one-line soft ending (no begging for likes)"}}
Chapter seconds + cold open + promise must total about {seconds}."""


def outline(research_data: dict, minutes: int) -> dict:
    n = max(4, round(minutes * 0.9))
    from reel_generator import lf_look
    cold = lf_look.cold_open_hint(str(research_data.get("topic") or json.dumps(research_data)[:200]))
    return _ask_json(OUTLINE_ASK.format(minutes=minutes, n_chapters=n, seconds=minutes * 60, cold=cold,
                                        research=json.dumps(research_data, ensure_ascii=False, indent=1)))


# ---------------------------------------------------------------- 3. chapters (beats)
CHAPTER_ASK = """You are the scriptwriter. Write ONE section of a {minutes}-minute YouTube explainer, as spoken narration.

VIDEO: {title}. PROMISE: {promise}
THIS SECTION: {job}
OPEN LOOP TO RAISE/ADVANCE: {loop}
TARGET LENGTH: about {words} words (hard range {lo}-{hi}).
FACTS YOU MAY USE (verbatim truth only; do not add any other statistic, name, quote or date):
{facts}
STORY: {story}
ANALOGIES: {analogies}
WHAT CAME JUST BEFORE (do not repeat it, continue naturally):
{previous}
{extra}
VOICE RULES
- Spoken, second person, concrete. Short sentences, varied rhythm, a few very short ones for punch.
- Specific beats abstract: names, numbers, places, sensory detail. Explain every hard idea with the analogy first.
- Never use these phrases: {banned}.
- No filler, no recaps, no "as we saw". Every sentence must add something new or raise a question.
- Open on a line that pulls the viewer from the previous section; end on a line that makes the next one necessary
  (unless this is the final section).
- Keep it honest: if a point is uncertain, say so briefly.
- NEVER claim a person/company caused an outcome, or built something, unless a fact above says exactly that.
  Quote or paraphrase only; do not stretch a quote into a causal claim.
- ADVERTISER-FRIENDLY: no detailed discussion of suicide/self-harm, graphic violence, sexual content, slurs,
  medical advice or unverified allegations about named living people. Serious subjects stay factual and calm.
- Each metaphor, quote and example is used ONCE in the whole video. ALREADY USED (do not reuse or restate):
  {used}
- Visual rules: graphic template stat ONLY when the beat contains a number; doc_check ONLY when a named
  document/report/ruling/study appears; otherwise prefer footage or bigword.

Split into BEATS: one to three sentences each, at most {beat_words} words, one idea per beat. For each beat give
visual direction for the editor: kind = "footage" (a literal filmable query, 2-4 words, no text/logos/people
faces) or "graphic" (one of: chat_reply, doc_check, predict, network, stat, versus, steps, crowd_one, bigword, cta)
plus a short params note for graphics (numbers/strings must come from the narration).

Reply with ONLY JSON: {{"beats": [{{"text": str, "visual": {{"kind": "footage|graphic", "query": str,
 "template": str, "note": str, "tag": "<=3 word overlay or empty"}}}}]}}"""


def _facts_text(res: dict, idxs: list) -> str:
    facts = res.get("facts", [])
    rows = [f"- {facts[i]['claim']} ({facts[i].get('detail', '')}) [{facts[i].get('source', '')}]"
            for i in idxs if isinstance(i, int) and 0 <= i < len(facts)]
    return "\n".join(rows) or "- (none: rely on story/analogy only)"


def write_section(title: str, promise: str, job: str, loop: str, seconds: int, facts: str, story: str,
                  analogies: str, previous: str, minutes: int, extra: str = "", used: str = "") -> list[dict]:
    words = round(seconds * WPM / 60)
    data = _ask_json(CHAPTER_ASK.format(
        minutes=minutes, title=title, promise=promise, job=job, loop=loop, words=words, lo=int(words * .85),
        hi=int(words * 1.15), facts=facts, story=story, analogies=analogies, previous=previous or "(this is the start)",
        banned=", ".join(BANNED), beat_words=MAX_BEAT_WORDS, extra=extra, used=used or "(nothing yet)"))
    beats = [b for b in data.get("beats", []) if isinstance(b, dict) and b.get("text")]
    if not beats:
        raise ValueError("section had no beats")
    return beats


# ---------------------------------------------------------------- 4. checks
def _ngrams(text: str, n: int = 4) -> set:
    w = re.findall(r"[a-z']+", text.lower())
    return {" ".join(w[i:i + n]) for i in range(len(w) - n + 1)}


def sanitise_visuals(beats: list[dict]) -> None:
    """Never show a stat card without a number or a document card without a document."""
    for b in beats:
        v = b.setdefault("visual", {})
        t = b["text"].lower()
        if v.get("template") == "stat" and not re.search(r"\d", t):
            v["template"] = "bigword"
        if v.get("template") == "doc_check" and not re.search(
                r"document|report|memo|ruling|study|paper|testif|filing|law |act |book|email|presentation", t):
            v["template"] = "bigword"


def check_section(beats: list[dict], target_words: int, is_open: bool = False, prior: str = "") -> list[str]:
    """Deterministic retention lint. Returns problems (empty = pass)."""
    issues = []
    text = " ".join(b["text"] for b in beats)
    n = len(text.split())
    if not (0.8 * target_words <= n <= 1.2 * target_words):
        issues.append(f"length {n} words, wanted ~{target_words}")
    low = text.lower()
    if prior:
        dup = _ngrams(text) & _ngrams(prior)
        if len(dup) >= 3:
            issues.append("repeats earlier sections (reused wording: " + "; ".join(sorted(dup)[:3]) + ")")
    issues += [f"banned phrase: {p!r}" for p in BANNED if p in low]
    for b in beats:
        if len(b["text"].split()) > MAX_BEAT_WORDS + 8:
            issues.append(f"beat too long ({len(b['text'].split())} words): {b['text'][:50]}...")
    sentences = [s for s in re.split(r"(?<=[.!?])\s+", text) if s]
    if sentences:
        avg = sum(len(s.split()) for s in sentences) / len(sentences)
        if avg > 19:
            issues.append(f"sentences too long (avg {avg:.0f} words)")
        if sum(len(s.split()) <= 5 for s in sentences) / len(sentences) < 0.12:
            issues.append("no short punchy sentences")
    if is_open:
        first = beats[0]["text"].lower()
        if len(beats[0]["text"].split()) > 28 or re.match(r"^(hi|hello|hey|welcome|today)", first):
            issues.append("weak cold open: must start mid-story/fact, no greeting, first beat <= 28 words")
    if not any("?" in b["text"] for b in beats[-2:]) and not is_open and "(final)" not in text:
        pass                                                   # loop ending is judged by the LLM critic
    return issues


CRITIC_ASK = """You are a ruthless YouTube retention analyst. Read this script of a {minutes}-minute explainer and
predict where viewers drop off. Be specific and honest; do not flatter.

TITLE: {title}   PROMISE: {promise}
SCRIPT (section: text):
{script}

Reply with ONLY JSON: {{"scores": {{"hook": 0-10, "clarity": 0-10, "momentum": 0-10, "surprise": 0-10,
 "payoff": 0-10, "originality": 0-10}}, "verdict": str,
 "weak_sections": [{{"index": int, "problem": str, "fix": "concrete rewrite instruction"}}],
 "unsupported_claims": [{{"index": int, "claim": str}}],
 "ad_safety_flags": [{{"index": int, "issue": str}}]}}
unsupported_claims = statistics/names/dates NOT in the verified facts, AND any causal or attribution claim ("X built/caused/
led to Y") the facts do not state outright. ad_safety_flags = anything YouTube may limit ads on (suicide/self-harm detail,
graphic violence, sexual content, hate, dangerous acts, medical claims, unverified allegations about living people).
Also list repeated metaphors/quotes across sections as weak_sections. Verified facts:
{facts}"""


def critique(title: str, promise: str, sections: list[dict], research_data: dict, minutes: int) -> dict:
    script = "\n\n".join(f"[{i}] {s['title']}: " + " ".join(b["text"] for b in s["beats"])
                         for i, s in enumerate(sections))
    facts = "\n".join(f"- {f['claim']} ({f.get('detail', '')})" for f in research_data.get("facts", []))
    return _ask_json(CRITIC_ASK.format(minutes=minutes, title=title, promise=promise, script=script, facts=facts))


# ---------------------------------------------------------------- orchestration
def _used_summary(sections: list[dict]) -> str:
    """Compact list of what earlier sections already said, so later ones don't restate it."""
    return "\n".join(f"- [{sec['title']}] " + " / ".join(b["text"][:90] for b in sec["beats"][:12]) for sec in sections)


def build_script(topic: str, minutes: int, run_dir: Path, log=print) -> dict:
    run_dir.mkdir(parents=True, exist_ok=True)

    def cached(name, fn):
        p = run_dir / name
        if p.exists():
            return json.loads(p.read_text(encoding="utf-8"))
        data = fn()
        p.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
        return data

    log("research (web)...")
    res = cached("research.json", lambda: research(topic))
    log(f"  {len(res.get('facts', []))} facts, {len(res.get('stories', []))} stories")
    log("outline...")
    out = cached("outline.json", lambda: outline(res, minutes))
    title = (out.get("title_options") or [res.get("working_title", topic)])[0]
    promise = out.get("promise", "")

    jobs = [{"title": "Cold open", "job": out["cold_open"].get("goal", "hook"), "loop": "the central question",
             "seconds": 25, "facts": out["cold_open"].get("facts_used", []), "story": None, "open": True}]
    for ch in out["chapters"]:
        jobs.append({"title": ch["title"], "job": ch["job"], "loop": ch.get("open_loop", ""),
                     "seconds": int(ch.get("seconds", 60)), "facts": ch.get("facts_used", []),
                     "story": ch.get("story_used"), "open": False})
    stories, analogies = res.get("stories", []), "; ".join(res.get("analogies", []))

    sections: list[dict] = []
    for i, j in enumerate(jobs):                  # sequential: each section sees the one before it
        story = stories[j["story"]] if isinstance(j["story"], int) and 0 <= j["story"] < len(stories) else "(none)"
        target = round(j["seconds"] * WPM / 60)
        prev = " ".join(b["text"] for b in sections[-1]["beats"][-3:]) if sections else ""
        used = _used_summary(sections)
        prior = " ".join(b['text'] for sec in sections for b in sec['beats'])
        extra, beats = "", None
        for attempt in range(3):
            try:
                beats = write_section(title, promise, j["job"], j["loop"], j["seconds"], _facts_text(res, j["facts"]),
                                      story, analogies, prev, minutes, extra, used)
            except Exception as exc:
                extra = f"\nPrevious attempt failed: {str(exc)[:100]}"
                continue
            sanitise_visuals(beats)
            issues = check_section(beats, target, j["open"], prior)
            if not issues:
                break
            extra = "\nFIX THESE PROBLEMS FROM YOUR LAST DRAFT: " + "; ".join(issues[:6])
        if beats is None:
            raise RuntimeError(f"section {i} failed")
        sections.append({"title": j["title"], "beats": beats, "lint": check_section(beats, target, j["open"], prior)})
        log(f"  section {i} '{j['title']}': {len(beats)} beats, lint={len(sections[-1]['lint'])}")

    rep = {}
    for rnd in range(4):
        log(f"critic round {rnd + 1}...")
        rep = critique(title, promise, sections, res, minutes)
        todo: dict = {}
        for w in rep.get("weak_sections", []):
            todo.setdefault(w.get("index"), []).append(f"{w.get('problem', '')} -> {w.get('fix', '')}")
        for w in rep.get("unsupported_claims", []):
            if isinstance(w, dict):
                todo.setdefault(w.get("index"), []).append("REMOVE or soften unsupported claim: " + str(w.get("claim")))
        for w in rep.get("ad_safety_flags", []):
            if isinstance(w, dict):
                todo.setdefault(w.get("index"), []).append("AD-SAFETY: DELETE this material completely (no names of victims, no self-harm/suicide, no minors harmed); do not allude to it; replace with a different verified point that fits the job: " + str(w.get("issue")))
        todo = {i: n for i, n in todo.items() if isinstance(i, int) and 0 <= i < len(sections)}
        if not todo:
            break
        for i, notes in todo.items():
            j = jobs[i]
            prev = " ".join(b["text"] for b in sections[i - 1]["beats"][-3:]) if i else ""
            story = stories[j["story"]] if isinstance(j["story"], int) and 0 <= j["story"] < len(stories) else "(none)"
            others = [sec for k, sec in enumerate(sections) if k != i]
            try:
                beats = write_section(title, promise, j["job"], j["loop"], j["seconds"], _facts_text(res, j["facts"]),
                                      story, analogies, prev, minutes, "\nEDITOR NOTES (must fix all): " + " | ".join(notes),
                                      _used_summary(others))
                sanitise_visuals(beats)
                prior = " ".join(b["text"] for sec in others for b in sec["beats"])
                sections[i] = {"title": j["title"], "beats": beats,
                               "lint": check_section(beats, round(j["seconds"] * WPM / 60), j["open"], prior)}
                log(f"  rewrote section {i}: {notes[0][:70]}")
            except Exception as exc:
                log(f"  rewrite {i} failed: {str(exc)[:80]}")

    words = sum(len(b["text"].split()) for s in sections for b in s["beats"])
    script = {"title": title, "title_options": out.get("title_options"), "thumbnail": out.get("thumbnail"),
              "promise": promise, "topic": topic, "minutes_target": minutes, "words": words,
              "est_minutes": round(words / WPM, 1), "sections": sections, "critic": rep,
              "sources": [{"claim": f["claim"], "source": f.get("source"), "url": f.get("url")}
                          for f in res.get("facts", [])]}
    (run_dir / "script.json").write_text(json.dumps(script, indent=1, ensure_ascii=False), encoding="utf-8")
    (run_dir / "report.md").write_text(_report(script), encoding="utf-8")
    return script


def _report(s: dict) -> str:
    c = s.get("critic", {})
    lines = [f"# {s['title']}", "", f"~{s['est_minutes']} min, {s['words']} words. Promise: {s['promise']}", "",
             f"Titles: {s.get('title_options')}", f"Thumbnail: {s.get('thumbnail')}", "",
             f"## Critic\nscores: {c.get('scores')}\nverdict: {c.get('verdict')}",
             f"unsupported claims: {c.get('unsupported_claims')}", f"ad-safety: {c.get('ad_safety_flags')}", "", "## Script"]
    for i, sec in enumerate(s["sections"]):
        lines += ["", f"### [{i}] {sec['title']}  (lint: {sec['lint'] or 'ok'})"]
        lines += [f"- {b['text']}  _({b['visual'].get('kind')}: {b['visual'].get('query') or b['visual'].get('template')})_"
                  for b in sec["beats"]]
    return "\n".join(lines)


# ---------------------------------------------------------------- topic scouting
TOPICS_ASK = """You are the head of research for a faceless YouTube explainer channel for English-speaking viewers.
NICHE: {niche}
Use web search (YouTube trends, Google Trends, Reddit, recent news, popular explainers) to find {n} video topics that can
get recommended: high curiosity, evergreen or currently trending, and NOT already saturated by famous channels.

For each topic judge honestly:
- a specific counter-intuitive, CHECKABLE hook (a real fact/story that makes people say "wait, what?")
- search demand (what people actually type or ask) and who competes (name 2-3 existing videos/channels)
- angle that makes ours different from those
- ad safety (YouTube advertiser-friendly: avoid suicide/self-harm, graphic violence, sexual content, hate, medical
  claims, unverified allegations about living people, politics)
- how rich the sourceable material is (papers, reports, books, documented stories)
Reply with ONLY JSON: [{{"topic": "working title as a question or claim", "hook": str, "why_now": str,
"search_terms": [str], "competition": [str], "our_angle": str, "ad_safety": "green|yellow|red", "sources": "rich|ok|thin",
"scores": {{"novelty": 0-10, "demand": 0-10, "storytelling": 0-10}}}}]
Sort best first. Drop anything red."""


def scout_topics(niche: str, n: int = 10) -> list[dict]:
    rows = _ask_json(TOPICS_ASK.format(niche=niche, n=n), web=True)
    rows = [r for r in rows if isinstance(r, dict) and r.get("ad_safety") != "red"]
    rows.sort(key=lambda r: -sum((r.get("scores") or {}).values()))
    return rows
