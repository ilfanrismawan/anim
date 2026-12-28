"""QC v3 patch untuk shot merinding (2 Des 2026).

Pakai:  blender -b shot_SXX.blend --python patch_qc_v3.py -- SXX
Hanya mengubah isi scene (karakter, prop, lampu, kamera). Setting render final
(Eevee, 1080x1920@100%, 60 fps, 24 sample) dan jumlah frame TIDAK diubah.

Perbaikan:
- Karakter Gufron diseragamkan di semua shot: satu set warna Clay (rambut cokelat tua,
  kulit hangat, kaos biru), hairline dinaikkan supaya dahi + alis + mata tidak tertutup
  rambut, alis kecil di semua shot berwajah, leher Clay melebur ke kepala/badan.
- S02: hairline + keringat dipindah ke pelipis (tidak lagi terbaca sebagai mata ketiga).
- S07: gelas dipegang tangan Clay, diangkat ke depan bibir (tidak menembus dagu), uap ikut gelas.
- S12: sosok bayangan diberi rim cahaya dingin + tepi fresnel, tidak membesar memenuhi frame.
- S13: warna lampu kejut frame awal dikunci hangat (bukan merah/ungu).
- S14: orbit kamera digeser ke 3/4 depan, lensa lebih lebar: kepala kucing selalu di frame.
"""
import bpy
import bmesh
import math
import sys

SHOT = sys.argv[sys.argv.index("--") + 1].upper() if "--" in sys.argv else ""

# ---------- canonical Gufron materials ----------
CANON = {
    "Mat_GufronSkin":   dict(color=(0.72, 0.47, 0.34), rough=0.66, sss=0.20),
    "Mat_GufronHair":   dict(color=(0.085, 0.050, 0.032), rough=0.62, sss=0.0),
    "Mat_GufronShirt":  dict(color=(0.045, 0.14, 0.42), rough=0.80, sss=0.04),
    "Mat_GufronCollar": dict(color=(0.030, 0.085, 0.27), rough=0.78, sss=0.04),
    "Mat_EyeWhite":     dict(color=(0.94, 0.94, 0.92), rough=0.12, sss=0.05),
    "Mat_EyePupil":     dict(color=(0.02, 0.02, 0.02), rough=0.06, sss=0.0),
    "Mat_MouthDark":    dict(color=(0.20, 0.06, 0.06), rough=0.45, sss=0.0),
    "Mat_SmileMouth":   dict(color=(0.20, 0.06, 0.06), rough=0.45, sss=0.0),
}


def bsdf_of(mat):
    if not mat or not mat.node_tree:
        return None
    for n in mat.node_tree.nodes:
        if n.type == "BSDF_PRINCIPLED":
            return n
    return None


def make_clay_mat(name, color, roughness=0.68, sss=0.16, bump_str=0.08):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Specular IOR Level"].default_value = 0.20
    bsdf.inputs["Subsurface Weight"].default_value = sss
    bsdf.inputs["Subsurface Scale"].default_value = 0.03
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 24.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_str
    bump.inputs["Distance"].default_value = 0.006
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def unify_materials():
    for name, spec in CANON.items():
        mat = bpy.data.materials.get(name)
        b = bsdf_of(mat)
        if not b:
            continue
        b.inputs["Base Color"].default_value = (*spec["color"], 1.0)
        b.inputs["Roughness"].default_value = spec["rough"]
        if "Subsurface Weight" in b.inputs:
            b.inputs["Subsurface Weight"].default_value = spec["sss"]


def obj(name):
    return bpy.data.objects.get(name)


def reparent_like(o, ref):
    o.parent = ref.parent
    o.matrix_parent_inverse = ref.matrix_parent_inverse.copy()


