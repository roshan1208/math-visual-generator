#!/usr/bin/env python
"""Reel_generator — one entry point, idea in, finished short out.

    python reel.py                       process every pending folder in videos\
    python reel.py "why ai cant draw"    make one video for this idea
    python reel.py --script s.json       render a pre-written script
    python reel.py --dry-run             keyless placeholder test of the pipeline
    python reel.py --publish             also upload to YouTube after assembly

Production defaults: live mode, script written by Claude Code (your existing
sign-in, no API key), Kokoro voiceover, Manim animations + bespoke scenes,
Pexels photos when PEXELS_API_KEY is set.
"""
import argparse
import copy
from pathlib import Path

import yaml
from dotenv import load_dotenv

from reel_generator import assemble, captions, publish, script_gen, thumbnail, visuals, voice
from reel_generator.assemble import MUSIC_EXTENSIONS


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Generate finished 9:16 shorts for YouTube/Instagram.")
    parser.add_argument("idea", nargs="?",
                        help="One-line video idea; omit to process the videos\\ queue.")
    parser.add_argument("--script", help="Render this script.json instead of generating one.")
    parser.add_argument("--publish", action="store_true",
                        help="Upload to YouTube after assembly (needs YOUTUBE_CLIENT_SECRET_FILE).")
    parser.add_argument("--dry-run", action="store_true",
                        help="Keyless placeholder run for testing the pipeline.")
    parser.add_argument("--config", default="config.yaml")
    return parser


def apply_script_style(config: dict, script) -> dict:
    """Fold the script's per-video style (accent colors, narrator, pace) into
    a config copy so it flows through animations, captions, and voice."""
    cfg = copy.deepcopy(config)
    style = getattr(script, "style", None)
    if style is None:
        return cfg
    palette = cfg["visual_style"].setdefault("palette", {})
    if style.accent_primary:
        palette["primary"] = style.accent_primary
        cfg["captions"]["highlight_color"] = style.accent_primary
    if style.accent_secondary:
        palette["secondary"] = style.accent_secondary
    if style.voice_id:
        if style.voice_id.startswith(("en-", "af_", "bf_")):
            cfg["voice"]["voice_id"] = style.voice_id
        else:
            print(f"style: ignoring non-female voice {style.voice_id!r} (channel identity)")
    if style.speaking_rate:
        cfg["voice"]["speaking_rate"] = style.speaking_rate
    print(f"style: accents {palette.get('primary')}/{palette.get('secondary')}, "
          f"voice {cfg['voice']['voice_id']} @ {cfg['voice']['speaking_rate']}")
    return cfg


def produce_video(script, run_id: str, config: dict, do_publish: bool) -> Path:
    """voice -> captions -> visuals -> assemble -> social caption."""
    config = apply_script_style(config, script)
    output_dir = config["pipeline"]["output_dir"]
    print(f"[1/6] script:   {script_gen.script_path(run_id, output_dir)}")

    voice_path = voice.generate_voiceover(script, config, run_id)
    print(f"[2/6] voice:    {voice_path}")

    captions_path = captions.generate_captions(script, voice_path, config, run_id)
    print(f"[3/6] captions: {captions_path}")

    visuals_dir = visuals.generate_visuals(script, config, run_id)
    print(f"[4/6] visuals:  {visuals_dir}")

    final_path = assemble.assemble_video(
        script, voice_path, captions_path, visuals_dir, config, run_id
    )
    print(f"[5/6] video:    {final_path}")

    caption_txt = publish.write_social_caption(script, run_id, config)
    print(f"[6/6] captions for YouTube/Instagram: {caption_txt}")

    try:
        print(f"      thumbnail: {thumbnail.generate_thumbnail(script, final_path, config, run_id)}")
    except Exception as exc:  # cover image is optional; never fail the video over it
        print(f"      thumbnail skipped: {exc}")

    if do_publish:
        url = publish.publish_video(final_path, script, config)
        if url:
            print(f"published: {url}")
    return final_path


def process_queue(queue_dir: str, config: dict, do_publish: bool) -> None:
    """Drop-folder workflow: every subfolder of videos\\ is one job. Folder
    name = the idea (idea.txt overrides; script.json takes full control). A
    music file inside the folder becomes that video's soundtrack. Jobs with a
    final.mp4 are skipped; one failure never kills the batch."""
    queue = Path(queue_dir)
    queue.mkdir(exist_ok=True)
    jobs = [d for d in sorted(queue.iterdir()) if d.is_dir()]
    if not jobs:
        print(f"queue is empty — create a folder inside {queue}\\ named after your "
              "video idea (optionally drop a music file in it) and re-run")
        return

    for job in jobs:
        if (job / "final.mp4").exists():
            print(f"skip (already done): {job.name}")
            continue
        print(f"\n=== {job.name} ===")

        job_config = copy.deepcopy(config)
        job_config["pipeline"]["output_dir"] = str(queue)
        if any(p.suffix.lower() in MUSIC_EXTENSIONS for p in job.iterdir() if p.is_file()):
            job_config["pipeline"]["music_dir"] = str(job)

        try:
            if (job / "script.json").exists():
                script = script_gen.load_script(job / "script.json")
            else:
                idea_file = job / "idea.txt"
                idea = (idea_file.read_text(encoding="utf-8").strip()
                        if idea_file.exists() else job.name)
                print(f"writing script with Claude Code for idea: {idea}")
                script, _ = script_gen.generate_script_from_idea(
                    idea, job_config, run_id=job.name
                )
            produce_video(script, job.name, job_config, do_publish)
        except Exception as exc:
            print(f"FAILED {job.name}: {exc} — continuing with next job")


def main() -> None:
    args = build_parser().parse_args()

    load_dotenv(".env")
    config = yaml.safe_load(Path(args.config).read_text(encoding="utf-8"))
    config["pipeline"]["mode"] = "dry-run" if args.dry_run else "live"
    output_dir = config["pipeline"]["output_dir"]
    print(f"mode: {config['pipeline']['mode']}")

    if args.idea:
        print(f"writing script with Claude Code for idea: {args.idea}")
        script, run_id = script_gen.generate_script_from_idea(args.idea, config)
        produce_video(script, run_id, config, args.publish)
    elif args.script:
        script = script_gen.load_script(args.script)
        run_id = script_gen.slugify(script.title)
        script_gen.save_script(script, run_id, output_dir)
        produce_video(script, run_id, config, args.publish)
    elif args.dry_run:
        script, run_id = script_gen.generate_script(config)
        produce_video(script, run_id, config, args.publish)
    else:
        process_queue("videos", config, args.publish)


if __name__ == "__main__":
    main()
