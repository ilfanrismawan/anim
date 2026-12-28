"""10 potongan per shot dari pratinjau -> qa/lembar_gerak_N.png; cetak lonjakan gambar antar frame."""
import subprocess, numpy as np
from concurrent.futures import ThreadPoolExecutor as X
from pathlib import Path
from PIL import Image, ImageDraw
Q = Path(__file__).resolve().parents[1]/"qa"; w, h = 100, 178
def baca(p):
    b = subprocess.run(["ffmpeg","-v","error","-i",str(p),"-vf",f"scale={w}:{h}","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout; return np.frombuffer(b,np.uint8).reshape(-1,h,w,3)
P = sorted((Q/"pratinjau").glob("S??.mp4"))
with X(4) as x: A = list(x.map(baca, P))
for k in range(0, len(P), 10):
    S = Image.new("RGB", (2*(10*w+10), 5*(h+4)), "white")
    for i, (p, a) in enumerate(zip(P[k:k+10], A[k:k+10])):
        for j in range(10): S.paste(Image.fromarray(a[round(j*(len(a)-1)/9)]), ((i//5)*(10*w+10)+j*w, (i%5)*(h+4)))
        ImageDraw.Draw(S).text(((i//5)*(10*w+10)+3, (i%5)*(h+4)+2), p.stem, fill="yellow")
    S.save(Q/f"lembar_gerak_{k//10+1}.png")
for p, a in zip(P, A):
    d = np.abs(np.diff(a.astype(int), axis=0)).mean((1,2,3)); print(p.stem, len(a), f"maks {d.max():.1f}@{d.argmax()/30:.2f}s median {np.median(d):.2f}")
