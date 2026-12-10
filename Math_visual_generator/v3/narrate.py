"""v3 narration + timeline: the voice leads, the music is fitted to it.

Sections are laid back to back (no fixed 15 s boxes). Two musical anchors
are kept: the hook's "minus one" lands where Golden's bass enters, and the
drop section lands on the song's drop exactly 32 (or 28) bars later — the
small slack is spread over the gaps between sections. After the drop the
song's own phrases carry suspense → reveal → finale.

Writes build/narration.wav, build/narration.json (word times, section
starts, music edits) and build/captions.ass.
"""
from __future__ import annotations

import asyncio
import hashlib
import json
import math
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).parent
BUILD = HERE / "build"
SR = 48000
TICKS = 1e7  # Edge offsets are in 100 ns units
BAR = 4 * 60 / 128
PRE = ["hook", "rotate", "grow", "walk", "curve"]


def ffmpeg() -> str:
    import imageio_ffmpeg

    return imageio_ffmpeg.get_ffmpeg_exe()


async def synth(text: str, voice: str, rate: str, mp3: Path) -> list[dict]:
    import edge_tts

    words, audio = [], bytearray()
    comm = edge_tts.Communicate(text, voice=voice, rate=rate, boundary="WordBoundary")
    async for chunk in comm.stream():
        if chunk["type"] == "audio":
            audio += chunk["data"]
        elif chunk["type"] == "WordBoundary":
            s = chunk["offset"] / TICKS
            words.append({"text": chunk["text"], "start": s, "end": s + chunk["duration"] / TICKS})
    mp3.write_bytes(bytes(audio))
    return words


