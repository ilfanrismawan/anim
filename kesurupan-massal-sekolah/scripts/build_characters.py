"""Fase 2 karakter untuk kesurupan-massal-sekolah (sumber di ketindihan/assets hanya DIBACA, tidak diubah).
Run: blender -b -P scripts/build_characters.py
- assets/CHR_students.blend : 9 siswa SMP dari CHR_kid (rig, kontrol wajah, anchor tetap), skala 1.25 (tinggi ~1.45 m).
    Collection CHR_STU00 = siswi pencetus (CHR_student_index, jepit rambut kuning sebagai penanda), CHR_STU01..08 = teman sekelas.
    Seragam putih (lengan pendek) + biru tua; siswi: rok (tabung lebar di paha/betis); sebagian siswi berkerudung putih.
    Kontrol wajah per siswa di <PRE>_Root: brow_worry, mouth_open, eyes_open, eye_look_x/y, breath (dari CHR_kid).
- assets/CHR_teacher.blend : guru dari CHR_parent, seragam khaki + celana cokelat tua, kerudung cokelat.
Semua karakter menghadap -Y (sama dengan sumber). Di kelas, putar Root 180 derajat agar menghadap papan tulis (+Y).
"""
import sys
import pathlib

import bmesh
import bpy
from mathutils import Vector

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import ks_common as C  # noqa: E402

A = C.ASSETS
KT = C.PROJECT.parent / "ketindihan" / "assets"
SCALE = 1.25

# pre, jenis, kerudung, warna rambut, faktor kulit, catatan
SPECS = [
    ("STU00", "P", False, (0.05, 0.03, 0.02), 1.00, "siswi pencetus (index); jepit rambut kuning"),
    ("STU01", "L", False, (0.03, 0.025, 0.02), 0.92, "siswa"),
    ("STU02", "P", True, None, 1.05, "siswi berkerudung"),
    ("STU03", "L", False, (0.06, 0.04, 0.03), 1.08, "siswa"),
    ("STU04", "P", False, (0.08, 0.05, 0.03), 0.95, "siswi"),
    ("STU05", "L", False, (0.02, 0.02, 0.02), 0.88, "siswa"),
    ("STU06", "P", True, None, 0.98, "siswi berkerudung (penolong S14)"),
    ("STU07", "L", False, (0.04, 0.03, 0.025), 1.0, "siswa bangku belakang (penanya S06)"),
    ("STU08", "P", True, None, 0.9, "siswi berkerudung"),
]


def append_collection(blend, name):
    with bpy.data.libraries.load(str(blend), link=False) as (df, dt):
        dt.collections = [name]
    c = dt.collections[0]
    bpy.context.scene.collection.children.link(c)
    return c


def clean(n):
    return n.split(".0")[0] if ".0" in n and n.rsplit(".", 1)[-1].isdigit() else n


def tint(mat, name, factor=None, color=None):
    m = mat.copy(); m.name = name
    b = m.node_tree.nodes.get("Principled BSDF")
    if b:
        col = list(b.inputs["Base Color"].default_value)
        if color is not None:
            col[:3] = color
        elif factor is not None:
            col[:3] = [min(1, c * factor) for c in col[:3]]
        b.inputs["Base Color"].default_value = col
        m.diffuse_color = col
    return m


def dup_mesh(src, name, coll, scale_xy=1.0, scale_z=1.0, mat=None):
    o = src.copy(); o.data = src.data.copy(); o.name = name; o.data.name = name
    coll.objects.link(o)
    o.modifiers.clear() if False else None
    bm = bmesh.new(); bm.from_mesh(o.data)
    for v in bm.verts:
        v.co.x *= scale_xy; v.co.y *= scale_xy; v.co.z *= scale_z
    bm.to_mesh(o.data); bm.free()
    if mat:
        o.data.materials.clear(); o.data.materials.append(mat)
    return o


def open_face(k, cz_ref, half_w, half_h):
    """Hapus vertex kerudung di depan wajah (dunia: y < pusat-0.02, |x| < half_w, |z - mata| < half_h)."""
    bpy.context.view_layer.update()
    mw = k.matrix_world
    ws = [mw @ v.co for v in k.data.vertices]
    cz = (min(p.z for p in ws) + max(p.z for p in ws)) / 2 - 0.01
    cy = (min(p.y for p in ws) + max(p.y for p in ws)) / 2
    bm = bmesh.new(); bm.from_mesh(k.data); bm.verts.ensure_lookup_table()
    face = [bm.verts[i] for i, p in enumerate(ws) if p.y < cy - 0.02 and abs(p.x) < half_w and abs(p.z - cz) < half_h]
    bmesh.ops.delete(bm, geom=face, context="VERTS")
    bm.to_mesh(k.data); bm.free()


