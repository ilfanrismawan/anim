import subprocess,sys,numpy as np
def rd(f): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","1","-ar","48000","-f","f32le","-"],capture_output=True).stdout,np.float32)
a=rd("voice over.mp3")
def spec(x):
    n=len(x)//8192; s=(np.abs(np.fft.rfft(x[:n*8192].reshape(n,8192)*np.hanning(8192),axis=1))**2).mean(0); return s/s.sum()
fr=np.fft.rfftfreq(8192,1/48000); B=[80,150,300,600,1500,3000,5000,8000,12000]; sa=spec(a)
for f in sys.argv[1:]:
    b=rd(f); print(f,"durasi",len(a)/48000,len(b)/48000,"puncak",abs(b).max())
    for t in (5,60,110):
        i=t*48000; w=2**17; X=np.fft.rfft(a[i:i+w]); Y=np.fft.rfft(b[i:i+w]); c=np.fft.irfft(Y*np.conj(X)); k=int(np.argmax(c)); k-= w if k>w/2 else 0; print(" geser detik",t,round(k/48,2),"ms")
    sb=spec(b); print(" ",[f"{l}-{h}: {10*np.log10(sb[(fr>=l)&(fr<h)].sum()/sa[(fr>=l)&(fr<h)].sum()):+.1f}" for l,h in zip(B,B[1:])])
