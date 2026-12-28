"""python scripts/pindai.py S06 S07 ...   cari frame pratinjau yang rusak (hitam, berkabut, atau hilang) di qa/video"""
import re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


def ukur(p):
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-vf", "scale=16:28,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    m = sum(b) / max(1, len(b))
    return p.name, m, (sum((x - m) ** 2 for x in b) / max(1, len(b))) ** .5


buruk = 0
for s in sys.argv[1:]:
    P = sorted(Path("qa/video").glob(f"{s}_*.png")); f = [int(re.search(r"_(\d+)", p.name)[1]) for p in P]
    hilang = [x for x in range(1, (f or [1])[-1], 4) if x not in f]
    with ThreadPoolExecutor(3) as ex: rusak = [n for n, m, d in ex.map(ukur, P) if m < 20 or d < 14]
    buruk += len(hilang) + len(rusak); print(s, len(P), "frame, terakhir", f[-1] if f else None, "hilang", hilang, "rusak", rusak)
print("BERSIH" if not buruk else f"RUSAK {buruk}")
