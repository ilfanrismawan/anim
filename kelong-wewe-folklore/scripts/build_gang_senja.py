"""SET_gang_senja: gang kampung Sunda saat sareupna (Blender 5.2, Eevee).
Run: blender -b -P scripts/build_gang_senja.py
Layout: gang runs along +Y from y=0 (camera side) to y=34; path 2.4 m wide centred on x=0.
Houses on both sides (inner wall faces at x=+-2.4), front yards x 1.2..2.4.
Props (aren, pisang, semak) are collection instances of assets/PROP_*.blend (sources untouched).
Control: CTRL_Dusk["dusk"] 0 = awal sareupna (oranye) .. 1 = hampir malam (biru tua).
"""
import math
import random
import sys
import pathlib

import bmesh
import bpy
from mathutils import Vector

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import kw_common as C  # noqa: E402
import kw_mats as M  # noqa: E402

A = C.ASSETS
deg = math.radians
rng = random.Random(21)


def box(name, coll, loc, dims, mat, parent=None, bev=0.0):
    o = C.prim("cube", name, coll, size=1, location=loc)
    o.scale = dims
    C.apply_scale(o)
    C.assign(o, mat)
    if bev:
        C.bevel(o, bev, 2)
    if parent:
        C.keep_parent(o, parent)
    return o


def instance_prop(blend, coll_name, name, coll, loc, rot_z=0.0, scale=1.0, parent=None):
    src = bpy.data.collections.get(coll_name)
    if src is None:
        with bpy.data.libraries.load(str(A / blend), link=False) as (df, dt):
            dt.collections = [coll_name]
        src = bpy.data.collections[coll_name]
    e = bpy.data.objects.new(name, None)
    e.instance_type = "COLLECTION"; e.instance_collection = src
    e.location = loc; e.rotation_euler = (0, 0, rot_z); e.scale = (scale,) * 3
    coll.objects.link(e)
    if parent:
        C.keep_parent(e, parent)
    return e


