"""Narration + timeline for one video: the voice leads, the music is fitted.

Story template (roles in script.json):
  pre-drop sections (hook first) → drop → suspense → reveal → finale
- The hook's anchor word lands where the song's bass first enters
  (song.cold_open: the music starts on that word, the voice is alone before it).
- Pre-drop sections run back to back; the slack is spread over their gaps so
  the drop section starts exactly on the song's drop. song.pre_options lists
  source-time segment chains from first_bass to the drop (e.g. with a phrase
  repeated); the shortest one that fits the narration is used.
- Suspense rides the breakdown for as many whole bars as it needs; the
  reveal's align word lands on the next downbeat, on song.reveal.
- The finale either ends on the song's own ending (song.finale.end_at) or
  plays song.finale.src for its bars with a fade.

Voice markup in a section's text (stripped from captions):
  [0.6]   a pause of 0.6 s here (a beat before a reveal)
  *word*  emphasis: spoken a little slower and lower (use on one key word, best at a phrase end)
script.json "voice": an Edge voice ("en-US-AndrewMultilingualNeural") or "kokoro:<voice>" ("kokoro:af_nicole",
local and free; words are timed by faster-whisper).

Usage: python core/narrate.py <video_dir> [--freeze]   (--freeze: save this narration as build/layout_ref.json)
Writes <video>/build/narration.wav, narration.json and captions.ass.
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

SR = 48000
TICKS = 1e7  # Edge offsets are in 100 ns units


def ffmpeg() -> str:
    import imageio_ffmpeg

    return imageio_ffmpeg.get_ffmpeg_exe()


PAUSE = re.compile(r"\[(\d+(?:\.\d+)?)\]")
KOKORO_DIRS = [Path(__file__).parents[2] / "Longform_generator" / "models" / "kokoro",
               Path(__file__).parents[2] / "models" / "kokoro"]


def clean_text(text: str) -> str:
    """The words as captions and cues see them: no pause marks, no emphasis stars."""
    return re.sub(r"\s+", " ", PAUSE.sub(" ", text).replace("*", "")).strip()


def voice_chunks(text: str) -> list[tuple[str, bool, float]]:
    """(text, emphasised, pause after) pieces of a section."""
    out = []
    parts = PAUSE.split(text)  # text, secs, text, secs, ...
    for i in range(0, len(parts), 2):
        seg, pause = parts[i], float(parts[i + 1]) if i + 1 < len(parts) else 0.0
        bits = [b for b in re.split(r"(\*[^*]+\*)", seg) if b.strip()]
        for j, b in enumerate(bits):
            emph = b.startswith("*") and b.endswith("*")
            out.append((b.strip("* ").strip(), emph, pause if j == len(bits) - 1 else 0.0))
        if not bits and out:
            out[-1] = (out[-1][0], out[-1][1], out[-1][2] + pause)
    return out


def edge_rate(rate: str, delta: int) -> str:
    return f"{int(rate.rstrip('%')) + delta:+d}%"


async def synth(text: str, voice: str, rate: str, mp3: Path, pitch: str = "+0Hz", volume: str = "+0%") -> list[dict]:
    import edge_tts

    words, audio = [], bytearray()
    comm = edge_tts.Communicate(text, voice=voice, rate=rate, pitch=pitch, volume=volume, boundary="WordBoundary")
    async for chunk in comm.stream():
        if chunk["type"] == "audio":
            audio += chunk["data"]
        elif chunk["type"] == "WordBoundary":
            s = chunk["offset"] / TICKS
            words.append({"text": chunk["text"], "start": s, "end": s + chunk["duration"] / TICKS})
    mp3.write_bytes(bytes(audio))
    return words


def norm_word(s: str) -> str:
    return re.sub(r"[^\w']", "", s).lower()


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


_KOKORO, _WHISPER = [], []


def kokoro_clip(text: str, voice: str, speed: float) -> tuple[np.ndarray, list[dict]]:
    """Local Kokoro TTS; word times from align()."""
    if not _KOKORO:
        from kokoro_onnx import Kokoro

        d = next(d for d in KOKORO_DIRS if (d / "voices-v1.0.bin").exists())
        model = d / "kokoro-v1.0.onnx" if (d / "kokoro-v1.0.onnx").exists() else d / "kokoro-v1.0.int8.onnx"
        _KOKORO.append(Kokoro(str(model), str(d / "voices-v1.0.bin")))
    samples, sr = _KOKORO[0].create(text, voice=voice, speed=speed, lang="en-us")
    audio = np.interp(np.arange(0, len(samples), sr / SR), np.arange(len(samples)), samples).astype(np.float32)
    words = align(audio, text)
    if collapsed(words):  # the prompt can make whisper repeat the line past the speech; align without it
        words = align(audio, text, prompt=False)
    return audio, words


def collapsed(words: list[dict]) -> bool:
    """Word times squeezed together (sunlight_age detector: 11 words in 0.2 s of a 3 s clip)."""
    return len(words) > 3 and sum(w["end"] - w["start"] < 0.02 for w in words) > len(words) // 3


def align(audio: np.ndarray, text: str, prompt: bool = True) -> list[dict]:
    """Word times from faster-whisper, mapped back onto the script's own words."""
    import difflib
    import os
    import tempfile

    if not _WHISPER:
        os.environ.setdefault("HF_HUB_OFFLINE", "1")  # the model is cached; never reach for the network
        from faster_whisper import WhisperModel

        for name in ("base", "small.en"):  # whichever is fully cached (the alignment only needs word times)
            try:
                _WHISPER.append(WhisperModel(name, device="cpu", compute_type="int8"))
                break
            except RuntimeError:
                continue
        if not _WHISPER:
            sys.exit("faster-whisper: no fully cached model (tried base, small.en); kokoro needs one for word times")
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as fh:
        tmp = Path(fh.name)
    sf.write(tmp, audio, SR)
    segs, _ = _WHISPER[0].transcribe(str(tmp), word_timestamps=True, language="en", initial_prompt=text if prompt else None)
    heard = [w for seg in segs for w in seg.words]
    tmp.unlink(missing_ok=True)
    script = [t for t in (re.sub(r"[^\w'’-]", "", tok) for tok in text.split()) if t]
    times: list = [None] * len(script)
    sm = difflib.SequenceMatcher(a=[norm_word(t) for t in script], b=[norm_word(w.word) for w in heard], autojunk=False)
    for a0, b0, n in sm.get_matching_blocks():
        for k in range(n):
            times[a0 + k] = (heard[b0 + k].start, heard[b0 + k].end)
    total = len(audio) / SR
    known = [i for i, t in enumerate(times) if t]
    for i, t in enumerate(times):  # unmatched words: spread evenly between their matched neighbours
        if t is None:
            lo = max([j for j in known if j < i], default=None)
            hi = min([j for j in known if j > i], default=None)
            t0 = times[lo][1] if lo is not None else 0.0
            t1 = times[hi][0] if hi is not None else total
            first = lo + 1 if lo is not None else 0
            last = hi - 1 if hi is not None else len(script) - 1
            n_gap, pos = last - first + 1, i - first
            times[i] = (t0 + (t1 - t0) * pos / n_gap, t0 + (t1 - t0) * (pos + 1) / n_gap)
    return [{"text": w, "start": round(a, 3), "end": round(b, 3)} for w, (a, b) in zip(script, times)]


