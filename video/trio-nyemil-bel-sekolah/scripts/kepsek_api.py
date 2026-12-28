"""API kepala sekolah mini untuk penyusun scene (di dalam Blender):
    import kepsek_api as K
    K.load(K.TOKOH, "CHR_Abel", "CHR_asep", "CHR_jule_kerudung"); K.load(K.MINI, "CHR_KepsekMini_ABEL", ...)
    K.pasang("ABEL")                       # berdiri di kepala tokoh dan ikut gerakannya. JULE | ASEP | ABEL
    K.set("KEPSEK_ABEL_Root", "bunyi", 1, f=120)
Panggil pasang() saat tokoh masih pose netral dan belum dianimasikan."""
import math
from pathlib import Path
import bpy
from mathutils import Matrix, Vector as V
A = Path(__file__).resolve().parent.parent / "assets"
TOKOH, MINI, BEL = Path(r"D:\Anim\Assets\characters\CHR_Seri.blend"), A / "chr_kepsek_mini/CHR_KepsekMini.blend", A / "props/PROP_BelSekolah.blend"
ASLI, ABEL = A / "chr_kepsek_asli/CHR_KepsekAsli.blend", A / "chr_abel/CHR_Abel_Perut.blend"       # ABEL: Abel + kontrol perut, pakai ini, bukan yang di TOKOH
AYAM, PRESTASI, RUANG = A / "chr_ayam/CHR_AyamJago.blend", A / "props/PROP_Prestasi.blend", A / "sets/SET_RuangKepsek.blend"
KELAS, ALAT = A / "props/PROP_KecilKelas.blend", A / "props/PROP_KecilAlat.blend"
SISWA, MIE = Path(r"D:\Anim\Assets\kesurupan-massal-sekolah\assets\CHR_students.blend"), Path(r"D:\Anim\video\ketika-maneh-jadi-mie-ayam\assets\mie_ayam_tokoh\CHR_MieAyam.blend")
# mesh acuan ubun-ubun, turun sedikit supaya sepatunya menapak, geser depan
DUDUK = {"JULE": ("JULEK_HijabDome", .012, -.005), "ASEP": ("ASEP_Hair", .012, -.01), "ABEL": ("ABL_Hair", .030, -.005)}


def load(berkas, *cols):
    with bpy.data.libraries.load(str(berkas), link=False) as (src, dst):
        kurang = [c for c in cols if c not in src.collections]
        assert not kurang, kurang
        dst.collections = list(cols)
    for c in dst.collections:
        bpy.context.scene.collection.children.link(c)
    return dst.collections


def pasang(P):
    O, dg = bpy.data.objects, bpy.context.evaluated_depsgraph_get()
    r, (nm, turun, dy) = O[f"KEPSEK_{P}_Root"], DUDUK[P]
    bpy.context.view_layer.update()
    e = O[nm].evaluated_get(dg)
    B = [e.matrix_world @ V(b) for b in e.bound_box]
    x = sum(b.x for b in B) / 8
    # puncak mesh di sekitar titik berdiri, bukan puncak kotak batas
    me = e.to_mesh()
    y = (min(b.y for b in B) + max(b.y for b in B)) / 2 + dy
    z = max((w.z for w in (e.matrix_world @ v.co for v in me.vertices) if (w.x - x) ** 2 + (w.y - y) ** 2 < .06 ** 2), default=max(b.z for b in B))
    e.to_mesh_clear()
    if P == "ABEL":
        rig = O["ABEL_Rig"]
        r.parent, r.parent_type = rig, "BONE"
        r.parent_bone = next(b.name for b in rig.data.bones if "head" in b.name.lower())
    else:
        r.parent = O["JULEK_Head" if P == "JULE" else "ASEP_Head"]
    bpy.context.view_layer.update()
    r.matrix_world = Matrix.Translation((x, y, z - turun))
    bpy.context.view_layer.update()
    return r


def set(root, key, value, f=None):  # noqa: A001
    o = bpy.data.objects[root]
    assert key in o, (root, key)
    o[key] = float(value)
    if f is not None:
        o.keyframe_insert(f'["{key}"]', frame=f)
    o.update_tag()


def cangkok(P, f0, f1, langkah=3):
    """Timelapse kepala sekolah dicangkok di kepala P: gerak patah-patah tiap `langkah` frame, mata baru terbuka di akhir."""
    r, e = f"KEPSEK_{P}_Root", bpy.context.preferences.edit
    lama, e.keyframe_new_interpolation_type = e.keyframe_new_interpolation_type, "CONSTANT"
    set(r, "cangkok", 0, f=1)
    set(r, "kedip", 1, f=1)
    for f in range(f0, f1 + 1, langkah):
        u = (f - f0) / (f1 - f0)
        set(r, "cangkok", min(1, max(0, u ** .8 + .012 * math.sin(u * 40))), f=f)       # tumbuhnya tersendat lalu menyusul
        set(r, "geleng", .10 * math.sin(f * 1.7) * (u > .5), f=f)
        set(r, "angguk", .08 * math.sin(f * 1.1 + 1) * (u > .5), f=f)
    set(r, "cangkok", 1, f=f1 + 1)
    set(r, "geleng", 0, f=f1 + 1)
    set(r, "angguk", 0, f=f1 + 1)
    e.keyframe_new_interpolation_type = "BEZIER"
    set(r, "kedip", 1, f=f1 + 1)
    set(r, "kedip", 0, f=f1 + 6)                                                  # melek kaget
    set(r, "lotot", 0, f=f1 + 3)
    set(r, "lotot", 1, f=f1 + 8)
    e.keyframe_new_interpolation_type = lama


def pasang_masker(stu, root="MASKER_Root"):
    """Pasang masker selam ke kepala siswa, mis. pasang_masker("STU00"); panggil saat pose masih netral."""
    O = bpy.data.objects
    bpy.context.view_layer.update()
    k, rig, r = O[f"{stu}_Head"], O[f"{stu}_Rig"], O[root]
    B = [k.matrix_world @ V(b) for b in k.bound_box]
    t = V([(min(b[i] for b in B) + max(b[i] for b in B)) / 2 for i in range(3)])
    r.parent, r.parent_type = rig, "BONE"
    r.parent_bone = next(b.name for b in rig.data.bones if "head" in b.name.lower())
    bpy.context.view_layer.update()
    r.matrix_world = Matrix.Translation(t)
    bpy.context.view_layer.update()
    return r
