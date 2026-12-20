"""Look presets (core/looks/<name>.json): palette, light, grade, typography, music style, sound palette, voice, as one
bundle the templates read. Reuse of shots never makes two videos alike because every video takes a look nobody used.

  python core/looks.py list                 every preset, who used it
  python core/looks.py pick                 the unused presets that clash with none of the last 3 registered videos
  python core/looks.py claim <look> <who>   record that <who> (e.g. "monty_hall/reel") uses it; refuses a used one
  python core/looks.py sheet <out.png>      swatch sheet of every preset (palette, type, sound in one line)
New preset: copy one, change at least palette + fonts + sound palette, give it a new name; identity.py check still runs.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

LOOKS = Path(__file__).resolve().parent / "looks"
REGISTRY = LOOKS.parents[1] / "videos" / "identities.json"


def all_looks() -> dict[str, dict]:
    return {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in sorted(LOOKS.glob("*.json"))}


def clashes(look: dict, recent: dict[str, dict]) -> list[str]:
    idn = look["identity"]
    out, last = [], list(recent)[-1:]
    for name, r in recent.items():
        # palette/fonts: not in the last 3 videos; caption style: not the previous video's (identity.py's rules)
        same = [k for k in ("palette", "fonts", "captions") if r.get(k) == idn.get(k) and (k != "captions" or name in last)]
        if same:
            out.append(f"{name}: same {', '.join(same)}")
    return out


def main():
    a = sys.argv[1:]
    looks = all_looks()
    reg = json.loads(REGISTRY.read_text(encoding="utf-8")) if REGISTRY.exists() else {}
    recent = dict(list(reg.items())[-3:])
    if a[0] == "list":
        for k, v in looks.items():
            print(f"{k:14s} {v['identity']['palette']:10s} {v['identity']['fonts']:34s} used by: {', '.join(v.get('used_by', [])) or '-'}")
    elif a[0] == "pick":
        free = [(k, clashes(v, recent)) for k, v in looks.items() if not v.get("used_by")]
        for k, c in free:
            print(f"{'OK   ' if not c else 'CLASH'} {k:14s} {looks[k]['about']}" + (f"  [{'; '.join(c)}]" if c else ""))
        if not any(not c for _, c in free):
            print("No free preset fits: make a new one (copy, change palette + fonts + sound palette).")
    elif a[0] == "claim":
        p = LOOKS / f"{a[1]}.json"
        v = json.loads(p.read_text(encoding="utf-8"))
        if v["used_by"] and a[2] not in v["used_by"]:
            sys.exit(f"{a[1]} is already used by {v.get('used_by', [])}: pick another or make a new preset")
        v["used_by"] = sorted(set(v["used_by"]) | {a[2]})
        p.write_text(json.dumps(v, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"{a[1]} -> {v.get('used_by', [])}")
    elif a[0] == "sheet":
        from PIL import Image, ImageDraw, ImageFont
        W, H = 1200, 150
        img = Image.new("RGB", (W, H * len(looks)), "white")
        d = ImageDraw.Draw(img)
        try:
            f_big, f_small = ImageFont.truetype("seguisb.ttf", 34), ImageFont.truetype("segoeui.ttf", 18)
        except OSError:
            f_big = f_small = ImageFont.load_default()
        for i, (k, v) in enumerate(looks.items()):
            y, pal = i * H, v["palette"]
            d.rectangle([0, y, W, y + H], fill=pal["bg"])
            for j, c in enumerate(("main", "accent", "dim")):
                d.rectangle([W - 330 + j * 105, y + 25, W - 235 + j * 105, y + 120], fill=pal[c], outline="#888")
            d.text((24, y + 18), k.upper(), font=f_big, fill=pal["main"])
            d.text((24, y + 64), f"{v['identity']['fonts']}  ·  {v['identity']['voice']}  ·  light: {v['light']['kind']}",
                   font=f_small, fill=pal["dim"])
            d.text((24, y + 92), f"sound: {v['sound']['bpm']} BPM {v['sound']['key']}; {', '.join(v['sound']['palette'][:4])}",
                   font=f_small, fill=pal["accent"])
            d.text((24, y + 118), "used by: " + (", ".join(v["used_by"]) or "-"), font=f_small, fill=pal["dim"])
        img.save(a[1])
        print("wrote", a[1])


if __name__ == "__main__":
    main()