# ---------- head: hairline + brows ----------
def fix_hair_and_brows(brow_dz=0.0, brow_tilt=0.0):
    head, cap = obj("Gufron_Head"), obj("Gufron_HairCap")
    if not head or not cap:
        return False
    hx, hy, hz = head.location
    # Hair cap higher & further back: forehead, brows and eyes stay on clear skin.
    # Tilted cap: front edge lifts above the brows, back edge drops to the nape (no bald crown).
    cap.location = (hx, hy - 0.035, hz + 0.085)
    cap.scale = (0.985, 1.03, 0.92)
    cap.rotation_euler = (math.radians(18.0), 0.0, 0.0)

    # Back hair volume: covers the crown/back of skull down to the nape, stays behind the ears.
    back = obj("Gufron_HairBack")
    if back is None:
        me = bpy.data.meshes.new("Gufron_HairBack")
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=20, radius=1.0)
        bm.to_mesh(me)
        bm.free()
        for p in me.polygons:
            p.use_smooth = True
        me.materials.append(bpy.data.materials["Mat_GufronHair"])
        back = bpy.data.objects.new("Gufron_HairBack", me)
        for c in cap.users_collection:
            c.objects.link(back)
        reparent_like(back, cap)
    back.location = (hx, hy - 0.050, hz - 0.010)
    back.scale = (0.150, 0.118, 0.145)

    eye = obj("Gufron_EyeW_L")
    if not eye:  # back-only shots (S01) need no brows
        return True
    mat_hair = bpy.data.materials["Mat_GufronHair"]
    fwd = eye.location.y - hy  # +0.135 for face +Y
    for side, dx, sign in (("L", -0.055, 1), ("R", 0.055, -1)):
        b = obj(f"Gufron_Brow_{side}")
        if b is None:
            me = bpy.data.meshes.new(f"Gufron_Brow_{side}")
            bm = bmesh.new()
            bmesh.ops.create_cube(bm, size=1.0)
            bmesh.ops.scale(bm, vec=(0.044, 0.013, 0.011), verts=bm.verts)
            bm.to_mesh(me)
            bm.free()
            b = bpy.data.objects.new(f"Gufron_Brow_{side}", me)
            for c in head.users_collection:
                c.objects.link(b)
            mod = b.modifiers.new("Bevel", "BEVEL")
            mod.width = 0.004
            mod.segments = 2
            for p in me.polygons:
                p.use_smooth = True
            me.materials.append(mat_hair)
            reparent_like(b, head)
            b.rotation_euler = (0.0, math.radians(brow_tilt * sign), 0.0)
        b.location = (hx + dx, hy + fwd + 0.006, hz + 0.063 + brow_dz)
    return True


def fix_s02_brows_fcurves():
    # S02 brows were keyed only on rotation; location set above is static. Nothing else.
    pass


# ---------- neck: Clay fillet into head and torso ----------
NECK_PROFILE = [  # (z world-ish, radius) relative to the original neck (r 0.072, center z 1.49)
    (1.385, 0.096), (1.405, 0.084), (1.43, 0.075), (1.46, 0.072), (1.50, 0.072),
    (1.52, 0.075), (1.535, 0.083), (1.55, 0.095), (1.57, 0.110), (1.59, 0.120),
]


def fix_neck():
    neck = obj("Gufron_Neck")
    if not neck:
        return
    cz = neck.location.z
    me = neck.data
    bm = bmesh.new()
    seg = 40
    rings = []
    for z, r in NECK_PROFILE:
        ring = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            ring.append(bm.verts.new((r * math.cos(a), r * math.sin(a), z - cz)))
        rings.append(ring)
    for r0, r1 in zip(rings[:-1], rings[1:]):
        for i in range(seg):
            j = (i + 1) % seg
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.update()


# ---------- per shot ----------
def keys_clear(o, path):
    ad = o.animation_data
    if ad and ad.action:
        for fc in list(_fcurves(ad)):
            if fc.data_path == path:
                _remove_fc(ad, fc)


def _fcurves(ad):
    act = ad.action
    if hasattr(act, "fcurves") and len(getattr(act, "fcurves", [])) > 0:
        return list(act.fcurves)
    out = []
    for layer in getattr(act, "layers", []):
        for strip in layer.strips:
            for cb in strip.channelbags:
                out.extend(cb.fcurves)
    return out


def _remove_fc(ad, fc):
    act = ad.action
    try:
        act.fcurves.remove(fc)
        return
    except Exception:
        pass
    for layer in getattr(act, "layers", []):
        for strip in layer.strips:
            for cb in strip.channelbags:
                if fc in list(cb.fcurves):
                    cb.fcurves.remove(fc)
                    return


