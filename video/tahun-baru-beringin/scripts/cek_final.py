"""Cek MP4 final: jumlah frame, ukuran, fps, frame hitam/beku, lalu strip gambar ke qa/akhir/: python scripts/cek_final.py [dari sampai]"""
import json, re, subprocess as sp, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
Q = Path(__file__).resolve().parents[1]; T = json.loads((Q / "postproduction/capcut_handoff/shot_timing.json").read_text(encoding="utf8"))["shots"]; (Q / "qa/akhir").mkdir(exist_ok=True)
def cek(s):
    k, n = s["shot"], s["end_frame"] - s["start_frame"]; f = Q / f"renders/final/{k}.mp4"
    if not f.exists(): return k, "TIDAK ADA"
    i = sp.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height,r_frame_rate,nb_frames", "-of", "csv=p=0", str(f)], capture_output=True, text=True).stdout.strip()
    pilih = "+".join(f"eq(n\\,{x})" for x in (1, n // 4, n // 2, 3 * n // 4, n - 2))
    e = sp.run(["ffmpeg", "-hide_banner", "-y", "-threads", "2", "-i", str(f), "-filter_complex", f"[0]scale=270:-1:flags=fast_bilinear,split[a][b];[a]blackdetect=d=0.03:pix_th=0.06,freezedetect=n=0.0003:d=0.4[x];[b]select={pilih},tile=5x1[y]", "-map", "[x]", "-f", "null", "-", "-map", "[y]", "-frames:v", "1", "-fps_mode", "vfr", str(Q / f"qa/akhir/{k}.png")], capture_output=True, text=True).stderr
    m = [] if i == f"1080,1920,60/1,{n}" else [f"info {i} harus {n}"]
    return k, "; ".join(m + re.findall(r"black_start\S+ black_end\S+|freeze_start: \S+|freeze_duration: \S+|Error.*", e)) or "ok"
with ThreadPoolExecutor(3) as p: R = list(p.map(cek, T[slice(*map(int, sys.argv[1:3]))] if len(sys.argv) > 2 else T))
print("ok:", sum(r[1] == "ok" for r in R), "dari", len(R)); [print(*r) for r in R if r[1] != "ok"]
