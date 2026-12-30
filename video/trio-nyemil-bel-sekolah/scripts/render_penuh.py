"""Render penuh 1080x1920 60 fps di PC, satu shot demi satu shot, bisa dijeda. Dijalankan lewat RENDER.bat.
  python scripts/render_penuh.py [S01 S02 ...]      tanpa shot = semua, urut
  python scripts/render_penuh.py --status
Tombol di jendela: P = jeda / lanjut, Q = simpan dan keluar. Jendela boleh ditutup kapan saja; frame yang sudah jadi tetap aman.
Hasil: renders/final/Sxx.mp4 (satu per shot). PNG satu shot dihapus setelah MP4-nya lolos cek. Shot yang adegannya berubah dirender ulang otomatis."""
import ctypes, hashlib, json, msvcrt, shutil, socket, subprocess, sys, time
from datetime import datetime, timedelta
from pathlib import Path
A = Path(__file__).resolve().parent.parent
F = A / "renders/final"; F.mkdir(parents=True, exist_ok=True)
B = r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
JEDA, LOG, CAP = F / "JEDA", F / "log_render.txt", F / "sidik.json"
PEKERJA = A / "scripts/render_satu.py"
FRAME = {s["id"]: s["end_frame"] - s["start_frame"] + 1 for s in json.loads((A / "shot_plan.json").read_text(encoding="utf8"))["shots"]}


def kata(*a):
    s = f"[{datetime.now():%d/%m %H:%M}] " + " ".join(map(str, a)); print("\r" + s.ljust(110), flush=True)
    with LOG.open("a", encoding="utf8") as f: f.write(s + "\n")


def ikat():
    """Blender ikut mati kalau jendela ini ditutup paksa (job object dengan KILL_ON_JOB_CLOSE)."""
    k = ctypes.windll.kernel32; k.CreateJobObjectW.restype = ctypes.c_void_p; k.GetCurrentProcess.restype = ctypes.c_void_p
    j = k.CreateJobObjectW(None, None); info = (ctypes.c_byte * 144)(); ctypes.c_uint32.from_buffer(info, 16).value = 0x2000
    k.SetInformationJobObject(ctypes.c_void_p(j), 9, info, 144); return bool(k.AssignProcessToJobObject(ctypes.c_void_p(j), ctypes.c_void_p(k.GetCurrentProcess())))


def baris(s): print("\r" + s.ljust(110)[:110], end="", flush=True)
def sidik(s): return hashlib.sha1((A / f"scenes/shot_{s}.blend").read_bytes()).hexdigest()  # noqa: E704
def simpanan(): return json.loads(CAP.read_text()) if CAP.exists() else {}  # noqa: E704


def utuh(p):                                     # PNG lengkap berakhir dengan IEND
    try:
        if p.stat().st_size < 100: return False
        with p.open("rb") as f: f.seek(-8, 2); return f.read(4) == b"IEND"
    except OSError: return False


def nomor(d): return {int(p.stem[1:]) for p in d.glob("f*.png") if utuh(p)}  # noqa: E704


def ukur(p):
    b = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(p), "-vf", "scale=16:28,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    m = sum(b) / max(1, len(b)); return m, (sum((x - m) ** 2 for x in b) / max(1, len(b))) ** .5


def cek_mp4(m):
    return subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate,nb_read_packets", "-of", "csv=p=0", str(m)], capture_output=True, text=True).stdout.strip()


def tombol():
    k = ""
    while msvcrt.kbhit(): k = msvcrt.getwch().lower()
    if k == "p": JEDA.unlink() if JEDA.exists() else JEDA.touch()
    return k


def tunggu_jeda(s):
    if not JEDA.exists(): return False
    kata("DIJEDA di", s, "- tekan P untuk lanjut, Q untuk keluar"); ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)
    while JEDA.exists():
        if tombol() == "q": return True
        time.sleep(.3)
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000001); kata("LANJUT", s); return False