def patch_s02():
    sweat = obj("Gufron_SweatDrop")
    head = obj("Gufron_Head")
    if sweat and head:
        hx, hy, hz = head.location
        keys_clear(sweat, "location")
        sweat.scale = (0.60, 0.60, 1.30)
        # Right temple, behind the eye line, sliding down to the cheek side.
        sweat.location = (hx + 0.140, hy + 0.060, hz - 0.005)
        sweat.keyframe_insert("location", frame=1)
        sweat.location = (hx + 0.128, hy + 0.070, hz - 0.070)
        sweat.keyframe_insert("location", frame=126)
    add_kicker("Gufron_Head", 6.0, up=0.30, frame=300)


def patch_s07():
    piv, mug = obj("Mug_Pivot"), obj("Coffee_Mug")
    if not piv or not mug:
        return
    N = 183
    keys_clear(piv, "location")
    keys_clear(piv, "rotation_euler")
    rest = (0.15, 3.76, 1.40)
    sip = (0.03, 3.775, 1.565)
    for fr, loc, rx in ((1, rest, 0.0), (48, sip, 28.0), (104, sip, 30.0), (N, (0.14, 3.77, 1.42), 0.0)):
        piv.location = loc
        piv.rotation_euler = (math.radians(rx), 0.0, 0.0)
        piv.keyframe_insert("location", frame=fr)
        piv.keyframe_insert("rotation_euler", frame=fr)

    # Clay hand holding the mug (same floating-hand style as S17).
    if not obj("Gufron_Hand_R"):
        mat_skin = bpy.data.materials["Mat_GufronSkin"]
        me = bpy.data.meshes.new("Gufron_Hand_R")
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=0.052)
        bm.to_mesh(me)
        bm.free()
        for p in me.polygons:
            p.use_smooth = True
        me.materials.append(mat_skin)
        hand = bpy.data.objects.new("Gufron_Hand_R", me)
        for c in mug.users_collection:
            c.objects.link(hand)
        hand.scale = (0.80, 1.10, 1.15)
        hand.parent = piv
        hand.matrix_parent_inverse = mug.matrix_parent_inverse.copy()
        # mug centre in its parent-inverse space == mug.location
        mx, my, mz = mug.location
        hand.location = (mx + 0.064, my + 0.004, mz - 0.006)
        # thumb on the front of the mug
        me2 = bpy.data.meshes.new("Gufron_Thumb_R")
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=0.020)
        bm.to_mesh(me2)
        bm.free()
        for p in me2.polygons:
            p.use_smooth = True
        me2.materials.append(mat_skin)
        th = bpy.data.objects.new("Gufron_Thumb_R", me2)
        for c in mug.users_collection:
            c.objects.link(th)
        th.scale = (0.9, 0.9, 1.4)
        th.parent = piv
        th.matrix_parent_inverse = mug.matrix_parent_inverse.copy()
        th.location = (mx + 0.036, my + 0.040, mz + 0.012)

    # Steam: smaller wisps from the mug, gone while sipping, back when lowered.
    for i in range(3):
        st = obj(f"Steam_{i+1}")
        if not st:
            continue
        keys_clear(st, "location")
        keys_clear(st, "scale")
        x0 = 0.15 + (i - 1) * 0.012
        for fr, z, s in ((1, 1.48 + i * 0.03, 0.55), (34, 1.60 + i * 0.03, 0.0),
                         (126, 1.47, 0.0), (N, 1.52 + i * 0.03, 0.45)):
            st.location = (x0, 3.77, z)
            st.scale = (s, s, s)
            st.keyframe_insert("location", frame=fr)
            st.keyframe_insert("scale", frame=fr)


