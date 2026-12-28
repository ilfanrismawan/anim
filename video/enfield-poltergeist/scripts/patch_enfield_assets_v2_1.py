import bpy
import math
import os

# ==============================================================================
# HOTFIX V2.1 ASET: PERBAIKAN SILUET JANET (DUDUK & MELAYANG MENYATU UTUH)
# ==============================================================================
BASE_DIR = r"D:\Anim\video\enfield-poltergeist"
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
os.makedirs(ASSETS_DIR, exist_ok=True)


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    for engine in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            scene.render.engine = engine
            break
        except Exception:
            pass


def get_or_create_collection(name):
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col


def link_to_col(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def make_pbr_mat(name, base_color, roughness=0.85, bump_strength=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    if bump_strength > 0.0:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = 30.0
        ns.inputs["Detail"].default_value = 6.0
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump_strength
        bp.inputs["Distance"].default_value = 0.008
        nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
        nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def add_sphere(name, radius, loc, col, mat, scale=(1, 1, 1), rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=radius, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    obj.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    link_to_col(obj, col)
    return obj


def add_cyl(name, radius, depth, loc, col, mat, rot=(0, 0, 0), verts=24):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    link_to_col(obj, col)
    return obj


def add_cone(name, r1, r2, depth, loc, col, mat, rot=(0, 0, 0), verts=28):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=depth, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    link_to_col(obj, col)
    return obj


def add_capsule_limb(name, p1, p2, r_start, r_end, col, mat):
    """Membuat segmen lengan/kaki yang menyatu tepat dari titik p1 ke p2 + bola sendi."""
    from mathutils import Vector
    v1 = Vector(p1)
    v2 = Vector(p2)
    diff = v2 - v1
    length = diff.length
    mid = (v1 + v2) * 0.5
    quat = diff.normalized().to_track_quat('Z', 'Y')
    rot = quat.to_euler()

    seg = add_cone(name, r_start, r_end, length, mid, col, mat, rot=rot, verts=20)
    j1 = add_sphere(f"{name}_J1", r_start, p1, col, mat)
    j2 = add_sphere(f"{name}_J2", r_end, p2, col, mat)
    return [seg, j1, j2]


def build_silhouette_girl_sitting(col):
    """Siluet Janet duduk menunduk/kaku (proporsi anatomi utuh & kain gelap moody)."""
    skin = make_pbr_mat("Mat_Girl_SkinMoody", (0.34, 0.27, 0.24), roughness=0.72)
    hair = make_pbr_mat("Mat_Girl_HairDark", (0.04, 0.03, 0.025), roughness=0.85)
    gown = make_pbr_mat("Mat_Girl_GownMoody", (0.28, 0.30, 0.34), roughness=0.94, bump_strength=0.12)
    objs = []

    # Pinggul duduk tepat di Z=0.47 (dudukan kursi di Z=0.46)
    # Badan gaun tidur menerus dari pinggul ke bahu
    objs.append(add_cone("Girl_TorsoGown", 0.145, 0.120, 0.50, (0, 0.02, 0.72), col, gown))
    objs.append(add_sphere("Girl_Shoulders", 0.11, (0, 0.02, 0.96), col, gown, scale=(1.45, 0.72, 0.62)))

    # Leher & Kepala sedikit menunduk seram (-Y adalah arah wajah)
    objs.append(add_cyl("Girl_Neck", 0.038, 0.12, (0, 0.0, 1.04), col, skin))
    objs.append(add_sphere("Girl_Head", 0.092, (0, -0.02, 1.15), col, skin, scale=(0.88, 0.98, 1.12), rot=(math.radians(14), 0, 0)))

    # Rambut panjang jatuh melewati bahu menyatu di belakang kepala
    objs.append(add_sphere("Girl_HairCap", 0.100, (0, 0.005, 1.17), col, hair, scale=(0.94, 1.04, 1.06)))
    objs.append(add_cone("Girl_HairBack", 0.135, 0.098, 0.34, (0, 0.065, 0.98), col, hair, rot=(math.radians(8), 0, 0)))
    objs.append(add_sphere("Girl_HairSideL", 0.052, (-0.088, 0.01, 1.06), col, hair, scale=(0.65, 1.0, 2.2)))
    objs.append(add_sphere("Girl_HairSideR", 0.052, (0.088, 0.01, 1.06), col, hair, scale=(0.65, 1.0, 2.2)))

    # Rok pangkuan menyambung halus dari pinggul ke lutut
    objs.append(add_cone("Girl_LapSkirt", 0.155, 0.135, 0.34, (0, -0.14, 0.52), col, gown, rot=(math.radians(82), 0, 0)))
    objs.append(add_sphere("Girl_HipJoin", 0.148, (0, 0.01, 0.50), col, gown, scale=(1.05, 0.95, 0.75)))
    objs.append(add_cone("Girl_SkirtDrop", 0.165, 0.135, 0.30, (0, -0.27, 0.37), col, gown, rot=(math.radians(-10), 0, 0)))

    # Kedua kaki bawah & kaki menyentuh lantai
    objs.extend(add_capsule_limb("Girl_LegL", (-0.065, -0.27, 0.30), (-0.075, -0.30, 0.04), 0.036, 0.026, col, skin))
    objs.extend(add_capsule_limb("Girl_LegR", (0.065, -0.27, 0.30), (0.075, -0.30, 0.04), 0.036, 0.026, col, skin))

    # Kedua lengan menyatu dari bahu turun ke pangkuan
    objs.extend(add_capsule_limb("Girl_UpperArmL", (-0.145, 0.02, 0.95), (-0.165, -0.05, 0.70), 0.040, 0.032, col, gown))
    objs.extend(add_capsule_limb("Girl_ForeArmL",  (-0.165, -0.05, 0.70), (-0.085, -0.20, 0.58), 0.030, 0.022, col, skin))
    objs.extend(add_capsule_limb("Girl_UpperArmR", (0.145, 0.02, 0.95),  (0.165, -0.05, 0.70),  0.040, 0.032, col, gown))
    objs.extend(add_capsule_limb("Girl_ForeArmR",  (0.165, -0.05, 0.70),  (0.085, -0.20, 0.58),  0.030, 0.022, col, skin))

    root = bpy.data.objects.new("ASSET_GirlSitting", None)
    col.objects.link(root)
    for o in objs:
        o.parent = root
    return root


def build_silhouette_girl_levitating(col):
    """Siluet Janet melayang (dibangun tegak 100% menyatu lalu dimiringkan satu kesatuan)."""
    skin = make_pbr_mat("Mat_GirlLev_Skin", (0.36, 0.29, 0.25), roughness=0.72)
    hair = make_pbr_mat("Mat_GirlLev_Hair", (0.04, 0.03, 0.025), roughness=0.85)
    gown = make_pbr_mat("Mat_GirlLev_Gown", (0.34, 0.37, 0.42), roughness=0.92, bump_strength=0.12)
    objs = []

    # Bangun seluruh tubuh secara tegak (Z=0 kaki -> Z=1.35 kepala) agar semua sendi tersambung sempurna
    # Gaun tidur panjang satu kesatuan utuh (Z=0.30..1.04)
    objs.append(add_cone("Lev_GownBody", 0.195, 0.115, 0.76, (0, 0, 0.67), col, gown))
    objs.append(add_sphere("Lev_Shoulders", 0.11, (0, 0, 1.03), col, gown, scale=(1.45, 0.72, 0.60)))
    objs.append(add_cyl("Lev_Neck", 0.036, 0.11, (0, 0, 1.11), col, skin))
    objs.append(add_sphere("Lev_Head", 0.092, (0, 0.01, 1.22), col, skin, scale=(0.88, 0.98, 1.12)))

    # Rambut jatuh tergerai mengikuti gravitasi saat tubuh melayang
    objs.append(add_sphere("Lev_HairCap", 0.100, (0, 0.025, 1.23), col, hair, scale=(0.95, 1.05, 1.05)))
    objs.append(add_cone("Lev_HairFlow", 0.135, 0.095, 0.32, (0, 0.10, 1.12), col, hair, rot=(math.radians(32), 0, 0)))

    # Kedua lengan terbentang natural dari sendi bahu
    objs.extend(add_capsule_limb("Lev_UpArmL", (-0.145, 0.0, 1.02), (-0.28, -0.06, 0.84), 0.040, 0.032, col, gown))
    objs.extend(add_capsule_limb("Lev_LoArmL", (-0.28, -0.06, 0.84), (-0.36, -0.14, 0.66), 0.028, 0.020, col, skin))
    objs.extend(add_capsule_limb("Lev_UpArmR", (0.145, 0.0, 1.02),  (0.28, -0.04, 0.90),  0.040, 0.032, col, gown))
    objs.extend(add_capsule_limb("Lev_LoArmR", (0.28, -0.04, 0.90),  (0.38, -0.10, 0.76),  0.028, 0.020, col, skin))

    # Kedua kaki muncul dari bawah gaun sedikit menekuk asimetris (pose foto Daily Mirror)
    objs.extend(add_capsule_limb("Lev_ThighL", (-0.065, 0.0, 0.42), (-0.085, -0.05, 0.20), 0.044, 0.034, col, skin))
    objs.extend(add_capsule_limb("Lev_ShinL",  (-0.085, -0.05, 0.20), (-0.10, 0.04, -0.02), 0.032, 0.022, col, skin))
    objs.extend(add_capsule_limb("Lev_ThighR", (0.065, 0.0, 0.42),  (0.085, -0.08, 0.22),  0.044, 0.034, col, skin))
    objs.extend(add_capsule_limb("Lev_ShinR",  (0.085, -0.08, 0.22), (0.11, -0.02, 0.02),  0.032, 0.022, col, skin))

    # Inner rig yang dimiringkan sebagai SATU KESATUAN (mengambang melintang di atas ranjang pada Z~1.05)
    body_pivot = bpy.data.objects.new("GirlLev_BodyRig", None)
    body_pivot.location = (0.0, 0.0, 0.68)
    col.objects.link(body_pivot)
    for o in objs:
        o.location.z -= 0.68
        o.parent = body_pivot

    # Miringkan tubuh melayang secara utuh (kepala di sisi kiri-atas, kaki di sisi kanan-bawah)
    body_pivot.location = (0.0, 0.0, 1.12)
    body_pivot.rotation_euler = (math.radians(-14), math.radians(-68), math.radians(-12))

    root = bpy.data.objects.new("ASSET_GirlLevitating", None)
    col.objects.link(root)
    body_pivot.parent = root
    return root


def main():
    for name, fn in (
        ("silhouette_girl_sitting", build_silhouette_girl_sitting),
        ("silhouette_girl_levitating", build_silhouette_girl_levitating),
    ):
        reset_scene()
        col = get_or_create_collection(name)
        fn(col)
        out_path = os.path.join(ASSETS_DIR, f"{name}.blend")
        bpy.ops.wm.save_as_mainfile(filepath=out_path)
        print(f"[OK] Patched V2.1 Asset: {out_path}")


if __name__ == "__main__":
    main()
