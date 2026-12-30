"""Samakan suara Jule, Asep, Abel dengan narasi tanpa menggeser waktu: python scripts/suara_tokoh.py
Asal = Assets/tahun-baru-beringin/vo/voice_over_sebelum_eq.mp3 (cadangan VO final). Hasil -> voice over.mp3 (isi file diganti di tempat supaya sambungan ke library tetap).
Per kalimat: buang gemuruh, EQ halus menuju warna narasi (dibatasi), kompresi lembut, hangat (saturasi tipis), keras disamakan. Nada dasar tiap tokoh tidak diubah."""
import subprocess,sys,wave,numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from suara_ukur import *
P=Path(__file__).resolve().parents[1]; V=Path(r"D:\Anim\Assets\tahun-baru-beringin\vo"); ASAL=V/"voice_over_sebelum_eq.mp3"; TUJUAN=P/"voice over.mp3"
if not ASAL.exists(): ASAL.write_bytes(TUJUAN.read_bytes())
x=baca(str(ASAL)); y=x.copy(); fn,Pn=spek(x,NARASI)
C=np.array([80,125,200,315,500,800,1250,2000,3150,5000,8000,12500.]); BN=np.array([300]*12)
def warna(P): M=P.mean(0); v=np.array([10*np.log10(M[(fn>=c/1.26)&(fn<c*1.26)].mean()+1e-15) for c in C]); return v-10*np.log10(M[(fn>150)&(fn<6000)].mean())
W=warna(Pn); keras=lufs(x,NARASI)
def eq(s,g,hp):
    n=len(s)+SR; F=np.fft.rfft(s,n); f=np.fft.rfftfreq(n,1/SR); G=10**(np.interp(np.log(np.maximum(f,20)),np.log(C),g)/20); G*=1/np.sqrt(1+(hp/np.maximum(f,1))**8); return np.fft.irfft(F*G,n)[:len(s)]
def tekan(s,amb,rasio=2.6,atk=.006,rel=.11):
    B=64; e=np.sqrt((np.pad(s,(0,-len(s)%B)).reshape(-1,B)**2).mean(1)+1e-12); d=20*np.log10(e); t=np.maximum(0,d-amb)*(1/rasio-1); o=np.zeros_like(t); g=0.
    a1,a2=np.exp(-B/SR/atk),np.exp(-B/SR/rel)
    for i,v in enumerate(t): g=(a1 if v<g else a2)*g+(1-(a1 if v<g else a2))*v; o[i]=g
    return s*10**(np.interp(np.arange(len(s)),(np.arange(len(o))+.5)*B,o)/20)
for T,seg in TOKOH.items():
    _,Q=spek(x,seg); rata=warna(Q)
    for a,b in seg:
        i,j=int((a-.05)*SR),int((b+.05)*SR); s=x[i:j]; _,q=spek(x,[(a,b)]); nd=nada(x,[(a,b)])
        g=(W-(.35*rata+.65*warna(q)))*.75; naik=np.where(C<nd*.9,0,np.where(C>9000,5,8.))      # di bawah nada dasar tidak ada suara asli, jadi tidak diangkat
        g=np.clip(g,-9,naik); g=np.convolve(np.pad(g,1,mode="edge"),[.2,.6,.2],"valid"); hp=max(70,min(130,nd*.45)); r=eq(s,g,hp)
        r*=10**((keras-20*np.log10(np.sqrt(np.mean(r**2))))/20); r=tekan(r,keras+1)
        bdy=eq(r,np.interp(np.log(C),np.log([80,180,420,900,12500]),[-30,0,0,-18,-40]),hp); r=r+.35*np.tanh(2.2*bdy)/2.2*1.0                     # badan suara 180-420 Hz + harmonik hangat
        r=.8*r+.2*np.tanh(2.*r)/2.; k=10**((keras-20*np.log10(np.sqrt(np.mean(r**2))))/20); r*=k; r=np.where(np.abs(r)>.8,np.sign(r)*(.8+.17*np.tanh((np.abs(r)-.8)/.17)),r)
        w=np.ones(len(s)); m=int(.04*SR); w[:m]=np.sin(np.linspace(0,np.pi/2,m))**2; w[-m:]=w[:m][::-1]; y[i:j]=y[i:j]*(1-w)+r*w
tmp=P/"timing/_vo.wav"
with wave.open(str(tmp),"wb") as h: h.setnchannels(1);h.setsampwidth(2);h.setframerate(SR);h.writeframes((np.clip(y,-1,1)*32767).astype("<i2").tobytes())
o=P/"timing/_vo.mp3"; subprocess.run(["ffmpeg","-v","error","-y","-i",str(tmp),"-c:a","libmp3lame","-b:a","192k",str(o)],check=True); TUJUAN.write_bytes(o.read_bytes()); z=baca(str(TUJUAN)); tmp.unlink(); o.unlink()
u=np.ones(len(x),bool)
for seg in TOKOH.values():
    for a,b in seg: u[int((a-.1)*SR):int((b+.1)*SR)]=False
n=min(len(x),len(z)); print("panjang",len(x)/SR,len(z)/SR,"| narasi berubah maks",round(float(np.abs(y-x)[u].max()),6),"| puncak",round(float(np.abs(z).max()),3))
