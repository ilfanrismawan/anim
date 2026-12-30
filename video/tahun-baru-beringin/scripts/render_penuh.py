"""Render penuh Tahun Baru Beringin yang bisa dijeda: klik dua kali LANJUT_RENDER.bat, atau python scripts/render_penuh.py [S01 S02 ...]

Tombol di jendela render: P = jeda, L = lanjut, Q = keluar. PAUSE_RENDER.bat menjeda dan menutup dari luar.
Jeda menutup Blender supaya GPU dan RAM bebas; frame yang sudah jadi disimpan di renders/frame/<shot>/ dan tidak dirender ulang.
Shot yang lengkap langsung menjadi renders/final/<shot>.mp4, lalu frame PNG-nya dihapus untuk menghemat disk.
Scene yang berubah setelah dirender otomatis dirender ulang. --status = lihat kemajuan saja."""
import ctypes
import hashlib
import json
import msvcrt
import shutil
import subprocess
import sys
import time
from pathlib import Path

Q = Path(__file__).resolve().parents[1]
BLENDER = Path(r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe")
FRAME, FINAL = Q / "renders/frame", Q / "renders/final"
PAUSE, KUNCI = Q / "renders/PAUSE", Q / "renders/.render_lock"
SHOT = {s["shot"]: s["end_frame"] - s["start_frame"] for s in json.loads((Q / "postproduction/capcut_handoff/shot_timing.json").read_text(encoding="utf8"))["shots"]}
RENDAH = subprocess.BELOW_NORMAL_PRIORITY_CLASS


class Batas(ctypes.Structure):
    """JOBOBJECT_EXTENDED_LIMIT_INFORMATION; hanya LimitFlags yang dipakai."""
    _fields_ = [("waktu", ctypes.c_int64 * 2), ("LimitFlags", ctypes.c_uint32), ("ws", ctypes.c_size_t * 2), ("aktif", ctypes.c_uint32), ("afinitas", ctypes.c_size_t),
                ("kelas", ctypes.c_uint32 * 2), ("io", ctypes.c_uint64 * 6), ("memori", ctypes.c_size_t * 4)]


def buat_ikatan():
    """Blender ikut tertutup kalau jendela atau skrip ini mati dengan cara apa pun."""
    K = ctypes.WinDLL("kernel32", use_last_error=True)
    K.CreateJobObjectW.restype = ctypes.c_void_p
    K.CreateJobObjectW.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p]
    K.SetInformationJobObject.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p, ctypes.c_uint32]
    K.AssignProcessToJobObject.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
    j, b = K.CreateJobObjectW(None, None), Batas()
    b.LimitFlags = 0x2000                                   # KILL_ON_JOB_CLOSE
    if not j or not K.SetInformationJobObject(j, 9, ctypes.byref(b), ctypes.sizeof(b)):
        raise ctypes.WinError(ctypes.get_last_error())

    def ikat(p):
        if not K.AssignProcessToJobObject(j, int(p._handle)):
            p.kill()
            raise ctypes.WinError(ctypes.get_last_error())
    return ikat


def sidik(s):
    return hashlib.sha1((Q / f"scenes/shot_{s}.blend").read_bytes()).hexdigest()


def baca(p):
    return p.read_text(encoding="utf8").strip() if p.exists() else ""


def utuh(p):
    """PNG yang terpotong (render dimatikan di tengah menulis) tidak punya penutup IEND."""
    with open(p, "rb") as f:
        f.seek(0, 2)
        if f.tell() < 1000:
            return False
        f.seek(-12, 2)
        return f.read()[4:8] == b"IEND"


def bersihkan(s):
    for p in (FRAME / s).glob("f_*.png"):
        for i in range(20):                               # Windows kadang masih mengunci file sesaat setelah Blender ditutup
            try:
                if not utuh(p):
                    p.unlink()
                break
            except PermissionError:
                if i == 19:
                    raise
                time.sleep(.25)


def hitung(s):
    return len(list((FRAME / s).glob("f_*.png")))


def selesai(s):
    return (FINAL / f"{s}.mp4").exists() and baca(FINAL / f"{s}.sumber") == sidik(s)


def jam(d):
    return f"{int(d // 3600)} jam {int(d % 3600 // 60)} mnt" if d >= 3600 else f"{int(d // 60)} mnt {int(d % 60)} dtk"


def tulis(x, akhir="\n"):
    print("\r" + x.ljust(96), end=akhir, flush=True)


def tombol():
    return msvcrt.getwch().upper() if msvcrt.kbhit() else ""


def tunggu_lanjut():
    """True = lanjut, False = keluar."""
    tulis("DIJEDA. Blender ditutup, GPU bebas. Tekan L untuk lanjut, Q untuk keluar.")
    while True:
        t = tombol()
        if t in ("L", "Q"):
            return t == "L"
        if PAUSE.exists():
            return False
        time.sleep(.2)


def jadikan_mp4(s):
    n, d = SHOT[s], FRAME / s
    kurang = [i for i in range(1, n + 1) if not (d / f"f_{i:04d}.png").exists()]
    assert not kurang, f"{s}: frame kurang {kurang[:5]}"
    FINAL.mkdir(parents=True, exist_ok=True)
    tmp = FINAL / f"_{s}.tmp.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "60", "-start_number", "1", "-i", str(d / "f_%04d.png"), "-frames:v", str(n),
                    "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "14",
                    "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", str(tmp)], check=True, creationflags=RENDAH)
    h = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v", "-show_entries", "stream=width,height,nb_read_frames", "-of", "csv=p=0", str(tmp)],
                       capture_output=True, text=True, check=True).stdout.strip()
    assert h == f"1080,1920,{n}", f"{s}: MP4 tidak sesuai ({h})"
    tmp.replace(FINAL / f"{s}.mp4")
    (FINAL / f"{s}.sumber").write_text(baca(d / "sumber.txt"), encoding="utf8")
    for p in [*d.glob("f_*.png"), d / "sumber.txt"]:      # MP4 sudah terbukti lengkap
        p.unlink()
    d.rmdir()


