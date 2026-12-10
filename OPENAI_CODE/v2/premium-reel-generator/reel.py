from __future__ import annotations

import argparse
import sys
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass

# The pipeline echoes model-written text (research advisories, QC blockers, review
# notes) which routinely contains characters outside the Windows console's cp1252
# default. Without this a stray minus sign or dash aborts a finished run.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

from studio_engine.config import load_config
from studio_engine.doctor import doctor
from studio_engine.labs import visual_lab, voice_lab
from studio_engine.pipeline import run_pipeline
from studio_engine.utils import PipelineError, QualityGateError


def build_parser() -> argparse.ArgumentParser:
    parser=argparse.ArgumentParser(
        description="Premium shot-level vertical reel production pipeline",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("topic",nargs="?",help="Topic or editorial premise for the reel")
    parser.add_argument("--config",default=None,help="Path to studio YAML configuration")
    parser.add_argument("--mode",choices=["studio","preview"],default=None,help="Studio fails closed; preview permits diagnostic fallbacks")
    parser.add_argument("--target-seconds",type=float,default=36.0,help="Desired spoken duration")
    parser.add_argument("--doctor",action="store_true",help="Check system, voice, Claude, music, and asset readiness")
    parser.add_argument("--dry-run",action="store_true",help="Run the full offline diagnostic renderer without Claude or external services")
    parser.add_argument("--plan-only",action="store_true",help="Generate story, measured voice, music map, and edit plan without rendering")
    parser.add_argument("--no-claude",action="store_true",help="Disable Claude; allowed for preview/testing, not recommended for studio")
    parser.add_argument("--skip-final-review",action="store_true",help="Skip final Claude visual review; storyboard review still runs")
    parser.add_argument("--visual-lab",action="store_true",help="Generate a contact sheet of the compositional motion system")
    parser.add_argument("--visual-lab-clips",action="store_true",help="Also render short proxy clips for the visual lab")
    parser.add_argument("--voice-lab",action="store_true",help="Render all emotional voice profiles for listening review")
    return parser


def main() -> int:
    args=build_parser().parse_args()
    mode="preview" if args.dry_run else args.mode
    config=load_config(args.config,mode=mode)
    if args.no_claude and config.studio_mode:
        print("WARNING: Claude is disabled. Studio quality gates may reject the run.",file=sys.stderr)
    if args.doctor:
        return doctor(config)
    if args.visual_lab or args.visual_lab_clips:
        path=visual_lab(Path("visual_lab"),config,render_clips=args.visual_lab_clips)
        print(f"Visual lab: {path.resolve()}")
        return 0
    if args.voice_lab:
        path=voice_lab(Path("voice_lab"),config)
        print(f"Voice lab: {path.resolve()}")
        return 0
    topic=args.topic or ("Why AI can sound certain and still be wrong" if args.dry_run else None)
    if not topic:
        print("A topic is required unless --doctor, --visual-lab, or --voice-lab is used.",file=sys.stderr)
        return 2
    try:
        result=run_pipeline(
            topic,config,target_seconds=args.target_seconds,dry_run=args.dry_run,
            use_claude=not args.no_claude,plan_only=args.plan_only,
            skip_final_review=args.skip_final_review,
        )
    except QualityGateError as exc:
        print(f"BLOCKED BY STUDIO QUALITY GATE: {exc}",file=sys.stderr)
        return 3
    except PipelineError as exc:
        print(f"PIPELINE ERROR: {exc}",file=sys.stderr)
        return 4
    print(f"Output directory: {result.output_dir.resolve()}")
    print(f"Final video:      {result.final_video.resolve()}")
    print(f"QC report:        {result.qc_report.resolve()}")
    print(f"Contact sheet:    {result.contact_sheet.resolve()}")
    print(f"Studio QC:        {'PASS' if result.passed else 'BLOCKED'}")
    return 0


if __name__=="__main__":
    raise SystemExit(main())
