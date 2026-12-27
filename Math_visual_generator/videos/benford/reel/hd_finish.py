"""benford reel HD is rendered supersampled (reel.json remotion_flags scale=2 -> 2160x3840, VISUAL_CARD 7) for the glass edges, coin rims, plate numbers and type. This downsamples it (lanczos) to build/silent_hd.mp4 at 1080x1920 with the same pixel
format and colour tags as Remotion wrote (mux.py does the range/matrix conversion, as for every reel), keeping the 2x
file as silent_hd_2x.mp4, before core/reel/mux.py hd."""
import subprocess, sys
from pathlib import Path
B = Path(__file__).parent / 'build'
sys.path.insert(0, str(Path(__file__).parents[3] / 'core'))
from reel.checks import FF, probe  # noqa: E402
src, big = B / 'silent_hd.mp4', B / 'silent_hd_2x.mp4'
if probe(src)['w'] == 2160:
    src.replace(big)
subprocess.run([FF, '-v', 'error', '-y', '-i', str(big), '-vf',
                'scale=1080:1920:flags=lanczos+accurate_rnd+full_chroma_int',
                '-c:v', 'libx264', '-crf', '12', '-preset', 'slow', '-an', str(src)], check=True)
print(probe(src))
