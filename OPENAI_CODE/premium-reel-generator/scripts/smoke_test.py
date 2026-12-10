#!/usr/bin/env python3
"""Run a small, network-free, end-to-end renderer/QC smoke test."""
from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import tempfile

import yaml


def _smoke_script() -> dict:
    return {
        "title": "How autocomplete predicts your next word",
        "video_format": "concept-explainer",
        "hook_text": "Your phone predicts the next word before you finish typing.",
        "scenes": [
            {
                "beat": "hook",
                "narration_text": "Your phone predicts the next word before you finish typing.",
                "visual_prompt": "A phone keyboard rapidly ranking three possible next words.",
                "duration_seconds": 4.0,
                "animation": None,
                "hero_scene": None,
                "photo_query": None,
            },
            {
                "beat": "analogy",
                "narration_text": "Think of it like a tiny odds board.",
                "visual_prompt": "A clean odds board inside a smartphone interface.",
                "duration_seconds": 4.0,
                "animation": None,
                "hero_scene": None,
                "photo_query": None,
            },
            {
                "beat": "mechanism",
                "narration_text": "It compares patterns learned from enormous amounts of text.",
                "visual_prompt": "Text fragments flow into a simple pattern engine.",
                "duration_seconds": 4.0,
                "animation": None,
                "hero_scene": None,
                "photo_query": None,
            },
            {
                "beat": "reveal",
                "narration_text": "The highest probability wins, then the ranking starts again.",
                "visual_prompt": "Three probability bars reorder and the winner lights up.",
                "duration_seconds": 4.0,
                "animation": None,
                "hero_scene": None,
                "photo_query": None,
            },
            {
                "beat": "cta",
                "narration_text": "Follow for more technology explained without the jargon.",
                "visual_prompt": "A premium follow card with a concise series promise.",
                "duration_seconds": 4.0,
                "animation": None,
                "hero_scene": None,
                "photo_query": None,
            },
        ],
        "claims": [],
        "youtube_title": "How Autocomplete Predicts Your Next Word",
        "youtube_description": (
            "A simple visual explanation of next-word prediction in modern keyboards."
        ),
        "hashtags": ["#AI", "#Technology", "#Explained"],
        "style": {
            "accent_primary": "#00E5FF",
            "accent_secondary": "#7B2FFF",
            "voice_id": "af_heart",
            "speaking_rate": 1.05,
        },
    }


def _smoke_config(root: Path, output_root: Path) -> dict:
    config = yaml.safe_load((root / "config.yaml").read_text(encoding="utf-8"))
    config["visual_style"]["resolution"] = [270, 480]
    config["video"].update(
        {
            "resolution": [270, 480],
            "duration_seconds": [20, 22],
            "scene_duration_seconds": [2, 4.5],
            "fps": 12,
            "bitrate": "650k",
            "preset": "ultrafast",
        }
    )
    config["editorial"].update(
        {
            "target_duration_seconds": [20.0, 22.0],
            "max_scene_seconds": 4.0,
            "max_hook_seconds": 4.0,
            "max_total_words": 70,
            "max_scene_words": 12,
            "max_hook_words": 11,
        }
    )
    config["captions"].update(
        {
            "font_size": 28,
            "min_font_size": 18,
            "active_word_scale": 1.10,
            "max_words_per_line": 4,
        }
    )
    config["qc"].update(
        {
            "minimum_video_bitrate_mbps": 0.05,
            "duration_tolerance_seconds": 0.15,
        }
    )
    config["pipeline"].update(
        {
            "output_dir": str(output_root / "output"),
            "music_dir": str(output_root / "no_music"),
            "queue_dir": str(output_root / "queue"),
            "keep_intermediates": False,
        }
    )
    return config


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    with tempfile.TemporaryDirectory(prefix="reel-smoke-") as temporary:
        workspace = Path(temporary)
        config_path = workspace / "config.yaml"
        script_path = workspace / "script.json"
        config_path.write_text(
            yaml.safe_dump(_smoke_config(root, workspace), sort_keys=False),
            encoding="utf-8",
        )
        script_path.write_text(json.dumps(_smoke_script(), indent=2), encoding="utf-8")

        command = [
            sys.executable,
            str(root / "reel.py"),
            "--dry-run",
            "--script",
            str(script_path),
            "--config",
            str(config_path),
        ]
        result = subprocess.run(command, cwd=root, text=True, capture_output=True, check=False)
        if result.returncode != 0:
            print(result.stdout)
            print(result.stderr, file=sys.stderr)
            raise SystemExit(result.returncode)

        run_dir = workspace / "output" / "how-autocomplete-predicts-your-next-word"
        report = json.loads((run_dir / "qc_report.json").read_text(encoding="utf-8"))
        final = run_dir / "final.mp4"
        if report.get("status") != "pass" or not final.is_file() or final.stat().st_size == 0:
            raise RuntimeError("smoke render did not produce a QC-passed final.mp4")
        media = report["media"]
        if (media.get("width"), media.get("height"), media.get("duration_seconds")) != (
            270,
            480,
            20.0,
        ):
            raise RuntimeError(f"unexpected smoke media report: {media}")
        print(
            "End-to-end smoke test passed: "
            f"{media['width']}x{media['height']} @ {media['fps']} fps, "
            f"{media['duration_seconds']:.3f}s, A/V delta "
            f"{abs(media['audio_duration_seconds'] - media['video_duration_seconds']):.3f}s."
        )


if __name__ == "__main__":
    main()
