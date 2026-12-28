"""Bangun library tokoh seri: Assets/characters/CHR_Seri.blend

Menyatukan versi kanonik tiap tokoh (lihat Assets/dokumen/karakter/README.md) ke satu file,
supaya video baru tidak lagi mengambil tokoh dari folder video lama.

Jalankan dari root repo:
  blender -b --factory-startup --python tools/karakter/build_chr_seri.py

Aturan:
- Nama objek dipertahankan apa adanya (MANEH_*, JULE_*, ABEL_*, ...), karena API pose/ekspresi
  (foto-bertiga/scripts/build_characters.py: apply_pose, set_expression, set_fx) dan rig
  bekerja lewat prefix nama. Skrip berhenti dengan error kalau ada nama objek yang bentrok.
- Semua tokoh tetap di titik asal (0,0,0); scene yang memakai tokoh mengatur posisinya sendiri.
- Semua gambar di-pack supaya file ini tidak bergantung pada folder tex/ video lain.

Cara pakai di scene: append collection, misalnya "CHR_maneh", dari file ini.
"""
import bpy
from pathlib import Path

REPO = Path(bpy.path.abspath("//")).resolve() if bpy.data.filepath else Path.cwd()
OUT = REPO / "Assets" / "characters" / "CHR_Seri.blend"

# (grup, sumber, collection[, ganti_nama]) — urutan = urutan di Outliner
# ganti_nama = (prefix_lama, prefix_baru, collection_baru): dipakai kalau tokoh varian memakai
# prefix yang sama dengan tokoh lain. Nama objek PREFIX_* dan properti obj["chr"] ikut diganti,
# jadi API dipanggil dengan prefix baru, mis. apply_pose("JULEK", "idle").
SOURCES = [
    # Tokoh seri inti
    ("SERI_Inti", "Assets/begadang-subuh/assets/characters_begadang.blend", "CHR_maneh"),
    ("SERI_Inti", "Assets/begadang-subuh/assets/characters_begadang.blend", "CHR_jule"),
    ("SERI_Inti", "Assets/tidur-duluan/assets/characters_tidur.blend", "CHR_asep"),
    ("SERI_Inti", "Assets/kalo-maneh-hamil-ban-stum/assets/abel/CHR_Abel.blend", "CHR_Abel"),
    ("SERI_Inti", "Assets/foto-bertiga/assets/characters_library.blend", "CHR_jule",
     ("JULE", "JULEK", "CHR_jule_kerudung")),
    ("SERI_Inti", "Assets/foto-bertiga/assets/characters_library.blend", "CHR_indung"),
    ("SERI_Inti", "Assets/characters/deyan_bonteng/CHR_Deyan_Bonteng.blend", "CHR_Deyan_Bonteng"),
    # Pendukung berulang
    ("SERI_Pendukung", "Assets/ketika-maneh-jadi-mie-ayam/assets/pak_wowo/CHR_PakWowo.blend", "CHR_PakWowo"),
    ("SERI_Pendukung", "Assets/kalo-maneh-hamil-ban-stum/assets/sundel_baddie_v2/CHR_Sundel_Baddie.blend", "CHR_Sundel_Baddie"),
    ("SERI_Pendukung", "Assets/ketika-maneh-jadi-mie-ayam/assets/kunti_baddie/CHR_Kunti_Baddie.blend", "CHR_Kunti_Baddie"),
    ("SERI_Pendukung", "Assets/characters/kuyang_introvert/CHR_Kuyang_Introvert.blend", "CHR_Kuyang_Introvert"),
    # Bentuk episode khusus
    ("SERI_EpisodeKhusus", "Assets/ketika-maneh-jadi-mie-ayam/assets/mie_ayam_tokoh/CHR_MieAyam.blend", "CHR_MieAyam"),
]

# Aksi pose yang ikut dibawa walau tidak sedang aktif di rig (append collection hanya membawa aksi aktif).
# (sumber, prefix nama aksi). Pakai prefix unik per tokoh supaya tidak bentrok jadi .001.
EXTRA_ACTIONS = [
    ("Assets/characters/kuyang_introvert/CHR_Kuyang_Introvert.blend", "KUYANG_POSE_"),
    ("Assets/characters/deyan_bonteng/CHR_Deyan_Bonteng.blend", "DEYAN_POSE_"),
]


def append_actions(blend, prefix):
    with bpy.data.libraries.load(str(REPO / blend), link=False) as (src, dst):
        want = [a for a in src.actions if a.startswith(prefix) and a not in bpy.data.actions]
        dst.actions = want
    for a in dst.actions:
        if strip_suffix(a.name) != a.name:
            raise RuntimeError(f"Nama aksi bentrok: {a.name}")
        a.use_fake_user = True
    print(f"[ok] aksi {prefix}*: {sorted(a.name for a in bpy.data.actions if a.name.startswith(prefix))}")


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def group(name):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(col)
    return col


def strip_suffix(n):
    if len(n) > 4 and n[-4] == "." and n[-3:].isdigit():
        return n[:-4]
    return n


def append_collection(blend, name, rename=None):
    path = REPO / blend
    if not path.exists():
        raise FileNotFoundError(path)
    with bpy.data.libraries.load(str(path), link=False) as (src, dst):
        if name not in src.collections:
            raise KeyError(f"{name} tidak ada di {blend}")
        dst.collections = [name]
    col = dst.collections[0]
    if rename:
        old, new, new_col = rename
        col.name = new_col
        for o in col.all_objects:
            base = strip_suffix(o.name)
            if base.startswith(old + "_"):
                o.name = new + base[len(old):]
            if o.get("chr") == old:
                o["chr"] = new
        return col
    if col.name != name:
        raise RuntimeError(f"Nama collection bentrok: {name} -> {col.name}")
    return col


def main():
    reset()
    seen = {}
    for grp, blend, name, *opt in SOURCES:
        before = {o.name for o in bpy.data.objects}
        col = append_collection(blend, name, opt[0] if opt else None)
        group(grp).children.link(col)
        for o in col.all_objects:
            if o.name in before:
                continue
            base = o.name
            # Blender menambah .001 kalau nama sudah dipakai tokoh lain
            if len(base) > 4 and base[-4] == "." and base[-3:].isdigit():
                raise RuntimeError(f"Nama objek bentrok: {base} (dari {name}); API berbasis nama akan rusak")
            seen[base] = name
        print(f"[ok] {grp}/{col.name}: {len(col.all_objects)} objek dari {blend}")

    for blend, prefix in EXTRA_ACTIONS:
        append_actions(blend, prefix)

    bpy.ops.file.pack_all()
    for img in bpy.data.images:
        if img.source == "FILE" and not img.packed_file and img.users:
            print(f"[warn] gambar tidak ter-pack: {img.name} ({img.filepath})")

    sc = bpy.context.scene
    sc.render.fps = 60
    sc["chr_seri_sumber"] = "\n".join(f"{n} <- {b}" for _, b, n, *_ in SOURCES)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT), compress=True)
    print(f"[saved] {OUT} ({len(bpy.data.objects)} objek)")


main()
