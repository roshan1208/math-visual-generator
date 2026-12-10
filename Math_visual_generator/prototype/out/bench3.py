import time, sys
sys.path.insert(0, ".")
from manim import *
def T(label, f):
    t=time.perf_counter(); f(); print(f"{label:34s} {(time.perf_counter()-t)*1000:8.1f} ms", flush=True)
for i in range(3): T(f"before import {i}", lambda: Text(f"n = {i}{time.time()}", font="Consolas", font_size=54))
import euler_scene as E
for i in range(3): T(f"after import {i}", lambda: Text(f"n = {i}{time.time()}", font="Consolas", font_size=54))
s=E.Euler(); s.plane=s.make_plane(); w=s.walk_snapshot(2000)
for i in range(3): T(f"after scene {i}", lambda: Text(f"n = {i}{time.time()}", font="Consolas", font_size=54))
