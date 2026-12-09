#!/usr/bin/env python3
"""Inventaris folder proyek video: References/, Assets/, file voice over, dan naskah.

  python scan_project.py <FOLDER_PROYEK> [--build _build] [--no-sheets]

Hasil (di <FOLDER_PROYEK>/<build>/):
  inventory.json      daftar file per kategori + durasi audio/video + kandidat VO & naskah
  naskah.txt          teks naskah (dari .txt/.md/.docx/.srt) siap dipakai sebagai acuan
  refs/<nama>_sheet.jpg  contact sheet tiap video referensi (1 frame / 3 dtk) untuk dianalisis
File asli TIDAK diubah. Nama folder dicocokkan tanpa peduli huruf besar/kecil
(References/Referensi/Refs, Assets/Aset, Script/Scripts/Naskah, VO/Voice/VoiceOver/Audio).
"""
import argparse, json, os, re, subprocess, sys, zipfile

EXT = {
    "video": {".mp4", ".mov", ".m4v", ".webm", ".mkv"},
    "audio": {".wav", ".mp3", ".m4a", ".aac", ".flac", ".ogg"},
    "image": {".png", ".jpg", ".jpeg", ".webp", ".heic", ".tif", ".tiff"},
    "hdri": {".hdr", ".exr"},
    "model": {".blend", ".glb", ".gltf", ".fbx", ".obj", ".usd", ".usdz", ".stl", ".dae"},
    "font": {".ttf", ".otf"},
    "doc": {".txt", ".md", ".docx", ".srt", ".pdf", ".rtf"},
}
FOLDER_ROLE = {
    "references": "references", "reference": "references", "referensi": "references", "refs": "references", "ref": "references",
    "assets": "assets", "asset": "assets", "aset": "assets",
    "script": "naskah", "scripts": "naskah", "naskah": "naskah",
    "vo": "vo", "voice": "vo", "voiceover": "vo", "voice over": "vo", "audio": "vo",
}
SKIP = {"_build", ".git", "node_modules", "__pycache__"}


def kind(path):
    e = os.path.splitext(path)[1].lower()
    for k, v in EXT.items():
        if e in v:
            return k
    return "other"


def duration(path):
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                             capture_output=True, text=True, timeout=30).stdout.strip()
        return round(float(out), 2)
    except Exception:
        return None


def read_doc(path):
    e = os.path.splitext(path)[1].lower()
    if e in (".txt", ".md", ".srt", ".rtf"):
        t = open(path, encoding="utf-8", errors="ignore").read()
        if e == ".srt":
            t = "\n".join(l for l in t.splitlines() if l.strip() and not re.match(r"^\d+$|.*-->", l))
        return t
    if e == ".docx":
        with zipfile.ZipFile(path) as z:
            xml = z.read("word/document.xml").decode("utf-8", "ignore")
        xml = re.sub(r"</w:p>", "\n", xml)
        return re.sub(r"<[^>]+>", "", xml)
    if e == ".pdf":
        try:
            return subprocess.run(["pdftotext", "-layout", path, "-"], capture_output=True, text=True).stdout
        except Exception:
            return ""
    return ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project"); ap.add_argument("--build", default="_build")
    ap.add_argument("--no-sheets", action="store_true")
    a = ap.parse_args()
    root = os.path.abspath(a.project)
    build = os.path.join(root, a.build)
    os.makedirs(build, exist_ok=True)

    inv = {"project": root, "references": [], "assets": {}, "vo_candidates": [], "naskah_candidates": [], "other": []}
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in SKIP and not d.startswith(".")]
        rel_dir = os.path.relpath(dp, root)
        top = rel_dir.split(os.sep)[0].lower() if rel_dir != "." else ""
        role = FOLDER_ROLE.get(top, "")
        for fn in fns:
            if fn.startswith("."):
                continue
            p = os.path.join(dp, fn); rel = os.path.relpath(p, root); k = kind(p)
            item = {"path": rel, "kind": k}
            if k in ("video", "audio"):
                item["dur"] = duration(p)
            low = fn.lower()
            if role == "references" and k in ("video", "image"):
                inv["references"].append(item)
            elif role == "assets":
                inv["assets"].setdefault(k, []).append(item)
            elif k == "audio" and (role == "vo" or rel_dir == "." or re.search(r"\b(vo|voice|voiceover|narasi|dubbing)", low)):
                inv["vo_candidates"].append(item)
            elif k == "doc" and (role == "naskah" or rel_dir == "." or re.search(r"naskah|script|skrip", low)):
                inv["naskah_candidates"].append(item)
            else:
                inv["other"].append(item)

    if inv["naskah_candidates"]:
        best = sorted(inv["naskah_candidates"], key=lambda x: (not re.search(r"naskah|script", x["path"].lower()), x["path"]))[0]
        txt = read_doc(os.path.join(root, best["path"])).strip()
        open(os.path.join(build, "naskah.txt"), "w", encoding="utf-8").write(txt + "\n")
        inv["naskah_used"] = best["path"]; inv["naskah_words"] = len(txt.split())
    if inv["vo_candidates"]:
        inv["vo_used"] = sorted(inv["vo_candidates"], key=lambda x: -(x.get("dur") or 0))[0]["path"]

    if not a.no_sheets:
        os.makedirs(os.path.join(build, "refs"), exist_ok=True)
        for r in inv["references"]:
            if r["kind"] != "video":
                continue
            src = os.path.join(root, r["path"])
            name = re.sub(r"[^\w-]+", "_", os.path.splitext(os.path.basename(src))[0])[:60]
            dst = os.path.join(build, "refs", f"{name}_sheet.jpg")
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-vf",
                            "fps=1/3,scale=240:-2,tile=8x5", "-frames:v", "1", dst])
            r["sheet"] = os.path.relpath(dst, root)

    json.dump(inv, open(os.path.join(build, "inventory.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"references: {len(inv['references'])} | assets: " +
          ", ".join(f"{k}={len(v)}" for k, v in inv["assets"].items()) +
          f" | VO: {inv.get('vo_used')} | naskah: {inv.get('naskah_used')} ({inv.get('naskah_words', 0)} kata)")
    print(f"-> {os.path.join(build, 'inventory.json')}")


if __name__ == "__main__":
    main()
