"""Hero props for begadang-subuh -> assets/props_begadang.blend (Blender 5.2+, Eevee, 60 fps).

Run: blender -b --python scripts/build_props.py

JAKET_Root   hoodie draped over the gaming-chair back. Place JAKET_Root at SET ANCHOR_ChairBack (top centre of the
             backrest). Hood sits on the headrest, opening toward +Y (the desk), so from the bed (-Y side) the viewer
             sees a round "head" + shoulders = someone sitting with their back to you. No face, no eyes (no jumpscare).
             Controls: JAKET_Hood_Pivot (tilt the "head"), JAKET_SleeveL/R_Pivot (arm hang) -> used for "jaketnya kayak
             pindah posisi" in S10.
HEADSET_Root over-ear headset with mic boom + purple LED ring. HEADSET_Glow is an emissive ring the shot builder can
             pulse when Jule's voice comes through (S12).
PHONE_Root   72x150 mm phone. Screen = 1:1 UV plane with OLED anti-glare shader; image node named "SCREEN" (swap
             assets/tex/ui_*.png per shot). PHONE_Glow (point, camera-invisible) + PHONE_Torch (spot, hidden).
Each root carries qa_size / qa_zc for scripts/render_qa_assets.py -- props.
"""
import math
import pathlib
import sys

import bpy

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bs_clay as C  # noqa: E402

R = math.radians
TEX = C.TEX_DIR


def oled_mat(name, img):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0, 0, 0, 1)
    bsdf.inputs["Roughness"].default_value = 0.25
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.02
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.0
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.name = tex.label = "SCREEN"
    tex.image = bpy.data.images.load(str(TEX / img), check_existing=True)
    tex.interpolation = "Cubic"
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = 1.6
    return mat


def _bulge(obj, fn):
    """Deform mesh verts in place: fn(co) -> new co (local)."""
    for v in obj.data.vertices:
        v.co = fn(v.co.copy())


