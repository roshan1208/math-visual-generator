"""Render the slice_einstein picture (silent) via the kit (core/reel/render.py, settings in reel.json).
   python render.py peek 0 9 24.3 ...   |   overview [fps]   |   draft   |   hd
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "core"))
from reel import render  # noqa: E402

if __name__ == "__main__":
    sys.argv = [sys.argv[0], str(Path(__file__).parent), *sys.argv[1:]]
    render.main()
