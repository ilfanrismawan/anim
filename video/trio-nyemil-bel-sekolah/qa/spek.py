import subprocess, numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
b=subprocess.run(["ffmpeg","-v","error","-i","vo.mp3","-f","f32le","-"],capture_output=True).stdout
a=np.frombuffer(b,np.float32); sr=44100
def f0(t):
    x=a[int((t-.02)*sr):int((t+.02)*sr)]; x=x-x.mean(); c=np.correlate(x,x,"full")[len(x)-1:]; lo,hi=int(sr/450),int(sr/80); k=lo+np.argmax(c[lo:hi]); return sr/k if c[k]>.45*c[0] and c[0]>.05 else np.nan
fig,ax=plt.subplots(6,1,figsize=(17,19))
for i,(p,q,n) in enumerate(((22.4,23.7,"gehu HITUT bunyinyah"),(28.3,29.6,"bank BEKOKnyah"),(34.6,35.9,"hirup BEKOK abel"))):
    s=a[int(p*sr):int(q*sr)]; t=np.linspace(p,q,len(s)); ax[2*i].plot(t,s,lw=.4); ax[2*i].set_xlim(p,q); ax[2*i].set_title(n); ax[2*i].set_xticks(np.arange(p,q,.05)); ax[2*i].grid(alpha=.4)
    ax2=ax[2*i].twinx(); T=np.arange(p+.02,q-.02,.01); ax2.plot(T,[f0(x) for x in T],"r.",ms=4); ax2.set_ylim(60,450)
    ax[2*i+1].specgram(s,512,sr,noverlap=440,xextent=(p,q),vmin=-120,cmap="magma"); ax[2*i+1].set_ylim(0,7000); ax[2*i+1].set_xticks(np.arange(p,q,.05))
plt.tight_layout(); plt.savefig("qa/spek.png",dpi=75)
