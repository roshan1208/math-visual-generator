import time, sys
sys.path.insert(0, ".")
from manim import *
config.pixel_width, config.pixel_height = 854, 480
import euler_scene as E
from euler_math import endpoint
s = E.Euler()
s.plane = s.make_plane()
cam = s.camera
def T(label, f, reps=3):
    t=time.perf_counter()
    for _ in range(reps): r=f()
    print(f"{label:40s} {(time.perf_counter()-t)/reps*1000:8.1f} ms"); return r
for n in (8, 64, 400, 2000):
    w = T(f"walk_snapshot({n}) build", lambda: s.walk_snapshot(n))
    T(f"walk_snapshot({n}) draw", lambda: (cam.reset(), cam.capture_mobjects([w])))
c = T("convergence_curve build", lambda: s.convergence_curve(2000))
T("convergence_curve draw", lambda: (cam.reset(), cam.capture_mobjects([c])))
T("mono new text", lambda: E.Text(f"n = {time.time()}", font="Consolas", font_size=54))
d = s.dust()
T("dust draw", lambda: (cam.reset(), cam.capture_mobjects([d])))
T("plane draw", lambda: (cam.reset(), cam.capture_mobjects([s.plane])))
