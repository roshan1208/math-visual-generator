"""Knife-cut onsets of the trend clip's sound (timing only). Thin wrapper over core/reel/onsets.py with the
settings used here.   python onsets.py build/trend/trend.wav
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "core"))
from reel.onsets import detect  # noqa: E402

if __name__ == "__main__":
    detect(sys.argv[1], lo=2500, hi=12000, thresh=6, min_gap=0.06)
