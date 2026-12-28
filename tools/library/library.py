"""Library tunggal Assets/: semua aset visual, audio, dan dokumen repo ini.

  python tools/library/library.py cari kata kunci     cari aset atau dokumen
  python tools/library/library.py pindah              rencana penyatuan aset project baru (tambah --jalankan untuk memindahkan)
  python tools/library/library.py pasang              pasang sambungan path lama (dipanggil setup.ps1 di PC baru)
  python tools/library/library.py cek                 pastikan semua sambungan utuh
  python tools/library/library.py katalog             tulis ulang Assets/README.md dan Assets/katalog.json
  python tools/library/library.py kemas [file.zip]    bungkus yang tidak ikut GitHub (audio, file shot, sebagian gambar)
  python tools/library/library.py buka file.zip       pasang bungkusan itu di PC baru

File asli ada di Assets/. Path lama (<project>/assets, docs, dst.) tinggal sambungan folder (junction) supaya skrip dan file
Blender lama tetap jalan. JANGAN hapus path lama dengan rm -rf: isi library ikut terhapus. Lepas dengan `rmdir <path>` di cmd.
"""
import json
import os
import re
import subprocess
import sys
import zipfile
from pathlib import Path

AKAR = Path(__file__).resolve().parents[2]
LIB = AKAR / "Assets"
CATATAN = LIB / "sambungan.json"
GI_A, GI_B = "# >>> sambungan library (ditulis tools/library/library.py)", "# <<< sambungan library"
AUDIO = {".mp3", ".wav", ".m4a", ".ogg", ".flac"}
GAMBAR = {".png", ".jpg", ".jpeg", ".webp", ".jfif", ".svg", ".hdr", ".exr"}
VIDEO = {".mp4", ".mov", ".webm"}
MODEL = {".blend", ".glb", ".gltf", ".fbx", ".obj", ".usdz"}
DOK = {".md", ".txt", ".pdf", ".csv"}
BUKAN_PROJECT = {"Assets", "docs", "tools", "horror-topics", "transkrip", "References", "produk affiliate", "audio", "exports", "previews", "renders", "reports", "scenes", "scripts", "plugin-output", "video-impor", "visualizer", "riset-kisah", "riset-naskah dan kisah"}
UMUM = {"docs": "dokumen", "horror-topics/research": "dokumen/riset/horror-topics", "transkrip": "dokumen/transkrip", "riset-naskah dan kisah": "dokumen/riset/naskah-dan-kisah",
        "References": "referensi/umum", "produk affiliate": "referensi/produk-affiliate", "audio": "audio/touchscreen", "tools/post/sfx_cc0": "audio/sfx_cc0"}
SUB = {"assets": "assets", "research": None, "audio": "audio", "ui_screens": "ui_screens", "scenes/tex": "tex_scene", "postproduction/capcut_handoff/sfx": "sfx", "postproduction/editor/sfx": "sfx_editor",
       "postproduction/sfx": "sfx", "postproduction/auto_audio/sfx": "sfx", "story_mukbang/audio": "audio_mukbang", "sfx": "sfx"}
LAGI = {"productions/holder_motor_capcut_v001/sfx": "holder-motor/sfx", "productions/holder_motor_production_v001/assets": "holder-motor/assets", "sticker-langganan/raw": "sticker-langganan/raw", "sticker-langganan/export": "sticker-langganan/export"}


def baca():
    return json.loads(CATATAN.read_text(encoding="utf-8")) if CATATAN.exists() else {"folder": {}, "file": {}}


def simpan(d):
    d = {k: dict(sorted(d[k].items())) for k in ("folder", "file")}
    CATATAN.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    g = AKAR / ".gitignore"; s = g.read_text(encoding="utf-8")
    if GI_A in s: s = s[:s.index(GI_A)].rstrip() + "\n" + s[s.index(GI_B) + len(GI_B):].lstrip("\n")
    g.write_text(s.rstrip() + "\n\n" + "\n".join([GI_A, *("/" + re.sub(r"([\[\]*?])", r"\\\1", k) for k in [*d["folder"], *d["file"]]), GI_B]) + "\n", encoding="utf-8", newline="\n")


def isi(p):
    return any(p.iterdir()) if p.is_dir() else False


