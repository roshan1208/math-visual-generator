"""Render a long-form script.json to a 16:9 video: direct shots -> voice -> per-beat clips -> master -> final.mp4.

Everything is cached under <run>/work so a crash or a tweak re-renders only what changed:
  directing.json  - shot plan per beat (hand-editable)
  voice/bNNNN.wav - narration per beat
  footage/        - graded 1080p clips
  beats/bNNNN.mp4 - finished picture per beat (shots + captions)
Output: final.mp4, youtube.json (title/description with chapters/disclosure/sources), master.wav.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import random
import re
import subprocess
import threading
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from reel_generator import broll
from reel_generator import lf_graphics as G
from reel_generator import longform
from reel_generator import procedural as P

W, H, FPS = 1920, 1080, 30
PAUSE_BEAT, PAUSE_SECTION = 0.22, 0.65
_LOCK = threading.Lock()
RENDER_V = 4                  # bump to invalidate cached beats after look/cut changes

DIRECTOR_ASK = """You are the film editor of a premium 16:9 YouTube explainer (think Vox / Kurzgesagt-style clarity with real footage).
Cut ONE section into shots. Every second must EXPLAIN or SHOW something; nothing is decoration.

SECTION: "{title}"   (section index {index}; narration is spoken, durations in seconds are given per beat)
BEATS:
{beats}

{docs}
SHOT TYPES
 - {{"kind": "graphic", "template": "<name>", "params": {{...}}}}                  animated information graphic (see above)
 - {{"kind": "footage", "query": "<2-4 word literal search>", "tag": "<2-4 word on-screen key phrase>"}}   real stock video
 - {{"kind": "photo", "query": "<2-4 word literal search>", "tag": "<2-4 word key phrase>"}}              real stock photo, slow push-in
RULES
- Each beat gets 1 shot, or 2-3 when it lasts more than 6 s (cut every 3-5 s; never hold a shot > 5 s).
- Mix: about 50% animated graphics, 30% footage, 20% photos. Alternate: never two graphics of the same template in a row.
- Whenever the narration states a number, a comparison, a mechanism, a rule/list, a date sequence, a quote or a named study, use the
  matching graphic (stat/bars/gauge/chart/versus/diagram/steps/checklist/timeline/quote/doc). Prefer chart/gauge/bars/diagram/checklist
  over bigword. Use bigword only for ONE punchy line, at most twice per section.
- footage/photo MUST literally depict what the narrator is saying right then (a place, object or action a camera can film:
  "couple arguing living room", "heart rate monitor hospital", "hands gripping steering wheel", "empty restaurant table").
  If the beat is an abstract idea you cannot film literally, use a graphic instead. NEVER pick mood filler (sky, clouds, rain,
  abstract light, hourglass) unless the narration is literally about it. No logos, brands, readable text, children.
