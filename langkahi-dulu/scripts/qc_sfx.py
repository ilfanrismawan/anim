"""Cek SFX: hening di INNAMAA/Arab, awal bunyi, dan kenyaringan terhadap VO. python scripts/qc_sfx.py"""
import subprocess, sys
import numpy as np
sys.path.insert(0, 'scripts')
import buat_sfx as B
from kit import SR
m = lambda p: np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-af','pan=mono|c0=c0','-f','f32le','-ar',str(SR),'-'],capture_output=True).stdout,'<f4').astype(float)
v, x = m('vo.mp3'), m('postproduction/capcut_handoff/sfx_semua_langkahidulu.wav'); n=min(len(v),len(x)); v,x=v[:n],x[:n]
db=lambda q:20*np.log10(max(1e-6,np.sqrt(np.mean(q**2))))
S=lambda a,b:slice(int(a*SR),int(b*SR))
print('hening',[(a,b,round(db(x[S(a+.02,b-.02)]),1)) for a,b in B.SENYAP], '| puncak VO+SFX',round(np.abs(v+x).max(),2),'| rms VO',round(db(v[np.abs(v)>1e-3]),1))
W=.25; ker=[]
for t in np.arange(0,n/SR-W,W):
    a,b=db(v[S(t,t+W)]),db(x[S(t,t+W)])
    if a>-35 and b>a-3: ker.append((round(float(t),2),round(b-a,1)))
print('SFX menyaingi VO (beda < 3 dB):',ker)
tl=[]; C=sorted(B.CUE,key=lambda c:c[0])
for t,k,nm,y,d in C:
    e=np.abs(y); i=np.argmax(e>.3*e.max())/SR
    if i>.12 and not nm.startswith(('jangkrik','angin','dengung','panci','motor','arwah','sekop_diayun')): tl.append((round(float(t),2),nm,round(float(i),2)))
print('awal bunyi telat >0.12:',tl)
seen={}
for t,k,nm,y,d in C:
    if nm in seen: continue
    f=np.fft.rfftfreq(len(y),1/SR); p=np.abs(np.fft.rfft(y))**2; seen[nm]=(round(float(t),2),round(len(y)/SR,2),int((f*p).sum()/p.sum()),round(db(x[S(t,min(t+len(y)/SR,n/SR))]),1))
print('nama: (dtk, panjang, pusat frekuensi Hz, dB di trek)'); [print(' ',a,b) for a,b in seen.items()]