def rencana():
    """({folder lama: folder library}, {file lama: file library}), hanya yang belum tersambung."""
    F, B = {}, {}
    for a, b in {**UMUM, **LAGI}.items(): F[a] = b
    for d in sorted(AKAR.iterdir()):
        if not d.is_dir() or d.name.startswith((".", "_")) or d.name in BUKAN_PROJECT: continue
        for a, b in SUB.items(): F[f"{d.name}/{a}"] = f"{d.name}/{b}" if b else f"dokumen/riset/{d.name}"
        for f in d.iterdir():
            if f.is_file() and f.suffix.lower() in AUDIO: B[f"{d.name}/{f.name}"] = f"{d.name}/vo/{f.name}"
    for f in AKAR.iterdir():
        if f.is_file() and f.suffix.lower() in AUDIO: B[f.name] = f"audio/vo-lama/{f.name}"
        if f.is_file() and f.suffix.lower() in GAMBAR: B[f.name] = f"referensi/umum/{f.name}"
    F = {a: b for a, b in F.items() if (AKAR / a).is_dir() and not (AKAR / a).is_junction() and isi(AKAR / a)}
    B = {a: b for a, b in B.items() if not ((LIB / b).exists() and os.path.samefile(AKAR / a, LIB / b))}
    return F, B


def sambung(a, b):
    """a (lama) -> b (di library)."""
    import _winapi
    a.parent.mkdir(parents=True, exist_ok=True); _winapi.CreateJunction(str(b), str(a))


def pindah(jalan, hanya=(), kecuali=()):
    F, B = rencana(); ok = lambda a: (not hanya or a.split("/")[0] in hanya) and a.split("/")[0] not in kecuali
    F, B = {a: b for a, b in F.items() if ok(a)}, {a: b for a, b in B.items() if ok(a)}; d = baca(); gagal = []
    for a, b in F.items():
        p, q = AKAR / a, LIB / b
        if not jalan: print("folder", a, "->", "Assets/" + b, "(gabung)" if q.exists() else ""); continue
        try:
            q.parent.mkdir(parents=True, exist_ok=True)
            if q.exists():
                L = [x.relative_to(p) for x in p.rglob("*") if x.is_file()]; tabrak = [x for x in L if (q / x).exists()]
                if tabrak: gagal.append((a, f"nama sama di library: {tabrak[:3]}")); continue
                for x in L: (q / x).parent.mkdir(parents=True, exist_ok=True); os.rename(p / x, q / x)
                for x in sorted((x for x in p.rglob("*") if x.is_dir()), key=lambda x: -len(x.parts)): x.rmdir()
                p.rmdir()
            else: os.rename(p, q)
        except OSError as e: gagal.append((a, str(e))); continue
        sambung(p, q); d["folder"][a] = b; simpan(d)
    for a, b in B.items():
        p, q = AKAR / a, LIB / b
        if not jalan: print("file", a, "->", "Assets/" + b); continue
        try:
            q.parent.mkdir(parents=True, exist_ok=True)
            if q.exists(): gagal.append((a, "sudah ada di library dengan isi lain")); continue
            os.link(p, q); d["file"][a] = b
        except OSError as e: gagal.append((a, str(e)))
    if jalan:
        for q in sorted(LIB.glob("*/assets*")):          # aset lama yang sudah di library tetapi project-nya belum punya sambungan
            a = f"{q.parent.name}/{q.name}"
            if q.is_dir() and (AKAR / q.parent.name).is_dir() and not (AKAR / a).exists() and ok(a): sambung(AKAR / a, q); d["folder"][a] = a
        simpan(d)
    print(f"{len(F)} folder, {len(B)} file" + ("" if jalan else " (baru rencana; tambah --jalankan)")); [print("GAGAL", *g) for g in gagal]
    return not gagal


def pasang():
    d = baca(); n = 0; lewat = []
    for a, b in d["folder"].items():
        p, q = AKAR / a, LIB / b
        if p.is_junction(): continue
        if not q.is_dir(): lewat.append(f"{a}: Assets/{b} belum ada (media?)"); continue
        if p.exists():
            if isi(p): lewat.append(f"{a}: masih berisi file, tidak disentuh"); continue
            p.rmdir()
        sambung(p, q); n += 1
    for a, b in d["file"].items():
        p, q = AKAR / a, LIB / b
        if not p.exists() and q.exists(): p.parent.mkdir(parents=True, exist_ok=True); os.link(q, p); n += 1
    print(f"{n} sambungan dipasang, {len(lewat)} dilewati"); [print(" -", x) for x in lewat]


