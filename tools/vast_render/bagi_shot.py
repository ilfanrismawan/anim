"""Bagi shot/segmen beberapa proyek ke beberapa instance secara SEIMBANG (dari PC, di D:\\Anim).

python tools/vast_render/bagi_shot.py --instance 2 [--kecepatan 1,2] proyek[:bobot] ...
  --instance   jumlah instance
  --kecepatan  kecepatan relatif tiap instance (dari baris [UJI OK] / SHOT_DONE), default sama semua
  proyek:bobot bobot berat per frame (mis. tidur-duluan:1.5 kalau scene-nya 1,5x lebih lambat), default 1
Output: satu baris SHOTS="proyek/ID ..." per instance + perkiraan frame, untuk jalankan_vast.sh.

Pelajaran 20 Des 2026: tidur-duluan dibagi "S01-S26 vs S27-S32" (9.223 vs 2.772 frame) padahal instance
kedua 2x lebih cepat, jadi satu instance menganggur dan biaya jalan lebih lama. Jangan bagi dengan tangan.
Jumlah frame: segments.txt (one-shot) / postproduction/shot_timing.json / baca .blend lewat Blender."""
import argparse
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "video"
BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"


def jobs(proj):
    p = ROOT / proj
    seg = p / "segments.txt"
    if seg.exists():
        for b in seg.read_text(encoding="utf-8").splitlines():
            f = b.split()
            if len(f) == 4 and not f[0].startswith("#"):
                yield f[0], int(f[3]) - int(f[2]) + 1
        return
    sd = p / "scenes" if list((p / "scenes").glob("shot_*.blend")) else p / "shots"
    ids = sorted(x.stem[5:] for x in sd.glob("shot_*.blend"))
    t = p / "postproduction/shot_timing.json"
    if t.exists():
        m = {s["shot"]: s["end_frame"] - s["start_frame"] + 1 for s in json.loads(t.read_text(encoding="utf-8")).get("shots", [])}
        if all(i in m for i in ids):
            yield from ((i, m[i]) for i in ids)
            return
    for i in ids:   # cadangan: tanya Blender
        o = subprocess.run([BLENDER, "-b", str(sd / f"shot_{i}.blend"), "--python-expr",
                            "import bpy;s=bpy.context.scene;print('NF',s.frame_end-s.frame_start+1)"],
                           capture_output=True, text=True).stdout
        yield i, int(next(l.split()[1] for l in o.splitlines() if l.startswith("NF")))


ap = argparse.ArgumentParser()
ap.add_argument("--instance", type=int, required=True)
ap.add_argument("--kecepatan", default="")
ap.add_argument("proyek", nargs="+")
a = ap.parse_args()
v = [float(x) for x in a.kecepatan.split(",")] if a.kecepatan else [1.0] * a.instance
assert len(v) == a.instance, "--kecepatan harus satu angka per instance"
semua = []
for pb in a.proyek:
    proj, _, w = pb.removeprefix("video/").partition(":")
    semua += [(n * float(w or 1), n, f"{proj}/{i}") for i, n in jobs(proj)]
beban, isi, fr = [0.0] * a.instance, [[] for _ in v], [0] * a.instance
for kerja, n, j in sorted(semua, reverse=True):          # LPT: job terberat dulu, ke instance yang paling cepat selesai
    k = min(range(a.instance), key=lambda x: (beban[x] + kerja) / v[x])
    beban[k] += kerja; isi[k].append(j); fr[k] += n
urut = {j: n for n, (_, _, j) in enumerate(semua)}       # dalam tiap instance: urutan proyek seperti di perintah
for k in range(a.instance):
    isi[k].sort(key=urut.get)
    print(f'# instance {k + 1}: {fr[k]} frame, perkiraan waktu relatif {beban[k] / v[k]:.0f}')
    print(f'SHOTS="{" ".join(isi[k])}"')