def build_jaket(col, x):
    """Hoodie (maroon knit) draped on the chair back. At night it reads as a seated figure (round hood = head,
    shoulders, arms hanging); under any light it must read instantly as a JACKET: pointed hood with lining + rim,
    drawstrings with aglets, ribbed cuffs/hem, sleeve wrinkles, zipper, back print, chair back visible below."""
    root = C.empty("JAKET_Root", (x, 0, 0), None, col, size=0.15)
    root["qa_size"], root["qa_zc"] = 0.55, -0.1
    m_hood = C.make_clay_mat("JK_Fabric", (0.17, 0.022, 0.03), roughness=0.95, sss_weight=0.0, bump_strength=0.16)
    m_rib = C.make_clay_mat("JK_Rib", (0.11, 0.015, 0.02), roughness=0.95, sss_weight=0.0, bump_strength=0.25)
    m_in = C.make_clay_mat("JK_Lining", (0.42, 0.40, 0.38), roughness=0.95, sss_weight=0.0, bump_strength=0.1)
    m_str = C.make_clay_mat("JK_String", (0.88, 0.86, 0.8), roughness=0.7, sss_weight=0.0)
    m_met = C.make_glossy_mat("JK_Metal", (0.7, 0.7, 0.72), 0.25)
    m_print = C.make_clay_mat("JK_Print", (0.85, 0.72, 0.45), roughness=0.8, sss_weight=0.0)
    # hood ("head"): sits on the headrest, opening faces +Y (desk); back of the hood pulled into a soft point
    hood = C.empty("JAKET_Hood_Pivot", (0, -0.01, 0.06), root, col, size=0.06)
    h = C.shell_from_ellipsoid("JAKET_Hood", (0, 0, 0.11), (0.13, 0.13, 0.15),
                               lambda vx, vy, vz: not (vy > 0.04 and vz > -0.01 and abs(vx) < 0.095),
                               0.02, m_hood, hood, col, subsurf=2)

    def peak(co):
        fy = max(0.0, -co.y / 0.13)
        fz = max(0.0, (co.z - 0.11) / 0.15)
        co.y -= 0.055 * (fy ** 2) * (fz ** 1.5)
        co.z += 0.03 * (fy ** 2) * (fz ** 2)
        co.x *= 1.0 - 0.12 * fz * fy           # slightly narrower at the peak
        return co
    _bulge(h, peak)
    C.sphere("JAKET_HoodInner", (0, 0.02, 0.10), (0.105, 0.085, 0.115), m_in, hood, col, subsurf=1)
    # rim of the hood opening (thick folded edge, reads in side light)
    rim = C.torus("JAKET_HoodRim", (0, 0.075, 0.095), (R(90), 0, 0), 0.105, 0.017, m_hood, hood, col)
    rim.scale = (0.92, 1.25, 1.0)
    # shoulders: wider than the chair back so the silhouette reads as a torso
    C.capsule("JAKET_Shoulders", (0, -0.03, 0.0), (0, R(90), 0), 0.08, 0.5, m_hood, root, col, subsurf=2)
    # back panel hanging over the backrest (toward -Y / the bed), slightly bellied
    bk = C.box("JAKET_Back", (0, -0.078, -0.24), (0.48, 0.06, 0.5), m_hood, col, root, bevel=0.03)
    C.add_subsurf(bk, 2)
    C.box("JAKET_Hem", (0, -0.082, -0.5), (0.5, 0.075, 0.06), m_rib, col, root, bevel=0.02)
    for i in range(11):  # rib lines on the hem
        C.box(f"JAKET_HemRib.{i}", (-0.225 + i * 0.045, -0.121, -0.5), (0.008, 0.004, 0.05), m_rib, col, root,
              bevel=0.002)
    # back print: simple crossed-controller badge + "GG" (no brand)
    C.cylinder("JAKET_PrintDisc", (0.0, -0.109, -0.17), (R(90), 0, 0), 0.07, 0.004, m_print, root, col)
    C.cylinder("JAKET_PrintInner", (0.0, -0.112, -0.17), (R(90), 0, 0), 0.058, 0.003, m_rib, root, col)
    C.text_obj("JAKET_PrintText", "GG", (0.0, -0.115, -0.175), (R(90), 0, 0), 0.07, m_print, col, root,
               extrude=0.002)
    # front: zipper line + kangaroo pocket edge (seen in the side orbit)
    C.box("JAKET_Zip", (0, 0.035, -0.22), (0.012, 0.006, 0.42), m_met, col, root, bevel=0.002)
    # sleeves hang down the sides like resting arms, with wrinkle rings and ribbed cuffs
    for side, sx in (("L", 1), ("R", -1)):
        pv = C.empty(f"JAKET_Sleeve{side}_Pivot", (sx * 0.27, -0.04, 0.0), root, col, size=0.05)
        pv.rotation_euler = (R(4), sx * R(-6), 0)
        C.capsule(f"JAKET_Sleeve{side}", (0, 0, -0.22), (0, 0, 0), 0.06, 0.44, m_hood, pv, col, subsurf=2)
        for j, (z, tilt) in enumerate(((-0.16, 12), (-0.31, -10))):
            w = C.torus(f"JAKET_Wrinkle{side}.{j}", (0, 0, z), (R(tilt), R(tilt * 0.5), 0), 0.05, 0.013,
                        m_hood, pv, col, maj_seg=32, min_seg=8)
            w.scale = (1.0, 0.95, 0.7)
        C.cylinder(f"JAKET_Cuff{side}", (0, 0, -0.45), (0, 0, 0), 0.056, 0.06, m_rib, pv, col)
        for k in range(10):
            a = k / 10 * 2 * math.pi
            C.box(f"JAKET_CuffRib{side}.{k}", (math.cos(a) * 0.057, math.sin(a) * 0.057, -0.45), (0.006, 0.006, 0.055),
                  m_rib, col, pv, bevel=0.002, rot=(0, 0, a))
    # drawstrings fall in front of the hood (desk side) and one swings over the shoulder, with metal aglets
    for nm, loc, rot, ln in (("L", (0.045, 0.09, -0.05), (R(8), 0, 0), 0.2),
                             ("R", (-0.16, -0.10, -0.06), (R(-10), 0, R(10)), 0.17)):
        s = C.capsule(f"JAKET_String{nm}", loc, rot, 0.0065, ln, m_str, root, col, subsurf=0)
        C.cylinder(f"JAKET_Aglet{nm}", (0, 0, -ln / 2 - 0.012), (0, 0, 0), 0.008, 0.025, m_met, s, col)
    return root


