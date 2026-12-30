"""Masukkan hasil render satu video ke aplikasi Editor Video: shot berurutan di timeline + VO + subtitle + SFX + BGM.

  python tools/post/masuk_editor.py <folder-video> [--buka]

Yang dibaca (tidak ada yang diubah): renders/final|baru/<ID>.mp4, shot_timing.json / shot_plan.json, VO, dan
postproduction/capcut_handoff/ (subtitle_id_words.srt, sfx/sfx_cues.csv, bgm_*.mp3). Yang ditulis: postproduction/*.json + postproduction/editor/.
Dijalankan ulang: shot revisi, SFX, dan subtitle handoff yang baru dipakai; editan di aplikasi tetap. --timpa = susun dari nol (yang lama dicadangkan).
"""
import argparse
import csv
import ctypes
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import kit
from kit import Proyek, baca_ass, baca_srt, periksa, susun_baris, tulis_utuh

REPO = Path(__file__).resolve().parents[2]
KERJA = "postproduction/editor"
ARAB = re.compile(r"[\u0600-\u06ff\ufb50-\ufdff\ufe70-\ufeff\u3000-\u303f\u3400-\u9fff\uff00-\uffef]")   # Arab (project lama) dan Hanzi (sejak 30 Des 2026)
SUARA = {".mp3", ".wav", ".m4a"}


class Salah(Exception):
    """Masalah yang harus diputuskan orang/AI yang menjalankan; belum ada yang ditulis."""


def ambil(d, *nama):
    return next((d[n] for n in nama if d.get(n) is not None), None)


def baca_waktu(f):
    """shot_timing.json / shot_plan.json -> ([(id, frame)], nama VO); None kalau isinya bukan waktu shot yang bersambung."""
    try:
        d = json.loads(f.read_text(encoding="utf-8-sig"))
        L = d["shots"] if isinstance(d, dict) else d
        fps, out, akhir = (d.get("fps", 60) if isinstance(d, dict) else 60), [], 0
        for q in L:
            a, z = ambil(q, "start_s_final", "start_s", "start"), ambil(q, "end_s_final", "end_s", "end")
            if a is None or z is None or "start_s_final" not in q and ambil(q, "start_frame", "frame_start") is not None:
                a, z = (ambil(q, "start_frame", "frame_start") - 1) / fps, ambil(q, "end_frame", "frame_end") / fps
            a, z = round(a * 60), round(z * 60)
            if abs(a - akhir) > 2 or z <= akhir:
                return None
            out.append((str(ambil(q, "shot", "id", "shot_id")), z - akhir))
            akhir = z
        return (out, d.get("vo") if isinstance(d, dict) else None) if out else None
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return None


def urut(p):
    return [int(x) if x.isdigit() else x.lower() for x in re.split(r"(\d+)", p.stem)]


def cari_shot(A, pilih):
    """{id: file} dari folder render."""
    calon = [Path(pilih) if Path(pilih).is_absolute() else A / pilih] if pilih else [A / "renders/final", A / "renders/baru", A / "renders"]
    isi = []
    for d in calon:
        L = {re.sub(r"^shot_(?=S?\d)", "", p.stem, flags=re.I).upper(): p for p in sorted(d.glob("*.mp4"), key=urut) if re.fullmatch(r"(shot_)?[A-Z]{0,3}\d+[A-Z]?\d?", p.stem, re.I)}
        if L:
            isi.append((d, L))
    if not isi:
        raise Salah("Tidak ada MP4 per shot (S01.mp4, S02.mp4, …) di " + ", ".join(str(d) for d in calon))
    if len(isi) > 1:
        raise Salah("MP4 per shot ada di beberapa folder; pilih satu dengan --shot: " + ", ".join(d.relative_to(A).as_posix() for d, _ in isi))
    return isi[0]


def cari_vo(A, pilih, dari_waktu):
    ho = A / kit.KERJA
    if pilih:
        f = Path(pilih) if Path(pilih).is_absolute() else A / pilih
        if not f.exists():
            raise Salah(f"VO tidak ditemukan: {f}")
        return f
    for f in ([ho / dari_waktu, A / dari_waktu] if dari_waktu else []) + [ho / "voice_over_final.wav"]:
        if f.is_file():
            return f
    L = [p for p in A.iterdir() if p.suffix.lower() in SUARA]
    vo = [p for p in L if re.search(r"voice.?over|^vo\b", p.stem, re.I)] or L
    if len(vo) != 1:
        raise Salah("VO tidak jelas; sebutkan dengan --vo. " + ("Yang ada: " + ", ".join(p.name for p in vo) if vo else "Tidak ada audio di folder video."))
    return vo[0]


