"""Cari kedipan: frame yang beda dari kedua tetangganya padahal tetangganya mirip. python scripts/qc_kedip.py"""
import subprocess,glob,numpy as np
from concurrent.futures import ThreadPoolExecutor as T
def c(f):
    b=subprocess.run(['ffmpeg','-v','error','-threads','1','-i',f,'-vf','scale=90:160:flags=area','-f','rawvideo','-pix_fmt','gray','-'],capture_output=True).stdout
    a=np.frombuffer(b,np.uint8).reshape(-1,160,90).astype(np.float32); d=np.abs(np.diff(a,axis=0)).mean((1,2)); e=np.abs(a[2:]-a[:-2]).mean((1,2)); k=np.minimum(d[:-1],d[1:])-e; i=int(k.argmax())
    return f[-7:-4],len(a),round(float(k[i]),2),i+2,round(float(d.max()),1),int(d.argmax())+2,int((d<.005).sum()),round(float(a.mean()),0)
R=list(T(3).map(c,sorted(glob.glob('renders/baru/*.mp4'))))
print('KEDIP (>0.4):',[r for r in R if r[2]>.4]); print('LONCAT (>4):',[(r[0],r[4],r[5]) for r in R if r[4]>4]); print('DIAM >20 frame:',[(r[0],r[6],r[1]) for r in R if r[6]>20]); print('GELAP <20:',[(r[0],r[7]) for r in R if r[7]<20])