def shot(s, sisa_lain):
    """Kembalikan 'jadi', 'gagal', atau 'keluar'."""
    d, mp4, n, v = F / s, F / f"{s}.mp4", FRAME[s], sidik(s); c = simpanan()
    if mp4.exists() and c.get(s) == v: return "jadi"
    if mp4.exists(): lama = F / "lama"; lama.mkdir(exist_ok=True); mp4.replace(lama / f"{s}_{int(time.time())}.mp4"); kata(s, "adegan berubah, dirender ulang; MP4 lama ada di renders/final/lama")
    if d.exists() and c.get(s + "_png") != v: shutil.rmtree(d)
    d.mkdir(exist_ok=True); c[s + "_png"] = v; CAP.write_text(json.dumps(c, indent=1))
    baik, ragu, mati = {}, {}, 0                 # ukuran gambar yang lolos, yang dicurigai, jumlah proses gagal
    while True:
        if tunggu_jeda(s): return "keluar"
        for p in d.glob("f*.png"):
            if not utuh(p): p.unlink()
        ada = nomor(d); kurang = [f for f in range(1, n + 1) if f not in ada]
        if kurang:
            with (d / "blender.log").open("a") as lg:
                P = subprocess.Popen([B, "-b", str(A / f"scenes/shot_{s}.blend"), "--python-exit-code", "1", "-P", str(PEKERJA), "--", str(d), str(n)], stdout=lg, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS)
            t0, mulai, keluar, rusak = None, len(ada), False, None
            try:
                while P.poll() is None:
                    k = tombol(); kini = nomor(d)
                    if len(kini) > mulai and t0 is None: t0, dasar = time.time(), len(kini)
                    for f in sorted(kini - baik.keys()):
                        p = d / f"f{f:04d}.png"; m, z = ukur(p); q = baik.get(f - 1)
                        if (z < 3 or m < 2 or (z < 11 and (q is None or z < .6 * q[1]))) and not (f in ragu and abs(ragu[f][0] - m) < 3 and abs(ragu[f][1] - z) < 2):
                            ragu[f], rusak = (m, z), f; break       # dicoba ulang sekali; kalau hasilnya sama berarti memang begitu gambarnya
                        baik[f] = (m, z)
                    if t0 and len(kini) > dasar:
                        r = (time.time() - t0) / (len(kini) - dasar); ket = f"{r:.0f} dtk/frame | sisa semua ±{timedelta(seconds=int(r * (n - len(kini) + sisa_lain)))}"
                    else: ket = "membuka adegan..."
                    baris(f"{s}  {len(kini)}/{n} frame | {ket} | P = jeda, Q = keluar")
                    if rusak or k == "q" or JEDA.exists(): keluar = k == "q"; P.kill(); break
                    time.sleep(.5)
            finally:
                if P.poll() is None: P.kill()
                P.wait()
            if rusak: kata(s, "frame", rusak, "rusak, dirender ulang"); (d / f"f{rusak:04d}.png").unlink(missing_ok=True); [p.unlink() for p in d.glob("f*.png") if int(p.stem[1:]) > rusak]; continue
            if keluar: return "keluar"
            if P.returncode and not JEDA.exists():
                mati += 1; kata(s, f"Blender berhenti (kode {P.returncode}), percobaan {mati} dari 3")
                if mati == 3: kata("GAGAL", s, "- lihat", d / "blender.log"); return "gagal"
            continue
        belum = [f for f in range(1, n + 1) if f not in baik]
        for f in belum:
            m, z = ukur(d / f"f{f:04d}.png"); baik[f] = (m, z)
            if z < 3 and f not in ragu: ragu[f] = (m, z); (d / f"f{f:04d}.png").unlink()
        if len(nomor(d)) != n: continue
        baris(f"{s}  membuat MP4..."); tmp = F / f"_{s}.mp4"
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-framerate", "60", "-start_number", "1", "-i", str(d / "f%04d.png"), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "14", "-r", "60", "-movflags", "+faststart", str(tmp)])
        if cek_mp4(tmp) != f"1080,1920,60/1,{n}": kata("GAGAL membuat MP4", s, cek_mp4(tmp)); return "gagal"
        tmp.replace(mp4); shutil.rmtree(d); c = simpanan(); c.pop(s + "_png", None); c[s] = v; CAP.write_text(json.dumps(c, indent=1)); kata("SELESAI", s, n, "frame"); return "jadi"


def main():
    a = [x.upper() for x in sys.argv[1:] if not x.startswith("--")]; salah = [x for x in a if x not in FRAME]
    if salah: sys.exit(f"Shot tidak dikenal: {' '.join(salah)}")
    S = a or list(FRAME); c = simpanan(); siap = {s: (F / f"{s}.mp4").exists() and c.get(s) == sidik(s) for s in S}
    if "--status" in sys.argv:
        for s in S: print(s, "SELESAI" if siap[s] else f"{len(nomor(F / s))}/{FRAME[s]} frame")
        return
    kunci = socket.socket()
    try: kunci.bind(("127.0.0.1", 47841))
    except OSError: sys.exit("Render project ini sudah berjalan di jendela lain.")
    if shutil.disk_usage(A).free < 4e9: sys.exit("Ruang kosong kurang dari 4 GB. Kosongkan dulu, lalu jalankan lagi.")
    ikat(); JEDA.unlink(missing_ok=True); ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)      # PC tidak tidur selama merender
    kata("MULAI:", sum(siap.values()), "dari", len(S), "shot sudah selesai. P = jeda/lanjut, Q = keluar"); gagal = []
    for i, s in enumerate(S):
        h = shot(s, sum(FRAME[x] for x in S[i + 1:] if not siap[x]))
        if h == "keluar": kata("KELUAR. Jalankan RENDER.bat lagi untuk melanjutkan."); return
        if h == "gagal": gagal.append(s)
    kata("SEMUA SELESAI" if not gagal else "SELESAI, tetapi gagal: " + " ".join(gagal))


main()
