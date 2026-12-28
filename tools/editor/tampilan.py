"""Komponen tampilan Editor Video bergaya CapCut (tkinter + Pillow, tanpa pustaka tambahan).

Warna diambil dari screenshot CapCut desktop. Ikon digambar sendiri di kisi 24x24.
"""
import ctypes
import time
import uuid
import tkinter as tk
from ctypes import wintypes

from PIL import Image, ImageDraw, ImageFont, ImageTk

DASAR, PANEL, KEPALA, TOMBOL, SOROT, GARIS = "#1c1c1c", "#262626", "#303030", "#3b3b3b", "#4f4f4f", "#373737"
TERANG, REDUP, MATI, AKSEN, LAJUR = "#e6e6e6", "#8c8c8c", "#5c5c5c", "#00c1cd", "#292929"
F_TEKS, F_VIDEO, F_VIDEO2, F_AUDIO, F_AUDIO2, F_GEL = "#9c4937", "#004d52", "#08464a", "#0e3058", "#274569", "#0e81b3"
HURUF = ("Segoe UI", 9)

# L garis, P bidang, K kotak bulat, O lingkaran, o lingkaran isi, k kotak isi, T huruf
IKON = {
    "media": [("k", 3, 5, 21, 19, 2.5), ("!P", 10, 9, 10, 15, 15, 12)],
    "audio": [("O", 3, 3, 21, 21), ("o", 8, 13, 12, 17), ("L", 12, 15, 12, 7, 15.5, 8.5)],
    "teks": [("L", 3, 5, 15, 5), ("L", 9, 5, 9, 19), ("L", 19, 5, 19, 19), ("L", 17, 5, 21, 5), ("L", 17, 19, 21, 19)],
    "keterangan": [("K", 3, 4, 21, 20, 2), ("L", 6, 13, 13, 13), ("L", 15, 13, 18, 13), ("L", 6, 16.5, 9, 16.5), ("L", 11, 16.5, 18, 16.5)],
    "film": [("K", 3, 5, 21, 19, 2), ("P", 10, 9, 10, 15, 15, 12)],
    "mik": [("K", 9, 3, 15, 14, 3), ("L", 5.5, 11, 6.5, 15, 12, 17.5, 17.5, 15, 18.5, 11), ("L", 12, 17.5, 12, 21)],
    "nada": [("o", 5, 15, 10, 20), ("L", 9.6, 17, 9.6, 5, 18, 3.5, 18, 15), ("o", 13.4, 13, 18.4, 18)],
    "kilat": [("L", 4, 12, 7, 12), ("L", 7.5, 7, 7.5, 17), ("L", 11, 4, 11, 20), ("L", 14.5, 8, 14.5, 16), ("L", 18, 10.5, 18, 13.5), ("L", 21, 12, 21.5, 12)],
    "kunci": [("K", 5, 11, 19, 20, 1.5), ("L", 8, 11, 8, 7, 10, 4.5, 14, 4.5, 16, 7, 16, 11)],
    "kunci_buka": [("K", 5, 11, 19, 20, 1.5), ("L", 8, 11, 8, 7, 10, 4.5, 14, 4.5, 15.6, 6.5)],
    "mata": [("L", 2, 12, 6, 7.5, 12, 5.5, 18, 7.5, 22, 12, 18, 16.5, 12, 18.5, 6, 16.5, 2, 12), ("O", 9, 9, 15, 15)],
    "mata_tutup": [("L", 2, 10, 6, 14, 12, 16, 18, 14, 22, 10), ("L", 6, 14, 4.5, 17), ("L", 12, 16, 12, 19), ("L", 18, 14, 19.5, 17)],
    "urung": [("L", 8, 4, 4, 8, 8, 12), ("L", 4, 8, 15, 8, 19, 10.5, 20, 14, 18.5, 17.5, 15, 19, 7, 19)],
    "ulang": [("L", 16, 4, 20, 8, 16, 12), ("L", 20, 8, 9, 8, 5, 10.5, 4, 14, 5.5, 17.5, 9, 19, 17, 19)],
    "reset": [("L", 7.18, 6.75, 5.629999999999999, 8.54, 4.710000000000001, 10.72, 4.52, 13.07, 5.07, 15.37, 6.309999999999999, 17.38, 8.11, 18.91, 10.3, 19.8, 12.65, 19.97, 14.95, 19.4, 16.95, 18.14, 18.45, 16.32, 19.32, 14.12, 19.46, 11.76, 18.86, 9.48, 17.58, 7.49, 15.75, 6.0), ("L", 6.6, 2.2, 7.0, 6.8, 11.8, 7.0)],
    "potong": [("L", 5, 4, 9, 4, 9, 20, 5, 20), ("L", 19, 4, 15, 4, 15, 20, 19, 20)],
    "buang_kiri": [("D", 5, 4, 9, 4), ("D", 9, 4, 9, 20), ("D", 9, 20, 5, 20), ("L", 19, 4, 15, 4, 15, 20, 19, 20)],
    "buang_kanan": [("L", 5, 4, 9, 4, 9, 20, 5, 20), ("D", 19, 4, 15, 4), ("D", 15, 4, 15, 20), ("D", 15, 20, 19, 20)],
    "hapus": [("L", 3.5, 6, 20.5, 6), ("L", 9, 6, 9, 3.5, 15, 3.5, 15, 6), ("L", 5.5, 6, 6.5, 20.5, 17.5, 20.5, 18.5, 6), ("L", 10, 10, 10, 16.5), ("L", 14, 10, 14, 16.5)],
    "magnet": [("L", 5, 5, 5, 13, 7, 17.5, 12, 19.5, 17, 17.5, 19, 13, 19, 5, 15, 5, 15, 13, 12, 15.5, 9, 13, 9, 5, 5, 5), ("L", 5, 9, 9, 9), ("L", 15, 9, 19, 9)],
    "kecil": [("O", 3, 3, 21, 21), ("L", 8, 12, 16, 12)],
    "besar": [("O", 3, 3, 21, 21), ("L", 8, 12, 16, 12), ("L", 12, 8, 12, 16)],
    "pas": [("L", 3, 5, 3, 19), ("L", 21, 5, 21, 19), ("L", 6, 12, 18, 12), ("L", 9, 9, 6, 12, 9, 15), ("L", 15, 9, 18, 12, 15, 15)],
    "putar": [("P", 6, 3.5, 6, 20.5, 20, 12)],
    "jeda": [("k", 6, 4, 10, 20, 1), ("k", 14, 4, 18, 20, 1)],
    "cek": [("k", 3, 3, 21, 21, 3), ("!L", 7, 12.5, 10.5, 16, 17, 8.5)],
    "cek_kosong": [("K", 3.5, 3.5, 20.5, 20.5, 3)],
    "penuh": [("L", 4, 9, 4, 4, 9, 4), ("L", 15, 4, 20, 4, 20, 9), ("L", 20, 15, 20, 20, 15, 20), ("L", 9, 20, 4, 20, 4, 15)],
    "penuh_tutup": [("L", 9, 4, 9, 9, 4, 9), ("L", 15, 4, 15, 9, 20, 9), ("L", 20, 15, 15, 15, 15, 20), ("L", 9, 20, 9, 15, 4, 15)],
    "plus": [("L", 12, 5, 12, 19), ("L", 5, 12, 19, 12)],
    "impor": [("o", 2, 2, 22, 22), ("!L", 12, 7, 12, 17), ("!L", 7, 12, 17, 12)],
    "ekspor": [("L", 8, 9, 5, 9, 5, 20, 19, 20, 19, 9, 16, 9), ("L", 12, 15, 12, 3.5), ("L", 8.5, 7, 12, 3.5, 15.5, 7)],
    "bawah": [("L", 7, 10, 12, 15, 17, 10)],
    "area": [("K", 6, 3, 18, 21, 2), ("L", 6, 16, 18, 16), ("L", 14.5, 8, 14.5, 16)],
    "mini": [("L", 5, 12, 19, 12)],
    "maks": [("K", 6, 6, 18, 18, 0)],
    "pulih": [("K", 5, 8, 16, 19, 0), ("L", 8, 8, 8, 5, 19, 5, 19, 16, 16, 16)],
    "tutup": [("L", 6, 6, 18, 18), ("L", 18, 6, 6, 18)],
}
_ikon, _huruf = {}, {}


