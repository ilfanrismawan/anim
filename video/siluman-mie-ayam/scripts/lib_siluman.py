"""Helper aset siluman-mie-ayam (di dalam Blender 5.2). Memakai lib_rakit milik trio; hasil disimpan di folder video ini. Meter, Z atas, depan -Y."""
import sys
from pathlib import Path
sys.path.insert(0, r"D:\Anim\video\trio-nyemil-bel-sekolah\scripts")
import lib_trio, lib_rakit  # noqa: E401,F401
from lib_rakit import *  # noqa: F401,F403
from lib_nisan import bsdf, trans, curve  # noqa: F401
ROOT = Path(__file__).resolve().parent.parent
TEX = ROOT / "assets/props/textures"
LIBR = Path(r"D:\Anim\Assets")
DEYAN0 = LIBR / "characters/deyan_bonteng/CHR_Deyan_Bonteng.blend"
HANTU0 = LIBR / "trio-nyemil-bel-sekolah/assets/chr_hantu_mie/CHR_HantuMie.blend"
ALAT0 = LIBR / "trio-nyemil-bel-sekolah/assets/props/PROP_KecilAlat.blend"
DEYAN, HANTU, PROPS = ROOT / "assets/chr_deyan/CHR_Deyan_Siluman.blend", ROOT / "assets/chr_hantu/CHR_HantuMie_Siluman.blend", ROOT / "assets/props/PROP_Siluman.blend"


def save(p):
    p.parent.mkdir(parents=True, exist_ok=True)
    for i in bpy.data.images:
        if i.source == "FILE" and not i.packed_file: i.pack()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(p), compress=True)
    print("SAVED", p, {c.name: len(c.all_objects) for c in bpy.data.collections})


def muat(berkas, *cols):
    with bpy.data.libraries.load(str(berkas), link=False) as (src, dst):
        kurang = [c for c in cols if c not in src.collections]; assert not kurang, kurang
        dst.collections = list(cols)
    for c in dst.collections: bpy.context.scene.collection.children.link(c)
    return dst.collections


def gambar(n, file, emit=0., rough=.7):
    m = bpy.data.materials.new(n); m.use_nodes = True; nt, b = m.node_tree, bsdf(m)
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(str(file)); b.inputs["Roughness"].default_value = rough
    nt.links.new(t.outputs[0], b.inputs["Base Color"])
    if emit: nt.links.new(t.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    return m


def tabung(n, garis, m, col, sisi=8):
    """Banyak tabung dalam satu mesh; garis = [(titik, r_awal, r_ujung)]. Mengembalikan (objek, titik pangkal tiap verteks, pecahan u)."""
    vs, fs, akar, us = [], [], [], []
    for P, r0, r1 in garis:
        P = [V(p) for p in P]; k = len(P); a0 = len(vs)
        for i, p in enumerate(P):
            t = (P[min(i + 1, k - 1)] - P[max(i - 1, 0)]).normalized(); u = t.cross(V((.3, 1, .1))).normalized(); w = t.cross(u); r = r0 + (r1 - r0) * i / (k - 1)
            vs += [p + (u * math.cos(math.tau * j / sisi) + w * math.sin(math.tau * j / sisi)) * r for j in range(sisi)]; akar += [P[0]] * sisi; us += [i / (k - 1)] * sisi
        fs += [(a0 + i * sisi + j, a0 + i * sisi + (j + 1) % sisi, a0 + (i + 1) * sisi + (j + 1) % sisi, a0 + (i + 1) * sisi + j) for i in range(k - 1) for j in range(sisi)]
        fs += [tuple(a0 + j for j in reversed(range(sisi))), tuple(a0 + (k - 1) * sisi + j for j in range(sisi))]
    return mesh(n, vs, fs, m, col), akar, us


def kulit(o, rig, tulang):
    """Tempel objek (posisi istirahat) kaku ke satu tulang."""
    bpy.context.view_layer.update(); o.data = o.data.copy(); o.data.transform(o.matrix_world); o.parent = None; o.matrix_world = Matrix.Identity(4)
    o.vertex_groups.clear(); o.vertex_groups.new(name=tulang).add(range(len(o.data.vertices)), 1., "REPLACE")
    o.parent = rig; o.matrix_parent_inverse.identity(); o.modifiers.new("Rig", "ARMATURE").object = rig
    return o


# ---------- pose
def istirahat(rig):
    if rig.animation_data: rig.animation_data.action = None
    for b in rig.pose.bones: b.matrix_basis.identity()
    bpy.context.view_layer.update()


def arah(rig, tulang, d):
    """Putar tulang sampai memanjang ke arah d (ruang rig)."""
    b = rig.pose.bones[tulang]; q = (b.matrix.to_3x3() @ V((0, 1, 0))).rotation_difference(V(d).normalized()); h = b.head.copy()
    b.matrix = Matrix.Translation(h) @ (q.to_matrix() @ b.matrix.to_3x3()).to_4x4(); bpy.context.view_layer.update()


def putar_dunia(rig, tulang, x=0., y=0., z=0., geser=(0, 0, 0)):
    from mathutils import Euler
    b = rig.pose.bones[tulang]; h = b.head.copy()
    b.matrix = Matrix.Translation(h + V(geser)) @ (Euler((R(x), R(y), R(z))).to_matrix() @ b.matrix.to_3x3()).to_4x4(); bpy.context.view_layer.update()


def dua_ruas(rig, atas, bawah, tuju, kutub):
    """IK dua ruas: ujung `bawah` di titik tuju, siku atau lutut menonjol ke arah kutub."""
    B = rig.pose.bones; h = B[atas].head.copy(); L1, L2 = B[atas].length, B[bawah].length; d = V(tuju) - h; n = min(d.length, L1 + L2 - .001); d.normalize()
    p = V(kutub) - d * V(kutub).dot(d); p.normalize(); ca = max(-1, min(1, (L1 * L1 + n * n - L2 * L2) / (2 * L1 * n)))
    s = h + d * L1 * ca + p * L1 * math.sqrt(max(0, 1 - ca * ca)); arah(rig, atas, s - h); arah(rig, bawah, h + d * n - B[bawah].head)


# satu gerakan geser: turun pelan, naik cepat (video tergulir), diam. 60 frame, frame 61 = frame 1
TURUN = lambda f: (lambda s: s * s * (3 - 2 * s))(f / 26) if f <= 26 else 1 - (lambda s: s * s * (3 - 2 * s))((f - 26) / 11) if f <= 37 else 0.  # noqa: E731


def rekam_geser(rig, nama, pose):
    istirahat(rig); rig.animation_data_create(); a = bpy.data.actions.new(nama); a.use_fake_user = True; sblm = {}
    for f in range(0, 61, 2):
        rig.animation_data.action = None
        for b in rig.pose.bones: b.matrix_basis.identity()
        bpy.context.view_layer.update(); pose(TURUN(f), f); M = {b.name: b.matrix_basis.copy() for b in rig.pose.bones}
        rig.animation_data.action = a
        for b in rig.pose.bones:
            b.matrix_basis = M[b.name]
            if b.name in sblm and b.rotation_quaternion.dot(sblm[b.name]) < 0: b.rotation_quaternion.negate()
            sblm[b.name] = b.rotation_quaternion.copy()
            b.keyframe_insert("rotation_quaternion", frame=f + 1); b.keyframe_insert("location", frame=f + 1)
    return a


TEMAN = ROOT / "assets/chr_teman/CHR_TemanKKN.blend"
