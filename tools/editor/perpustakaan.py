"""Library BGM dan SFX: mengumpulkan audio dari repo dan folder tambahan. File hanya dibaca di tempatnya, tidak disalin atau diubah."""
import hashlib
import json
import os
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

AUDIO = {".mp3", ".wav", ".m4a", ".ogg", ".flac", ".aac", ".wma", ".opus"}
LEWATI = {".git", ".claude", "node_modules", "__pycache__", "samples", "renders", "_build", "reports", "audio_tambahan", "cadangan", "previews"}
BUKAN = re.compile(r"^(sfx_track|sfx_semua|preview_|contoh_|mix_|uji_|vo_|voice)|_stem$|_tanpa_vo$", re.I)      # hasil campuran, uji coba, rekaman suara


def jenis_repo(p):
    """'bgm', 'sfx', atau None untuk satu file audio di repo."""
    n, induk = p.stem.lower(), [q.lower() for q in p.parts[:-1]]
    if BUKAN.search(n):
        return None
    if induk[:2] == ["assets", "bgm"] or n.startswith("bgm") or n.endswith("_bgm"):
        return "bgm"
    if "sfx" in induk or "sfx_cc0" in induk or n.startswith(("sfx-", "sfx_")):
        return "sfx"


def rapi(n):
    """sfx_03_langkah_tanah -> langkah tanah"""
    q = re.sub(r"^(sfx|sp|bed|sc)?[-_ ]*(S?\d+)?[-_ ]+(?=\D)", "", n, flags=re.I) if re.match(r"(sfx|sp\d|bed\d|sc\d)", n, re.I) else n
    q = re.sub(r"^S\d+[-_ ]+", "", q)
    q = re.sub(r"^bgm[-_ ]+|[-_ ]+bgm$", "", q, flags=re.I)
    return re.sub(r"[_\s-]+", " ", q).strip() or n


def kumpul(akar, folder):
    """[(file, jenis, asal)] dari repo dan folder tambahan [{path, jenis}]."""
    out = []
    for d, ds, fs in os.walk(akar):
        ds[:] = sorted(x for x in ds if x not in LEWATI and not os.path.isjunction(os.path.join(d, x)))      # path lama hanya sambungan ke Assets/
        for f in sorted(fs):
            p = Path(d) / f
            if p.suffix.lower() in AUDIO:
                r = p.relative_to(akar)
                j = jenis_repo(r)
                if j:
                    out.append((p, j, "umum" if "sfx_cc0" in r.parts else r.parts[2] if r.parts[:2] == ("hasil", "video-impor") else r.parts[1] if r.parts[0] in ("video", "naskah", "aplikasi", "arsip", "Assets") else r.parts[0]))
    for q in folder:
        for d, ds, fs in os.walk(q["path"]):
            ds.sort()
            out += [(Path(d) / f, q["jenis"], Path(q["path"]).name or q["path"]) for f in sorted(fs) if Path(f).suffix.lower() in AUDIO]
    mp3 = {(p.parent, p.stem) for p, *_ in out if p.suffix.lower() == ".mp3"}
    return [q for q in out if q[0].suffix.lower() == ".mp3" or (q[0].parent, q[0].stem) not in mp3]      # lagu yang sama dalam wav dan mp3: cukup mp3


def panjang(L):
    """{sidik: detik} untuk [(sidik, file)], satu proses ffmpeg untuk semuanya; 0 = tidak terbaca."""
    def tanya(L):
        r = subprocess.run(["ffmpeg", "-hide_banner", *(x for _, p in L for x in ("-i", str(p)))], capture_output=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)).stderr.decode("utf-8", "replace")
        out = {}
        for q in re.split(r"(?m)^Input #", r)[1:]:
            m = re.search(r"(?m)^  Duration: (\d+):(\d+):([\d.]+)", q)
            if m and re.search(r"Stream #.*Audio:", q):
                out[L[int(q.split(",")[0])][0]] = int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3])
        return out
    out = tanya(L)
    if len(out) < len(L) and len(L) > 1:                       # satu berkas rusak menghentikan sisanya: tanyakan satu per satu
        for q in L:
            if q[0] not in out:
                out.update(tanya([q]))
    return {k: out.get(k, 0) for k, _ in L}


def pindai(akar, folder, simpanan):
    """{'bgm': [...], 'sfx': [...]}; isi kembar tampil sekali. simpanan = file cache panjang dan sidik isi."""
    try:
        lama = json.loads(Path(simpanan).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        lama = {}

    L = []
    for p, jenis, asal in kumpul(akar, folder):
        try:
            st = p.stat()
            c = lama.get(str(p))
            if not c or c[:2] != [st.st_mtime, st.st_size]:
                c = [st.st_mtime, st.st_size, None, hashlib.md5(p.read_bytes()).hexdigest()]
            L.append({"file": p, "jenis": jenis, "asal": asal, "nama": rapi(p.stem), "c": c})
        except OSError:                                        # hilang atau terkunci saat dipindai
            pass
    tahu = {q["c"][3]: q["c"][2] for q in L if q["c"][2] is not None}
    perlu = list({q["c"][3]: q["file"] for q in L if q["c"][3] not in tahu}.items())
    with ThreadPoolExecutor(4) as t:
        for h in t.map(panjang, [perlu[i:i + 40] for i in range(0, len(perlu), 40)]):
            tahu.update(h)
    for q in L:
        q["dur"] = q["c"][2] = tahu[q["c"][3]]
    baru = {str(q["file"]): q["c"] for q in L}
    if baru != lama:
        tmp = Path(f"{simpanan}.tmp")
        tmp.write_text(json.dumps(baru, ensure_ascii=False), encoding="utf-8")
        tmp.replace(simpanan)
    out, ada = {"bgm": [], "sfx": []}, set()
    for q in sorted(L, key=lambda q: (q["nama"].lower(), q["asal"] != "umum")):
        k = q["jenis"], q.pop("c")[3]
        if q["dur"] > 0 and k not in ada:                      # rusak / tidak terbaca: dilewati
            ada.add(k)
            out[q["jenis"]].append(q)
    return out
