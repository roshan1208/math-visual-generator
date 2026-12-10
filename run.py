#!/usr/bin/env python
"""CLI entry point for the YouTube Shorts pipeline.

Usage:
    python run.py --mode live --idea "why AI makes things up"
    python run.py --mode live --queue          # process every folder in videos/
    python run.py --mode dry-run
    python run.py --mode live --publish
"""
import argparse
import copy
from pathlib import Path

import yaml
from dotenv import load_dotenv

from pipeline import assemble, captions, publish, script_gen, thumbnail, visuals, voice
from pipeline.assemble import MUSIC_EXTENSIONS


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Generate (and optionally publish) a YouTube Short.")
    parser.add_argument(
        "--config",
        default="config.yaml",
        help="Path to the config file (default: config.yaml)",
    )
    parser.add_argument(
        "--mode",
        choices=["dry-run", "live"],
        default=None,
        help="Override pipeline.mode from the config file.",
    )
    parser.add_argument(
        "--publish",
        action="store_true",
        help="Upload the finished short to YouTube after assembly.",
    )
    parser.add_argument(
        "--script",
        help="Path to an existing script.json to render, instead of generating one.",
    )
    parser.add_argument(
        "--idea",
        help="One-line video idea; the script is written by Claude Code (no API key "
        'needed). Example: --idea "why AI makes things up"',
    )
    parser.add_argument(
        "--queue",
        nargs="?",
        const="videos",
        default=None,
        metavar="DIR",
        help="Process every pending video folder in DIR (default: videos/). Each "
        "subfolder's name is the idea; drop an optional music file inside it; all "
        "artifacts render into that same folder. Folders with a final.mp4 are skipped.",
    )
    return parser


def apply_script_style(config: dict, script) -> dict:
    """Fold the script's per-video style (accent colors, narrator) into a
    config copy so it flows through animations, captions, and voice."""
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
    """Run voice -> captions -> visuals -> assemble -> social caption for an
    already-saved script. Returns the final video path."""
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
    """Drop-folder workflow: every subfolder of queue_dir is one video job.
    Folder name = the idea (or idea.txt inside overrides it). A music file in
    the folder becomes that video's soundtrack. All artifacts land in the
    same folder. Jobs that already have final.mp4 are skipped."""
    queue = Path(queue_dir)
    queue.mkdir(exist_ok=True)
    jobs = [d for d in sorted(queue.iterdir()) if d.is_dir()]
    if not jobs:
        print(f"queue is empty — create a folder inside {queue}/ named after your "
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
    parser = build_parser()
    args = parser.parse_args()

    load_dotenv()
    config = yaml.safe_load(Path(args.config).read_text(encoding="utf-8"))
    if args.mode:
        config["pipeline"]["mode"] = args.mode
    output_dir = config["pipeline"]["output_dir"]
    print(f"mode: {config['pipeline']['mode']}")

    if args.queue:
        process_queue(args.queue, config, args.publish)
        return

    if args.idea:
        print(f"writing script with Claude Code for idea: {args.idea}")
        script, run_id = script_gen.generate_script_from_idea(args.idea, config)
    elif args.script:
        script = script_gen.load_script(args.script)
        run_id = script_gen.slugify(script.title)
        script_gen.save_script(script, run_id, output_dir)
    else:
        script, run_id = script_gen.generate_script(config)

    produce_video(script, run_id, config, args.publish)


if __name__ == "__main__":
    main()
