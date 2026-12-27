"""Like core/still3d.py but many shots with one bundle: python core/stills_multi.py <video_dir> <out_dir> '<k>:t1,t2;<k>:t...' [--w 800]"""
import json, os, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from shot3d import NODE, THREE, when
from PIL import Image, ImageDraw
a = sys.argv[1:]; w = 800
if "--w" in a: i = a.index("--w"); w = int(a[i + 1]); del a[i:i + 2]
vd, out, spec = Path(a[0]).resolve(), Path(a[1]).resolve(), a[2]
out.mkdir(parents=True, exist_ok=True)
script = json.loads((vd / "script.json").read_text(encoding="utf-8"))
narr = json.loads((vd / "build" / "narration.json").read_text(encoding="utf-8"))
env = dict(os.environ, PATH=str(NODE) + ";" + os.environ.get("PATH", ""), NODE_OPTIONS="--use-system-ca")
npx = str(NODE / "npx.cmd"); tmp = out / "_b"; tmp.mkdir(exist_ok=True)
subprocess.run([npx, "remotion", "bundle", "src/index.ts", "--out-dir", str(tmp / "bundle"), "--log=error"], cwd=THREE, env=env, check=True)
h, fps = round(w * 9 / 16), 30
for part in spec.split(";"):
    k, ts = part.split(":"); k = int(k); ts = [float(x) for x in ts.split(",")]
    s = script["shots3d"][k]; t0, t1 = when(s["start"], narr), when(s["end"], narr)
    words = [{"w": x["text"], "t": round(x["start"] - t0, 3), "end": round(x["end"] - t0, 3), "section": p["id"]}
             for p in narr["phrases"] for x in p["words"] if t0 - 1 <= x["start"] <= t1 + 1]
    props = dict(s.get("props", {}), dur=round(t1 - t0, 4), fps=fps, width=w, height=h,
                 palette=script.get("style", {}).get("palette", {}), words=words,
                 sections={p["id"]: round(p["start"] - t0, 3) for p in narr["phrases"]})
    pf = tmp / f"props{k}.json"; pf.write_text(json.dumps(props), encoding="utf-8")
    pngs = []
    for t in ts:
        f = max(0, min(round((t - t0) * fps), round((t1 - t0) * fps) - 1)); p = tmp / f"s{k}_{t:07.2f}.png"
        r = subprocess.run([npx, "remotion", "still", str(tmp / "bundle"), s["comp"].replace("_", "-"), str(p), f"--props={pf}", f"--frame={f}",
                            "--gl=angle", "--timeout=120000", "--log=error"], cwd=THREE, env=env, capture_output=True, text=True)
        if r.returncode: print(f"FAIL shot {k} t={t}: {r.stderr[-600:]}"); continue
        pngs.append((t, p))
    if not pngs: continue
    cols = min(3, len(pngs)); rows = -(-len(pngs) // cols)
    sheet = Image.new("RGB", (cols * w, rows * h))
    for i, (t, p) in enumerate(pngs):
        im = Image.open(p).convert("RGB"); ImageDraw.Draw(im).text((8, 6), f"s{k} {t:.2f}", fill=(255, 210, 0))
        sheet.paste(im, ((i % cols) * w, (i // cols) * h))
    sheet.save(out / f"shot{k:02d}.jpg", quality=88); print(f"shot {k} {s['comp']} {t0:.2f}-{t1:.2f} -> shot{k:02d}.jpg", flush=True)
