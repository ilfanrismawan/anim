"""Mesin putar Editor Video: suara (waveOut Windows) dan gambar (ffmpeg) yang isinya bisa diganti tanpa berhenti.

Tiap susunan (project + pengaturan pada satu saat) punya nomor `gen`. Saat ada editan, susunan baru disiapkan di belakang,
lalu suara dan gambarnya berganti di titik yang sama. Suara adalah patokan waktunya.
"""
import ctypes
import queue
import threading
import time
from ctypes import wintypes

import numpy as np

from kit import SR, buang

POTONG, CADANG = 1764, 6                                      # 40 md per potongan; 6 potongan mengantre di kartu suara


class _Format(ctypes.Structure):
    _pack_, _layout_ = 1, "ms"
    _fields_ = [("tag", wintypes.WORD), ("kanal", wintypes.WORD), ("sr", wintypes.DWORD), ("byte", wintypes.DWORD), ("blok", wintypes.WORD), ("bit", wintypes.WORD), ("cb", wintypes.WORD)]


class _Kepala(ctypes.Structure):
    _fields_ = [("data", ctypes.c_void_p), ("n", wintypes.DWORD), ("terekam", wintypes.DWORD), ("user", ctypes.c_void_p), ("tanda", wintypes.DWORD), ("ulang", wintypes.DWORD), ("lanjut", ctypes.c_void_p), ("cadangan", ctypes.c_void_p)]


class _Waktu(ctypes.Structure):
    _fields_ = [("jenis", wintypes.UINT), ("v", wintypes.DWORD), ("sisa", wintypes.DWORD)]