def kerudung(pre, coll, objs, mat):
    head = objs[f"{pre}_Head"]
    k = dup_mesh(head, f"{pre}_Kerudung", coll, 1.13, 1.12, mat)
    # buka bagian wajah: seleksi di ruang DUNIA (karakter menghadap -Y; mesh kepala disimpan di ruang tulang)
    open_face(k, (0.0, 1.0), 0.088, 0.115)
    k.modifiers.new("Solid", "SOLIDIFY").thickness = 0.006
    # jubah bahu: kerucut terpotong di tulang spine
    torso = objs[f"{pre}_Torso"]
    rig = objs[f"{pre}_Rig"]
    cape = C.prim("cone", f"{pre}_KerudungCape", coll, vertices=32, radius1=0.19, radius2=0.068, depth=0.11,
                  location=(0, 0, 0.815))
    cape.data.materials.append(mat)
    mw = cape.matrix_world.copy()
    cape.parent = rig; cape.parent_type = "BONE"; cape.parent_bone = "spine"
    cape.matrix_world = mw
    objs[f"{pre}_Hair"].hide_render = True; objs[f"{pre}_Hair"].hide_viewport = True
    for side in ("L", "R"):
        objs[f"{pre}_Ear.{side}"].hide_render = True; objs[f"{pre}_Ear.{side}"].hide_viewport = True
    return k


def build_students():
    C.reset()
    top = C.collection("CHR_students")
    shirt = C.principled("MAT_Stu_Shirt", (0.9, 0.9, 0.88), 0.8)
    navy = C.principled("MAT_Stu_Navy", (0.04, 0.07, 0.2), 0.85)
    kerud = C.principled("MAT_Stu_Kerudung", (0.93, 0.93, 0.92), 0.9)
    clip = C.principled("MAT_Stu_Clip", (0.95, 0.75, 0.1), 0.4)
    for pre, sex, hood, hair_col, skin_f, note in SPECS:
        c = append_collection(KT / "CHR_kid.blend", "CHR_kid")
        c.name = f"CHR_{pre}"
        bpy.context.scene.collection.children.unlink(c); top.children.link(c)
        objs = {}
        for o in list(c.all_objects):
            n = clean(o.name)
            n = n.replace("KID_", f"{pre}_", 1) if n.startswith("KID_") else n.replace("ANCHOR_", f"ANCHOR_{pre}_", 1)
            o.name = n
            objs[n] = o
        src_m = {clean(m.name): m for o in c.all_objects if o.type == "MESH" for m in [s.material for s in o.material_slots] if m}
        skin = tint(src_m["MAT_Kid_Skin"], f"MAT_{pre}_Skin", skin_f)
        skin_face = tint(src_m["MAT_Kid_SkinFace"], f"MAT_{pre}_SkinFace", skin_f)
        hair = tint(src_m["MAT_Kid_Hair"], f"MAT_{pre}_Hair", color=hair_col) if hair_col else src_m["MAT_Kid_Hair"]
        for o in c.all_objects:
            if o.type != "MESH":
                continue
            n = o.name.split("_", 1)[1]
            for s in o.material_slots:
                mn = clean(s.material.name) if s.material else ""
                if mn == "MAT_Kid_Skin":
                    s.material = skin
                elif mn == "MAT_Kid_SkinFace":
                    s.material = skin_face
                elif mn == "MAT_Kid_Hair" and n == "Hair":
                    s.material = hair
                elif mn == "MAT_Kid_Pyjama":
                    if n.startswith(("Forearm", "Elbow")):
                        s.material = skin              # lengan pendek
                    elif n.startswith(("Pelvis", "Thigh", "Knee", "Shin")):
                        s.material = navy
                    else:
                        s.material = shirt
                elif mn == "MAT_Kid_PyjamaTrim":
                    s.material = shirt if n == "Collar" else C.principled(f"MAT_{pre}_Button", (0.75, 0.75, 0.78), 0.4)
        root = objs[f"{pre}_Root"]
        if sex == "P":
            C.prop(root, "seated", 1.0, "1 = duduk (rok = tabung per kaki), 0 = berdiri (rok = kerucut A-line)", 0.0, 1.0)
            tubes = []
            for part in ("Thigh", "Knee", "Shin"):
                for side in ("L", "R"):
                    src = objs[f"{pre}_{part}.{side}"]
                    sk = dup_mesh(src, f"{pre}_Skirt{part}.{side}", c, 1.45 if part == "Thigh" else 1.3, 1.02, navy)
                    sk.parent = src.parent; sk.parent_type = src.parent_type; sk.parent_bone = src.parent_bone
                    sk.matrix_parent_inverse = src.matrix_parent_inverse.copy(); sk.matrix_basis = src.matrix_basis.copy()
                    tubes.append(sk)
            cone = C.prim("cone", f"{pre}_SkirtCone", c, vertices=32, radius1=0.2, radius2=0.12, depth=0.56, location=(0, 0, 0.36))
            cone.data.materials.append(navy)
            mw = cone.matrix_world.copy(); cone.parent = objs[f"{pre}_Rig"]; cone.parent_type = "BONE"; cone.parent_bone = "pelvis"; cone.matrix_world = mw
            for o in tubes:
                for path in ("hide_render", "hide_viewport"):
                    C.drive(o, path, None, root, "seated", "var < 0.5")
            for path in ("hide_render", "hide_viewport"):
                C.drive(cone, path, None, root, "seated", "var >= 0.5")
            if not hood:                                  # rambut panjang sebahu (siswi tanpa kerudung)
                h = objs[f"{pre}_Hair"]
                back = dup_mesh(h, f"{pre}_HairLong", c, 1.04, 1.0, hair)
                bpy.context.view_layer.update()
                mw = back.matrix_world.copy(); inv = mw.inverted()
                for v in back.data.vertices:
                    w = mw @ v.co
                    if w.y > -0.02 and w.z < 1.03:          # bagian belakang/samping bawah ditarik ke bahu
                        w.z -= (1.03 - w.z) * 1.6
                        v.co = inv @ w
        if hood:
            kerudung(pre, c, objs, kerud)
        if pre == "STU00":
            h = objs[f"{pre}_Hair"]
            cl = C.prim("cube", f"{pre}_HairClip", c, size=1, location=(0.07, -0.05, 1.1))
            cl.scale = (0.035, 0.012, 0.012); C.apply_scale(cl); C.assign(cl, clip)
            mw = cl.matrix_world.copy(); cl.parent = h.parent; cl.parent_type = "BONE"; cl.parent_bone = "head"; cl.matrix_world = mw
        root.scale = (SCALE,) * 3
        root["height_m"] = round(1.15 * SCALE, 2)
        root["role"] = note
        root["source"] = "Salinan ketindihan/assets/CHR_kid.blend (seragam SMP); rig/kontrol wajah/anchor tidak diubah"
        root.location.x = (int(pre[3:]) - 4) * 0.7
        print("STU", pre, sex, "kerudung" if hood else "-", note)
    C.stats(top)
    C.save(A / "CHR_students.blend")


