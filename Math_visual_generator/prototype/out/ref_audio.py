import subprocess, numpy as np, sys, imageio_ffmpeg
FF=imageio_ffmpeg.get_ffmpeg_exe(); SR=22050
x=np.frombuffer(subprocess.run([FF,"-v","quiet","-i",sys.argv[1],"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout,np.float32)
sec=len(x)//SR
rms=np.array([np.sqrt(np.mean(x[i*SR:(i+1)*SR]**2)) for i in range(sec)])
q=(rms/rms.max()*9).astype(int)
for s in range(0,sec,60): print(f"{s:4d}s", "".join(map(str,q[s:s+60])))
# tempo
hop=256; fr=np.array([np.sum(x[i:i+hop]**2) for i in range(0,len(x)-hop,hop)])
on=np.maximum(np.diff(np.log(fr+1e-7)),0); fps=SR/hop
best=None
for bpm in np.arange(60,180,0.1):
    p=60/bpm*fps
    for ph in np.arange(0,p,2):
        idx=(ph+np.arange(0,(len(on)-ph)/p)*p).astype(int); sc=on[idx].mean()
        if best is None or sc>best[0]: best=(sc,bpm,ph/fps)
print("tempo %.1f bpm, phase %.2fs"%(best[1],best[2]))
# key
N=8192; chroma=np.zeros(12); freqs=np.fft.rfftfreq(N,1/SR); m=(freqs>60)&(freqs<2000)
pc=((np.round(12*np.log2(freqs[m]/440))+9)%12).astype(int); win=np.hanning(N)
for i in range(0,len(x)-N,N): np.add.at(chroma,pc,np.abs(np.fft.rfft(x[i:i+N]*win))[m])
names="C C# D D# E F F# G G# A A# B".split()
maj=np.array([6.35,2.23,3.48,2.33,4.38,4.09,2.52,5.19,2.39,3.66,2.29,2.88]); mnr=np.array([6.33,2.68,3.52,5.38,2.60,3.53,2.54,4.75,3.98,2.69,3.34,3.17])
r=sorted([(np.corrcoef(chroma,np.roll(maj,k))[0,1],names[k]+" major") for k in range(12)]+[(np.corrcoef(chroma,np.roll(mnr,k))[0,1],names[k]+" minor") for k in range(12)],reverse=True)[:3]
print("key", [(n,round(c,2)) for c,n in r])
# speech vs music hint: spectral flux variance & energy in 300-3400 band vs low end
S=np.abs(np.fft.rfft(x[:SR*60]*np.hanning(SR*60)))
f=np.fft.rfftfreq(SR*60,1/SR)
print("bass(<150Hz) share %.2f, voice-band(300-3400) share %.2f"%(S[f<150].sum()/S.sum(), S[(f>300)&(f<3400)].sum()/S.sum()))
