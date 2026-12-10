import time, sys
sys.path.insert(0, ".")
from manim import *
config.pixel_width, config.pixel_height = 854, 480
import euler_scene as E
from euler_math import endpoint
s = E.Euler(); s.plane = s.make_plane(); cam = s.camera
def T(label, f, reps=3):
    t=time.perf_counter()
    for _ in range(reps): r=f()
    print(f"{label:34s} {(time.perf_counter()-t)/reps*1000:8.1f} ms", flush=True); return r
for n in (8, 64, 400, 2000):
    w = T(f"walk({n}) build", lambda: s.walk_snapshot(n))
    T(f"walk({n}) draw", lambda: (cam.reset(), cam.capture_mobjects([w])))
c = T("curve build", lambda: s.convergence_curve(2000))
# glyph check: fan_parity for n=8 matches triangle count
w = s.walk_snapshot(8); print("fan subpaths", len(w[0][0].get_subpaths()), len(w[0][1].get_subpaths()), "spokes", len(w[1][0].get_subpaths()))
cam.reset(); cam.capture_mobjects([s.plane, w, s.convergence_curve(8)])
from PIL import Image; Image.fromarray(cam.pixel_array).save("out/walk8.png")