def build_teacher():
    C.reset()
    c = append_collection(KT / "CHR_parent.blend", "CHR_parent")
    c.name = "CHR_teacher"
    khaki = C.principled("MAT_Tch_Khaki", (0.55, 0.45, 0.28), 0.8)
    brown = C.principled("MAT_Tch_Pants", (0.18, 0.12, 0.08), 0.85)
    hood = C.principled("MAT_Tch_Kerudung", (0.08, 0.12, 0.3), 0.9)
    objs = {}
    for o in list(c.all_objects):
        n = clean(o.name).replace("PAR_", "TCH_", 1).replace("ANCHOR_Par", "ANCHOR_Tch", 1)
        o.name = n; objs[n] = o
        if o.type == "MESH":
            for s in o.material_slots:
                mn = clean(s.material.name) if s.material else ""
                if mn == "MAT_Par_Top":
                    s.material = khaki
                elif mn == "MAT_Par_Pants":
                    s.material = brown
    head = objs.get("TCH_Head")
    if head:
        k = dup_mesh(head, "TCH_Kerudung", c, 1.12, 1.1, hood)
        open_face(k, None, 0.068, 0.085)
        k.modifiers.new("Solid", "SOLIDIFY").thickness = 0.006
        bpy.context.view_layer.update()
        neck_z = objs["TCH_Neck"].matrix_world.translation.z
        cape = C.prim("cone", "TCH_KerudungCape", c, vertices=32, radius1=0.22, radius2=0.08, depth=0.2, location=(0, 0, neck_z - 0.07))
        cape.data.materials.append(hood)
        mw = cape.matrix_world.copy(); cape.parent = objs["TCH_Rig"]; cape.parent_type = "BONE"; cape.parent_bone = "spine"; cape.matrix_world = mw
        for n, o in objs.items():
            if n.startswith(("TCH_Hair", "TCH_Bun", "TCH_Ear")) and o.type == "MESH":
                o.hide_render = True; o.hide_viewport = True
    r = objs["TCH_Root"]
    r["role"] = "guru kelas (wali kelas); seragam khaki"
    r["source"] = "Salinan ketindihan/assets/CHR_parent.blend; rig/anchor tidak diubah"
    print("TCH meshes", sorted(n for n, o in objs.items() if o.type == "MESH"))
    C.stats(c)
    C.save(A / "CHR_teacher.blend")


build_students()
build_teacher()
