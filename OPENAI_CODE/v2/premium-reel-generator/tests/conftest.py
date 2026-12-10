from __future__ import annotations

from pathlib import Path

import pytest

from reel_generator.config import load_config


@pytest.fixture
def config(tmp_path: Path) -> dict:
    cfg = load_config(Path(__file__).parents[1] / "config.yaml")
    cfg["pipeline"]["mode"] = "dry-run"
    cfg["pipeline"]["output_dir"] = str(tmp_path / "output")
    cfg["pipeline"]["music_dir"] = str(tmp_path / "music")
    cfg["pipeline"]["queue_dir"] = str(tmp_path / "videos")
    cfg["captions"]["alignment_provider"] = "none"
    cfg["qc"]["fail_pipeline_on_blocking"] = False
    return cfg