class Suara(threading.Thread):
    """Memutar y (2, n) mulai detik t. ganti() menukar isinya di tengah jalan; posisi() = yang sedang terdengar."""

    def __init__(s, y, t, gen=0):
        super().__init__(daemon=True)
        s.y, s.i, s.kunci = y, int(round(t * SR)), threading.Lock()
        s.jejak = [(0, s.i, gen)]                              # [(sampel ke-n di kartu suara, sampel di mix, gen)]
        s.tulis, s.baru, s.diam, s.selesai = 0, None, False, False
        s.h, s.mulai = None, None
        s.dasar, s.akhir, s.gerak = 0, 0, 0.                    # tanpa kartu suara: jam biasa mulai dari sampel `dasar`

    def ganti(s, y, gen, t=None, geser=0.):
        """Isi baru mulai potongan berikutnya: di detik t, atau di detik yang sekarang + geser."""
        with s.kunci:
            s.baru = y, gen, t, geser

    def tertulis(s):
        """Detik (di mix yang sedang dipakai) yang berikutnya dikirim ke kartu suara."""
        return s.i / SR

    def posisi(s):
        """(gen, detik)"""
        n = s.terputar()
        with s.kunci:
            while len(s.jejak) > 1 and s.jejak[1][0] <= n:
                s.jejak.pop(0)
            n0, i, gen = s.jejak[0]
        return gen, (i + max(0, n - n0)) / SR

    def terputar(s):
        """Sampel yang sudah terdengar sejak mulai."""
        if s.mulai is None:
            return 0
        h = s.h
        if h:
            w = _Waktu(jenis=2)                                # TIME_SAMPLES
            if s.mm.waveOutGetPosition(h, ctypes.byref(w), ctypes.sizeof(w)) == 0 and w.jenis in (2, 4):
                s.akhir = max(s.akhir, w.v if w.jenis == 2 else w.v // 4)
            return s.akhir
        return s.dasar + int((time.perf_counter() - s.mulai) * SR)

    def potongan(s):
        def ambil(y, i):
            q = np.zeros((2, POTONG), "f4")
            a, b = max(0, i), max(0, min(y.shape[1], i + POTONG))
            if b > a:
                q[:, a - i:b - i] = y[:, a:b]
            return q
        with s.kunci:
            x = np.zeros((2, POTONG), "f4") if s.diam else ambil(s.y, s.i)
            if s.baru:
                y, gen, t, geser = s.baru
                s.baru, s.diam, s.y = None, False, y
                s.i = max(0, int(round(t * SR)) if t is not None else s.i + int(round(geser * SR)))
                b, m = ambil(y, s.i), 441                      # 10 md saling menyilang supaya tidak berbunyi klik
                k = np.linspace(0, 1, m, dtype="f4")
                b[:, :m] = b[:, :m] * k + x[:, :m] * (1 - k)
                x = b
                s.jejak.append((s.tulis, s.i, gen))
            s.i += POTONG
            s.tulis += POTONG
        return (np.clip(x.T, -1, 1) * 32767).astype("<i2").tobytes()

    def buka(s):
        s.mm = ctypes.WinDLL("winmm")
        P = ctypes.c_void_p
        s.mm.waveOutOpen.argtypes = (P, wintypes.UINT, P, P, P, wintypes.DWORD)
        s.mm.waveOutGetPosition.argtypes = (P, P, wintypes.UINT)
        for n in ("waveOutPrepareHeader", "waveOutUnprepareHeader", "waveOutWrite"):
            getattr(s.mm, n).argtypes = (P, P, wintypes.UINT)
        for n in ("waveOutReset", "waveOutClose"):
            getattr(s.mm, n).argtypes = (P,)
        h, f = P(), _Format(1, 2, SR, SR * 4, 4, 16, 0)
        return h if s.mm.waveOutOpen(ctypes.byref(h), 0xFFFFFFFF, ctypes.byref(f), None, None, 0) == 0 else None

    def tutup(s):
        s.selesai = True

    def run(s):
        h, L = s.buka(), []
        if h:
            for _ in range(CADANG):
                b = ctypes.create_string_buffer(POTONG * 4)
                k = _Kepala(data=ctypes.addressof(b), n=POTONG * 4)
                s.mm.waveOutPrepareHeader(h, ctypes.byref(k), ctypes.sizeof(k))
                k.tanda |= 1                                   # WHDR_DONE: siap diisi
                L.append((k, b))
        s.h, s.mulai = h, time.perf_counter()
        s.gerak, akhir, j = time.perf_counter(), 0, 0
        try:
            while not s.selesai:
                if s.h:
                    k, b = L[j]
                    if k.tanda & 1:
                        ctypes.memmove(b, s.potongan(), POTONG * 4)
                        k.tanda &= ~1
                        rusak = s.mm.waveOutWrite(h, ctypes.byref(k), ctypes.sizeof(k))
                        j = (j + 1) % CADANG
                    else:
                        time.sleep(.005)
                        rusak = 0
                    n, kini = s.terputar(), time.perf_counter()
                    if n != akhir:
                        akhir, s.gerak = n, kini
                    if rusak or kini - s.gerak > 1.5:           # kartu suara dicabut: gambar tetap jalan dengan jam biasa
                        s.dasar, s.mulai, s.h = n, kini, None
                elif s.tulis - s.terputar() < POTONG * CADANG:
                    s.potongan()
                else:
                    time.sleep(.01)
        finally:
            if h:
                s.mm.waveOutReset(h)
                for k, _ in L:
                    s.mm.waveOutUnprepareHeader(h, ctypes.byref(k), ctypes.sizeof(k))
                s.mm.waveOutClose(h)


class Gambar(threading.Thread):
    """Gambar project P mulai detik t0, disiapkan beberapa buah di depan."""

    def __init__(s, P, t0, fps, w, h, proksi, gagal):
        super().__init__(daemon=True)
        s.P, s.t0, s.fps, s.w, s.h, s.proksi, s.gagal = P, t0, fps, w, h, proksi, gagal
        s.q, s.no, s.habis, s.selesai = queue.Queue(12), 0, False, False
        s.mulai, s.lama_siap = time.perf_counter(), 0.         # detik yang dibutuhkan sampai gambar pertamanya siap
        s.start()

    def run(s):
        g = s.P.bingkai(s.t0, s.fps, s.w, s.h, proksi=s.proksi)
        try:
            while not s.selesai:
                b = next(g, None)
                if b is None:
                    break
                while not s.selesai:
                    s.lama_siap = s.lama_siap or time.perf_counter() - s.mulai
                    try:
                        s.q.put(b, timeout=.1)
                        break
                    except queue.Full:
                        pass
        except Exception as e:
            if not s.selesai:
                s.gagal(e)
        finally:
            s.habis = True
            g.close()
            buang(s.P.ass)                                     # berkas teks milik susunan ini saja

    def siap(s):
        return s.habis or s.q.qsize() >= 4

    def ambil(s, t):
        """Gambar untuk detik t; None kalau belum waktunya berganti atau belum siap."""
        b, n = None, int((t - s.t0) * s.fps + 1e-6)
        while s.no <= n:
            try:
                b = s.q.get_nowait()
            except queue.Empty:
                break
            s.no += 1
        return b

    def telat(s, t):
        """Tertinggal lebih dari 1 detik dari suaranya?"""
        return not s.habis and t - s.t0 - s.no / s.fps > 1

    def tutup(s):
        s.selesai = True


class Sesi:
    """Satu kali putar, dari tombol putar sampai berhenti."""

    def __init__(s, P, versi):
        s.P, s.versi = P, versi                                # susunan yang sedang terdengar
        s.gen, s.gambar, s.suara = 0, None, None
        s.nanti = None                                         # susunan berikutnya: (gen, P, gambar, mix, t1, tukar)
        s.jalan = s.kotor = s.kasar = False                    # susunan baru sedang disiapkan; ada editan sesudahnya; keras suaranya belum diukur teliti
        s.susul = 0.                                           # terakhir kali gambar yang tertinggal disusulkan
        s.loncat, s.no, s.jam = None, 0, None                  # detik tujuan saat garis putih dipindah; permintaan terakhir yang berlaku; id after

    def tutup(s):
        for g in (s.gambar, s.nanti and s.nanti[2]):
            if g:
                g.tutup()
        if s.suara:
            s.suara.tutup()
