"""python topics.py ["niche"] -> output/topics.json + ranked table"""
import json
import sys
from pathlib import Path

from reel_generator import longform

niche = sys.argv[1] if len(sys.argv) > 1 else "surprising psychology, science, technology and AI explainers"
rows = longform.scout_topics(niche, 10)
Path("output").mkdir(exist_ok=True)
Path("output/topics.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
for i, r in enumerate(rows, 1):
    s = r.get("scores", {})
    print(f"{i}. {r['topic']}  [{r.get('ad_safety')}, sources {r.get('sources')}, N{s.get('novelty')} D{s.get('demand')} S{s.get('storytelling')}]")
    print(f"   hook: {r.get('hook')}\n   angle: {r.get('our_angle')}\n   vs: {', '.join(r.get('competition', []))[:150]}")
