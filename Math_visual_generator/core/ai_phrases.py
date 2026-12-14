"""Flag narration that sounds machine-written ("AI slop" tells), before the user reviews a script.

  python core/ai_phrases.py videos/<name>        # one video: hits + warnings, exit 1 on any hard hit
  python core/ai_phrases.py videos/*             # many: one summary line each

Hard hits are stock phrases viewers now associate with AI scripts: rewrite them in the video's own words.
Warnings are patterns that are fine once but read as formula when repeated (counts are per script).
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

HARD = [
    r"let'?s dive in", r"\bdive (?:into|deep)", r"\bdelv(?:e|es|ing)\b", r"\bin this video\b", r"\bbuckle up\b",
    r"\bmind[- ]?blowing\b", r"\bfascinating\b", r"\bgame[- ]changer\b", r"\btapestry\b", r"\btestament to\b",
    r"\bembark\b", r"\bunlock(?:s|ing)? the\b", r"\bunleash", r"\bthe realm of\b", r"\bin the world of\b",
    r"\bit'?s (?:important|worth) (?:to note|noting)\b", r"\bin conclusion\b", r"\bin summary\b",
    r"\b(?:have you )?ever wondered\b", r"\bhere'?s the (?:thing|kicker|catch)\b", r"\bmight surprise you\b",
    r"\byou won'?t believe\b", r"\bstay tuned\b", r"\bsmash that\b", r"\bwithout further ado\b",
    r"\bplays? a (?:crucial|pivotal|key) role\b", r"\bpivotal\b", r"\bintricate\b", r"\bseamless(?:ly)?\b",
    r"\belevate\b", r"\bharness(?:es|ing)?\b", r"\bnavigat(?:e|ing) the\b", r"\blandscape of\b",
    r"\bcaptivating\b", r"\bbreathtaking\b", r"\bbasically\b", r"\bsimply\b", r"\bobviously\b",
    r"\bit turns out\b", r"\bwhat if i told you\b", r"\bthe truth is\b", r"\bjourney (?:into|through)\b",
    r"\bmysteries of the universe\b", r"\bblow your mind\b", r"\bthe answer is simple\b",
]
WARN = {  # pattern: allowed count per script
    r"\bnot just\b[^.?!]{1,60}\bbut\b": 1,       # "not just X, but Y"
    r"\bisn'?t just\b": 1,
    r"\bit'?s not about\b[^.?!]{1,60}\bit'?s about\b": 0,
    r"\bimagine\b": 3,
    r"\bbut wait\b": 0,
    r"\bhere'?s why\b": 1,
    r"\band that'?s (?:why|how|the)\b": 2,
    r"\bthe answer\?": 1,
    r"\bin other words\b": 1,
    r"\bthink about (?:it|that)\b": 1,
}


def narration(video: Path) -> str:
    d = json.loads((video / "script.json").read_text(encoding="utf-8"))
    secs = d.get("sections") or d.get("scenes") or []
    parts = []
    for s in secs:
        if not isinstance(s, dict):
            continue
        parts.append(s.get("text") or s.get("narration_text") or "")
        parts += [b.get("text", "") for b in s.get("beats", []) if isinstance(b, dict)]  # long-form studio scripts
    t = " ".join(parts)
    t = re.sub(r"\[[0-9.]+\]", " ", t).replace("*", "")
    return re.sub(r"\s+", " ", t).strip()


def check(video: Path):
    t = narration(video)
    low = t.lower()
    hard = [(p, m.group(0)) for p in HARD for m in re.finditer(p, low)]
    warn = []
    for p, cap in WARN.items():
        n = len(re.findall(p, low))
        if n > cap:
            warn.append(f"{n}x /{p}/ (allowed {cap})")
    sents = [s.strip() for s in re.split(r"(?<=[.?!])\s+", t) if s.strip()]
    openers = Counter(" ".join(s.lower().split()[:2]) for s in sents if len(s.split()) >= 4)
    for o, n in openers.items():
        if n >= 4:
            warn.append(f'{n} sentences open with "{o}"')
    triads = len(re.findall(r"\b\w+, \w+(?: \w+)?,? and \w+", low))
    if triads > 4:
        warn.append(f"{triads} 'X, Y and Z' lists (formulaic rhythm above 4)")
    q = sum(1 for s in sents if s.endswith("?"))
    if sents and q / len(sents) > 0.2:
        warn.append(f"{q}/{len(sents)} sentences are questions (> 20%)")
    return hard, warn


def main(args):
    vids = [Path(a) for a in args if (Path(a) / "script.json").exists()]
    if not vids:
        sys.exit("usage: python core/ai_phrases.py videos/<name> [...]")
    bad = 0
    for v in vids:
        hard, warn = check(v)
        bad += bool(hard)
        if len(vids) > 1:
            print(f"{'FAIL' if hard else 'ok  '} {v.name}: {len(hard)} hard, {len(warn)} warn"
                  + (f"  [{'; '.join(h for _, h in hard)}]" if hard else ""))
            continue
        for p, h in hard:
            print(f"HARD  \"{h}\"  (rewrite in the video's own words)")
        for w in warn:
            print(f"warn  {w}")
        print("PASS" if not hard else "FAIL", f"({len(hard)} hard, {len(warn)} warnings)")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main(sys.argv[1:])