def huruf(px, tebal=False):
    k = (px, tebal)
    if k not in _huruf:
        _huruf[k] = ImageFont.truetype("seguisb.ttf" if tebal else "segoeui.ttf", px)
    return _huruf[k]


try:
    ImageFont.truetype("seguisb.ttf", 10)
except OSError:                                                # Semibold tidak selalu terpasang
    def huruf(px, tebal=False, _asli=ImageFont.truetype):      # noqa: F811
        k = (px, tebal)
        if k not in _huruf:
            _huruf[k] = _asli("segoeuib.ttf" if tebal else "segoeui.ttf", px)
        return _huruf[k]


def gambar_ikon(nama, warna, px=18, balik=PANEL, tebal=1.7):
    k = (nama, warna, px, balik)
    if k in _ikon:
        return _ikon[k]
    S = 4
    m = px * S / 24
    im = Image.new("RGBA", (px * S, px * S))
    d = ImageDraw.Draw(im)
    t = max(S, round(tebal * m * (18 / px) ** .5))

    def garis(p, c):
        p = [(p[i] * m, p[i + 1] * m) for i in range(0, len(p), 2)]
        d.line(p, fill=c, width=t, joint="curve")
        for x, y in (p[0], p[-1]):
            d.ellipse((x - t / 2, y - t / 2, x + t / 2, y + t / 2), fill=c)
    for j, *a in IKON[nama]:
        c = balik if j[0] == "!" else warna
        j, b = j[-1], [q * m for q in a[:4]]
        if j == "L":
            garis(a, c)
        elif j == "D":                                         # garis putus
            for q in (0, .55):
                x0, y0, x1, y1 = a
                garis((x0 + (x1 - x0) * q, y0 + (y1 - y0) * q, x0 + (x1 - x0) * (q + .3), y0 + (y1 - y0) * (q + .3)), MATI if warna == TERANG else c)
        elif j == "P":
            d.polygon([(a[i] * m, a[i + 1] * m) for i in range(0, len(a), 2)], fill=c)
        elif j == "K":
            d.rounded_rectangle(b, a[4] * m, outline=c, width=t)
        elif j == "k":
            d.rounded_rectangle(b, a[4] * m, fill=c)
        elif j == "O":
            d.ellipse(b, outline=c, width=t)
        elif j == "o":
            d.ellipse(b, fill=c)
    _ikon[k] = im.resize((px, px), Image.LANCZOS)
    return _ikon[k]


