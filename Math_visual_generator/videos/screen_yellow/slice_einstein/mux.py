"""Mux picture + sound into the deliverables via the kit (core/reel/mux.py).
   python mux.py draft   build/silent_480p.mp4 + audio_b  ->  build/preview_480p.mp4
   python mux.py hd      build/silent_hd.mp4 + audio_a    ->  slice_einstein_trendsync.mp4  (attach the trend sound in-app)
                         build/silent_hd.mp4 + audio_b    ->  slice_einstein.mp4            (self-contained)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "core"))
from reel.mux import exports  # noqa: E402

if __name__ == "__main__":
    exports(Path(__file__).parent, sys.argv[1], "slice_einstein")
