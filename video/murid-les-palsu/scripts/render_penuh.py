"""Render penuh 1080x1920 60 fps di PC, satu shot demi satu shot, bisa dijeda. Dijalankan lewat RENDER.bat.
  python scripts/render_penuh.py [S01 S02 ...]      tanpa shot = semua, urut
  python scripts/render_penuh.py --status           lihat kemajuan tanpa merender
Tombol di jendela: P = jeda / lanjut, Q = keluar. Jendela boleh ditutup kapan saja; frame yang sudah jadi tetap aman.
Hasil: renders/final/Sxx.mp4 (satu per shot). PNG satu shot dihapus setelah MP4-nya lolos cek. Shot yang adegannya berubah dirender ulang otomatis."""
import ctypes, hashlib, json, msvcrt, os, shutil, socket, subprocess, sys, time
from collections import deque
from datetime import datetime, timedelta
from pathlib import Path
A = Path(__file__).resolve().parent.parent
F = A / "renders/final"
B = r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
PEKERJA = A / "scripts/render_satu.py"
FRAME = {s["shot"]: s["frame_end"] - s["frame_start"] + 1 for s in json.loads((A / "shot_timing.json").read_text(encoding="utf8"))}
HARI = ("Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu")
BOBOT = json.loads((A / "scripts/bobot_render.json").read_text())      # berat relatif tiap shot, untuk perkiraan waktu
BUKA = 20                                        # perkiraan detik untuk membuka adegan dan membuat MP4 per shot
K32 = ctypes.windll.kernel32