def chunk_clip(text: str, emph: bool, cfg: dict, build: Path, tag: str) -> tuple[np.ndarray, list[dict]]:
    """One piece of a section, TTS-cached on everything that shapes its sound."""
    voice, rate = cfg["voice"], cfg.get("rate", "+0%")
    sig = f"{voice}|{rate}|{text}" if not emph else f"{voice}|{rate}|emph|{text}"  # plain keeps the old cache key
    key = hashlib.sha1(sig.encode()).hexdigest()[:12]
    meta, wav = build / f"vo_{tag}_{key}.json", build / f"vo_{tag}_{key}.wav"
    if voice.startswith("kokoro:"):
        if not meta.exists():
            speed = 1.0 + int(rate.rstrip("%")) / 100
            audio, words = kokoro_clip(text, voice.split(":", 1)[1], speed * (0.88 if emph else 1.0))
            sf.write(wav, audio, SR)
            meta.write_text(json.dumps(words), encoding="utf-8")
        audio, words = sf.read(wav, dtype="float32")[0], json.loads(meta.read_text(encoding="utf-8"))
        if collapsed(words):  # a cache from before the collapse check: re-time it, keep the audio
            words = align(audio, text, prompt=False)
            meta.write_text(json.dumps(words), encoding="utf-8")
        return audio, words
    mp3 = build / f"vo_{tag}_{key}.mp3"
    if not meta.exists():
        extra = {"pitch": "-3Hz", "volume": "+8%"} if emph else {}
        words = asyncio.run(synth(text, voice, edge_rate(rate, -12) if emph else rate, mp3, **extra))
        meta.write_text(json.dumps(words), encoding="utf-8")
    raw = subprocess.run([ffmpeg(), "-v", "error", "-i", str(mp3), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy(), split_merged(json.loads(meta.read_text(encoding="utf-8")))


def trim(audio: np.ndarray, thresh: float = 0.003) -> tuple[np.ndarray, int]:
    """Cut a chunk's leading/trailing silence (keeping 40 ms), so joins and pauses are exactly what's asked."""
    loud = np.nonzero(np.abs(audio) > thresh)[0]
    if not len(loud):
        return audio, 0
    pad = int(0.04 * SR)
    a, b = max(0, loud[0] - pad), min(len(audio), loud[-1] + pad)
    return audio[a:b], a


def clip_for(sec: dict, cfg: dict, build: Path) -> tuple[np.ndarray, list[dict]]:
    """A section's voice: its chunks joined, with the script's pauses between them."""
    if "rate" in sec:  # a section may override the video's pace (e.g. a hook that runs fast)
        cfg = dict(cfg, rate=sec["rate"])
    text = sec["text"]
    if cfg["voice"].startswith("kokoro:"):
        # Kokoro can't emphasise a word: split out, it is spoken as a one-word sentence after a gap ("...get a | Room.")
        text = text.replace("*", "")
    lead = PAUSE.match(text.strip())  # "[0.8] Text...": silence before the first word
    lead_s = float(lead.group(1)) if lead else 0.0
    chunks = voice_chunks(text)
    if len(chunks) == 1 and not chunks[0][1] and not lead_s:
        return chunk_clip(chunks[0][0], False, cfg, build, sec["id"])
    pieces, words, t = [np.zeros(int(lead_s * SR), np.float32)], [], lead_s
    for k, (text, emph, pause) in enumerate(chunks):
        audio, ws = chunk_clip(text, emph, cfg, build, f"{sec['id']}{k}")
        audio, cut = trim(audio)
        off = t - cut / SR
        words += [{"text": w["text"], "start": w["start"] + off, "end": w["end"] + off} for w in ws]
        gap = np.zeros(int((pause + 0.06) * SR), np.float32)  # 60 ms keeps adjacent chunks from colliding
        pieces += [audio, gap]
        t += (len(audio) + len(gap)) / SR
    return np.concatenate(pieces), words


def word_at(words: list[dict], word: str, k: int = 1) -> dict:
    hits = [w for w in words if norm_word(w["text"]) == norm_word(word)]
    if len(hits) < k:
        sys.exit(f"word '{word}' not found in narration: {[w['text'] for w in words]}")
    return hits[k - 1]


def solve(cfg: dict, clips: dict) -> dict:
    bar = 4 * 60 / cfg["bpm"]
    secs = cfg["sections"]
    by_role = {s["role"]: s for s in secs if "role" in s}
    ids = [s["id"] for s in secs]
    pre = [s for s in secs[: ids.index(by_role["drop"]["id"])]]
    song = cfg["song"]
    at: dict[str, float] = {}
    starts: dict[str, float] = {}

    def length(i):
        return clips[i][1][-1]["end"]

    hook = pre[0]
    at[hook["id"]] = hook["voice_at"]
    anchor = at[hook["id"]] + word_at(clips[hook["id"]][1], hook["anchor"])["start"]
    gap_ids = [s["id"] for s in pre[1:]] + [by_role["drop"]["id"]]
    gaps = {s["id"]: s["gap"] for s in pre[1:] + [by_role["drop"]]}

    def lay(extra):
        t = at[hook["id"]] + length(hook["id"])
        for s in pre[1:]:
            at[s["id"]] = t + gaps[s["id"]] + extra
            t = at[s["id"]] + length(s["id"])
        return t + gaps[by_role["drop"]["id"]] + extra

    natural = lay(0.0) - anchor
    options = sorted(((sum(b - a for a, b in chain), chain) for chain in song["pre_options"]), key=lambda o: o[0])
    pick = next(((span, chain) for span, chain in options if natural <= span + 1e-6), None)
    if pick is None:
        sys.exit(f"pre-drop narration too long: {natural:.2f}s from anchor > {options[-1][0]:.2f}s — trim text or raise rate")
    span, chain = pick
    extra = (span - natural) / len(gap_ids)
    drop = lay(extra)
    print(f"anchor {anchor:.2f}  natural {natural:.2f}s → span {span:.2f}s  (+{extra:.2f}s per gap)  drop @ {drop:.2f}")
    for s in pre:
        starts[s["id"]] = at[s["id"]] - s.get("lead", 0.0)

    d = by_role["drop"]
    starts[d["id"]] = drop
    at[d["id"]] = drop + d["lead"]
    s0 = drop + song["drop_bars"] * bar

    sus = by_role["suspense"]
    starts[sus["id"]] = s0
    at[sus["id"]] = s0 + sus["lead"]
    sw = clips[sus["id"]][1]
    need = at[sus["id"]] + sw[-1]["end"] + sus.get("tail", 0.7)
    if "hold" in sus:  # e.g. an animation that must run for N s after a word
        need = max(need, at[sus["id"]] + word_at(sw, sus["hold"]["word"])["start"] + sus["hold"]["secs"])
    nbars = math.ceil((need - s0) / bar - 1e-6)
    reveal = s0 + nbars * bar

    rv = by_role["reveal"]
    starts[rv["id"]] = reveal
    at[rv["id"]] = reveal - word_at(clips[rv["id"]][1], rv["align"])["start"]
    finale = reveal + song["reveal_bars"] * bar

    fn = by_role["finale"]
    starts[fn["id"]] = finale
    at[fn["id"]] = finale + fn["lead"]
    fin = song["finale"]
    if "end_at" in fin:
        fbars = math.ceil((at[fn["id"]] + length(fn["id"]) + fn.get("tail", 4.0) - finale) / bar - 1e-6)
        fsrc = fin["end_at"] - fbars * bar
        fade = [finale + (fbars - 0.5) * bar, finale + fbars * bar]
    else:
        fbars, fsrc = fin["bars"], fin["src"]
        fade = [finale + (fbars - 2) * bar, finale + fbars * bar]
    end = finale + fbars * bar

    edits = []

    def add(src, dst, dur):
        if edits and abs(edits[-1]["src"] + edits[-1]["dur"] - src) < 1e-6 and abs(edits[-1]["dst"] + edits[-1]["dur"] - dst) < 1e-6:
            edits[-1]["dur"] += dur  # contiguous in both: one piece, no crossfade
        else:
            edits.append({"src": round(src, 4), "dst": round(dst, 4), "dur": round(dur, 4)})

    if not song.get("cold_open"):  # cold_open: voice alone until the anchor word, then the music hits
        add(chain[0][0] - anchor, 0.0, anchor)
    t = anchor
    for a, b in chain:
        add(a, t, b - a)
        t += b - a
    add(song["drop"], drop, song["drop_bars"] * bar)
    # breakdown_end: take the breakdown's LAST bars, so it builds straight into the reveal.
    add(song["breakdown_end"] - nbars * bar if "breakdown_end" in song else song["breakdown"], s0, nbars * bar)
    add(song["reveal"], reveal, song["reveal_bars"] * bar)
    add(fsrc, finale, fbars * bar)
    return {"at": at, "starts": starts, "end": end, "edits": edits, "fade": fade, "anchor": anchor,
            "suspense_bars": nbars, "finale_bars": fbars}


def solve_steady(cfg: dict, clips: dict) -> dict:
    """structure "steady": no drop/suspense template. Sections run back to back;
    the music is a chain of song.parts (each plays from src, looping [a, b]);
    a section with "hit": word starts the next part exactly on that word (the
    cut lands on the running bar grid; the delay is spread over the gaps since
    the previous hit). The last part ({"end_at": T}) ends on the song's ending."""
    bar = 4 * 60 / cfg["bpm"]
    secs, song = cfg["sections"], cfg["song"]
    parts = song["parts"]
    length = lambda i: clips[i][1][-1]["end"]
    at, starts = {}, {}
    t0 = song.get("start_at", 0.0)  # where part 0 (a downbeat) starts
    hit_ids = [s["id"] for s in secs if "hit" in s]
    if len(hit_ids) != len(parts) - 1:
        sys.exit(f"{len(parts)} music parts need {len(parts) - 1} hits, got {len(hit_ids)}")

    t = secs[0]["voice_at"]
    at[secs[0]["id"]] = t
    t += length(secs[0]["id"])
    since_hit: list[str] = []
    cuts = [t0]
    if "hit" in secs[0]:  # cold open: the voice can't move, so the bar grid moves to put a downbeat on the hook's hit word
        w = at[secs[0]["id"]] + word_at(clips[secs[0]["id"]][1], secs[0]["hit"])["start"]
        t0 = w - math.floor(w / bar + 1e-6) * bar
        cuts = [t0, w]
    for s in secs[1:]:
        at[s["id"]] = t + s["gap"]
        since_hit.append(s["id"])
        if "hit" in s:
            w = at[s["id"]] + word_at(clips[s["id"]][1], s["hit"])["start"]
            grid = t0 + math.ceil((w - t0) / bar - 1e-6) * bar
            delay = grid - w
            share = delay / len(since_hit)
            for k, sid in enumerate(since_hit):  # later sections move by more: each gap grows by one share
                at[sid] += share * (k + 1)
            cuts.append(grid)
            since_hit = []
        t = at[s["id"]] + length(s["id"])
    for s in secs:
        starts[s["id"]] = at[s["id"]] - s.get("lead", 0.0)
    tail = secs[-1].get("tail", 3.0)
    n_last = math.ceil((t + tail - cuts[-1]) / bar - 1e-6)
    end = cuts[-1] + n_last * bar

    edits = []

    def add(src, dst, dur):
        if dur <= 1e-6:
            return
        if edits and abs(edits[-1]["src"] + edits[-1]["dur"] - src) < 1e-6 and abs(edits[-1]["dst"] + edits[-1]["dur"] - dst) < 1e-6:
            edits[-1]["dur"] += dur
        else:
            edits.append({"src": round(src, 4), "dst": round(dst, 4), "dur": round(dur, 4)})

    for k, p in enumerate(parts):
        d0 = cuts[k]
        d1 = cuts[k + 1] if k + 1 < len(parts) else end
        if "end_at" in p:
            add(p["end_at"] - (d1 - d0), d0, d1 - d0)
            continue
        src, (a, b) = p["src"], p.get("loop", [p["src"], 1e9])
        d = d0
        while d1 - d > 1e-6:  # play to the loop end, jump back, repeat
            take = min(b - src, d1 - d)
            add(src, d, take)
            d += take
            src = a
    for s in secs:
        print(f"  {s['id']:10s} at {at[s['id']]:7.2f}" + (f"  hit '{s['hit']}' → part cut" if "hit" in s else ""))
    print(f"cuts {[round(c, 2) for c in cuts]}  end {end:.2f}")
    # per-part level (part "gain": 0 = silence, 0.4 = low, 1 = full; "fade": ramp seconds from its cut)
    levels = [[round(c, 4), p.get("gain", 1.0), p.get("fade", 1.4 if k and p.get("gain", 1.0) < parts[k - 1].get("gain", 1.0) else 0.08)]
              for k, (c, p) in enumerate(zip(cuts, parts))]
    return {"at": at, "starts": starts, "end": end, "edits": edits, "fade": [end - 0.5 * bar, end], "anchor": t0,
            "suspense_bars": 0, "finale_bars": n_last, "levels": levels}


# ---------- captions ----------
def ass_time(t: float) -> str:
    cs = max(0, int(round(t * 100)))
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def display(word: str, cfg: dict) -> str:
    w = norm_word(word)
    subs = cfg.get("caption_subs", {})
    if w in subs:
        return subs[w]
    if w in cfg.get("caption_italic", []):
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
            if brk:
                groups.append(cur)
                cur = []
        if cur:
            groups.append(cur)
    merged: list[list[dict]] = []
    for g in groups:  # a lone word spoken straight into the next card joins it
        if merged and len(merged[-1]) == 1 and g[0]["start"] - merged[-1][-1]["end"] < 0.15 and len(g) < 4:
            merged[-1] = merged[-1] + g
        else:
            merged.append(g)
    return merged


NUM_WORDS = set("""zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen
sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred thousand million
billion trillion quadrillion half double twice percent""".split())


def is_number(word: str) -> bool:
    w = re.sub(r"[^\w'-]", "", word).lower()
    return bool(re.search(r"\d", w)) or all(p in NUM_WORDS for p in w.split("-") if p) and bool(w)


def bgr(hex_rgb: str) -> str:
    h = hex_rgb.lstrip("#").upper()
    return h[4:6] + h[2:4] + h[0:2]


def write_captions(sections: list[dict], cfg: dict, path: Path) -> int:
    """Word-highlight cards. script.json "captions" sets the look per video:
    font, size, color, highlight, outline, outline_w, shadow, margin_v, upper, spacing, box, bold, plus motion:
    pop (the spoken word's scale %, settling to 100; 100 = off), pop_ms, fade_in (card fade-in ms, 0 = off),
    rise (card slides up this many px as it appears), num_color (number words always in this colour; "" = off)."""
    st = {"font": "Segoe UI Semibold", "size": 52, "color": "#ECE8E1", "highlight": "#FFB13B", "outline": "#0B0E14",
          "outline_w": 3.2, "shadow": 1.6, "margin_v": 20, "upper": False, "spacing": 0.5, "box": False, "bold": 0,
          "pop": 114, "pop_ms": 150, "fade_in": 90, "rise": 0, "num_color": ""}
    st.update(cfg.get("captions", {}))
    ink, amber = f"&H{bgr(st['color'])}&", f"&H{bgr(st['highlight'])}&"
    num = f"&H{bgr(st['num_color'])}&" if st["num_color"] else ""
    back = f"&H60{bgr(st['outline'])}" if st["box"] else "&H96000000"
    style = (f"Style: Cap,{st['font']},{st['size']},&H00{bgr(st['color'])},&H00{bgr(st['color'])},&H00{bgr(st['outline'])},"
             f"{back},{st['bold']},0,0,0,100,100,{st['spacing']},0,{3 if st['box'] else 1},{st['outline_w']},{st['shadow']},"
             f"2,80,80,{st['margin_v']},1\n\n")
    head = (
        "[Script Info]\nScriptType: v4.00+\nPlayResX: 1920\nPlayResY: 1080\nWrapStyle: 2\n\n"
        "[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, "
        "MarginL, MarginR, MarginV, Encoding\n"
        + style +
        "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )
    show = (lambda s: s.upper()) if st["upper"] else (lambda s: s)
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
            parts = []
            for j, x in enumerate(g):
                col = amber if j == wi else (num if num and is_number(x["text"]) else ink)
                tag = "{\\c" + col
                if j == wi and st["pop"] != 100:  # the spoken word pops, then settles
                    tag += f"\\fscx{st['pop']}\\fscy{st['pop']}\\t(0,{st['pop_ms']},\\fscx100\\fscy100)"
                parts.append(tag + "}" + show(display(x["text"], cfg)) + ("{\\fscx100\\fscy100}" if j == wi else ""))
            lead = ""
            if wi == 0:  # the card itself arrives: a quick fade, optionally rising into place
                if st["fade_in"]:
                    lead += f"\\fad({st['fade_in']},0)"
                if st["rise"]:
                    y = 1080 - st["margin_v"]
                    lead += f"\\an2\\move(960,{y + st['rise']},960,{y},0,{max(st['fade_in'], 120)})"
            lead = "{" + lead + "}" if lead else ""
            lines.append(f"Dialogue: 0,{ass_time(t0)},{ass_time(t1)},Cap,,0,0,0,,{lead}{' '.join(parts)}")
    path.write_text(head + "\n".join(lines) + "\n", encoding="utf-8")
    return len(groups)


REHOOK_S = 60  # longest stretch a viewer should go without a new question or a hit moment


def engagement_check(narr: dict, cfg: dict):
    """Long videos lose viewers in stretches with nothing to wonder about. A re-hook is a question asked aloud
    (a sentence ending in '?') or a section's hit word. Warn when the gap between re-hooks is too long."""
    marks = [0.0]
    hits = {s["id"]: re.sub(r"[^\w-]", "", s.get("hit", "")).lower() for s in cfg["sections"]}
    for p in narr["phrases"]:
        toks = re.sub(r"\[\d*\.?\d+\]", "", p.get("text", "")).replace("*", "").split()
        same = len(toks) == len(p["words"])
        for i, w in enumerate(p["words"]):
            if (same and toks[i].endswith("?")) or re.sub(r"[^\w-]", "", w["text"]).lower() == hits.get(p["id"]):
                marks.append(w["end"])
    marks = sorted(set(marks)) + [max(narr["end"] - 20, marks[-1])]  # the last 20 s is the ending
    gaps = sorted(((b - a, a) for a, b in zip(marks, marks[1:])), reverse=True)
    long_gaps = [(g, a) for g, a in gaps if g > REHOOK_S]
    for g, a in long_gaps:
        print(f"WARNING: {g:.0f}s without a re-hook from {a:.0f}s: add a question to the viewer, a turn ('But...'), "
              f"or a hit moment (SCRIPT_CARD: engagement)", flush=True)
    if gaps and not long_gaps:
        print(f"engagement ok: longest stretch without a question or hit is {gaps[0][0]:.0f}s (limit {REHOOK_S}s)")


def main():
    import truststore  # corporate TLS interception: trust the OS store

    truststore.inject_into_ssl()
    sys.stdout.reconfigure(encoding="utf-8")
    video = Path(sys.argv[1]).resolve()
    build = video / "build"
    build.mkdir(exist_ok=True)
    cfg = json.loads((video / "script.json").read_text(encoding="utf-8"))
    review = video / "script_review.md"
    if not review.exists() or "approved" not in review.read_text(encoding="utf-8").lower():
        print("WARNING: no user-approved script_review.md (cards/SCRIPT_CARD.md gate). The script comes first: score it, "
              "show the user, and add a line 'Approved by user: <date>' before building scenes.", flush=True)
    if cfg.get("voice") not in ("kokoro:am_michael", "kokoro:af_heart"):
        print(f"WARNING: voice {cfg.get('voice')!r} is not one of the channel's two narrators "
              "(kokoro:am_michael, kokoro:af_heart)", flush=True)
    clips = {s["id"]: clip_for(s, cfg, build) for s in cfg["sections"]}
    for s in cfg["sections"]:  # cues, solver and captions see the words without the voice markup
        s["text"] = clean_text(s["text"])
    tl = solve_steady(cfg, clips) if cfg.get("structure") == "steady" else solve(cfg, clips)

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
        print(f"{i:10s} start {tl['starts'][i]:7.2f}  voice {a + words[0]['start']:7.2f} → {voice_end:7.2f}  {flag}")
        if flag != "ok":
            sys.exit(f"{i} runs into the next section")
        out.append({"id": i, "start": round(tl["starts"][i], 4), "voice_at": round(a, 4), "text": cfg["sections"][n]["text"],
                    "words": [{"text": w["text"], "start": round(a + w["start"], 3), "end": round(a + w["end"], 3)} for w in words]})

    # song.marks: extra level changes inside a part, on a word ({"at": "section:Word[:k]", "gain": g, "fade": s, "shift": dt})
    levels = list(tl.get("levels", []))
    for m in cfg["song"].get("marks", []):
        sid, word, *k = m["at"].split(":")
        w = word_at(next(p for p in out if p["id"] == sid)["words"], word, int(k[0]) if k else 1)
        levels.append([round(w["start"] + m.get("shift", 0.0), 4), m["gain"], m.get("fade", 0.6)])
    tl["levels"] = sorted(levels, key=lambda lv: lv[0])

    sf.write(build / "narration.wav", track[: int(tl["end"] * SR)], SR)
    (build / "narration.json").write_text(json.dumps({
        "end": round(tl["end"], 4), "bpm": cfg["bpm"], "anchor": tl["anchor"], "suspense_bars": tl["suspense_bars"],
        "music": cfg["music"], "music_edits": tl["edits"], "music_fade": tl["fade"], "music_levels": tl.get("levels", []), "phrases": out,
    }, indent=1, ensure_ascii=False), encoding="utf-8")
    n_cards = write_captions(out, cfg, build / "captions.ass")
    engagement_check(json.loads((build / "narration.json").read_text(encoding="utf-8")), cfg)
    if "--freeze" in sys.argv:  # the scene's fixed times are now laid out on this narration (see base.R)
        (build / "layout_ref.json").write_text((build / "narration.json").read_text(encoding="utf-8"), encoding="utf-8")
        print("froze build/layout_ref.json: write fixed scene times against it; R(t) maps them onto later narrations")
    print(f"end {tl['end']:.2f}s  suspense {tl['suspense_bars']} bars  finale {tl['finale_bars']} bars  "
          f"{n_cards} caption cards  edits {len(tl['edits'])}  narration ok")


if __name__ == "__main__":
    main()