def add_fresnel_rim(mat, rim_color=(0.45, 0.55, 0.95), strength=2.2):
    b = bsdf_of(mat)
    nt = mat.node_tree
    if not b or nt.nodes.get("QC_RimEmission"):
        return
    b.inputs["Base Color"].default_value = (0.035, 0.035, 0.045, 1.0)
    b.inputs["Roughness"].default_value = 0.85
    out = [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"][0]
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.30
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.45
    ramp.color_ramp.elements[1].position = 1.0
    em = nt.nodes.new("ShaderNodeEmission")
    em.name = "QC_RimEmission"
    em.inputs["Color"].default_value = (*rim_color, 1.0)
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = strength
    add = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(lw.outputs["Facing"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mul.inputs[0])
    nt.links.new(mul.outputs["Value"], em.inputs["Strength"])
    nt.links.new(b.outputs["BSDF"], add.inputs[0])
    nt.links.new(em.outputs["Emission"], add.inputs[1])
    nt.links.new(add.outputs["Shader"], out.inputs["Surface"])


def aim_at(lo, target_name):
    t = obj(target_name)
    if t:
        c = lo.constraints.new("TRACK_TO")
        c.target = t
        c.track_axis = "TRACK_NEGATIVE_Z"
        c.up_axis = "UP_Y"


def add_kicker(target_name, energy, up=0.30, side=0.0, color=(1.0, 0.80, 0.60), frame=None):
    """Warm soft light near the camera so the back of Gufron's head reads as warm clay skin."""
    sc = bpy.context.scene
    old = obj("QC_Gufron_Kicker")
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    sc.frame_set(frame or (sc.frame_start + sc.frame_end) // 2)
    cpos = sc.camera.matrix_world.translation.copy()
    sc.frame_set(sc.frame_start)
    ld = bpy.data.lights.get("QC_Gufron_Kicker") or bpy.data.lights.new("QC_Gufron_Kicker", "AREA")
    ld.energy = energy
    ld.color = color
    ld.size = 0.6
    lo = bpy.data.objects.new("QC_Gufron_Kicker", ld)
    sc.collection.objects.link(lo)
    lo.location = (cpos.x + side, cpos.y, cpos.z + up)
    aim_at(lo, target_name)


def patch_s01():
    add_kicker("Gufron_Neck", 8.0, up=0.25, side=-0.15)


def patch_s12():
    pred = obj("Predator_Root")
    mat = bpy.data.materials.get("Mat_PredatorShadow")
    if mat:
        add_fresnel_rim(mat)
    if pred:
        N = 235
        keys_clear(pred, "location")
        keys_clear(pred, "scale")
        for fr, loc, s in ((1, (0.0, 6.8, -0.15), 0.85), (N, (0.30, 5.35, 0.0), 1.08)):
            pred.location = loc
            pred.scale = (s, s, s)
            pred.keyframe_insert("location", frame=fr)
            pred.keyframe_insert("scale", frame=fr)
        if not obj("QC_Pred_BackRim"):
            ld = bpy.data.lights.new("QC_Pred_BackRim", "AREA")
            ld.energy = 90.0
            ld.color = (0.55, 0.65, 1.0)
            ld.size = 2.2
            lo = bpy.data.objects.new("QC_Pred_BackRim", ld)
            bpy.context.scene.collection.objects.link(lo)
            lo.parent = pred
            # local to Predator_Root (identity parent inverse): behind the body, above shoulder
            lo.location = (0.0, 0.9, 2.2)
            lo.rotation_euler = (math.radians(-80), 0.0, 0.0)  # emits toward -Y (camera)
    add_kicker("Gufron_Head", 10.0, up=0.35)


def patch_s13():
    for o in bpy.data.objects:
        if o.type != "LIGHT" or not o.data.animation_data:
            continue
        ad = o.data.animation_data
        has_color = any(fc.data_path == "color" for fc in _fcurves(ad))
        if has_color:
            L = o.data
            L.color = (1.0, 0.72, 0.45)
            L.keyframe_insert("color", frame=1)


def patch_s14():
    cam, tgt = obj("S14_Camera"), obj("S14_Camera_Target")
    if not cam or not tgt:
        return
    N = 213
    keys_clear(cam, "location")
    cam.data.lens = 38.0
    for fr, loc in ((1, (2.62, -1.40, 0.50)), (107, (2.50, -1.25, 0.48)), (N, (2.45, -1.12, 0.56))):
        cam.location = loc
        cam.keyframe_insert("location", frame=fr)
    tgt.location = (4.0, -0.05, 0.46)


def patch_s09():
    add_kicker("Gufron_Head", 12.0, up=0.35)


BROW = {"S13": (0.010, 14.0), "S02": (0.0, 0.0)}


def main():
    unify_materials()
    if obj("Gufron_Head"):
        dz, tilt = BROW.get(SHOT, (0.0, 0.0))
        fix_hair_and_brows(dz, tilt)
        fix_neck()
    fn = globals().get(f"patch_{SHOT.lower()}")
    if fn:
        fn()
    bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
    print(f"[QCv3] patched {SHOT}: {bpy.data.filepath}")


main()
