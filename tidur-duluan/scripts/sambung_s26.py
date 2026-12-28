"""Ganti potongan B S26 (frame 8704-8908, "kaki jalan sendiri ke Garut", revisi 20 Des) di renders/final/S26.mp4.

python scripts/sambung_s26.py
Masukan: renders/final/S26.mp4 (959 frame, 8265-9223) + revisi_s26/renders/final/S26B_kaki.mp4 (205 frame dari Vast.ai).
Hasil lama disimpan ke renders/revisi/S26_lama.mp4. Tidak membuat video gabungan VO/subtitle.
"""
import shutil
import subprocess
from pathlib import Path

A = Path(__file__).resolve().parents[1]
F0, FB, FC, F1 = 8265, 8704, 8909, 9223
lama = A / "renders/revisi/S26_lama.mp4"
baru = A / "revisi_s26/renders/final/S26B_kaki.mp4"
hasil = A / "renders/final/S26.mp4"


def frames(p):
    o = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-show_entries", "stream=width,height,r_frame_rate,nb_read_packets",
                        "-of", "csv=p=0", str(p)], capture_output=True, text=True, check=True).stdout.strip()
    return o


lama.parent.mkdir(parents=True, exist_ok=True)
if not lama.exists():
    shutil.copy2(hasil, lama)
assert frames(lama) == f"1080,1920,60/1,{F1 - F0 + 1}", frames(lama)
assert frames(baru) == f"1080,1920,60/1,{FC - FB}", frames(baru)
a, c = FB - F0, FC - F0
fc = (f"[0:v]trim=start_frame=0:end_frame={a},setpts=PTS-STARTPTS[a];"
      f"[1:v]setpts=PTS-STARTPTS[b];"
      f"[0:v]trim=start_frame={c},setpts=PTS-STARTPTS[c];[a][b][c]concat=n=3:v=1:a=0[v]")
tmp = hasil.with_name("S26_tmp.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(lama), "-i", str(baru), "-filter_complex", fc, "-map", "[v]",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "14", "-r", "60", "-movflags", "+faststart", str(tmp)], check=True)
assert frames(tmp) == f"1080,1920,60/1,{F1 - F0 + 1}", frames(tmp)
tmp.replace(hasil)
print("OK", hasil, frames(hasil))