def kotak_bulat(w, h, r, warna, latar):
    im = Image.new("RGB", (w * 4, h * 4), latar)
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w * 4 - 1, h * 4 - 1), r * 4, fill=warna)
    return im.resize((w, h), Image.LANCZOS)


class Tip:
    def __init__(s, w, teks):
        s.w, s.teks, s.j, s.no = w, teks, None, None
        w.bind("<Enter>", s.masuk, add="+")
        for e in ("<Leave>", "<Button-1>", "<Destroy>"):
            w.bind(e, s.keluar, add="+")

    def masuk(s, e):
        if s.no is None and s.teks:
            s.no = s.w.after(500, s.muncul)

    def muncul(s):
        s.no = None
        s.j = tk.Toplevel(s.w, bg=SOROT)
        s.j.overrideredirect(True)
        s.j.attributes("-topmost", True)
        tk.Label(s.j, text=s.teks, bg="#111111", fg=TERANG, font=HURUF, padx=8, pady=4).pack(padx=1, pady=1)
        s.j.update_idletasks()
        x = min(s.w.winfo_rootx(), s.w.winfo_screenwidth() - s.j.winfo_reqwidth() - 6)
        s.j.geometry(f"+{x}+{s.w.winfo_rooty() + s.w.winfo_height() + 6}")

    def keluar(s, e=None):
        if s.no:
            s.w.after_cancel(s.no)
        if s.j:
            s.j.destroy()
        s.j = s.no = None