def baca_teks(ho):
    """Subtitle handoff -> (teks project, .ass yang dipakai utuh atau None, file sumbernya)."""
    ass = sorted(ho.glob("subtitle_*.ass"))
    asing = [f for f in ass if "kata" not in {g["name"].strip().lower() for g in baca_ass(f)["gaya"]}]      # bukan gaya bawaan kit
    srt = next((f for f in (ho / "subtitle_id_words.srt", ho / "word_captions.srt", ho / "subtitle_id_chunks.srt") if f.exists()), None)
    kosong = {"baris": [], "kartu": [], "hook": [], "y": None}
    if asing:
        return kosong, asing[0], asing[0]
    if not srt:
        return kosong, None, None
    kata, kartu = [], []
    for a, z, t in baca_srt(srt):
        m = ARAB.search(t)
        if m:                                                # kartu Arab/Mandarin: tulisan asli lalu cara bacanya
            i = max(j for j, h in enumerate(t) if ARAB.match(h)) + 1
            while i < len(t) and not t[i].isalnum() and t[i] not in "'‘’ʿʾ\"(":
                i += 1
            kartu.append([a, z, t[:i].strip(), t[i:].strip()])
        else:
            kata.append([a, z, t])
    pisah = [a for a, *_ in baca_srt(ho / "subtitle_id_chunks.srt")] if srt.name == "subtitle_id_words.srt" and (ho / "subtitle_id_chunks.srt").exists() else []
    return {**kosong, "baris": per_blok(kata, pisah), "kartu": kartu}, None, srt


def per_blok(kata, pisah):
    """Kata -> baris; dipisah di awal tiap blok subtitle_id_chunks.srt supaya kelompok katanya sama dengan handoff."""
    grup = []
    for w in sorted(kata):
        if not grup or any(abs(w[0] - a) < .002 for a in pisah):
            grup.append([])
        grup[-1].append(w)
    for p, q in zip(grup, grup[1:]):                         # kata terakhir tidak boleh menindih blok berikutnya
        p[-1][1] = min(p[-1][1], q[0][0])
    return [b for w in grup for b in susun_baris(w)]


def baca_sfx(ho, kerja, dur):
    """sfx_cues.csv handoff -> baris untuk aplikasi; bunyinya dirujuk di tempatnya."""
    f, rows, hilang = ho / "sfx/sfx_cues.csv", [], []
    if f.exists():
        with open(f, encoding="utf-8-sig", newline="") as h:
            for r in csv.DictReader(h):
                p = ho / "sfx" / r["file"]
                if not p.exists():
                    hilang.append(r["file"])
                elif float(r["mulai_dtk"]) < dur:
                    rows.append([len(rows) + 1, r["mulai_dtk"], r.get("kata_vo") or r.get("shot") or "", r["nama"], Path(os.path.relpath(p, kerja / "sfx")).as_posix(), r.get("dB_terhadap_vo") or "", r.get("gain") or r.get("gain_di_track")])
    if hilang:
        raise Salah("Ada di sfx_cues.csv tapi filenya tidak ada: " + ", ".join(hilang))
    return rows


def tulis_sfx(kerja, rows, ho):
    (kerja / "sfx").mkdir(parents=True, exist_ok=True)
    f = kerja / "sfx/sfx_cues.csv"
    tmp = f.with_suffix(".baru")
    with open(tmp, "w", newline="", encoding="utf-8") as h:
        csv.writer(h).writerows([["no", "mulai_dtk", "kata_vo", "nama", "file", "dB_terhadap_vo", "gain"], *rows])
    ganti = not f.exists() or f.read_bytes() != tmp.read_bytes()
    tmp.replace(f) if ganti else tmp.unlink()
    asal = ho / "sfx/stem.json"
    q = {"senyap": [], "bgm_db": -15, **(json.loads(asal.read_text(encoding="utf-8")) if asal.exists() else {})}
    tulis_utuh(kerja / "sfx/stem.json", json.dumps(q))
    return ganti


def sidik(f):
    return hashlib.sha1(f.read_bytes()).hexdigest() if f else ""