def cek():
    d = baca(); s = []
    for a, b in d["folder"].items():
        p, q = AKAR / a, LIB / b
        if not p.is_junction() or not q.is_dir() or not os.path.samefile(p, q): s.append(a)
    s += [a for a, b in d["file"].items() if (LIB / b).exists() and not (AKAR / a).exists()]
    print(f"{len(d['folder'])} folder dan {len(d['file'])} file tercatat, {len(s)} bermasalah"); [print(" -", x) for x in s]
    return not s


LEWAT = {"previews", "qa", "_build", "tmp", "__pycache__", "samples", "lihat"}


def berkas():
    for r, ds, fs in os.walk(LIB):
        ds[:] = sorted(x for x in ds if x not in LEWAT and not os.path.isjunction(os.path.join(r, x)))
        for f in sorted(fs):
            p = Path(r) / f; e = p.suffix.lower()
            j = "model 3D" if e in MODEL else "audio" if e in AUDIO | {".mid"} else "gambar" if e in GAMBAR else "video" if e in VIDEO else "dokumen" if e in DOK else None
            if j: yield p.relative_to(LIB).as_posix(), j


def judul(p):
    try:
        for l in open(p, encoding="utf-8", errors="replace"):
            if l.startswith("# "): return l[2:].strip()
    except OSError: pass
    return ""


def katalog():
    from urllib.parse import quote
    L = list(berkas()); (LIB / "katalog.json").write_text(json.dumps([{"file": f, "jenis": j} for f, j in L], ensure_ascii=False, indent=0) + "\n", encoding="utf-8", newline="\n")
    T = {}
    for f, j in L:
        k = f.split("/")[0] if "/" in f else "(langsung di Assets)"; T.setdefault(k, {}).setdefault(j, []).append(f)
    J = ("model 3D", "gambar", "audio", "video", "dokumen"); link = lambda f, n=None: f"[{n or f}]({quote(f)})"
    t = ["# Library aset", "", "Satu tempat untuk semua aset visual, audio, dan dokumen. **Cek di sini dulu sebelum membuat atau mencari aset, dan simpan hasil baru di sini.** Daftar ini ditulis otomatis oleh `tools/library/library.py katalog`.", "",
         "Cari cepat: `python tools/library/library.py cari <kata>`", "", "## Mulai dari mana", "", "| Butuh | Buka |", "|---|---|",
         f"| Tokoh seri (Maneh, Jule, Asep, Abel, Deyan, dll.) | {link('characters/CHR_Seri.blend')}, desain di {link('dokumen/karakter/README.md')} |",
         f"| Aset 13 kasus kriminal | {link('kasus-gelap/README.md')} |", f"| Musik | {link('bgm/', 'bgm/')} |", f"| Efek suara bebas pakai | {link('audio/sfx_cc0/SUMBER.md', 'audio/sfx_cc0/')} |",
         f"| Pelajaran video dan data | {link('dokumen/learnings/', 'dokumen/learnings/')} |", f"| Riset per topik | {link('dokumen/riset/', 'dokumen/riset/')} |", f"| Kamus gaya bahasa | {link('dokumen/kamus-dihijiin.md')} |", f"| Rencana video berikutnya | {link('dokumen/NEXT_VIDEO_PLAN.md')} |", f"| Foto dan video referensi | {link('referensi/', 'referensi/')} |", "",
         "## Susunan", "", "- `Assets/<project>/`: `assets/` model dan tekstur, `vo/` rekaman suara, `audio/`, `sfx/` efek suara.", "- `Assets/dokumen/`: riset, pelajaran, karakter, kamus, transkrip.", "- `Assets/audio/`, `Assets/bgm/`: suara dan musik umum.", "- `Assets/referensi/`: foto dan video acuan.", "- Nama awalan: `CHR_` tokoh, `PROP_` properti, `SET_` lokasi, `VEH_` kendaraan, `LGT_` cahaya.", "",
         "Path lama seperti `<project>/assets` dan `docs/` masih jalan sebagai sambungan ke sini. Jangan dihapus dengan `rm -rf`, karena isi library ikut terhapus.", "",
         "Hasil render, pratinjau, dan file shot tetap di folder project masing-masing karena bukan aset pakai ulang.", "", "## Isi per folder", "", "| Folder | " + " | ".join(J) + " |", "|---|" + "---:|" * len(J)]
    for k, v in sorted(T.items(), key=lambda q: q[0].lower()): t.append(f"| {link(k + '/', k) if not k.startswith('(') else k} | " + " | ".join(str(len(v.get(j, []))) if j in v else "" for j in J) + " |")
    t += ["", "## Dokumen", ""]
    for f, j in L:
        if j == "dokumen" and f.startswith("dokumen/"): h = judul(LIB / f); t.append(f"- {link(f, f[8:])}" + (f": {h}" if h else ""))
    t += ["", "## Tokoh, properti, dan lokasi", ""]
    for k, v in sorted(T.items(), key=lambda q: q[0].lower()):
        m = [f for f in v.get("model 3D", []) if not f.startswith("blender-asset-agent/")]
        if m and k != "kasus-gelap": t.append(f"- **{k}**: " + ", ".join(link(f, Path(f).stem) for f in m))
    (LIB / "README.md").write_text("\n".join(t) + "\n", encoding="utf-8", newline="\n"); print(len(L), "file di katalog")


