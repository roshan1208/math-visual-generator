import json, numpy as np
from PIL import Image, ImageDraw
d=json.load(open('knot_frames.json')); m=d['marks']; F=d['frames']
keys=['start','tight','loose','lifted','slid','down','open']
W=400; img=Image.new('RGB',(W*len(keys),W),'white'); dr=ImageDraw.Draw(img)
for c,k in enumerate(keys):
    X=np.array(F[m[k]]); sc=W/ (max(14, np.ptp(X[:,0])+2))
    cx=X[:,0].mean(); cy=X[:,1].mean()
    order=np.argsort(X[:-1,2]+X[1:,2])
    for i in order:
        p=[(c*W+W/2+(X[j,0]-cx)*sc, W/2-(X[j,1]-cy)*sc) for j in (i,i+1)]
        z=X[i,2]; g=int(np.clip(128+60*z,0,255))
        col=(0,200,0) if X[i,3]>0.1 else (g,60,255-g)
        dr.line(p,fill=(0,0,0),width=11); dr.line(p,fill=col,width=7)
    dr.text((c*W+10,10),k,fill='black')
img.save('knot_check.png')