def masukkan(A, shot=None, vo=None, timpa=False, teks_baru=False):
    A = Path(A).resolve()
    if not A.is_dir():
        raise Salah(f"Folder video tidak ada: {A}")
    ho, pp, kerja = A / kit.KERJA, A / "postproduction", A / KERJA
    lama = json.loads((pp / "proyek.json").read_text(encoding="utf-8")) if (pp / "proyek.json").exists() else None
    if lama and not lama.get("shot") and not timpa:
        raise Salah("Video ini sudah punya project editor dari skrip lain. --timpa untuk menyusunnya ulang dari shot (yang lama dicadangkan).")

    # ---- shot
    folder, ada = cari_shot(A, shot)
    waktu = next((w for f in (ho / "shot_timing.json", pp / "shot_timing.json", A / "shot_timing.json", pp / "vo_alignment/shot_timing.json", A / "shot_plan.json") if (w := baca_waktu(f))), None)
    f_vo = cari_vo(A, vo, waktu and waktu[1])
    pvo = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f_vo)], capture_output=True, text=True).stdout or 0)
    if waktu and abs(sum(n for _, n in waktu[0]) / 60 - pvo) > 1.5:
        waktu = None                                         # rencana lama, bukan waktu VO yang ini
    if waktu:
        kunci = [re.sub(r"^SHOT_(?=S?\d)", "", i.upper()) for i, _ in waktu[0]]
        hilang = [i for i in kunci if i not in ada]
        if hilang:
            raise Salah(f"Shot belum ada di {folder}: " + ", ".join(hilang))
        file = [ada[i] for i in kunci]
        lebih = [p.name for i, p in ada.items() if i not in kunci]
    else:
        file, lebih = list(ada.values()), []
    with ThreadPoolExecutor(4) as ex:
        nyata = [round(d * 60) for d, _ in ex.map(periksa, file)]
    frame = [n for _, n in waktu[0]] if waktu else nyata
    beda = [f"{p.name} {b} frame, seharusnya {n}" for p, n, b in zip(file, frame, nyata) if abs(b - n) > 2]
    if beda:
        raise Salah("Panjang shot tidak cocok dengan waktu VO: " + "; ".join(beda))
    total = sum(frame) / 60
    if abs(total - pvo) > 1.5:
        raise Salah(f"Jumlah semua shot {total:.2f} dtk, VO {pvo:.2f} dtk: ada shot kurang/lebih. Shot: " + ", ".join(p.stem for p in file))
    dur = [n / 60 for n in frame]
    susunan = [{"file": str(p), "dur": d} for p, d in zip(file, dur)]

    # ---- teks, SFX, musik
    teks, ass, f_teks = baca_teks(ho)
    teks["baris"], teks["kartu"] = potong_akhir(teks["baris"], total), [k for k in teks["kartu"] if k[1] <= total + .02]
    rows = baca_sfx(ho, kerja, total)
    bgm = sorted(ho.glob("bgm_*.mp3")) or sorted(ho.glob("bgm_*.wav"))
    if len(bgm) > 1:
        raise Salah("Ada lebih dari satu BGM di handoff: " + ", ".join(p.name for p in bgm))
    lebih += [p.name for p in sorted(folder.glob("*.mp4"), key=urut) if p not in ada.values()]
    catatan = [f"Tidak dimasukkan (bukan shot di daftar): {', '.join(lebih)}"] if lebih else []
    jejak = {"teks": sidik(f_teks)}
    dasar = {"nama": "editor", "vo": f_vo.relative_to(A).as_posix() if f_vo.is_relative_to(A) else str(f_vo), "dur": dur[0], "masuk": str(file[0]), "keluar": f"renders/{A.name}_FINAL.mp4", "kerja": KERJA, "shot": susunan[1:]}

    # ---- project yang sudah ada: editan di aplikasi tidak disentuh
    if lama and not timpa:
        d0 = [lama["dur"], *(q["dur"] for q in lama["shot"])]
        if len(d0) != len(dur) or any(abs(a - b) > .001 for a, b in zip(d0, dur)):
            raise Salah("Jumlah atau panjang shot berubah, jadi potongan yang sudah dibuat di aplikasi tidak berlaku lagi. --timpa untuk menyusun ulang (yang lama dicadangkan).")
        f_potong = pp / "potongan.json"
        if f_potong.exists():
            q = json.loads(f_potong.read_text(encoding="utf-8"))
            q["tambahan"][:len(susunan) - 1] = susunan[1:]
            tulis_utuh(f_potong, json.dumps(q, ensure_ascii=False, indent=1))
        d = {**lama, **dasar, "teks": lama["teks"]}
        if lama.get("sidik", {}).get("teks") != jejak["teks"]:
            if teks_baru:
                if ass:
                    raise Salah("Subtitle handoff memakai .ass bergaya sendiri: impor dari aplikasi, atau --timpa.")
                shutil.copy2(pp / "proyek.json", pp / "proyek_sebelumnya.json")
                d = {**d, "teks": teks, "sidik": jejak}
            else:
                catatan.append("Subtitle di handoff berubah, tapi yang di editor dibiarkan. --teks-baru untuk menggantinya (ketikan ulang di aplikasi ikut hilang).")
        tulis_sfx(kerja, rows, ho)
        tulis_utuh(pp / "proyek.json", json.dumps(d, ensure_ascii=False, indent=1))
    else:
        if lama:
            cad = pp / "cadangan_editor" / time.strftime("%Y%m%d-%H%M%S")
            cad.mkdir(parents=True)
            for n in ("proyek.json", "potongan.json", "pengaturan_audio.json", "pengaturan_gambar.json", "gaya_subtitle.json"):
                if (pp / n).exists():
                    shutil.copy2(pp / n, cad / n)
            for n in ("potongan.json", "pengaturan_audio.json", "pengaturan_gambar.json", "gaya_subtitle.json"):
                (pp / n).unlink(missing_ok=True)
            catatan.append(f"Project lama dicadangkan di {cad.relative_to(A).as_posix()}")
        tulis_sfx(kerja, rows, ho)
        if ass:
            shutil.copy2(ass, pp / f"impor_{ass.name}")
            tulis_utuh(pp / "gaya_subtitle.json", json.dumps({**kit.GAYA, "ass": f"impor_{ass.name}"}))
        if bgm and not (pp / "pengaturan_audio.json").exists():
            tulis_utuh(pp / "pengaturan_audio.json", json.dumps({**kit.AUDIO, "musik_file": str(bgm[0])}, ensure_ascii=False, indent=1))
        tulis_utuh(pp / "proyek.json", json.dumps({**dasar, "teks": teks, "sidik": jejak}, ensure_ascii=False, indent=1))      # paling akhir

    # ---- buktikan bisa dibuka dan setiap bagian ada
    P = Proyek.buka(A)
    P.subtitle(**P.teks)
    a = P.atur_audio()
    print(f"{A.name}: {len(P.sumber())} shot, {len(P.klip)} klip, {P.total:.2f} dtk (VO {pvo:.2f}), {len(P.frasa)} teks, {len(P.daftar_sfx())} SFX, BGM {Path(a['musik_file']).name if a['musik_file'] else 'belum ada'}")
    if not P.frasa:
        catatan.append("Belum ada subtitle di handoff (subtitle_id_words.srt)")
    if not rows:
        catatan.append("Belum ada SFX di handoff (sfx/sfx_cues.csv)")
    for c in catatan:
        print("-", c)
    return P