def cari(kata):
    n = 0
    for f, j in berkas():
        s = f.lower() + (" " + judul(LIB / f).lower() if f.endswith(".md") else "")
        if all(k.lower() in s for k in kata): n += 1; print(f"{j:9} Assets/{f}")
    print(n, "hasil")


def media():
    """File yang tidak ikut GitHub: media library (tanpa pratinjau, bahan musik mentah, dan wav yang sudah punya mp3) audio project, dan file shot Blender."""
    r = subprocess.run(["git", "ls-files", "-z", "-o", "-i", "--exclude-standard", "--", "Assets", "*.blend", "*/public/*", *("*" + e for e in sorted(AUDIO))], cwd=AKAR, capture_output=True, check=True).stdout.decode("utf-8").split("\0")
    c = baca(); lama = set(c["file"]); sambungan = tuple(k + "/" for k in c["folder"])
    for f in sorted(set(r) - {""}):
        p = AKAR / f; e = p.suffix.lower(); d = set(p.relative_to(AKAR).parts[:-1])
        if f in lama or f.startswith(sambungan) or d & {"node_modules", "_build", "exports", "_pre_final_settings"}: continue
        if f.startswith("Assets/"): ok = not d & LEWAT and e in AUDIO | GAMBAR | VIDEO | MODEL and not (e == ".wav" and p.with_suffix(".mp3").exists())
        elif e != ".blend": ok = ("public" in d and e in GAMBAR | VIDEO | AUDIO or e in AUDIO) and not d & {"previews", "qa", "tmp", "renders", "reports", "out", "cadangan", "cache", "visualizer"} and not (e == ".wav" and p.with_suffix(".mp3").exists())
        else: ok = not d & {"previews", "qa", "tmp"} and not any(q.startswith("arsip") for q in d)
        if ok and p.is_file(): yield p


def kemas(z):
    z = Path(z or AKAR / "exports" / "media_library.zip"); z.parent.mkdir(exist_ok=True); n = b = 0
    t = z.with_name(z.name + ".sebagian")          # nama akhir baru dipakai kalau sudah utuh
    with zipfile.ZipFile(t, "w", zipfile.ZIP_STORED) as o:
        for p in media(): o.write(p, p.relative_to(AKAR).as_posix()); n += 1; b += p.stat().st_size
    os.replace(t, z)
    print(f"{z}: {n} file, {b / 1e6:.0f} MB")


def buka(z):
    n = 0
    with zipfile.ZipFile(z) as o:
        for i in o.infolist():
            q = (AKAR / i.filename).resolve()
            if not q.is_relative_to(AKAR) or q.suffix.lower() not in AUDIO | GAMBAR | VIDEO | MODEL: sys.exit(f"nama tidak wajar: {i.filename}")
            if not q.exists(): o.extract(i, AKAR); n += 1
    print(n, "file dipasang"); pasang()


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); a = sys.argv[1:] or ["-h"]; o = lambda k: next((x.split("=", 1)[1].split(",") for x in a if x.startswith(k + "=")), ())
    if a[0] == "pindah": sys.exit(not pindah("--jalankan" in a, o("--hanya"), o("--kecuali")))
    elif a[0] == "pasang": pasang()
    elif a[0] == "cek": sys.exit(not cek())
    elif a[0] == "katalog": katalog()
    elif a[0] == "cari": cari(a[1:])
    elif a[0] == "kemas": kemas(a[1] if len(a) > 1 else None)
    elif a[0] == "buka": buka(a[1])
    else: print(__doc__)
