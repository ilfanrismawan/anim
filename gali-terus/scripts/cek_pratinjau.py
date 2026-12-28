"""Cek tiap MP4 pratinjau: jumlah frame, durasi, ada suara, lebih baru dari scene; ukur frame beku/loncat gambar."""
import json, subprocess, numpy as np; from pathlib import Path; from concurrent.futures import ThreadPoolExecutor
R = Path(__file__).resolve().parents[1]; P = json.loads((R/"shot_plan.json").read_text(encoding="utf-8"))["shots"]
def cek(d):
    p = R/"qa/pratinjau"/f"{d['id']}.mp4"; e = []
    if not p.exists(): return d["id"], ["tidak ada"], ""
    if p.stat().st_mtime < (R/"scenes"/f"shot_{d['id']}.blend").stat().st_mtime: e.append("lebih lama dari scene")
    v = np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",str(p),"-vf","scale=90:160,format=gray","-f","rawvideo","-"],capture_output=True).stdout,np.uint8).reshape(-1,160,90).astype(float)
    a = np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",str(p),"-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout,np.int16).astype(float)
    n = len(range(1,d["frames"]+1,2)); 
    if len(v)!=n: e.append(f"frame {len(v)}/{n}")
    if abs(len(a)/16000-d["frames"]/60)>.08: e.append(f"suara {len(a)/16000:.2f} dtk")
    if len(a)==0 or np.sqrt((a**2).mean())<50: e.append("hening")
    if v.mean((1,2)).min()<4: e.append("frame hitam")
    q = np.abs(np.diff(v,axis=0)).mean((1,2)); k=int(q.argmax()); return d["id"], e, f"beda maks {q.max():.1f} @ {d['awal_shot']+(k+1)/30:.2f} dtk, median {np.median(q):.2f}, beku {int((q<.02).sum())}/{len(q)}"
with ThreadPoolExecutor(4) as x:
    H = list(x.map(cek, P))
for h in H: print(h[0], h[1] or "OK", h[2])
print("LOLOS", sum(not h[1] for h in H), "/", len(H), "frame", sum(d["frames"] for d in P))
