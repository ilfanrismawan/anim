"""Waktu kata dari rekaman VO asli (out/jule_v2/voice over.mp3) -> src/jule/words.json + src/jule/durasi.json.
Butuh out/_vo_whisper.json dari transkrip.py. Jumlah kata tiap baris dijaga sama dengan naskah supaya
indeks w('j', 33) dst. di animasi tetap menunjuk kata yang sama."""
import json, re, subprocess
from pathlib import Path
R = Path(__file__).resolve().parents[2]; VO = R / "out/jule_v2/voice over.mp3"
X = json.loads((R / "out/_vo_whisper.json").read_text("utf8"))
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(VO)], capture_output=True, text=True).stdout)
log = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(VO), "-af", "silencedetect=-38dB:0.12", "-f", "null", "-"], capture_output=True, text=True).stderr
s0 = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]; s1 = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
HENING = list(zip(s0, s1))
def rapikan(a, b):  # whisper sering menempelkan awal kata ke ujung kata sebelumnya; geser keluar dari jeda hening
    for p, q in HENING:
        if p - .02 <= a < q: a = q
        if p < b <= q + .02: b = p
    return round(a, 3), round(max(b, a + .08), 3)
# baris naskah -> rentang indeks token whisper (inklusif); gabung = pasangan token yang dihitung 1 kata
BARIS = [("a", 0, 8), ("b", 9, 23), ("x", 24, 26), ("c", 27, 34), ("d", 35, 44), ("e", 45, 62), ("y", 63, 65), ("f", 66, 75), ("g", 76, 80),
         ("h", 81, 99), ("i", 100, 117), ("j", 118, 157), ("k", 158, 177), ("l", 178, 186)]
GABUNG = {125, 143, 176, 63}   # Ang+dan, ajeb+-ajeb, Indy+Home, In+Nama
out = []
for i, a, b in BARIS:
    if i == "x":   # kalimat Arab: whisper memberi 3 token, dipecah per kata menurut suku kata
        t0, t1, t2 = X[24][1], X[25][2], X[26][2]
        ws = [["nahnu", t0, 11.40], ["na'kulur", 11.40, 11.95], ["ruzza", 11.95, t1], ["wad", t1, 12.62], ["dajaajah", 12.62, t2]]
    else:
        ws, k = [], a
        while k <= b:
            if k in GABUNG: ws.append([X[k][0] + X[k + 1][0], X[k][1], X[k + 1][2]]); k += 2
            else: ws.append(X[k][:3]); k += 1
    ws = [[t, *rapikan(p, q)] for t, p, q in ws]
    out.append(dict(id=i, start=ws[0][1], end=ws[-1][2], words=ws))
lama = {l["id"]: len(l["words"]) for l in json.loads((R / "src/jule/words.json").read_text("utf8"))}
for l in out:
    assert l["id"] not in lama or lama[l["id"]] == len(l["words"]), (l["id"], lama[l["id"]], len(l["words"]))
    print(l["id"], l["start"], l["end"], len(l["words"]))
(R / "src/jule/words.json").write_text(json.dumps(out, indent=0), "utf8")
(R / "src/jule/durasi.json").write_text(json.dumps({"D": round(dur * 60) / 60, "vo": "out/jule_v2/voice over.mp3"}), "utf8")
print("durasi", dur, "->", round(dur * 60) / 60)