class Panel:
    """Isi jendela: digambar ulang di tempat, jadi tidak menumpuk."""
    def __init__(p):
        p.urut, p.jadi, p.gagal, p.kini, p.n_kini, p.ket = [], set(), [], None, 0, ""
        p.asli, p.total_d, p.total_n = None, 0., 0
        p.dtk, p.laju, p.jeda, p.pesan = deque(maxlen=30), None, False, deque(maxlen=5)
        p.frame, p.akhir = None, None            # (nomor, mulai, tahap) frame yang sedang dirender; lama frame terakhir

    def angka(p):
        total = sum(FRAME[s] for s in p.urut); ada = sum(FRAME[s] for s in p.jadi)
        for s in p.urut:
            if s not in p.jadi: ada += p.n_kini if s == p.kini else p.sisa_png.get(s, 0)
        return ada, total

    def tambah(p, detik, jumlah):
        """laju = detik per frame untuk shot berbobot 1; shot berat dan ringan jadi bisa dibandingkan."""
        p.dtk.extend([detik / jumlah] * jumlah); p.asli = sum(p.dtk) / len(p.dtk); w = BOBOT.get(p.kini, 1)
        p.total_d += detik / w; p.total_n += jumlah; p.laju = p.total_d / p.total_n

    def sisa_detik(p, belum):
        d = 0
        for s in belum + ([p.kini] if p.kini else []):
            sisa = FRAME[s] - (p.n_kini if s == p.kini else p.sisa_png.get(s, 0)); d += sisa * (p.asli if s == p.kini and p.asli and len(p.dtk) >= 5 else p.laju * BOBOT.get(s, 1)) + BUKA
        return d

    def baris_frame(p):
        """Tahap berasal dari Blender; persen dihitung dari lama frame sebelumnya karena Blender tidak melaporkan kemajuan di dalam frame."""
        if not p.frame: return "Frame ini     " + (p.ket or "menyiapkan...")
        f, t0, th = p.frame; d = time.time() - t0; acuan = p.akhir or p.laju or 10
        g = min(.95, d / acuan); g = {"siap": min(g, .2), "gambar": max(g, .2), "simpan": max(g, .95)}.get(th, g)
        nama = {"siap": "menyiapkan", "gambar": "merender", "simpan": "menyimpan"}.get(th, th)
        return f"Frame ini     [{'#' * int(g * 40)}{'-' * (40 - int(g * 40))}] ±{g * 100:.0f}%  no. {f}, {nama}, {d:.0f}" + (f"/±{p.akhir:.0f} detik" if p.akhir else " detik")

    def teks(p):
        ada, total = p.angka(); f = ada / max(1, total); L = 40; belum = [s for s in p.urut if s not in p.jadi and s != p.kini and s not in p.gagal]
        batang = lambda x: f"[{'#' * int(x * L)}{'-' * (L - int(x * L))}]"
        o = ["RENDER PENUH MURID LES PALSU  (1080x1920, 60 fps)" + ("   *** DIJEDA ***" if p.jeda else ""), "",
             f"Kemajuan      {batang(f)} {f * 100:.1f}%", f"Frame         {ada} dari {total} selesai, SISA {total - ada}",
             f"Shot          {len(p.jadi)} dari {len(p.urut)} selesai, SISA {len(p.urut) - len(p.jadi)}"]
        if ada == total and len(p.jadi) == len(p.urut): o.append("Perkiraan     semua selesai")
        elif p.laju:
            d = p.sisa_detik(belum); m = int(d // 60); t = datetime.now() + timedelta(seconds=d)
            hari = {0: "hari ini", 1: "besok"}.get((t.date() - datetime.now().date()).days, f"{HARI[t.weekday()]} {t:%d/%m}")
            o += [f"Sisa waktu    ±{m // 60} jam {m % 60} menit" + (f"   ({p.asli:.1f} detik per frame)" if p.asli else ""), f"Selesai       {hari} sekitar jam {t:%H:%M}" + (" (kalau dilanjutkan sekarang)" if p.jeda or not p.kini else "")]
        else: o.append("Perkiraan     muncul setelah beberapa frame pertama")
        o.append("")
        if p.kini: g = p.n_kini / FRAME[p.kini]; o.append(f"Shot {p.kini}      {batang(g)} {g * 100:.0f}%  {p.n_kini} dari {FRAME[p.kini]} frame"); o += [] if p.jeda else [p.baris_frame()]
        o += ["", "Belum dirender"] + (p.bungkus(belum) or ["              -"])
        if p.gagal: o += [f"GAGAL         {len(p.gagal)}"] + p.bungkus(p.gagal)
        return o

    @staticmethod
    def bungkus(x): return ["              " + " ".join(x[i:i + 13]) for i in range(0, len(x), 13)]  # noqa: E704

    def gambar(p):
        b = shutil.get_terminal_size((100, 40)); o = p.teks() + ["", "P = jeda / lanjut     Q = keluar (dilanjutkan nanti)     jendela boleh ditutup kapan saja", ""] + list(p.pesan)
        sys.stdout.write("\x1b[H" + "".join(s[:b.columns - 1] + "\x1b[K\n" for s in o[:b.lines - 1]) + "\x1b[J"); sys.stdout.flush()


W = Panel()
W.sisa_png = {}


def kata(*a):
    s = f"[{datetime.now():%d/%m %H:%M}] " + " ".join(map(str, a)); W.pesan.append(s)
    with (F / "log_render.txt").open("a", encoding="utf8") as f: f.write(s + "\n")
    W.gambar()


def ikat():
    """Blender ikut mati kalau jendela ini ditutup paksa (job object dengan KILL_ON_JOB_CLOSE)."""
    K32.CreateJobObjectW.restype = K32.GetCurrentProcess.restype = ctypes.c_void_p
    j = K32.CreateJobObjectW(None, None); info = (ctypes.c_byte * 144)(); ctypes.c_uint32.from_buffer(info, 16).value = 0x2000
    K32.SetInformationJobObject(ctypes.c_void_p(j), 9, info, 144); K32.AssignProcessToJobObject(ctypes.c_void_p(j), ctypes.c_void_p(K32.GetCurrentProcess()))


def jendela():
    """Nyalakan kode warna/kursor; matikan QuickEdit supaya klik di jendela tidak membekukan tampilan."""
    os.system(""); K32.GetStdHandle.restype = ctypes.c_void_p; h = ctypes.c_void_p(K32.GetStdHandle(-10)); m = ctypes.c_uint32()
    if K32.GetConsoleMode(h, ctypes.byref(m)): K32.SetConsoleMode(h, (m.value & ~0x40) | 0x80)
    sys.stdout.write("\x1b[2J")


def bangun(ya): K32.SetThreadExecutionState(0x80000001 if ya else 0x80000000)      # PC tidak tidur selama merender
def sidik(s):  # noqa: E302
    h = hashlib.sha1((A / f"scenes/shot_{s}.blend").read_bytes())
    if s == "S05":                               # isi kaca spion = rangkaian gambar di luar file .blend
        for p in sorted((A / "scenes/spion").glob("s_*.png")): h.update(p.read_bytes())
    return h.hexdigest()



def simpanan(): return json.loads((F / "sidik.json").read_text()) if (F / "sidik.json").exists() else {}  # noqa: E302,E704


def simpan(c): t = F / "_sidik.json"; t.write_text(json.dumps(c, indent=1)); t.replace(F / "sidik.json")  # noqa: E704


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
    if k == "p": W.jeda = not W.jeda
    return k


def tunggu_jeda(s):
    """True kalau pengguna memilih keluar."""
    if not W.jeda: return False
    kata("DIJEDA di", s + ". Tekan P untuk lanjut, Q untuk keluar"); bangun(False); i = 0
    while W.jeda:
        if tombol() == "q": return True
        time.sleep(.2); i += 1
        if i % 50 == 0: W.gambar()
    bangun(True); kata("LANJUT", s); return False


def shot(s):
    """Kembalikan 'jadi', 'gagal', atau 'keluar'."""
    d, mp4, n, v = F / s, F / f"{s}.mp4", FRAME[s], sidik(s); c = simpanan(); W.kini, W.n_kini, W.ket = s, 0, "membuka adegan..."
    if mp4.exists() and c.get(s) == v: return "jadi"
    if mp4.exists(): lama = F / "lama"; lama.mkdir(exist_ok=True); mp4.replace(lama / f"{s}_{int(time.time())}.mp4"); kata(s, "adegan berubah, dirender ulang; MP4 lama ada di renders/final/lama")
    if d.exists() and c.get(s + "_png") != v: shutil.rmtree(d)
    d.mkdir(exist_ok=True); c[s + "_png"] = v; simpan(c)
    baik, ragu, mati = {}, {}, 0                 # ukuran gambar yang lolos, yang dicurigai, jumlah proses gagal
    while True:
        for p in d.glob("f*.png"):
            if not utuh(p): p.unlink()
        ada = nomor(d); W.n_kini = len(ada)
        if tunggu_jeda(s): return "keluar"
        if len(ada) < n:
            W.ket, W.frame, W.akhir, W.asli = "membuka adegan...", None, None, None; W.dtk.clear(); (d / "_tahap.txt").unlink(missing_ok=True); W.gambar(); t0, lalu, keluar, rusak = None, len(ada), False, None
            with (d / "blender.log").open("a") as lg:
                P = subprocess.Popen([B, "-b", "--factory-startup", str(A / f"scenes/shot_{s}.blend"), "--python-exit-code", "1", "-P", str(PEKERJA), "--", str(d), str(n)], stdout=lg, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS)
            try:
                while P.poll() is None:
                    k = tombol(); kini = nomor(d); t = time.time()
                    if len(kini) > lalu:
                        if t0: W.akhir = (t - t0) / (len(kini) - lalu); W.tambah(t - t0, len(kini) - lalu); c = simpanan(); c["laju"] = W.laju; simpan(c)
                        t0, lalu, W.ket = t, len(kini), ""
                    W.n_kini = len(kini)
                    try: x = (d / "_tahap.txt").read_text().split(); W.frame = (int(x[0]), float(x[1]), x[2])
                    except (OSError, IndexError, ValueError): pass
                    for f in sorted(kini - baik.keys()):
                        m, z = ukur(d / f"f{f:04d}.png"); q = baik.get(f - 1)
                        if (z < 3 or m < 2 or (z < 11 and q is not None and z < .6 * q[1])) and not (f in ragu and abs(ragu[f][0] - m) < 3 and abs(ragu[f][1] - z) < 2):
                            ragu[f], rusak = (m, z), f; break       # dicoba ulang sekali; kalau hasilnya sama berarti memang begitu gambarnya
                        baik[f] = (m, z)
                    W.gambar()
                    if rusak or k == "q" or W.jeda: keluar = k == "q"; P.kill(); break
                    time.sleep(.4)
            finally:
                if P.poll() is None: P.kill()
                P.wait()
            if rusak: kata(s, "frame", rusak, "mencurigakan, dirender ulang untuk memastikan"); [p.unlink() for p in d.glob("f*.png") if int(p.stem[1:]) >= rusak]; continue
            if keluar: return "keluar"
            if P.returncode and not W.jeda:
                mati += 1; kata(s, f"Blender berhenti (kode {P.returncode}), percobaan {mati} dari 3")
                if mati == 3: kata("GAGAL", s, "- lihat", d / "blender.log"); return "gagal"
            continue
        for f in range(1, n + 1):
            if f in baik: continue
            m, z = ukur(d / f"f{f:04d}.png"); baik[f] = (m, z)
            if z < 3 and f not in ragu: ragu[f] = (m, z); del baik[f]; (d / f"f{f:04d}.png").unlink()
        if len(nomor(d)) != n: continue
        W.ket, W.frame = "membuat MP4...", None; W.gambar(); tmp = F / f"_{s}.mp4"
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-framerate", "60", "-start_number", "1", "-i", str(d / "f%04d.png"), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "14", "-r", "60", "-movflags", "+faststart", str(tmp)])
        if cek_mp4(tmp) != f"1080,1920,60/1,{n}": kata("GAGAL membuat MP4", s, cek_mp4(tmp)); return "gagal"
        tmp.replace(mp4); c = simpanan(); c.pop(s + "_png", None); c[s] = v; simpan(c); shutil.rmtree(d); W.jadi.add(s); kata("SELESAI", s, n, "frame"); return "jadi"


def main(arg):
    a = [x.upper() for x in arg if not x.startswith("--")]; salah = [x for x in a if x not in FRAME]
    if salah: sys.exit(f"Shot tidak dikenal: {' '.join(salah)}")
    F.mkdir(parents=True, exist_ok=True); S = [s for s in FRAME if not a or s in a]; c = simpanan(); W.urut, W.laju = S, c.get("laju"); W.total_n = 20 if W.laju else 0; W.total_d = 20 * (W.laju or 0); v = {s: sidik(s) for s in S}
    W.jadi = {s for s in S if (F / f"{s}.mp4").exists() and c.get(s) == v[s]}; W.sisa_png = {s: len(nomor(F / s)) for s in S if s not in W.jadi and c.get(s + "_png") == v[s]}
    if "--status" in arg: print("\n".join(W.teks())); return
    kunci = socket.socket()
    try: kunci.bind(("127.0.0.1", 47853))
    except OSError: sys.exit("Render project ini sudah berjalan di jendela lain.")
    if shutil.disk_usage(A).free < 4e9: sys.exit("Ruang kosong kurang dari 4 GB. Kosongkan dulu, lalu jalankan lagi.")
    jendela(); ikat(); bangun(True); kata("MULAI")
    for s in S:
        if s in W.jadi: continue
        h = shot(s)
        W.sisa_png[s] = W.n_kini; W.kini = None
        if h == "keluar": W.jeda = False; kata("KELUAR. Jalankan RENDER.bat lagi untuk melanjutkan."); return
        if h == "gagal": W.gagal.append(s)
    kata("SEMUA SELESAI" if not W.gagal else "SELESAI, tetapi gagal: " + " ".join(W.gagal) + ". Jalankan RENDER.bat lagi untuk mencoba ulang.")


if __name__ == "__main__": main(sys.argv[1:])
