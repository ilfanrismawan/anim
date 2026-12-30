"""Ukur beda suara tokoh dengan narasi: python scripts/suara_ukur.py <file audio>"""
import subprocess,sys,numpy as np
SR=44100
TOKOH={"ABEL":[(5.72,8.6),(26.75,32.6),(55.85,57.5),(60.1,61.85),(65.93,68.0),(85.95,88.95)],"JULE":[(15.85,17.55),(17.9,19.1),(21.6,23.95),(24.1,26.7),(58.95,60.0),(96.0,97.5),(109.55,111.35)],"ASEP":[(20.45,21.2),(39.0,45.2),(57.55,58.75),(64.25,65.75),(74.45,77.4),(103.95,109.4)]}
NARASI=[(0,5.5),(8.85,15.65),(32.9,38.8),(45.4,54.1),(68.2,74.3),(77.6,85.75),(89.1,95.9),(97.7,103.7),(111.5,116.0),(117.9,126.6)]
OKT=[63,125,250,500,1000,2000,4000,8000,14000]
def baca(f): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True).stdout,np.float32).astype(float)
def spek(x,seg,n=4096):
    P=[];w=np.hanning(n)
    for a,b in seg:
        y=x[int(a*SR):int(b*SR)]; F=[y[i:i+n] for i in range(0,len(y)-n,n//2)]; g=[np.sqrt((q**2).mean()) for q in F]; t=np.percentile(g,40)
        P+=[np.abs(np.fft.rfft(q*w))**2 for q,e in zip(F,g) if e>=t]
    return np.fft.rfftfreq(n,1/SR),np.array(P)
def pita(f,P):
    M=P.mean(0); return np.array([10*np.log10(M[(f>=c/1.41)&(f<c*1.41)].sum()+1e-12) for c in OKT])
def nada(x,seg):
    o=[]
    for a,b in seg:
        for i in range(int(a*SR),int(b*SR)-2048,1024):
            q=x[i:i+2048]-x[i:i+2048].mean()
            if np.sqrt((q**2).mean())<.03: continue
            r=np.correlate(q,q,"full")[2047:]; lo,hi=SR//450,SR//75; k=lo+int(np.argmax(r[lo:hi]))
            if r[k]/r[0]>.55: o.append(SR/k)
    return np.median(o) if o else 0
def lufs(x,seg): return 20*np.log10(np.sqrt(np.mean(np.concatenate([x[int(a*SR):int(b*SR)] for a,b in seg])**2)))
if __name__=="__main__":
    x=baca(sys.argv[1]); f,P=spek(x,NARASI); N=pita(f,P); n0=N-10*np.log10((10**(N/10)).sum()); k=np.sqrt(P.mean(0))
    def lebar(P): c=np.cumsum(P.mean(0)); return f[np.searchsorted(c,c[-1]*.995)]
    print("pita Hz  ",*[f"{c:6d}" for c in OKT],"  rms   nada  99.5%"); print("NARASI   ",*[f"{v:6.1f}" for v in n0],f"{lufs(x,NARASI):6.1f} {nada(x,NARASI):6.0f} {lebar(P):6.0f}")
    for T,seg in TOKOH.items():
        _,Q=spek(x,seg); q=pita(f,Q); q-=10*np.log10((10**(q/10)).sum()); print(f"{T:5} beda",*[f"{v:+6.1f}" for v in q-n0],f"{lufs(x,seg):6.1f} {nada(x,seg):6.0f} {lebar(Q):6.0f}")
        for s in seg:
            _,Q=spek(x,[s]); q=pita(f,Q); q-=10*np.log10((10**(q/10)).sum()); print(f"   {s[0]:6.1f}",*[f"{v:+6.1f}" for v in q-n0],f"{lufs(x,[s]):6.1f} {nada(x,[s]):6.0f}")