def build_headset(col, x):
    root = C.empty("HEADSET_Root", (x, 0, 0.1), None, col, size=0.08)
    root["qa_size"], root["qa_zc"] = 0.18, 0.0
    m_b = C.make_clay_mat("HS_Black", (0.05, 0.05, 0.06), roughness=0.5, sss_weight=0.0)
    m_pad = C.make_clay_mat("HS_Pad", (0.18, 0.18, 0.2), roughness=0.9, sss_weight=0.0)
    m_glow = C.make_emit_mat("HS_Glow", (0.6, 0.2, 1.0), strength=5.0)
    band = C.torus("HEADSET_Band", (0, 0, 0.0), (R(90), 0, 0), 0.095, 0.012, m_b, root, col)
    # keep only the upper half of the band
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(band.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < -0.02], context="VERTS")
    bm.to_mesh(band.data)
    bm.free()
    for side, sx in (("L", 1), ("R", -1)):
        C.cylinder(f"HEADSET_Cup{side}", (sx * 0.1, 0, -0.03), (0, R(90), 0), 0.05, 0.035, m_b, root, col, bevel=0.01)
        C.cylinder(f"HEADSET_Pad{side}", (sx * 0.08, 0, -0.03), (0, R(90), 0), 0.045, 0.02, m_pad, root, col, bevel=0.008)
        g = C.torus(f"HEADSET_Glow{side}", (sx * 0.119, 0, -0.03), (0, R(90), 0), 0.035, 0.004, m_glow, root, col)
        g["fx"] = "glow"
    C.capsule("HEADSET_Mic", (0.12, -0.06, -0.07), (R(60), 0, R(-15)), 0.006, 0.13, m_b, root, col, subsurf=0)
    C.sphere("HEADSET_MicTip", (0.125, -0.115, -0.1), (0.012, 0.012, 0.012), m_pad, root, col, subsurf=1)
    return root


def build_phone(col, x):
    root = C.empty("PHONE_Root", (x, 0, 0.1), None, col, size=0.05)
    root["qa_size"], root["qa_zc"] = 0.12, 0.0
    m_frame = C.make_clay_mat("PH_Frame", (0.55, 0.58, 0.64), roughness=0.35, sss_weight=0.0)
    m_back = C.make_clay_mat("PH_Back", (0.12, 0.16, 0.30), roughness=0.4, sss_weight=0.0)
    m_lens = C.make_glossy_mat("PH_Lens", (0.02, 0.02, 0.02), 0.1)
    # phone lies in local XZ (screen faces -Y), long axis = Z, like a phone held up toward a -Y camera
    C.box("PHONE_Body", (0, 0, 0), (0.072, 0.009, 0.150), m_frame, col, root, bevel=0.004)
    C.box("PHONE_BackPlate", (0, 0.0046, 0), (0.068, 0.001, 0.146), m_back, col, root, bevel=0.002)
    scr = C.plane("PHONE_Screen", (0, -0.0047, 0), (0.066, 0.140), oled_mat("PH_Screen", "ui_alarm.png"), col, root,
                  rot=(R(90), 0, 0))
    C.cylinder("PHONE_Lens", (0.022, 0.0055, 0.058), (R(90), 0, 0), 0.007, 0.003, m_lens, root, col)
    C.empty("PHONE_TorchPoint", (0.022, 0.006, 0.045), root, col, size=0.01)
    # glow / torch lights (camera-invisible, hidden by default except glow)
    gl = bpy.data.lights.new("PHONE_Glow", "POINT")
    gl.energy = 2.5
    gl.color = (0.7, 0.8, 1.0)
    gl.shadow_soft_size = 0.05
    glo = bpy.data.objects.new("PHONE_Glow", gl)
    glo.location = (0, -0.12, 0)
    glo.parent = root
    glo.visible_camera = False
    glo.visible_glossy = False
    col.objects.link(glo)
    tl = bpy.data.lights.new("PHONE_Torch", "SPOT")
    tl.energy = 60
    tl.spot_size = R(45)
    tl.spot_blend = 0.6
    tl.color = (1.0, 0.97, 0.9)
    tlo = bpy.data.objects.new("PHONE_Torch", tl)
    tlo.location = (0.022, 0.01, 0.045)
    tlo.rotation_euler = (R(-90), 0, 0)   # spot points -Z by default -> rotate to +Y (out of the back)
    tlo.parent = root
    tlo.hide_render = True
    tlo.visible_camera = False
    col.objects.link(tlo)
    for ob in root.children_recursive:
        if ob.type == "MESH":
            ob.visible_shadow = ob.name != "PHONE_Screen"
    return root


def main():
    C.clear_scene()
    col = bpy.data.collections.new("PROPS_begadang")
    bpy.context.scene.collection.children.link(col)
    build_jaket(col, 0.0)
    build_headset(col, 1.0)
    build_phone(col, 1.8)
    C.save_blend(C.ASSETS_DIR / "props_begadang.blend")


if __name__ == "__main__":
    main()