class Tombol(tk.Label):
    """Tombol gambar: ikon dan/atau teks. gaya: polos (tanpa latar), isi (abu-abu), utama (toska), tab (ikon di atas teks)."""

    def __init__(s, induk, perintah=None, ikon=None, teks="", gaya="polos", tip="", lebar=0, tinggi=28, px=18, aktif=False, hidup=True, rata="tengah"):
        s.latar = induk.cget("bg")
        super().__init__(induk, bg=s.latar, bd=0, padx=0, pady=0, highlightthickness=0)
        s.o = dict(ikon=ikon, teks=teks, gaya=gaya, lebar=lebar, tinggi=tinggi, px=px, aktif=aktif, hidup=hidup, rata=rata)
        s.perintah, s.di = perintah, False
        s.tip = Tip(s, tip)
        s.bind("<Enter>", lambda e: s._masuk(True), add="+")
        s.bind("<Leave>", lambda e: s._masuk(False), add="+")
        s.bind("<ButtonRelease-1>", s._klik)
        s.lukis()

    def _masuk(s, ya):
        s.di = ya
        s.lukis()

    def _klik(s, e):
        if s.o["hidup"] and s.perintah and 0 <= e.x < s.winfo_width() and 0 <= e.y < s.winfo_height():
            s.perintah()

    def atur(s, **o):
        if any(s.o.get(k) != v for k, v in o.items()):
            s.o.update(o)
            s.lukis()

    def lukis(s):
        o, g = s.o, s.o["gaya"]
        f = huruf(12, g == "utama")
        lt = round(f.getlength(o["teks"])) if o["teks"] else 0
        li = o["px"] if o["ikon"] else 0
        h = o["tinggi"]
        warna = MATI if not o["hidup"] else AKSEN if o["aktif"] and g != "nav" else TERANG
        if g == "tab":
            w = max(o["lebar"], lt + 14)
        else:
            w = max(o["lebar"], lt + li + (6 if lt and li else 0) + (24 if lt else 10))
        isi = {"isi": TOMBOL, "utama": AKSEN}.get(g)
        if s.di and o["hidup"]:
            isi = {"isi": SOROT, "utama": "#33d3dd", "tab": None}.get(g, TOMBOL)
        elif g == "nav" and o["aktif"]:
            isi = TOMBOL
        if g == "utama":
            warna = "#ffffff" if o["hidup"] else "#9fd9dd"
            isi = isi if o["hidup"] else "#1f6a70"
        if g == "nav" and o["aktif"]:
            warna = AKSEN
        im = kotak_bulat(w, h, 4, isi, s.latar) if isi else Image.new("RGB", (w, h), s.latar)
        d = ImageDraw.Draw(im)
        if g == "tab":
            q = gambar_ikon(o["ikon"], warna, o["px"], s.latar)
            im.paste(q, ((w - o["px"]) // 2, 5), q)
            d.text((w / 2, h - 9), o["teks"], font=huruf(11), fill=warna, anchor="mm")
        else:
            x = 10 if o["rata"] == "kiri" else (w - lt - li - (6 if lt and li else 0)) // 2
            if li:
                q = gambar_ikon(o["ikon"], warna if g != "isi" or o["ikon"] != "impor" else AKSEN, li, isi or s.latar)
                im.paste(q, (x, (h - li) // 2), q)
                x += li + 6
            if lt:
                d.text((x, h / 2), o["teks"], font=f, fill=warna, anchor="lm")
        s.foto = ImageTk.PhotoImage(im)
        s.configure(image=s.foto, cursor="hand2" if o["hidup"] and g != "polos" else "")


class Geser(tk.Canvas):
    """Slider tipis dengan bulatan putih."""

    def __init__(s, induk, a, z, var, perintah, lebar=110, halus=None):
        super().__init__(induk, height=20, width=lebar, bg=induk.cget("bg"), highlightthickness=0, bd=0)
        s.a, s.z, s.var, s.perintah, s.halus = a, z, var, perintah, halus      # halus: angka hasil seretan dibulatkan ke kelipatan ini
        s.bulat = ImageTk.PhotoImage(gambar_titik(12, induk.cget("bg")))
        for e in ("<Button-1>", "<B1-Motion>"):
            s.bind(e, s.pilih)
        s.bind("<Configure>", lambda e: s.lukis())
        var.trace_add("write", lambda *_: s.lukis())

    def batas(s, a, z):
        s.a, s.z = a, z
        s.lukis()

    def pilih(s, e):
        w = max(1, s.winfo_width() - 14)
        v = s.a + (s.z - s.a) * max(0, min(1, (e.x - 7) / w))
        s.var.set(max(s.a, min(s.z, round(round(v / s.halus) * s.halus, 3))) if s.halus else v)
        s.perintah()

    def lukis(s):
        try:
            w = s.winfo_width()
        except tk.TclError:
            return
        x = 7 + (w - 14) * max(0, min(1, (s.var.get() - s.a) / ((s.z - s.a) or 1)))
        s.delete("all")
        s.create_line(7, 10, w - 7, 10, fill=SOROT, width=2)
        s.create_line(7, 10, x, 10, fill="#c8c8c8", width=2)
        s.create_image(x, 10, image=s.bulat)


def gambar_titik(px, latar):
    im = Image.new("RGB", (px * 4, px * 4), latar)
    ImageDraw.Draw(im).ellipse((2, 2, px * 4 - 3, px * 4 - 3), fill="#ffffff")
    return im.resize((px, px), Image.LANCZOS)


class Panel(tk.Frame):
    """Panel abu-abu bersudut bulat."""

    def __init__(s, induk, sudut=6, atas=PANEL, **k):
        super().__init__(induk, bg=PANEL, **k)
        s.foto = []
        for x, y, ax in ((0, 0, "nw"), (1, 0, "ne"), (0, 1, "sw"), (1, 1, "se")):
            im = kotak_bulat(sudut * 2, sudut * 2, sudut, PANEL if y else atas, DASAR).crop((x * sudut, y * sudut, (x + 1) * sudut, (y + 1) * sudut))
            s.foto.append(ImageTk.PhotoImage(im))
            q = tk.Label(s, image=s.foto[-1], bd=0, padx=0, pady=0)
            q.place(relx=x, rely=y, anchor=ax)
            s.after_idle(q.lift)


class Gulung(tk.Frame):
    """Isi yang bisa digulung; taruh widget di .isi"""

    def __init__(s, induk):
        super().__init__(induk, bg=PANEL)
        s.k = tk.Canvas(s, bg=PANEL, highlightthickness=0, bd=0, width=10, height=10)
        s.k.pack(fill="both", expand=True)
        s.isi = tk.Frame(s.k, bg=PANEL)
        q = s.k.create_window(0, 0, window=s.isi, anchor="nw")
        s.isi.bind("<Configure>", lambda e: s.k.configure(scrollregion=(0, 0, e.width, e.height)))
        s.k.bind("<Configure>", lambda e: s.k.itemconfigure(q, width=e.width))
        s.bind("<Enter>", lambda e: s.bind_all("<MouseWheel>", s.roda))
        s.bind("<Leave>", lambda e: s.unbind_all("<MouseWheel>"))

    def roda(s, e):
        if s.isi.winfo_height() > s.k.winfo_height():
            s.k.yview_scroll(-1 if e.delta > 0 else 1, "units")

    def kosongkan(s):
        for w in s.isi.winfo_children():
            w.destroy()
        s.k.yview_moveto(0)


class MINMAX(ctypes.Structure):
    _fields_ = [(n, wintypes.POINT) for n in ("cadangan", "ukuran", "posisi", "min", "maks")]


def identitas_taskbar(hwnd, id_, perintah, nama, ikon):
    """Beri tahu Windows cara membuka lagi jendela ini, supaya "Pin to taskbar" menyimpan aplikasinya, bukan Python yang menjalankannya."""
    class Kunci(ctypes.Structure):
        _fields_ = [("fmtid", ctypes.c_ubyte * 16), ("pid", ctypes.c_ulong)]

    class Nilai(ctypes.Structure):                             # PROPVARIANT berisi teks
        _fields_ = [("vt", ctypes.c_ushort), ("r", ctypes.c_ushort * 3), ("teks", ctypes.c_wchar_p), ("sisa", ctypes.c_void_p)]

    def panggil(p, n, *a):                                     # metode ke-n antarmuka COM
        tabel = ctypes.cast(p, ctypes.POINTER(ctypes.POINTER(ctypes.c_void_p)))[0]
        return ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, *(type(q) for q in a))(tabel[n])(p, *a)

    iid = (ctypes.c_ubyte * 16)(*uuid.UUID("886d8eeb-8cf2-4446-8d02-cdba1dbdcf99").bytes_le)      # IPropertyStore
    fmtid = (ctypes.c_ubyte * 16)(*uuid.UUID("9f4c2855-9f79-4b39-a8d0-e1d42de1d5f3").bytes_le)    # System.AppUserModel
    p = ctypes.c_void_p()
    if ctypes.windll.shell32.SHGetPropertyStoreForWindow(ctypes.c_void_p(hwnd), ctypes.byref(iid), ctypes.byref(p)):
        return False
    try:
        baik = True
        for pid, teks in ((5, id_), (2, perintah), (4, nama), (3, ikon)):
            k, v = Kunci(fmtid, pid), Nilai(31, teks=teks)
            baik &= panggil(p, 6, ctypes.pointer(k), ctypes.pointer(v)) >= 0
        return baik and panggil(p, 7) >= 0
    finally:
        panggil(p, 2)


def milik_jendela(anak, induk):
    """Jadikan jendela `anak` (tanpa bingkai) milik `induk`: Windows selalu menaruhnya di atas induknya dan ikut mengecilkan serta memunculkannya.
    Tk membuat jendela tanpa bingkai sebagai anak desktop, jadi transient() saja tidak cukup."""
    u, P = ctypes.WinDLL("user32"), ctypes.c_void_p
    u.GetWindowLongPtrW.restype, u.GetWindowLongPtrW.argtypes = ctypes.c_ssize_t, (P, ctypes.c_int)
    u.SetWindowLongPtrW.restype, u.SetWindowLongPtrW.argtypes = P, (P, ctypes.c_int, P)
    gaya = u.GetWindowLongPtrW(anak, -16) & 0xFFFFFFFF
    u.SetWindowLongPtrW(anak, -16, gaya & ~0x40000000 | 0x80000000)      # WS_CHILD -> WS_POPUP
    u.SetWindowLongPtrW(anak, -8, induk)                        # GWLP_HWNDPARENT = pemilik


class SatuSaja:
    """Hanya satu aplikasi per folder repo: yang kedua memunculkan jendela yang sudah ada."""

    def __init__(s, kunci):
        s.k = ctypes.WinDLL("kernel32", use_last_error=True)
        s.u, P = ctypes.WinDLL("user32"), ctypes.c_void_p
        s.k.CreateMutexW.restype, s.k.CreateMutexW.argtypes = P, (P, ctypes.c_int, ctypes.c_wchar_p)
        s.k.CloseHandle.argtypes = (P,)
        s.u.GetPropW.restype, s.u.GetPropW.argtypes = P, (P, ctypes.c_wchar_p)
        s.u.SetPropW.argtypes, s.u.ShowWindowAsync.argtypes = (P, ctypes.c_wchar_p, P), (P, ctypes.c_int)
        for n in ("IsWindowVisible", "IsIconic", "IsHungAppWindow", "SetForegroundWindow"):
            getattr(s.u, n).argtypes = (P,)
        s.nama = "AnimEditorVideo-" + uuid.uuid5(uuid.NAMESPACE_URL, str(kunci).lower()).hex
        s.h = None

    def ambil(s):
        """True kalau belum ada yang lain. Pegangannya lepas sendiri saat proses berakhir, juga kalau aplikasinya mati mendadak."""
        h = s.k.CreateMutexW(None, 0, s.nama)
        if ctypes.get_last_error() == 183:                     # ERROR_ALREADY_EXISTS
            s.k.CloseHandle(h)
            return False
        s.h = h
        return True

    def tandai(s, hwnd):
        s.u.SetPropW(hwnd, s.nama, 1)

    def cari(s):
        ada = []

        @ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
        def lihat(h, _):
            if s.u.GetPropW(h, s.nama) and s.u.IsWindowVisible(h):
                ada.append(h)
            return True
        s.u.EnumWindows(lihat, None)
        return ada[0] if ada else None

    def mulai(s, tunggu=12):
        """"baru" = boleh dibuka; "ada" = jendela lama dimunculkan; "macet" = yang lama tidak menanggapi."""
        batas = time.time() + tunggu
        while True:
            if s.ambil():                                      # juga saat yang lama baru selesai menutup
                return "baru"
            h = s.cari()
            if h and not s.u.IsHungAppWindow(h):
                if s.u.IsIconic(h):
                    s.u.ShowWindowAsync(h, 9)                  # SW_RESTORE
                s.u.SetForegroundWindow(h)
                return "ada"
            if time.time() > batas:                            # masih memuat, sedang menutup, atau macet: ditunggu sebentar
                return "macet"
            time.sleep(.1)


class Jendela:
    """Menangani pesan Windows: file yang dilepas dari Explorer dan bingkai tanpa bar judul bawaan."""

    def __init__(s, hwnd, terima):
        s.u, sh = ctypes.WinDLL("user32"), ctypes.WinDLL("shell32")
        LR, P, U = ctypes.c_ssize_t, ctypes.c_void_p, ctypes.c_uint
        PROC = ctypes.WINFUNCTYPE(LR, P, U, ctypes.c_size_t, LR)
        s.u.GetWindowLongPtrW.restype, s.u.GetWindowLongPtrW.argtypes = LR, (P, ctypes.c_int)
        s.u.SetWindowLongPtrW.restype, s.u.SetWindowLongPtrW.argtypes = P, (P, ctypes.c_int, P)
        s.u.CallWindowProcW.restype, s.u.CallWindowProcW.argtypes = LR, (P, P, U, ctypes.c_size_t, LR)
        s.u.IsZoomed.argtypes, s.u.PostMessageW.argtypes = (P,), (P, U, ctypes.c_size_t, LR)
        sh.DragQueryFileW.argtypes, sh.DragFinish.argtypes, sh.DragAcceptFiles.argtypes = (P, U, ctypes.c_wchar_p, U), (P,), (P, ctypes.c_int)
        tepi = s.u.GetSystemMetrics(32) + s.u.GetSystemMetrics(92)

        def proses(h, pesan, w, l):
            if pesan == 0x233:                                 # WM_DROPFILES; di sini hanya mencatat, Tk dipanggil belakangan
                titik, isi = wintypes.POINT(), []
                s.u.GetCursorPos(ctypes.byref(titik))
                for i in range(sh.DragQueryFileW(w, 0xFFFFFFFF, None, 0)):
                    n = sh.DragQueryFileW(w, i, None, 0) + 1
                    b = ctypes.create_unicode_buffer(n)
                    sh.DragQueryFileW(w, i, b, n)
                    isi.append(b.value)
                sh.DragFinish(w)
                terima(isi, titik.x, titik.y)
                return 0
            if pesan == 0x83 and w and not s.u.IsZoomed(h):    # WM_NCCALCSIZE: hilangkan garis putih di atas
                r = wintypes.RECT.from_address(l)
                atas = r.top
                q = s.u.CallWindowProcW(s.lama, h, pesan, w, l)
                r.top = atas
                return q
            q = s.u.CallWindowProcW(s.lama, h, pesan, w, l)
            if pesan == 0x24:                                  # WM_GETMINMAXINFO: maksimal tidak menutupi taskbar
                a, m = wintypes.RECT(), MINMAX.from_address(l)
                s.u.SystemParametersInfoW(0x30, 0, ctypes.byref(a), 0)
                m.posisi.x, m.posisi.y = a.left - tepi, a.top - tepi
                m.ukuran.x, m.ukuran.y = a.right - a.left + 2 * tepi, a.bottom - a.top + 2 * tepi
            return q
        s.hwnd, s.proc = hwnd, PROC(proses)
        s.lama = s.u.SetWindowLongPtrW(hwnd, -4, ctypes.cast(s.proc, P))
        s.u.SetWindowLongPtrW(hwnd, -16, s.u.GetWindowLongPtrW(hwnd, -16) & ~0xC00000)      # tanpa WS_CAPTION
        sh.DragAcceptFiles(hwnd, 1)

    def seret(s):
        """Pindahkan jendela dari bar judul buatan (dikirim lewat antrean, bukan langsung, supaya Tk aman)."""
        s.u.ReleaseCapture()
        s.u.PostMessageW(s.hwnd, 0xA1, 2, 0)

    def lepas(s):
        s.u.SetWindowLongPtrW(s.hwnd, -4, s.lama)
