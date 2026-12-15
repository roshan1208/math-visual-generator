"""Cost ledger from Claude Code transcripts.

Usage:  python core/cost_report.py [--projects-glob GLOB] [--no-write]

Reads ~/.claude/projects/*shorts-factory*/**/*.jsonl, prices every assistant
message from its `usage` block, groups by session, and (re)writes
videos/COST_LEDGER.md. Idempotent: per-session results are merged by session id
into videos/.cost_sessions.json (so rows survive transcript cleanup) and the
ledger is rendered from that file, never appended.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

# $ per 1M tokens: (input, output, cache_write_5m, cache_write_1h, cache_read)
# Source: claude-api skill model table + shared/models.md + model-migration.md
# (cached 2026-11-03). Cache write = 1.25x / 2x input unless the skill states
# otherwise; cache read = 0.1x input unless stated.
# UNVERIFIED (derived, not stated in the skill): haiku-5-5 write/read, opus-5
# and sonnet-5 cache columns, 4.x rows other than haiku-4-5. Haiku 5.5 is quoted
# $0.50/$2.50 beyond 100K-token prompts; not modelled (would raise its cost).
PRICES = {
    "claude-fable-5-2": (8.00, 40.00, 10.00, 16.00, 0.20),
    "claude-fable-5-1": (10.00, 50.00, 12.50, 20.00, 0.25),
    "claude-fable-5": (10.00, 50.00, 12.50, 20.00, 1.00),
    "claude-opus-5-5": (4.00, 20.00, 5.00, 8.00, 0.20),
    "claude-opus-5": (5.00, 25.00, 6.25, 10.00, 0.50),
    "claude-opus-4-8": (5.00, 25.00, 6.25, 10.00, 0.50),
    "claude-opus-4-7": (5.00, 25.00, 6.25, 10.00, 0.50),
    "claude-opus-4-6": (5.00, 25.00, 6.25, 10.00, 0.50),
    "claude-sonnet-5-5": (2.00, 10.00, 2.50, 4.00, 0.10),
    "claude-sonnet-5": (2.00, 10.00, 2.50, 4.00, 0.20),
    "claude-sonnet-4-6": (3.00, 15.00, 3.75, 6.00, 0.30),
    "claude-haiku-5-5": (0.10, 0.50, 0.125, 0.20, 0.01),
    "claude-haiku-4-5": (1.00, 5.00, 1.25, 2.00, 0.10),
}
ALIASES = [  # prefix match for dated ids
    ("claude-haiku-4-5", "claude-haiku-4-5"),
    ("claude-sonnet-4-6", "claude-sonnet-4-6"),
    ("claude-opus-4-", None),  # handled by exact key if present
]
UNPRICED = set()

ROOT = Path(__file__).resolve().parents[1]
VIDEOS = ROOT / "videos"
STORE = VIDEOS / ".cost_sessions.json"
LEDGER = VIDEOS / "COST_LEDGER.md"
VIDEO_RE = re.compile(r"videos[\\/]([A-Za-z0-9_\-]+)[\\/]")
REWORK_RE = re.compile(
    r"\b(again|redo|re-?do|still|wrong|not (working|right|good)|fix|broken|"
    r"doesn'?t|isn'?t|revise|rework|worse|bad|ugly|didn'?t)\b", re.I)
BIG_CTX = 150_000
MIN_ROW = 0.50  # sessions cheaper than this are folded into one summary row


def price_for(model: str):
    if model in PRICES:
        return PRICES[model]
    for prefix, key in ALIASES:
        if key and model.startswith(prefix):
            return PRICES[key]
    UNPRICED.add(model)
    return None


def msg_cost(model: str, u: dict) -> tuple[float, dict]:
    p = price_for(model)
    inp = u.get("input_tokens") or 0
    out = u.get("output_tokens") or 0
    cr = u.get("cache_read_input_tokens") or 0
    cc = u.get("cache_creation") or {}
    w5 = cc.get("ephemeral_5m_input_tokens")
    w1 = cc.get("ephemeral_1h_input_tokens")
    if w5 is None and w1 is None:
        w5, w1 = u.get("cache_creation_input_tokens") or 0, 0
    w5, w1 = w5 or 0, w1 or 0
    toks = {"in": inp, "out": out, "cw": w5 + w1, "cr": cr}
    if not p:
        return 0.0, toks
    c = (inp * p[0] + out * p[1] + w5 * p[2] + w1 * p[3] + cr * p[4]) / 1e6
    return c, toks


def user_text(m: dict) -> str:
    c = m.get("content")
    if isinstance(c, str):
        return c
    if isinstance(c, list):
        return " ".join(b.get("text", "") for b in c
                        if isinstance(b, dict) and b.get("type") == "text")
    return ""


def clean_title(t: str) -> str:
    t = re.sub(r"<system-reminder>.*?</system-reminder>", " ", t, flags=re.S)
    t = re.sub(r"<[^>]+>", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t[:70]


def analyse_session(sid: str, files: list[Path]) -> dict | None:
    msgs = {}          # message id -> (ts, model, usage, sidechain)
    videos = defaultdict(int)
    first_user = ""
    first_ts = None
    rework_flag = False
    turn_info = []     # ordered assistant msgs: (id, rework_flag)
    read_ids = {}      # tool_use id -> (path, assistant turn index)
    big_reads = []     # (path, tokens, turn index)
    for f in files:
        try:
            lines = f.read_text(encoding="utf8", errors="ignore").splitlines()
        except OSError:
            continue
        for ln in lines:
            try:
                d = json.loads(ln)
            except ValueError:
                continue
            ts = d.get("timestamp")
            if ts and (first_ts is None or ts < first_ts):
                first_ts = ts
            m = d.get("message")
            if not isinstance(m, dict):
                continue
            role = m.get("role")
            if role == "user" and not d.get("isSidechain"):
                txt = user_text(m)
                if txt and not first_user:
                    t = clean_title(txt)
                    if t:
                        first_user = t
                if txt:
                    rework_flag = bool(REWORK_RE.search(clean_title(txt) + " " + txt[:300]))
                if isinstance(m.get("content"), list):
                    for b in m["content"]:
                        if isinstance(b, dict) and b.get("type") == "tool_result":
                            rid = b.get("tool_use_id")
                            if rid in read_ids:
                                cont = b.get("content")
                                n = len(json.dumps(cont)) if cont else 0
                                path, idx = read_ids[rid]
                                big_reads.append((path, n // 4, idx))
            if role == "assistant" and m.get("usage"):
                mid = m.get("id") or d.get("uuid")
                prev = msgs.get(mid)
                u = m["usage"]
                if prev is None or (u.get("output_tokens") or 0) >= (prev[2].get("output_tokens") or 0):
                    if prev is None:
                        turn_info.append((mid, rework_flag))
                    msgs[mid] = (ts, m.get("model") or "?", u, bool(d.get("isSidechain")))
                if isinstance(m.get("content"), list):
                    for b in m["content"]:
                        if not (isinstance(b, dict) and b.get("type") == "tool_use"):
                            continue
                        inp = b.get("input") or {}
                        for v in inp.values():
                            if isinstance(v, str):
                                for vm in VIDEO_RE.findall(v):
                                    videos[vm] += 1
                        if b.get("name") == "Read":
                            fp = str(inp.get("file_path", ""))
                            if fp.endswith(".md"):
                                read_ids[b["id"]] = (fp, len(turn_info))
    if not msgs:
        return None
    total = 0.0
    models = defaultdict(float)
    toks = defaultdict(int)
    drivers = defaultdict(float)
    order = {mid: i for i, (mid, _) in enumerate(turn_info)}
    rework_of = dict(turn_info)
    sub_cost = 0.0
    for mid, (ts, model, u, side) in msgs.items():
        c, t = msg_cost(model, u)
        total += c
        models[model] += c
        for k, v in t.items():
            toks[k] += v
        ctx = t["in"] + t["cw"] + t["cr"]
        p = price_for(model)
        if ctx > BIG_CTX:
            drivers["context over 150k tokens"] += c
        if rework_of.get(mid):
            drivers["rework rounds (turns after a fix/redo/wrong-style user message)"] += c
        if p:
            drivers["cache writes (new context added)"] += (u.get("cache_creation_input_tokens") or t["cw"]) * p[2] / 1e6
            drivers["output + thinking tokens"] += t["out"] * p[1] / 1e6
            drivers["cache reads (context re-billed each turn)"] += t["cr"] * p[4] / 1e6
        if side:
            sub_cost += c
    drivers["subagent work"] += sub_cost
    n_turns = len(turn_info)
    for path, tk, idx in big_reads:
        if tk < 3000:
            continue
        # one write + re-read on every later turn, at dominant-model rates
        dm = max(models, key=models.get)
        p = price_for(dm)
        if p:
            drivers["big documents re-read (.md Reads >3k tokens)"] += tk * (p[2] + p[4] * max(n_turns - idx, 0)) / 1e6
    ts0 = first_ts or ""
    try:
        date = datetime.fromisoformat(ts0.replace("Z", "+00:00")).astimezone().strftime("%Y-%m-%d")
    except ValueError:
        date = ts0[:10]
    return {
        "date": date, "session": sid, "title": first_user,
        "videos": dict(videos), "models": {k: round(v, 4) for k, v in models.items()},
        "tokens": dict(toks), "cost": round(total, 4), "turns": n_turns,
        "drivers": {k: round(v, 4) for k, v in drivers.items()},
    }


def collect(glob_pat: str) -> dict[str, list[Path]]:
    sess: dict[str, list[Path]] = defaultdict(list)
    base = Path.home() / ".claude" / "projects"
    for proj in base.glob(glob_pat):
        for f in proj.rglob("*.jsonl"):
            rel = f.relative_to(proj).parts
            sid = rel[0] if len(rel) > 1 else f.stem
            sid = sid.removesuffix(".jsonl")
            sess[sid].append(f)
    return sess


def fmt_t(n: int) -> str:
    return f"{n/1e6:.1f}M" if n >= 1e6 else f"{n/1e3:.0f}k"


def short_model(m: str) -> str:
    return m.replace("claude-", "").replace("-20251001", "")


def render(rows: list[dict]) -> str:
    rows = sorted(rows, key=lambda r: (r["date"], r["session"]))
    L = ["# Cost ledger", "",
         "_Generated by `python core/cost_report.py` — do not edit by hand. "
         "Prices: see table at top of the script (API list prices; a Claude "
         "subscription is not billed this way, so read $ as relative weight)._", "",
         "## Per session", "",
         "| date | session | video(s) | model(s) | tokens (in/out/cache-w/cache-r) | $ |",
         "|---|---|---|---|---|---|"]
    small = [r for r in rows if r["cost"] < MIN_ROW]
    big = [r for r in rows if r["cost"] >= MIN_ROW]
    for r in big:
        vids = ", ".join(sorted(r["videos"], key=lambda v: -r["videos"][v])[:3]) or "-"
        mods = ", ".join(short_model(m) for m in sorted(r["models"], key=lambda k: -r["models"][k]))
        t = r["tokens"]
        title = r["title"].replace("|", "/")[:48]
        L.append(f"| {r['date']} | {title} ({r['session'][:6]}) | {vids} | {mods} | "
                 f"{fmt_t(t.get('in',0))}/{fmt_t(t.get('out',0))}/{fmt_t(t.get('cw',0))}/{fmt_t(t.get('cr',0))} | {r['cost']:.2f} |")
    if small:
        L.append(f"| | {len(small)} sessions under ${MIN_ROW:.2f} each (mostly headless `claude -p` calls) | | | | {sum(r['cost'] for r in small):.2f} |")
    L.append(f"| | **TOTAL** | | | | **{sum(r['cost'] for r in rows):.2f}** |")
    # per video: split session cost across videos by tool-call share
    pv = defaultdict(float)
    for r in rows:
        tot = sum(r["videos"].values())
        if tot:
            for v, n in r["videos"].items():
                pv[v] += r["cost"] * n / tot
        else:
            pv["(no video touched)"] += r["cost"]
    L += ["", "## Per video (session cost split by share of tool calls touching the video)", "",
          "| video | $ |", "|---|---|"]
    for v, c in sorted(pv.items(), key=lambda x: -x[1]):
        L.append(f"| {v} | {c:.2f} |")
    pm = defaultdict(float)
    for r in rows:
        pm[r["date"][:7]] += r["cost"]
    L += ["", "## Per month", "", "| month | $ |", "|---|---|"]
    for m, c in sorted(pm.items()):
        L.append(f"| {m} | {c:.2f} |")
    dr = defaultdict(float)
    for r in rows:
        for k, v in r["drivers"].items():
            dr[k] += v
    tot = sum(r["cost"] for r in rows) or 1
    L += ["", "## Top 5 cost drivers", "",
          "_Lenses overlap (e.g. a >150k turn also has cache reads), so shares do not sum to 100%._", "",
          "| driver | $ | % of total |", "|---|---|---|"]
    for k, v in sorted(dr.items(), key=lambda x: -x[1])[:5]:
        L.append(f"| {k} | {v:.2f} | {100*v/tot:.0f}% |")
    L += ["", "All lenses: " + "; ".join(f"{k} {v:.0f}" for k, v in sorted(dr.items(), key=lambda x: -x[1])), ""]
    return "\n".join(L)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--projects-glob", default="*shorts-factory*")
    ap.add_argument("--no-write", action="store_true")
    a = ap.parse_args()
    store = json.loads(STORE.read_text("utf8")) if STORE.exists() else {}
    for sid, files in collect(a.projects_glob).items():
        r = analyse_session(sid, files)
        if r:
            store[sid] = r
    rows = list(store.values())
    if not a.no_write:
        VIDEOS.mkdir(exist_ok=True)
        STORE.write_text(json.dumps(store, indent=0), "utf8")
        LEDGER.write_text(render(rows), "utf8")
    total = sum(r["cost"] for r in rows)
    print(f"sessions: {len(rows)}  total: ${total:,.2f}  unpriced models: {sorted(UNPRICED) or 'none'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