def render(s, sisa_lain, laju, ikat):
    """Render satu shot. Hasil: 'jadi', 'jeda', 'keluar', atau 'gagal'."""
    d, n, h = FRAME / s, SHOT[s], sidik(s)
    d.mkdir(parents=True, exist_ok=True)
    if baca(d / "sumber.txt") not in ("", h):
        tulis(f"{s}: scene berubah sejak dirender, frame lamanya dibuang.")
        for p in d.glob("f_*.png"):
            p.unlink()
    (d / "sumber.txt").write_text(h, encoding="utf8")
    bersihkan(s)
    mulai = hitung(s)
    if mulai == n:
        return "jadi"
    with open(Q / f"renders/log_{s}.txt", "w", encoding="utf8") as log:
        p = subprocess.Popen([str(BLENDER), "-b", "--factory-startup", "--python-exit-code", "1", "-P", str(Q / "scripts/render_frame.py"), "--", s, str(d)],
                             stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, creationflags=RENDAH | subprocess.CREATE_NEW_PROCESS_GROUP)
        ikat(p)
        t0 = f0 = None
        hasil = None
        try:
            while p.poll() is None:
                ada = hitung(s)
                if ada > mulai and t0 is None:            # waktu memuat scene tidak ikut dihitung
                    t0, f0 = time.time(), ada
                if t0 and ada > f0:
                    laju[0] = (time.time() - t0) / (ada - f0)
                sisa = f"sisa ±{jam(laju[0] * (n - ada + sisa_lain))}" if laju[0] else "memuat scene..."
                tulis(f"{s}  {ada}/{n} frame | {f'{laju[0]:.1f} dtk/frame | ' if laju[0] else ''}{sisa} | P = jeda, Q = keluar", "")
                t = tombol()
                if t in ("P", "Q") or PAUSE.exists():
                    hasil = "jeda" if t == "P" else "keluar"
                    break
                time.sleep(.5)
        finally:                                          # juga saat Ctrl+C: hanya Blender milik skrip ini
            if p.poll() is None:
                p.kill()
            p.wait()
    print()
    bersihkan(s)
    return "jadi" if hitung(s) == n else hasil or "gagal"


def status(L):
    jadi = [s for s in L if selesai(s)]
    f = sum(SHOT[s] if s in jadi else hitung(s) for s in L)
    print(f"Selesai {len(jadi)}/{len(L)} shot, {f}/{sum(SHOT[s] for s in L)} frame.")
    return jadi


def utama(L):
    PAUSE.unlink(missing_ok=True)
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)      # PC tidak tidur selama skrip ini berjalan
    jadi, gagal, laju, ikat = status(L), [], [0.], buat_ikatan()
    print("P = jeda, L = lanjut, Q = keluar. Jendela ditutup atau listrik mati pun aman: jalankan lagi file ini.\n")
    for i, s in enumerate(L):
        if s in jadi:
            continue
        coba = 0
        while True:
            if shutil.disk_usage(Q).free < 3e9:
                print("Disk tinggal kurang dari 3 GB. Kosongkan dulu, lalu jalankan lagi.")
                return 1
            lama = hitung(s)
            h = render(s, sum(SHOT[x] - hitung(x) for x in L[i + 1:] if x not in jadi), laju, ikat)
            if h == "jadi":
                tulis(f"{s}: membuat MP4...", "")
                jadikan_mp4(s)
                tulis(f"{s} SELESAI -> renders/final/{s}.mp4")
                break
            if h == "keluar" or h == "jeda" and not tunggu_lanjut():
                print("Berhenti. Frame yang sudah jadi aman; klik LANJUT_RENDER.bat untuk meneruskan.")
                return 0
            if h == "gagal":
                coba = 1 if hitung(s) > lama else coba + 1
                print(f"{s}: Blender berhenti sendiri (percobaan {coba}/3), lihat renders/log_{s}.txt")
                if coba == 3:
                    gagal.append(s)
                    break
    status(L)
    print("GAGAL: " + " ".join(gagal) if gagal else "SEMUA SELESAI. Hasil di renders/final/.")
    return bool(gagal)


if __name__ == "__main__":
    A = [a.upper() for a in sys.argv[1:] if not a.startswith("--")]
    salah = [a for a in A if a not in SHOT]
    if salah:
        sys.exit("Shot tidak dikenal: " + " ".join(salah))
    L = [s for s in SHOT if not A or s in A]
    if "--status" in sys.argv:
        status(L)
        sys.exit()
    KUNCI.parent.mkdir(exist_ok=True)
    k = open(KUNCI, "a+")
    try:
        k.seek(0)
        msvcrt.locking(k.fileno(), msvcrt.LK_NBLCK, 1)
    except OSError:
        sys.exit("Render sudah berjalan di jendela lain, tidak dijalankan dua kali.")
    try:
        sys.exit(utama(L))
    except KeyboardInterrupt:
        print("\nBerhenti. Frame yang sudah jadi aman.")
