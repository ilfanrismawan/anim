"""Editor Video: atur teks, suara, dan ekspor video channel. Buka lewat "Editor Video.exe" di D:\\Anim.

Proyek muncul di daftar kalau sudah punya postproduction/proyek.json (dibuat oleh scripts/buat_audio_sub.py).
Tampilannya meniru CapCut desktop. Semua hitungan ada di tools/post/kit.py, komponen tampilan di tampilan.py.
"""
import copy
import ctypes
import gc
import io
import json
import os
import queue
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import tkinter as tk
import traceback
import weakref
import winsound
import zipfile
from concurrent.futures import ThreadPoolExecutor
from ctypes import wintypes
from pathlib import Path
from tkinter import filedialog, font as tkfont, messagebox, ttk

# ffmpeg jangan memunculkan jendela hitam
_awal = subprocess.Popen.__init__


ANAK, DITUTUP = weakref.WeakSet(), threading.Event()          # proses ffmpeg yang dinyalakan; aplikasi sedang ditutup


def _senyap(self, *a, **k):
    if DITUTUP.is_set():
        self.returncode, self._child_created = 1, False        # dibaca Popen.__del__
        raise OSError("aplikasi sedang ditutup")
    k.setdefault("creationflags", subprocess.CREATE_NO_WINDOW)
    k.setdefault("stdin", subprocess.DEVNULL)
    _awal(self, *a, **k)
    if "-hide_banner" not in self.args:                        # pemindaian library dibiarkan selesai: kalau diputus, panjang bunyinya tersimpan 0
        ANAK.add(self)


subprocess.Popen.__init__ = _senyap

AKAR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(AKAR / "tools/post"))
import numpy as np  # noqa: E402
from PIL import Image, ImageColor, ImageDraw, ImageTk  # noqa: E402

import perpustakaan  # noqa: E402
import pemutar  # noqa: E402
from kit import tanpa_ms, RUPA, SR, TEKS, Proyek, baca_ass, buang, dikurangi, gaya_dari_ass, hidup, tulis_utuh  # noqa: E402
from tampilan import (identitas_taskbar, milik_jendela, AKSEN, DASAR, F_AUDIO, F_AUDIO2, F_GEL, F_TEKS, F_VIDEO, GARIS, HURUF, KEPALA, LAJUR, MATI, PANEL, REDUP, SOROT, TERANG, TOMBOL,  # noqa: E402
                      Geser, Gulung, Jendela, Panel, SatuSaja, Tip, Tombol, gambar_ikon, huruf, kotak_bulat)

AUDIO_EXT = {".mp3", ".wav", ".m4a", ".ogg", ".flac", ".aac", ".wma", ".opus"}
VIDEO_EXT = {".mp4", ".mov", ".mkv", ".webm", ".avi", ".m4v"}
TEKS_EXT = {".srt", ".ass", ".ssa"}
IMPOR = AKAR / "hasil/video-impor"
TEMPLATE = Path(__file__).resolve().parent / "template_subtitle"

FPS = 24
TEPI, PENGGARIS = 12, 24                                      # garis waktu: jarak kiri, tinggi penggaris
PREVIEW = max(2, min(4, (os.cpu_count() or 4) - 1))          # banyaknya preview yang disiapkan bersamaan; satu inti disisakan untuk aplikasi
TINGGI = 36                                                  # tinggi awal satu lapisan audio di garis waktu; bisa ditarik
TINGGI_MIN, TINGGI_BESAR, TINGGI_MAKS = 28, 140, 400
TITIK = 900                                                  # titik gelombang suara per detik (harus membagi habis SR)
# jenis teks: (kunci ukuran, kunci x, kunci y, batas y)
JENIS = {"Subtitle": ("subtitle_ukuran", "subtitle_x", "subtitle_y", (0, 1920)),
         "Teks hook": ("hook_ukuran", "hook_x", "hook_geser_y", (-300, 1300)),
         "Teks Arab": ("arab_ukuran", "arab_x", "arab_geser_y", (-1000, 1000))}


def menit(t):
    return f"{int(t // 60)}:{t % 60:04.1f}"


def kode(t):
    """Kode waktu JJ:MM:DD:FF (60 fps)."""
    n = int(round(max(0, t) * 60))
    return f"{n // 216000:02d}:{n // 3600 % 60:02d}:{n // 60 % 60:02d}:{n % 60:02d}"


def warna(w):
    return np.array(ImageColor.getrgb(w), np.uint8)


def muat_teks(teks, lebar, px=11):
    """Potong teks supaya muat di `lebar` piksel."""
    f = huruf(px)
    if lebar < 8:
        return ""
    if f.getlength(teks) <= lebar:
        return teks
    n = int(lebar / max(1, f.getlength(teks)) * len(teks)) + 1
    while n and f.getlength(teks[:n] + "…") > lebar:
        n -= 1
    return teks[:n] + "…" if n > 1 else ""


OVERLAY = Path(__file__).resolve().parents[2] / "Assets/overlay/overlay_tiktok_1080x1920.png"
LIBRARY = Path(__file__).with_name("library.json")            # folder tambahan: [{"path", "jenis"}]
BUKA = Path(__file__).with_name("buka.txt")                  # permintaan membuka project dari masuk_editor.py
PILIHAN = Path(__file__).with_name("pilihan.json")            # pilihan tampilan aplikasi, berlaku untuk semua video


def desimal(v, tanda=""):
    """3.5 -> "3.5", 2.0 -> "2"; paling banyak 3 angka di belakang koma."""
    v = round(v, 3) + 0.
    return f"{v:{tanda if v else ''}.3f}".rstrip("0").rstrip(".")