def roof_tiles(name, color):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt, L = m.node_tree, m.node_tree.links
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick"); br.offset = 0.5
    br.inputs["Scale"].default_value = 1.0; br.inputs["Brick Width"].default_value = 0.25; br.inputs["Row Height"].default_value = 0.18
    br.inputs["Mortar Size"].default_value = 0.012
    br.inputs["Color1"].default_value = (*color, 1); br.inputs["Color2"].default_value = (*(c * 0.8 for c in color), 1)
    br.inputs["Mortar"].default_value = (0.08, 0.03, 0.02, 1)
    L.new(tc.outputs["Object"], br.inputs["Vector"]); L.new(br.outputs["Color"], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.5
    L.new(br.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = 0.75
    m.diffuse_color = (*color, 1)
    return m


def cloth(name, coll, loc, w, h, mat, parent):
    bm = bmesh.new()
    nx, nz = 6, 5
    vs = [[bm.verts.new((0, (i / nx - 0.5) * w, -j / nz * h + 0.03 * math.sin(i * 1.7 + j))) for j in range(nz + 1)] for i in range(nx + 1)]
    for i in range(nx):
        for j in range(nz):
            bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); coll.objects.link(o); me.materials.append(mat)
    o.location = loc; C.keep_parent(o, parent)
    return o


def main():
    sc = C.reset()
    root_c = C.collection("SET_gang_senja")
    cg = C.collection("GANG_Ground", root_c); ch = C.collection("GANG_Houses", root_c)
    cp = C.collection("GANG_Props", root_c); cv = C.collection("GANG_Vegetation", root_c)
    cl = C.collection("GANG_Lights", root_c); ca = C.collection("GANG_Anchors", root_c)
    R = C.empty("SET_gang_senja_Root", root_c, kind="ARROWS", size=1.0)
    R["note"] = "Gang kampung Sunda saat sareupna. +Y = ke ujung gang. Warna kunci untuk efek Purkinje: kaos/jemuran MERAH, pintu BIRU, tanaman HIJAU."

    # ---- materials
    cement = M.painted_wall("MAT_Gang_Cement", (0.55, 0.53, 0.5), rough=0.95)
    dirt = C.principled("MAT_Gang_Dirt", (0.32, 0.25, 0.18), 0.95)
    grass = C.principled("MAT_Gang_Grass", (0.16, 0.3, 0.1), 0.95)
    gutter = C.principled("MAT_Gang_Gutter", (0.12, 0.12, 0.12), 0.6)
    walls = [M.painted_wall(f"MAT_Wall_{i}", c, low, 0.6) for i, (c, low) in enumerate([
        ((0.86, 0.82, 0.7), (0.55, 0.5, 0.42)), ((0.72, 0.8, 0.7), (0.45, 0.5, 0.42)),
        ((0.9, 0.86, 0.78), (0.6, 0.52, 0.45)), ((0.8, 0.74, 0.62), (0.5, 0.44, 0.36))])]
    roof = roof_tiles("MAT_Roof_Genteng", (0.5, 0.2, 0.11))
    wood = M.wood_grain("MAT_Wood_Door", (0.38, 0.22, 0.12))
    blue_door = C.principled("MAT_Door_Blue", (0.08, 0.25, 0.65), 0.5)
    green_door = C.principled("MAT_Door_Green", (0.12, 0.42, 0.22), 0.5)
    frame = C.principled("MAT_Frame_White", (0.85, 0.85, 0.82), 0.6)
    glass_dark = C.principled("MAT_Glass_Dark", (0.03, 0.04, 0.06), 0.15)
    glass_warm = C.principled("MAT_Glass_Warm", (0.9, 0.6, 0.3), 0.3, emit=(1.0, 0.62, 0.3), emit_strength=2.5)
    doorway_warm = C.principled("MAT_Doorway_Warm", (0.9, 0.6, 0.3), 0.5, emit=(1.0, 0.6, 0.28), emit_strength=1.0)
    bamboo = C.principled("MAT_Bamboo", (0.62, 0.52, 0.3), 0.7)
    red = C.principled("MAT_Cloth_Red", (0.75, 0.05, 0.04), 0.8)
    white = C.principled("MAT_Cloth_White", (0.85, 0.85, 0.8), 0.8)
    blue_cloth = C.principled("MAT_Cloth_Blue", (0.1, 0.2, 0.6), 0.8)
    pot = C.principled("MAT_Pot_Terracotta", (0.5, 0.25, 0.14), 0.8)
    plant = C.principled("MAT_Plant_Green", (0.1, 0.38, 0.1), 0.7)
    pole = C.principled("MAT_Pole_Grey", (0.35, 0.36, 0.38), 0.5, metal=0.6)
    bulb = C.principled("MAT_Bulb_Warm", (1, 0.8, 0.5), 0.2, emit=(1.0, 0.72, 0.4), emit_strength=8.0)
    hill = C.principled("MAT_Hill_Far", (0.12, 0.13, 0.2), 0.9)
    for m in (red, blue_door, green_door, blue_cloth, plant):
        m["purkinje_role"] = {"MAT_Cloth_Red": "merah - menggelap duluan", "MAT_Door_Blue": "biru - tetap relatif terang",
                              "MAT_Door_Green": "hijau - tetap relatif terang", "MAT_Cloth_Blue": "biru", "MAT_Plant_Green": "hijau"}[m.name]

    # ---- ground
    box("GANG_Path", cg, (0, 17, -0.05), (2.4, 38, 0.1), cement, R)
    for s in (-1, 1):
        box(f"GANG_Gutter_{s}", cg, (s * 1.3, 17, -0.08), (0.2, 38, 0.06), gutter, R)
        box(f"GANG_Yard_{s}", cg, (s * 1.9, 17, -0.06), (1.0, 38, 0.1), dirt, R)
    box("GANG_FieldFar", cg, (0, 60, -0.1), (260, 160, 0.1), grass, R)
    box("GANG_GroundBehind", cg, (0, 0, -0.12), (260, 120, 0.1), grass, R)
    for i, x in enumerate((-18, -4, 12, 26)):
        h = C.prim("sphere", f"GANG_HillFar_{i}", cg, segments=24, ring_count=12, radius=1, location=(x, 95 + i * 6, -2))
        h.scale = (22, 8, 9 + i * 2); C.assign(h, hill); C.keep_parent(h, R)

    # ---- houses: 4 per side, 5 m wide along Y
    door_specs = {(-1, 0): ("parent", wood), (-1, 1): ("blue", blue_door), (1, 2): ("green", green_door)}
    for side in (-1, 1):
        for k in range(4):
            yc = 2.8 + k * 5.6
            name = f"HOUSE_{'L' if side < 0 else 'R'}{k}"
            hg = C.empty(name, ch, loc=(side * 4.65, yc, 0), parent=R)
            inner = side * 2.4
            depth, wid, hgt = 4.5, 5.0, 2.8
            box(f"{name}_Walls", ch, (side * (2.4 + depth / 2), yc, hgt / 2), (depth, wid, hgt), walls[(k + (side > 0)) % 4], hg)
            box(f"{name}_Plinth", ch, (side * (2.4 + depth / 2), yc, 0.1), (depth + 0.1, wid + 0.1, 0.2), cement, hg)
            # gable roof (ridge along Y)
            bm = bmesh.new(); ov = 0.45; x0, x1 = side * (2.4 - ov), side * (2.4 + depth + ov); zr = hgt + 1.4
            xm = (x0 + x1) / 2; y0, y1 = yc - wid / 2 - 0.3, yc + wid / 2 + 0.3
            v = [bm.verts.new(p) for p in [(x0, y0, hgt - 0.1), (xm, y0, zr), (x1, y0, hgt - 0.1), (x0, y1, hgt - 0.1), (xm, y1, zr), (x1, y1, hgt - 0.1)]]
            bm.faces.new((v[0], v[3], v[4], v[1])); bm.faces.new((v[1], v[4], v[5], v[2]))
            bm.faces.new((v[0], v[1], v[2])); bm.faces.new((v[3], v[5], v[4]))
            me = bpy.data.meshes.new(f"{name}_Roof"); bm.to_mesh(me); bm.free()
            ro = bpy.data.objects.new(f"{name}_Roof", me); ch.objects.link(ro); me.materials.append(roof)
            so = ro.modifiers.new("Thick", "SOLIDIFY"); so.thickness = 0.08; C.keep_parent(ro, hg)
            # door
            kind, dmat = door_specs.get((side, k), ("wood", wood))
            dy = yc - 1.2
            box(f"{name}_DoorFrame", ch, (inner - side * 0.02, dy, 1.05), (0.06, 1.1, 2.15), frame, hg)
            if kind == "parent":
                box(f"{name}_Doorway", ch, (inner - side * 0.035, dy, 1.0), (0.02, 0.9, 2.0), doorway_warm, hg)
                lt = bpy.data.lights.new(f"{name}_DoorGlow", "AREA"); lt.energy = 15; lt.color = (1, 0.62, 0.32); lt.size = 0.9
                lo = bpy.data.objects.new(f"{name}_DoorGlow", lt); cl.objects.link(lo)
                lo.location = (inner - side * 0.4, dy, 1.3); lo.rotation_euler = (0, deg(-90 * side), 0); C.keep_parent(lo, hg)
                C.empty("ANCHOR_ParentDoor", ca, loc=(inner - side * 0.25, dy, 0), parent=R)
            else:
                box(f"{name}_Door", ch, (inner - side * 0.04, dy, 1.0), (0.05, 0.9, 2.0), dmat, hg)
            # windows
            for wi, wy in enumerate((yc + 0.6, yc + 1.8)):
                warm = (k + wi + (side > 0)) % 3 == 0
                box(f"{name}_WinFrame_{wi}", ch, (inner - side * 0.02, wy, 1.5), (0.06, 0.9, 1.0), frame, hg)
                box(f"{name}_Glass_{wi}", ch, (inner - side * 0.04, wy, 1.5), (0.02, 0.78, 0.88), glass_warm if warm else glass_dark, hg)
            # teras step + potted plants
            box(f"{name}_Step", ch, (inner - side * 0.3, dy, 0.08), (0.6, 1.3, 0.16), cement, hg)
            for pi in range(2):
                py = yc + 0.4 + pi * 1.3
                pt = C.prim("cyl", f"{name}_Pot_{pi}", cp, vertices=10, radius=0.16, depth=0.3, location=(inner - side * 0.35, py, 0.15))
                C.assign(pt, pot); C.keep_parent(pt, hg)
                lf = C.prim("ico", f"{name}_Plant_{pi}", cp, smooth=False, subdivisions=2, radius=0.3, location=(inner - side * 0.35, py, 0.5))
                lf.scale = (1, 1, 1.3); C.assign(lf, plant); C.keep_parent(lf, hg)
            # bamboo fence segment in front yard (skip at doors)
            for fi in range(9):
                fy = yc + 0.3 + fi * 0.27
                if abs(fy - dy) < 0.9:
                    continue
                f = C.prim("cyl", f"{name}_Fence_{fi}", cp, vertices=6, radius=0.025, depth=0.9, location=(side * 1.35, fy, 0.45))
                C.assign(f, bamboo); C.keep_parent(f, hg)

    # ---- jemuran (red cloths for Purkinje S14), right side between houses R1/R2
    jg = C.empty("JEMURAN", cp, loc=(1.85, 11.0, 0), parent=R)
    for y in (9.6, 12.6):
        p = C.prim("cyl", f"JEMURAN_Pole_{y}", cp, vertices=6, radius=0.03, depth=1.9, location=(1.85, y, 0.95))
        C.assign(p, bamboo); C.keep_parent(p, jg)
    wire = C.prim("cyl", "JEMURAN_Line", cp, vertices=4, radius=0.004, depth=3.0, location=(1.85, 11.1, 1.85))
    wire.rotation_euler = (deg(90), 0, 0); C.assign(wire, gutter); C.keep_parent(wire, jg)
    for i, (dy, mat, w, h) in enumerate([(-1.1, red, 0.55, 0.65), (-0.4, white, 0.5, 0.7), (0.3, red, 0.6, 0.8), (1.0, blue_cloth, 0.5, 0.55)]):
        cloth(f"JEMURAN_Cloth_{i}", cp, (1.85, 11.1 + dy, 1.84), w, h, mat, jg)
    C.empty("ANCHOR_RedCloth", ca, loc=(1.85, 11.4, 1.5), parent=R)

    # ---- street lamp (portal match-cut target S13->S14)
    lg = C.empty("LAMP_Post", cp, loc=(-1.35, 14.5, 0), parent=R)
    p = C.prim("cyl", "LAMP_Pole", cp, vertices=8, radius=0.05, depth=4.2, location=(-1.35, 14.5, 2.1)); C.assign(p, pole); C.keep_parent(p, lg)
    arm = C.prim("cyl", "LAMP_Arm", cp, vertices=6, radius=0.03, depth=0.8, location=(-1.0, 14.5, 4.1))
    arm.rotation_euler = (0, deg(90), 0); C.assign(arm, pole); C.keep_parent(arm, lg)
    bl = C.prim("sphere", "LAMP_Bulb", cp, segments=16, ring_count=8, radius=0.09, location=(-0.65, 14.5, 3.98)); C.assign(bl, bulb); C.keep_parent(bl, lg)
    ld = bpy.data.lights.new("LAMP_Light", "POINT"); ld.energy = 120; ld.color = (1, 0.7, 0.4); ld.shadow_soft_size = 0.1
    lo = bpy.data.objects.new("LAMP_Light", ld); cl.objects.link(lo); lo.location = (-0.65, 14.5, 3.9); C.keep_parent(lo, lg)
    C.empty("ANCHOR_LampBulb", ca, loc=(-0.65, 14.5, 3.98), parent=R)

    # ---- vegetation (instances of props)
    instance_prop("PROP_banana_tree.blend", "PROP_banana_tree", "VEG_Banana_L", cv, (-1.85, 7.3, 0), deg(40), 1.0, R)
    instance_prop("PROP_banana_tree.blend", "PROP_banana_tree", "VEG_Banana_R", cv, (1.9, 18.6, 0), deg(200), 0.9, R)
    instance_prop("PROP_bush.blend", "PROP_bush", "VEG_Bush_End", cv, (0.6, 31.5, 0), deg(10), 1.1, R)
    instance_prop("PROP_bush.blend", "PROP_bush", "VEG_Bush_L", cv, (-1.8, 25.0, 0), deg(80), 0.8, R)
    instance_prop("PROP_aren_palm.blend", "PROP_aren_palm", "VEG_Aren_Hero", cv, (2.5, 38.0, 0), deg(15), 1.0, R)
    instance_prop("PROP_aren_palm.blend", "PROP_aren_palm", "VEG_Aren_Back", cv, (-6.0, 44.0, 0), deg(130), 1.15, R)
    instance_prop("PROP_aren_palm.blend", "PROP_aren_palm", "VEG_Aren_Far", cv, (9.0, 52.0, 0), deg(250), 1.25, R)
    for i in range(6):  # banana grove behind the gang end
        instance_prop("PROP_banana_tree.blend", "PROP_banana_tree", f"VEG_Banana_Back_{i}", cv,
                      (rng.uniform(-8, 8), rng.uniform(36, 46), 0), deg(rng.uniform(0, 360)), rng.uniform(0.8, 1.1), R)

    # ---- anchors for shots
    for n, p in {"ANCHOR_KidStart": (0.2, 4.0, 0), "ANCHOR_BallStart": (0.4, 10.0, 0.16), "ANCHOR_CamLowS01": (0.0, -0.6, 0.18),
                 "ANCHOR_BushEnd": (0.6, 31.5, 0.8), "ANCHOR_SandalsS07": (0.3, 8.5, 0), "ANCHOR_AerialCenter": (0, 14, 0),
                 "ANCHOR_ArenHide": (2.68, 38.0, 9.6), "ANCHOR_HomeDoor": (-2.15, 1.6, 0)}.items():
        C.empty(n, ca, loc=p, parent=R)

    # ---- sky + sun + dusk control
    w = bpy.data.worlds.new("WORLD_Sareupna"); sc.world = w; w.use_nodes = True
    nt, L = w.node_tree, w.node_tree.links
    bg = nt.nodes["Background"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); sx = nt.nodes.new("ShaderNodeSeparateXYZ")
    L.new(tc.outputs["Generated"], sx.inputs[0])
    early = C.ramp(nt, [(0.0, (1.0, 0.42, 0.15)), (0.08, (0.95, 0.35, 0.3)), (0.25, (0.45, 0.3, 0.55)), (0.6, (0.1, 0.14, 0.38))], "SKY_Early")
    late = C.ramp(nt, [(0.0, (0.55, 0.25, 0.25)), (0.08, (0.25, 0.18, 0.35)), (0.3, (0.06, 0.08, 0.22)), (0.7, (0.02, 0.03, 0.09))], "SKY_Late")
    L.new(sx.outputs["Z"], early.inputs["Fac"]); L.new(sx.outputs["Z"], late.inputs["Fac"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.name = "SKY_Mix"
    L.new(early.outputs["Color"], mix.inputs["A"]); L.new(late.outputs["Color"], mix.inputs["B"])
    L.new(mix.outputs["Result"], bg.inputs["Color"])
    sun_d = bpy.data.lights.new("SUN_Sareupna", "SUN"); sun_d.angle = deg(2.5)
    sun = bpy.data.objects.new("SUN_Sareupna", sun_d); cl.objects.link(sun); C.keep_parent(sun, R)
    ctrl = C.empty("CTRL_Dusk", ca, loc=(0, -2, 2), parent=R, kind="SPHERE", size=0.4)
    C.prop(ctrl, "dusk", 0.0, "0 = awal sareupna (matahari oranye rendah) .. 1 = hampir malam", 0.0, 1.0)
    C.drive(mix.inputs["Factor"], "default_value", None, ctrl, "dusk")
    C.drive(bg.inputs["Strength"], "default_value", None, ctrl, "dusk", "1.2 - 0.95*var")
    C.drive(sun_d, "energy", None, ctrl, "dusk", "max(0.0, 4.0*(1-var)**1.5)")
    for i, (a, b) in enumerate([(1.0, 0.9), (0.55, 0.35), (0.3, 0.3)]):
        C.drive(sun_d, "color", i, ctrl, "dusk", f"{a}*(1-var) + {b}*var")
    C.drive(sun, "rotation_euler", 0, ctrl, "dusk", "radians(84 + 8*var)")  # elevation 6 deg -> -2 deg
    sun.rotation_euler = (deg(84), 0, deg(168))  # sun at the far end of the gang -> long shadows toward camera
    C.drive(ld, "energy", None, ctrl, "dusk", "40 + 160*var")

    sc.eevee.taa_render_samples = 32
    sc.eevee.use_shadows = True
    sc.view_settings.look = "AgX - Medium High Contrast" if "AgX - Medium High Contrast" in [x for x in ["AgX - Medium High Contrast"]] else "None"
    C.stats(root_c)
    C.save(A / "SET_gang_senja.blend")


main()
