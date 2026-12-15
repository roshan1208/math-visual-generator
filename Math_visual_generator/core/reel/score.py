"""Render a reel's sound from the "sound" block of its shots.json (core/SPEC.md): the cut_layer + bed + master
pattern that every reel's audio.py re-wrote, as data. Values are Python expressions over: the events and ranges
(real, bend0, bend1...), DUR, LONG (DUR + tail), BEAT, BAR, SR, np, every synth voice and every sfx sound.

  "cuts":  {kind: [[sound, gain, pan?], ...], "*": [...]}     placed at each event of that kind ("*" = any other kind;
                                                              t = the event time inside the expressions)
  "bed":   [item, ...] with item =
             {"add": expr}                                    a stereo buffer added as is (drone)
             {"sound": expr, "at": expr, "gain": expr, "pan": expr}   (or "sounds": [[expr, gain, pan?], ...])
             + "every": [from, to, step]  -> vars i, b; "offsets": [[dt, g], ...] -> vars h = b + dt, g; at defaults to h
               "skip": [[a, b], ...] (drop h inside), "avoid_cuts": s (drop h within s of a cut)
             + "each": [...]  -> vars j, n
  "master": {"a_reverb": [secs, wet], "b_reverb": [secs, wet], "a_drive": x, "b_drive": x}
Outputs build/audio_a.wav (cut sounds only: the kit's onset check) and build/audio_b.wav (the mix).
"""
from __future__ import annotations

import numpy as np

from reel import sfx, synth
from reel.synth import SR, buffer, loop_wrap, place, reverb, write


def _ns(vars_: dict) -> dict:
    ns = {k: getattr(synth, k) for k in dir(synth) if not k.startswith("_")}
    ns.update({k: getattr(sfx, k) for k in dir(sfx) if not k.startswith("_")})
    ns.update(np=np, SR=SR, int=int, abs=abs, min=min, max=max, any=any)
    ns.update(vars_)
    return ns


def _e(x, ns):
    # our own spec file, not outside input; names go in globals so comprehensions inside an expression see them
    return eval(x, {"__builtins__": {}, **ns}) if isinstance(x, str) else x


def _place(buf, it, ns, cuts):
    at = it.get("at", "h" if "h" in ns else 0)
    h = _e(at, ns)
    for a, b in it.get("skip", []):
        if a <= h < b:
            return
    if "avoid_cuts" in it and any(abs(h - c) < it["avoid_cuts"] for c in cuts):
        return
    # "sounds": [[sound, gain, pan?], ...] places several per step, in order (keeps a hand-written loop's sum order)
    for row in it.get("sounds", [[it.get("sound"), it.get("gain", 1.0), it.get("pan", 0.0)]]):
        place(buf, _e(row[0], ns), h, _e(row[1], ns), pan=_e(row[2], ns) if len(row) > 2 else 0.0)


def cut_layer(snd, events, ns, long):
    buf = buffer(long)
    for t, kind in events:
        for row in snd["cuts"].get(kind, snd["cuts"].get("*", [])):
            n = dict(ns, t=t)
            place(buf, _e(row[0], n), t, _e(row[1], n), pan=_e(row[2], n) if len(row) > 2 else 0.0)
    return buf


def bed(snd, ns, long, cuts):
    buf = buffer(long)
    for it in snd.get("bed", []):
        if "add" in it:
            buf += _e(it["add"], ns)
        elif "every" in it:
            a, b, step = (_e(x, ns) for x in it["every"])
            for i, base in enumerate(np.arange(a, b, step)):
                for dt, g in it.get("offsets", [[0.0, 1.0]]):
                    _place(buf, it, dict(ns, i=i, b=base, h=base + dt, g=g), cuts)
        elif "each" in it:
            for j, n in enumerate(it["each"]):
                _place(buf, it, dict(ns, j=j, n=n), cuts)
        else:
            _place(buf, it, ns, cuts)
    return buf


def render(spec: dict, out_dir):
    snd, dur = spec["sound"], spec["dur"]
    long = dur + snd.get("tail", 4.0)
    events = [(t, k) for t, k in spec["events"]]
    cuts = [t for t, _ in events]
    beat = 60.0 / spec.get("bpm", 120.0)
    v = {"DUR": dur, "LONG": long, "BEAT": beat, "BAR": 4 * beat, **{k: t for t, k in events}}
    for name, (a, b) in spec.get("ranges", {}).items():
        v[f"{name}0"], v[f"{name}1"] = a, b
    ns = _ns(v)
    m = snd.get("master", {})
    a = cut_layer(snd, events, ns, long)
    b = a + bed(snd, ns, long, cuts)
    if "b_reverb" in m:
        b = reverb(b, secs=m["b_reverb"][0], wet=m["b_reverb"][1])
    if "a_reverb" in m:
        a = reverb(a, secs=m["a_reverb"][0], wet=m["a_reverb"][1])
    write(out_dir / "audio_a.wav", loop_wrap(a, dur), drive=m.get("a_drive", 1.2))
    write(out_dir / "audio_b.wav", loop_wrap(b, dur), drive=m.get("b_drive", 1.2))