def clip_for(sec: dict, cfg: dict) -> tuple[np.ndarray, list[dict]]:
    """TTS with a cache keyed on (voice, rate, text): re-runs only re-synthesize what changed."""
    key = hashlib.sha1(f"{cfg['voice']}|{cfg['rate']}|{sec['text']}".encode()).hexdigest()[:12]
    mp3, meta = BUILD / f"vo_{sec['id']}_{key}.mp3", BUILD / f"vo_{sec['id']}_{key}.json"
    if not meta.exists():
        words = asyncio.run(synth(sec["text"], cfg["voice"], cfg["rate"], mp3))
        meta.write_text(json.dumps(words), encoding="utf-8")
    raw = subprocess.run([ffmpeg(), "-v", "error", "-i", str(mp3), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy(), split_merged(json.loads(meta.read_text(encoding="utf-8")))


def split_merged(words: list[dict]) -> list[dict]:
    """Edge sometimes reports two words as one boundary ("i. Multiplying"):
    give each its own entry, the later ones timed from their letter count."""
    out = []
    for w in words:
        toks = w["text"].split()
        if len(toks) == 1:
            out.append(w)
            continue
        t_end = w["end"]
        tail = []
        for tok in reversed(toks[1:]):
            d = 0.07 * len(norm_word(tok)) + 0.05
            tail.append({"text": tok, "start": t_end - d, "end": t_end})
            t_end -= d
        out.append({"text": toks[0], "start": w["start"], "end": min(w["start"] + 0.3, t_end)})
        out.extend(reversed(tail))
    return out


def norm_word(s: str) -> str:
    return re.sub(r"[^\w']", "", s).lower()


def word_at(words: list[dict], word: str, k: int = 1) -> dict:
    hits = [w for w in words if norm_word(w["text"]) == word.lower()]
    return hits[k - 1]


def solve(cfg: dict, clips: dict) -> dict:
    secs = {s["id"]: s for s in cfg["sections"]}
    song = cfg["song"]
    at: dict[str, float] = {}

    def length(i):
        return clips[i][1][-1]["end"]

    # Pre-drop: back to back with minimum gaps, then stretch the gaps evenly so
    # the drop lands exactly on the song's drop.
    at["hook"] = secs["hook"]["voice_at"]
    anchor = at["hook"] + word_at(clips["hook"][1], secs["hook"]["anchor"])["start"]
    gaps = {i: secs[i]["gap"] for i in PRE[1:] + ["drop"]}

    def lay(extra):
        t = at["hook"] + length("hook")
        for i in PRE[1:]:
            at[i] = t + gaps[i] + extra
            t = at[i] + length(i)
        return t + gaps["drop"] + extra  # drop downbeat

    natural = lay(0.0) - anchor
    span = next((s for s in (32 * BAR - 4 * BAR, 32 * BAR) if natural <= s + 1e-6), None)
    if span is None:
        sys.exit(f"pre-drop narration too long: {natural:.2f}s from anchor > 60s — trim text or raise rate")
    extra = (span - natural) / len(gaps)
    drop = lay(extra)
    print(f"anchor {anchor:.2f}  natural {natural:.2f}s → span {span:.2f}s  (+{extra:.2f}s per gap)  drop @ {drop:.2f}")

    starts = {i: at[i] - secs[i]["lead"] for i in PRE}
    starts["drop"] = drop
    at["drop"] = drop + secs["drop"]["lead"]

    # Suspense over the breakdown, trimmed to whole bars; the reveal's "Minus" on the next downbeat.
    s0 = drop + 8 * BAR
    starts["suspense"] = s0
    at["suspense"] = s0 + secs["suspense"]["lead"]
    sw = clips["suspense"][1]
    need = max(at["suspense"] + sw[-1]["end"] + 0.7, at["suspense"] + word_at(sw, "halfway")["start"] + 2.9)
    nbars = math.ceil((need - s0) / BAR - 1e-6)
    reveal = s0 + nbars * BAR
    starts["reveal"] = reveal
    at["reveal"] = reveal - word_at(clips["reveal"][1], secs["reveal"]["align"].lower())["start"]
    finale = reveal + 8 * BAR
    starts["finale"] = finale
    at["finale"] = finale + secs["finale"]["lead"]
    end = finale + 8 * BAR

    if span == 32 * BAR:
        edits = [{"src": song["first_bass"] - anchor, "dst": 0.0, "dur": s0}]
    else:  # drop 4 bars of the (uniform) verse
        cut_dst = anchor + song["cut4_from"] - song["first_bass"]
        edits = [{"src": song["first_bass"] - anchor, "dst": 0.0, "dur": cut_dst},
                 {"src": song["cut4_to"], "dst": cut_dst, "dur": s0 - cut_dst}]
    edits += [
        {"src": song["breakdown"], "dst": s0, "dur": nbars * BAR},
        {"src": song["drop2"], "dst": reveal, "dur": 8 * BAR},
        {"src": song["verse2"], "dst": finale, "dur": 8 * BAR},
    ]
    return {"at": at, "starts": starts, "end": end, "edits": edits, "fade": [end - 2 * BAR, end],
            "anchor": anchor, "suspense_bars": nbars}


# ---------- captions ----------
def ass_time(t: float) -> str:
    cs = max(0, int(round(t * 100)))
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def display(word: str) -> str:
    w = norm_word(word)
    if w == "pi":
        return "π"
    if w in ("e", "i", "n", "x"):
        return r"{\i1}" + w + r"{\i0}"
    return re.sub(r"[^\w'’-]", "", word)


def caption_groups(sections: list[dict]) -> list[list[dict]]:
    """2–4 words per card; break at the script's punctuation and at pauses."""
    groups = []
    for sec in sections:
        tokens = sec["text"].split()
        ti = 0
        cur: list[dict] = []
        for w in sec["words"]:
            brk = False
            while ti < len(tokens):  # find this word's token to see the punctuation after it
                tok = tokens[ti]
                ti += 1
                if norm_word(tok).startswith(norm_word(w["text"])) or norm_word(w["text"]).startswith(norm_word(tok)):
                    brk = bool(re.search(r"[.,:;?!…]$", tok))
                    break
            if cur and (w["start"] - cur[-1]["end"] > 0.35 or len(cur) >= 4):
                groups.append(cur)
                cur = []
            cur.append(w)
            if brk and len(cur) >= 1:
                groups.append(cur)
                cur = []
        if cur:
            groups.append(cur)
    # Merge lone words into the next card when they're spoken back to back.
    merged: list[list[dict]] = []
    for g in groups:
        if merged and len(merged[-1]) == 1 and g[0]["start"] - merged[-1][-1]["end"] < 0.15 and len(g) < 4:
            merged[-1] = merged[-1] + g
        else:
            merged.append(g)
    return merged


def write_captions(sections: list[dict], path: Path):
    ink, amber = r"&HE1E8EC&", r"&H3BB1FF&"
    head = (
        "[Script Info]\nScriptType: v4.00+\nPlayResX: 1920\nPlayResY: 1080\nWrapStyle: 2\n\n"
        "[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, "
        "MarginL, MarginR, MarginV, Encoding\n"
        "Style: Cap,Segoe UI Semibold,52,&H00E1E8EC,&H00E1E8EC,&H00140E0B,&H96000000,0,0,0,0,100,100,0.5,0,1,3.2,1.6,2,80,80,20,1\n\n"
        "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )
    lines = []
    groups = caption_groups(sections)
    for gi, g in enumerate(groups):
        g_end = g[-1]["end"] + 0.3
        if gi + 1 < len(groups):
            g_end = min(g_end, groups[gi + 1][0]["start"] - 0.07)
        for wi, w in enumerate(g):
            t0 = g[0]["start"] - 0.06 if wi == 0 else w["start"]
            t1 = min(g[wi + 1]["start"] if wi + 1 < len(g) else g_end, g_end)
            if t1 - t0 < 0.01:  # Edge can butt words 30 ms apart: never let two cards share the screen
                continue
            parts = [("{\\c" + (amber if j == wi else ink) + "}") + display(x["text"]) for j, x in enumerate(g)]
            lines.append(f"Dialogue: 0,{ass_time(t0)},{ass_time(t1)},Cap,,0,0,0,,{' '.join(parts)}")
    path.write_text(head + "\n".join(lines) + "\n", encoding="utf-8")
    return len(groups)


def main():
    import truststore  # corporate TLS interception: trust the OS store

    truststore.inject_into_ssl()
    sys.stdout.reconfigure(encoding="utf-8")
    BUILD.mkdir(exist_ok=True)
    cfg = json.loads((HERE / "script.json").read_text(encoding="utf-8"))
    clips = {s["id"]: clip_for(s, cfg) for s in cfg["sections"]}
    tl = solve(cfg, clips)

    track = np.zeros(int((tl["end"] + 1) * SR), np.float32)
    out = []
    ids = [s["id"] for s in cfg["sections"]]
    for n, i in enumerate(ids):
        clip, words = clips[i]
        a = tl["at"][i]
        s = int(a * SR)
        track[s : s + len(clip)] += clip[: len(track) - s]
        voice_end = a + words[-1]["end"]
        nxt = tl["at"][ids[n + 1]] + clips[ids[n + 1]][1][0]["start"] if n + 1 < len(ids) else tl["end"] - 2.0
        flag = "ok" if voice_end <= nxt - 0.25 else "OVERLAP"
        print(f"{i:9s} start {tl['starts'][i]:7.2f}  voice {a + words[0]['start']:7.2f} → {voice_end:7.2f}  {flag}")
        if flag != "ok":
            sys.exit(f"{i} runs into the next section")
        out.append({"id": i, "start": round(tl["starts"][i], 4), "voice_at": round(a, 4), "text": cfg["sections"][n]["text"],
                    "words": [{"text": w["text"], "start": round(a + w["start"], 3), "end": round(a + w["end"], 3)} for w in words]})

    # The reveal lap needs the tangent arrow ("sideways") up before its 4 bars begin.
    side = next(w["start"] for w in out[ids.index("reveal")]["words"] if norm_word(w["text"]) == "sideways")
    if side + 0.6 > tl["starts"]["finale"] - 4 * BAR:
        sys.exit(f"reveal too long: 'sideways' at {side:.2f} > lap start {tl['starts']['finale'] - 4 * BAR:.2f}")

    sf.write(BUILD / "narration.wav", track[: int(tl["end"] * SR)], SR)
    (BUILD / "narration.json").write_text(json.dumps({
        "end": round(tl["end"], 4), "anchor": tl["anchor"], "suspense_bars": tl["suspense_bars"],
        "music": cfg["music"], "music_edits": tl["edits"], "music_fade": tl["fade"], "phrases": out,
    }, indent=1, ensure_ascii=False), encoding="utf-8")
    n_cards = write_captions(out, BUILD / "captions.ass")
    print(f"end {tl['end']:.2f}s  suspense {tl['suspense_bars']} bars  {n_cards} caption cards  narration ok")


if __name__ == "__main__":
    main()