def puncak(x):
    """Puncak suara, TITIK buah per detik (0..1, relatif ke bagian terkeras)."""
    n = SR // TITIK
    y = np.abs(x).max(0)
    y = y[:max(1, len(y) // n) * n]
    y = y.reshape(-1, n).max(1) if len(y) >= n else y[:1]
    return y / max(1e-6, y.max())


def gelombang(p, v, w, z, h, k=1.):
    """Topeng (h, w) batang suara: kolom pertama di detik v, z piksel per detik; k = pengali tinggi (angka, atau satu per kolom)."""
    i = ((v + np.arange(w + 1) / z) * TITIK).astype(int).clip(0, len(p) - 1)
    y = np.maximum.reduceat(p, i)[:-1]
    y = np.minimum(1, np.where(np.arange(w) / z + v < len(p) / TITIK, y, 0) * k)
    return np.arange(h, 0, -1)[:, None] <= (y * (h - 1))[None] + .5


SATU = SatuSaja(AKAR)


class Pekerja(threading.Thread):
    """Satu antrean kerja berat; permintaan gambar yang sudah basi dilewati."""

    def __init__(s, app):
        super().__init__(daemon=True)
        s.app, s.q, s.gambar_no, s.bekerja = app, queue.Queue(), 0, False

    def kerja(s, fn, selesai=None, gambar=False):
        if gambar:
            s.gambar_no += 1
        s.q.put((fn, selesai, s.gambar_no if gambar else None))

    def run(s):
        while not DITUTUP.is_set():
            s.bekerja = False
            fn, selesai, no = s.q.get()
            if no is not None and no != s.gambar_no:
                continue
            s.bekerja = True
            try:
                h = fn()
                if selesai:
                    s.app.ui(selesai, h)
            except Exception as e:
                traceback.print_exc()
                s.app.ui(s.app.gagal, e)
        s.bekerja = False


class App(tk.Tk):
    def __init__(s):
        super().__init__()
        gc.disable()                                           # gambar Tk hanya boleh dibuang di utas utama: dibersihkan oleh pantau()
        s.jam_bersih = 0.
        s.withdraw()
        s.title("Editor Video")
        s.configure(bg=DASAR)
        s.ikon = tk.PhotoImage(file=Path(__file__).with_name("ikon.png"))
        s.iconphoto(True, s.ikon)
        s.P = s.A = None
        s.nama = ""
        s.pesan = queue.Queue()
        s.dir = Path(tempfile.mkdtemp(prefix="editor_video_"))
        s.main = s.ekspor_proses = s.raw = s.pilihan = None
        s.utas_ekspor, s.ada_galat, s.tb_jendela = None, False, {}
        s.t, s.kotor, s.sibuk, s.memuat, s.versi = 0., False, False, False, 0      # versi: naik tiap suara atau klip berubah
        s.mengukur = False                                     # keras campuran sedang diukur di belakang
        s.gen, s.lama_siap = 0, .3                             # nomor susunan yang disiapkan untuk diputar; lamanya menyiapkan gambar (detik)
        s.no_proyek, s.W, s.H, s.baris = 0, 270, 480, {}
        s.film, s.gel, s.contoh = {}, {}, {}                   # bahan gambar: cuplikan video, puncak suara, contoh template
        s.z, s.gx, s.gy, s.pegang, s.pk, s.sfx_geser = None, 0, 0, None, None, None
        s.klip_pilih, s.frasa_pilih, s.riwayat, s.depan, s.lukis_no = None, None, [], [], None
        s.magnet, s.ed, s.tepi_lain, s.garis_magnet = True, None, None, None      # tepi tujuan magnet selama satu seretan; detik yang sedang ditempeli
        s.banyak, s.kotak, s.gosok, s.vo_pilih = set(), None, False, None      # pilih banyak: {("klip"/"teks"/"sfx", nomor/kunci)}; kotak seleksi yang sedang diseret
        s.penuh = None                                         # jendela pemutar layar penuh
        s.ujung = 0.                                           # akhir blok paling kanan; audio boleh lebih panjang dari video
        s.lapisan, s.trim = [0], None                          # nomor lapisan audio yang terpakai, dari atas; ujung audio yang sedang diseret
        s.tarik = None                                         # lapisan audio yang tingginya sedang ditarik
        s.semua, s.gaya_jam = True, 0.                         # "Terapkan ke semua" di pengaturan teks
        try:
            s.pilihan_app = dict(json.loads(PILIHAN.read_text(encoding="utf-8")))
        except (OSError, ValueError, TypeError):
            s.pilihan_app = {}
        s.tunda, s.jejak, s.kosong = {}, None, None            # simpanan yang gagal ditulis; sidik berkas project; folder project kosong yang terbuka
        s.gaya()
        s.susun()
        s.pekerja, s.latar = Pekerja(s), Pekerja(s)
        s.pekerja.start()
        s.latar.start()
        s.protocol("WM_DELETE_WINDOW", s.tutup)
        for tombol, fn in (("<space>", s.putar), ("<Delete>", s.hapus), ("<BackSpace>", s.hapus), ("<Control-z>", s.urungkan), ("<Control-Shift-Z>", s.ulangi), ("<Control-y>", s.ulangi),
                           ("<Key-s>", s.potong), ("<Control-b>", s.potong), ("<Key-q>", lambda: s.buang_sisi("kiri")), ("<Key-w>", lambda: s.buang_sisi("kanan")),
                           ("<Return>", lambda: s.edit_teks()), ("<F2>", lambda: s.edit_teks()), ("<Key-o>", s.ganti_overlay), ("<Key-f>", s.layar_penuh), ("<F11>", s.layar_penuh), ("<Control-a>", s.pilih_semua), ("<Escape>", lambda: s.P and s.pilih_lain(None)), ("<Control-i>", s.impor), ("<Control-n>", s.proyek_baru), ("<Control-o>", s.dialog_buka), ("<Control-e>", s.buka_ekspor),
                           ("<Left>", lambda: s.langkah_bingkai(-1 / 30)), ("<Right>", lambda: s.langkah_bingkai(1 / 30)), ("<Home>", lambda: s.ke(0)), ("<End>", lambda: s.P and s.ke(s.P.total))):
            s.bind(tombol, lambda e, fn=fn: None if isinstance(e.widget, (tk.Entry, ttk.Entry, tk.Text)) else fn())
        s.bind("<Button-1>", s.lepas_angka, add="+")
        s.after(15, s.pompa)
        a = wintypes.RECT()
        ctypes.windll.user32.SystemParametersInfoW(0x30, 0, ctypes.byref(a), 0)      # layar tanpa taskbar
        L, T = a.right - a.left, a.bottom - a.top
        s.geometry(f"{L * 5 // 6}x{T * 5 // 6}+{a.left + L // 12}+{a.top + T // 16}")
        s.minsize(min(1100, L - 40), min(660, T - 40))
        s.update_idletasks()
        exe = Path(__file__).resolve().parents[2] / "Editor Video.exe"
        if exe.exists():
            identitas_taskbar(int(s.wm_frame(), 16), "Anim.EditorVideo", f'"{exe}"', "Editor Video", f"{exe},0")
        s.jendela = Jendela(int(s.wm_frame(), 16), lambda *a: s.ui(s.dilepas, *a))
        SATU.tandai(int(s.wm_frame(), 16))
        s.state("zoomed")
        s.proyek = s.cari_proyek()
        s.isi_proyek()
        s.lib_pindai()
        if s.minta_buka():
            s.after(1000, s.pantau)
        elif s.proyek:
            s.after(50, lambda: s.buka(s.pilihan_app.get("terakhir") if s.pilihan_app.get("terakhir") in s.proyek else next(iter(s.proyek))))
            s.after(1000, s.pantau)
        else:
            s.after(50, s.proyek_baru)
            s.after(1000, s.pantau)

    # ------------------------------------------------------------ tampilan
    def gaya(s):
        g = ttk.Style(s)
        g.theme_use("clam")
        g.configure(".", background=PANEL, foreground=TERANG, fieldbackground=DASAR, bordercolor=GARIS, lightcolor=PANEL, darkcolor=PANEL, troughcolor=PANEL, font=HURUF, insertcolor=TERANG)
        g.configure("Treeview", background=PANEL, fieldbackground=PANEL, foreground=TERANG, rowheight=26, borderwidth=0)
        g.layout("Treeview", [("Treeview.treearea", {"sticky": "nswe"})])
        g.configure("Treeview.Heading", background=PANEL, foreground=REDUP, relief="flat", borderwidth=0)
        g.map("Treeview.Heading", background=[("active", PANEL)])
        g.map("Treeview", background=[("selected", TOMBOL)], foreground=[("selected", AKSEN)])
        for w in ("Vertical", "Horizontal"):                   # batang gulir tipis tanpa panah
            g.layout(f"{w}.TScrollbar", [(f"{w}.Scrollbar.trough", {"sticky": "nswe", "children": [(f"{w}.Scrollbar.thumb", {"expand": 1, "sticky": "nswe"})]})])
            g.configure(f"{w}.TScrollbar", background=SOROT, bordercolor=PANEL, lightcolor=SOROT, darkcolor=SOROT, gripcount=0, arrowsize=8, width=8)
            g.map(f"{w}.TScrollbar", background=[("disabled", PANEL), ("active", "#6a6a6a")], lightcolor=[("disabled", PANEL)], darkcolor=[("disabled", PANEL)])

    def menu(s, *isi):
        """isi: (label, fungsi[, tombol pintas]) atau None untuk garis pemisah."""
        m = tk.Menu(s, tearoff=0, bg="#333333", fg=TERANG, activebackground=SOROT, activeforeground=TERANG, disabledforeground=MATI, bd=0, relief="flat", font=HURUF)
        for q in isi:
            m.add_separator() if q is None else m.add_command(label="  " + q[0] + "  ", command=q[1], accelerator=q[2] if len(q) > 2 else "")
        return m

    def buka_menu(s, w, *isi):
        s.menu(*isi).tk_popup(w.winfo_rootx(), w.winfo_rooty() + w.winfo_height() + 2)

    def label(s, induk, teks="", warna=TERANG, **k):
        return tk.Label(induk, text=teks, bg=induk.cget("bg"), fg=warna, font=k.pop("font", HURUF), bd=0, **k)

    def susun(s):
        s.status, s.judul = tk.StringVar(value="Membuka…"), tk.StringVar(value="Editor Video")
        s.susun_judul()
        v = s.belah = tk.PanedWindow(s, orient="vertical", bg=DASAR, bd=0, sashwidth=6, sashrelief="flat", opaqueresize=True)
        v.pack(fill="both", expand=True, padx=(8, 8), pady=(0, 8))
        h = tk.PanedWindow(v, orient="horizontal", bg=DASAR, bd=0, sashwidth=6, sashrelief="flat", opaqueresize=True)
        kiri, tengah, kanan, bawah = Panel(h, atas=KEPALA), Panel(h, atas=KEPALA), Panel(h, atas=KEPALA), Panel(v)
        h.add(kiri, width=430, minsize=330, stretch="never")
        h.add(tengah, minsize=300, stretch="always")
        h.add(kanan, width=368, minsize=300, stretch="never")
        v.add(h, minsize=260, stretch="always")
        v.add(bawah, height=400, minsize=180, stretch="never")
        s.susun_kiri(kiri)
        s.susun_pemutar(tengah)
        s.susun_kanan(kanan)
        s.susun_garis(bawah)
        s.susun_ekspor()

    def susun_judul(s):
        f = tk.Frame(s, bg=DASAR, height=36)
        f.pack(fill="x")
        f.pack_propagate(False)
        s.logo = ImageTk.PhotoImage(Image.open(Path(__file__).with_name("ikon.png")).convert("RGBA").resize((18, 18), Image.LANCZOS))
        tk.Label(f, image=s.logo, bg=DASAR, bd=0).pack(side="left", padx=(12, 6))
        s.label(f, "Editor Video", font=("Segoe UI Semibold", 9)).pack(side="left", padx=(0, 12))
        m = Tombol(f, None, "bawah", "Menu", "isi", tinggi=22, px=12)
        m.perintah = lambda: s.buka_menu(m, ("Project baru", s.proyek_baru, "Ctrl+N"), ("Buka project…", s.dialog_buka, "Ctrl+O"), ("Ganti nama project", s.ganti_nama), ("Impor file…", s.impor, "Ctrl+I"), ("Buka folder project", lambda: s.P and os.startfile(s.P.akar)), None,
                                         ("Kembalikan video utuh", s.klip_utuh), ("Samakan teks ke video lain…", s.salin_teks), None, ("Ekspor…", s.buka_ekspor, "Ctrl+E"), None, ("Tutup", s.tutup))
        m.pack(side="left")
        s.l_simpan = s.label(f, warna=MATI)
        s.l_simpan.pack(side="left", padx=(14, 0))
        s.label(f, warna=REDUP, textvariable=s.status).pack(side="left", padx=14)
        for ikon, fn, tip in (("tutup", s.tutup, "Tutup"), ("maks", s.maksimal, "Perbesar"), ("mini", s.iconify, "Kecilkan")):
            b = s.tb_jendela[ikon] = Tombol(f, fn, ikon, lebar=38, tinggi=30, px=14, tip=tip)
            b.pack(side="right", padx=1)
        s.tb_buka_ekspor = Tombol(f, s.buka_ekspor, "ekspor", "Ekspor", "utama", tinggi=22, px=14)
        s.tb_buka_ekspor.pack(side="right", padx=(8, 14))
        j = s.label(f, textvariable=s.judul, font=("Segoe UI Semibold", 9))
        j.place(relx=.5, rely=.5, anchor="center")
        f.bind("<Button-1>", lambda e: s.jendela.seret())
        f.bind("<Double-Button-1>", lambda e: s.maksimal())
        s.bar, s.l_judul = f, j
        j.configure(cursor="xterm")
        j.bind("<Button-1>", lambda e: s.ganti_nama())

    def maksimal(s):
        s.state("normal" if s.state() == "zoomed" else "zoomed")

    def kepala_panel(s, induk, teks=""):
        f = tk.Frame(induk, bg=KEPALA, height=40)
        f.pack(fill="x")
        f.pack_propagate(False)
        q = s.label(f, teks)
        q.pack(side="left", padx=12)
        return f, q

    # ------------------------------------------------------------ panel kiri: media, audio, teks, keterangan
    def susun_kiri(s, induk):
        bar = tk.Frame(induk, bg=KEPALA, height=46)
        bar.pack(fill="x")
        bar.pack_propagate(False)
        s.tb_tab, s.nav, s.halaman = {}, {}, {}
        for n in ("Media", "Audio", "Teks", "Keterangan"):
            b = Tombol(bar, lambda n=n: s.tab(n), n.lower(), n, "tab", lebar=50, tinggi=44, px=18)
            b.pack(side="left", padx=(6, 0))
            s.tb_tab[n] = b
        s.badan = tk.Frame(induk, bg=PANEL)
        s.badan.pack(fill="both", expand=True)
        s.s_nav = tk.Frame(s.badan, bg=PANEL, width=118)
        s.s_nav.pack(side="left", fill="y")
        s.s_nav.pack_propagate(False)
        tk.Frame(s.badan, bg=DASAR, width=1).pack(side="left", fill="y")
        s.wadah = tk.Frame(s.badan, bg=PANEL)
        s.wadah.pack(side="left", fill="both", expand=True, padx=(10, 6), pady=(10, 6))
        s.hal_media()
        s.hal_library()
        s.hal_audio()
        s.hal_teks()
        s.hal_keterangan()
        s.tab_kini = None
        s.tab("Media")

    NAV = {"Media": ("Media", "Project"), "Audio": ("Library SFX", "Library BGM", "Efek suara", "Musik"), "Teks": ("Subtitle", "Teks hook", "Teks Arab"), "Keterangan": ("Template", "Impor file")}

    def tab(s, n, sub=None):
        """Buka tab n di panel kiri; sub = pilihan di navigasi sampingnya."""
        s.tab_kini, s.sub_kini = n, sub or s.nav.get(n) or s.NAV[n][0]
        s.nav[n] = s.sub_kini
        for k, b in s.tb_tab.items():
            b.atur(aktif=k == n)
        for w in s.s_nav.winfo_children():
            w.destroy()
        for q in s.NAV[n]:
            Tombol(s.s_nav, lambda q=q: s.tab(n, q), teks=q, gaya="nav", lebar=100, tinggi=26, aktif=q == s.sub_kini, rata="kiri").pack(pady=(10 if q == s.NAV[n][0] else 4, 0))
        kunci = n if n == "Teks" else s.sub_kini
        for k, w in s.halaman.items():
            if k == kunci:
                w.pack(fill="both", expand=True)
            else:
                w.pack_forget()
        if n == "Teks":
            if s.jenis.get() != s.sub_kini:
                s.jenis.set(s.sub_kini)
                s.ganti_jenis()
            s.isi_teks()
            s.kanan("teks")

    def halaman_baru(s, nama):
        s.halaman[nama] = tk.Frame(s.wadah, bg=PANEL)
        return s.halaman[nama]

    def hal_media(s):
        f = s.halaman_baru("Media")
        a = tk.Frame(f, bg=PANEL)
        a.pack(fill="x")
        Tombol(a, s.impor, "impor", "Impor", "isi", tinggi=26, px=14, tip="Impor video, audio, .srt, atau .ass (Ctrl+I)").pack(side="left")
        s.label(f, "Semua").pack(anchor="w", pady=(10, 4))
        s.rak = Gulung(f)
        s.rak.pack(fill="both", expand=True)
        s.rak.k.bind("<Configure>", lambda e: s.after_idle(s.isi_media), add="+")
        s.lebar_rak = 0
        f = s.halaman_baru("Project")
        a = tk.Frame(f, bg=PANEL)
        a.pack(fill="x", pady=(0, 10))
        Tombol(a, s.proyek_baru, "impor", "Project baru", "isi", tinggi=26, px=14).pack(side="left")
        Tombol(a, s.dialog_buka, "film", "Buka…", "isi", tinggi=26, px=14, tip="Pilih dari project terakhir, dengan gambarnya (Ctrl+O)").pack(side="left", padx=6)
        s.rak_proyek = Gulung(f)
        s.rak_proyek.pack(fill="both", expand=True)

    def isi_proyek(s):
        s.rak_proyek.kosongkan()
        for n in s.proyek:
            Tombol(s.rak_proyek.isi, lambda n=n: s.buka(n), "film", s.nama_tampil(n), "nav", lebar=230, tinggi=30, px=15, aktif=n == s.nama, rata="kiri").pack(anchor="w", pady=2)

    def isi_media(s, paksa=False):
        """Kartu bahan: video sumber, SFX tambahan, dan musik."""
        w = s.rak.k.winfo_width()
        if not s.P or w < 60 or (w == s.lebar_rak and not paksa):
            return
        s.lebar_rak = w
        n = max(2, w // 118)
        l = (w - 8 * (n - 1) - 4) // n
        s.rak.kosongkan()
        s.kartu = []
        P, L = s.P, []
        for i, (f, awal, d) in enumerate(P.sumber()):
            L.append(("video", Path(f), d, any(awal - 1e-3 <= a < awal + d for a, _ in P.klip), i))
        for f in dict.fromkeys([*([s.A["musik_file"]] if s.A["musik_file"] else []), *(q["file"] for q in s.A["tambah"])]):
            L.append(("audio", Path(f), len(s.gel[f]) / TITIK if f in s.gel else 0, True, f))
        for i, (jenis, f, d, pakai, kunci) in enumerate(L):
            im = Image.new("RGB", (l, 66), "#161616" if jenis == "video" else F_AUDIO)
            if jenis == "video" and s.film.get(kunci) is not None:
                b = s.film[kunci]
                b = Image.fromarray(b[min(len(b) - 1, 1)])
                b = b.resize((round(66 * b.width / b.height), 66))
                im.paste(b, ((l - b.width) // 2, 0))
            elif kunci in s.gel and jenis == "audio":
                y = gelombang(s.gel[kunci], 0, l, l / max(.1, d), 34)
                a = np.asarray(im).copy()
                a[26:60][y] = warna(F_GEL)
                im = Image.fromarray(a)
            g = ImageDraw.Draw(im, "RGBA")
            for teks, x, rata in ((("Ditambahkan", 4, "lt"),) if pakai else ()) + ((menit(d)[:-2].rjust(4, "0"), l - 4, "rt"),):
                k = g.textbbox((x, 5), teks, font=huruf(10), anchor=rata)
                g.rectangle((k[0] - 3, k[1] - 3, k[2] + 3, k[3] + 3), fill=(0, 0, 0, 150))
                g.text((x, 5), teks, font=huruf(10), fill="white", anchor=rata)
            k = tk.Frame(s.rak.isi, bg=PANEL)
            k.grid(row=i // n, column=i % n, padx=(0, 8 if (i + 1) % n else 0), pady=(0, 10), sticky="nw")
            foto = ImageTk.PhotoImage(im)
            s.kartu.append(foto)
            q = tk.Label(k, image=foto, bd=0, bg=PANEL)
            q.pack()
            s.label(k, muat_teks(f.name, l), REDUP).pack(anchor="w", pady=(3, 0))
            if jenis == "video":
                b = Tombol(k, lambda f=f: s.tambah_klip([f]), "impor", tinggi=20, px=16, tip="Tambahkan ke garis waktu")
            else:
                b = Tombol(k, lambda f=f: s.masuk_sfx(f, s.t), "impor", tinggi=20, px=16, tip="Tambahkan sebagai SFX di garis putih")
            b.place(x=l - 4, y=62, anchor="se")
            q.bind("<B1-Motion>", lambda e: s.configure(cursor="plus"))
            q.bind("<ButtonRelease-1>", lambda e, f=f: s.kartu_lepas(e, f))

    def kartu_lepas(s, e, f):
        s.configure(cursor="")
        if s.winfo_containing(e.x_root, e.y_root) is s.tl:
            s.dilepas([str(f)], e.x_root, e.y_root)

    # ------------------------------------------------------------ library
    def hal_library(s):
        s.lib = {"sfx": [], "bgm": []}
        s.lib_w, s.lib_seret, s.lib_no = {}, None, 0
        try:
            s.lib_folder = [q for q in json.loads(LIBRARY.read_text(encoding="utf-8")) if q["jenis"] in s.lib and q["path"]]
        except (OSError, ValueError, KeyError, TypeError):
            s.lib_folder = []
        for j, nama in (("sfx", "Library SFX"), ("bgm", "Library BGM")):
            f = s.halaman_baru(nama)
            a = tk.Frame(f, bg=PANEL)
            a.pack(fill="x")
            Tombol(a, lambda j=j: s.lib_tambah_folder(j), "impor", "Tambah folder", "isi", tinggi=26, px=14, tip=f"Masukkan satu folder {j.upper()} (beserta isinya) ke library").pack(side="left")
            m = Tombol(a, None, "bawah", "Folder", "isi", tinggi=26, px=12)
            m.perintah = lambda j=j, m=m: s.buka_menu(m, *s.lib_menu(j))
            m.pack(side="left", padx=6)
            cari = tk.StringVar()
            e = tk.Entry(f, textvariable=cari, bg=DASAR, fg=TERANG, insertbackground=TERANG, relief="flat", font=HURUF, highlightthickness=1, highlightbackground=GARIS, highlightcolor=AKSEN)
            r = tk.Frame(f, bg=PANEL)
            r.pack(fill="x", pady=(10, 6))
            s.label(r, "Cari", REDUP).pack(side="left", padx=(0, 8))
            e.pack(in_=r, side="left", fill="x", expand=True, ipady=3)
            e.lift()
            b = tk.Frame(f, bg=PANEL)
            b.pack(side="bottom", fill="x", pady=(6, 0))
            Tombol(b, lambda j=j: s.lib_masuk(j), "plus", "Ke timeline", "utama", tinggi=26, px=13, tip="Tambahkan di garis putih" if j == "sfx" else "Musik pertama jadi musik latar; berikutnya masuk sebagai lapisan audio di garis putih").pack(side="left")
            Tombol(b, s.lib_diam, "jeda", tinggi=26, px=13, tip="Hentikan suara").pack(side="left", padx=4)
            ket = s.label(b, warna=REDUP)
            ket.pack(side="left", padx=4)
            t = tk.Frame(f, bg=PANEL)
            t.pack(fill="both", expand=True)
            w = ttk.Treeview(t, columns=("dur", "asal"), show="tree headings", height=3, selectmode="extended")
            for k, h, l in (("#0", "Nama", 150), ("dur", "Panjang", 58), ("asal", "Asal", 80)):
                w.heading(k, text=h, anchor="w")
                w.column(k, width=l, minwidth=40, anchor="w", stretch=k != "dur")
            g = ttk.Scrollbar(t, command=w.yview)
            w.configure(yscrollcommand=g.set)
            g.pack(side="right", fill="y")
            w.pack(fill="both", expand=True)
            w.bind("<ButtonPress-1>", lambda e, j=j: s.lib_tekan(e, j))
            w.bind("<B1-Motion>", lambda e, j=j: s.lib_gerak(e, j))
            w.bind("<ButtonRelease-1>", lambda e, j=j: s.lib_lepas(e, j))
            w.bind("<Double-1>", lambda e, j=j: (s.lib_kena(e, j) and s.lib_masuk(j), "break")[1])
            w.bind("<Return>", lambda e, j=j: (s.lib_masuk(j), "break")[1])
            s.lib_w[j] = {"w": w, "ket": ket, "cari": cari, "baris": {}}
            cari.trace_add("write", lambda *_, j=j: s.lib_isi(j))

    def lib_pindai(s):
        """Baca ulang isi library di belakang layar."""
        s.lib_no += 1
        no, folder = s.lib_no, list(s.lib_folder)
        for q in s.lib_w.values():
            q["ket"].configure(text="Memindai…")

        def jadi(h):
            if no == s.lib_no:
                s.lib = h
                for j in s.lib:
                    s.lib_isi(j)

        def kerja():
            try:
                s.ui(jadi, perpustakaan.pindai(AKAR, folder, LIBRARY.with_name("library_simpanan.json")))
            except Exception as e:
                traceback.print_exc()
                s.ui(s.gagal, e)
        threading.Thread(target=kerja, daemon=True).start()

    def lib_isi(s, j):
        """Isi daftar; bunyi bernama sama dikumpulkan di satu baris yang bisa dibuka."""
        q = s.lib_w[j]
        w, cari = q["w"], q["cari"].get().lower().split()
        w.delete(*w.get_children())
        q["baris"], n, induk = {}, 0, {}
        for b in s.lib[j]:
            if not all(k in f"{b['nama']} {b['asal']}".lower() for k in cari):
                continue
            k = b["nama"].lower()
            i = w.insert(induk.get(k, ""), "end", text=b["nama"], values=(menit(b["dur"]), b["asal"]))
            q["baris"][i] = b
            induk.setdefault(k, i)
            n += 1
        for i in induk.values():
            if w.get_children(i):
                w.item(i, text=f"{w.item(i, 'text')} ({len(w.get_children(i)) + 1})")
        q["ket"].configure(text=f"{n} {'bunyi' if j == 'sfx' else 'musik'}" if n else "Tidak ada yang cocok" if cari else "Masih kosong")

    def lib_menu(s, j):
        L = [q for q in s.lib_folder if q["jenis"] == j]
        return (("Pindai ulang", s.lib_pindai), None, ("Bawaan: semua " + j.upper() + " di repo", lambda: os.startfile(AKAR)),
                *((f"Lepas dari library: {q['path']}" + ("" if Path(q["path"]).is_dir() else " (tidak ditemukan)"), lambda q=q: s.lib_lepas_folder(q)) for q in L))

    def lib_simpan(s, folder):
        tulis_utuh(LIBRARY, json.dumps(folder, ensure_ascii=False, indent=1).encode("utf-8"))
        s.lib_folder = folder
        s.lib_pindai()

    def lib_tambah_folder(s, j):
        d = filedialog.askdirectory(parent=s, title=f"Pilih folder {j.upper()}", mustexist=True)
        if not d:
            return
        p = Path(d).resolve()
        if p == Path(p.anchor) or p == AKAR.resolve():
            return s.gagal(ValueError("Pilih folder audionya langsung, bukan seluruh drive atau seluruh repo."))
        if any(Path(q["path"]) == p and q["jenis"] == j for q in s.lib_folder):
            return s.status.set("Folder itu sudah ada di library")
        s.lib_simpan([*s.lib_folder, {"path": str(p), "jenis": j}])
        s.status.set(f"Folder {p.name} masuk ke library")

    def lib_lepas_folder(s, q):
        s.lib_simpan([x for x in s.lib_folder if x != q])
        s.status.set("Folder dilepas dari library. File-nya tidak dihapus")

    def lib_kena(s, e, j):
        w = s.lib_w[j]["w"]
        return "" if "indicator" in w.identify_element(e.x, e.y) else w.identify_row(e.y)

    def lib_tekan(s, e, j):
        """Shift / Ctrl = pilih banyak. Menekan salah satu yang sudah terpilih tidak melepas yang lain, supaya bisa diseret bersama."""
        w, i = s.lib_w[j]["w"], s.lib_kena(e, j)
        s.lib_seret = None if e.state & 5 else (i, e.x_root, e.y_root, False)
        if i and not e.state & 5 and len(w.selection()) > 1 and i in w.selection():
            w.focus_set()
            return "break"

    def lib_gerak(s, e, j):
        q = s.lib_seret
        if q and q[0] and not q[3] and abs(e.x_root - q[1]) + abs(e.y_root - q[2]) > 8:
            s.lib_seret = (*q[:3], True)
            s.configure(cursor="plus")

    def lib_lepas(s, e, j):
        q, s.lib_seret = s.lib_seret, None
        s.configure(cursor="")
        if not q or not q[0]:
            return
        if not q[3]:
            s.lib_w[j]["w"].selection_set(q[0])
            return s.lib_dengar(j, q[0])
        if s.P and s.winfo_containing(e.x_root, e.y_root) is s.tl:
            s.lib_masuk(j, q[0], s.tl_waktu(e.x_root - s.tl.winfo_rootx()))

    def lib_diam(s):
        s.lib_putar = None                                     # suara yang masih disiapkan tidak jadi diputar
        winsound.PlaySound(None, 0)

    def lib_dengar(s, j, i):
        b = s.lib_w[j]["baris"].get(i)
        if not b or s.sibuk:
            return
        s.tutup_edit()
        s.lib_putar = tanda = object()
        w = s.dir / f"main_satu{time.time_ns()}.wav"

        def buat():
            if s.lib_putar is tanda:
                subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(b["file"]), "-vn", "-t", "60", "-ac", "2", "-ar", str(SR), str(w)], check=True)

        def main(_):
            if s.lib_putar is tanda and w.exists():
                winsound.PlaySound(str(w), winsound.SND_FILENAME | winsound.SND_ASYNC)
        s.latar.kerja(buat, main)

    def lib_masuk(s, j, i=None, t=None):
        """Tambahkan ke timeline: SFX di garis putih (atau tempat dilepas), BGM jadi musik latar."""
        if not s.P or s.sibuk or s.ekspor_proses:
            return s.status.set("Buka project dulu" if not s.P else "Tunggu proses yang sedang berjalan selesai dulu")
        p = s.lib_w[j]["w"].selection()
        L = [s.lib_w[j]["baris"][q] for q in (p if not i or i in p else (i,)) if q in s.lib_w[j]["baris"]]
        if j == "sfx" and len(L) > 1:
            return s.lib_masuk_banyak(L, s.t if t is None else t)
        b = L[0] if L else None
        if not b:
            return s.status.set("Pilih dulu satu di daftar")
        if not b["file"].exists():
            return s.gagal(FileNotFoundError(f"File tidak ditemukan lagi: {b['file']}\n\nPakai Folder > Pindai ulang."))
        s.lib_diam()
        if j == "bgm" and s.ada_musik():                       # sudah ada musik: jadi lapisan baru, seperti CapCut
            s.masuk_sfx(b["file"], s.t if t is None else t, musik=True)
            return s.status.set("Musik masuk sebagai lapisan audio baru")
        if j == "bgm":
            s.ganti_musik(str(b["file"]))
            return s.status.set(f"Musik latar: {b['nama']}")
        t = s.t if t is None else t
        s.masuk_sfx(b["file"], t)
        s.status.set(f"SFX {b['nama']} masuk di {menit(t)}")

    def lib_masuk_banyak(s, L, t):
        """Beberapa SFX sekaligus: berurutan mulai detik t, langsung terpilih semua, satu langkah Ctrl+Z."""
        hilang = [b["nama"] for b in L if not b["file"].exists()]
        L = [b for b in L if b["file"].exists()]
        if not L:
            return
        s.lib_diam()
        s.catat("SFX", "A")
        n = len(s.A["tambah"])
        for b in L:
            s.masuk_sfx(b["file"], min(t, s.P.total - .05), catat=False)
            t += min(20, b["dur"] or 1)
        s.pilih_banyak({("sfx", f"tambah{n + i}") for i in range(len(L))} & {("sfx", k) for k in s.baris})
        s.status.set(f"{len(L)} SFX masuk berurutan" + (f"; tidak ditemukan: {', '.join(hilang)}" if hilang else ""))

    def hal_audio(s):
        f = s.halaman_baru("Efek suara")
        a = tk.Frame(f, bg=PANEL)
        a.pack(fill="x", pady=(0, 8))
        Tombol(a, s.tambah_sfx, "impor", "Tambah SFX", "isi", tinggi=26, px=14).pack(side="left")
        Tombol(a, s.dengar, "putar", "Dengarkan", "isi", tinggi=26, px=11).pack(side="left", padx=6)
        k = {"on": ("Nyala", 46), "t": ("Detik", 50), "nama": ("Bunyi", 90), "kata": ("Kata VO", 60), "db": ("Volume", 52)}
        t = tk.Frame(f, bg=PANEL)
        t.pack(fill="both", expand=True)
        s.tabel = ttk.Treeview(t, columns=list(k), show="headings", height=3, selectmode="extended")
        for n, (j, w) in k.items():
            s.tabel.heading(n, text=j, anchor="w")
            s.tabel.column(n, width=w, minwidth=30, anchor="w", stretch=n in ("nama", "kata"))
        g = ttk.Scrollbar(t, command=s.tabel.yview)
        s.tabel.configure(yscrollcommand=g.set)
        g.pack(side="right", fill="y")
        s.tabel.pack(fill="both", expand=True)
        s.tabel.bind("<<TreeviewSelect>>", lambda e: s.tabel_dipilih())
        s.tabel.bind("<Double-1>", lambda e: s.dengar())
        f = s.halaman_baru("Musik")
        a = tk.Frame(f, bg=PANEL)
        a.pack(fill="x", pady=(0, 12))
        Tombol(a, s.ganti_musik, "impor", "Pakai musik sendiri", "isi", tinggi=26, px=14).pack(side="left")
        Tombol(a, lambda: s.ganti_musik(""), teks="Musik bawaan", gaya="isi", tinggi=26).pack(side="left", padx=6)
        s.nama_musik = s.label(f, warna=TERANG)
        s.nama_musik.pack(anchor="w")
        s.label(f, "Bisa juga lepas file musik langsung ke track musik.", REDUP, wraplength=230, justify="left").pack(anchor="w", pady=8)

    def hal_teks(s):
        f = s.halaman_baru("Teks")
        s.jenis = tk.StringVar(value="Subtitle")
        s.info_teks = s.label(f, warna=REDUP, wraplength=250, justify="left")
        s.info_teks.pack(anchor="w", pady=(0, 6))
        t = tk.Frame(f, bg=PANEL)
        t.pack(fill="both", expand=True)
        s.tabel_teks = ttk.Treeview(t, columns=("t", "teks"), show="headings", height=3, selectmode="extended")
        for n, j, w in (("t", "Waktu", 60), ("teks", "Teks", 160)):
            s.tabel_teks.heading(n, text=j, anchor="w")
            s.tabel_teks.column(n, width=w, anchor="w", stretch=n == "teks")
        g = ttk.Scrollbar(t, command=s.tabel_teks.yview)
        s.tabel_teks.configure(yscrollcommand=g.set)
        g.pack(side="right", fill="y")
        s.tabel_teks.pack(fill="both", expand=True)
        s.tabel_teks.bind("<Double-1>", lambda e: s.tabel_teks.identify_row(e.y) and s.edit_teks(tabel=int(s.tabel_teks.identify_row(e.y))))
        s.tabel_teks.bind("<MouseWheel>", lambda e: s.ed and s.tutup_edit(), add="+")
        for e in ("<ButtonRelease-1>", "<KeyRelease-Up>", "<KeyRelease-Down>"):
            s.tabel_teks.bind(e, lambda e: s.daftar_dipilih())

    def daftar_dipilih(s):
        """Baris di daftar Teks diklik: teksnya terpilih juga di garis waktu, supaya bisa diatur atau dihapus bersama."""
        L = [int(i) for i in s.tabel_teks.selection()]
        if s.ed or not L or not s.P:
            return
        if len(L) == 1 and not s.main:
            s.ke(s.teks_t[L[0]])
        if s.jenis.get() != "Teks hook":
            asal = {s.teks_asal[i] for i in L}
            s.pilih_banyak({("teks", i) for i, q in enumerate(s.P.frasa_asal) if q in asal})
        else:
            s.pilih_lain("teks")

    # ------------------------------------------------------------ ketik ulang teks
    def edit_teks(s, i=None, tabel=None):
        """Kotak ketik di atas blok teks ke-i pada garis waktu, atau di baris `tabel` pada daftar Teks."""
        if not s.P:
            return
        i = s.frasa_pilih if i is None else i
        if tabel is None and (i is None or i >= len(s.P.frasa)) or s.terkunci("teks"):
            return
        if tabel is None:
            asal, (a, b, _) = s.P.frasa_asal[i], s.P.frasa[i]
            s.tutup_edit()                                     # simpan ketikan sebelumnya
            if not s.main:
                s.ke(a + min(.3, (b - a) / 2))
            if s.ed:
                return
            i = next((j for j, q in enumerate(s.P.frasa_asal) if q == asal and abs(s.P.frasa[j][0] - a) < .01), None)
            if i is None:
                return
            if not 0 <= s.X(a) <= s.tl.winfo_width() - 60:
                s.gx += s.X(a) - 60
            s.frasa_pilih = i
            induk = s.tl
        else:
            asal, induk = s.teks_asal[tabel], s.tabel_teks
            s.tutup_edit()
            if s.ed:
                return
        isi = s.P.isi_asal(asal)
        w = tk.Text(induk, height=2 if asal[0] == "kartu" else 1, width=1, wrap="none", undo=True, bg=DASAR, fg=TERANG, insertbackground=TERANG, selectbackground=F_TEKS, font=("Segoe UI", 10), bd=0, padx=6, pady=3,
                    highlightthickness=2, highlightbackground=AKSEN, highlightcolor=AKSEN)
        w.insert("1.0", isi)
        w.edit_reset()
        w.tag_add("sel", "1.0", "end-1c")
        s.ed = {"w": w, "asal": asal, "isi": isi, "i": i if tabel is None else None, "baris": tabel}
        s.letak_edit()
        for t, fn in (("<Return>", lambda: s.tutup_edit()), ("<KP_Enter>", lambda: s.tutup_edit()), ("<Escape>", lambda: s.tutup_edit(False)), ("<Tab>", lambda: s.edit_lanjut(1)), ("<Shift-Tab>", lambda: s.edit_lanjut(-1))):
            w.bind(t, lambda e, fn=fn: (fn(), "break")[1])
        w.bind("<FocusOut>", lambda e: s.ed and s.ed["w"] is w and s.tutup_edit())
        w.focus_set()
        s.status.set("Enter simpan, Esc batal, Tab ke teks berikutnya. Kosongkan untuk menghapus.")
        s.gambar_garis()

    def letak_edit(s):
        q = s.ed
        if q["i"] is not None:                                 # di garis waktu: selebar bloknya, minimal cukup untuk mengetik
            if q["i"] >= len(s.P.frasa):
                return
            a, b, t = s.P.frasa[q["i"]]
            lebar = int(max(s.X(b) - s.X(a), min(420, huruf(14).getlength(t.replace("\n", " ")) + 60), 200))
            x = max(0, min(s.tl.winfo_width() - lebar, s.X(a)))
            q["w"].place(x=x, y=max(PENGGARIS, s.letak()["teks"][0] - 2), width=lebar)
        else:
            s.tabel_teks.see(str(q["baris"]))
            s.tabel_teks.update_idletasks()
            k = s.tabel_teks.bbox(str(q["baris"]), "teks")
            if k:
                q["w"].place(x=k[0], y=min(k[1] - 1, s.tabel_teks.winfo_height() - q["w"].winfo_reqheight()), width=k[2])

    def edit_lanjut(s, d):
        """Simpan, lalu buka teks sesudah / sebelumnya."""
        q = s.ed
        L = s.P.frasa if q["i"] is not None else s.teks_t
        n, kosong = len(L), not q["w"].get("1.0", "end").strip()
        i = q["i"] if q["i"] is not None else q["baris"]
        akhir = s.P.frasa[i][1] if q["i"] is not None else None
        if not s.tutup_edit():
            return
        if akhir is not None:                                  # jumlah blok bisa berubah: cari menurut waktunya
            L = s.P.frasa
            i = next((j for j, f in enumerate(L) if f[0] >= akhir - .01), len(L)) if d > 0 else i - 1
            if 0 <= i < len(L):
                s.edit_teks(i)
        else:
            i += (0 if kosong else 1 + len(s.teks_t) - n) if d > 0 else -1
            if 0 <= i < len(s.teks_t):
                s.edit_teks(tabel=i)

    def tutup_edit(s, simpan=True):
        """Tutup kotak ketik. False kalau isinya ditolak (kotaknya tetap terbuka, bertepi merah)."""
        q = s.ed
        if not q or q.get("sibuk"):
            return True
        teks = q["w"].get("1.0", "end").strip()
        q["sibuk"] = True
        try:
            if simpan and teks != q["isi"].strip():
                s.ubah_teks(q["asal"], teks)
        except ValueError as e:
            q["sibuk"] = False
            q["w"].configure(highlightbackground="#e5484d", highlightcolor="#e5484d")
            s.status.set(f"Belum tersimpan. {e}")
            return False
        s.ed = None
        q["w"].destroy()
        s.gambar_garis()
        return True

    def ubah_teks(s, asal, teks):
        if s.terkunci("teks"):
            return
        T, ass = s.P.ganti_isi(asal, teks)
        lama = s.potret_teks()
        s.pasang_teks(T, s.P.G["ass"], ass and ass.encode("utf-8-sig"))
        s.riwayat, s.depan = (s.riwayat + [lama])[-100:], []
        s.tb_urung.atur(hidup=True)
        s.tb_ulang.atur(hidup=False)
        s.status.set("Teks diubah" if teks else "Teks dihapus (Ctrl+Z untuk mengembalikan)")

    def potret_teks(s, nama=None):
        """Keadaan teks untuk urungkan: ("teks", teks proyek, nama file .ass, isinya)."""
        nama = nama or s.P.G["ass"]
        return "teks", s.P.teks, nama, (s.P.akar / "postproduction" / nama).read_bytes() if nama else None

    def pasang_teks(s, T, nama, ass):
        """Pasang dan simpan teks; kalau ditolak (kata terlarang, dll.) semuanya kembali seperti semula."""
        P, d = s.P, s.P.akar / "postproduction"
        _, lama, _, ass0 = s.potret_teks(nama)
        if ass is not None:
            tulis_utuh(d / nama, ass)
        P.teks = T
        try:
            P.subtitle(**T, tulis=False)
        except Exception:
            P.teks = lama
            if ass is not None:
                tulis_utuh(d / nama, ass0)
            P.subtitle(**lama, tulis=False)
            raise
        s.banyak = {q for q in s.banyak if q[0] != "teks"}     # nomor teks bisa berubah
        if T != lama:
            p = d / "proyek.json"
            if not p.with_name("proyek_sebelumnya.json").exists():
                shutil.copy2(p, p.with_name("proyek_sebelumnya.json"))
            tulis_utuh(p, json.dumps({**json.loads(p.read_text(encoding="utf-8")), "teks": T}, ensure_ascii=False, indent=1).encode("utf-8"))
        s.frasa_pilih = None
        s.isi_teks()
        s.gambar_garis()
        s.minta_gambar()

    def daftar_teks(s):
        """[(a, b, teks, asal)] untuk jenis teks yang dipilih, di waktu hasil."""
        j, L = s.jenis.get(), [(*q, n) for q, n in zip(s.P.frasa, s.P.frasa_asal)]
        if j == "Teks hook":
            return [] if s.P.G["ass"] else s.P.petakan([(q[0], q[1], q[2].replace("*", ""), ("hook", i)) for i, q in enumerate(s.P.teks["hook"])])
        return [q for q in L if (q[3][0] == "kartu") == (j == "Teks Arab")]

    def isi_teks(s):
        s.tabel_teks.delete(*s.tabel_teks.get_children())
        if not s.P:
            return
        L = s.daftar_teks()
        s.teks_t, s.teks_asal = [a + min(1.2, (b - a) / 2) for a, b, *_ in L], [q[3] for q in L]
        for i, (a, _, t, _) in enumerate(L):
            s.tabel_teks.insert("", "end", iid=str(i), values=(menit(a), t))
        g = s.P.G
        s.info_teks.configure(text=f"Teks dan gaya dari file {g['ass']}" if g["ass"] else f"Template: {g['gaya']['nama']}" if g["gaya"] else f"{len(L)} teks. Klik untuk melompat, klik dua kali untuk mengubah.")

    # ------------------------------------------------------------ template .ass
    def hal_keterangan(s):
        f = s.halaman_baru("Template")
        a = tk.Frame(f, bg=PANEL)
        a.pack(fill="x", pady=(0, 10))
        Tombol(a, s.impor_template, "impor", "Tambah template .ass", "isi", tinggi=26, px=14, tip="Ambil gaya dari file .ass: font, ukuran, warna, outline, posisi, animasi").pack(side="left")
        s.rak_gaya = Gulung(f)
        s.rak_gaya.pack(fill="both", expand=True)
        s.rak_gaya.k.bind("<Configure>", lambda e: s.after_idle(s.isi_template), add="+")
        f = s.halaman_baru("Impor file")
        Tombol(f, lambda: s.impor((".srt", ".ass", ".ssa")), "impor", "Impor subtitle", "isi", tinggi=26, px=14).pack(anchor="w")
        s.label(f, "File .ass: pilih dipakai utuh (teks dan gayanya persis seperti di file) atau diambil gayanya saja untuk subtitle yang sudah ada.\n\nFile .srt: hanya mengganti teks. Gayanya mengikuti template.", REDUP, wraplength=240, justify="left").pack(anchor="w", pady=12)
        s.info_ass = s.label(f, wraplength=240, justify="left")
        s.info_ass.pack(anchor="w")
        s.tb_lepas = Tombol(f, s.lepas_ass, teks="Kembali ke subtitle project", gaya="isi", tinggi=26)

    def isi_template(s, paksa=False):
        w = s.rak_gaya.k.winfo_width()
        kunci = (w, s.P and json.dumps(s.P.G, sort_keys=True))
        if not s.P or w < 60 or (kunci == getattr(s, "kunci_gaya", None) and not paksa):
            return
        s.kunci_gaya = kunci
        s.rak_gaya.kosongkan()
        s.foto_gaya, l = [], (w - 12) // 2
        kini = None if s.P.G["ass"] else s.P.G["gaya"]["nama"] if s.P.G["gaya"] else ""
        for i, f in enumerate([None, *sorted(TEMPLATE.glob("*.ass"), key=lambda f: f.name.lower())]):
            nama = f.stem if f else ""
            aktif = nama == kini
            im = Image.new("RGB", (l, 72), AKSEN if aktif else "#1a1a1a")
            c = s.contoh.get(nama)
            isi = Image.new("RGB", (l - 4, 68), "#1a1a1a")
            if c:
                q = c.resize((l - 4, round(c.height * (l - 4) / c.width)), Image.LANCZOS)
                isi.paste(q, (0, (68 - q.height) // 2))
            im.paste(isi, (2, 2))
            k = tk.Frame(s.rak_gaya.isi, bg=PANEL)
            k.grid(row=i // 2, column=i % 2, padx=(0, 0 if i % 2 else 8), pady=(0, 10), sticky="nw")
            s.foto_gaya.append(ImageTk.PhotoImage(im))
            q = tk.Label(k, image=s.foto_gaya[-1], bd=0, bg=PANEL, cursor="hand2")
            q.pack()
            s.label(k, muat_teks(nama or "Bawaan channel", l), AKSEN if aktif else REDUP).pack(anchor="w", pady=(3, 0))
            q.bind("<Button-1>", lambda e, f=f: s.pakai_template(f))
            if f:
                q.bind("<Button-3>", lambda e, f=f: s.menu(("Pakai", lambda: s.pakai_template(f)), ("Hapus dari daftar", lambda: s.hapus_template(f))).tk_popup(e.x_root, e.y_root))
            if c is None:
                s.contoh[nama] = False                         # sedang dibuat
                s.latar.kerja(lambda f=f: s.buat_contoh(f), lambda im, n=nama: (s.contoh.update({n: im}), s.isi_template(True)))

    def buat_contoh(s, f):
        """Gambar contoh satu template, dirender libass seperti hasil jadinya."""
        from kit import ASS, KOLOM
        try:
            g, t = gaya_dari_ass(f) if f else (None, {"subtitle_ukuran": TEKS["subtitle_ukuran"]})
            kepala = ASS.format(kata=t["subtitle_ukuran"], arab=96, hook=72).replace("PlayResY: 1920", "PlayResY: 460")
            if g:
                st = [*g["style"]]
                st[KOLOM.index("Alignment")] = "5"
                kepala = re.sub(r"(?m)^Style: Kata,.*$", lambda _: "Style: " + ",".join(st), kepala)
            g = g or {"sorot": "33D6FF", "dasar": "FFFFFF", "kapital": True, "tetap": ""}
            a, b = ("CONTOH ", "TEKS") if g["kapital"] else ("Contoh ", "teks")
            p = s.dir / f"contoh{time.time_ns()}.ass"
            p.write_text(kepala + rf"Dialogue: 0,0:00:00.00,0:00:05.00,Kata,,0,0,0,,{{\pos(540,230){g['tetap']}}}{{\c&H{g['sorot'] or g['dasar']}&}}{a}{{\c&H{g['dasar']}&}}{b}" + "\n", encoding="utf-8-sig")
            raw = subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=c=0x1a1a1a:s=1080x460:d=1", "-vf", f"ass={p.name},scale=432:184", "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], cwd=s.dir, capture_output=True).stdout
            p.unlink()
            return Image.frombytes("RGB", (432, 184), raw)
        except (ValueError, OSError):
            return False

    def font_hilang(s, f):
        """Font yang diminta .ass tapi tidak ada di Windows dan tidak tersemat di filenya."""
        D = baca_ass(f)
        ada = {q.lower() for q in tkfont.families(s)}
        dipakai = {g["name"].lstrip("*") for g in D["gaya"]} & {e["style"] for e in D["acara"]} or {D["gaya"][0]["name"]}
        minta = {g["fontname"].lstrip("@") for g in D["gaya"] if g["name"].lstrip("*") in dipakai} | {q.strip() for e in D["acara"] for q in re.findall(r"\\fn([^\\}]+)", e["text"])}
        return [] if D["lain"] else sorted(q for q in minta if q and q.lower() not in ada)

    def tanya(s, judul, isi, *opsi):
        """Kotak dialog gelap; hasilnya nomor tombol yang ditekan, None kalau ditutup."""
        j, hasil = s.kotak_dialog(judul), [None]

        def pilih(i):
            hasil[0] = i
            j.destroy()
        s.label(j.badan, isi, wraplength=400, justify="left").pack(anchor="w", padx=20, pady=(16, 18))
        b = tk.Frame(j.badan, bg=PANEL)
        b.pack(anchor="e", padx=20, pady=(0, 16))
        for i, t in enumerate(opsi):
            Tombol(b, lambda i=i: pilih(i), teks=t, gaya="utama" if i == 0 else "isi", lebar=72).pack(side="left", padx=(8, 0))
        s.tampilkan(j)
        s.wait_window(j)
        return hasil[0]

    def kotak_dialog(s, judul):
        j = tk.Toplevel(s, bg=SOROT)
        j.withdraw()
        j.overrideredirect(True)
        j.badan = tk.Frame(j, bg=PANEL)
        j.badan.pack(fill="both", expand=True, padx=1, pady=1)
        a = tk.Frame(j.badan, bg=KEPALA, height=36)
        a.pack(fill="x")
        a.pack_propagate(False)
        q = s.label(a, judul, font=("Segoe UI Semibold", 9))
        q.pack(side="left", padx=14)
        j.tb_tutup = Tombol(a, j.destroy, "tutup", px=12)
        j.tb_tutup.pack(side="right", padx=6)
        for w in (a, q):
            w.bind("<Button-1>", lambda e: setattr(j, "asal", (e.x_root - j.winfo_x(), e.y_root - j.winfo_y())))
            w.bind("<B1-Motion>", lambda e: j.geometry(f"+{e.x_root - j.asal[0]}+{e.y_root - j.asal[1]}"))
        j.bind("<Escape>", lambda e: j.tb_tutup.perintah())
        # Tk membuat ulang jendelanya tiap kali aplikasi dikecilkan lalu dimunculkan lagi, jadi pemiliknya dipasang ulang
        j.bind("<Map>", lambda e: e.widget is j and j.after_idle(lambda: j.winfo_exists() and milik_jendela(int(j.wm_frame(), 16), int(s.wm_frame(), 16))), add="+")
        return j

    def tampilkan(s, j):
        j.update_idletasks()
        j.geometry(f"+{s.winfo_rootx() + (s.winfo_width() - j.winfo_reqwidth()) // 2}+{s.winfo_rooty() + (s.winfo_height() - j.winfo_reqheight()) // 3}")
        j.transient(s)
        j.deiconify()
        milik_jendela(int(j.wm_frame(), 16), int(s.wm_frame(), 16))      # tanpa ini jendelanya tenggelam di belakang aplikasi
        j.lift()
        j.grab_set()
        j.focus_force()

    def impor_ass(s, f):
        """File .ass: dipakai utuh, atau gayanya saja."""
        if s.terkunci("teks"):
            return
        n, hilang = len(baca_ass(f)["acara"]), s.font_hilang(f)
        isi = f"{f.name} berisi {n} teks.\n\nPakai utuh: teks, waktu, dan gaya persis seperti di file, menggantikan semua teks di video ini.\n\nGaya saja: subtitle yang sekarang tetap, tampilannya mengikuti file ini, dan disimpan sebagai template."
        if hilang:
            isi += f"\n\nFont {', '.join(hilang)} belum terpasang di Windows, jadi akan tampil dengan font pengganti sampai font itu dipasang."
        q = s.tanya("Impor subtitle .ass", isi, *(("Pakai utuh", "Gaya saja", "Batal") if n else ("Gaya saja", "Batal")))
        q = q if n or q is None else q + 1
        if q == 0:
            s.pakai_ass(f)
        elif q == 1:
            s.pakai_template(s.simpan_template(f))

    def pakai_ass(s, f):
        s.tutup_edit()
        P, d = s.P, s.P.akar / "postproduction"
        nama = "impor_" + re.sub(r"[^\w-]+", "-", f.stem) + ".ass"
        if f.resolve() != (d / nama).resolve():
            shutil.copy2(f, d / nama)
        s.ganti_gaya(ass=nama)
        s.status.set(f"{f.name} dipakai utuh")

    def ganti_gaya(s, t=None, **ubah):
        """Terapkan perubahan gaya; kalau gagal, kembali seperti semula."""
        P, lama, t0 = s.P, dict(s.P.G), dict(s.P.t)
        P.t = {**P.t, **(t or {})}
        if ubah.get("ass"):                                    # nomor baris file lama tidak berlaku lagi
            P.t["khusus"] = [q for q in P.t.get("khusus", ()) if q["jenis"] != "ass"]
        P.simpan_gaya(**ubah)
        try:
            P.subtitle(**P.teks, tulis=False)
        except Exception:
            P.t = t0
            P.simpan_gaya(**lama)
            P.subtitle(**P.teks, tulis=False)
            raise
        s.riwayat, s.depan = ([q for q in L if not (isinstance(q[1], dict) and "t" in q[1])] for L in (s.riwayat, s.depan))
        s.simpan_teks()
        s.gaya_berubah()

    def gaya_berubah(s):
        s.tutup_edit(False)
        s.frasa_pilih, s.banyak = None, set()
        s.isi_jenis()
        s.isi_teks()
        s.isi_template()
        g = s.P.G["ass"]
        s.info_ass.configure(text=f"Sedang dipakai: {g}" if g else "")
        if g:
            s.tb_lepas.pack(anchor="w", pady=8)
        else:
            s.tb_lepas.pack_forget()
        s.gambar_garis()
        s.minta_gambar()

    def lepas_ass(s):
        if s.P and not s.terkunci("teks"):
            s.tutup_edit()
            s.ganti_gaya(ass=None)
            s.status.set("Kembali ke subtitle project")

    def simpan_template(s, f):
        TEMPLATE.mkdir(exist_ok=True)
        g, i = TEMPLATE / f"{f.stem}.ass", 2
        while g.exists() and g.read_bytes() != f.read_bytes():
            g, i = TEMPLATE / f"{f.stem}_{i}.ass", i + 1
        if not g.exists():
            shutil.copy2(f, g)
        return g

    def impor_template(s):
        f = filedialog.askopenfilename(title="Pilih template subtitle", filetypes=[("Subtitle ASS", "*.ass *.ssa"), ("Semua file", "*.*")])
        if f and s.P and not s.terkunci("teks"):
            gaya_dari_ass(f)                                   # file rusak: gagal di sini, sebelum disalin
            hilang = s.font_hilang(f)
            s.pakai_template(s.simpan_template(Path(f)))
            if hilang:
                s.tanya("Font belum terpasang", f"Template ini memakai font {', '.join(hilang)} yang belum ada di Windows. Teks tampil dengan font pengganti sampai font itu dipasang.", "Mengerti")

    def pakai_template(s, f):
        """f = file template, None = gaya bawaan channel."""
        if not s.P or s.terkunci("teks"):
            return
        s.tutup_edit()
        kunci = ("subtitle_ukuran", "subtitle_x", "subtitle_y")
        if f is None:
            s.ganti_gaya(s.P.G.get("asal"), gaya=None, ass=None, asal=None)
        else:
            g, t = gaya_dari_ass(f)
            s.ganti_gaya(t, gaya=g and {**g, "awal": t}, ass=None, asal=s.P.G.get("asal") or {k: s.P.t[k] for k in kunci})
        s.status.set(f"Template: {f.stem if f else 'bawaan channel'}")

    def hapus_template(s, f):
        if s.tanya("Hapus template", f"Hapus {f.stem} dari daftar template? Video yang sudah memakainya tidak berubah.", "Hapus", "Batal") == 0:
            f.unlink(missing_ok=True)
            s.contoh.pop(f.stem, None)
            s.isi_template(True)

    # ------------------------------------------------------------ pemutar
    def susun_pemutar(s, induk):
        s.kepala_panel(induk, "Pemutar")
        b = tk.Frame(induk, bg=PANEL, height=42)
        b.pack(side="bottom", fill="x")
        b.pack_propagate(False)
        s.jam = s.label(b, "00:00:00:00", AKSEN)
        s.jam.pack(side="left", padx=(12, 0))
        s.jam2 = s.label(b, " / 00:00:00:00", REDUP)
        s.jam2.pack(side="left")
        s.tb_main = Tombol(b, s.putar, "putar", px=16, tip="Putar / jeda (Spasi)")
        s.tb_main.place(relx=.5, rely=.5, anchor="center")
        s.tb_penuh = Tombol(b, s.layar_penuh, "penuh", px=16, lebar=30, tip="Layar penuh (F). Esc untuk kembali")
        s.tb_penuh.pack(side="right", padx=(0, 6))
        s.overlay = bool(s.pilihan_app.get("overlay", True))
        try:
            s.ov_asli, s.ov = Image.open(OVERLAY).convert("RGBA"), None
        except OSError:
            s.ov_asli, s.overlay = None, False
        s.tb_overlay = Tombol(b, s.ganti_overlay, "mata", "Overlay", tinggi=26, px=15, hidup=s.ov_asli is not None,
                              tip="Tampilan tombol TikTok di atas video (O). Hanya di pemutar, tidak ikut diekspor" if s.ov_asli else f"Gambar overlay tidak ditemukan: {OVERLAY}")
        s.tb_overlay.atur(aktif=s.overlay, ikon="mata" if s.overlay else "mata_tutup")
        s.tb_overlay.pack(side="right")

        def sempit(e):
            s.jam2.pack(side="left") if e.width > 440 else s.jam2.pack_forget()
            s.tb_overlay.atur(teks="Overlay" if e.width > 440 else "")
        b.bind("<Configure>", sempit)
        s.kanvas = tk.Canvas(induk, width=10, height=10, bg=PANEL, highlightthickness=0, cursor="fleur")
        s.kanvas.pack(fill="both", expand=True, padx=8, pady=(6, 0))
        s.gbr = s.kanvas.create_image(0, 0, anchor="center")
        s.kanvas.bind("<Configure>", s.ukur)
        s.kanvas.bind("<Button-1>", s.seret_mulai)
        s.kanvas.bind("<B1-Motion>", s.seret)
        s.kanvas.bind("<ButtonRelease-1>", lambda e: s.simpan_teks())

    def atur_main(s, **o):
        """Tombol putar di panel dan di layar penuh."""
        s.tb_main.atur(**o)
        if s.penuh:
            s.penuh.tb_main.atur(**o)

    def layar_penuh(s):
        """Pemutar memenuhi layar (F atau F11); Esc kembali. Kalau sedang diputar, lanjut dari titik yang sama."""
        if s.penuh:
            return s.tutup_penuh()
        if not s.P or s.sibuk:
            return s.status.set("Buka project dulu" if not s.P else "Tunggu sebentar, suara sedang disiapkan")
        main = bool(s.main)
        s.stop()
        j = tk.Toplevel(s, bg="black")
        j.withdraw()
        j.title("Editor Video: layar penuh")
        j.geometry(f"400x300+{s.winfo_rootx() + 60}+{s.winfo_rooty() + 60}")      # di monitor yang sama dengan jendelanya
        j.lanjut, j.no, j.letak, j.ukur = main, None, None, None
        j.kanvas = tk.Canvas(j, bg="black", highlightthickness=0)
        j.kanvas.pack(fill="both", expand=True)
        j.gbr = j.kanvas.create_image(0, 0, anchor="center")
        j.bar = b = tk.Frame(j, bg=PANEL, height=46)
        b.pack_propagate(False)
        j.tb_main = Tombol(b, s.putar, "putar", px=18, lebar=40, tip="Putar / jeda (Spasi)")
        j.tb_main.pack(side="left", padx=(10, 4))
        j.jam = s.label(b, "", TERANG)
        j.jam.pack(side="left", padx=(0, 10))
        Tombol(b, s.layar_penuh, "penuh_tutup", px=18, lebar=40, tip="Keluar dari layar penuh (Esc)").pack(side="right", padx=(4, 10))
        j.tb_ov = Tombol(b, s.ganti_overlay, "mata" if s.overlay else "mata_tutup", px=18, lebar=40, aktif=s.overlay, hidup=s.ov_asli is not None, tip="Tampilan tombol TikTok (O)")
        j.tb_ov.pack(side="right")
        j.v = tk.DoubleVar(value=0)
        Geser(b, 0, 1, j.v, lambda: s.ke(j.v.get() * s.P.total)).pack(side="left", fill="x", expand=True)
        for k, fn in (("<space>", s.putar), ("<Escape>", s.tutup_penuh), ("<Key-f>", s.tutup_penuh), ("<F11>", s.tutup_penuh), ("<Key-o>", s.ganti_overlay), ("<Left>", lambda: s.langkah_bingkai(-1 / 30)), ("<Right>", lambda: s.langkah_bingkai(1 / 30)),
                      ("<Home>", lambda: s.ke(0)), ("<End>", lambda: s.P and s.ke(s.P.total))):
            j.bind(k, lambda e, fn=fn: fn())
        j.bind("<Motion>", s.gerak_penuh)
        j.kanvas.bind("<Button-1>", lambda e: s.putar())
        j.kanvas.bind("<Configure>", s.ukur_penuh)
        j.protocol("WM_DELETE_WINDOW", s.tutup_penuh)
        s.penuh = j
        s.tampilkan_penuh(j)
        s.gerak_penuh()
        s.kepala()

    @staticmethod
    def tampilkan_penuh(j):
        j.deiconify()
        j.attributes("-fullscreen", True)
        j.focus_force()

    def ukur_penuh(s, e):
        j = s.penuh
        if not j or e.width < 100:
            return
        s.H = min(e.height, e.width * 16 // 9)
        s.W = round(s.H * 9 / 16)
        j.kanvas.coords(j.gbr, e.width // 2, e.height // 2)
        s.gambar_layar()

        def tetap():                                           # ukurannya sudah tetap: gambar tajam, atau lanjut memutar
            j.ukur = None
            if s.penuh is j:
                lanjut, j.lanjut = j.lanjut or bool(s.main), False
                s.stop()
                s.putar() if lanjut else s.minta_gambar()
        if j.ukur:
            s.after_cancel(j.ukur)
        j.ukur = s.after(150, tetap)

    def gerak_penuh(s, e=None):
        """Mouse bergerak: bilah kontrol muncul; hilang lagi setelah 2 detik diam selama video berputar."""
        j = s.penuh
        if not j or e and j.letak == (e.x_root, e.y_root):     # Windows mengirim gerakan palsu saat gambar berganti
            return
        if e:
            j.letak = e.x_root, e.y_root
        j.bar.place(relx=0, rely=1, anchor="sw", relwidth=1)
        j.kanvas.configure(cursor="")

        def sembunyi():
            j.no = None
            if s.penuh is not j:
                return
            x, y = j.winfo_pointerxy()
            if not s.main or j.bar.winfo_rooty() <= y < j.bar.winfo_rooty() + 46 and j.winfo_rootx() <= x < j.winfo_rootx() + j.winfo_width():
                j.no = s.after(1000, sembunyi)
            else:
                j.bar.place_forget()
                j.kanvas.configure(cursor="none")
        if j.no:
            s.after_cancel(j.no)
        j.no = s.after(2000, sembunyi)

    def tutup_penuh(s):
        j, main = s.penuh, bool(s.main)
        if not j:
            return
        s.stop()
        s.penuh = None
        for n in (j.no, j.ukur):
            if n:
                s.after_cancel(n)
        j.destroy()
        s.focus_force()
        s.tl.focus_set()
        s.ukur(s.kanvas)
        if main:
            s.putar()

    def ganti_overlay(s):
        if not s.ov_asli:
            return s.status.set(f"Gambar overlay tidak ditemukan: {OVERLAY}")
        s.overlay = not s.overlay
        for q in (s.tb_overlay, *((s.penuh.tb_ov,) if s.penuh else ())):
            q.atur(aktif=s.overlay, ikon="mata" if s.overlay else "mata_tutup")
        s.status.set("Overlay TikTok nyala (tidak ikut diekspor)" if s.overlay else "Overlay TikTok mati")
        s.gambar_layar()
        try:
            s.simpan_pilihan(overlay=s.overlay)
        except OSError:                                        # tidak bisa disimpan: tetap berlaku sampai aplikasi ditutup
            traceback.print_exc()

    def ukur(s, e):
        """e: kejadian <Configure>, atau kanvasnya sendiri."""
        w, h = (e.winfo_width(), e.winfo_height()) if e is s.kanvas else (e.width, e.height)
        s.kanvas.coords(s.gbr, w // 2, h // 2)
        s.kanvas.coords("petunjuk", w // 2, h // 2)
        if s.penuh:                                            # ukuran gambar sedang mengikuti layar penuh
            return
        H = max(160, min(h, w * 16 // 9))
        s.H, s.W = H, round(H * 9 / 16)
        s.gambar_layar()
        if getattr(s, "ukur_no", None):
            s.after_cancel(s.ukur_no)
        s.ukur_no = s.after(200, s.minta_gambar)               # gambar tajam setelah ukurannya tetap

    # ------------------------------------------------------------ panel kanan
    def susun_kanan(s, induk):
        _, s.judul_kanan = s.kepala_panel(induk, "Detail")
        s.judul_kanan.configure(fg=AKSEN)
        s.kn = {}
        w = tk.Frame(induk, bg=PANEL)
        w.pack(fill="both", expand=True, padx=12, pady=(10, 8))
        for n in ("detail", "klip", "teks", "sfx", "musik", "vo", "banyak"):
            s.kn[n] = tk.Frame(w, bg=PANEL)
        f = s.kn["detail"]
        s.isian = {k: s.isian_baris(f, k) for k in ("Nama", "Jalur", "Video", "Resolusi", "Frame rate", "Durasi", "Klip", "Subtitle", "Musik")}
        f = s.kn["klip"]
        b = tk.Frame(f, bg=PANEL)
        b.pack(anchor="w", pady=(0, 10))
        for t, fn in (("Potong", s.potong), ("Hapus", s.hapus), ("Ke depan", lambda: s.pindah_pilihan(-1)), ("Ke belakang", lambda: s.pindah_pilihan(1))):
            Tombol(b, fn, teks=t, gaya="isi", tinggi=26).pack(side="left", padx=(0, 6))
        s.susun_rupa(f)
        f = s.kn["teks"]
        s.ukuran, s.px, s.py = tk.DoubleVar(value=84), tk.DoubleVar(value=500), tk.DoubleVar(value=1290)
        s.tb_semua = Tombol(f, s.saklar_semua, "cek", "Terapkan ke semua teks", tinggi=26, px=16, aktif=True, tip="Nyala: perubahan berlaku untuk semua teks sejenis. Mati: hanya teks yang dipilih")
        s.tb_semua.pack(anchor="w")
        s.info_semua = s.label(f, "", REDUP, wraplength=320, justify="left")
        s.info_semua.pack(anchor="w", pady=(0, 6))
        s.g_ukuran = s.baris_geser(f, "Ukuran", s.ukuran, 30, 200, s.teks_berubah, tengah=0, awal=lambda: s.teks_bawaan(0))
        s.geser_x = s.baris_geser(f, "Posisi X", s.px, 0, 1080, s.teks_berubah, langkah=5, tengah=(lambda: s.tengahkan("x"), "Tepat di tengah kiri-kanan. Posisi Y tidak berubah"), awal=lambda: s.teks_bawaan(1))
        s.geser_y = s.baris_geser(f, "Posisi Y", s.py, 0, 1920, s.teks_berubah, langkah=5, tengah=(lambda: s.tengahkan("y"), "Tepat di tengah atas-bawah. Posisi X tidak berubah"), awal=lambda: s.teks_bawaan(2))
        s.label(f, "Teks juga bisa diseret langsung di gambar pemutar. Nyalakan Overlay (O) untuk melihat bagian yang tertutup tombol dan caption TikTok.", REDUP, wraplength=320, justify="left").pack(anchor="w", pady=10)
        b = tk.Frame(f, bg=PANEL)
        b.pack(anchor="w")
        Tombol(b, s.kembali_teks, teks="Atur ulang", gaya="isi", tinggi=26, tip="Kembali ke ukuran dan posisi saat project dibuka").pack(side="left")
        Tombol(b, s.salin_teks, teks="Samakan ke video lain…", gaya="isi", tinggi=26).pack(side="left", padx=6)
        Tombol(b, lambda: s.tab("Keterangan", "Template"), teks="Template", gaya="isi", tinggi=26).pack(side="left")
        f = s.kn["sfx"]
        s.v_vo, s.v_musik, s.v_sfx, s.s_db, s.s_t = (tk.DoubleVar(value=v) for v in (100, 100, 100, 0, 0))
        s.isian["sfx"] = s.isian_baris(f, "Bunyi")
        s.baris_geser(f, "Volume", s.s_db, -20, 20, s.sfx_berubah, " dB", .5, halus=.1)
        s.s_masuk, s.s_keluar = tk.DoubleVar(value=0), tk.DoubleVar(value=0)
        s.baris_geser(f, "Fade in", s.s_masuk, 0, 10, s.sfx_berubah, " dtk", .1, halus=.05)
        s.baris_geser(f, "Fade out", s.s_keluar, 0, 10, s.sfx_berubah, " dtk", .1, halus=.05)
        s.geser_sfx = s.baris_geser(f, "Detik", s.s_t, 0, 60, s.sfx_berubah, langkah=.05, halus=.01, awal=s.detik_awal)
        b = tk.Frame(f, bg=PANEL)
        b.pack(anchor="w", pady=(8, 14))
        Tombol(b, s.dengar, teks="Dengarkan", gaya="isi", tinggi=26).pack(side="left")
        Tombol(b, s.saklar_sfx, teks="Nyala / mati", gaya="isi", tinggi=26).pack(side="left", padx=6)
        s.tb_hapus = Tombol(b, s.hapus_sfx, teks="Hapus", gaya="isi", tinggi=26)
        s.tb_hapus.pack(side="left")
        tk.Frame(f, bg=GARIS, height=1).pack(fill="x", pady=(0, 8))
        s.baris_geser(f, "Semua SFX", s.v_sfx, 0, 300, s.suara_berubah, "%", 1, halus=1, awal=100)
        s.v_pudar = {(j, i): tk.DoubleVar(value=0) for j in ("vo", "musik") for i in (0, 1)}
        f = s.kn["vo"]
        s.isian.update({"v" + k: s.isian_baris(f, k) for k in ("Suara", "Mulai", "Durasi")})
        s.baris_geser(f, "Volume", s.v_vo, 0, 300, s.suara_berubah, "%", 1, halus=1, awal=100)
        s.baris_geser(f, "Fade in", s.v_pudar["vo", 0], 0, 10, s.suara_berubah, " dtk", .1, halus=.05)
        s.baris_geser(f, "Fade out", s.v_pudar["vo", 1], 0, 10, s.suara_berubah, " dtk", .1, halus=.05)
        b = tk.Frame(f, bg=PANEL)
        b.pack(anchor="w", pady=10)
        Tombol(b, s.saklar_sfx, teks="Nyala / mati", gaya="isi", tinggi=26).pack(side="left")
        Tombol(b, lambda: s.tekan_kepala(s.lapis("vo"), "solo"), teks="Solo", gaya="isi", tinggi=26).pack(side="left", padx=6)
        Tombol(b, s.potong, teks="Potong", gaya="isi", tinggi=26, tip="Potong video dan suaranya di garis putih").pack(side="left")
        s.label(f, "Suara menempel pada klip video. Memotong, memindah, atau menghapus klip berlaku juga untuk suaranya, supaya tetap sinkron. Tarik ujungnya untuk memendekkan suaranya saja.", REDUP, wraplength=320, justify="left").pack(anchor="w")
        f = s.kn["banyak"]
        s.info_banyak = s.label(f, "", TERANG, wraplength=320, justify="left")
        s.info_banyak.pack(anchor="w")
        b = tk.Frame(f, bg=PANEL)
        b.pack(anchor="w", pady=10)
        Tombol(b, s.hapus, teks="Hapus", gaya="isi", tinggi=26).pack(side="left")
        s.tb_banyak_sfx = Tombol(b, s.saklar_sfx, teks="Nyala / mati suara", gaya="isi", tinggi=26)
        s.tb_banyak_sfx.pack(side="left", padx=6)
        q = tk.Frame(f, bg=PANEL)
        q.pack(fill="x")
        tk.Frame(q, bg=PANEL, height=1).pack()                 # supaya tingginya kembali nol saat semua baris disembunyikan
        s.m_rel, s.m_db, s.m_t, s.m_masuk, s.m_keluar = (tk.DoubleVar(value=0) for _ in range(5))
        s.dasar = {}
        s.baris_massal = [s.baris_geser(q, "Volume", s.m_rel, -20, 20, lambda: s.massal_berubah("rel"), " dB", .5, halus=.1, ulang=lambda: s.massal_awal("rel")),
                          s.baris_geser(q, "Samakan", s.m_db, -20, 20, lambda: s.massal_berubah("db"), " dB", .5, halus=.1),
                          s.baris_geser(q, "Geser", s.m_t, -10, 10, lambda: s.massal_berubah("t"), " dtk", .05, halus=.05, ulang=lambda: s.massal_awal("t")),
                          s.baris_geser(q, "Fade in", s.m_masuk, 0, 10, lambda: s.massal_berubah("masuk"), " dtk", .1, halus=.05),
                          s.baris_geser(q, "Fade out", s.m_keluar, 0, 10, lambda: s.massal_berubah("keluar"), " dtk", .1, halus=.05)]
        s.info_massal = s.label(f, "", REDUP, wraplength=320, justify="left")
        s.info_massal.pack(anchor="w", pady=(4, 10))
        s.label(f, "Seret salah satu untuk memindahkan yang sejenis. Shift+klik menambah atau melepas satu.", REDUP, wraplength=320, justify="left").pack(anchor="w")
        f = s.kn["musik"]
        s.isian["musik"] = s.isian_baris(f, "Musik")
        b = tk.Frame(f, bg=PANEL)
        b.pack(anchor="w", pady=(0, 6))
        Tombol(b, s.saklar_sfx, teks="Nyala / mati", gaya="isi", tinggi=26).pack(side="left")
        s.baris_geser(f, "Volume", s.v_musik, 0, 300, s.suara_berubah, "%", 1, halus=1, awal=100)
        s.baris_geser(f, "Fade in", s.v_pudar["musik", 0], 0, 10, s.suara_berubah, " dtk", .1, halus=.05)
        s.baris_geser(f, "Fade out", s.v_pudar["musik", 1], 0, 10, s.suara_berubah, " dtk", .1, halus=.05)
        b = tk.Frame(f, bg=PANEL)
        b.pack(anchor="w", pady=8)
        Tombol(b, s.ganti_musik, teks="Ganti musik…", gaya="isi", tinggi=26).pack(side="left")
        Tombol(b, lambda: s.ganti_musik(""), teks="Musik bawaan", gaya="isi", tinggi=26).pack(side="left", padx=6)
        s.kanan("detail")

    def susun_rupa(s, f):
        """Pengaturan gambar klip (kecerahan, kontras, warna, …), lalu keterangan klipnya; bisa digulung."""
        tk.Frame(f, bg=GARIS, height=1).pack(fill="x", pady=(0, 8))
        b = tk.Frame(f, bg=PANEL)
        b.pack(fill="x", pady=(0, 4))
        s.rupa_semua = False
        s.tb_rupa_semua = Tombol(b, s.saklar_rupa, "cek_kosong", "Terapkan ke semua klip", tinggi=26, px=16, tip="Nyala: nilai yang digeser berlaku untuk semua klip. Mati: hanya klip yang dipilih")
        s.tb_rupa_semua.pack(side="left")
        Tombol(b, s.rupa_awal, teks="Atur ulang", gaya="isi", tinggi=26, tip="Kembalikan semua pengaturan gambar ke asli").pack(side="right")
        g = Gulung(f)
        g.pack(fill="both", expand=True)
        s.v_rupa = {}
        for k, a in RUPA.items():
            s.v_rupa[k] = tk.DoubleVar(value=0)
            s.baris_geser(g.isi, k.capitalize(), s.v_rupa[k], a, 100, lambda k=k: s.rupa_berubah(k), halus=1)
        tk.Frame(g.isi, bg=GARIS, height=1).pack(fill="x", pady=8)
        s.isian.update({"k" + k: s.isian_baris(g.isi, k) for k in ("File", "Mulai di sumber", "Selesai di sumber", "Durasi")})

    def rupa_sasaran(s):
        """Nomor klip yang sedang diatur gambarnya."""
        if s.rupa_semua:
            return list(range(len(s.P.klip)))
        return sorted(i for j, i in s.dipilih() if j == "klip" and i < len(s.P.klip))

    def isi_rupa(s):
        """Slider mengikuti klip yang dipilih; beberapa klip: yang pertama."""
        L = sorted(i for j, i in s.dipilih() if j == "klip" and i < len(s.P.klip))
        r = s.P.rupa_klip(*s.P.klip[L[0]]) if L else {}
        for k, v in s.v_rupa.items():
            v.set(r.get(k, 0))

    def pasang_rupa(s, ubah):
        """ubah(pengaturan lama satu klip) -> pengaturan barunya, untuk semua klip sasaran."""
        L = s.rupa_sasaran() if s.P else []
        if not L or s.terkunci("video"):
            return s.P and s.isi_rupa()
        s.catat("gambar", "rupa", gabung=True)
        s.P.atur_rupa([(s.P.klip[i], ubah(s.P.rupa_klip(*s.P.klip[i]))) for i in L])
        s.minta_gambar()
        return True

    def rupa_berubah(s, k):
        v = round(s.v_rupa[k].get(), 3)
        s.pasang_rupa(lambda r: {**r, k: v})

    def rupa_awal(s):
        s.gaya_jam = 0.                                        # satu langkah Ctrl+Z sendiri
        if s.pasang_rupa(lambda r: {}):
            s.isi_rupa()
            s.status.set("Gambar kembali asli" + (" di semua klip" if s.rupa_semua else "") + " (Ctrl+Z untuk mengembalikan)")

    def saklar_rupa(s):
        s.rupa_semua = not s.rupa_semua
        s.tb_rupa_semua.atur(ikon="cek" if s.rupa_semua else "cek_kosong", aktif=s.rupa_semua)
        s.status.set("Nilai yang digeser berikutnya berlaku untuk semua klip" if s.rupa_semua else "Hanya klip yang dipilih yang berubah")

    def isian_baris(s, induk, nama):
        f = tk.Frame(induk, bg=PANEL)
        f.pack(fill="x", pady=5)
        s.label(f, nama + ":", REDUP, width=16, anchor="nw").pack(side="left", anchor="n")
        q = s.label(f, wraplength=210, justify="left", anchor="w")
        q.pack(side="left", fill="x")
        return q

    def kanan(s, n):
        for k, w in s.kn.items():
            w.pack_forget()
        s.kn[n].pack(fill="both", expand=True)
        s.judul_kanan.configure(text={"detail": "Detail", "klip": "Video", "teks": "Teks", "sfx": "Audio", "musik": "Musik", "vo": "Suara (VO)", "banyak": "Pilihan"}[n])
        s.kn_kini = n
        if n == "teks" and s.P:
            s.isi_jenis()
        s.isi_kanan()

    def isi_kanan(s):
        if not s.P:
            return
        P, d = s.P, s.isian
        for k, v in {"Nama": s.nama_tampil(s.nama), "Jalur": str(P.akar), "Video": P.masuk.name, "Resolusi": "1080 × 1920 (9:16)", "Frame rate": "60 fps", "Durasi": kode(P.total), "Klip": str(len(P.klip)),
                     "Subtitle": P.G["ass"] or (P.G["gaya"] or {"nama": "Bawaan channel"})["nama"], "Musik": s.teks_musik(), "musik": s.teks_musik()}.items():
            d[k].configure(text=v)
        if s.kn_kini == "klip":
            s.isi_rupa()
            if s.klip_pilih is None:                           # beberapa klip sekaligus
                L = [P.klip[i] for j, i in s.banyak if j == "klip" and i < len(P.klip)]
                for k, v in (("kFile", f"{len(L)} klip dipilih"), ("kMulai di sumber", "-"), ("kSelesai di sumber", "-"), ("kDurasi", kode(sum(z - a for a, z in L)))):
                    d[k].configure(text=v)
        if s.klip_pilih is not None and s.klip_pilih < len(P.klip):
            a, z = P.klip[s.klip_pilih]
            f, awal, _ = P.sumber()[P.nomor(a)]
            for k, v in (("kFile", Path(f).name), ("kMulai di sumber", kode(a - awal)), ("kSelesai di sumber", kode(z - awal)), ("kDurasi", kode(z - a))):
                d[k].configure(text=v)

        if s.kn_kini == "vo" and s.vo_pilih is not None:
            V = P.lari_vo(s.A) or P.lari(suara=True)
            a, b, T = V[min(s.vo_pilih, len(V) - 1)]
            for k, v in (("vSuara", s.nama_vo(a)), ("vMulai", kode(T)), ("vDurasi", kode(b - a))):
                d[k].configure(text=v)
        if s.banyak:
            n = {j: sum(q[0] == j for q in s.banyak) for j in ("klip", "teks", "sfx", "vo", "musik")}
            s.info_banyak.configure(text=", ".join(f"{v} {j.upper() if j in ('sfx', 'vo') else j}" if j != "musik" else j for j, v in n.items() if v) + " dipilih")
            if s.kn_kini == "banyak":
                s.isi_massal()

    def isi_massal(s):
        """Pengaturan bersama untuk SFX, VO, dan musik yang dipilih; angkanya mulai dari nol tiap pilihan berganti."""
        L, jalur = [k for j, k in s.banyak if j == "sfx"], {j for j, _ in s.banyak if j in ("vo", "musik")}
        s.dasar = {k: (float(s.data_baca(k).get("db", 0)), float(s.tabel.set(k, "t"))) for k in L if k in s.baris}
        s.dasar.update({j: s.A.get(j, 100) for j in jalur})
        s.tb_banyak_sfx.atur(hidup=bool(s.dasar))
        db = {s.dasar[k][0] for k in L if k in s.dasar}
        s.memuat = True
        s.m_rel.set(0)
        s.m_t.set(0)
        s.m_db.set(db.pop() if len(db) == 1 else 0)
        for i, (n, v) in enumerate((("masuk", s.m_masuk), ("keluar", s.m_keluar))):      # sama semua: tampilkan angkanya
            q = {s.data_baca(k).get(n, 0) for k in L if k in s.baris} | {s.A.get("pudar", {}).get(j, (0, 0))[i] for j in jalur}
            v.set(q.pop() if len(q) == 1 else 0)
        s.memuat = False
        for w, ya in zip(s.baris_massal, (s.dasar, L, L, s.dasar, s.dasar)):
            w.master.pack_forget()
            if ya:
                w.master.pack(fill="x", pady=4)
        s.info_massal.configure(text=("Volume berlaku untuk semua yang dipilih; perbandingannya tetap." + (" Samakan = semua SFX sama keras. Geser = pindahkan waktunya." if L else "")) if s.dasar else "")

    def data_baca(s, k):
        return s.A["ubah"].get(k, {}) if s.baris[k][0] else s.A["tambah"][int(k[6:])]

    def massal_berubah(s, apa):
        if s.memuat or not s.P or not s.dasar:
            return
        L = [k for k in s.dasar if k in s.baris]
        jalur = [k for k in s.dasar if k in ("vo", "musik")] if apa in ("rel", "masuk", "keluar") else []
        if s.suara_terkunci([*L, *jalur]):
            return s.isi_massal()
        s.catat("audio", "A", "S", gabung=True)
        d = {"rel": s.m_rel, "db": s.m_db, "t": s.m_t, "masuk": s.m_masuk, "keluar": s.m_keluar}[apa].get()
        if apa == "t" and L:                                   # tidak ada yang keluar dari video; jarak antar SFX tetap
            T = [s.dasar[k][1] for k in L]
            d = max(-min(T), min(s.P.total - .05 - max(T), d))
        for k in L:
            q, asli = s.data(k)
            db, T = s.dasar[k]
            if apa == "t":
                v = s.P.ke_v(T + d)
                q.update({"t": round(v, 3)} if asli is None else {"geser": round(v - asli, 3)})
                s.tabel.set(k, "t", f"{T + d:.3f}")
            elif apa in ("masuk", "keluar"):
                q[apa] = round(d, 3)
            else:
                q["db"] = round(max(-20, min(20, db + d if apa == "rel" else d)), 3)
                s.tabel.set(k, "db", desimal(q["db"], "+") + " dB")
                if apa == "db":
                    s.dasar[k] = float(q["db"]), T
        for j in jalur:
            if apa != "rel":
                s.pudarkan(j, apa == "keluar", d)
                continue
            s.A[j] = round(max(0, min(300, s.dasar[j] * 10 ** (d / 20))), 3)
        s.memuat = True
        if apa == "db":
            s.m_rel.set(0)
        s.pasang_volume()
        s.memuat = False
        s.simpan_suara()
        s.gambar_garis()

    def massal_awal(s, apa):
        """Reset untuk semua yang dipilih: volume asli ("rel") atau waktu asli ("t")."""
        L = [k for k in s.dasar if k in s.baris]
        jalur = [k for k in s.dasar if k in ("vo", "musik")] if apa == "rel" else []
        if not L and not jalur or s.suara_terkunci([*L, *jalur]):
            return
        s.catat("audio", "A", "S")
        for k in L:
            q, asli = s.data(k)
            if apa == "rel":
                q["db"] = 0
            elif asli is not None:                             # audio tambahan tidak punya waktu asli
                q["geser"] = q.get("awal", 0)
        for j in jalur:
            s.A[j] = 100
        s.memuat = True
        s.pasang_volume()
        s.memuat = False
        s.simpan_suara()
        s.isi_tabel()
        s.isi_massal()

    def detik_awal(s):
        """Detik asli SFX yang dipilih; None untuk audio tambahan."""
        k = s.terpilih()
        r = s.baris[k][0] if k in s.baris else None
        return r and s.P.ke_T(max(0, r["t"] + s.data_baca(k).get("awal", 0)))

    def teks_bawaan(s, i):
        """Ukuran / X / Y bawaan. Satu teks dengan pengaturan sendiri: pengaturan umumnya; umum: template yang dipakai, atau bawaan channel."""
        n = s.aturan()[i]
        return s.P.t[n] if not s.semua else ((s.P.G["gaya"] or {}).get("awal") or {}).get(n, TEKS[n])

    def pasang_volume(s):
        """Slider volume track mengikuti pengaturan (dipanggil saat s.memuat)."""
        for v, k in ((s.v_vo, "vo"), (s.v_musik, "musik"), (s.v_sfx, "sfx")):
            v.set(s.A.get(k, 100))
        for (j, i), v in s.v_pudar.items():
            v.set(s.A.get("pudar", {}).get(j, (0, 0))[i])

    def pudarkan(s, j, i, d):
        """Fade VO / musik latar; i = 0 masuk, 1 keluar."""
        p = {k: list(v) for k, v in s.A.get("pudar", {}).items()}
        p.setdefault(j, [0, 0])[i] = round(d, 3)
        s.A["pudar"] = p

    def nama_vo(s, a):
        n = s.P.nomor(a)
        return Path(s.P.sumber()[n][0]).name if n and s.P.tambahan[n - 1].get("suara") else s.P.vo.name

    def teks_musik(s):
        m = s.A["musik_file"]
        return Path(m).name if m else "horor-misteri bawaan" if s.ada_musik() else "Belum ada"

    def ada_musik(s):
        return bool(s.A["musik_file"]) or (s.P.ho / f"bgm_{s.P.nama}.mp3").exists()

    def lepas_angka(s, e):
        """Klik di luar kotak angka = selesai mengetik (tombol pintas aktif lagi)."""
        try:
            w = s.focus_get()
        except KeyError:
            return
        if getattr(w, "angka", False) and e.widget is not w:
            s.tl.focus_set()

    def baris_geser(s, induk, label, var, a, z, perintah, satuan="", langkah=1, tengah=None, halus=None, awal=0, ulang=None):
        """halus: angka bebas berdesimal (audio); isinya = langkah saat slidernya diseret, yang diketik dipakai persis.
        awal: nilai bawaan untuk ikon reset, angka atau fungsi (None = tidak ada); ulang: pengganti cara reset biasa.
        tengah: (fungsi, tip) untuk tombol Center di ujung baris, 0 = dikosongkan supaya sejajar."""
        f = tk.Frame(induk, bg=PANEL)
        f.pack(fill="x", pady=4)
        s.label(f, label, width=10, anchor="w").pack(side="left")

        def tambah(d):
            var.set(max(w.a, min(w.z, round(var.get() + d, 3) if halus else round(var.get() / langkah) * langkah + d)))
            perintah()

        def tampil(*_):
            n.isi = f"{desimal(var.get()) if halus else round(var.get())}{satuan}"
            n.delete(0, "end")
            n.insert(0, n.isi)
            if not ulang:                                      # sudah di nilai bawaan: ikonnya redup
                v = bawaan()
                r.atur(hidup=v is not None and abs(var.get() - v) > 1e-3)

        def bawaan():
            return (awal() if s.P else None) if callable(awal) else awal

        def reset():
            if ulang:
                return ulang()
            v = bawaan()
            if v is not None:
                var.set(max(w.a, min(w.z, v)))
                perintah()

        def ketik(selesai=False):
            """Pakai angka yang diketik; di luar batas = batas terdekat."""
            if n.get() != n.isi:
                q = re.fullmatch(r"\s*([-+]?(?:\d+(?:[.,]\d*)?|[.,]\d+))\D*", n.get())
                if q:
                    v = float(q[1].replace(",", "."))
                    var.set(max(w.a, min(w.z, v)))
                    perintah()
                    if not w.a <= v <= w.z:
                        s.status.set(f"{label}: antara {w.a:.0f} dan {w.z:.0f}")
                else:
                    tampil()
                    s.status.set(f"{label}: isi dengan angka")
            if selesai:
                s.tl.focus_set()
            return "break"
        r = Tombol(f, reset, "reset", tinggi=22, px=13, tip=f"Kembalikan {label} ke awal")
        r.pack(side="right", padx=(2, 0))
        if tengah is not None:
            q = tk.Frame(f, bg=PANEL, width=58, height=26)
            q.pack(side="right", padx=(6, 0))
            q.pack_propagate(False)
            if tengah:
                Tombol(q, tengah[0], teks="Center", gaya="isi", tinggi=26, lebar=58, tip=tengah[1]).pack()
        Tombol(f, lambda: tambah(langkah), "plus", tinggi=22, px=11).pack(side="right")
        n = tk.Entry(f, width=8, bg=TOMBOL, fg=TERANG, font=HURUF, justify="center", bd=0, insertbackground=TERANG, selectbackground=AKSEN, highlightthickness=1, highlightbackground=TOMBOL, highlightcolor=AKSEN)
        n.angka, n.pakai = True, ketik
        n.pack(side="right", padx=2, ipady=3)
        n.bind("<FocusIn>", lambda e: n.after_idle(n.select_range, 0, "end"))
        n.bind("<FocusOut>", lambda e: ketik())
        n.bind("<Return>", lambda e: ketik(True))
        n.bind("<KP_Enter>", lambda e: ketik(True))
        n.bind("<Escape>", lambda e: (tampil(), s.tl.focus_set(), "break")[2])
        n.bind("<Up>", lambda e: (ketik(), tambah(langkah), "break")[2])
        n.bind("<Down>", lambda e: (ketik(), tambah(-langkah), "break")[2])
        Tombol(f, lambda: tambah(-langkah), "mini", tinggi=22, px=11).pack(side="right")
        w = Geser(f, a, z, var, perintah, halus=halus)
        w.pack(side="left", fill="x", expand=True, padx=(0, 4))
        w.angka, w.reset = n, r
        var.trace_add("write", tampil)
        var.set(var.get())
        return w

    # ------------------------------------------------------------ garis waktu
    def daftar_lajur(s):
        """(track, tinggi) dari atas; "baru" = tempat kosong di bawah untuk lapisan audio berikutnya."""
        return ("teks", 24), ("video", 74), *((n, s.tinggi(n)) for n in s.lapisan), ("baru", TINGGI)

    def tinggi(s, n):
        """Tinggi lapisan audio n. Hanya tampilan: diingat per project di pilihan.json, bukan di folder project."""
        h = s.pilihan_app.get("tinggi", {}).get(s.nama, {}).get(str(n), TINGGI)
        return max(TINGGI_MIN, min(TINGGI_MAKS, h))

    def atur_tinggi(s, h, simpan=True):
        """h: {lapisan: piksel}."""
        T = s.pilihan_app.get("tinggi", {})
        q = {**T.get(s.nama, {}), **{str(n): int(max(TINGGI_MIN, min(TINGGI_MAKS, t))) for n, t in h.items()}}
        s.pilihan_app["tinggi"] = {**T, s.nama: {n: t for n, t in q.items() if t != TINGGI}}
        if simpan:
            s.simpan_pilihan()
        s.gambar_garis()

    def tepi_lajur(s, y, dekat=0):
        """Lapisan audio yang tepi bawahnya di y (celah di bawahnya, ditambah `dekat` piksel ke atas)."""
        return next((n for n, (a, h) in s.letak().items() if n in s.lapisan and a + h - dekat <= y < a + h + 4), None) if s.P and y > PENGGARIS else None

    def tarik_mulai(s, e, dekat=0):
        """Tekan di tepi bawah lapisan audio: tarik untuk mengubah tingginya. Shift = semua lapisan audio."""
        n = s.tepi_lajur(e.y, dekat)
        s.tarik = None if n is None else {"n": n, "y": e.y_root, "h": s.tinggi(n), "semua": bool(e.state & 1), "gerak": False}
        return n is not None

    def tarik_geser(s, e):
        q = s.tarik
        if q and (q["gerak"] or abs(e.y_root - q["y"]) > 2):
            q["gerak"] = True
            h = max(TINGGI_MIN, min(TINGGI_MAKS, q["h"] + e.y_root - q["y"]))
            s.atur_tinggi({n: h for n in (s.lapisan if q["semua"] else [q["n"]])}, False)
            y, t = s.letak()[q["n"]]
            s.gy += max(0, y + t + 4 - s.tl.winfo_height())      # tepi yang ditarik tetap terlihat
            s.status.set(f"Tinggi {'semua lapisan audio' if q['semua'] else s.nama_lajur(q['n'])}: {h} px")

    def tarik_lepas(s, e):
        q, s.tarik = s.tarik, None
        if q and q["gerak"]:
            s.simpan_pilihan()

    def tarik_dobel(s, e, dekat=0):
        """Klik dua kali di tepi: besar <-> tinggi awal."""
        n = s.tepi_lajur(e.y, dekat)
        if n is not None:
            h = TINGGI if s.tinggi(n) > TINGGI else TINGGI_BESAR
            s.atur_tinggi({q: h for q in (s.lapisan if e.state & 1 else [n])})
        return n is not None

    def roda_tinggi(s, e):
        """Ctrl+roda di kepala track: tinggi lapisan audio di bawah mouse."""
        n = s.lajur_di(e.y) if s.P else None
        if n in s.lapisan:
            s.atur_tinggi({n: s.tinggi(n) * (1.2 if e.delta > 0 else 1 / 1.2)})

    # Lapisan audio: VO, musik, dan SFX sama-sama blok yang boleh ditaruh di lapisan mana pun. Nomornya disimpan di
    # A["lapis"] (VO, musik, SFX bawaan) dan di isian audio tambahan ("lapis"); nomor hanya menentukan urutan, boleh bolong.
    def lapis(s, k):
        """Nomor lapisan sebuah audio: "vo", "musik", atau kunci SFX. None = belum ditentukan."""
        return s.A["tambah"][int(k[6:])].get("lapis") if k.startswith("tambah") else s.A.get("lapis", {}).get(k, {"vo": 0, "musik": 1}.get(k))

    def taruh_lapis(s, k, n):
        if k.startswith("tambah"):
            s.A["tambah"][int(k[6:])]["lapis"] = n
        else:
            s.A.setdefault("lapis", {})[k] = n

    def atur_lapis(s, pindah=()):
        """Pastikan tidak ada audio bertumpuk di satu lapisan. Yang baru dipindah mengalah: turun ke lapisan kosong berikutnya, atau lapisan baru."""
        P, kunci = s.P, s.P.G.get("kunci", [])
        V = P.lari_vo(s.A)
        selang = {"vo": (V[0][2], V[-1][2] + V[-1][1] - V[-1][0]) if V else (0, P.total), **({"musik": P.rentang_musik(s.A)} if s.ada_musik() else {})}
        for k in s.baris:
            T = float(s.tabel.set(k, "t"))
            selang[k] = T, T + max(.3, s.panjang(k))
        semua = {s.lapis(k) for k in selang} - {None}
        isi = {}
        for k in sorted(selang, key=lambda k: (s.lapis(k) is None, k in pindah, k not in ("vo", "musik"), selang[k][0])):
            a, b = selang[k]
            n0 = s.lapis(k)
            n, bebas = (2, True) if n0 is None else (n0, k in pindah)
            for n in (*([n] if n in semua or not bebas or n0 is not None else []), *sorted(q for q in semua if q > n), max(semua | {1}) + 1):
                if not (bebas and n in kunci) and all(b <= c + .001 or a >= d - .001 for c, d in isi.get(n, ())):
                    break
            isi.setdefault(n, []).append((a, b))
            semua.add(n)
            if n != n0:
                s.taruh_lapis(k, n)
        s.lapisan = sorted(isi)
        s.ujung = max(b for _, b in selang.values())
        for j in ("bisu", "solo"):                             # lapisan yang sudah kosong tidak boleh terus membisukan yang lain
            s.A[j] = [q for q in s.A[j] if isinstance(q, str) or q in isi]
        if any(not isinstance(q, str) and q not in isi for q in kunci):
            P.simpan_gaya(kunci=[q for q in kunci if isinstance(q, str) or q in isi])

    def lapis_lama(s):
        """Mute / Solo / kunci project lama (per jenis) -> nomor lapisan."""
        def ubah(L):
            return list(dict.fromkeys(n for q in L for n in ([s.lapis("vo")] if q == "vo" else [s.lapis("musik")] if q == "musik" else sorted({s.lapis(k) for k in s.baris}) if q == "sfx" else [q])))
        s.A["bisu"], s.A["solo"], L = ubah(s.A["bisu"]), ubah(s.A["solo"]), s.P.G.get("kunci", [])
        if ubah(L) != L:
            s.P.simpan_gaya(kunci=ubah(L))
        s.atur_lapis()

    def nama_lajur(s, n):
        return {"teks": "Teks", "video": "Video"}.get(n) or f"Audio {s.lapisan.index(n) + 1 if n in s.lapisan else len(s.lapisan) + 1}"

    def suara_terkunci(s, K):
        """Ada audio di K ("vo", "musik", kunci SFX) yang lapisannya terkunci? Kalau ya, beri tahu."""
        return any(s.terkunci(s.lapis(k)) for k in K if k in ("vo", "musik") or k in s.baris)

    def nama_audio(s, K):
        """{("sfx", kunci), ("vo", 0), …} -> nama untuk lapis()."""
        return list(dict.fromkeys(i if j == "sfx" else j for j, i in K if j in ("sfx", "vo", "musik")))

    def susun_garis(s, induk):
        a = tk.Frame(induk, bg=PANEL, height=34)
        a.pack(fill="x", padx=6)
        a.pack_propagate(False)
        for ikon, fn, tip in (("urung", s.urungkan, "Urungkan (Ctrl+Z)"), ("ulang", s.ulangi, "Ulangi (Ctrl+Shift+Z)"), ("potong", s.potong, "Potong (Ctrl+B atau S)"), ("buang_kiri", lambda: s.buang_sisi("kiri"), "Hapus sisi kiri (Q)"),
                              ("buang_kanan", lambda: s.buang_sisi("kanan"), "Hapus sisi kanan (W)"), ("hapus", s.hapus, "Hapus (Del)")):
            b = Tombol(a, fn, ikon, lebar=32, tip=tip)
            b.pack(side="left", padx=2)
            if ikon in ("urung", "ulang"):
                setattr(s, "tb_" + ikon, b)
        Tombol(a, lambda: s.skala_ke(1.25), "besar", tip="Perbesar (Ctrl+roda mouse)").pack(side="right", padx=(2, 6))
        s.v_zoom = tk.DoubleVar(value=0)
        Geser(a, 0, 1, s.v_zoom, lambda: s.skala_ke(None), 96).pack(side="right")
        Tombol(a, lambda: s.skala_ke(.8), "kecil", tip="Perkecil").pack(side="right", padx=2)
        Tombol(a, lambda: s.skala_ke(0), "pas", tip="Paskan ke lebar jendela").pack(side="right", padx=2)
        s.tb_magnet = Tombol(a, s.saklar_magnet, "magnet", aktif=True, tip="Magnet: menempel ke garis putih dan tepi klip, audio, serta teks saat ditarik atau dipindahkan")
        s.tb_magnet.pack(side="right", padx=2)
        tk.Frame(induk, bg=DASAR, height=1).pack(fill="x")
        s.gulir = ttk.Scrollbar(induk, orient="horizontal", command=s.gulir_x)
        s.gulir.pack(side="bottom", fill="x", padx=(126, 8), pady=(0, 3))
        f = tk.Frame(induk, bg=PANEL)
        f.pack(fill="both", expand=True, padx=(4, 6))
        s.tk_ = tk.Canvas(f, width=122, height=10, bg=PANEL, highlightthickness=0)
        s.tk_.pack(side="left", fill="y")
        tk.Frame(f, bg=DASAR, width=1).pack(side="left", fill="y")
        s.tl = tk.Canvas(f, height=10, bg=PANEL, highlightthickness=0)
        s.tl.pack(side="left", fill="both", expand=True)
        s.tl_gbr = s.tl.create_image(0, 0, anchor="nw")
        s.tl.create_line(0, 0, 0, 0, fill="white", width=1, tags="kepala")
        s.tl.create_polygon(0, 0, 0, 0, 0, 0, fill="white", outline="white", tags="gagang")
        s.tip_kepala = Tip(s.tk_, "")
        s.tk_.tag_bind("tb", "<Leave>", lambda e: s.tk_.configure(cursor=""))
        s.tk_.bind("<Motion>", lambda e: s.tk_.configure(cursor="sb_v_double_arrow") if s.tepi_lajur(e.y, 5) is not None else s.tk_.cget("cursor") == "sb_v_double_arrow" and s.tk_.configure(cursor=""))
        s.tk_.bind("<Button-1>", lambda e: s.tarik_mulai(e, 5))
        s.tk_.bind("<B1-Motion>", s.tarik_geser)
        s.tk_.bind("<ButtonRelease-1>", s.tarik_lepas)
        s.tk_.bind("<Double-1>", lambda e: s.tarik_dobel(e, 5))
        s.tk_.bind("<MouseWheel>", lambda e: s.roda(e, 0))
        s.tk_.bind("<Control-MouseWheel>", s.roda_tinggi)
        s.tl.bind("<Motion>", lambda e: s.tl.configure(cursor="sb_v_double_arrow" if s.tepi_lajur(e.y) is not None else "sb_h_double_arrow" if s.P and ((s.klip_kena(e) or (0, ""))[1] in ("kiri", "kanan") or s.tepi_blok(e)) else ""))
        s.tl.bind("<Configure>", lambda e: (s.tl.coords("petunjuk", e.width // 2, e.height // 2), s.gambar_garis()))
        s.tl.bind("<Button-1>", s.tl_tekan)
        s.tl.bind("<Double-1>", s.tl_dobel)
        s.tl.bind("<B1-Motion>", s.tl_geser)
        s.tl.bind("<ButtonRelease-1>", s.tl_lepas)
        s.tl.bind("<Button-3>", s.tl_kanan)
        s.tl.bind("<MouseWheel>", lambda e: s.roda(e, 0))
        s.tl.bind("<Shift-MouseWheel>", lambda e: s.roda(e, 1))
        s.tl.bind("<Alt-MouseWheel>", lambda e: s.roda(e, 1))
        s.tl.bind("<Control-MouseWheel>", lambda e: s.skala_ke(1.25 if e.delta > 0 else .8, e.x))

    def saklar_magnet(s):
        s.magnet = not s.magnet
        s.tb_magnet.atur(aktif=s.magnet)

    # skala & gulir: x piksel = detik * skala + TEPI - gx
    def pas(s):
        """Skala yang memuat seluruh isi, dengan sedikit ruang kosong di kanan."""
        return max(1, s.tl.winfo_width() - 2 * TEPI) * .94 / max(s.P.total, s.ujung)

    def skala(s):
        return s.z or s.pas()

    def X(s, t):
        return t * s.skala() + TEPI - s.gx

    def detik(s, x):
        return (x + s.gx - TEPI) / s.skala()

    def tl_waktu(s, x):
        return max(0., min(s.P.total - .05, s.detik(x)))

    def skala_ke(s, kali, x=None):
        """kali: pengali, 0 = pas selebar jendela, None = dari slider."""
        if not s.P:
            return
        if x is None:
            x = s.X(s.t)
            x = x if 0 <= x <= s.tl.winfo_width() else s.tl.winfo_width() / 2
        t, pas = s.detik(x), s.pas()
        kecil, maks = pas / 8, max(1600, pas * 8)              # terkecil 1/8 dari pas; terbesar satu frame 60 fps = 27 piksel
        s.z = pas if kali == 0 else kecil * (maks / kecil) ** s.v_zoom.get() if kali is None else max(kecil, min(maks, s.skala() * kali))
        if abs(s.z / pas - 1) < .001:                                 # pas: ikut kalau jendela diubah ukurannya
            s.z = None
        s.gx = t * s.skala() + TEPI - x
        s.v_zoom.set(np.log(s.skala() / kecil) / np.log(maks / kecil))
        s.gambar_garis()

    def lebar_isi(s):
        return max(s.P.total, s.ujung) * s.skala() + 2 * TEPI + .06 * max(0, s.tl.winfo_width() - 2 * TEPI)

    def batasi(s):
        s.gx = max(0, min(s.lebar_isi() - s.tl.winfo_width(), s.gx))
        s.gy = max(0, min(PENGGARIS + s.tinggi_isi() - s.tl.winfo_height(), s.gy))

    def gulir_x(s, cara, n, satuan=None):
        if s.P:
            s.gx = float(n) * s.lebar_isi() if cara == "moveto" else s.gx + float(n) * (s.tl.winfo_width() * .9 if satuan == "pages" else 40)
            s.gambar_garis()

    def roda(s, e, datar):
        if s.P:
            d = -e.delta / 120 * 60
            if datar or PENGGARIS + s.tinggi_isi() <= s.tl.winfo_height():
                s.gx += d
            else:
                s.gy += d
            s.gambar_garis()

    def tinggi_isi(s):
        return sum(h + 4 for _, h in s.daftar_lajur()) + 8

    def letak(s):
        """{track: (y atas, tinggi)} di kanvas."""
        ruang = s.tl.winfo_height() - PENGGARIS - s.tinggi_isi()      # letak atas tidak ikut bergeser saat lapisan ditarik, selama masih muat
        awal = ruang + sum(s.tinggi(n) - TINGGI for n in s.lapisan)
        y = PENGGARIS + max(4, min(ruang, awal // 2)) - s.gy
        out = {}
        for n, h in s.daftar_lajur():
            out[n] = (round(y), h)
            y += h + 4
        return out

    def lajur_di(s, y):
        return next((n for n, (y0, h) in s.letak().items() if y > PENGGARIS and y0 <= y < y0 + h + 4), None)

    def panjang(s, k):
        r, f = s.baris[k]
        if not r:
            q = s.A["tambah"][int(k[6:])]
            maks = 20
        else:
            q, maks = s.A["ubah"].get(k, {}), 1e9
        if "d" in q:
            return max(.05, q["d"])
        if str(f) in s.gel:
            return max(.05, min(maks, len(s.gel[str(f)]) / TITIK) - q.get("awal", 0))
        return min(20, f.stat().st_size / 24000) if r and f.exists() else 1

    def gambar_garis(s):
        """Lukis ulang garis waktu (digabung kalau diminta berkali-kali sekaligus)."""
        if s.lukis_no is None:
            s.lukis_no = s.after_idle(s.lukis)

    def blok_audio(s):
        """[(kunci pilihan, mulai, durasi, lapisan)] semua audio, termasuk yang sedang diseret."""
        q, r, z = s.sfx_geser or {"T": {}, "L": {}}, s.trim, 7 / s.skala()
        out = [(("vo", i), T, b - a, q["L"].get("vo", s.lapis("vo"))) for i, (a, b, T) in enumerate(s.P.lari_vo(s.A))]
        if s.ada_musik():
            a, b = s.P.rentang_musik(s.A)
            out.append((("musik", 0), a, b - a, q["L"].get("musik", s.lapis("musik"))))
        for k in s.tabel.get_children():
            out.append((("sfx", k), q["T"].get(k, float(s.tabel.set(k, "t"))), max(s.panjang(k), z), q["L"].get(k, s.lapis(k))))
        if r and r["gerak"]:                                   # ujungnya sedang ditarik
            out = [(k, r["kini"][0], r["kini"][1] - r["kini"][0], n) if k == r["key"] else (k, a, d, n) for k, a, d, n in out]
        return out

    def lukis(s):
        s.lukis_no = None
        w, h = s.tl.winfo_width(), s.tl.winfo_height()
        if not s.P or not s.baris and not s.A or w < 20 or h < 20:
            return
        s.batasi()
        im = Image.new("RGB", (w, h), PANEL)
        d, z, Y, L = ImageDraw.Draw(im), s.skala(), s.letak(), s.P.total
        kunci = s.P.G.get("kunci", [])
        nyala = {"teks": s.P.G["tampil"], "video": 1, "baru": 1, **{n: hidup(s.A, None, n) for n in s.lapisan}}
        for n, (y, t) in Y.items():
            d.rectangle((0, y, w, y + t - 1), fill=LAJUR)

        def kotak(n, a, b, y, t, isi, garis=None):
            x0, x1 = round(s.X(a)), max(round(s.X(a)) + 2, round(s.X(b)) - 1)
            if x1 < 0 or x0 > w:
                return None
            d.rounded_rectangle((max(-9, x0), y, min(w + 9, x1), y + t - 1), 3, fill=isi, outline=garis, width=2 if garis else 0)
            return x0, x1

        def judul(teks, x0, x1, y, latar=None, isi=TERANG):
            x = max(x0, 0) + 4
            teks = muat_teks(teks, min(x1, w) - x - 4)
            if teks:
                if latar:
                    d.rounded_rectangle((x - 2, y + 1, x + huruf(11).getlength(teks) + 3, y + 14), 2, fill=latar)
                d.text((x, y + 7), teks, font=huruf(11), fill=isi, anchor="lm")

        def suara(p, a, b, v, y, t, warna_, keras=1., ujung=None):
            """Batang suara di antara detik a..b hasil; p = puncak(), v = detik sumber di a. Tingginya mengikuti volume
            (keras, 1 = 0 dB, setinggi 60% supaya masih ada ruang untuk naik) dan fade (ujung = mulai, akhir, masuk, keluar)."""
            x0, x1 = max(0, round(s.X(a))), min(w, round(s.X(b)) - 1)
            y0, y1 = max(0, y), min(h, y + t)
            if x1 > x0 and y1 > y0 and p is not None and len(p):
                k = .6 * keras
                if ujung and any(ujung[2:]):
                    a0, b0, masuk, keluar = ujung
                    c = min(1, (b0 - a0) / (masuk + keluar))
                    T = s.detik(x0) + (np.arange(x1 - x0) + .5) / z
                    k = k * np.sin(np.pi / 2 * np.clip((T - a0) / max(1e-6, masuk * c), 0, 1)) ** 2 * np.sin(np.pi / 2 * np.clip((b0 - T) / max(1e-6, keluar * c), 0, 1)) ** 2
                m = gelombang(p, v + s.detik(x0) - a, x1 - x0, z, t, k)[y0 - y:y1 - y]
                q = np.asarray(im.crop((x0, y0, x1, y1))).copy()
                q[m] = warna(warna_)
                im.paste(Image.fromarray(q), (x0, y0))
        # teks
        dipilih = s.dipilih()
        y, t = Y["teks"]
        for i, (a, b, teks) in enumerate(s.P.frasa):
            if s.trim and s.trim["key"] == ("teks", i) and s.trim["gerak"]:
                a, b = s.trim["kini"]
            q = kotak("teks", a, b, y, t, F_TEKS, "white" if ("teks", i) in dipilih else None)
            if q and q[1] - q[0] > 22:
                judul(teks.replace("\n", " "), *q, y + 5)
        # video
        y, t = Y["video"]
        for i, (T, a, b) in enumerate(s.letak_klip()):
            on, n = ("klip", i) in dipilih, s.P.nomor(a)
            q = kotak("video", T, T + b - a, y, t, F_VIDEO)
            if not q:
                continue
            f, awal, _ = s.P.sumber()[n]
            film = s.film.get(n)
            if film is not None:
                tw = film.shape[2]
                for x in range(q[0] + tw * max(0, -q[0] // tw), min(w, q[1]), tw):
                    g = film[max(0, min(len(film) - 1, int(a - awal + (x - q[0]) / z)))]
                    im.paste(Image.fromarray(g[:, :max(1, min(tw, q[1] - x))]), (x, y + 17))
            judul(f"{Path(f).name}   {kode(b - a)}", *q, y + 1)
            if on:
                d.rounded_rectangle((q[0], y, q[1], y + t - 1), 3, outline="white", width=2)
        # audio: semua jenis dengan bentuk yang sama, menurut lapisannya
        m, P_ = s.A["musik_file"], s.A.get("pudar", {})
        for key, a, p, n in s.blok_audio():
            (j, k), (y, t) = key, Y.get(n, Y["baru"])
            on = j not in s.A.get("mati", ()) if j != "sfx" else s.tabel.set(k, "on") == "ya"
            q = kotak(n, a, a + p, y, t, F_AUDIO if on else "#343434")
            if not q:
                continue
            isi, atas, tinggi = F_GEL if on else "#4a4a4a", y + 15, t - 17
            if j == "vo":
                V = s.P.lari_vo(s.A)
                v = V[k][0] + a - V[k][2]
                f0, f1 = P_.get("vo", (0, 0))
                nama, u = s.nama_vo(v), (f0 if k == 0 else 0, f1 if k == len(V) - 1 else 0)
                suara(s.gel.get("vo"), a, a + p, v, atas, tinggi, isi, s.A.get("vo", 100) / 100, (a, a + p, *u))
            elif j == "musik":
                nama, u = s.teks_musik(), P_.get("musik", (0, 0))
                keras, ujung = s.A["musik"] / 100, (a, a + p, *u)
                h_ = s.gel.get(m or str(s.P.ho / f"bgm_{s.P.nama}.mp3"))
                if h_ is not None and len(h_):
                    if m:
                        suara(np.tile(h_, int(L * TITIK / len(h_)) + 2), a, a + p, a, atas, tinggi, isi, keras, ujung)
                    else:
                        h_ = np.tile(h_, int(s.P.dur_v * TITIK / len(h_)) + 2)
                        for b0, b1, T in s.P.lari():
                            x0, x1 = max(a, T), min(a + p, T + b1 - b0)
                            if x1 > x0:
                                suara(h_, x0, x1, b0 + x0 - T, atas, tinggi, isi, keras, ujung)
            else:
                r = s.data_baca(k)
                nama, u = s.tabel.set(k, "nama"), (r.get("masuk", 0), r.get("keluar", 0))
                suara(s.gel.get(str(s.baris[k][1])), a, a + p, r.get("awal", 0) + (a - s.trim["asal"][0] if s.trim and s.trim["key"] == key and s.trim["gerak"] else 0), atas, tinggi, isi, 10 ** (r.get("db", 0) / 20) * s.A["sfx"] / 100, (a, a + p, *u))
            if q[1] - q[0] > 30:
                judul(nama, *q, y, F_AUDIO2 if on and j != "sfx" else None, TERANG if on else REDUP)
            if any(u):                                         # garis miring = fade in / fade out
                k_ = min(1, p / sum(u))
                for x0, x1 in ((q[0], s.X(a + u[0] * k_)), (q[1], s.X(a + p - u[1] * k_))):
                    if abs(x1 - x0) > 1:
                        d.line((x0, y + t - 2, x1, y + 1), fill="#d8e6f2", width=1)
            if key in dipilih:
                d.rounded_rectangle((q[0], y, q[1], y + t - 1), 3, outline="white", width=2)
        y, t = Y["baru"]
        judul("Lepas audio di sini untuk menambah lapisan", max(0, s.X(0)), w, y + 10, isi=MATI)
        for n, (y, t) in Y.items():                            # track yang diam atau disembunyikan tampak redup
            if not nyala[n]:
                q = im.crop((0, max(0, y), w, y + t))
                im.paste(Image.blend(q, Image.new("RGB", q.size, LAJUR), .65), (0, max(0, y)))
        if s.garis_magnet is not None and (s.pk or s.trim or s.pegang):      # tepi yang sedang ditempeli
            x = round(s.X(s.garis_magnet))
            for y in range(PENGGARIS, h, 7):
                d.line((x, y, x, y + 3), fill="#ffd633", width=2)
        # bayangan saat menyeret klip
        if s.pk and s.pk[3]:
            y, t = Y["video"]
            i, mode, _, _, hasil, bayang = s.pk
            x0, x1 = (round(s.X(q)) for q in bayang)
            if mode == "badan":
                batas = round(s.X([*(q[0] for q in s.letak_klip()), L][hasil]))
                d.rounded_rectangle((x0, y + 4, x1, y + t - 5), 3, outline="white", width=1)
                d.rectangle((batas - 1, y - 4, batas + 1, y + t + 3), fill=AKSEN)
            else:
                d.rounded_rectangle((x0, y, x1, y + t - 1), 3, outline=AKSEN, width=2)
        if s.kotak and s.kotak["gerak"]:                       # kotak seleksi
            k = s.kotak
            x0, x1 = sorted((round(s.X(k["t"])), round(s.X(k["t1"]))))
            y0, y1 = sorted((round(k["y"] - s.gy), round(k["y1"] - s.gy)))
            x0, y0, x1, y1 = max(0, x0), max(PENGGARIS, y0), min(w - 1, x1), min(h - 1, y1)
            if x1 > x0 and y1 > y0:
                q = im.crop((x0, y0, x1, y1))
                im.paste(Image.blend(q, Image.new("RGB", q.size, AKSEN), .18), (x0, y0))
                d.rectangle((x0, y0, x1, y1), outline=AKSEN)
        # penggaris
        d.rectangle((0, 0, w, PENGGARIS), fill=PANEL)
        langkah = next(q for q in (.1, .2, .5, 1, 2, 5, 10, 15, 30, 60, 300, 1800) if q * z > 74)
        i = max(0, int(s.detik(0) / langkah / .2) - 1)
        while (x := s.X(i * langkah / 5)) < w:
            utama = i % 5 == 0
            d.line((x, 2, x, 12 if utama else 6), fill=REDUP if utama else MATI)
            if utama:
                v = i // 5 * langkah
                v = round(v, 3)
                d.text((x + 4, 9), f"{int(v // 60):02d}:{int(v % 60):02d}" + (f".{round(v * 10) % 10}" if langkah < 1 else ""), font=huruf(11), fill=REDUP, anchor="lm")
            i += 1
        s.tl_foto = ImageTk.PhotoImage(im)
        s.tl.itemconfigure(s.tl_gbr, image=s.tl_foto)
        s.gulir.set(s.gx / s.lebar_isi(), min(1, (s.gx + w) / s.lebar_isi()))
        s.lukis_kepala(Y, kunci)
        if s.ed and s.ed["i"] is not None:
            s.letak_edit()
        s.kepala()
        s.tb_urung.atur(hidup=bool(s.riwayat))
        s.tb_ulang.atur(hidup=bool(s.depan))

    def lukis_kepala(s, Y, kunci):
        """Kepala track: ikon, kunci, mata, dan tombol M / S seperti Premiere Pro."""
        c = s.tk_
        tanda = (tuple(Y.items()), tuple(kunci), tuple(s.A["bisu"]), tuple(s.A["solo"]), s.P.G["tampil"])
        if tanda == getattr(s, "tanda_kepala", None):
            return
        s.tanda_kepala = tanda
        c.delete("all")
        s.foto_kepala = []

        def taruh(gb, x, y, n=None, aksi=None, tip=""):
            s.foto_kepala.append(ImageTk.PhotoImage(gb))
            q = c.create_image(x, y, image=s.foto_kepala[-1])
            if aksi:
                c.itemconfigure(q, tags=("tb", f"{aksi}-{n}"))
                c.tag_bind(q, "<Button-1>", lambda e: s.tekan_kepala(n, aksi, bool(e.state & 1)))
                c.tag_bind(q, "<Enter>", lambda e: (c.configure(cursor="hand2"), s.tip_kepala.keluar(), setattr(s.tip_kepala, "teks", tip), s.tip_kepala.masuk(e)))
        for n, (y, t) in Y.items():
            if y + t < PENGGARIS or n == "baru":
                continue
            c.create_rectangle(0, y, 122, y + t - 1, fill=LAJUR, outline="")
            m = y + t // 2
            taruh(gambar_ikon({"teks": "teks", "video": "film"}.get(n, "nada"), REDUP, 15), 14, m)
            on = n in kunci
            taruh(gambar_ikon("kunci" if on else "kunci_buka", AKSEN if on else TERANG, 15), 40, m, n, "kunci", f"{'Buka kunci' if on else 'Kunci'} track {s.nama_lajur(n)}")
            if n == "teks":
                on = s.P.G["tampil"]
                taruh(gambar_ikon("mata" if on else "mata_tutup", TERANG if on else AKSEN, 16), 66, m, n, "mata", "Sembunyikan teks" if on else "Tampilkan teks")
            elif n != "video":
                c.create_line(52, y + t - 2, 70, y + t - 2, fill="#6a6a6a", width=2)      # pegangan: tarik untuk mengubah tinggi
                for x, huruf_, daftar, isi in ((68, "M", "bisu", "#3fae5a"), (92, "S", "solo", "#e0b93a")):
                    on = n in s.A[daftar]
                    gb = kotak_bulat(20, 20, 3, isi if on else TOMBOL, LAJUR)
                    ImageDraw.Draw(gb).text((10, 10), huruf_, font=huruf(12, True), fill="#141414" if on else TERANG, anchor="mm")
                    taruh(gb, x, m, n, daftar, f"{'Mute' if huruf_ == 'M' else 'Solo'}: {s.nama_lajur(n)}. Shift+klik untuk semua lapisan audio")
        c.create_rectangle(0, 0, 122, PENGGARIS, fill=PANEL, outline="")

    def tekan_kepala(s, n, aksi, semua=False):
        s.tip_kepala.keluar()
        if aksi == "kunci":
            L = s.P.G.get("kunci", [])
            s.P.simpan_gaya(kunci=[q for q in L if q != n] if n in L else [*L, n])
        elif aksi == "mata":
            s.tutup_edit()
            s.P.simpan_gaya(tampil=not s.P.G["tampil"])
            s.minta_gambar()
        else:
            if s.ekspor_proses:
                return s.status.set("Tunggu ekspor selesai dulu")
            L = s.A[aksi]
            if semua:
                s.A[aksi] = [] if n in L else list(s.lapisan)
            else:
                s.A[aksi] = [q for q in L if q != n] if n in L else [*L, n]
            s.simpan_suara()
            if s.A["bisu"] or s.A["solo"]:
                s.status.set("Terdengar: " + (", ".join(s.nama_lajur(q) for q in s.lapisan if hidup(s.A, None, q)) or "tidak ada"))
        s.gambar_garis()

    def terkunci(s, n):
        if s.P and n in s.P.G.get("kunci", []):
            s.status.set(f"Track {s.nama_lajur(n)} terkunci. Klik gemboknya untuk membuka.")
            return True
        return False

    def kepala(s):
        if not s.P:
            return
        x, w, h = s.X(s.t), s.tl.winfo_width(), s.tl.winfo_height()
        if s.main and s.main.loncat is None and not (s.pegang or s.trim or s.pk or s.kotak or s.gosok or s.ed) and not 0 <= x <= w - 20 and s.lebar_isi() > w + 1:      # ikuti saat diputar
            s.gx += x - 40
            s.gambar_garis()
            x = s.X(s.t)
        s.tl.coords("kepala", x, 10, x, h)
        s.tl.coords("gagang", x - 5, 1, x + 5, 1, x + 5, 9, x, 14, x - 5, 9)
        s.jam.configure(text=kode(s.t))
        if s.penuh:
            s.penuh.jam.configure(text=f"{kode(s.t)} / {kode(s.P.total)}")
            s.penuh.v.set(min(1, s.t / s.P.total))

    def tepi_magnet(s, kecuali=()):
        """[(detik, jangkauan piksel)] semua tepi yang bisa ditempeli; kecuali = kunci blok yang sedang diseret."""
        L = [(s.t, 8), (0., 8), (s.P.total, 8), *((q[0], 8) for q in s.letak_klip())]
        for k, a, d, _ in s.blok_audio():
            if k not in kecuali:
                L += [(a, 7), (a + (s.panjang(k[1]) if k[0] == "sfx" else d), 7)]
        for i, (a, b, _) in enumerate(s.P.frasa):              # teks rapat-rapat: jangkauannya lebih pendek
            if ("teks", i) not in kecuali:
                L += [(a, 5), (b, 5)]
        return L

    def tempel(s, t, kecuali=(), ujung=(0.,), asal=None, sampai=None):
        """Magnet: geser t supaya salah satu ujungnya (t + ujung) pas di tepi terdekat. asal = letak t sebelum diseret: tepi yang
        sudah menempel sejak awal diabaikan sampai t menjauh, supaya geseran kecil tetap bisa. sampai = (a, b) batas tepi tujuan."""
        s.garis_magnet = None
        if not s.magnet:
            return t
        if s.tepi_lain is None:
            s.tepi_lain = s.tepi_magnet(kecuali)
        z, pilih = s.skala(), None
        dekat = asal is not None and abs(t - asal) * z < 14
        for q, r in s.tepi_lain:
            if sampai and q != s.t and not sampai[0] - .001 <= q <= sampai[1] + .001:
                continue
            for u in ujung:
                d = abs(q - t - u) * z
                if d < r and q == s.t:                         # garis putih sengaja ditaruh di sana: didahulukan
                    d -= 6
                if d < r and (pilih is None or d < pilih[0]) and not (dekat and abs(q - asal - u) < .002):
                    pilih = d, q, u
        if pilih is None:
            return t
        s.garis_magnet = pilih[1]
        return pilih[1] - pilih[2]

    def cek_magnet(s, *ujung):
        """Garis penanda hanya tampil kalau ujungnya benar-benar sampai di sana (bisa tertahan batas)."""
        if s.garis_magnet is not None and not any(abs(u - s.garis_magnet) < .01 for u in ujung):
            s.garis_magnet = None

    def tl_kena(s, e):
        """Kunci SFX di bawah mouse, atau None."""
        k = s.audio_di(e.x, e.y)
        return k[1] if k and k[0] == "sfx" else None

    def audio_di(s, x, y):
        n, t = s.lajur_di(y), s.detik(x)
        return next((k for k, a, d, m in reversed(s.blok_audio()) if m == n and a - 1 / s.skala() <= t <= a + d), None) if n not in (None, "teks", "video", "baru") else None

    def tepi_blok(s, e):
        """(kunci pilihan, "kiri" / "kanan", mulai, akhir) kalau mouse di ujung blok audio atau teks, yang bisa ditarik seperti klip."""
        i = s.teks_kena(e)
        if i is not None:
            k, (a, b) = ("teks", i), s.P.frasa[i][:2]
        else:
            k = s.audio_di(e.x, e.y)
            if not k:
                return None
            a, d = next((a, d) for q, a, d, _ in s.blok_audio() if q == k)
            b = a + d
        if k in s.banyak:                                      # beberapa terpilih: menyeret selalu memindahkan semuanya
            return None
        x0, x1 = s.X(a), s.X(b)
        tepi = min(7, (x1 - x0) / 4)
        sisi = "kiri" if e.x - x0 < tepi else "kanan" if x1 - e.x < tepi else None
        return sisi and (k, sisi, a, b)

    def batas_tarik(s, k, a, b):
        """(paling awal, paling akhir) ujung blok k di waktu hasil; a..b letaknya sekarang."""
        P, (j, i) = s.P, k
        if j == "musik":
            return 0., P.total
        if j == "sfx":
            awal, utuh = s.data_baca(i).get("awal", 0), Proyek.isi(s.baris[i][1]).shape[1] / SR
            return max(0., a - awal), a + utuh - awal
        T, x, y = next((T, x, y) for x, y, T in P.lari(suara=True) if T - .001 <= (a + b) / 2 <= T + y - x + .001)      # bagian video tempat blok ini
        if j == "vo":
            V = P.lari_vo(s.A)
            return max([T, *(q[2] + q[1] - q[0] for q in V[:i])]), min([T + y - x, *(q[2] for q in V[i + 1:])])
        _, _, lo, hi = P.batas_teks(P.frasa_asal[i])
        return min(a, T + max(lo, x) - x), max(b, T + min(hi, y) - x)

    def pilih_lain(s, n):
        """Pilih musik / VO / teks / tidak ada; pilihan klip dan SFX dilepas."""
        s.klip_pilih, s.frasa_pilih, s.pilihan, s.banyak = None, None, n, set()
        s.lepas_tabel()
        s.kanan(n or "detail")
        s.gambar_garis()

    def lepas_tabel(s, K=()):
        """Samakan sorotan di tabel SFX dengan pilihan K (kosong = lepas semua)."""
        s.memuat = True
        s.tabel.selection_set([i for j, i in K if j == "sfx" and i in s.baris])
        s.memuat = False

    def tabel_dipilih(s):
        """Pilihan di tabel SFX berubah: diklik (Shift/Ctrl = banyak), atau disamakan dari garis waktu."""
        S = {("sfx", k) for k in s.tabel.selection()}
        if not S or s.memuat or s.banyak and S == {q for q in s.banyak if q[0] == "sfx"}:
            return
        if len(S) > 1:
            return s.pilih_banyak(S)
        s.banyak = set()
        s.pilih_sfx()

    def pilih_teks(s, i):
        """Pilih satu blok teks; pengaturan di kanan mengikuti jenisnya."""
        s.klip_pilih, s.frasa_pilih, s.pilihan, s.banyak = None, i, "teks", set()
        s.lepas_tabel()
        s.cocokkan_jenis([i])
        s.kanan("teks")
        s.gambar_garis()

    def cocokkan_jenis(s, L):
        j = "Teks Arab" if s.P.frasa_asal[min(L)][0] == "kartu" else "Subtitle"
        if s.jenis.get() != j:
            s.jenis.set(j)
            s.nav["Teks"] = j
            if s.tab_kini == "Teks":
                s.tab("Teks", j)

    def dipilih(s):
        """Semua yang sedang dipilih di garis waktu: {("klip", nomor), ("teks", nomor), ("sfx", kunci)}."""
        if s.banyak:
            return set(s.banyak)
        if s.klip_pilih is not None:
            return {("klip", s.klip_pilih)}
        if s.frasa_pilih is not None:
            return {("teks", s.frasa_pilih)}
        if s.pilihan in ("vo", "musik"):
            return {(s.pilihan, s.vo_pilih if s.pilihan == "vo" else 0)}
        k = s.terpilih()
        return {("sfx", k)} if k else set()

    def pilih_banyak(s, K, selesai=True):
        """selesai=False: kotak seleksi masih diseret, panel kanan belum diganti."""
        K = set(K)
        if selesai and len(K) == 1:
            (j, i), = K
            if j == "klip":
                return s.pilih_klip(i)
            if j == "teks":
                return s.pilih_teks(i)
            if j != "sfx":
                s.vo_pilih = i if j == "vo" else None
                return s.pilih_lain(j)
            s.pilih_lain(None)
            s.tabel.selection_set(i)
            return s.tabel.see(i)
        s.klip_pilih, s.frasa_pilih, s.pilihan, s.banyak = None, None, None, K
        s.lepas_tabel(K)
        if selesai:
            teks = [i for j, i in K if j == "teks"]
            if teks and len(teks) == len(K):
                s.cocokkan_jenis(teks)
            s.kanan("detail" if not K else "teks" if len(teks) == len(K) else "klip" if all(j == "klip" for j, _ in K) else "banyak")
            if K:
                s.status.set(f"{len(K)} dipilih. Del menghapus semuanya, Esc melepas pilihan")
        s.gambar_garis()

    def pilih_semua(s):
        """Ctrl+A: seluruh garis waktu, atau seluruh daftar kalau yang aktif tabel SFX / daftar teks."""
        if not s.P:
            return
        w, k = s.focus_get(), s.P.G.get("kunci", [])
        if w is s.tabel:
            return s.pilih_banyak([("sfx", q) for q in s.baris])
        if w is s.tabel_teks:
            s.tabel_teks.selection_set(s.tabel_teks.get_children())
            return s.daftar_dipilih()
        s.pilih_banyak([("teks", i) for i in range(len(s.P.frasa)) if "teks" not in k] + [("klip", i) for i in range(len(s.P.klip)) if "video" not in k] + [q for q, _, _, n in s.blok_audio() if n not in k])

    def dalam_kotak(s):
        """Isi track (yang tidak dikunci) yang tersentuh kotak seleksi."""
        k, kunci, Y, K = s.kotak, s.P.G.get("kunci", []), s.letak(), set()
        (a, b), (y0, y1) = sorted((k["t"], k["t1"])), sorted((k["y"] - s.gy, k["y1"] - s.gy))

        def kena(n):
            return n not in kunci and Y[n][0] < y1 and Y[n][0] + Y[n][1] > y0
        if kena("teks"):
            K |= {("teks", i) for i, (p, q, _) in enumerate(s.P.frasa) if p < b and q > a}
        if kena("video"):
            K |= {("klip", i) for i, (T, p, q) in enumerate(s.letak_klip()) if T < b and T + q - p > a}
        K |= {q for q, p, d, n in s.blok_audio() if p < b and p + d > a and kena(n)}
        return K

    def blok_di(s, e):
        """Kunci pilihan di bawah mouse, atau None."""
        q, i = s.klip_kena(e), s.teks_kena(e)
        return ("klip", q[0]) if q else ("teks", i) if i is not None else s.audio_di(e.x, e.y)

    def tl_tekan(s, e):
        if not s.P:
            return
        s.tutup_edit()
        s.tl.focus_set()
        s.pk = s.pegang = s.kotak = s.trim = s.tepi_lain = s.garis_magnet = None
        s.gosok = e.y <= PENGGARIS
        if s.tarik_mulai(e):
            return
        if s.gosok:                                            # penggaris: geser garis putih
            return s.ke(s.detik(e.x))
        tambah, k, t = e.state & 5, s.blok_di(e), s.detik(e.x)      # Shift atau Ctrl
        if tambah and k:
            return s.pilih_banyak(s.dipilih() ^ {k})
        if k and k[0] == "klip":
            s.pk = [*s.klip_kena(e), e.x, False, None, None]
            return
        q = s.tepi_blok(e) if k else None
        if q:
            s.trim = {"key": k, "sisi": q[1], "x0": e.x, "gerak": False, "asal": q[2:], "kini": q[2:]}
            return
        if k and k[0] in ("sfx", "vo", "musik"):
            L = s.nama_audio(s.banyak if k in s.banyak else {k})
            s.pegang = {"key": k, "x0": e.x, "y0": e.y, "nama": L, "T": {q: float(s.tabel.set(q, "t")) for q in L if q in s.baris}, "gerak": False, "datar": False}
            return
        awal = s.dipilih() if tambah else set()
        if k:
            s.pilih_banyak({k})
        elif not tambah:
            s.pilih_lain(None)
        s.kotak = {"t": t, "y": e.y + s.gy, "t1": t, "y1": e.y + s.gy, "x0": e.x, "y0": e.y, "awal": awal, "gerak": False}

    def teks_kena(s, e):
        t = s.detik(e.x)
        return next((i for i, (a, b, _) in enumerate(s.P.frasa) if a <= t < b), None) if s.lajur_di(e.y) == "teks" else None

    def tl_dobel(s, e):
        if s.tarik_dobel(e):
            return
        i = s.teks_kena(e) if s.P and not e.state & 5 else None
        if i is None:
            return s.tl_tekan(e)
        s.edit_teks(i)

    def tl_geser(s, e):
        if not s.P:
            return
        if s.tarik:
            return s.tarik_geser(e)
        if s.pk:
            return s.klip_geser(e)
        if s.gosok:
            s.ke(s.detik(e.x))
            return s.minta_gambar(gosok=True) if s.main else None      # gambar diam selama digeser, lanjut memutar saat dilepas
        if s.kotak:
            return s.kotak_geser(e)
        if s.trim:
            return s.trim_geser(e)
        p = s.pegang
        if not p:
            return
        dx, dy = e.x - p["x0"], e.y - p["y0"]
        if not p["gerak"]:
            if max(abs(dx), abs(dy)) < 4 or s.suara_terkunci(p["nama"]):
                return
            s.tutup_edit()
            p["gerak"] = True
        p["datar"] = p["datar"] or abs(dx) > 6                 # memindah lapisan lurus ke bawah tidak menggeser waktunya
        T, k, d = p["T"], p["key"][1], 0.
        if p["datar"] and T:
            a = T.get(k, min(T.values()))
            p1 = s.panjang(k) if k in T else 0.
            d = s.tempel(a + dx / s.skala(), {("sfx", q) for q in T}, (0., p1), a) - a      # awal atau akhir blok yang dipegang
            d = max(-min(T.values()), min(s.P.total - .05 - max(T.values()), d))      # jarak antar audio tetap sama
            s.cek_magnet(a + d, a + d + p1)
        urut, n = [*s.lapisan, "baru"], s.lajur_di(e.y)
        asal = s.lapis(s.nama_audio({p["key"]})[0])
        if n in ("teks", "video"):
            n = urut[0]
        turun = urut.index(n) - urut.index(asal) if n in urut else 0
        L = {q: urut[max(0, min(len(urut) - 1, urut.index(s.lapis(q)) + turun))] for q in p["nama"]}
        s.sfx_geser = {"T": {q: t + d for q, t in T.items()}, "L": L}
        s.status.set((f"{len(p['nama'])} audio" if len(p["nama"]) > 1 else s.tabel.set(k, "nama") if k in T else "Suara (VO)" if p["key"][0] == "vo" else "Musik")
                     + (f": {T[k] + d:.2f} dtk" if len(T) == 1 and k in T else f": digeser {d:+.2f} dtk" if d else "") + (f", ke {s.nama_lajur(n)}" if turun else ""))
        s.gambar_garis()

    def trim_geser(s, e):
        """Tarik ujung blok audio atau teks untuk memendekkan atau memanjangkannya lagi."""
        r = s.trim
        (j, i), (a, b) = r["key"], r["asal"]
        if not r["gerak"]:
            if abs(e.x - r["x0"]) < 3 or s.ekspor_proses or s.sibuk or (s.terkunci("teks") if j == "teks" else s.suara_terkunci([i if j == "sfx" else j])):
                return
            s.tutup_edit()
            if j == "sfx":                                     # blok sangat pendek digambar lebih lebar dari aslinya
                b = a + s.panjang(i)
            r.update(gerak=True, asal=(a, b), batas=s.batas_tarik(r["key"], a, b))
        g, (lo, hi), kecil = (e.x - r["x0"]) / s.skala(), r["batas"], min(.1, b - a)
        if r["sisi"] == "kiri":
            r["kini"] = max(lo, min(b - kecil, s.tempel(a + g, {r["key"]}, asal=a))), b
        else:
            r["kini"] = a, min(hi, max(a + kecil, s.tempel(b + g, {r["key"]}, asal=b)))
        s.cek_magnet(*r["kini"])
        s.status.set(f"Panjang {'teks' if j == 'teks' else 'audio'}: {r['kini'][1] - r['kini'][0]:.2f} dtk")
        s.gambar_garis()

    def trim_lepas(s, e):
        r, s.trim = s.trim, None
        k, (a, b), (a1, b1) = r["key"], r["asal"], r["kini"]
        j, i = k
        if not r["gerak"]:
            s.pilih_banyak({k})
            return s.ke(s.detik(e.x)) if j != "sfx" and not s.main else None
        s.gambar_garis()
        ga, gb = a1 - a, b1 - b
        if abs(ga) + abs(gb) < .002:
            return
        if j == "teks":
            return s.trim_teks(i, ga, gb)
        s.catat("audio", "A")
        if j == "sfx":
            q, asli = s.data(i)
            if ga:
                q.update({"t": round(q["t"] + ga, 3)} if asli is None else {"geser": round(q.get("geser", 0) + ga, 3)})
                q["awal"] = round(max(0, q.get("awal", 0) + ga), 3)
            q["d"] = round(b1 - a1, 3)
        else:
            R = copy.deepcopy(s.A.get("rentang", {}))
            if j == "musik":
                R["musik"] = [round(a1, 3), None if b1 > s.P.total - .02 else round(b1, 3)]
            else:
                x, y, _ = s.P.lari_vo(s.A)[i]
                L = dikurangi([tuple(q) for q in R.get("vo", ())], x + ga, y + gb)      # yang ditarik keluar terdengar lagi
                L += [q for q in ((x, x + ga), (y + gb, y)) if q[1] - q[0] > 1e-3]
                R["vo"] = [[round(p, 4), round(q, 4)] for p, q in sorted(L)]
            s.A["rentang"] = R
        s.simpan_suara()
        s.isi_tabel(pindah=[i if j == "sfx" else j])           # memanjang sampai menimpa audio lain: turun ke lapisan kosong
        s.simpan_suara()
        s.pilih_banyak({k})

    def trim_teks(s, i, ga, gb):
        P, asal = s.P, s.P.frasa_asal[i]
        a, b, _ = P.frasa[i]
        k = P.ke_v((a + b) / 2) - (a + b) / 2                  # waktu hasil -> waktu sumber
        jenis, x, y, no = P.rentang(asal)
        x1, y1 = a + k + ga if ga else x, b + k + gb if gb else y
        T, ass = P.atur_waktu(asal, x1, y1)
        lama, t = s.potret(["teks", "t"]), P.t
        if P.t.get("khusus") and not no:                       # posisi / ukuran khusus teks ini ikut rentang barunya
            m = (x + y) / 2
            P.t = {**P.t, "khusus": [{**q, "a": x1, "b": y1} if q["jenis"] == jenis and q["a"] - .002 <= m <= q["b"] + .002 else q for q in P.t["khusus"]]}
        try:
            s.pasang_teks(T, P.G["ass"], ass and ass.encode("utf-8-sig"))
        except Exception:
            P.t = t
            raise
        s.simpan_teks()
        s.catat("waktu teks", d=lama)
        s.pilih_banyak({("teks", min(range(len(P.frasa)), key=lambda n: abs(P.frasa[n][0] - a - ga)))} if P.frasa else set())
        s.status.set(f"Teks tampil {b + gb - a - ga:.2f} dtk (Ctrl+Z untuk mengembalikan)")

    def kotak_geser(s, e):
        k, w = s.kotak, s.tl.winfo_width()
        if not k["gerak"] and max(abs(e.x - k["x0"]), abs(e.y - k["y0"])) < 4:
            return
        s.gx += 24 if e.x > w - 8 else -24 if e.x < 8 else 0   # menyentuh tepi: ikut bergulir
        s.batasi()
        k.update(gerak=True, t1=s.detik(e.x), y1=e.y + s.gy)
        K = k["awal"] | s.dalam_kotak()
        if K != s.dipilih() or s.pilihan:
            s.pilih_banyak(K, False)
        s.status.set(f"{len(K)} dipilih")
        s.gambar_garis()

    def tl_lepas(s, e):
        s.gosok = False
        if s.tarik:
            return s.tarik_lepas(e)
        if s.pk:
            return s.klip_lepas(e)
        if s.kotak:
            k, s.kotak = s.kotak, None
            return s.pilih_banyak(s.dipilih()) if k["gerak"] else None if s.main and s.dipilih() else s.ke(s.detik(e.x))      # sambil diputar, klik blok hanya memilih
        if s.trim:
            return s.trim_lepas(e)
        p, s.pegang = s.pegang, None
        if not p:
            return
        q, s.sfx_geser = s.sfx_geser, None
        if not p["gerak"]:
            s.pilih_banyak({p["key"]})
            return s.ke(s.detik(e.x)) if p["key"][0] != "sfx" and not s.main else None
        pilihan = s.dipilih() if p["key"] in s.dipilih() else {p["key"]}
        s.catat("audio", "A")
        for n, t in q["T"].items():
            d, asli = s.data(n)
            if t != p["T"][n]:
                d.update({"t": round(s.P.ke_v(t), 3)} if asli is None else {"geser": round(s.P.ke_v(t) - asli, 3)})
        for n, l in q["L"].items():
            s.taruh_lapis(n, max(s.lapisan) + 1 if l == "baru" else l)
        s.simpan_suara()
        s.isi_tabel(pindah=[*q["L"]])
        s.simpan_suara()                                       # lapisan akhirnya baru pasti setelah tumpukan dirapikan
        s.pilih_banyak(pilihan)

    def tl_kanan(s, e):
        if not s.P:
            return
        s.tutup_edit()
        if s.blok_di(e) in s.banyak:
            L = [(f"Hapus {len(s.banyak)} yang dipilih", s.hapus, "Del")] + ([("Nyalakan / matikan suara", s.saklar_sfx)] if any(j in ("sfx", "vo", "musik") for j, _ in s.banyak) else [])
            return s.menu(*L, ("Lepas pilihan", lambda: s.pilih_lain(None), "Esc")).tk_popup(e.x_root, e.y_root)
        q, i = s.klip_kena(e), s.teks_kena(e)
        if i is not None:
            s.pilih_teks(i)
            return s.menu(("Ubah teks", lambda: s.edit_teks(i), "Enter"), ("Hapus teks", s.hapus, "Del")).tk_popup(e.x_root, e.y_root)
        if q:
            i, t = q[0], s.tl_waktu(e.x)
            s.pilih_klip(i)
            L = [("Potong di sini", lambda: s.potong(t), "Ctrl+B"), ("Hapus", s.hapus, "Del"), None]
            if i:
                L.append(("Pindah ke depan", lambda: s.pindah_klip(i, i - 1)))
            if i < len(s.P.klip) - 1:
                L.append(("Pindah ke belakang", lambda: s.pindah_klip(i, i + 2)))
            return s.menu(*L, ("Kembalikan video utuh", s.klip_utuh)).tk_popup(e.x_root, e.y_root)
        k = s.tl_kena(e)
        n = s.blok_di(e)
        if n and n[0] in ("vo", "musik"):
            s.pilih_banyak({n})
            return s.menu(("Nyalakan / matikan", s.saklar_sfx), ("Solo lapisan ini", lambda: s.tekan_kepala(s.lapis(n[0]), "solo")), *([("Ganti musik…", s.ganti_musik), ("Hapus", s.hapus, "Del")] if n[0] == "musik" else [])).tk_popup(e.x_root, e.y_root)
        if k:
            s.tabel.selection_set(k)
            L = [("Dengarkan", s.dengar), ("Nyalakan / matikan", s.saklar_sfx)] + ([] if s.baris[k][0] else [("Hapus", s.hapus_sfx, "Del")])
            s.menu(*L).tk_popup(e.x_root, e.y_root)

    def letak_klip(s):
        """[(mulai di hasil, a, z)]"""
        out, T = [], 0.
        for a, z in s.P.klip:
            out.append((T, a, z))
            T += z - a
        return out

    def klip_kena(s, e):
        """(nomor klip, "kiri" / "kanan" / "badan") di bawah mouse."""
        if s.lajur_di(e.y) != "video":
            return None
        for i, (T, a, b) in enumerate(s.letak_klip()):
            x0, x1 = s.X(T), s.X(T + b - a)
            if x0 <= e.x < x1:
                tepi = min(7, (x1 - x0) / 4)
                return i, "kiri" if e.x - x0 < tepi else "kanan" if x1 - e.x < tepi else "badan"

    def pilih_klip(s, i):
        s.pilih_lain(None)
        s.klip_pilih = i
        s.kanan("klip")

    def pindah_pilihan(s, d):
        i = s.klip_pilih
        if i is not None and 0 <= i + d < len(s.P.klip):
            s.pindah_klip(i, i - 1 if d < 0 else i + 2)

    def klip_geser(s, e):
        i, mode, x0, gerak, _, _ = s.pk
        if s.ekspor_proses or s.sibuk or (not gerak and (abs(e.x - x0) < 4 or s.terkunci("video"))):
            return
        s.tutup_edit()
        z, (T, a, b) = s.skala(), s.letak_klip()[i]
        if mode == "badan":
            batas = [q[0] for q in s.letak_klip()] + [s.P.total]
            hasil = min(range(len(batas)), key=lambda j: abs(s.X(batas[j]) - e.x))
            d = (e.x - x0) / z
            bayang = T + d, T + b - a + d
            s.status.set("Lepas untuk memindah klip ke garis toska")
        else:
            _, awal, panjang = s.P.sumber()[s.P.nomor(a)]
            lain, d = [q for j, q in enumerate(s.P.klip) if j != i], (e.x - x0) / z
            if mode == "kiri":
                d = s.tempel(T + d, asal=T, sampai=(T, T + b - a)) - T
                v = max([awal, *(q[1] for q in lain if q[1] <= a + 1e-4)])
                v = max(v, min(b - .1, round((a + d) * 60) / 60))
                hasil, bayang, lihat = [v, b], (T + v - a, T + b - a), v
            else:
                d = s.tempel(T + b - a + d, asal=T + b - a, sampai=(T, T + b - a)) - (T + b - a)
                v = min([awal + panjang, *(q[0] for q in lain if q[0] >= b - 1e-4)])
                v = min(v, max(a + .1, round((b + d) * 60) / 60))
                hasil, bayang, lihat = [a, v], (T, T + v - a), v - 1 / 30
            s.cek_magnet(*bayang)
            s.status.set(f"Panjang klip: {hasil[1] - hasil[0]:.2f} dtk")
            s.minta_gambar(lihat)
        s.pk = [i, mode, x0, True, hasil, bayang]
        s.gambar_garis()

    def klip_lepas(s, e):
        i, mode, x0, gerak, hasil, _ = s.pk
        s.pk = None
        s.gambar_garis()
        if not gerak:
            s.pilih_klip(i)
            return None if s.main else s.ke(s.detik(e.x))
        if mode == "badan":
            L = sorted(q for j, q in s.banyak if j == "klip") if ("klip", i) in s.banyak else []
            return s.pindah_klip(i, hasil) if len(L) < 2 else s.pindah_klip_banyak(L, hasil)
        klip, (T, a, b) = [list(q) for q in s.P.klip], s.letak_klip()[i]
        klip[i] = hasil
        if s.ubah_klip(klip, i, T if mode == "kiri" else T + hasil[1] - hasil[0] - .05):
            s.status.set("Klip dipendekkan" if hasil[1] - hasil[0] < b - a else "Klip dipanjangkan")

    def pindah_klip(s, i, j):
        """Pindahkan klip i ke batas j (0 = paling depan)."""
        if j in (i, i + 1):
            s.status.set("Siap")
            return s.pilih_klip(i)
        klip = [list(q) for q in s.P.klip]
        q = klip.pop(i)
        j -= j > i
        klip.insert(j, q)
        if s.ubah_klip(klip, j, sum(b - a for a, b in klip[:j])):
            s.status.set(f"Klip dipindah ke urutan {j + 1}")

    def pindah_klip_banyak(s, L, j):
        """Pindahkan beberapa klip (urutannya tetap) ke batas j."""
        sisa = [i for i in range(len(s.P.klip)) if i not in L]
        n = sum(i < j for i in sisa)
        urut = [*sisa[:n], *L, *sisa[n:]]
        if urut == sorted(urut):
            return s.status.set("Siap")
        klip = [list(s.P.klip[i]) for i in urut]
        if s.ubah_klip(klip, None, sum(b - a for a, b in klip[:n])):
            s.pilih_banyak({("klip", n + i) for i in range(len(L))})
            s.status.set(f"{len(L)} klip dipindah")

    def ubah_klip(s, klip, pilih=None, t=None, catat=True):
        if not s.P or s.ekspor_proses or s.sibuk:
            s.status.set("Tunggu proses yang sedang berjalan selesai dulu")
            return False
        if s.terkunci("video"):
            return False
        s.tutup_edit()
        if catat:
            s.riwayat, s.depan = (s.riwayat + [("klip", s.P.klip)])[-100:], []
        s.P.klip = klip
        s.P.simpan_potong()
        s.P.subtitle(**s.P.teks, tulis=False)                  # track teks ikut potongan
        s.versi += 1
        s.kotor, s.suara_siap, s.klip_pilih, s.frasa_pilih, s.pilihan, s.banyak = True, None, pilih, None, None, set()
        s.pasang_panjang()
        s.isi_tabel()
        s.isi_teks()
        s.kanan("detail" if pilih is None else "klip")
        s.isi_media(True)
        if s.main:                                             # sambil diputar: garis putih mengikuti gambar yang sedang tampil
            s.gambar_garis()
            s.segarkan()
        else:
            s.ke(s.t if t is None else t)
        return True

    def pasang_panjang(s):
        s.geser_sfx.batas(0, s.P.total - .05)
        s.jam2.configure(text=" / " + kode(s.P.total))

    def potong(s, t=None):
        if not s.P:
            return
        t = s.t if t is None else t
        for i, (T, a, b) in enumerate(s.letak_klip()):
            if T <= t < T + b - a:
                v = round((a + t - T) * 60) / 60
                if v - a < .1 or b - v < .1:
                    return s.status.set("Terlalu dekat dengan tepi klip. Geser garis putih dulu.")
                if s.ubah_klip([*s.P.klip[:i], [a, v], [v, b], *s.P.klip[i + 1:]], i + 1, T + v - a):
                    s.status.set(f"Dipotong di {T + v - a:.2f} dtk")
                return

    def hapus(s):
        """Klip yang dipilih, atau SFX tambahan yang dipilih."""
        if not s.P:
            return
        if s.focus_get() is s.tabel_teks and s.jenis.get() == "Teks hook" and s.tabel_teks.selection():
            if not s.terkunci("teks"):
                s.tutup_edit()
                L, lama = [s.teks_asal[int(i)] for i in s.tabel_teks.selection()], s.potret(["teks"])
                T, ass = s.P.hapus_isi(L)
                s.pasang_teks(T, s.P.G["ass"], ass and ass.encode("utf-8-sig"))
                s.catat("teks hook", d=lama)
                s.status.set(f"{len(L)} teks dihapus (Ctrl+Z untuk mengembalikan)")
            return
        if len(s.banyak) > 1 and any(j not in ("vo", "musik") for j, _ in s.banyak):
            return s.hapus_banyak()
        if s.pilihan == "musik" or ("musik", 0) in s.banyak:
            if not s.A["musik_file"]:
                return s.status.set("Musik bawaan tidak bisa dihapus. Pakai Nyala / mati atau M di lapisannya")
            s.ganti_musik("")
            return s.status.set("Musik dihapus" + (", kembali ke musik bawaan" if s.ada_musik() else "") + " (Ctrl+Z untuk mengembalikan)")
        if s.banyak:
            return s.status.set("Suara menempel pada klip video. Hapus klipnya, atau Mute")
        if s.pilihan == "vo":
            return s.status.set("Suara menempel pada klip video. Hapus klipnya, atau pakai Nyala / mati")
        i = s.klip_pilih
        if i is None and s.frasa_pilih is not None and s.frasa_pilih < len(s.P.frasa):
            s.tutup_edit()
            return s.ubah_teks(s.P.frasa_asal[s.frasa_pilih], "")
        if i is None:
            return s.hapus_sfx() if s.terpilih() else s.status.set("Klik dulu klip, teks, atau SFX yang mau dihapus")
        if len(s.P.klip) == 1:
            return s.status.set("Tinggal satu klip. Potong dulu, baru hapus bagiannya.")
        T = s.letak_klip()[i][0]
        if s.ubah_klip(s.P.klip[:i] + s.P.klip[i + 1:], None, T):
            s.status.set("Klip dihapus (Ctrl+Z untuk mengembalikan)")

    def hapus_banyak(s):
        """Hapus semua yang dipilih sekaligus; satu Ctrl+Z mengembalikan semuanya. SFX bawaan dimatikan, bukan dihapus."""
        if s.ekspor_proses or s.sibuk:
            return s.status.set("Tunggu proses yang sedang berjalan selesai dulu")
        klip, teks, sfx = ([i for j, i in s.banyak if j == q] for q in ("klip", "teks", "sfx"))
        jalur = {j for j, _ in s.banyak}                       # VO ikut klipnya; musik sepanjang video tidak ikut terhapus oleh kotak seleksi
        if any(L and s.terkunci(n) for L, n in ((klip, "video"), (teks, "teks"))) or s.suara_terkunci(sfx):
            return
        if len(klip) == len(s.P.klip):
            return s.status.set("Semua klip terpilih. Sisakan minimal satu klip (Shift+klik untuk melepasnya).")
        s.tutup_edit()
        lama = s.potret([*(["klip"] if klip else []), *(["teks"] if teks else []), *(["A"] if sfx else [])])
        if teks:                                               # yang bisa ditolak dikerjakan paling dulu
            T, ass = s.P.hapus_isi([s.P.frasa_asal[i] for i in teks])
            s.pasang_teks(T, s.P.G["ass"], ass and ass.encode("utf-8-sig"))
        mati = 0
        for k in sfx:
            if not k.startswith("tambah"):
                s.data(k)[0]["aktif"] = False
                mati += 1
        for i in sorted((int(k[6:]) for k in sfx if k.startswith("tambah")), reverse=True):
            s.A["tambah"].pop(i)
        if sfx:
            s.simpan_suara()
            s.isi_tabel()
        if klip:
            T = s.letak_klip()[min(klip)][0]
            s.ubah_klip([q for i, q in enumerate(s.P.klip) if i not in klip], None, T, catat=False)
        s.catat("pilihan", d=lama)
        s.pilih_lain(None)
        n, tetap = len(klip) + len(teks) + len(sfx) - mati, any(j in ("vo", "musik") for j in jalur)
        s.status.set(" dan ".join([f"{n} dihapus"] * (n > 0) + [f"{mati} SFX bawaan dimatikan"] * (mati > 0)) + ("; track VO dan musik dibiarkan" if tetap else "") + " (Ctrl+Z untuk mengembalikan)")

    # riwayat selain klip dan teks: (nama, {"klip", "teks", "A", "t"} -> keadaan sebelum diubah)
    def potret(s, kunci):
        d = {}
        for k in kunci:
            d[k] = {"klip": lambda: s.P.klip, "rupa": lambda: s.P.rupa, "t": lambda: s.P.t, "A": lambda: copy.deepcopy({"ubah": s.A["ubah"], "tambah": s.A["tambah"], "lapis": s.A.get("lapis", {}), "rentang": s.A.get("rentang", {})}),
                    "S": lambda: {"vo": 100, "pudar": {}, **{q: s.A[q] for q in ("vo", "musik", "sfx", "musik_file", "pudar") if q in s.A}}, "M": lambda: {"mati": list(s.A.get("mati", []))},
                    "teks": lambda: s.potret_teks(kunci[k][1] if isinstance(kunci, dict) else None)[1:]}[k]()
        return d

    def catat(s, nama, *kunci, d=None, gabung=False):
        """Ingat keadaan sebelum diubah. gabung: rentetan perubahan kecil (menggeser slider) jadi satu langkah."""
        kini = time.monotonic()
        if gabung and s.riwayat and s.riwayat[-1][0] == nama and kini - s.gaya_jam < 1 and not s.depan:
            s.gaya_jam = kini
            return
        s.gaya_jam = kini
        s.riwayat, s.depan = (s.riwayat + [(nama, d or s.potret(kunci))])[-100:], []
        s.tb_urung.atur(hidup=True)
        s.tb_ulang.atur(hidup=False)

    def pasang(s, d):
        """Kembalikan keadaan dari potret(); False kalau tracknya terkunci atau sedang sibuk."""
        if s.ekspor_proses or s.sibuk:
            s.status.set("Tunggu proses yang sedang berjalan selesai dulu")
            return False
        if any(k in d and s.terkunci(n) for k, n in (("klip", "video"), ("rupa", "video"), ("teks", "teks"), ("t", "teks"))):
            return False
        if "rupa" in d:
            s.P.rupa = d["rupa"]
            s.P.simpan_rupa()
            s.minta_gambar()
        if "teks" in d:
            s.pasang_teks(*d["teks"])
        if "A" in d:
            k = s.terpilih()
            s.A.update(copy.deepcopy(d["A"]))
            s.simpan_suara()
            s.isi_tabel(k)
        if "S" in d or "M" in d:                               # volume track dan musik; tombol Mute
            m = s.A["musik_file"]
            s.A.update(copy.deepcopy({**d.get("S", {}), **d.get("M", {})}))
            s.memuat = True
            s.pasang_volume()
            s.memuat = False
            s.simpan_suara()
            if s.A["musik_file"] != m:
                s.kumpulkan()
            s.isi_tabel(s.terpilih())
        s.isi_kanan()
        if "klip" in d:
            s.ubah_klip(d["klip"], catat=False)
        if "t" in d:
            s.P.t = d["t"]
            s.simpan_teks()
            s.isi_jenis()
            s.minta_gambar()
        return True

    def buang_sisi(s, sisi):
        """Buang bagian klip di kiri / kanan garis putih."""
        if not s.P:
            return
        for i, (T, a, b) in enumerate(s.letak_klip()):
            if T <= s.t < T + b - a:
                v = round((a + s.t - T) * 60) / 60
                baru = [v, b] if sisi == "kiri" else [a, v]
                if baru[1] - baru[0] < .1 or v - a < .02:
                    return s.status.set("Garis putih terlalu dekat dengan tepi klip")
                if s.ubah_klip([*s.P.klip[:i], baru, *s.P.klip[i + 1:]], i, T if sisi == "kiri" else s.t - .05):
                    s.status.set(f"Sisi {sisi} klip dihapus")
                return

    def urungkan(s):
        s.langkah("riwayat", "depan", "diurungkan")

    def langkah(s, dari, ke, pesan):
        """Satu langkah urungkan / ulangi, untuk klip maupun teks."""
        s.tutup_edit()
        L = getattr(s, dari)
        if not s.P or not L:
            return s.status.set(f"Tidak ada yang bisa {pesan}")
        jenis, *isi = L[-1]
        if len(isi) == 1 and isinstance(isi[0], dict):         # dari catat()
            kini = jenis, s.potret(isi[0])
            if not s.pasang(isi[0]):
                return
        elif jenis == "klip":
            kini = "klip", s.P.klip
            if not s.ubah_klip(isi[0], catat=False):
                return
        else:
            if s.terkunci("teks"):
                return
            kini = s.potret_teks(isi[1])
            s.pasang_teks(*isi)
        L.pop()
        getattr(s, ke).append(kini)
        s.tb_urung.atur(hidup=bool(s.riwayat))
        s.tb_ulang.atur(hidup=bool(s.depan))
        s.gaya_jam = 0.
        s.status.set(f"Perubahan {jenis} {pesan}")

    def ulangi(s):
        s.langkah("depan", "riwayat", "diulangi")

    def klip_utuh(s):
        if s.P and s.ubah_klip(s.P.klip_awal, None, 0):
            s.status.set("Video kembali utuh (Ctrl+Z untuk membatalkan)")

    def proyek_baru(s):
        if s.ekspor_proses or s.sibuk:
            return s.status.set("Tunggu proses yang sedang berjalan selesai dulu")
        s.stop()
        if s.ed:                                               # ketikan yang ditolak masih terbuka
            return
        dasar = time.strftime("%m%d")                          # bernama tanggal, seperti CapCut
        n = next((n for n, p in s.proyek.items() if p.parent == IMPOR and Proyek.kosong(p)), None)
        if n is None:                                          # yang masih kosong dipakai lagi, supaya tidak menumpuk
            n = s.nama_bebas(dasar)
            s.proyek = {n: Proyek.buat_kosong(IMPOR / n), **s.proyek}
        s.buka(n)

    @staticmethod
    def nama_folder(n):
        """Nama yang aman jadi nama folder."""
        n = re.sub(r"[^\w-]+", "-", n).strip("-_").lower()[:60].strip("-_")
        return f"{n}-video" if re.fullmatch(r"con|prn|aux|nul|com\d|lpt\d", n) else n

    def nama_bebas(s, dasar):
        ada = {n.lower() for n in s.proyek}
        nama, i = dasar, 2
        while nama in ada or (IMPOR / nama).exists():
            nama, i = f"{dasar}-{i}", i + 1
        return nama

    def pemilik(s, f):
        """Nama project yang memakai video f sebagai sumber atau hasilnya."""
        f = f.resolve()
        for n, p in s.proyek.items():
            try:
                d = json.loads((p / "postproduction/proyek.json").read_text(encoding="utf-8"))
                if f in ((p / d["masuk"]).resolve(), (p / d["keluar"]).resolve()):
                    return n
            except (OSError, ValueError, KeyError):            # satu project rusak tidak menghalangi yang lain
                pass

    def tambah_klip(s, isi=None, j=None):
        """Sisipkan video lain di batas klip j (bawaan: sesudah klip terpilih, atau paling akhir)."""
        if not s.P or s.ekspor_proses or s.sibuk:
            return s.status.set("Buka project dulu" if not s.P else "Tunggu proses yang sedang berjalan selesai dulu")
        if not isi or s.terkunci("video"):
            return
        if j is None:
            j = len(s.P.klip) if s.klip_pilih is None else s.klip_pilih + 1
        s.tutup_edit()
        s.sibuk, P = True, s.P
        s.status.set("Menambahkan klip…")

        def buat():
            baru = [P.tambah_sumber(f) for f in isi]
            s.siapkan(P)
            return baru

        def jadi(baru):
            s.sibuk = False
            klip = [*P.klip[:j], *baru, *P.klip[j:]]
            s.ubah_klip(klip, j, sum(b - a for a, b in klip[:j]))
            s.kumpulkan()
            s.status.set(f"{len(baru)} klip ditambahkan")
        s.pekerja.kerja(buat, jadi)

    def impor(s, jenis=None):
        """Satu pintu impor: video jadi klip (atau project baru), audio jadi SFX/musik, .srt/.ass jadi subtitle."""
        jenis = jenis or (*sorted(VIDEO_EXT), *sorted(AUDIO_EXT), *sorted(TEKS_EXT))
        f = filedialog.askopenfilenames(title="Impor", filetypes=[("File yang didukung", " ".join("*" + x for x in jenis)), ("Semua file", "*.*")])
        if f:
            video = [q for q in f if Path(q).suffix.lower() in VIDEO_EXT]
            lain = [q for q in f if q not in video]
            if video and s.P:
                s.tambah_klip([Path(q) for q in video])
                if lain:
                    s.pekerja.kerja(lambda: None, lambda _: s.dilepas(lain, -1, -1))      # setelah klip masuk
            else:
                s.dilepas(list(f), -1, -1)

    def dilepas(s, isi, x, y):
        """Audio -> SFX/musik, video -> proyek baru, .srt -> subtitle."""
        isi = [Path(f) for f in isi]
        kenal = {f: next((n for n, e in (("audio", AUDIO_EXT), ("video", VIDEO_EXT), ("srt", TEKS_EXT)) if f.suffix.lower() in e), None) for f in isi}
        if None in kenal.values():
            return s.gagal(ValueError("Jenis file ini belum didukung: " + ", ".join(f.name for f, j in kenal.items() if not j) + "\n\nYang bisa: audio (mp3, wav, m4a…), video (mp4, mov…), dan subtitle (.srt, .ass)."))
        if s.ekspor_proses or s.sibuk:
            return s.kotak_pesan(messagebox.showinfo, "Tunggu proses yang sedang berjalan selesai dulu.")
        s.lift()
        video = [f for f, j in kenal.items() if j == "video"]
        srt = [f for f, j in kenal.items() if j == "srt"]
        audio = [f for f, j in kenal.items() if j == "audio"]
        if video:
            if s.P and s.winfo_containing(x, y) is s.tl:       # ke garis waktu: jadi klip di project ini
                t = s.tl_waktu(x - s.tl.winfo_rootx())
                batas = [q[0] for q in s.letak_klip()] + [s.P.total]
                return s.tambah_klip(video, min(range(len(batas)), key=lambda i: abs(batas[i] - t)))
            if len(video) > 1 and not s.kosong:
                return s.gagal(ValueError("Untuk project baru, lepas satu video saja. Video lainnya lepas ke garis waktu supaya jadi klip."))
            return s.impor_video(video[0], srt[0] if srt else None, audio, lain=video[1:])
        if not s.P:
            return s.status.set("Impor videonya dulu, baru audio atau subtitle")
        if srt:
            s.pakai_subtitle(srt[0])
        if audio:
            s.lepas_audio(audio, x, y)

    def pakai_subtitle(s, f):
        (s.pakai_srt if f.suffix.lower() == ".srt" else s.impor_ass)(f)

    def lepas_audio(s, audio, x, y):
        w = s.winfo_containing(x, y)
        t, musik = s.t, None
        if w is s.tl:
            musik = s.audio_di(x - s.tl.winfo_rootx(), y - s.tl.winfo_rooty()) == ("musik", 0)      # dilepas di atas musik latar = menggantinya
            t = s.tl_waktu(x - s.tl.winfo_rootx())
        elif w is not None and str(w).startswith(str(s.halaman["Musik"])):
            musik = True
        for f in audio:
            d = Proyek.isi(f).shape[1] / SR
            m = musik
            m = m or d > 25 and not s.ada_musik()              # audio panjang pertama jadi musik latar; selebihnya lapisan biasa
            if m:
                s.ganti_musik(str(f))
            else:
                s.masuk_sfx(f, t, d)
                t = min(s.P.total - .05, t + min(d, 20))         # beberapa file: berurutan

    def salin(s, f):
        """Salin ke folder proyek supaya tidak hilang kalau file aslinya dipindah."""
        f, d = Path(f), s.P.akar / "postproduction/audio_tambahan"
        d.mkdir(exist_ok=True)
        if f.parent.resolve() == d.resolve():
            return str(f)
        g, i = d / f.name, 2
        while g.exists() and g.read_bytes() != f.read_bytes():
            g, i = d / f"{f.stem}_{i}{f.suffix}", i + 1
        if not g.exists():
            shutil.copy2(f, g)
        return str(g)

    def masuk_sfx(s, f, t, d=None, catat=True, musik=False):
        d, t = d or Proyek.isi(f).shape[1] / SR, max(0, min(t, s.P.total - .05))      # garis putih boleh lewat akhir video, audionya tidak
        if catat:
            s.catat("SFX", "A")
        s.A["tambah"].append({"t": round(s.P.ke_v(t), 2), "file": s.salin(f), "db": 0, "aktif": True, "d": round(d, 2), **({"musik": True} if musik or d > 20 else {})})
        s.simpan_suara()
        s.isi_tabel(f"tambah{len(s.A['tambah']) - 1}")
        s.kumpulkan()
        s.status.set(f"Audio masuk di detik {t:.2f}" + ("" if s.main else ", tekan Putar"))

    def pakai_srt(s, f):
        if s.terkunci("teks"):
            return
        P, p = s.P, s.P.akar / "postproduction/proyek.json"
        baris = P.baris_dari_srt(f)
        if P.teks["baris"] and s.tanya("Ganti subtitle", f"Ganti subtitle {P.akar.name} dengan {f.name}?\n\nTeks hook dan teks Arab tidak berubah. Subtitle lama disimpan di proyek_sebelumnya.json.", "Ganti", "Batal") != 0:
            return
        s.tutup_edit()
        lama, P.teks, ass = P.teks, {**P.teks, "baris": baris}, P.G["ass"]
        P.simpan_gaya(ass=None)                                # file .ass utuh diganti subtitle ini
        try:
            P.subtitle(**P.teks, tulis=False)
        except Exception:
            P.teks = lama
            P.simpan_gaya(ass=ass)
            P.subtitle(**lama, tulis=False)
            raise
        shutil.copy2(p, p.with_name("proyek_sebelumnya.json"))
        d = json.loads(p.read_text(encoding="utf-8"))
        tulis_utuh(p, json.dumps({**d, "teks": P.teks}, ensure_ascii=False, indent=1))
        s.riwayat, s.depan = ([q for q in L if q[0] != "teks" and not (isinstance(q[1], dict) and {"teks", "t"} & set(q[1]))] for L in (s.riwayat, s.depan))      # ketikan lama milik subtitle yang diganti
        P.t = {**P.t, "khusus": [q for q in P.t.get("khusus", ()) if q["jenis"] != "kata"]}
        s.simpan_teks()
        s.status.set("Subtitle diganti")
        s.gaya_berubah()

    def impor_video(s, f, srt=None, audio=(), nama=None, lain=()):
        """Video pertama untuk project kosong yang terbuka, atau project baru bernama file f. lain = video berikutnya, jadi klip."""
        if s.kosong:
            nama = s.nama
        if not nama:
            lama = s.pemilik(f)
            if lama:
                s.buka(lama)
                return s.status.set(f"{f.name} sudah ada di daftar")
            nama = s.nama_bebas(s.nama_folder(f.stem) or "video")
        s.stop()
        s.sibuk = True
        s.status.set("Memasukkan video…")

        def jadi(p):
            s.sibuk = False
            s.proyek = {nama: p, **s.proyek}
            s.buka(nama)
            if srt:
                s.pakai_subtitle(srt)
            if audio:
                s.lepas_audio(audio, -1, -1)
            if lain:
                s.tambah_klip(list(lain))
        s.pekerja.kerja(lambda: Proyek.impor(f, IMPOR / nama), jadi)

    # ------------------------------------------------------------ jendela ekspor
    def susun_ekspor(s):
        j = s.j_ekspor = s.kotak_dialog("Ekspor")
        j.tb_tutup.perintah = s.tutup_ekspor
        j.bind("<Button-1>", lambda e: s.klik_luar(e, True), add="+")
        j.bind("<ButtonRelease-1>", lambda e: s.klik_luar(e, False), add="+")
        f = tk.Frame(j.badan, bg=PANEL)
        f.pack(padx=20, pady=18)
        s.sampul = tk.Label(f, bg="black", bd=0)
        s.sampul.pack(side="left", anchor="n", padx=(0, 22))
        k = tk.Frame(f, bg=PANEL)
        k.pack(side="left", anchor="n")
        s.tujuan = tk.StringVar()
        s.nama_ekspor = s.isian_baris(k, "Nama")
        r = tk.Frame(k, bg=PANEL)
        r.pack(fill="x", pady=5)
        s.label(r, "Ekspor ke:", REDUP, width=16, anchor="w").pack(side="left")
        tk.Entry(r, textvariable=s.tujuan, width=38, bg=DASAR, fg=TERANG, insertbackground=TERANG, relief="flat", font=HURUF, highlightthickness=1, highlightbackground=GARIS, highlightcolor=AKSEN).pack(side="left", ipady=4)
        Tombol(r, s.pilih_tujuan, teks="…", gaya="isi", tinggi=26).pack(side="left", padx=(6, 0))
        s.tujuan.trace_add("write", lambda *_: s.nama_ekspor.configure(text=Path(s.tujuan.get() or "-").stem))
        for a, b in (("Resolusi", "1080P (1080 × 1920)"), ("Codec", "H.264"), ("Format", "mp4"), ("Frame rate", "60 fps")):
            s.isian_baris(k, a).configure(text=b)
        r = tk.Frame(k, bg=PANEL)
        r.pack(fill="x", pady=5)
        s.label(r, "Mode:", REDUP, width=16, anchor="w").pack(side="left")
        s.cepat = tk.BooleanVar(value=True)
        q = [Tombol(r, None, teks=t, gaya="nav", tinggi=26, aktif=a, tip=tip) for t, a, tip in (("Cepat", True, "Pakai kartu grafis, sekitar 1–3 menit"), ("File kecil", False, "Lebih lambat, sekitar 7–10 menit"))]

        def mode(v):
            s.cepat.set(v)
            q[0].atur(aktif=v)
            q[1].atur(aktif=not v)
        for b, v in zip(q, (True, False)):
            b.perintah = lambda v=v: mode(v)
            b.pack(side="left", padx=(0, 6))
        s.maju = tk.Canvas(k, height=4, bg=TOMBOL, highlightthickness=0)
        s.maju.pack(fill="x", pady=(14, 0))
        s.maju.create_rectangle(0, 0, 0, 4, fill=AKSEN, outline="", tags="isi")
        s.l_ekspor = s.label(k, warna=REDUP, wraplength=430, justify="left")
        s.l_ekspor.pack(anchor="w", pady=(8, 12))
        r = tk.Frame(k, bg=PANEL)
        r.pack(anchor="e")
        Tombol(r, lambda: os.startfile(Path(s.tujuan.get()).parent), teks="Buka folder", gaya="isi").pack(side="left")
        s.tb_batal = Tombol(r, s.tutup_ekspor, teks="Batal", gaya="isi", lebar=80)
        s.tb_batal.pack(side="left", padx=8)
        s.tb_ekspor = Tombol(r, s.ekspor, teks="Ekspor", gaya="utama", lebar=90)
        s.tb_ekspor.pack(side="left")

    def buka_ekspor(s):
        if not s.P:
            return s.status.set("Buka project dulu")
        s.stop()
        if s.ed:                                               # ketikan ditolak: jangan mengekspor teks yang lama diam-diam
            return
        if s.raw:
            r, w, h = s.raw
            q = Image.frombytes("RGB", (w, h), r).resize((180, 320), Image.LANCZOS)
            s.foto_sampul = ImageTk.PhotoImage(q)
            s.sampul.configure(image=s.foto_sampul)
        if not s.ekspor_proses:
            s.tb_batal.atur(teks="Batal")
            diam = [s.nama_lajur(q) for q in s.lapisan if not hidup(s.A, None, q)]
            s.kemajuan(0)
            s.l_ekspor.configure(fg="#e0b93a" if diam or not s.P.G["tampil"] else REDUP, text=" ".join(filter(None, [
                f"Mute/Solo aktif, jadi tidak ikut terdengar di hasil: {', '.join(diam)}." if diam else "", "Track teks disembunyikan, jadi hasilnya tanpa teks." if not s.P.G["tampil"] else ""]))
                or f"Durasi {kode(s.P.total)}. File lama baru diganti setelah ekspor selesai utuh.")
        s.tampilkan(s.j_ekspor)

    def tutup_ekspor(s):
        """Saat mengekspor tombol Batal menghentikan ekspor; selain itu menutup jendelanya."""
        if s.ekspor_proses:
            return s.batal()
        s.j_ekspor.grab_release()
        s.j_ekspor.withdraw()
        s.focus_force()

    def klik_luar(s, e, tekan):
        """Jendela Ekspor mengunci klik di luar jendelanya; tombol tutup dan kecilkan aplikasi tetap harus jalan."""
        j = s.j_ekspor
        luar = not (0 <= e.x_root - j.winfo_rootx() < j.winfo_width() and 0 <= e.y_root - j.winfo_rooty() < j.winfo_height())
        if tekan:
            j.luar = luar
            return
        if not luar or not getattr(j, "luar", False):
            return
        for n, b in s.tb_jendela.items():
            if 0 <= e.x_root - b.winfo_rootx() < b.winfo_width() and 0 <= e.y_root - b.winfo_rooty() < b.winfo_height():
                return s.after_idle({"tutup": s.tutup, "mini": s.iconify}.get(n, s.bell))
        s.bell()
        j.lift()

    def kemajuan(s, v):
        s.maju.coords("isi", 0, 0, s.maju.winfo_width() * v, 4)

    def ui(s, fn, *a):
        s.pesan.put((fn, a))

    def pompa(s):
        s.after(15, s.pompa)                                   # dijadwalkan dulu: satu kesalahan atau kotak pesan tidak boleh menghentikan antrean
        for _ in range(s.pesan.qsize()):
            try:
                fn, a = s.pesan.get_nowait()
            except queue.Empty:
                return
            try:
                fn(*a)
            except Exception as e:
                s.report_callback_exception(type(e), e, e.__traceback__)

    def kotak_pesan(s, fn, isi):
        """Kotak pesan Windows di atas jendela yang sedang dipakai, supaya tidak tersembunyi di belakang jendela Ekspor."""
        return fn("Editor Video", isi, parent=s.j_ekspor if s.j_ekspor.winfo_viewable() else s)

    def report_callback_exception(s, jenis, e, tb):
        traceback.print_exception(jenis, e, tb)
        s.gagal(e)

    def gagal(s, e):
        s.sibuk = False
        s.tutup_penuh()                                        # pesannya jangan tertutup layar penuh
        s.status.set(f"Ada yang gagal: {e}"[:160])
        if s.ada_galat:                                        # satu kotak saja, jangan bertumpuk
            return
        s.ada_galat = True
        try:
            s.kotak_pesan(messagebox.showerror, f"{e}" or type(e).__name__)
        finally:
            s.ada_galat = False

    def tutup(s):
        if s.ekspor_proses and not s.kotak_pesan(messagebox.askyesno, "Ekspor masih berjalan. Batalkan dan tutup?"):
            return
        for fn in (s.stop, s.simpan_posisi, s.ulang_simpan):
            try:
                fn()
            except Exception:                                  # aplikasi harus selalu bisa ditutup
                traceback.print_exc()
        if s.tunda and not s.kotak_pesan(messagebox.askyesno, "Perubahan terakhir belum bisa disimpan:\n\n" + "\n".join(map(str, s.tunda)) + "\n\nTutup saja dan buang perubahan itu?"):
            return
        s.batal()
        winsound.PlaySound(None, 0)
        s.withdraw()                                           # langsung hilang dari layar, sisanya dibereskan sesudahnya
        s.jendela.lepas()
        s.destroy()
        s.bereskan()

    def bereskan(s):
        """Hentikan ffmpeg yang masih jalan dan beri waktu sebentar untuk menghapus berkas sementaranya."""
        DITUTUP.set()
        batas = time.time() + 3
        while time.time() < batas:
            for p in ANAK.copy():
                if p.poll() is None:
                    try:
                        p.kill()
                    except OSError:
                        pass
            if not (s.pekerja.bekerja or s.latar.bekerja or s.utas_ekspor and s.utas_ekspor.is_alive()):
                break
            time.sleep(.05)
        shutil.rmtree(s.dir, ignore_errors=True)

    # ------------------------------------------------------------ project kosong, nama, simpan otomatis
    def buka_kosong(s, nama):
        """Project tanpa video: semua panel dikosongkan, menunggu video pertama."""
        s.tutup_penuh()
        s.P = s.A = s.raw = None
        s.nama, s.kosong, s.no_proyek = nama, s.proyek[nama], s.no_proyek + 1
        s.klip_pilih, s.frasa_pilih, s.pilihan, s.riwayat, s.depan, s.suara_siap, s.pk, s.pegang = None, None, None, [], [], None, None, None
        s.banyak, s.kotak, s.gosok = set(), None, False
        s.film, s.gel, s.baris, s.z, s.gx, s.gy, s.t, s.ujung = {}, {}, {}, None, 0, 0, 0., 0.
        s.memuat = True
        for w in (s.tabel, s.tabel_teks):
            w.delete(*w.get_children())
        s.memuat = False
        s.rak.kosongkan()
        s.kunci_gaya = s.tanda_kepala = None
        s.rak_gaya.kosongkan()
        s.info_teks.configure(text="Belum ada teks. Impor video dulu.")
        s.info_ass.configure(text="")
        s.tb_lepas.pack_forget()
        s.nama_musik.configure(text="")
        for q in s.isian.values():
            q.configure(text="")
        s.isian["Nama"].configure(text=s.nama_tampil(nama))
        s.isian["Jalur"].configure(text=str(s.kosong))
        s.kanan("detail")
        s.tk_.delete("all")
        s.kanvas.itemconfigure(s.gbr, image="")
        s.tl.itemconfigure(s.tl_gbr, image="")
        s.tl.coords("kepala", -9, 0, -9, 0)
        s.tl.coords("gagang", *[-9] * 10)
        s.gulir.set(0, 1)
        s.jam.configure(text=kode(0))
        s.jam2.configure(text=" / " + kode(0))
        s.tb_urung.atur(hidup=False)
        s.tb_ulang.atur(hidup=False)
        s.judul.set(s.nama_tampil(nama))
        s.simpan_pilihan(terakhir=nama, dibuka={**s.pilihan_app.get("dibuka", {}), nama: round(time.time())})
        s.isi_proyek()
        s.tab("Media", "Media")
        s.petunjuk()
        s.status.set("Project baru siap")

    def petunjuk(s):
        """Ajakan impor di pemutar dan garis waktu, hanya saat project masih kosong."""
        for c in (s.kanvas, s.tl):
            c.delete("petunjuk")
        if s.kosong:
            for c, teks in ((s.kanvas, "+  Impor video\n\natau seret file ke sini"), (s.tl, "Seret video ke sini untuk mulai")):
                c.create_text(c.winfo_width() // 2, c.winfo_height() // 2, text=teks, fill=REDUP, font=("Segoe UI", 11), justify="center", tags="petunjuk")
                c.tag_bind("petunjuk", "<Button-1>", lambda e: s.after_idle(s.impor))
                c.tag_bind("petunjuk", "<Enter>", lambda e, c=c: c.itemconfigure("petunjuk", fill=AKSEN))
                c.tag_bind("petunjuk", "<Leave>", lambda e, c=c: c.itemconfigure("petunjuk", fill=REDUP))

    def nama_tampil(s, n):
        """Nama yang dilihat pengguna; foldernya sendiri tidak pernah diganti nama."""
        try:
            return (s.proyek[n] / "postproduction/judul.txt").read_text(encoding="utf-8").strip() or n
        except (OSError, ValueError, KeyError):
            return n

    def ganti_nama(s):
        if s.nama not in s.proyek or getattr(s, "e_nama", None):
            return
        v = tk.StringVar(value=s.nama_tampil(s.nama))
        n0 = s.nama
        e = s.e_nama = tk.Entry(s.bar, textvariable=v, width=34, justify="center", bg=PANEL, fg=TERANG, insertbackground=TERANG, relief="flat", font=("Segoe UI Semibold", 9), highlightthickness=1, highlightbackground=AKSEN, highlightcolor=AKSEN)
        e.place(relx=.5, rely=.5, anchor="center", height=26)
        e.select_range(0, "end")
        e.icursor("end")
        e.focus_set()

        def selesai(simpan):
            if s.e_nama is not e:
                return
            s.e_nama, t = None, " ".join(v.get().split())[:80]
            e.destroy()
            if not simpan or not t or t == s.nama_tampil(n0):
                return
            if any(s.nama_tampil(q).lower() == t.lower() for q in s.proyek if q != n0):
                return s.status.set(f"Nama {t} sudah dipakai project lain")
            tulis_utuh(s.proyek[n0] / "postproduction/judul.txt", t)
            s.isi_proyek()
            if s.nama == n0:
                s.judul.set(t)
                s.isian["Nama"].configure(text=t)
                if s.P and s.P.akar.parent == IMPOR and not s.ekspor_proses:
                    s.P.keluar = s.P.akar / f"{s.nama_folder(t) or n0}_FINAL.mp4"
                    s.tujuan.set(str(s.P.keluar))
            s.status.set("Nama project diganti")
        e.bind("<Return>", lambda e: selesai(True))
        e.bind("<Escape>", lambda e: selesai(False))
        e.bind("<FocusOut>", lambda e: selesai(True))

    def simpan_pilihan(s, **ubah):
        s.pilihan_app = {**s.pilihan_app, **ubah}
        try:
            tulis_utuh(PILIHAN, json.dumps(s.pilihan_app, ensure_ascii=False))
        except OSError:                                        # hanya kenyamanan: jangan mengganggu pekerjaan
            traceback.print_exc()

    def simpan_posisi(s):
        """Ingat letak garis putih project yang terbuka."""
        q = s.pilihan_app.get("posisi", {})
        if s.P and not s.main and q.get(s.nama) != round(s.t, 2):
            s.simpan_pilihan(posisi={**q, s.nama: round(s.t, 2)})

    def simpan_berkas(s, f, isi, coba=40):
        """Simpan sekarang juga; kalau gagal (disk penuh, berkas terkunci) dicoba lagi oleh pantau()."""
        f = Path(f)
        try:
            tulis_utuh(f, isi, coba)
            s.tunda.pop(f, None)
        except OSError:
            traceback.print_exc()
            s.tunda[f] = isi

    def ulang_simpan(s):
        for f, isi in list(s.tunda.items()):
            s.simpan_berkas(f, isi, 1)                         # dipanggil tiap detik: jangan menahan tampilan

    @staticmethod
    def cari_proyek():
        """Semua project di repo, yang terakhir diubah paling atas."""
        L = []
        for p in (*AKAR.glob("video/*/postproduction/proyek.json"), *IMPOR.glob("*/postproduction/proyek.json")):
            try:
                L.append((-p.stat().st_mtime, p.parents[1]))
            except OSError:                                    # sedang diganti
                pass
        return {p.name: p for _, p in sorted(L)}

    def segarkan_proyek(s):
        """Ikutkan project yang baru dibuat di luar aplikasi, buang yang sudah tidak ada."""
        s.proyek = {**s.cari_proyek(), **{k: p for k, p in s.proyek.items() if (p / "postproduction/proyek.json").exists()}}

    def terakhir_dipakai(s, n):
        """Kapan project terakhir dibuka atau diubah."""
        jam = s.pilihan_app.get("dibuka", {}).get(n, 0)
        for f in (s.proyek[n] / "postproduction").glob("*.json"):
            try:
                jam = max(jam, f.stat().st_mtime)
            except OSError:                                    # sedang diganti
                pass
        return jam

    @staticmethod
    def gambar_sampul(akar):
        """Gambar detik pertama video sebuah project (disimpan di _preview_sampul.jpg, boleh dihapus); None kalau belum ada videonya."""
        d = akar / "postproduction"
        f = d / "_preview_sampul.jpg"
        try:
            v = d / "_preview.mp4"
            if not v.exists():
                v = akar / json.loads((d / "proyek.json").read_text(encoding="utf-8"))["masuk"]
            if not f.exists() or f.stat().st_mtime < v.stat().st_mtime:
                for t in ("1", "0"):                           # video lebih pendek dari 1 detik: gambar pertamanya
                    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", t, "-i", str(v), "-frames:v", "1", "-vf", "scale=270:480:force_original_aspect_ratio=decrease", "-c:v", "mjpeg", "-q:v", "4", "-f", "image2pipe", "-"], capture_output=True).stdout
                    if b:
                        break
                Image.open(io.BytesIO(b)).load()               # terputus: jangan disimpan setengah
                tulis_utuh(f, b)
            with Image.open(f) as im:
                return im.convert("RGB")
        except (OSError, ValueError, KeyError):
            return None

    def dialog_buka(s):
        """Project terakhir sebagai kartu bergambar; klik untuk membukanya."""
        if s.ekspor_proses or s.sibuk:
            return s.status.set("Tunggu proses yang sedang berjalan selesai dulu")
        s.segarkan_proyek()
        s.isi_proyek()
        L, W, H, K = sorted(s.proyek, key=s.terakhir_dipakai, reverse=True), 126, 224, 6
        j = s.kotak_dialog("Buka project")
        a = tk.Frame(j.badan, bg=PANEL)
        a.pack(fill="x", padx=16, pady=(12, 8))
        s.label(a, "Terakhir dipakai" if L else "Belum ada project", REDUP).pack(side="left")

        def buka(n):
            j.destroy()
            if n is None:
                s.proyek_baru()
            elif n != s.nama:
                s.buka(n)
        Tombol(a, lambda: buka(None), "impor", "Project baru", "isi", tinggi=26, px=14).pack(side="right")
        rak = Gulung(j.badan)
        rak.k.configure(width=K * (W + 16) - 4, height=min(560, max(300, s.winfo_height() - 220)))
        rak.pack(fill="both", expand=True, padx=(16, 8), pady=(0, 14))
        j.bind("<Destroy>", lambda e: e.widget is j and s.unbind_all("<MouseWheel>"))      # roda tidak menunjuk ke rak yang sudah hilang
        j.foto, j.kartu = {}, {}

        def pasang(n, im):
            """Gambar di tengah kartu; None = project tanpa video."""
            if not j.winfo_exists():
                return
            b = Image.new("RGB", (W, H), "#161616")
            if im:
                im = im.copy()
                im.thumbnail((W, H), Image.LANCZOS)
                b.paste(im, ((W - im.width) // 2, (H - im.height) // 2))
            else:
                ImageDraw.Draw(b).text((W // 2, H // 2), "Belum ada video", font=huruf(11), fill=REDUP, anchor="mm")
            if n == s.nama:
                g = ImageDraw.Draw(b)
                g.rectangle((0, 0, 58, 20), fill=AKSEN)
                g.text((29, 10), "Terbuka", font=huruf(11), fill="white", anchor="mm")
            j.foto[n] = ImageTk.PhotoImage(b)
            j.kartu[n].configure(image=j.foto[n])

        kosong = ImageTk.PhotoImage(Image.new("RGB", (W, H), "#161616"))
        j.foto[None] = kosong
        hari = time.strftime("%d/%m/%Y")
        for i, n in enumerate(L):
            k = tk.Frame(rak.isi, bg=PANEL, cursor="hand2")
            k.grid(row=i // K, column=i % K, padx=(0, 12), pady=(0, 14), sticky="n")
            q = j.kartu[n] = tk.Label(k, image=kosong, bd=0, bg=PANEL, highlightthickness=2, highlightbackground=AKSEN if n == s.nama else PANEL)
            q.pack()
            nama, jam = s.nama_tampil(n), time.localtime(s.terakhir_dipakai(n))
            b = [q, s.label(k, muat_teks(nama, W, 12)), s.label(k, time.strftime("Hari ini %H:%M" if time.strftime("%d/%m/%Y", jam) == hari else "%d/%m/%Y", jam), REDUP)]
            for w in b[1:]:
                w.pack(anchor="w", padx=2, pady=(3 if w is b[1] else 0, 0))
            for w in (k, *b):
                w.bind("<Button-1>", lambda e, n=n: buka(n))
            k.bind("<Enter>", lambda e, q=q: q.configure(highlightbackground="#ffffff"))
            k.bind("<Leave>", lambda e, q=q, n=n: q.configure(highlightbackground=AKSEN if n == s.nama else PANEL))
            if muat_teks(nama, W, 12) != nama:
                Tip(b[1], nama)
        akar = {n: s.proyek[n] for n in L}

        def satu(n):
            try:
                s.ui(pasang, n, s.gambar_sampul(akar[n]))
            except Exception:                                  # satu project bermasalah tidak menghalangi yang lain
                traceback.print_exc()
                s.ui(pasang, n, None)

        def muat():
            with ThreadPoolExecutor(PREVIEW) as ex:
                list(ex.map(satu, L))
        threading.Thread(target=muat, daemon=True).start()
        s.tampilkan(j)
        return j

    def minta_buka(s):
        """Project yang dimasukkan lewat tools/post/masuk_editor.py --buka (namanya di buka.txt)."""
        try:
            n = BUKA.read_text(encoding="utf-8").strip()
        except (OSError, ValueError):
            return False
        if s.ekspor_proses or s.sibuk or s.main or s.ed:       # jangan memotong pekerjaan; dicoba lagi detik berikutnya
            return False
        BUKA.unlink(missing_ok=True)
        s.segarkan_proyek()
        if n not in s.proyek:
            return False
        s.after(50, lambda: s.buka(n))
        return True

    def pantau(s):
        """Tiap detik: coba lagi yang gagal disimpan, ingat posisi, dan tampilkan jam simpan dari berkasnya sendiri."""
        try:
            s.ulang_simpan()
            s.simpan_posisi()
            s.minta_buka()
            p = s.proyek.get(s.nama)
            jam = 0
            for f in (*p.glob("postproduction/*.json"), *p.glob("postproduction/impor_*.ass"), *p.glob("postproduction/judul.txt")) if p else ():
                try:
                    jam = max(jam, f.stat().st_mtime)
                except OSError:                                # sedang diganti
                    pass
            hari = time.strftime("%d/%m ", time.localtime(jam)) if time.strftime("%x") != time.strftime("%x", time.localtime(jam)) else ""
            s.l_simpan.configure(text="Belum tersimpan, mencoba lagi…" if s.tunda else f"Tersimpan otomatis {hari}{time.strftime('%H:%M:%S', time.localtime(jam))}" if jam else "", fg="#e5484d" if s.tunda else MATI)
        except Exception:
            traceback.print_exc()
        if s.main:
            gc.collect(0)                                      # sebentar saja, supaya gambarnya tidak tersendat
        elif time.monotonic() - s.jam_bersih > 10:
            s.jam_bersih = time.monotonic()
            gc.collect()
        s.after(1000, s.pantau)

    def buka(s, nama):
        if s.ekspor_proses or s.sibuk:
            return s.status.set("Tunggu proses yang sedang berjalan selesai dulu")
        s.stop()
        s.tutup_penuh()
        if s.j_ekspor.winfo_viewable():
            s.tutup_ekspor()
        s.simpan_posisi()
        if Proyek.kosong(s.proyek[nama]):
            return s.buka_kosong(nama)
        P = Proyek.buka(s.proyek[nama])
        if nama != s.nama:
            Proyek.simpanan.clear()                            # suara project sebelumnya tidak ikut menumpuk di memori
        P.tulis = s.simpan_berkas
        if P.akar.parent == IMPOR and s.nama_tampil(nama) != nama:
            P.keluar = P.akar / f"{s.nama_folder(s.nama_tampil(nama)) or nama}_FINAL.mp4"
        if not P.masuk.exists():
            return s.gagal(FileNotFoundError(f"Video belum ada: {P.masuk}"))
        for q in P.tambahan:
            if not Path(q["file"]).exists():
                return s.gagal(FileNotFoundError(f"Video klip tambahan tidak ditemukan: {q['file']}\n\nKembalikan filenya ke tempat semula, lalu buka project ini lagi."))
        s.P, s.nama, s.memuat, s.no_proyek = P, nama, True, s.no_proyek + 1
        s.klip_pilih, s.frasa_pilih, s.pilihan, s.riwayat, s.depan, s.suara_siap, s.pk, s.pegang = None, None, None, [], [], None, None, None
        s.banyak, s.kotak, s.gosok = set(), None, False
        s.teks_awal, s.A = dict(P.t), P.atur_audio()
        berkas = [f for f in (P.akar / "postproduction/pengaturan_audio.json", P.f_potong) if f.exists()]      # diubah tapi belum sempat dicampur
        s.kotor = not P.mix.exists() or any(f.stat().st_mtime > P.mix.stat().st_mtime for f in berkas)
        s.raw, s.film, s.gel, s.z, s.gx, s.gy, s.ujung = None, {}, {}, None, 0, 0, 0.
        s.kanvas.itemconfigure(s.gbr, image="")
        t = s.pilihan_app.get("posisi", {}).get(nama)
        s.t = max(0., min(P.total - .05, t)) if isinstance(t, (int, float)) else min(1.0, P.total)
        s.kosong = None
        s.petunjuk()
        s.simpan_pilihan(terakhir=nama, dibuka={**s.pilihan_app.get("dibuka", {}), nama: round(time.time())})
        s.judul.set(s.nama_tampil(nama))
        s.pasang_panjang()
        s.tujuan.set(str(P.keluar))
        s.skala_ke(0)
        s.pasang_volume()
        s.memuat = False
        P.subtitle(**P.teks, tulis=False)
        s.isi_proyek()
        s.isi_tabel()
        s.lapis_lama()
        s.gaya_berubah()
        s.isi_media(True)
        s.kanan("detail")
        s.status.set("Menyiapkan preview (sekali saja, sekitar 1 menit)…")
        s.pekerja.kerja(lambda: s.siapkan(P), lambda h, no=s.no_proyek: s.siap(no))

    @staticmethod
    def proksi(P):
        return [P.akar / "postproduction" / (f"_preview_klip{i}.mp4" if i else "_preview.mp4") for i in range(len(P.tambahan) + 1)]

    def siapkan(s, P):
        L = [(px, masuk) for px, (masuk, _, _) in zip(s.proksi(P), P.sumber()) if not px.exists() or px.stat().st_mtime < masuk.stat().st_mtime]
        sudah = []

        def buat(q):
            px, masuk = q
            tmp = px.with_name(f"_tmp{px.stem}.mp4")
            try:
                subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(masuk), "-an", "-vf", f"fps={FPS},scale=540:960:force_original_aspect_ratio=decrease:flags=bilinear,pad=540:960:-1:-1,setsar=1", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "20", "-g", "12", "-bf", "0", "-pix_fmt", "yuv420p", str(tmp)], check=True)
                tmp.replace(px)
            finally:
                buang(tmp)
            sudah.append(px)
            if len(L) > 1:
                s.ui(s.status.set, f"Menyiapkan preview {len(sudah)} dari {len(L)} (sekali saja)…")
        with ThreadPoolExecutor(PREVIEW) as ex:                # beberapa video sekaligus
            list(ex.map(buat, L))
        P.subtitle(**P.teks)

    def siap(s, no):
        if no == s.no_proyek:
            s.status.set("Siap")
            s.kumpulkan()
            s.minta_gambar()

    def kumpulkan(s):
        """Siapkan cuplikan video dan bentuk gelombang yang belum ada, di belakang layar."""
        P, no = s.P, s.no_proyek
        film = [i for i in range(len(P.tambahan) + 1) if i not in s.film]
        m = s.A["musik_file"] or str(P.ho / f"bgm_{P.nama}.mp3")
        gel = [f for f in dict.fromkeys([m, *(str(q[1]) for q in s.baris.values())]) if f not in s.gel and Path(f).exists()]

        def ambil():
            F, G = {}, {}

            def cuplik(i):
                q = subprocess.run(["ffmpeg", "-v", "error", "-i", str(s.proksi(P)[i]), "-an", "-vf", "fps=1,scale=30:54", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
                return i, b"" if q.returncode else q.stdout       # terputus: jangan disimpan setengah
            # hasilnya disimpan (_preview_film.npz, boleh dihapus): membuka project berikutnya tidak perlu puluhan proses ffmpeg lagi
            f, px = P.akar / "postproduction/_preview_film.npz", s.proksi(P)
            kunci = {i: f"{px[i].stem}-{px[i].stat().st_mtime_ns}" for i in range(len(px)) if px[i].exists()}
            try:
                with np.load(f) as z:
                    lama = {k: z[k] for k in z.files if k in kunci.values()}
            except (OSError, ValueError, zipfile.BadZipFile, EOFError, KeyError):
                lama = {}
            F.update({i: lama[kunci[i]] for i in film if kunci.get(i) in lama})
            with ThreadPoolExecutor(PREVIEW) as ex:
                cuplikan = list(ex.map(cuplik, [i for i in film if i not in F]))
            for i, raw in cuplikan:
                if len(raw) >= 4860:
                    F[i] = np.frombuffer(raw[:len(raw) // 4860 * 4860], np.uint8).reshape(-1, 54, 30, 3)
                    lama[kunci[i]] = F[i]
            if cuplikan:
                b = io.BytesIO()
                np.savez_compressed(b, **lama)
                try:
                    tulis_utuh(f, b.getvalue())
                except OSError:                                # hanya simpanan; lain kali dibuat lagi
                    pass
            G["vo"] = np.concatenate([puncak(x) for x in P.suara_sumber()])
            Proyek.isi_banyak(gel)
            for f in gel:
                try:
                    G[f] = puncak(Proyek.isi(f))
                except ValueError:                             # satu berkas rusak tidak menghentikan yang lain
                    G[f] = np.zeros(1)
            return F, G

        def jadi(h):
            if no == s.no_proyek:
                s.film.update(h[0])
                s.gel.update(h[1])
                if not (s.trim or s.pegang):                   # panjang asli tiap bunyi baru diketahui sekarang
                    s.ujung = max([a + d for _, a, d, _ in s.blok_audio()], default=0.)
                s.gambar_garis()
                s.isi_media(True)
        s.latar.kerja(ambil, jadi)

    # ------------------------------------------------------------ gambar & putar
    def minta_gambar(s, v=None, gosok=False):
        """Gambar di garis putih; v = intip detik tertentu di waktu sumber (saat tepi klip diseret)."""
        s.ukur_no = None
        if s.main and not gosok:                               # sedang diputar: perubahannya masuk ke putaran yang berjalan
            return s.segarkan() if v is None else None
        if not s.P or not all(q.exists() for q in s.proksi(s.P)):
            return
        P, t, teks, W, H = s.P, s.t, dict(s.P.t), s.W, s.H
        if v is None and t > P.total + .01:                    # lewat akhir video: layar hitam
            s.pekerja.kerja(lambda: bytes(W * H * 3), lambda b: s.P is P and (not s.main or s.main.loncat is not None) and s.tampil(b, W, H), gambar=True)
            return

        rupa = P.rupa_klip(*P.klip[s.pk[0]]) if v is not None and s.pk else {}

        def buat():
            P.t = teks if P.t == teks else P.t
            Q, t_ = copy.copy(P), t
            if v is None:
                P.subtitle(**P.teks)
                Q.ass, t_ = P.ass, min(t, P.total - .05)
            else:
                Q.klip, t_ = [[v, v + .5]], 0
                Q.rupa = [{**rupa, "a": v, "z": v + .5}]       # gambar klip yang sedang ditarik, bukan klip sebelahnya
            g = Q.bingkai(t_, FPS, W, H, proksi=s.proksi(P), t1=t_ + 1 / FPS, teks=v is None)
            try:
                return next(g, b"")
            finally:
                g.close()
        s.pekerja.kerja(buat, lambda b: s.P is P and (not s.main or s.main.loncat is not None) and s.tampil(b, W, H), gambar=True)

    def tampil(s, raw, w, h):
        if len(raw) == w * h * 3:
            s.raw = raw, w, h
            s.gambar_layar()

    def gambar_layar(s):
        if not s.raw:
            return
        raw, w, h = s.raw
        im = Image.frombytes("RGB", (w, h), raw)
        if (w, h) != (s.W, s.H):                               # panel baru diubah ukurannya
            im = im.resize((s.W, s.H))
        if s.overlay:
            if not s.ov or s.ov.size != im.size:
                s.ov = s.ov_asli.resize(im.size, Image.LANCZOS)
            im.paste(s.ov, (0, 0), s.ov)
        s.foto = ImageTk.PhotoImage(im)
        k, n = (s.penuh.kanvas, s.penuh.gbr) if s.penuh else (s.kanvas, s.gbr)
        k.itemconfigure(n, image=s.foto)

    def ke(s, t):
        """Pindahkan garis putih ke detik t. Sedang diputar: lanjut memutar dari sana."""
        if s.P:
            s.tutup_edit()
            t = max(0., min(max(s.P.total, s.ujung) + 10, t))      # boleh melewati akhir isi, seperti CapCut
            if s.main and t > s.P.total - .1:
                s.stop()
            s.t = t
            if s.main:
                p = s.main
                p.loncat, p.suara.baru, p.suara.diam = t, None, True
                p.no, p.jalan = p.no + 1, False                # yang sedang disiapkan untuk titik lama dibuang
                if p.nanti:
                    p.nanti[2].tutup()
                    p.nanti = None
                s.segarkan(ulang=True)
            s.kepala()
            s.gambar_garis()
            s.minta_gambar()
            if not s.semua and s.kn_kini == "teks" and not s.dipilih():
                s.isi_jenis()

    def langkah_bingkai(s, d):
        """Panah kiri / kanan: geser sedikit untuk melihat gambar diam, jadi pemutarannya dijeda."""
        s.stop()
        s.ke(s.t + d)

    def susunan(s):
        """Salinan project untuk diputar: editan berikutnya tidak mengubah yang sedang tampil. Berkas teksnya sendiri."""
        for n in ("_ingat", "_ukuran"):                        # simpanan hitungan suara dipakai bersama
            s.P.__dict__.setdefault(n, {})
        s.gen += 1
        Q = copy.copy(s.P)
        Q.nama_ass = Q.ho / f"_main{s.gen}.ass"
        return s.gen, Q, copy.deepcopy(s.A), s.suara_siap, s.versi

    def siapkan_susunan(s, P, Q, A, x, versi, kasar=False):
        """Di utas pekerja: berkas teks dan mix suara untuk Q. kasar: keras keseluruhannya memakai ukuran terakhir (mengukurnya sekitar 1 detik)."""
        if kasar:
            Q._keras = tanpa_ms(A), P._keras[1]
        y = Q.mix_cepat(A, s.dir / "ukur.wav") if x is None else x
        if hasattr(Q, "_keras") and not kasar:
            P._keras = Q._keras
        Q.subtitle(**Q.teks, tulis=False)
        Q.ass = Q.nama_ass
        Q.ass.write_text(Q.isi_ass[0] + "".join(q[3] for q in Q.isi_ass[1]), encoding="utf-8-sig")
        if not kasar:
            s.ui(s.mix_siap, P, y, versi)
        return y

    def mix_siap(s, P, y, versi):
        if P is s.P and versi == s.versi:
            s.suara_siap = y

    def putar(s):
        if s.main:
            s.stop()
            return s.minta_gambar()
        if not s.P or s.sibuk or not s.tutup_edit():
            return
        if s.ekspor_proses:
            return s.kotak_pesan(messagebox.showinfo, "Tunggu ekspor selesai dulu.")
        if s.t > s.P.total - .3:
            s.ke(0)
        s.sibuk = True
        s.atur_main(hidup=False)
        s.status.set("Menyiapkan suara…")
        P, (_, Q, A, x, versi) = s.P, s.susunan()

        def siapkan():
            try:
                return s.siapkan_susunan(P, Q, A, x, versi)
            except Exception:
                s.ui(s.putar_gagal)
                raise
        s.pekerja.kerja(siapkan, lambda y: s.mulai_main(P, Q, y, versi))

    def putar_gagal(s):
        s.sibuk = False
        s.atur_main(hidup=True, ikon="putar")

    def buat_gambar(s, p, Q, t):
        def gagal(e):
            s.ui(lambda: s.main is p and (s.stop(), s.gagal(e)))
        return pemutar.Gambar(Q, t, FPS, s.W, s.H, s.proksi(Q), gagal)

    def mulai_main(s, P, Q, y, versi):
        s.sibuk = False
        s.atur_main(hidup=True)
        if P is not s.P:
            return buang(Q.ass)
        winsound.PlaySound(None, 0)                            # contoh bunyi yang masih terdengar
        s.main = p = pemutar.Sesi(Q, versi)
        p.suara = pemutar.Suara(y, s.t)
        p.gambar = s.buat_gambar(p, Q, s.t)
        s.atur_main(ikon="jeda")
        s.status.set("Memutar")
        if versi != s.versi:                                   # sempat diedit selagi disiapkan
            s.segarkan()
        s.detak(p)

    def detak(s, p):
        """Satu detak pemutaran: tukar susunan kalau sudah siap, lalu tampilkan gambar sesuai suaranya."""
        if s.main is not p:
            return
        s.after(8, s.detak, p)
        if not p.suara.is_alive():
            if p.gambar.siap():
                p.suara.start()
            return
        q = p.nanti
        if q and (q[2] is p.gambar or q[2].siap()) and not p.suara.baru and q[0] != p.gen:
            _, _, _, y, t1, tukar = q
            if tukar is None:                                  # garis putih dipindah: langsung dari titik barunya
                p.suara.ganti(y, q[0], t=t1)
                p.nanti = (*q[:5], -1)
            elif tukar >= 0 and p.suara.tertulis() >= tukar:
                p.suara.ganti(y, q[0], geser=t1 - tukar)
                p.nanti = (*q[:5], -1)
        gen, t = p.suara.posisi()
        if q and gen == q[0]:                                  # susunan baru mulai terdengar
            if q[2] is not p.gambar:
                p.gambar.tutup()
                s.lama_siap = max(.25, .6 * s.lama_siap + .4 * q[2].lama_siap)
            p.gen, p.P, p.gambar, p.nanti, p.loncat, p.jalan = gen, q[1], q[2], None, None, False
            if p.kotor:
                s.segarkan()
            elif p.kasar:                                      # editannya sudah terdengar; ukur kerasnya dengan teliti setelah tangan berhenti
                s.after(700, s.ukur_keras, p)
        if p.loncat is not None:
            return
        b = p.gambar.ambil(t)
        if t >= p.P.total:
            if p.jalan or p.kotor:                             # editan terakhir belum masuk: videonya bisa jadi lebih panjang
                return
            s.t = s.P.total
            s.stop()
            return s.minta_gambar()
        if not (p.jalan or p.jam) and p.gambar.telat(t) and time.perf_counter() - p.susul > 5:       # komputer sedang penuh: loncat ke gambar yang sinkron lagi dengan suaranya
            p.susul = time.perf_counter()
            s.segarkan()
        if b:
            s.tampil(b, p.gambar.w, p.gambar.h)
            s.t = s.pindah_detik(p.P, t)
            s.kepala()

    def pindah_detik(s, lama, t, P=None):
        """Detik t di susunan `lama` -> detik gambar yang sama di susunan sekarang; kalau bagian itu dibuang, sambungan sesudahnya."""
        P = P or s.P
        if lama.klip is P.klip or lama.klip == P.klip:
            return t
        t = min(t, lama.total - 1 / 60)                        # sudah habis: lanjut ke klip yang baru ditambahkan di belakangnya
        v = P.ke_T(lama.ke_v(t))
        if v is not None:
            return v
        L = [(q, T) for q, T in ((lama.ke_T(a), T) for a, _, T in P.lari()) if q is not None and q >= t]
        return min(L)[1] if L else P.total

    def segarkan(s, ulang=False):
        """Masukkan editan ke pemutaran yang sedang jalan, tanpa berhenti. Rentetan editan digabung. ulang: tunda lagi dari awal."""
        p = s.main
        if not p:
            return
        p.kotor = True
        if p.jam and ulang:
            s.after_cancel(p.jam)
            p.jam = None
        if not p.jalan and not p.jam:
            p.jam = s.after(100, s.siapkan_ganti, p)

    def ukur_keras(s, p):
        """Ukur keras campuran di utas sendiri (bisa beberapa detik kalau komputer penuh), supaya editan berikutnya tidak menunggu."""
        if s.main is not p or not p.kasar or p.jalan or p.kotor or s.mengukur:
            return
        P, Q, A = s.P, copy.copy(s.P), copy.deepcopy(s.A)
        s.mengukur, kunci, f = True, tanpa_ms(A), s.dir / "ukur_keras.wav"

        def ukur(x):
            v = None
            try:
                Q.wav(x, f, .5)
                v = Q.lufs(f)
            except Exception:                                  # tetap memakai ukuran lama; diukur lagi saat diputar berikutnya
                traceback.print_exc()
            s.ui(jadi, v)

        def jadi(v):
            s.mengukur = False
            if s.P is P and tanpa_ms(s.A) == kunci:
                if v is not None:
                    P._keras = kunci, v
                    s.segarkan()
            elif s.main:                                       # sempat diedit lagi: ukur yang terbaru
                s.after(700, s.ukur_keras, s.main)

        def susun():
            try:
                return Q.susun(A)
            except Exception:
                s.mengukur = False
                raise
        s.pekerja.kerja(susun, lambda x: threading.Thread(target=ukur, args=(x,), daemon=True).start())

    def siapkan_ganti(s, p):
        p.jam = None
        if s.main is not p or p.jalan:
            return
        if s.gosok and p.loncat is not None:                   # garis putih masih digeser
            p.jam = s.after(60, s.siapkan_ganti, p)
            return
        p.jalan, p.kotor, p.no = True, False, p.no + 1
        P, no, (gen, Q, A, x, versi) = s.P, p.no, s.susunan()
        p.kasar = kasar = x is None and hasattr(P, "_keras") and P._keras[0] != tanpa_ms(A)

        def siapkan():
            if s.main is not p or p.no != no:
                return None
            try:
                return s.siapkan_susunan(P, Q, A, x, versi, kasar)
            except Exception:
                s.ui(lambda: s.main is p and s.stop())
                raise

        def jadi(y):
            if y is None or s.main is not p or p.no != no:
                return buang(Q.nama_ass)
            if p.loncat is not None:
                t1, tukar = p.loncat, None
            elif not p.gambar.telat(p.suara.posisi()[1]) and Q.klip == p.P.klip and Q.rupa == p.P.rupa and Q.isi_ass == p.P.isi_ass and (p.gambar.w, p.gambar.h) == (s.W, s.H):
                buang(Q.nama_ass)                              # hanya suaranya yang berubah: gambarnya terus
                p.nanti = gen, Q, p.gambar, y, 0., 0.
                return
            else:                                              # bertukar sedikit di depan, supaya gambarnya sempat disiapkan
                tukar = p.suara.tertulis() + min(3, 1.5 * s.lama_siap)
                t1 = s.pindah_detik(p.P, tukar, Q)             # ke susunan yang disiapkan ini, bukan editan sesudahnya
            p.nanti = gen, Q, s.buat_gambar(p, Q, t1), y, t1, tukar
        s.pekerja.kerja(siapkan, jadi)

    def stop(s):
        s.tutup_edit()
        p, s.main = s.main, None
        if p:
            if p.jam:
                s.after_cancel(p.jam)
            p.tutup()
            winsound.PlaySound(None, 0)
            s.atur_main(ikon="putar")
            s.status.set("Siap")
            for f in s.dir.glob("main*.wav"):
                try:
                    f.unlink()
                except OSError:
                    pass

    # ------------------------------------------------------------ teks
    def aturan(s):
        """(kunci ukuran, kunci x, kunci y, batas ukuran, batas x, batas y) untuk teks yang sedang diatur."""
        if s.P.G["ass"]:                                       # file .ass utuh: ukuran dalam persen, posisi = geseran
            return "ass_ukuran", "ass_geser_x", "ass_geser_y", (30, 300), (-540, 540), (-1500, 1500)
        u, x, y, by = JENIS[s.jenis.get()]
        return u, x, y, (30, 200), (0, 1080), by

    def isi_jenis(s):
        u, x, y, bu, bx, by = s.aturan()
        s.memuat = True
        for w, b in ((s.g_ukuran, bu), (s.geser_x, bx), (s.geser_y, by)):
            w.batas(*b)
        for w, v in zip((s.ukuran, s.px, s.py), s.nilai_teks()):
            w.set(v)
        s.memuat = False
        s.tb_semua.atur(ikon="cek" if s.semua else "cek_kosong", aktif=s.semua)
        n = len(s.sasaran())
        s.info_semua.configure(text=f"Berlaku untuk semua {s.jenis.get().lower()} di video ini." if s.semua else "Hanya untuk teks yang dipilih." if n == 1 else f"Hanya untuk {n} teks yang dipilih." if n
                               else "Klik satu teks di garis waktu, atau pilih beberapa, untuk mengaturnya sendiri.")

    KODE = {"Subtitle": "kata", "Teks Arab": "kartu", "Teks hook": "hook"}

    def sasaran(s):
        """Asal teks yang sedang diatur sendiri: yang dipilih, atau (kalau "Terapkan ke semua" mati) yang tampak di garis putih."""
        j = s.jenis.get()
        L = [s.P.frasa_asal[i] for i in sorted(i for n, i in s.dipilih() if n == "teks") if i < len(s.P.frasa_asal)] if j != "Teks hook" else [s.teks_asal[int(i)] for i in s.tabel_teks.selection()]
        L = [q for q in dict.fromkeys(L) if (q[0] == "kartu") == (j == "Teks Arab")]
        return L or ([] if s.semua else [q[3] for q in s.daftar_teks() if q[0] - .01 <= s.t < q[1]][:1])

    def nilai_teks(s, asal=None):
        """(ukuran, x, y) yang berlaku untuk satu teks, atau untuk teks yang sedang diatur."""
        L = [asal] if asal else s.sasaran()
        o = s.P.khusus(*s.P.rentang(L[0])) if L else {}
        return tuple(o.get(k, s.P.t[n]) for k, n in zip("uxy", s.aturan()))

    def pasang_nilai(s, ubah):
        """ubah: {asal: {"u"/"x"/"y": nilai}} untuk teks tertentu, atau {None: {...}} untuk semua teks sejenis."""
        kode_, t = "ass" if s.P.G["ass"] else s.KODE[s.jenis.get()], dict(s.P.t)
        K = [dict(q) for q in t.pop("khusus", ())]
        for asal, d in ubah.items():
            if asal is None:                                   # berlaku untuk semua: pengaturan sendiri untuk hal yang sama dilepas
                t.update({n: d[k] for k, n in zip("uxy", s.aturan()) if k in d})
                K = [{k: v for k, v in q.items() if q["jenis"] != kode_ or k not in d} for q in K]
            else:
                j, a, b, no = s.P.rentang(asal)
                q = next((q for q in K if q["jenis"] == j and (set(q["no"]) & set(no) if no else abs(q["a"] - a) < .002 and abs(q["b"] - b) < .002)), None)
                if q is None:
                    q = {"jenis": j, "a": round(a, 4), "b": round(b, 4), "no": list(no), **s.P.khusus(j, a, b, no)}
                    K.append(q)
                q.update(d)
        K = [q for q in K if set("uxy") & set(q)]
        s.catat("gaya teks", "t", gabung=True)
        s.P.t = {**t, "khusus": K} if K else t
        s.simpan_teks()
        s.minta_gambar()

    def saklar_semua(s):
        """Dinyalakan saat sebuah teks punya pengaturan sendiri: pengaturan itu langsung dipakai semua teks."""
        if not s.P:
            return
        L = s.sasaran()
        s.semua = not s.semua
        if s.semua and L and s.P.khusus(*s.P.rentang(L[0])) and not s.terkunci("teks"):
            s.gaya_jam = 0.
            s.pasang_nilai({None: dict(zip("uxy", s.nilai_teks(L[0])))})
            s.status.set("Diterapkan ke semua teks (Ctrl+Z untuk mengembalikan)")
        s.isi_jenis()

    def tengahkan(s, sumbu):
        """Taruh teks tepat di tengah layar pada satu sumbu saja."""
        if not s.P or s.terkunci("teks"):
            return
        s.tutup_edit()
        P, D = s.P, s.daftar_teks()
        L = s.sasaran() or ([min(D, key=lambda q: max(q[0] - s.t, s.t - q[1], 0))[3]] if s.semua and D else [])
        if not L:
            return s.status.set("Belum ada teks yang dipilih")
        i = "uxy".index(sumbu)
        rata = int(P.G["gaya"]["style"][18]) if P.G["gaya"] and not P.G["ass"] and L[0][0] == "kata" else 5
        pas = not P.G["ass"] and ((rata - 1) % 3 == 1 if sumbu == "x" else 4 <= rata <= 6 and L[0][0] != "kartu")  # teks Arab dua baris: diukur
        batas = s.aturan()[3 + i]

        def dasar(asal):                                       # posisi Y teks hook dan Arab dihitung dari letak asalnya
            if sumbu == "x" or asal[0] == "kata":
                return 0
            q = P.teks[asal[0]][asal[1]]
            return q[3] if asal[0] == "hook" else q[4] if len(q) > 4 else P.t["subtitle_y"] if P.teks["y"] is None else P.teks["y"]
        for _ in range(1 if pas else 3):                       # gaya yang tidak rata tengah diukur dari gambarnya, lalu diperiksa lagi
            ubah = {}
            for asal in L:
                if pas:
                    v = (540 if sumbu == "x" else 960) - dasar(asal)
                else:
                    a, b = next(q[:2] for q in D if q[3] == asal)
                    c = P.tengah_teks((a + b) / 2, asal)
                    if c is None:
                        return s.status.set("Teksnya sedang tidak tampak, jadi tidak bisa diukur")
                    v = s.nilai_teks(asal)[i] + (540 - c[0] if sumbu == "x" else 960 - c[1])
                ubah[asal] = {sumbu: round(max(batas[0], min(batas[1], v)))}
            if all(ubah[q][sumbu] == s.nilai_teks(q)[i] for q in L) and _:
                break
            s.pasang_nilai({None: ubah[L[0]]} if s.semua else ubah)
        s.isi_jenis()
        s.status.set(f"Posisi {sumbu.upper()} di tengah")

    def ganti_jenis(s):
        if not s.P:
            return
        s.isi_jenis()
        d = s.daftar_teks() if s.jenis.get() != "Subtitle" else []
        if d and not s.main:
            s.ke(d[0][0] + min(1.2, (d[0][1] - d[0][0]) / 2))

    def teks_berubah(s):
        if s.memuat or not s.P:
            return
        if s.terkunci("teks"):
            return s.isi_jenis()
        L, lama = s.sasaran(), s.nilai_teks()
        beda = {k: round(w.get()) for k, w, v in zip("uxy", (s.ukuran, s.px, s.py), lama) if round(w.get()) != round(v)}
        if not beda:
            return
        if not s.semua and not L:
            s.isi_jenis()
            return s.status.set("Klik dulu teks yang mau diatur, atau nyalakan Terapkan ke semua teks")
        if s.main and not s.semua and not s.dipilih():         # sambil diputar teks di garis putih berganti terus: yang diatur dipegang
            i = next((i for i, q in enumerate(s.P.frasa_asal) if q == L[0]), None)
            if i is not None:
                s.pilih_teks(i)
        s.pasang_nilai({None: beda} if s.semua else {q: beda for q in L})
        s.isi_jenis()

    def simpan_teks(s):
        if s.P:
            s.simpan_berkas(s.P.atur, json.dumps(s.P.t, indent=2) + "\n")

    def seret_mulai(s, e):
        if s.P:
            s.tutup_edit()
            i = next((i for i, (a, b, _) in enumerate(s.P.frasa) if a - .01 <= s.t < b), None)
            if not s.semua and s.jenis.get() != "Teks hook" and i is not None and ("teks", i) not in s.dipilih():
                s.pilih_teks(i)                                # yang diseret adalah teks yang tampak di gambar
            s.kanan("teks")
            s.asal = (e.x, e.y, s.px.get(), s.py.get())

    def seret(s, e):
        if s.P and not s.terkunci("teks"):
            k = 1080 / s.W
            x0, y0, px, py = s.asal
            _, _, _, _, bx, by = s.aturan()
            s.memuat = True
            s.px.set(max(bx[0], min(bx[1], px + (e.x - x0) * k)))
            s.py.set(max(by[0], min(by[1], py + (e.y - y0) * k)))
            s.memuat = False
            s.teks_berubah()

    def kembali_teks(s):
        if s.P and not s.terkunci("teks"):
            s.catat("gaya teks", "t")
            s.P.t = dict(s.teks_awal)
            s.simpan_teks()
            s.isi_jenis()
            s.minta_gambar()

    def salin_teks(s):
        lain = [n for n in s.proyek if not s.P or n != s.nama]
        if s.P and lain and s.tanya("Samakan ke video lain", "Template, ukuran, dan posisi teks video ini dipakai juga di:\n\n" + "\n".join(lain), "Samakan", "Batal") == 0:
            for n in lain:
                p = s.proyek[n] / "postproduction"
                f = p / "pengaturan_teks.json"                 # pengaturan per teks milik video masing-masing, tidak ikut disalin
                sendiri = json.loads(f.read_text(encoding="utf-8-sig")).get("khusus") if f.exists() else None
                f.write_text(json.dumps({**{k: v for k, v in s.P.t.items() if k != "khusus"}, **({"khusus": sendiri} if sendiri else {})}, indent=2) + "\n", encoding="utf-8")
                g = p / "gaya_subtitle.json"
                lama = json.loads(g.read_text(encoding="utf-8")) if g.exists() else {}
                g.write_text(json.dumps({**lama, "gaya": s.P.G["gaya"], "asal": s.P.G.get("asal")}, ensure_ascii=False, indent=1), encoding="utf-8")
            s.status.set(f"Disalin ke {len(lain)} video")

    def simpan_suara(s):
        s.versi += 1
        s.kotor, s.suara_siap = True, None
        s.tutup_edit()
        s.simpan_berkas(s.P.akar / "postproduction/pengaturan_audio.json", json.dumps(s.A, indent=2, ensure_ascii=False) + "\n")
        s.status.set("Suara diubah" if s.main else "Suara diubah, tekan Putar untuk mendengar")
        s.segarkan()

    def suara_berubah(s):
        if not s.memuat and s.P:
            jalur = {"vo": "vo", "musik": "musik"}.get(s.kn_kini)
            if jalur and s.suara_terkunci([jalur]):
                s.memuat = True
                s.pasang_volume()
                s.memuat = False
                return
            s.catat("volume", "S", gabung=True)
            for (j, i), v in s.v_pudar.items():
                if v.get() != s.A.get("pudar", {}).get(j, (0, 0))[i]:
                    s.pudarkan(j, i, v.get())
            s.A.update({k: round(v.get(), 3) for k, v in (("vo", s.v_vo), ("musik", s.v_musik), ("sfx", s.v_sfx))})
            s.simpan_suara()
            s.gambar_garis()

    def isi_tabel(s, pilih=None, pindah=()):
        s.memuat = True
        s.baris = {}
        s.tabel.delete(*s.tabel.get_children())
        L = []
        for r in s.P.daftar_sfx():
            u = s.A["ubah"].get(r["kunci"], {})
            L.append((r["t"] + u.get("geser", 0), r["kunci"], r["kata_vo"], r["nama"].replace("_", " "), u.get("db", 0), u.get("aktif", True), r, s.P.ho / "sfx" / r["file"]))
        for i, r in enumerate(s.A["tambah"]):
            L.append((r["t"], f"tambah{i}", Path(r["file"]).stem.replace("_", " "), "(tambahan)", r.get("db", 0), r.get("aktif", True), None, Path(r["file"])))
        hasil = []
        for q in L:                                            # waktu sumber -> detik di hasil; yang ikut terpotong tidak ditampilkan
            s.baris[q[1]] = q[6:]
            v = max(0., q[0])
            T = s.P.ke_T(v)
            if T is None:                                      # awalnya terpotong, ekornya masih terdengar
                T = next((T0 for a, z, T0 in s.P.lari() if v < a < v + s.panjang(q[1])), None)
            if T is not None:
                hasil.append((T, *q[1:]))
        L, s.baris = hasil, {}
        for t, k, kata, nama, db, on, r, f in sorted(L, key=lambda q: q[0]):
            s.baris[k] = (r, f)
            s.tabel.insert("", "end", iid=k, values=("ya" if on else "–", f"{t:.3f}", kata, nama, desimal(db, "+") + " dB"), tags=() if on else ("mati",))
        s.tabel.tag_configure("mati", foreground="#6b6f79")
        s.nama_musik.configure(text=s.teks_musik())
        s.atur_lapis(pindah)
        s.banyak = {q for q in s.banyak if q[0] != "sfx" or q[1] in s.baris}
        if s.banyak:
            s.tabel.selection_set([k for j, k in s.banyak if j == "sfx"])
        elif pilih in s.baris:
            s.tabel.selection_set(pilih)
            s.tabel.see(pilih)
        s.memuat = False
        s.gambar_garis()

    def terpilih(s):
        p = () if s.banyak else s.tabel.selection()
        return p[0] if len(p) == 1 and p[0] in s.baris else None

    def data(s, k):
        """Pengaturan satu SFX: (wadah yang bisa diubah, detik asli)."""
        r = s.baris[k][0]
        return (s.A["ubah"].setdefault(k, {}), r["t"]) if r else (s.A["tambah"][int(k[6:])], None)

    def pilih_sfx(s):
        k = s.terpilih()
        if not k or s.memuat:
            return
        r = s.baris[k][0]
        u = s.A["ubah"].get(k, {}) if r else s.A["tambah"][int(k[6:])]
        s.klip_pilih, s.frasa_pilih, s.pilihan, s.banyak = None, None, None, set()
        s.isian["sfx"].configure(text=s.tabel.set(k, "nama"))
        s.kanan("sfx")
        s.memuat = True
        s.s_db.set(u.get("db", 0))
        s.s_masuk.set(u.get("masuk", 0))
        s.s_keluar.set(u.get("keluar", 0))
        s.s_t.set(float(s.tabel.set(k, "t")))
        s.t_muat = s.s_t.get()
        s.memuat = False
        s.tb_hapus.atur(hidup=not r)
        s.gambar_garis()
        if not s.ekspor_proses and not s.main:
            s.ke(s.s_t.get())

    def sfx_berubah(s):
        k = None if s.memuat else s.terpilih()
        if not k or s.suara_terkunci([k]):
            return
        s.catat("SFX", "A", gabung=True)
        d, asli = s.data(k)
        d["db"] = round(s.s_db.get(), 3)
        for n, v in (("masuk", s.s_masuk), ("keluar", s.s_keluar)):
            if v.get() or n in d:
                d[n] = round(v.get(), 3)
        if s.s_t.get() != s.t_muat:                            # hanya kalau detiknya memang digeser
            v, s.t_muat = s.P.ke_v(s.s_t.get()), s.s_t.get()
            if asli is None:
                d["t"] = round(v, 3)
            else:
                d["geser"] = round(v - asli, 3)
        s.tabel.set(k, "db", desimal(d["db"], "+") + " dB")
        s.tabel.set(k, "t", f"{s.s_t.get():.3f}")
        s.simpan_suara()
        s.gambar_garis()

    def saklar_sfx(s):
        """Nyala / mati semua suara yang dipilih; audio lain di lapisan yang sama tidak ikut."""
        pilihan = s.dipilih()
        L, jalur = [k for j, k in pilihan if j == "sfx"], sorted({j for j, _ in pilihan if j in ("vo", "musik")})
        if not L and not jalur or s.suara_terkunci([*L, *jalur]):
            return
        mati = s.A.get("mati", [])
        nyala = any(s.tabel.set(k, "on") == "ya" for k in L) or any(j not in mati for j in jalur)
        s.catat("audio", "A", "M")
        for k in L:
            s.data(k)[0]["aktif"] = not nyala
        s.A["mati"] = [q for q in mati if q not in jalur] + (jalur if nyala else [])
        s.simpan_suara()
        s.isi_tabel(L[0] if len(pilihan) == 1 and L else None)

    def dengar(s):
        k = next(iter(s.tabel.selection()), None)
        if k not in s.baris:
            return s.status.set("Pilih dulu satu bunyi di daftar")
        s.tutup_edit()
        f = s.baris[k][1]
        w = s.dir / f"main_satu{time.time_ns()}.wav"

        def buat():
            x = Proyek.isi(f)[:, :20 * SR]
            Proyek.wav(x / max(1e-9, np.abs(x).max()) * .8, w)
        s.pekerja.kerja(buat, lambda _: winsound.PlaySound(str(w), winsound.SND_FILENAME | winsound.SND_ASYNC))

    def berkas(s, judul):
        return filedialog.askopenfilename(title=judul, filetypes=[("Audio", "*.mp3 *.wav *.m4a *.ogg *.flac *.aac"), ("Semua file", "*.*")])

    def ganti_musik(s, f=None):
        if not s.P or s.ada_musik() and s.suara_terkunci(["musik"]):
            return
        f = s.berkas("Pilih musik") if f is None else f
        if f or s.A["musik_file"]:
            if f:
                Proyek.isi(f)
            s.catat("musik", "S")
            if f:
                s.A["musik_file"] = s.salin(f)
            else:
                s.A["musik_file"] = ""
            s.simpan_suara()
            s.isi_tabel(s.terpilih())
            s.isi_kanan()
            s.kumpulkan()

    def tambah_sfx(s):
        f = s.P and s.berkas("Pilih SFX")
        if f:
            s.masuk_sfx(f, s.t)

    def hapus_sfx(s):
        k = s.terpilih()
        if k and s.suara_terkunci([k]):
            return
        if k and k.startswith("tambah"):
            s.catat("SFX", "A")
            s.A["tambah"].pop(int(k[6:]))
            s.simpan_suara()
            s.isi_tabel()
            s.kanan("detail")
        elif k:
            s.status.set("Bunyi bawaan tidak bisa dihapus, pakai Nyalakan / matikan")

    def pilih_tujuan(s):
        p = Path(s.tujuan.get() or AKAR)
        f = filedialog.asksaveasfilename(parent=s.j_ekspor, title="Simpan video", initialdir=p.parent, initialfile=p.name, defaultextension=".mp4", filetypes=[("Video MP4", "*.mp4")])
        if f:
            s.tujuan.set(f)

    def ekspor(s):
        if not s.P or s.ekspor_proses or s.sibuk:
            return
        f = Path(s.tujuan.get().strip())
        if f.suffix.lower() != ".mp4" or not f.parent.is_dir():
            return s.gagal(ValueError("Tujuan harus file .mp4 di folder yang ada."))
        if f.resolve() in [Path(q[0]).resolve() for q in s.P.sumber()]:
            return s.gagal(ValueError("Tujuan sama dengan video sumber. Pilih nama lain."))
        if f.exists() and f.resolve() != s.P.keluar.resolve() and not s.kotak_pesan(messagebox.askyesno, f"{f.name} sudah ada. Ganti?"):
            return
        s.stop()
        s.ekspor_proses = "siap"
        s.dibatalkan = False
        s.tb_ekspor.atur(hidup=False)
        s.tb_batal.atur(teks="Batal")
        s.kemajuan(0)
        s.l_ekspor.configure(fg=REDUP, text="Menyiapkan suara dan teks…")
        s.status.set("Mengekspor…")
        P, A, kotor, gpu, mulai = s.P, copy.deepcopy(s.A), s.kotor, s.cepat.get(), time.time()
        P2 = copy.copy(P)                                      # teks dikunci saat tombol ditekan
        P2.t = dict(P.t)
        s.kotor = False

        def proses(p):
            s.ekspor_proses = p
            if s.dibatalkan:
                p.kill()

        def jalan():
            try:
                P2.subtitle(**P2.teks)
                if kotor:
                    P2.campur(A)
                s.ui(s.ekspor_selesai, f, None, P2.video(P2.masuk, f, gpu=gpu, lapor=lambda v: s.ui(s.lapor, v, mulai), proses=proses))
            except Exception as e:
                traceback.print_exc()
                s.ui(s.ekspor_selesai, f, e)
        s.utas_ekspor = threading.Thread(target=jalan, daemon=True)
        s.utas_ekspor.start()

    def lapor(s, v, mulai):
        if s.dibatalkan:
            return
        s.kemajuan(v)
        sisa = (time.time() - mulai) * (1 - v) / max(v, .01)
        t = f"{v * 100:.0f}%" + (f", sisa sekitar {menit(sisa)[:-2]}" if v > .05 else "")
        s.l_ekspor.configure(text=t)
        s.status.set(f"Mengekspor… {t}")

    def ekspor_selesai(s, f, e, jadi=None):
        s.ekspor_proses = None
        s.j_ekspor.grab_release()                              # aplikasi langsung bisa dipakai lagi walau jendela Ekspor belum ditutup
        s.tb_ekspor.atur(hidup=True)
        s.tb_batal.atur(teks="Tutup")
        if e is None:
            s.kemajuan(1)
            s.l_ekspor.configure(text=f"Selesai: {jadi or f}" + ("" if jadi in (None, f.resolve()) else f"\n{f.name} sedang dibuka program lain, jadi hasilnya disimpan dengan nama baru."))
            s.status.set("Ekspor selesai")
            a = s.P.akar / "postproduction/pengaturan_audio.json"
            if s.kotor and a.exists():                         # suara diubah selagi ekspor: tandai belum dicampur
                os.utime(a)
        else:
            s.kotor = True
            s.kemajuan(0)
            s.l_ekspor.configure(text="Ekspor dibatalkan. File lama tidak berubah." if s.dibatalkan else f"Gagal: {e}")
            s.status.set("Siap")

    def batal(s):
        s.dibatalkan = True
        if s.ekspor_proses:
            s.l_ekspor.configure(text="Membatalkan…")
            if s.ekspor_proses != "siap":
                s.ekspor_proses.kill()


if __name__ == "__main__":
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except OSError:
        pass
    hasil = SATU.mulai()
    if hasil != "baru":
        if hasil == "macet":
            ctypes.windll.user32.MessageBoxW(None, "Editor Video sudah terbuka, tetapi tidak menanggapi.\n\nTunggu sebentar. Kalau tetap macet, akhiri pythonw.exe lewat Task Manager, lalu buka lagi.", "Editor Video", 0x30 | 0x10000)
        os._exit(0)
    if sys.stderr is None:                                     # dibuka lewat .exe: kesalahan dicatat ke file; catatan sebelumnya disimpan satu
        catatan = Path(tempfile.gettempdir()) / "editor_video_log.txt"
        try:
            if catatan.exists() and catatan.stat().st_size:
                catatan.replace(catatan.with_name("editor_video_log_sebelumnya.txt"))
        except OSError:                                        # masih dipakai jendela lain
            pass
        sys.stderr = open(catatan, "w", encoding="utf-8", buffering=1)
    k = ctypes.WinDLL("kernel32")
    k.GetCurrentProcess.restype, k.SetPriorityClass.argtypes = ctypes.c_void_p, (ctypes.c_void_p, wintypes.DWORD)
    k.SetPriorityClass(k.GetCurrentProcess(), 0x8000)           # sedikit di atas biasa: tetap lancar walau Blender sedang merender
    a = App()
    a.mainloop()
    sys.stderr.flush()
    os._exit(0)                                                # jangan menunggu utas yang tersisa: prosesnya bisa tertahan lama