def potong_akhir(baris, total):
    """Kata yang lewat dari ujung video dipendekkan atau dibuang."""
    return [b for isi in kit.kata_waktu(baris) for b in susun_baris([[a, min(z, total), k] for a, z, k in isi if a < total - .04])]


def jendela():
    """Editor Video sedang terbuka?"""
    ada, u = [], ctypes.windll.user32

    @ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
    def lihat(h, _):
        t, k = ctypes.create_unicode_buffer(64), ctypes.create_unicode_buffer(64)
        u.GetWindowTextW(ctypes.c_void_p(h), t, 64)
        u.GetClassNameW(ctypes.c_void_p(h), k, 64)
        if t.value == "Editor Video" and k.value == "TkTopLevel":
            ada.append(h)
        return True
    u.EnumWindows(lihat, None)
    return bool(ada)


def buka_aplikasi(nama):
    """Minta aplikasi membuka project; dinyalakan kalau belum terbuka."""
    tulis_utuh(REPO / "tools/editor/buka.txt", nama)
    if jendela():
        return print("Editor yang sedang terbuka akan menampilkannya sebentar lagi.")
    subprocess.Popen([str(REPO / "Editor Video.exe")], cwd=REPO)
    print("Editor Video dibuka.")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("folder")
    p.add_argument("--shot", help="folder MP4 per shot, misalnya renders/baru")
    p.add_argument("--vo", help="file voice over")
    p.add_argument("--teks-baru", action="store_true", help="ganti subtitle di editor dengan yang ada di handoff")
    p.add_argument("--timpa", action="store_true", help="susun ulang dari nol; project lama dicadangkan")
    p.add_argument("--buka", action="store_true", help="tampilkan di aplikasi")
    q = p.parse_args()
    A = next((p for p in (Path(q.folder), REPO / q.folder, REPO / "video" / q.folder) if p.exists()), REPO / "video" / q.folder)
    try:
        masukkan(A, q.shot, q.vo, q.timpa, q.teks_baru)
    except (Salah, ValueError) as e:
        sys.exit(f"BELUM MASUK: {e}")
    if q.buka:
        buka_aplikasi(A.resolve().name)
