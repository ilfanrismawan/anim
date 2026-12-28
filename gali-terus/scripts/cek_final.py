"""Cek MP4 final di renders/baru: jumlah frame, ukuran, fps, frame hitam/beku/kedip. python scripts/cek_final.py -> qa/lembar_final.png"""
import json, re, subprocess, numpy as np
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image
R = Path(__file__).resolve().parents[1]; W, H = 108, 192
plan = {m[1]: int(m[3])-int(m[2])+1 for m in re.finditer(r"^\| (S\d\d)[^|]*\|[^|]*\| (\d+)–(\d+) \|", (R/"storyboard.md").read_text(encoding="utf-8"), re.M)}
def cek(s):
    f = R/f"renders/baru/{s}.mp4"; p = subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=width,height,r_frame_rate","-of","csv=p=0",str(f)],capture_output=True,text=True).stdout.strip()
    raw = subprocess.run(["ffmpeg","-v","error","-i",str(f),"-vf",f"scale={W}:{H}:flags=area","-pix_fmt","rgb24","-f","rawvideo","-"],capture_output=True).stdout
    a = np.frombuffer(raw,np.uint8).reshape(-1,H,W,3).astype(np.int16); d = np.abs(np.diff(a,axis=0)).mean((1,2,3)); t = a.mean((1,2,3)); 
    k = [(i+1, round(float(min(d[i],d[i+1])),1)) for i in range(len(d)-1) if min(d[i],d[i+1]) > 4 and np.abs(a[i+2]-a[i]).mean() < .4*min(d[i],d[i+1])]   # satu frame berbeda lalu kembali
    return s, len(a), p, round(float(t.min()),1), int((d < .002).sum()), round(float(d.max()),1), int(d.argmax())+1, k, a[int(len(a)*.8)].astype(np.uint8)
with ThreadPoolExecutor(3) as ex: H_ = list(ex.map(cek, sorted(plan)))
bad = 0
for s, n, p, t, beku, dm, i, k, _ in H_:
    ok = n == plan[s] and p == "1080,1920,60/1" and t > 5 and not k; bad += not ok
    if not ok or beku > 3 or dm > 12: print(s, "OK" if ok else "SALAH", n, plan[s], p, "gelap", t, "beku", beku, "lompat", dm, "@", i, "kedip", k)
print("LOLOS", len(H_)-bad, "/", len(H_), "frame", sum(h[1] for h in H_))
L = Image.new("RGB", (14*W, 3*H)); [L.paste(Image.fromarray(h[-1]), (j%14*W, j//14*H)) for j, h in enumerate(H_)]; L.save(R/"qa/lembar_final.png")
