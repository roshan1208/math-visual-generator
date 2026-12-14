"""Single frames of a video's 3D shots, for layout iteration without a full render.

    python core/still3d.py videos/<name> out.png <shot#> t1 t2 ... [--w 1280]

t are video times (s) inside shot #<shot#> of script.json "shots3d". Props are built exactly as shot3d.py
builds them (same narration words and sections), the project is bundled once, and the frames are tiled 3 wide.
"""
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from shot3d import NODE, THREE, when  # noqa: E402


def main():
    a = sys.argv[1:]
    w = 1280
    if "--w" in a:
        i = a.index("--w"); w = int(a[i + 1]); del a[i:i + 2]
    vd, out, k, ts = Path(a[0]).resolve(), Path(a[1]).resolve(), int(a[2]), [float(x) for x in a[3:]]
    script = json.loads((vd / "script.json").read_text(encoding="utf-8"))
    narr = json.loads((vd / "build" / "narration.json").read_text(encoding="utf-8"))
    s = script["shots3d"][k]
    t0, t1 = when(s["start"], narr), when(s["end"], narr)
    h, fps = round(w * 9 / 16), 30
    words = [{"w": x["text"], "t": round(x["start"] - t0, 3), "end": round(x["end"] - t0, 3), "section": p["id"]}
             for p in narr["phrases"] for x in p["words"] if t0 - 1 <= x["start"] <= t1 + 1]
    props = dict(s.get("props", {}), dur=round(t1 - t0, 4), fps=fps, width=w, height=h,
                 palette=script.get("style", {}).get("palette", {}), words=words,
                 sections={p["id"]: round(p["start"] - t0, 3) for p in narr["phrases"]})
    tmp = vd / "build" / "still3d" / f"s{k}_{__import__('os').getpid()}"
    tmp.mkdir(parents=True, exist_ok=True)
    pf = tmp / "props.json"
    pf.write_text(json.dumps(props), encoding="utf-8")
    env = dict(__import__("os").environ, PATH=str(NODE) + ";" + __import__("os").environ.get("PATH", ""), NODE_OPTIONS="--use-system-ca")
    npx = str(NODE / "npx.cmd")
    subprocess.run([npx, "remotion", "bundle", "src/index.ts", "--out-dir", str(tmp / "bundle"), "--log=error"], cwd=THREE, env=env, check=True)
    comp = s["comp"].replace("_", "-")
    pngs = []
    for t in ts:
        f = max(0, min(round((t - t0) * fps), round((t1 - t0) * fps) - 1))
        p = tmp / f"f_{t:07.2f}.png"
        subprocess.run([npx, "remotion", "still", str(tmp / "bundle"), comp, str(p), f"--props={pf}", f"--frame={f}",
                        "--gl=angle", "--log=error"], cwd=THREE, env=env, check=True)
        pngs.append((t, p))
    from PIL import Image, ImageDraw
    cols = min(3, len(pngs)); rows = -(-len(pngs) // cols)
    sheet = Image.new("RGB", (cols * w, rows * h))
    for i, (t, p) in enumerate(pngs):
        im = Image.open(p).convert("RGB")
        ImageDraw.Draw(im).text((8, 6), f"{t:.2f}", fill=(255, 210, 0))
        sheet.paste(im, ((i % cols) * w, (i // cols) * h))
    sheet.save(out)
    print(f"shot {k} {s['comp']} {t0:.2f}-{t1:.2f}s -> {out}")


if __name__ == "__main__":
    main()
