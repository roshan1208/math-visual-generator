import subprocess, numpy as np, imageio_ffmpeg, sys
sys.stdout.reconfigure(encoding="utf-8")
FF=imageio_ffmpeg.get_ffmpeg_exe(); SR=22050
x=np.frombuffer(subprocess.run([FF,"-v","quiet","-i","Vibe Tracks - Golden.mp3","-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout,np.float32)
hop=128; fps=SR/hop
fr=np.array([np.sum(x[i:i+hop]**2) for i in range(0,len(x)-hop,hop)])
on=np.maximum(np.diff(np.log(fr+1e-7)),0)
best=None
for bpm in np.arange(126,132,0.02):
    p=60/bpm*fps
    for ph in np.arange(0,p,0.5):
        idx=(ph+np.arange(0,(len(on)-ph)/p)*p).astype(int); s=on[idx].mean()
        if best is None or s>best[0]: best=(s,bpm,ph/fps)
_,bpm,ph=best; beat=60/bpm; bar=4*beat
print(f"bpm {bpm:.2f} beat {beat:.4f}s bar {bar:.4f}s first-beat phase {ph:.3f}s")
# per-bar energy (try 4 downbeat phases, pick one where 8-bar phrase changes are sharpest)
def bar_rms(off):
    n=int((len(x)/SR-off)/bar)
    return np.array([np.sqrt(np.mean(x[int((off+k*bar)*SR):int((off+(k+1)*bar)*SR)]**2)) for k in range(n)])
for d in range(4):
    off=ph+d*beat
    r=bar_rms(off); db=20*np.log10(r/r.max())
    jumps=np.abs(np.diff(db))
    print(f"downbeat cand {d}: off {off:.3f}s, sum top jumps {np.sort(jumps)[-8:].sum():.1f}")
off=ph+2*beat
while off-bar>0: off-=bar
r=bar_rms(off); db=20*np.log10(r/r.max())
lowband=[]
print(f"\nbar grid offset {off:.3f}s")
for k,v in enumerate(db):
    t=off+k*bar
    mark=" <== change" if k>0 and abs(v-db[k-1])>3 else ""
    print(f"bar {k:3d} t={t:7.3f}s {v:6.1f} dB {'#'*int(max(0,30+v))}{mark}")
