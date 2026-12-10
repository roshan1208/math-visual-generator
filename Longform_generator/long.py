"""Long-form entry point.
  python long.py "topic" --minutes 8          script only (research -> outline -> script -> critic loop)
  python long.py "topic" --minutes 8 --render script then render final.mp4 (16:9)
  python long.py "topic" --render --limit 6   render only the first 6 beats (smoke test)
"""
import argparse
from pathlib import Path


def main():
    import yaml
    from dotenv import load_dotenv

    from reel_generator import lf_render, longform
    from reel_generator.script_gen import slugify

    p = argparse.ArgumentParser()
    p.add_argument("topic")
    p.add_argument("--minutes", type=int, default=8)
    p.add_argument("--render", action="store_true")
    p.add_argument("--limit", type=int, default=0, help="render only the first N beats")
    p.add_argument("--workers", type=int, default=3)
    p.add_argument("--engine", choices=["studio", "pil"], default="studio", help="studio = Remotion premium renderer (v2)")
    p.add_argument("--concurrency", type=int, default=8)
    p.add_argument("--scale", type=float, default=1.0)
    a = p.parse_args()
    load_dotenv(".env")
    longform.configure_llm(yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8")))
    run = Path("output") / slugify(a.topic)
    spath = run / "script.json"
    if not spath.exists():
        s = longform.build_script(a.topic, a.minutes, run)
        print(f"\nscript: {s['title']} ~{s['est_minutes']} min -> {run / 'report.md'}")
    if a.render:
        config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
        target = run if not a.limit else run / f"smoke{a.limit}"
        if a.engine == "studio":
            from reel_generator import lf_studio
            lf_studio.render(spath, config, target, limit=a.limit, concurrency=a.concurrency, scale=a.scale)
        else:
            lf_render.render(spath, config, target, workers=a.workers, limit=a.limit)


if __name__ == "__main__":
    main()