- Every footage/photo shot MUST include a "tag": the 2-4 word key idea of that moment, shown on screen (e.g. "HEART RATE 100+", "FIGHT OR FLIGHT").
- Graphic params must reuse the beat's own words/numbers; keep strings short. Never invent statistics that the narration doesn't state.
Reply with ONLY JSON: [{{"beat": <beat number as given>, "shots": [ ... ]}}, ...]"""


# ------------------------------------------------------------------ directing
def direct(script: dict, work: Path, log=print) -> dict:
    path = work / "directing.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    plan, gi = {}, 0
    for si, sec in enumerate(script["sections"]):
        beats = []
        for bi, b in enumerate(sec["beats"]):
            beats.append(f"{gi + bi}: ({len(b['text'].split()) / 2.6:.1f}s) {b['text']}")
        try:
            rows = longform._ask_json(DIRECTOR_ASK.format(title=sec["title"], index=si, beats="\n".join(beats),
                                                          docs=G.TEMPLATE_DOC16), tier="structure")
        except Exception as exc:
            log(f"  director failed for section {si}: {str(exc)[:80]}")
            rows = []
        for r in rows:
            if isinstance(r, dict) and isinstance(r.get("beat"), int):
                plan[str(r["beat"])] = [s for s in r.get("shots", []) if isinstance(s, dict)][:3]
        gi += len(sec["beats"])
        log(f"  directed section {si}: {sum(len(sec['beats']) for _ in [0])} beats")
    path.write_text(json.dumps(plan, indent=1), encoding="utf-8")
    return plan


# ------------------------------------------------------------------ voice
def make_voice(script: dict, config: dict, work: Path, log=print):
    """Per-beat Kokoro narration. Returns [(wav_path, speech_seconds)] in beat order (flat)."""
    import soundfile as sf
    from kokoro_onnx import Kokoro

    from reel_generator.voice import _ensure_kokoro_model

    vdir = work / "voice"
    vdir.mkdir(parents=True, exist_ok=True)
    mp, vp = _ensure_kokoro_model()
    fp32 = mp.parent / "kokoro-v1.0.onnx"           # the int8 model is ~2.5x slower on this class of CPU
    import onnxruntime as ort
    so = ort.SessionOptions()
    so.intra_op_num_threads, so.inter_op_num_threads = 8, 1
    model = Kokoro.from_session(ort.InferenceSession(str(fp32 if fp32.exists() else mp), so, providers=["CPUExecutionProvider"]), str(vp))
    vc = config["voice"]
    out, k = [], 0
    for sec in script["sections"]:
        for b in sec["beats"]:
            wav = vdir / f"b{k:04d}.wav"
            if not wav.exists():
                text = b["text"].replace("—", ", ").replace("’", "'")
                samples, sr = model.create(text, voice=vc["voice_id"], speed=float(vc["speaking_rate"]),
                                           lang=vc["language"].lower(), trim=False)
                samples = np.nan_to_num(samples, nan=0.0, posinf=1.0, neginf=-1.0)
                sf.write(str(wav), samples, sr)
            info = sf.info(str(wav))
            out.append((wav, info.frames / info.samplerate))
            k += 1
    log(f"  voice: {len(out)} beats, {sum(d for _, d in out) / 60:.1f} min of speech")
    return out


# ------------------------------------------------------------------ footage
def fetch_landscape(query: str, used: set, cache: Path):
    key = os.environ.get("PEXELS_API_KEY")
    if not key or not query:
        return None
    requests = broll._http()
    cache.mkdir(parents=True, exist_ok=True)
    try:
        r = requests.get("https://api.pexels.com/videos/search", timeout=30, headers={"Authorization": key},
                         params={"query": query, "orientation": "landscape", "per_page": 15, "size": "large"})
        r.raise_for_status()
        vids = r.json().get("videos", [])
    except Exception as exc:
        print(f"    footage search failed {query!r}: {str(exc)[:70]}")
        return None
    for v in [x for x in vids if x["id"] not in used and x.get("duration", 0) >= 5][:8]:
        with _LOCK:                                   # claim the id before downloading so parallel beats never share a clip
            if v["id"] in used:
                continue
            used.add(v["id"])
        files = [f for f in v["video_files"] if f.get("file_type") == "video/mp4" and f.get("width", 0) > f.get("height", 1)
                 and 1280 <= f.get("width", 0) <= 2600]
        if not files:
            continue
        pick = min(files, key=lambda f: abs(f["width"] - 1920))
        path = cache / f"L{v['id']}.mp4"
        try:
            if not path.exists() or path.stat().st_size < 80_000:
                with requests.get(pick["link"], stream=True, timeout=90) as rr:
                    rr.raise_for_status()
                    tmp = path.with_suffix(".part")
                    with open(tmp, "wb") as fh:
                        for ch in rr.iter_content(1 << 20):
                            fh.write(ch)
                    tmp.replace(path)
        except Exception as exc:
            print(f"    footage download failed: {str(exc)[:70]}")
            continue
        return {"path": str(path), "id": v["id"], "duration": float(v["duration"])}
    return None


def prepare_footage(clip: dict, dur: float, out: Path, seed: int):
    """Cut `dur` s, cover-crop to 1920x1080, slow push-in, brand grade."""
    rng = random.Random(f"{clip['id']}-{seed}")
    slack = max(0.0, clip["duration"] - dur - 0.3)
    start = rng.uniform(0, slack) if slack > 0 else 0.0
    push = rng.choice([0.07, 0.05, 0.09])
    vf = (f"fps=30,scale=2112:1188:force_original_aspect_ratio=increase,crop=2112:1188,"
          f"scale=w='trunc(2112*(1+{push}*t/{dur:.2f})/2)*2':h=-2:eval=frame,crop=1920:1080,{broll.GRADE_VF}")
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = [broll._ffmpeg(), "-y", "-loglevel", "error", "-stream_loop", "-1", "-ss", f"{start:.2f}", "-i", clip["path"],
           "-t", f"{dur + 0.1:.2f}", "-an", "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "16",
           "-pix_fmt", "yuv420p", str(out)]
    subprocess.run(cmd, check=True)


VET_ASK = """Look at the image file {path} (a frame of stock footage). It will play while a narrator says: {text!r}
(search query was {query!r}). Reply with exactly OK, or REJECT: <reason>. REJECT only if: a person's face is clearly
visible (especially a child), readable text/logo/brand is prominent, the footage shows a different subject than the query or clearly contradicts the
narration, or it is low quality (blurry, washed out, ugly). Generic cinematic b-roll that fits the mood is OK."""


def vet_frame(video: Path, text: str, query: str, work: Path) -> tuple[bool, str]:
    """Look at one frame of a prepared clip. Fail open: any error means accept."""
    import shutil

    vdir = work / "vet"
    vdir.mkdir(parents=True, exist_ok=True)
    jpg = vdir / (video.stem + ".jpg")
    try:
        subprocess.run([broll._ffmpeg(), "-y", "-loglevel", "error", "-ss", "0.8", "-i", str(video), "-frames:v", "1",
                        "-vf", "scale=960:-2", str(jpg)], check=True)
        lum = float(np.asarray(Image.open(jpg).convert("L"), np.float32).mean())
        if lum < 48:                                      # graded frame nearly black: unreadable, mood-killing
            return False, f"too dark (mean luminance {lum:.0f})"

        exe = shutil.which("claude") or shutil.which("claude.cmd")
        r = subprocess.run([exe, "-p", VET_ASK.format(path=jpg, text=text, query=query), "--model", "haiku",
                            "--allowedTools", "Read", "--add-dir", str(vdir)], capture_output=True, timeout=240)
        out = r.stdout.decode("utf-8", "replace").strip()
        if r.returncode == 0 and out.upper().startswith("REJECT"):
            return False, out[:120]
    except Exception:
        pass
    return True, ""


PICK_ASK = """The image {path} is a contact sheet of {n} candidate stock {what} frames numbered 1 to {n} (left to right).
The chosen one plays while a narrator says: {text!r} (search query: {query!r}).
Pick the ONE that plainly ILLUSTRATES what is being said (subject, setting or action), looks sharp and professional, and shows NO
clearly visible face (especially a child) and NO prominent text/logo/brand. Generic mood shots (sky, clouds, bokeh, rain, abstract
light) do NOT qualify unless the narration is literally about them. Reply with ONLY the number, or NONE if no candidate clearly
fits."""


def _raw_luma(clip: dict) -> float:
    try:
        from PIL import Image as _I
        import io
        r = subprocess.run([broll._ffmpeg(), "-loglevel", "error", "-ss", f"{clip['duration'] * 0.4:.1f}", "-i", clip["path"],
                            "-frames:v", "1", "-vf", "scale=320:-2", "-f", "image2pipe", "-vcodec", "png", "-"],
                           capture_output=True, check=True)
        return float(np.asarray(_I.open(io.BytesIO(r.stdout)).convert("L"), np.float32).mean())
    except Exception:
        return 255.0


def pick_best(cands: list, text: str, query: str, work: Path, tag: str, log=print, what: str = "video"):
    """One vision call over a contact sheet of candidates. Fails open (first candidate) on any error."""
    import shutil

    if not cands:
        return None
    vdir = work / "vet"
    vdir.mkdir(parents=True, exist_ok=True)
    sheet = Image.new("RGB", (640 * len(cands), 360), (0, 0, 0))
    try:
        for i, c in enumerate(cands):
            fr = vdir / f"{tag}_{i}.png"
            subprocess.run([broll._ffmpeg(), "-y", "-loglevel", "error", "-ss", f"{c['duration'] * 0.4:.1f}", "-i", c["path"],
                            "-frames:v", "1", "-vf", "scale=640:360:force_original_aspect_ratio=increase,crop=640:360", str(fr)],
                           check=True)
            sheet.paste(Image.open(fr), (640 * i, 0))
            ImageDraw.Draw(sheet).text((640 * i + 16, 12), str(i + 1), font=P.font(64, "bold"), fill=(255, 220, 0))
        jpg = vdir / f"{tag}_sheet.jpg"
        sheet.save(jpg, quality=88)
        exe = shutil.which("claude") or shutil.which("claude.cmd")
        r = subprocess.run([exe, "-p", PICK_ASK.format(path=jpg, n=len(cands), text=text, query=query, what=what), "--model", "haiku",
                            "--allowedTools", "Read", "--add-dir", str(vdir)], capture_output=True, timeout=240)
        out = r.stdout.decode("utf-8", "replace").strip().upper()
        if r.returncode == 0:
            if out.startswith("NONE"):
                log(f"    shot {tag}: all candidates rejected for {query!r}")
                return None
            m = re.search(r"[1-9]", out)
            if m and int(m.group(0)) <= len(cands):
                return cands[int(m.group(0)) - 1]
    except Exception:
        pass
    return cands[0]


def fetch_photo(query: str, used: set, cache: Path):
    key = os.environ.get("PEXELS_API_KEY")
    if not key or not query:
        return None
    requests = broll._http()
    cache.mkdir(parents=True, exist_ok=True)
    try:
        r = requests.get("https://api.pexels.com/v1/search", timeout=30, headers={"Authorization": key},
                         params={"query": query, "orientation": "landscape", "per_page": 15, "size": "large"})
        r.raise_for_status()
        photos = r.json().get("photos", [])
    except Exception as exc:
        print(f"    photo search failed {query!r}: {str(exc)[:70]}")
        return None
    for ph in [x for x in photos if f"p{x['id']}" not in used and x.get("width", 0) >= 2400][:8]:
        pid = f"p{ph['id']}"
        with _LOCK:
            if pid in used:
                continue
            used.add(pid)
        path = cache / f"P{ph['id']}.jpg"
        try:
            if not path.exists() or path.stat().st_size < 30_000:
                with requests.get(ph["src"]["original"] + "?auto=compress&cs=tinysrgb&w=2560", timeout=90) as rr:
                    rr.raise_for_status()
                    path.write_bytes(rr.content)
        except Exception as exc:
            print(f"    photo download failed: {str(exc)[:70]}")
            continue
        return {"path": str(path), "id": pid, "duration": 0.0, "photo": True}
    return None


def prepare_photo(clip: dict, dur: float, out: Path, seed: int):
    """Still photo -> `dur` s clip with a slow push-in and the brand grade (so it matches the footage)."""
    rng = random.Random(f"{clip['id']}-{seed}")
    push = rng.choice([0.08, 0.10, 0.12])
    vf = (f"scale=2304:1296:force_original_aspect_ratio=increase,crop=2304:1296,fps=30,"
          f"scale=w='trunc(2304*(1+{push}*t/{dur:.2f})/2)*2':h=-2:eval=frame,crop=1920:1080,{broll.GRADE_VF}")
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([broll._ffmpeg(), "-y", "-loglevel", "error", "-loop", "1", "-framerate", "30", "-i", clip["path"],
                    "-t", f"{dur + 0.1:.2f}", "-an", "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "16",
                    "-pix_fmt", "yuv420p", str(out)], check=True)


def _find_media(kind: str, query: str, used: set, work: Path, text: str, tag: str, log):
    """Up to 4 candidates, one strict relevance vote. Returns a clip dict or None."""
    cands = []
    for _ in range(4):
        clip = (fetch_photo if kind == "photo" else fetch_landscape)(query, used, work / "footage_src")
        if not clip:
            break
        if kind == "footage" and _raw_luma(clip) < 55:
            log(f"    skipped dark clip {clip['id']}")
            continue
        cands.append(clip)
    chosen = pick_best(cands, text, query, work, tag, log, what="photo" if kind == "photo" else "video")
    for c in cands:                                           # give unchosen back to the pool
        if c is not chosen:
            with _LOCK:
                used.discard(c["id"])
    return chosen


def _fallback_card(tag: str, text: str, d: float):
    words = [w.strip(".,;:!?'\"").upper() for w in (tag or "").split()]
    if not words:
        words = sorted({w.strip(".,;:!?'\"").upper() for w in text.split() if len(w) > 4}, key=len, reverse=True)[:2]
    lines = [" ".join(words[:2]), " ".join(words[2:4])] if len(words) > 2 else [" ".join(words) or "KEEP WATCHING"]
    return {"kind": "graphic", "template": "bigword", "params": {"lines": [x for x in lines if x]}, "dur": d}


def resolve_shots(plan_shots, beat_dur, gi, work, used, seed, log, text=""):
    """Turn the director's shots into concrete, timed shots. Media must pass a strict relevance vote or a designed card is used."""
    if not plan_shots:
        plan_shots = [_fallback_card("", text, beat_dur)]
        plan_shots = [{"kind": "graphic", "template": "bigword", "params": plan_shots[0]["params"]}]
    want = max(len(plan_shots), math.ceil(beat_dur / 8.0))   # only pad when a shot would otherwise hold > 8 s
    plan_shots = list(plan_shots)
    while len(plan_shots) < want:                       # long beat, too few shots: add a text-explainer cutaway
        words = [w.strip(".,;:!?'\"") for w in text.split() if len(w) > 4][:3]
        plan_shots.append({"kind": "graphic", "template": "bigword", "params": {"lines": [" ".join(words[:2]).upper() or "REMEMBER"]}})
    n = len(plan_shots)
    dur_each = beat_dur / n
    while n > 1 and dur_each < 2.2:
        plan_shots = plan_shots[:-1]
        n -= 1
        dur_each = beat_dur / n
    shots = []
    for si, s in enumerate(plan_shots):
        d = dur_each
        kind = s.get("kind")
        if kind == "graphic" and s.get("template") in G.TEMPLATES16:
            shots.append({"kind": "graphic", "template": s["template"], "params": s.get("params") or {}, "dur": d})
            continue
        query, tag = s.get("query") or "", s.get("tag") or ""
        first = "photo" if kind == "photo" else "footage"
        other = "footage" if first == "photo" else "photo"
        chosen, ckind = None, first
        for k in (first, other):                       # try the director's medium, then the other one; never mood filler
            chosen = _find_media(k, query, used, work, text, f"{gi}_{si}{k[0]}", log)
            if chosen:
                ckind = k
                break
        if not chosen:
            log(f"    beat {gi}: nothing relevant for {query!r}, designed card instead")
            shots.append(_fallback_card(tag, text, d))
            continue
        out = work / "footage" / f"f{gi:04d}_{si}.mp4"
        (prepare_photo if ckind == "photo" else prepare_footage)(chosen, d, out, seed + gi)
        shots.append({"kind": "footage", "file": str(out), "tag": tag, "dur": d, "query": query})
    return shots


