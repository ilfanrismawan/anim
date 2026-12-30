import subprocess, numpy as np
b=subprocess.run(["ffmpeg","-v","error","-i","vo.mp3","-f","f32le","-"],capture_output=True).stdout
a=np.frombuffer(b,np.float32); sr=44100
def u(t):
    x=a[int((t-.02)*sr):int((t+.02)*sr)]; r=20*np.log10(np.sqrt((x*x).mean())+1e-6); x=x-x.mean(); c=np.correlate(x,x,"full")[len(x)-1:]; lo,hi=int(sr/450),int(sr/80); k=lo+np.argmax(c[lo:hi]); return f"{t:.2f}:{r:.0f}/{sr/k if c[k]>.4*c[0] else 0:.0f}"
for p,q in ((22.6,23.6),(28.4,29.4),(34.3,35.3)): print(" ".join(u(t) for t in np.arange(p,q,.02)))
