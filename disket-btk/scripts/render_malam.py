"""Render penuh bertahap di PC, satu shot demi satu shot. Aman dihentikan kapan saja; jalankan lagi untuk melanjutkan.
  python scripts/render_malam.py [--sampai 06:00] [S01 S02 ...]     (tanpa shot = semua, urut; tanpa --sampai = terus)
  python scripts/render_malam.py --status | --stop
Hasil: renders/final/Sxx.mp4 (satu per shot, tidak digabung). PNG shot dihapus setelah MP4-nya lolos cek."""
import sys, subprocess, pathlib, time, datetime as dt, socket, shutil
Q = pathlib.Path(__file__).resolve().parents[1]; F = Q / "renders/final"; F.mkdir(parents=True, exist_ok=True)
B = r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"; RS = Q.parent / "tools/vast_render/render_shot.py"
STOP = F / "STOP"; LOG = F / "log_malam.txt"; A = sys.argv[1:]; RENDAH = subprocess.BELOW_NORMAL_PRIORITY_CLASS
def kata(*a):
    s = f"[{dt.datetime.now():%d/%m %H:%M}] " + " ".join(map(str, a)); print(s, flush=True); LOG.open("a", encoding="utf-8").write(s + "\n")
def utuh(p):                                     # PNG lengkap = berakhir dengan IEND
    if p.stat().st_size < 100: return False
    with p.open("rb") as f: f.seek(-8, 2); return f.read(4) == b"IEND"
def jml(s): return sum(p.stat().st_size > 100 for p in (F / s).glob("f*.png"))
def cek(m):
    r = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate,nb_read_packets", "-of", "csv=p=0", str(m)], capture_output=True, text=True); return r.stdout.strip()
semua = sorted(p.stem[5:] for p in (Q / "scenes").glob("shot_S*.blend"))
if "--stop" in A: STOP.touch(); print("Berhenti diminta; render tutup dalam beberapa detik."); sys.exit()
if "--status" in A:
    jadi = [s for s in semua if (F / f"{s}.mp4").exists()]; print(f"Selesai {len(jadi)}/{len(semua)}:", *jadi)
    for s in semua:
        if s not in jadi and (F / s).is_dir(): print("Sebagian:", s, jml(s), "dari", ((F / s / ".expected_frames").read_text().split() or ["?"])[-1] if (F / s / ".expected_frames").exists() else "?", "frame")
    sys.exit()
kunci = socket.socket()
try: kunci.bind(("127.0.0.1", 47833))
except OSError: sys.exit("Render malam sudah berjalan.")
batas = None
if "--sampai" in A:
    i = A.index("--sampai"); j, m = map(int, A[i + 1].split(":")); del A[i:i + 2]; n = dt.datetime.now(); batas = n.replace(hour=j, minute=m, second=0)
    if batas <= n: batas += dt.timedelta(days=1)
STOP.unlink(missing_ok=True); kata("MULAI, sampai", batas or "selesai")
for s in [a for a in A] or semua:
    d = F / s; mp4 = F / f"{s}.mp4"; blend = Q / f"scenes/shot_{s}.blend"; cap = d / ".scene"; ver = str(blend.stat().st_mtime_ns)
    if mp4.exists(): continue
    if d.exists() and cap.exists() and cap.read_text() != ver: d.rename(F / f"{s}_lama_{int(time.time())}"); kata(s, "scene berubah, mulai ulang; frame lama disimpan")
    d.mkdir(exist_ok=True); cap.write_text(ver)
    for p in d.glob("f*.png"):
        if not utuh(p): p.unlink()
    awal, t = jml(s), time.time(); lg = (d / "blender.log").open("a")
    P = subprocess.Popen([B, "-b", str(blend), "--python-exit-code", "1", "--python-expr", "import bpy; bpy.ops.file.pack_all()", "--python", str(RS), "--", str(d)], stdout=lg, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, creationflags=RENDAH)
    while P.poll() is None:
        if STOP.exists() or (batas and dt.datetime.now() >= batas):
            P.kill(); P.wait(); n = jml(s) - awal; kata("BERHENTI di", s, jml(s), "frame tersimpan,", f"{(time.time()-t)/max(n,1):.0f} dtk/frame"); STOP.unlink(missing_ok=True); sys.exit()
        time.sleep(2)
    a, b, n = map(int, (d / ".expected_frames").read_text().split()) if (d / ".expected_frames").exists() else (0, 0, -1)
    if P.returncode or sum(utuh(p) for p in d.glob("f*.png")) != n: kata("GAGAL", s, "kode", P.returncode, jml(s), "/", n, "lihat", d / "blender.log"); continue
    tmp = F / f"_{s}.mp4"
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-framerate", "60", "-start_number", str(a), "-i", str(d / "f%04d.png"), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "14", "-r", "60", "-movflags", "+faststart", str(tmp)])
    if cek(tmp) != f"1080,1920,60/1,{n}": kata("GAGAL encode", s, cek(tmp)); continue
    tmp.rename(mp4); lg.close(); shutil.rmtree(d); kata("SELESAI", s, n, "frame", f"{(time.time()-t)/60:.0f} menit")
kata("DAFTAR HABIS")
