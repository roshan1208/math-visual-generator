from __future__ import annotations

import shutil
from pathlib import Path

from studio_engine.config import StudioConfig
from studio_engine.pipeline import run_pipeline


def main() -> int:
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        print("SKIP: ffmpeg/ffprobe unavailable")
        return 0
    root=Path("test_output/v4-smoke")
    if root.exists():
        shutil.rmtree(root)
    cfg=StudioConfig(mode="preview",output_dir=str(root))
    cfg.video.width=270; cfg.video.height=480; cfg.video.fps=12
    cfg.video.contact_sheet_samples=6; cfg.video.video_bitrate="2M"
    cfg.quality.minimum_caption_font_px=28
    cfg.claude.enabled=False; cfg.music.mode="procedural"
    result=run_pipeline(
        "Why AI can sound certain and still be wrong",cfg,target_seconds=20,
        dry_run=True,use_claude=False,skip_final_review=True,
    )
    assert result.final_video.exists() and result.final_video.stat().st_size>10000
    assert result.qc_report.exists() and result.contact_sheet.exists()
    print(result.final_video)
    return 0


if __name__=="__main__":
    raise SystemExit(main())
