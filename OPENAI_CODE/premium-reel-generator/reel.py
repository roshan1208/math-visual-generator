#!/usr/bin/env python3
"""Premium-ready vertical reel pipeline: idea in, reviewed master out."""
from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path

from dotenv import load_dotenv

from reel_generator import assemble, captions, publish, script_gen, visuals, voice
from reel_generator.audio_master import MUSIC_EXTENSIONS
from reel_generator.claude_cli import claude_available
from reel_generator.config import doctor, load_config
from reel_generator.qc import run_qc


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Generate QC-checked 9:16 reels for YouTube and Instagram."
    )
    parser.add_argument(
        "idea",
        nargs="?",
        help="One-line video idea; omit to process the configured queue directory.",
    )
    parser.add_argument("--script", help="Render a validated script.json instead of generating one.")
    parser.add_argument(
        "--publish",
        action="store_true",
        help="Upload after QC. Default privacy is private; non-private releases require approval.json.",
    )
    parser.add_argument(
        "--privacy",
        choices=("private", "unlisted", "public"),
        help="Override publish.privacy_status for this upload.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Run the complete renderer with deterministic local placeholders and no model/API calls.",
    )
    parser.add_argument(
        "--doctor",
        action="store_true",
        help="Check system binaries, Python dependencies and provider readiness, then exit.",
    )
    parser.add_argument(
        "--skip-editorial-pass",
        action="store_true",
        help="Skip Claude's senior-producer review after initial script generation.",
    )
    parser.add_argument(
        "--skip-timing-rewrite",
        action="store_true",
        help="Do not ask Claude to revise narration after the first measured TTS render.",
    )
    parser.add_argument("--config", default="config.yaml", help="Path to the YAML configuration.")
    return parser


def apply_script_style(config: dict, script: script_gen.Script) -> dict:
    """Fold validated per-video style choices into a private config copy."""
    cfg = copy.deepcopy(config)
    style = script.style
    if style is None:
        return cfg
    palette = cfg["visual_style"].setdefault("palette", {})
    if style.accent_primary:
        palette["primary"] = style.accent_primary
        cfg["captions"]["highlight_color"] = style.accent_primary
    if style.accent_secondary:
        palette["secondary"] = style.accent_secondary
    if style.voice_id:
        cfg["voice"]["voice_id"] = style.voice_id
    if style.speaking_rate:
        cfg["voice"]["speaking_rate"] = style.speaking_rate
    print(
        "style: accents "
        f"{palette.get('primary')}/{palette.get('secondary')}, "
        f"voice {cfg['voice']['voice_id']} @ {cfg['voice']['speaking_rate']}"
    )
    return cfg


def produce_video(
    script: script_gen.Script,
    run_id: str,
    config: dict,
    *,
    do_publish: bool,
    privacy_status: str | None,
    allow_timing_rewrite: bool,
) -> Path:
    """Synthesize, align, render, master, QC and optionally upload one reel."""
    working_config = apply_script_style(config, script)
    output_dir = working_config["pipeline"]["output_dir"]
    script_gen.save_script(script, run_id, output_dir)
    print(f"[1/8] script:   {script_gen.script_path(run_id, output_dir)}")

    voice_path = voice.generate_voiceover(script, working_config, run_id)
    print(f"[2/8] voice:    {voice_path}")

    timing = voice.load_voice_timing(run_id, output_dir)
    issues = script_gen.actual_timing_issues(timing, working_config)
    rewrites = 0
    maximum_rewrites = int(working_config.get("claude", {}).get("max_timing_rewrites", 1))
    can_rewrite = (
        working_config["pipeline"]["mode"] == "live"
        and allow_timing_rewrite
        and bool(working_config.get("claude", {}).get("enabled", True))
        and bool(working_config.get("claude", {}).get("timing_rewrite", True))
        and claude_available()
    )
    while issues and can_rewrite and rewrites < maximum_rewrites:
        print("  timing gate: " + "; ".join(issue.message for issue in issues))
        script = script_gen.rewrite_script_for_timing(script, timing, working_config, run_id)
        working_config = apply_script_style(config, script)
        voice_path = voice.generate_voiceover(script, working_config, run_id)
        timing = voice.load_voice_timing(run_id, output_dir)
        issues = script_gen.actual_timing_issues(timing, working_config)
        rewrites += 1

    if issues:
        detail = "; ".join(issue.message for issue in issues)
        if bool(working_config["editorial"].get("fail_on_pacing", True)):
            if not can_rewrite:
                context = " Claude Code was not available for the configured rewrite."
            else:
                context = (
                    f" Exhausted claude.max_timing_rewrites ({maximum_rewrites});"
                    " raise it, relax editorial.max_scene_seconds, or set"
                    " editorial.fail_on_pacing: false to render anyway."
                )
            raise RuntimeError(f"actual-duration editorial gate failed: {detail}.{context}")
        print(f"  editorial warning: {detail}")
    elif rewrites:
        print(f"  timing gate: passed after {rewrites} Claude rewrite(s)")

    captions_path = captions.generate_captions(script, voice_path, working_config, run_id)
    print(f"[3/8] captions: {captions_path}")

    visuals_dir = visuals.generate_visuals(script, working_config, run_id)
    print(f"[4/8] visuals:  {visuals_dir}")

    final_path = assemble.assemble_video(
        script, voice_path, captions_path, visuals_dir, working_config, run_id
    )
    print(f"[5/8] master:   {final_path}")

    social_path = publish.write_social_caption(script, run_id, working_config)
    print(f"[6/8] social:   {social_path}")

    qc_report = run_qc(final_path, script, captions_path, working_config, run_id)
    print(
        f"[7/8] QC:       {qc_report['status'].upper()} "
        f"({qc_report['blocking_failure_count']} blocking, {qc_report['warning_count']} warnings)"
    )

    if do_publish:
        url = publish.publish_video(
            final_path,
            script,
            working_config,
            privacy_status=privacy_status,
        )
        print(f"[8/8] publish:  {url or 'validated dry-run preview'}")
    else:
        print("[8/8] publish:  skipped (master remains local)")
    return final_path