# ------------------------------------------------------------------ per-beat render
def _decode(path: str):
    proc = subprocess.Popen([broll._ffmpeg(), "-loglevel", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                            stdout=subprocess.PIPE)
    size = W * H * 3
    try:
        while True:
            buf = proc.stdout.read(size)
            if len(buf) < size:
                return
            yield np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    finally:
        proc.stdout.close()
        proc.kill()


_BOTTOM = None


def _bottom_shade():
    global _BOTTOM
    if _BOTTOM is None:
        r = np.ones((H, 1, 1), np.float32)
        n = int(H * 0.34)
        r[H - n:, 0, 0] = 1 - 0.72 * np.linspace(0, 1, n) ** 1.4
        _BOTTOM = r
    return _BOTTOM


def split_caption(text: str, limit: int = 40) -> list[list[str]]:
    """Caption chunks as word lists (break at ~limit chars or sentence ends)."""
    chunks, cur = [], []
    for w in text.split():
        if cur and (len(" ".join(cur)) + len(w) + 1 > limit or cur[-1].endswith((".", "?", "!", ":", ";"))):
            chunks.append(cur)
            cur = []
        cur.append(w)
    return chunks + ([cur] if cur else [])


_WHISPER = None


def _norm(w: str) -> str:
    return re.sub(r"[^a-z0-9]", "", w.lower())


def word_starts(wav: Path, text: str, speech: float) -> list[float]:
    """Start time of every script word, aligned to faster-whisper's timestamps of the actual narration.
    Falls back to character-proportional timing if whisper is unavailable."""
    from difflib import SequenceMatcher

    global _WHISPER
    sw = text.split()
    cache = wav.with_suffix(".words.json")
    if cache.exists():
        ww = json.loads(cache.read_text(encoding="utf-8"))
    else:
        ww = []
        try:
            if _WHISPER is None:
                from faster_whisper import WhisperModel
                _WHISPER = WhisperModel("base", device="cpu", compute_type="int8")
            segs, _ = _WHISPER.transcribe(str(wav), word_timestamps=True, language="en", vad_filter=False)
            ww = [[w.word.strip(), float(w.start), float(w.end)] for sg in segs for w in sg.words]
        except Exception:
            ww = []
        cache.write_text(json.dumps(ww), encoding="utf-8")
    known = [None] * len(sw)
    if ww:
        sm = SequenceMatcher(None, [_norm(x) for x in sw], [_norm(x[0]) for x in ww], autojunk=False)
        for blk in sm.get_matching_blocks():
            for k in range(blk.size):
                known[blk.a + k] = (ww[blk.b + k][1], ww[blk.b + k][2])
    starts = [None] * len(sw)
    i = 0
    while i < len(sw):
        if known[i]:
            starts[i] = known[i][0]
            i += 1
            continue
        j = i
        while j < len(sw) and not known[j]:
            j += 1
        t0 = known[i - 1][1] if i > 0 and known[i - 1] else (starts[i - 1] if i > 0 else 0.0)
        t1 = known[j][0] if j < len(sw) else speech
        wts = [max(len(_norm(sw[k])), 1) for k in range(i, j)]
        acc = 0.0
        for k, wt in zip(range(i, j), wts):
            starts[k] = t0 + (t1 - t0) * acc / sum(wts)
            acc += wt
        i = j
    out, last = [], 0.0
    for v in starts:
        last = max(last, v)
        out.append(last)
    return out


def caption_layer(words: list[str], active: int, acc: tuple):
    """One caption line: spoken words white, the word being said in the accent colour, upcoming words dimmed."""
    f = P.font(58, "bold")
    img = Image.new("RGBA", (W, 190), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    space = d.textlength(" ", font=f)
    widths = [d.textlength(w, font=f) for w in words]
    total = sum(widths) + space * (len(words) - 1)
    x0, y = (W - total) / 2, 95
    d.rounded_rectangle((x0 - 38, y - 58, x0 + total + 38, y + 54), 26, fill=(6, 8, 18, 190))
    x = x0
    for k, (w, wd) in enumerate(zip(words, widths)):
        col = acc + (255,) if k == active else (250, 246, 236, 255) if k < active else (186, 186, 200, 255)
        d.text((x + 2, y + 3), w, font=f, fill=(0, 0, 0, 220), anchor="lm")
        d.text((x, y), w, font=f, fill=col, anchor="lm")
        x += wd + space
    return np.asarray(img)


def _blend_caption(frame: np.ndarray, layer: np.ndarray, y0: int = 830, alpha: float = 1.0):
    region = frame[y0:y0 + 190].astype(np.float32)
    a = (layer[..., 3:4].astype(np.float32) / 255.0) * alpha
    frame[y0:y0 + 190] = (region * (1 - a) + layer[..., :3].astype(np.float32) * a).astype(np.uint8)


def render_beat(job: dict) -> str:
    out = Path(job["out"])
    if out.exists():
        return str(out)
    palette = job["palette"]
    tmp = out.with_suffix(".tmp.mp4")
    n_frames = job["frames"]
    dur = n_frames / FPS
    chunks = split_caption(job["text"])
    speech = job["speech"]
    acc = P._hex(palette["primary"])
    wst, c0 = job["wstarts"], []
    n = 0
    for ch in chunks:                       # (first word index, [layer per active word])
        c0.append((n, [caption_layer(ch, j, acc) for j in range(len(ch))]))
        n += len(ch)

    shots, t0, spans = job["shots"], 0.0, []
    for sh in shots:
        spans.append((t0, t0 + sh["dur"]))
        t0 += sh["dur"]
    graphic_fns = {i: G.make(s["template"], s["params"], palette, s["dur"]) for i, s in enumerate(shots) if s["kind"] == "graphic"}
    decoders = {i: _decode(s["file"]) for i, s in enumerate(shots) if s["kind"] == "footage"}
    tagbase = G.Base(palette)
    proc = subprocess.Popen([broll._ffmpeg(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                             "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                             "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS), str(tmp)], stdin=subprocess.PIPE)
    last = None
    try:
        for fi in range(n_frames):
            t = fi / FPS
            i = next((k for k, (a, b) in enumerate(spans) if t < b), len(shots) - 1)
            local = t - spans[i][0]
            s = shots[i]
            if s["kind"] == "graphic":
                frame = graphic_fns[i](local).copy()
            else:
                src = next(decoders[i], None)
                frame = src.copy() if src is not None else (last if last is not None else np.zeros((H, W, 3), np.uint8))
                frame = (frame.astype(np.float32) * _bottom_shade()).astype(np.uint8)
                if s.get("tag"):
                    p = P.ease_out(P.clamp((local - 0.3) / 0.45))
                    if p > 0.02:
                        img = Image.fromarray(frame)
                        d = ImageDraw.Draw(img)
                        f = P.font(54, "bold")
                        tw = d.textlength(str(s["tag"]).upper(), font=f)
                        x0, y0 = 90, 90 - (1 - p) * 24
                        d.rounded_rectangle((x0, y0, x0 + tw + 70, y0 + 92), 46, fill=tagbase.acc)
                        d.text((x0 + 35, y0 + 46), str(s["tag"]).upper(), font=f, fill=tagbase.bg, anchor="lm")
                        frame = np.asarray(img).copy()
            last = frame
            if wst and wst[0] - 0.05 <= t < speech + 0.1:
                wi = max(k for k, v in enumerate(wst) if v <= t + 0.05)
                ci = max(k for k, (first, _) in enumerate(c0) if first <= wi)
                first, lays = c0[ci]
                _blend_caption(frame, lays[wi - first], alpha=P.clamp((t - wst[first] + 0.05) / 0.1))
            proc.stdin.write(np.ascontiguousarray(frame).tobytes())
    finally:
        proc.stdin.close()
        proc.wait()
        for g in decoders.values():
            g.close()
    if proc.returncode != 0:
        raise RuntimeError("ffmpeg beat encode failed")
    tmp.replace(out)
    return str(out)


# ------------------------------------------------------------------ audio
def build_audio(script, voices, work: Path, config: dict, durations: list[float], sec_starts: list[float]):
    import soundfile as sf

    from reel_generator import audio_mix

    sr = 24000
    parts = []
    k = 0
    for sec in script["sections"]:
        for _ in sec["beats"]:
            wav, speech = voices[k]
            x, _sr = sf.read(str(wav), dtype="float32")
            total = int(round(durations[k] * sr))
            buf = np.zeros(total, np.float32)
            buf[:min(len(x), total)] = x[:total]
            parts.append(buf)
            k += 1
    voice = np.concatenate(parts)
    peak = float(np.abs(voice).max()) or 1.0
    voice = voice * (0.9 / peak)
    vpath = work / "voice_all.wav"
    sf.write(str(vpath), voice, sr)
    total = len(voice) / sr
    sfx = work / "sfx_silence.wav"
    sf.write(str(sfx), np.zeros(int(total * 44100), np.float32), 44100)

    music = _music_bed(work, sec_starts, total, config)
    master = work / "master.wav"
    audio_mix.mix_master(vpath, sfx, music, total, master)
    return master, total


def _music_bed(work: Path, sec_starts: list[float], total: float, config: dict):
    """Music only where it helps: the cold open, a short bridge around each chapter change, and the ending."""
    mdir = Path(config["pipeline"].get("music_dir", "assets/music"))
    tracks = sorted([p for p in mdir.glob("*") if p.suffix.lower() in (".mp3", ".wav", ".m4a")]) if mdir.exists() else []
    if not tracks:
        return None
    sr = 44100
    raw = work / "music_raw.wav"
    subprocess.run([broll._ffmpeg(), "-y", "-loglevel", "error", "-stream_loop", "-1", "-i", str(tracks[0]), "-t", f"{total:.2f}",
                    "-ar", str(sr), "-ac", "1", str(raw)], check=True)
    import soundfile as sf
    x, _ = sf.read(str(raw), dtype="float32")
    t = np.arange(len(x)) / sr
    env = np.zeros(len(x), np.float32)
    env[t < sec_starts[1] if len(sec_starts) > 1 else t < 25] = 1.0          # cold open
    for s0 in sec_starts[1:-1]:                                               # chapter bridges
        env[(t > s0 - 2.0) & (t < s0 + 2.5)] = 0.85
    env[t > (sec_starts[-1] if sec_starts else total) - 1.0] = 1.0            # ending
    k = int(sr * 1.4)                                                         # smooth the edges
    env = np.convolve(env, np.ones(k, np.float32) / k, mode="same")
    out = work / "music_bed.wav"
    sf.write(str(out), x * env, sr)
    return out


# ------------------------------------------------------------------ orchestration
def render(script_path: Path, config: dict, run_dir: Path, log=print, workers: int = 3, limit: int = 0) -> Path:
    script = json.loads(Path(script_path).read_text(encoding="utf-8"))
    if limit:                                            # smoke test: first N beats only
        left = limit
        for sec in script["sections"]:
            sec["beats"] = sec["beats"][:left]
            left -= len(sec["beats"])
        script["sections"] = [s for s in script["sections"] if s["beats"]]
    work = run_dir / "work"
    (work / "beats").mkdir(parents=True, exist_ok=True)
    palette = config["visual_style"]["palette"]
    seed = 11

    log("[1/5] directing shots")
    plan = direct(script, work, log)
    log("[2/5] narration")
    voices = make_voice(script, config, work, log)

    flat = [(si, b) for si, sec in enumerate(script["sections"]) for b in sec["beats"]]
    sec_last = {}
    for gi, (si, _) in enumerate(flat):
        sec_last[si] = gi
    durations = []
    for gi, (si, b) in enumerate(flat):
        pause = PAUSE_SECTION if gi == sec_last[si] else PAUSE_BEAT
        durations.append(math.ceil((voices[gi][1] + pause) * FPS) / FPS)
    durations[-1] += 1.2

    log("[2b/5] word timing")
    wst_all = [word_starts(voices[gi][0], b["text"], voices[gi][1]) for gi, (_, b) in enumerate(flat)]
    log("[3/5] footage + beats")
    used: set = set()
    jobs, chap = [], 0
    for gi, (si, b) in enumerate(flat):
        shots_plan = plan.get(str(gi)) or []
        is_first = gi == 0 or flat[gi - 1][0] != si
        if is_first and si > 0:
            chap += 1
            shots_plan = [{"kind": "graphic", "template": "chapter",
                           "params": {"number": chap, "title": script["sections"][si]["title"]}}] + shots_plan[:2]
        key = hashlib.md5(json.dumps([RENDER_V, b["text"], shots_plan, durations[gi]], sort_keys=True).encode()).hexdigest()[:10]
        out = work / "beats" / f"b{gi:04d}_{key}.mp4"
        jobs.append({"out": str(out), "palette": palette, "frames": round(durations[gi] * FPS), "text": b["text"],
                     "speech": voices[gi][1], "wstarts": wst_all[gi], "shots": None, "plan": shots_plan, "gi": gi, "dur": durations[gi]})

    def prep(j):
        if not Path(j["out"]).exists():
            j["shots"] = resolve_shots(j["plan"], j["dur"], j["gi"], work, used, seed, log, j["text"])
        return j["gi"]

    with ThreadPoolExecutor(max_workers=4) as ex:               # footage fetch + vet is network/LLM bound
        for n, _ in enumerate(ex.map(prep, jobs)):
            if n % 10 == 0:
                log(f"  prepared {n + 1}/{len(jobs)}")
    todo = [j for j in jobs if not Path(j["out"]).exists()]
    log(f"  rendering {len(todo)} beats ({workers} workers)")
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for i, _ in enumerate(ex.map(render_beat, todo)):
            if i % 5 == 0:
                log(f"  beat {i + 1}/{len(todo)}")

    log("[4/5] audio")
    sec_starts, acc, prev = [], 0.0, None
    for gi, (si, _) in enumerate(flat):
        if si != prev:
            sec_starts.append(acc)
            prev = si
        acc += durations[gi]
    master, total = build_audio(script, voices, work, config, durations, sec_starts)

    log("[5/5] assemble")
    lst = work / "concat.txt"
    lst.write_text("\n".join(f"file '{Path(j['out']).resolve().as_posix()}'" for j in jobs), encoding="utf-8")
    final = run_dir / "final.mp4"
    subprocess.run([broll._ffmpeg(), "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(master),
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    "-movflags", "+faststart", str(final)], check=True)
    write_youtube(script, sec_starts, run_dir)
    if not limit:
        try:
            from reel_generator import lf_thumb
            lf_thumb.make_thumbnails(script, palette, run_dir, log)
        except Exception as exc:
            log(f"  thumbnail step failed: {str(exc)[:100]}")
    log(f"done: {final} ({total / 60:.1f} min)")
    return final


def _ts(sec: float) -> str:
    m, s = divmod(int(sec), 60)
    return f"{m}:{s:02d}"


def write_youtube(script: dict, sec_starts: list[float], run_dir: Path):
    # Authenticity rules (Math_visual_generator/videos/AUTHENTICITY.md): named first chapter, first-person disclosure.
    first = script["sections"][0].get("title", "") if script.get("sections") else ""
    first = script["title"] if first.lower() in ("", "intro", "cold open") else first
    chapters = [f"0:00 {first}"] + [f"{_ts(s)} {sec['title']}" for s, sec in zip(sec_starts[1:], script["sections"][1:])]
    sources = [f"- {s['source']}: {s['url']}" for s in script.get("sources", []) if s.get("url")][:15]
    desc = (f"{script['promise']}\n\nCHAPTERS\n" + "\n".join(chapters) +
            "\n\nSOURCES\n" + "\n".join(sources) +
            "\n\nHOW THIS VIDEO WAS MADE\n"
            "• My part: I choose the topic, check every claim against the sources above, review and approve the script, "
            "and review every scene before it goes out.\n"
            "• Visuals: stock footage from Pexels, with the titles and charts made by me. No AI-generated images or video.\n"
            "• Where AI helps: drafting the script and assisting with production, all reviewed by me. The narration is a synthetic voice.")
    (run_dir / "youtube.json").write_text(json.dumps({
        "title": script["title"], "title_options": script.get("title_options"), "thumbnail": script.get("thumbnail"),
        "description": desc, "altered_or_synthetic_content": False,
        "note": "Set 'Altered or synthetic content' = No (see Math_visual_generator/videos/AUTHENTICITY.md)."},
        indent=1, ensure_ascii=False), encoding="utf-8")
