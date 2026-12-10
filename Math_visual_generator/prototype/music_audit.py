"""Audit candidate tracks: tempo, key, energy map, punch, voice-band clash."""
import glob, subprocess, sys, os
import numpy as np, imageio_ffmpeg
sys.stdout.reconfigure(encoding="utf-8")
FF = imageio_ffmpeg.get_ffmpeg_exe(); SR = 22050
NAMES = "C C# D D# E F F# G G# A A# B".split()
MAJ = np.array([6.35,2.23,3.48,2.33,4.38,4.09,2.52,5.19,2.39,3.66,2.29,2.88])
MIN = np.array([6.33,2.68,3.52,5.38,2.60,3.53,2.54,4.75,3.98,2.69,3.34,3.17])

def load(f):
    raw = subprocess.run([FF,"-v","quiet","-i",f,"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout
    return np.frombuffer(raw, np.float32)

def tempo(x):
    hop=256; fr=np.array([np.sum(x[i:i+hop]**2) for i in range(0,len(x)-hop,hop)])
    on=np.maximum(np.diff(np.log(fr+1e-7)),0); on=on-on.mean(); fps=SR/hop
    seg=on[:int(90*fps)]
    ac=np.correlate(seg,seg,"full")[len(seg)-1:]; ac/=ac[0]
    lags=np.arange(1,len(ac)); bpm=60*fps/lags
    m=(bpm>=70)&(bpm<=160)
    i=np.argmax(ac[1:][m]); b=bpm[m][i]; strength=ac[1:][m][i]
    return b, strength

def key(x):
    N=8192; ch=np.zeros(12); f=np.fft.rfftfreq(N,1/SR); m=(f>60)&(f<2000)
    pc=((np.round(12*np.log2(f[m]/440))+9)%12).astype(int); w=np.hanning(N)
    for i in range(0,len(x)-N,N): np.add.at(ch,pc,np.abs(np.fft.rfft(x[i:i+N]*w))[m])
    r=[(np.corrcoef(ch,np.roll(MAJ,k))[0,1],NAMES[k]+" maj") for k in range(12)]+[(np.corrcoef(ch,np.roll(MIN,k))[0,1],NAMES[k]+" min") for k in range(12)]
    return max(r)[1]

def bands(x):
    N=4096; w=np.hanning(N); f=np.fft.rfftfreq(N,1/SR); acc=np.zeros(len(f))
    for i in range(0,len(x)-N,N*4): acc+=np.abs(np.fft.rfft(x[i:i+N]*w))**2
    tot=acc.sum()
    return acc[f<150].sum()/tot, acc[(f>=1000)&(f<4000)].sum()/tot

for f in sorted(glob.glob("*.mp3")):
    x=load(f); sec=len(x)//SR
    rms=np.array([np.sqrt(np.mean(x[i*SR:(i+1)*SR]**2)) for i in range(sec)])
    q=(rms/rms.max()*9).astype(int)
    b,s=tempo(x); low,pres=bands(x)
    # dynamic range of the arrangement: quiet parts vs loud parts
    dyn=20*np.log10(np.percentile(rms,90)/max(np.percentile(rms,10),1e-6))
    print(f"\n{f}  {sec//60}:{sec%60:02d}  ~{b:.0f} BPM (beat clarity {s:.2f})  key {key(x)}")
    print(f"  bass<150Hz {low:.0%}  voice-presence 1-4kHz {pres:.1%}  arrangement range {dyn:.1f} dB")
    for st in range(0,sec,60): print(f"  {st:3d}s "+"".join(map(str,q[st:st+60])))