def process_queue(
    config: dict,
    *,
    do_publish: bool,
    privacy_status: str | None,
    use_editorial_pass: bool,
    allow_timing_rewrite: bool,
) -> None:
    """Process every pending job folder without allowing one failure to stop the batch."""
    queue = Path(config["pipeline"].get("queue_dir", "videos"))
    queue.mkdir(parents=True, exist_ok=True)
    jobs = [path for path in sorted(queue.iterdir()) if path.is_dir()]
    if not jobs:
        print(
            f"queue is empty: create a folder inside {queue} named after the idea, "
            "optionally adding idea.txt, script.json and licensed music"
        )
        return

    failures: list[dict[str, str]] = []
    for job in jobs:
        qc_path = job / "qc_report.json"
        if (job / "final.mp4").is_file() and qc_path.is_file():
            try:
                if json.loads(qc_path.read_text(encoding="utf-8")).get("status") == "pass":
                    print(f"skip (finished and QC-passed): {job.name}")
                    continue
            except (OSError, json.JSONDecodeError):
                pass
        print(f"\n=== {job.name} ===")
        job_config = copy.deepcopy(config)
        job_config["pipeline"]["output_dir"] = str(queue)
        if any(
            path.is_file() and path.suffix.lower() in MUSIC_EXTENSIONS
            for path in job.iterdir()
        ):
            job_config["pipeline"]["music_dir"] = str(job)

        try:
            if (job / "script.json").is_file():
                script = script_gen.load_script(job / "script.json")
            elif job_config["pipeline"]["mode"] == "dry-run":
                script, _ = script_gen.generate_script(job_config, run_id=job.name)
            else:
                idea_file = job / "idea.txt"
                idea = (
                    idea_file.read_text(encoding="utf-8").strip()
                    if idea_file.is_file()
                    else job.name
                )
                print(
                    f"writing script with {job_config['model']['script_provider']} for idea: {idea}"
                )
                script, _ = script_gen.generate_script_from_idea(
                    idea,
                    job_config,
                    run_id=job.name,
                    use_editorial_pass=use_editorial_pass,
                )
            produce_video(
                script,
                job.name,
                job_config,
                do_publish=do_publish,
                privacy_status=privacy_status,
                allow_timing_rewrite=allow_timing_rewrite,
            )
        except Exception as exc:
            failures.append({"job": job.name, "error": str(exc)})
            print(f"FAILED {job.name}: {exc} — continuing with the next job")

    if failures:
        report = queue / "batch_failures.json"
        report.write_text(json.dumps(failures, indent=2, ensure_ascii=False), encoding="utf-8")
        raise RuntimeError(f"{len(failures)} queued job(s) failed; see {report}")


def _print_doctor(config: dict) -> None:
    checks = doctor(config)
    for item in checks:
        state = "OK" if item["ok"] else "MISSING"
        requirement = "required" if item["required"] else "optional"
        print(f"{state:7} {item['name']:<18} {requirement:<8} {item['detail']}")
    failed = [item for item in checks if item["required"] and not item["ok"]]
    if failed:
        raise SystemExit(1)


def main() -> None:
    args = build_parser().parse_args()
    load_dotenv(".env")
    config = load_config(args.config)
    config["pipeline"]["mode"] = "dry-run" if args.dry_run else "live"

    if args.doctor:
        _print_doctor(config)
        return

    use_editorial_pass = not args.skip_editorial_pass
    allow_timing_rewrite = not args.skip_timing_rewrite
    output_dir = config["pipeline"]["output_dir"]
    print(f"mode: {config['pipeline']['mode']}")

    if args.script:
        script = script_gen.load_script(args.script)
        run_id = script_gen.slugify(script.title)
        script_gen.save_script(script, run_id, output_dir)
        produce_video(
            script,
            run_id,
            config,
            do_publish=args.publish,
            privacy_status=args.privacy,
            allow_timing_rewrite=allow_timing_rewrite,
        )
    elif args.idea and not args.dry_run:
        print(f"writing script with {config['model']['script_provider']} for idea: {args.idea}")
        script, run_id = script_gen.generate_script_from_idea(
            args.idea,
            config,
            use_editorial_pass=use_editorial_pass,
        )
        produce_video(
            script,
            run_id,
            config,
            do_publish=args.publish,
            privacy_status=args.privacy,
            allow_timing_rewrite=allow_timing_rewrite,
        )
    elif args.dry_run:
        script, run_id = script_gen.generate_script(config)
        produce_video(
            script,
            run_id,
            config,
            do_publish=args.publish,
            privacy_status=args.privacy,
            allow_timing_rewrite=False,
        )
    else:
        process_queue(
            config,
            do_publish=args.publish,
            privacy_status=args.privacy,
            use_editorial_pass=use_editorial_pass,
            allow_timing_rewrite=allow_timing_rewrite,
        )


if __name__ == "__main__":
    main()
