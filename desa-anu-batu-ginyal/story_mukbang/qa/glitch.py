import subprocess,numpy as np,sys
W,H=135,240
r=subprocess.run(["ffmpeg","-nostdin","-v","error","-framerate","60","-start_number","1","-i","renders/png/f%04d.png","-vf",f"scale={W}:{H}:flags=area","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
a=np.frombuffer(r,np.uint8).reshape(-1,H,W,3).astype(np.float32); n=len(a); print("frame",n)
def blok(d):  # rata2 per blok 15x15, ambil terbesar: peka pada cacat lokal
    d=d.max(-1); return d.reshape(16,15,9,15).mean((1,3)).max()
cuts=[round(b*60/168*60)+1 for b in (6,15,21,27,30,33)]
s=np.zeros(n+1)
for f in range(1,n+1):
    p=f-1; pre=[x for x in(f-2,f-1) if x>=1]; 
    seg=lambda x:sum(x>=c for c in cuts)
    if f>1 and f<n and seg(f-1)==seg(f)==seg(f+1): s[f]=blok(np.abs(a[p]-(a[p-1]+a[p+1])/2))
    elif f>2 and seg(f-1)==seg(f)==seg(f-2): s[f]=blok(np.abs(a[p]-(2*a[p-1]-a[p-2])))
    elif f<n-1: s[f]=blok(np.abs(a[p]-(2*a[p+1]-a[p+2])))
med=np.array([np.median(s[max(1,f-6):f+7]) for f in range(n+1)])
c=[(f,round(float(s[f]),1),round(float(med[f]),1)) for f in range(1,n+1) if s[f]>9 and s[f]>1.35*max(s[max(1,f-3)],s[min(n,f+3)]) and s[f]>1.25*med[f]]
print("cut",cuts); print(len(c),c)
