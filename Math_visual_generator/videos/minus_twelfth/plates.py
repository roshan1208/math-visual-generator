"""Render the 3D road 'plate' stills the 2D split screen shows (road section, from "But"): build/plate_clear.png (no fog,
= the fog shot's last frame) and build/plate_fog.png (exp fog, N = 8). python videos/minus_twelfth/plates.py [width]"""
import json, os, subprocess, sys
from pathlib import Path
CORE = Path(__file__).resolve().parents[2] / "core"
sys.path.insert(0, str(CORE))
from shot3d import NODE, THREE
vd = Path(__file__).resolve().parent
w = int(sys.argv[1]) if len(sys.argv) > 1 else 3840
h = round(w * 9 / 16)
env = dict(os.environ, PATH=str(NODE) + ";" + os.environ.get("PATH", ""), NODE_OPTIONS="--use-system-ca")
npx = str(NODE / "npx.cmd")
tmp = vd / "build" / "plates_tmp"; tmp.mkdir(parents=True, exist_ok=True)
subprocess.run([npx, "remotion", "bundle", "src/index.ts", "--out-dir", str(tmp / "bundle"), "--log=error"], cwd=THREE, env=env, check=True)
pal = json.loads((vd / "script.json").read_text(encoding="utf-8")).get("style", {}).get("palette", {})
for name, N in (("clear", 0), ("fog", 8)):
    pf = tmp / f"{name}.json"
    pf.write_text(json.dumps({"mode": "plate", "N": N, "shape": "exp", "dur": 1, "fps": 30, "width": w, "height": h,
                              "palette": pal, "words": [], "sections": {}}), encoding="utf-8")
    out = vd / "build" / f"plate_{name}.png"
    subprocess.run([npx, "remotion", "still", str(tmp / "bundle"), "minus-twelfth-road", str(out), f"--props={pf}", "--frame=0",
                    "--gl=angle", "--timeout=180000", "--log=error"], cwd=THREE, env=env, check=True)
    print("->", out)
