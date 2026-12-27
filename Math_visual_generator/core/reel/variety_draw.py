"""Seeded variety draw for a reel (REEL_CARD Reel v4 §9).

The idea decides what fits; this script only breaks the habit of always picking the same
structure, text form and wow tools. It chooses at random, seeded by the reel name, among the
options the planner says fit, and skips whatever the last 3 claimed reels used.

  python core/reel/variety_draw.py <reel> --fits A,B,H [--forms marquee,plaque] [--wows strobe,bullet-time]
  python core/reel/variety_draw.py <reel> --reroll      # new draw (say why in the plan)
  python core/reel/variety_draw.py <reel> --claim       # plan approved: record the pending draw
  python core/reel/variety_draw.py --show               # print the register
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import sys
from datetime import date
from pathlib import Path

REGISTER = Path(__file__).with_name("variety_register.json")

STRUCTURES = {
    "A": "Bet -> build -> payoff",
    "B": "Race / photo-finish",
    "C": "Fake-out (obvious answer wins ~35%, then reversal)",
    "D": "On the brink (fill to the limit: fit or overflow?)",
    "E": "Reveal pull-back (mystery detail -> scale reveal is the answer)",
    "F": "Transformation (one object becomes the other)",
    "G": "Ladder (3 rising tests, the third breaks the pattern)",
    "H": "Slow-mo dissection (real speed, then slow-motion truth)",
    "I": "Impossible result first (absurd end state as the question)",
}
FORMS = [
    "floating type (no plate)", "marquee letter board", "engraved plaque", "stencilled sign",
    "camera overlay (REC/timecode)", "mission display", "chalk / handwritten", "scoreboard",
    "printed on the hero object", "neon sign", "paper label / tag", "projected light",
]
WOWS = [
    "scale jump", "bullet-time", "cutaway / x-ray", "transformation", "strobe / ghost trail",
    "split -> merge", "impossible camera", "true-scale surprise", "chain reaction",
    "perfect fit / click", "light change on the beat",
]
WILDCARDS = [
    "no header for the first 2 s (the picture asks alone)",
    "one unbroken shot, no cuts",
    "split screen as the main view",
    "top-down only",
    "the camera is the hero's eyes (POV)",
    "a silent beat (0.5-1 s) right before the payoff",
    "colour drains to mono, the answer returns the colour",
    "hand-made prop look (paper, clay, wood) instead of glossy CG",
    "macro lens throughout (tiny depth of field)",
    "the answer arrives on the off-beat, not the downbeat",
    "real-time with no slow motion at all",
    "the loop runs backwards into frame 0",
]


def load() -> list[dict]:
    if REGISTER.exists():
        return json.loads(REGISTER.read_text(encoding="utf-8"))
    return []


def save(reg: list[dict]) -> None:
    REGISTER.write_text(json.dumps(reg, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def recent(reg: list[dict], name: str, n: int = 3) -> list[dict]:
    claimed = [e for e in reg if e.get("claimed") and e["reel"] != name]
    return claimed[-n:]


def pick(rng: random.Random, options: list[str], avoid: set[str], k: int = 1) -> list[str]:
    fresh = [o for o in options if o not in avoid]
    pool = fresh if len(fresh) >= k else options
    if pool is options and avoid:
        print(f"  note: every fitting option was used by the last 3 reels; drawing from all {options}")
    return rng.sample(pool, k=min(k, len(pool)))


def split(arg: str | None, universe: list[str]) -> list[str]:
    if not arg:
        return list(universe)
    out = []
    for token in arg.split(","):
        token = token.strip().lower()
        hits = [u for u in universe if u.lower().startswith(token) or token in u.lower()]
        if not hits:
            sys.exit(f"unknown option '{token}'; choose from: {universe}")
        out.append(hits[0])
    return list(dict.fromkeys(out))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("reel", nargs="?")
    ap.add_argument("--fits", help="structure letters that fit the idea, e.g. A,B,H")
    ap.add_argument("--forms", help="text forms that fit (prefixes ok)")
    ap.add_argument("--wows", help="wow tools that fit (prefixes ok)")
    ap.add_argument("--reroll", action="store_true")
    ap.add_argument("--claim", action="store_true")
    ap.add_argument("--show", action="store_true")
    a = ap.parse_args()
    reg = load()

    if a.show or not a.reel:
        for e in reg:
            flag = "" if e.get("claimed") else "  (pending)"
            print(f"{e['reel']:<18} {e['structure']}  | {e['form']} | {e.get('wildcard') or '-'} | "
                  f"{', '.join(e.get('wows', []))}{flag}")
        return

    name = Path(a.reel).name
    entry = next((e for e in reg if e["reel"] == name), None)

    if a.claim:
        if not entry:
            sys.exit("no pending draw for this reel: run a draw first")
        entry["claimed"], entry["date"] = True, date.today().isoformat()
        reg.remove(entry)
        reg.append(entry)  # the register's order is claim order
        save(reg)
        print(f"claimed: {name}")
        return

    if entry and entry.get("claimed") and not a.reroll:
        print(f"{name} already claimed: {entry['structure']} | {entry['form']} | {entry['wildcard']}")
        return

    fits = [f.strip().upper() for f in (a.fits or "").split(",") if f.strip()]
    if not fits and entry:
        fits = entry.get("fits", [])
    if not fits or any(f not in STRUCTURES for f in fits):
        sys.exit(f"--fits needs structure letters from {list(STRUCTURES)}")
    forms = split(a.forms, FORMS) if a.forms else (entry or {}).get("form_fits") or list(FORMS)
    wows = split(a.wows, WOWS) if a.wows else (entry or {}).get("wow_fits") or list(WOWS)

    rolls = (entry or {}).get("rolls", 0) + (1 if (a.reroll and entry) else 0)
    seed = int(hashlib.sha256(f"{name}:{rolls}".encode()).hexdigest()[:12], 16)
    rng = random.Random(seed)
    last = recent(reg, name)
    s = pick(rng, fits, {e["structure"][0] for e in last})[0]
    form = pick(rng, forms, {e["form"] for e in last})[0]
    wild = pick(rng, WILDCARDS, {e.get("wildcard") for e in last})[0]
    used_wows = {w for e in last for w in e.get("wows", [])}
    wow2 = pick(rng, wows, used_wows, k=2)

    new = {"reel": name, "structure": f"{s} {STRUCTURES[s]}", "form": form, "wildcard": wild,
           "wows": wow2, "fits": fits, "form_fits": forms, "wow_fits": wows, "rolls": rolls,
           "claimed": False, "date": date.today().isoformat()}
    if entry:
        reg.remove(entry)
    reg.append(new)
    save(reg)
    print(f"variety draw for {name} (roll {rolls}; last 3: {[e['reel'] for e in last]})")
    print(f"  structure : {new['structure']}")
    print(f"  text form : {form}")
    print(f"  wildcard  : {wild}")
    print(f"  wow tools : {', '.join(wow2)}  (plan >= 2 wows; these are the suggested tools)")
    print("Use it unless it clearly makes the reel worse (then --reroll once, and say why). "
          "--claim after plan approval.")


if __name__ == "__main__":
    main()
