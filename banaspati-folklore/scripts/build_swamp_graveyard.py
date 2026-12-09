"""Build Phase 2 Master Asset: SET_village_swamp_graveyard.blend
Indonesian rural swamp & old graveyard edge at night (no text/signage/gore).
Units: meters, Z-up. Waterline at Z = 0.0.
Controls on SET_Root:
  - moon_intensity (0.1..3.0, default 1.0)
  - darkness_mode  (0.0..1.0, default 0.0) -> dims world/fill for SHOT_15 autokinesis
  - mist_opacity   (0.0..1.0, default 0.55)
  - wind_phase     (0.0..10.0, default 0.0)
Also renders 4 low-res Eevee blocking previews into previews/assets/.
"""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bmesh
import bpy
from mathutils import Vector

import bp_common as C

deg = C.deg


def make_noise_mat(name, c1, c2, scale=8.0, rough=0.85, bump_str=0.25, coat=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    L = nt.links
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 6.0
    nz.inputs["Roughness"].default_value = 0.65
    L.new(tc.outputs["Object"], nz.inputs["Vector"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (*c1, 1.0)
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = (*c2, 1.0)
    L.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    L.new(ramp.outputs["Color"], b.inputs["Base Color"])

    b.inputs["Roughness"].default_value = rough
    if coat:
        b.inputs["Coat Weight"].default_value = coat

    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = bump_str
    bp.inputs["Distance"].default_value = 0.03
    L.new(nz.outputs["Fac"], bp.inputs["Height"])
    L.new(bp.outputs["Normal"], b.inputs["Normal"])
    m.diffuse_color = (*c1, 1.0)
    return m


def make_water_mat():
    m = bpy.data.materials.new("MAT_SwampWater")
    m.use_nodes = True
    nt = m.node_tree
    L = nt.links
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.015, 0.035, 0.032, 1.0)
    b.inputs["Roughness"].default_value = 0.09
    b.inputs["Metallic"].default_value = 0.0
    b.inputs["IOR"].default_value = 1.333
    b.inputs["Specular IOR Level"].default_value = 0.65

    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz1 = nt.nodes.new("ShaderNodeTexNoise")
    nz1.inputs["Scale"].default_value = 4.5
    nz1.inputs["Detail"].default_value = 4.0
    nz1.inputs["Roughness"].default_value = 0.45
    L.new(tc.outputs["Object"], nz1.inputs["Vector"])

    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.08
    bp.inputs["Distance"].default_value = 0.015
    L.new(nz1.outputs["Fac"], bp.inputs["Height"])
    L.new(bp.outputs["Normal"], b.inputs["Normal"])
    m.diffuse_color = (0.02, 0.04, 0.04, 1.0)
    return m


def make_mist_mat():
    m = bpy.data.materials.new("MAT_SwampMist")
    m.use_nodes = True
    nt = m.node_tree
    L = nt.links
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.16, 0.25, 0.34, 1.0)
    bsdf.inputs["Roughness"].default_value = 1.0
    bsdf.inputs["Emission Color"].default_value = (0.12, 0.20, 0.30, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 0.18

    tc = nt.nodes.new("ShaderNodeTexCoord")
    # Radial edge fade from UV (0.5, 0.5)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    L.new(tc.outputs["Generated"], sep.inputs[0])
    # Noise wisps
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 2.8
    nz.inputs["Detail"].default_value = 4.0
    L.new(tc.outputs["Object"], nz.inputs["Vector"])

    # Soft mask using Gradient Spherical on Object coords mapped to [-1,1]
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.12, 0.12, 1.0)
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    grad = nt.nodes.new("ShaderNodeTexGradient")
    grad.gradient_type = "QUADRATIC_SPHERE"
    L.new(mp.outputs["Vector"], grad.inputs["Vector"])

    mul1 = nt.nodes.new("ShaderNodeMath")
    mul1.operation = "MULTIPLY"
    L.new(grad.outputs["Fac"], mul1.inputs[0])
    L.new(nz.outputs["Fac"], mul1.inputs[1])

    val_ctrl = nt.nodes.new("ShaderNodeValue")
    val_ctrl.name = "MistStrength"
    val_ctrl.outputs[0].default_value = 0.28

    mul2 = nt.nodes.new("ShaderNodeMath")
    mul2.operation = "MULTIPLY"
    L.new(mul1.outputs[0], mul2.inputs[0])
    L.new(val_ctrl.outputs[0], mul2.inputs[1])

    L.new(mul2.outputs[0], bsdf.inputs["Alpha"])
    L.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    m.surface_render_method = "BLENDED"
    return m


def make_world(root):
    w = bpy.data.worlds.new("WORLD_SwampNight")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    L = nt.links
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.name = "WorldBG"
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    L.new(tc.outputs["Generated"], sep.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.010, 0.016, 0.028, 1.0)
    e_mid = ramp.color_ramp.elements.new(0.45)
    e_mid.color = (0.022, 0.038, 0.068, 1.0)
    ramp.color_ramp.elements[-1].position = 0.95
    ramp.color_ramp.elements[-1].color = (0.008, 0.014, 0.032, 1.0)
    L.new(sep.outputs["Z"], ramp.inputs["Fac"])
    L.new(ramp.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 0.75
    L.new(bg.outputs["Background"], out.inputs["Surface"])

    # Drive world strength from moon_intensity and darkness_mode
    C.drive(
        bg.inputs["Strength"],
        "default_value",
        None,
        root,
        "moon_intensity",
        "max(0.03, 0.65 * var)",
    )
    fc = bg.inputs["Strength"].driver_add("default_value")
    d = fc.driver
    v2 = d.variables.new()
    v2.name = "dark"
    v2.type = "SINGLE_PROP"
    v2.targets[0].id = root
    v2.targets[0].data_path = '["darkness_mode"]'
    d.expression = "max(0.02, 0.65 * var * (1.0 - 0.92 * dark))"
    return w


def terrain_height(x, y):
    """Height function: swamp basin around (0,0), banks & graveyard mound on Y > 1.8 and path on Y < -2.6."""
    # Central swamp depression
    swamp_r = math.hypot(x * 0.45, (y - 0.2) * 0.75)
    basin = -0.75 * math.exp(-(swamp_r ** 2) / 3.2)
    # Rising bank behind (graveyard terrace Y >= 2.2)
    grave_rise = 0.55 * (1.0 / (1.0 + math.exp(-(y - 2.3) * 1.4)))
    # Gentle path bank in front (Y <= -2.6)
    path_rise = 0.35 * (1.0 / (1.0 + math.exp((y + 2.7) * 1.5)))
    # Keep flat path corridor near X in [-1.2, 1.2], Y in [-7, -3]
    undul = 0.08 * math.sin(x * 0.6) * math.cos(y * 0.5) + 0.04 * math.sin(x * 1.7 + y * 1.3)
    return basin + grave_rise + path_rise + undul - 0.05


def build_terrain(col, root, mat_mud, mat_grass):
    bm = bmesh.new()
    nx, ny = 84, 84
    size_x, size_y = 32.0, 32.0
    verts = []
    for iy in range(ny + 1):
        row = []
        y = -size_y / 2 + (iy / ny) * size_y
        for ix in range(nx + 1):
            x = -size_x / 2 + (ix / nx) * size_x
            z = terrain_height(x, y)
            row.append(bm.verts.new((x, y, z)))
        verts.append(row)
    bm.verts.ensure_lookup_table()
    for iy in range(ny):
        for ix in range(nx):
            f = bm.faces.new((verts[iy][ix], verts[iy][ix + 1], verts[iy + 1][ix + 1], verts[iy + 1][ix]))
            f.smooth = True
            # Assign grass material on dry ground above Z > 0.08
            zc = (verts[iy][ix].co.z + verts[iy + 1][ix + 1].co.z) * 0.5
            f.material_index = 1 if zc > 0.08 else 0
    me = bpy.data.meshes.new("ENV_Terrain")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat_mud)
    me.materials.append(mat_grass)
    obj = bpy.data.objects.new("ENV_Terrain", me)
    col.objects.link(obj)
    C.keep_parent(obj, root)
    return obj


def build_gravestone(col, root, idx, x, y, yaw, scale, mat_stone, mat_moss):
    z0 = terrain_height(x, y)
    grp = C.empty(f"PROP_Grave_{idx:02d}", col, loc=(x, y, z0), parent=root, size=0.15)
    grp.rotation_euler.z = yaw
    # Earth mound
    mound = C.prim("sphere", f"PROP_GraveMound_{idx:02d}", col, radius=0.45 * scale, location=(x, y, z0 + 0.02))
    mound.scale = (0.85, 1.85, 0.30)
    C.apply_scale(mound)
    C.assign(mound, mat_moss)
    C.keep_parent(mound, grp)
    # Head and foot stones (Javanese maesan silhouette: stepped base + rounded/tapered top, no text)
    for tag, dy, h_mul in (("Head", 0.55 * scale, 1.0), ("Foot", -0.55 * scale, 0.72)):
        wy = y + math.cos(yaw) * dy
        wx = x - math.sin(yaw) * dy
        wz = z0 + 0.08
        base = C.prim("cube", f"PROP_NisanBase_{idx:02d}_{tag}", col, size=1.0, location=(wx, wy, wz))
        base.scale = (0.28 * scale, 0.14 * scale, 0.14 * scale)
        base.rotation_euler.z = yaw
        C.apply_scale(base)
        C.assign(base, mat_stone)
        C.keep_parent(base, grp)

        pillar = C.prim("cube", f"PROP_NisanBody_{idx:02d}_{tag}", col, size=1.0,
                        location=(wx, wy, wz + 0.26 * scale * h_mul))
        pillar.scale = (0.18 * scale, 0.09 * scale, 0.42 * scale * h_mul)
        pillar.rotation_euler.z = yaw
        C.apply_scale(pillar)
        bev = pillar.modifiers.new("Bevel", "BEVEL")
        bev.width = 0.015
        bev.segments = 2
        C.assign(pillar, mat_stone)
        C.keep_parent(pillar, grp)

        cap = C.prim("sphere", f"PROP_NisanCap_{idx:02d}_{tag}", col, segments=14, ring_count=8,
                     radius=0.095 * scale, location=(wx, wy, wz + 0.48 * scale * h_mul))
        cap.scale = (1.0, 0.55, 1.15)
        cap.rotation_euler.z = yaw
        C.assign(cap, mat_stone)
        C.keep_parent(cap, grp)


def build_tree(col, root, name, base_xy, height, radius, seed, mat_bark, mat_leaf):
    rng = random.Random(seed)
    x, y = base_xy
    z0 = terrain_height(x, y) - 0.1
    t_root = C.empty(name, col, loc=(x, y, z0), parent=root, size=0.25)

    # Gnarled multi-segment trunk via skin/curve bevel
    cu = bpy.data.curves.new(f"{name}_TrunkCurve", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 1.0
    cu.bevel_resolution = 4
    cu.use_fill_caps = True

    def add_branch(pts, radii):
        sp = cu.splines.new("POLY")
        sp.points.add(len(pts) - 1)
        for i, (pt, r) in enumerate(zip(pts, radii)):
            sp.points[i].co = (*pt, 1.0)
            sp.points[i].radius = r

    lean_x = rng.uniform(-0.35, 0.35)
    lean_y = rng.uniform(-0.25, 0.25)
    trunk_pts = [
        (0.0, 0.0, 0.0),
        (lean_x * 0.4, lean_y * 0.4, height * 0.35),
        (lean_x * 0.9, lean_y * 0.8, height * 0.68),
    ]
    add_branch(trunk_pts, [radius * 0.22, radius * 0.15, radius * 0.09])

    # 3 main twisted limbs (kamboja-like fork)
    top = Vector(trunk_pts[-1])
    limb_tips = []
    for k in range(3):
        ang = k * (2 * math.pi / 3) + rng.uniform(-0.3, 0.3)
        mid = top + Vector((math.cos(ang) * radius * 0.45, math.sin(ang) * radius * 0.45, height * 0.18))
        tip = mid + Vector((math.cos(ang + 0.2) * radius * 0.42, math.sin(ang + 0.2) * radius * 0.42, height * 0.16))
        add_branch([tuple(top), tuple(mid), tuple(tip)], [radius * 0.085, radius * 0.055, radius * 0.032])
        limb_tips.append(tip)

    trunk_obj = bpy.data.objects.new(f"{name}_Trunks", cu)
    col.objects.link(trunk_obj)
    trunk_obj.location = (x, y, z0)
    C.assign(trunk_obj, mat_bark)
    C.keep_parent(trunk_obj, t_root)

    tex = bpy.data.textures.get("TEX_CanopyDisp") or bpy.data.textures.new("TEX_CanopyDisp", "CLOUDS")
    tex.noise_scale = 0.55

    for idx, tip in enumerate(limb_tips):
        for sub in range(3):
            off = Vector((rng.uniform(-0.42, 0.42), rng.uniform(-0.42, 0.42), rng.uniform(-0.05, 0.34)))
            loc = Vector((x, y, z0)) + tip + off
            cnp = C.prim("ico", f"{name}_Leaf_{idx}_{sub}", col, subdivisions=3,
                         radius=radius * rng.uniform(0.32, 0.48), location=tuple(loc))
            cnp.scale = (1.18, 1.18, 0.62)
            dm = cnp.modifiers.new("Displace", "DISPLACE")
            dm.texture = tex
            dm.strength = 0.22
            C.assign(cnp, mat_leaf)
            C.keep_parent(cnp, t_root)
    return t_root


def build_reeds(col, root, mat_reed):
    rng = random.Random(2026)
    reed_root = C.empty("PROP_SwampReeds_Group", col, loc=(0, 0, 0), parent=root, size=0.2)
    # Build several reed tufts along shoreline
    spots = [
        (-2.6, 1.8), (-1.9, 2.2), (-0.9, 2.5), (1.3, 2.3), (2.4, 1.7),
        (-3.2, -0.5), (2.9, -0.8), (-2.1, -2.3), (1.9, -2.2), (3.4, 0.5),
    ]
    bm = bmesh.new()
    for sx, sy in spots:
        sz = terrain_height(sx, sy)
        for _ in range(11):
            bx = sx + rng.uniform(-0.35, 0.35)
            by = sy + rng.uniform(-0.35, 0.35)
            h = rng.uniform(0.65, 1.35)
            lean_x = rng.uniform(-0.18, 0.18)
            lean_y = rng.uniform(-0.18, 0.18)
            w = 0.022
            ang = rng.uniform(0, math.pi)
            dx, dy = math.cos(ang) * w, math.sin(ang) * w
            v0 = bm.verts.new((bx - dx, by - dy, sz - 0.05))
            v1 = bm.verts.new((bx + dx, by + dy, sz - 0.05))
            v2 = bm.verts.new((bx + dx * 0.5 + lean_x * 0.4, by + dy * 0.5 + lean_y * 0.4, sz + h * 0.55))
            v3 = bm.verts.new((bx - dx * 0.5 + lean_x * 0.4, by - dy * 0.5 + lean_y * 0.4, sz + h * 0.55))
            v4 = bm.verts.new((bx + lean_x, by + lean_y, sz + h))
            f1 = bm.faces.new((v0, v1, v2, v3))
            f2 = bm.faces.new((v3, v2, v4))
            f1.smooth = True
            f2.smooth = True
    me = bpy.data.meshes.new("PROP_SwampReeds")
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new("PROP_SwampReeds", me)
    col.objects.link(obj)
    C.assign(obj, mat_reed)
    C.keep_parent(obj, reed_root)

    # Foreground peeking branch twigs near ANCHOR_BushPeek for SHOT_02 (delicate edge frame, never blocks orb)
    cu = bpy.data.curves.new("PROP_ForegroundTwigCurve", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 1.0
    cu.bevel_resolution = 3
    cu.use_fill_caps = True
    twig_paths = [
        [((-1.75, -2.95, 0.65), 0.028), ((-1.55, -2.92, 1.08), 0.018), ((-1.38, -2.88, 1.48), 0.008)],
        [((-1.55, -2.92, 1.08), 0.014), ((-1.28, -2.90, 1.18), 0.007)],
        [((-1.46, -2.90, 1.28), 0.011), ((-1.32, -2.86, 1.40), 0.005)],
    ]
    for pts in twig_paths:
        sp = cu.splines.new("POLY")
        sp.points.add(len(pts) - 1)
        for k, (pt, r) in enumerate(pts):
            sp.points[k].co = (*pt, 1.0)
            sp.points[k].radius = r
    twig_obj = bpy.data.objects.new("PROP_ForegroundBranch", cu)
    col.objects.link(twig_obj)
    C.assign(twig_obj, mat_reed)
    C.keep_parent(twig_obj, reed_root)
    for k, (lx, ly, lz, sc) in enumerate([(-1.35, -2.88, 1.46, 0.09), (-1.27, -2.89, 1.19, 0.08), (-1.42, -2.90, 1.32, 0.07)]):
        lf = C.prim("ico", f"PROP_ForegroundLeaf_{k}", col, subdivisions=2, radius=sc, location=(lx, ly, lz))
        lf.scale = (1.4, 0.5, 0.65)
        C.assign(lf, mat_reed)
        C.keep_parent(lf, reed_root)
    return reed_root


def build():
    sc = C.reset(fps=30, width=1080, height=1920)
    col = C.collection("SET_village_swamp_graveyard")
    root = C.empty("SET_Root", col, loc=(0, 0, 0), kind="CUBE", size=0.5)

    # Custom animation/lighting controls
    C.prop(root, "moon_intensity", 1.0, "Moonlight & night sky brightness multiplier", 0.1, 3.0)
    C.prop(root, "darkness_mode", 0.0, "0=normal night, 1=pitch dark autokinesis mode", 0.0, 1.0)
    C.prop(root, "mist_opacity", 0.55, "Swamp mist visibility 0..1", 0.0, 1.0)
    C.prop(root, "wind_phase", 0.0, "Deterministic wind sway phase", 0.0, 10.0)

    make_world(root)

    # Materials
    mat_mud = make_noise_mat("MAT_SwampMud", (0.045, 0.036, 0.026), (0.085, 0.068, 0.048), scale=5.0, rough=0.42, coat=0.35)
    mat_grass = make_noise_mat("MAT_NightGrass", (0.035, 0.065, 0.032), (0.070, 0.110, 0.055), scale=6.0, rough=0.88)
    mat_water = make_water_mat()
    mat_stone = make_noise_mat("MAT_WeatheredStone", (0.22, 0.23, 0.21), (0.12, 0.14, 0.11), scale=12.0, rough=0.85, bump_str=0.35)
    mat_moss = make_noise_mat("MAT_GraveMoss", (0.05, 0.08, 0.04), (0.08, 0.06, 0.04), scale=9.0, rough=0.92)
    mat_bark = make_noise_mat("MAT_KambojaBark", (0.14, 0.11, 0.09), (0.08, 0.06, 0.05), scale=14.0, rough=0.88, bump_str=0.35)
    mat_leaf = make_noise_mat("MAT_NightFoliage", (0.03, 0.07, 0.04), (0.06, 0.11, 0.06), scale=8.0, rough=0.78)
    mat_reed = make_noise_mat("MAT_SwampReeds", (0.05, 0.09, 0.04), (0.10, 0.12, 0.05), scale=10.0, rough=0.82)
    mat_mist = make_mist_mat()
    mat_moon = C.principled("MAT_MoonDisc", (0.9, 0.95, 1.0), emit=(0.82, 0.90, 1.0), emit_strength=6.0)

    # Terrain & Water
    build_terrain(col, root, mat_mud, mat_grass)
    water = C.prim("plane", "ENV_SwampWater", col, size=32.0, location=(0, 0, 0.0))
    C.assign(water, mat_water)
    C.keep_parent(water, root)

    # Gravestones on the back terrace (Y = 3.8..7.5)
    grave_specs = [
        (-1.6, 4.4, 0.15, 0.95),
        (0.2, 4.9, -0.08, 1.05),
        (1.9, 4.3, 0.22, 0.90),
        (-0.8, 6.4, -0.18, 1.00),
        (1.3, 6.7, 0.10, 0.88),
        (-2.9, 5.7, 0.28, 0.92),
    ]
    for idx, (gx, gy, gyaw, gsc) in enumerate(grave_specs, 1):
        build_gravestone(col, root, idx, gx, gy, gyaw, gsc, mat_stone, mat_moss)

    # Kamboja & background silhouette trees
    build_tree(col, root, "PROP_TreeKamboja_L", (-3.1, 4.8), 3.6, 1.7, 101, mat_bark, mat_leaf)
    build_tree(col, root, "PROP_TreeKamboja_R", (3.2, 4.5), 3.3, 1.5, 202, mat_bark, mat_leaf)
    build_tree(col, root, "PROP_TreeBack_L", (-5.5, 9.0), 5.6, 2.5, 303, mat_bark, mat_leaf)
    build_tree(col, root, "PROP_TreeBack_R", (5.4, 8.6), 5.2, 2.4, 404, mat_bark, mat_leaf)
    build_tree(col, root, "PROP_TreeMid_Center", (0.5, 10.2), 6.2, 2.8, 505, mat_bark, mat_leaf)

    # Reeds & peeking branch
    build_reeds(col, root, mat_reed)

    # Mist sheets drifting low over the swamp surface
    for i, (mz, my, scx, scy) in enumerate([(0.16, 0.2, 9.0, 7.0), (0.38, 1.4, 11.0, 8.0), (0.62, 3.0, 13.0, 9.0)]):
        ms = C.prim("plane", f"FX_NightMistSheet_{i}", col, size=1.0, location=(0.0, my, mz))
        ms.scale = (scx, scy, 1.0)
        C.apply_scale(ms)
        ms.visible_shadow = False
        C.assign(ms, mat_mist)
        C.keep_parent(ms, root)
        C.drive(ms, "location", 0, root, "wind_phase", f"0.35 * sin(var + {i * 1.4})")

    # Drive mist opacity
    mist_val = mat_mist.node_tree.nodes["MistStrength"].outputs[0]
    fc_m = mist_val.driver_add("default_value")
    vm = fc_m.driver.variables.new()
    vm.name = "mo"
    vm.type = "SINGLE_PROP"
    vm.targets[0].id = root
    vm.targets[0].data_path = '["mist_opacity"]'
    vd = fc_m.driver.variables.new()
    vd.name = "dm"
    vd.type = "SINGLE_PROP"
    vd.targets[0].id = root
    vd.targets[0].data_path = '["darkness_mode"]'
    fc_m.driver.expression = "0.45 * mo * (1.0 - 0.85 * dm)"

    # Distant Moon Disc & Lighting (positioned in open sky pocket between tree crowns)
    moon = C.prim("sphere", "EXT_MoonDisc", col, segments=28, ring_count=14, radius=1.05, location=(-1.4, 26.0, 14.5))
    C.assign(moon, mat_moon)
    C.keep_parent(moon, root)

    # Moon key sun light (cool silver-blue rim from back-left)
    ld_moon = bpy.data.lights.new("LIGHT_MoonKey", "SUN")
    ld_moon.energy = 2.0
    ld_moon.color = (0.60, 0.76, 1.0)
    ld_moon.angle = deg(2.5)
    l_moon = bpy.data.objects.new("LIGHT_MoonKey", ld_moon)
    l_moon.location = (-4.0, 14.0, 11.0)
    l_moon.rotation_euler = (deg(58), deg(-15), deg(-162))
    col.objects.link(l_moon)
    C.keep_parent(l_moon, root)
    fc_lm = ld_moon.driver_add("energy")
    v1 = fc_lm.driver.variables.new(); v1.name = "mi"; v1.type = "SINGLE_PROP"; v1.targets[0].id = root; v1.targets[0].data_path = '["moon_intensity"]'
    v2 = fc_lm.driver.variables.new(); v2.name = "dm"; v2.type = "SINGLE_PROP"; v2.targets[0].id = root; v2.targets[0].data_path = '["darkness_mode"]'
    fc_lm.driver.expression = "2.0 * mi * (1.0 - 0.92 * dm)"

    # Soft swamp ambient fill from front-above so silhouettes read cleanly on mobile
    ld_fill = bpy.data.lights.new("LIGHT_NightFill", "AREA")
    ld_fill.energy = 180.0
    ld_fill.size = 11.0
    ld_fill.color = (0.38, 0.54, 0.82)
    l_fill = bpy.data.objects.new("LIGHT_NightFill", ld_fill)
    l_fill.location = (3.5, -7.5, 5.5)
    C.look_at(l_fill, (0.0, 2.0, 0.5))
    col.objects.link(l_fill)
    C.keep_parent(l_fill, root)
    fc_lf = ld_fill.driver_add("energy")
    v1 = fc_lf.driver.variables.new(); v1.name = "mi"; v1.type = "SINGLE_PROP"; v1.targets[0].id = root; v1.targets[0].data_path = '["moon_intensity"]'
    v2 = fc_lf.driver.variables.new(); v2.name = "dm"; v2.type = "SINGLE_PROP"; v2.targets[0].id = root; v2.targets[0].data_path = '["darkness_mode"]'
    fc_lf.driver.expression = "180.0 * mi * (1.0 - 0.96 * dm)"

    # Anchors
    C.empty("ANCHOR_SwampCenter", col, loc=(0.0, 0.0, 0.0), parent=root, size=0.4)
    C.empty("ANCHOR_OrbSpawn", col, loc=(0.0, 0.8, 0.95), parent=root, size=0.35)
    C.empty("ANCHOR_Waterline", col, loc=(0.0, 0.8, 0.0), parent=root, size=0.3)
    C.empty("ANCHOR_ObserverStand", col, loc=(-0.55, -4.6, terrain_height(-0.55, -4.6)), parent=root, size=0.35)
    C.empty("ANCHOR_BushPeek", col, loc=(-1.1, -3.2, 1.25), parent=root, size=0.25)
    C.empty("ANCHOR_GraveyardHero", col, loc=(0.2, 4.9, terrain_height(0.2, 4.9) + 0.35), parent=root, size=0.35)
    C.empty("ANCHOR_FirefliesZone", col, loc=(1.8, 1.7, 0.95), parent=root, size=0.3)

    # Placeholder low-glow proxy light ONLY for blocking preview readability (hidden or removed in final asset if desired? Keep disabled at render by default via custom control? Actually keep a separate preview light during preview renders only and delete before saving final blend!)
    blend_path = C.ASSETS / "SET_village_swamp_graveyard.blend"
    C.save_blend(blend_path)

    # Render 4 blocking previews (540x960, 16 Eevee samples) without altering saved asset
    sc.render.resolution_x = 540
    sc.render.resolution_y = 960
    sc.eevee.taa_render_samples = 16
    sc.render.image_settings.file_format = "PNG"

    # Temporary blocking preview sphere + soft cyan glow to verify orb anchor readability
    orb_proxy = C.prim("sphere", "_PREVIEW_OrbProxy", col, radius=0.14, location=(0.0, 0.8, 0.95))
    C.assign(orb_proxy, C.principled("_PREVIEW_OrbMat", (0.2, 0.6, 1.0), emit=(0.25, 0.68, 1.0), emit_strength=14.0))
    l_orb = bpy.data.lights.new("_PREVIEW_OrbLight", "POINT")
    l_orb.energy = 35.0
    l_orb.color = (0.30, 0.72, 1.0)
    l_orb_obj = bpy.data.objects.new("_PREVIEW_OrbLight", l_orb)
    l_orb_obj.location = (0.0, 0.8, 0.95)
    col.objects.link(l_orb_obj)

    cam_data = bpy.data.cameras.new("_PREVIEW_Cam")
    cam_obj = bpy.data.objects.new("_PREVIEW_Cam", cam_data)
    col.objects.link(cam_obj)
    sc.camera = cam_obj

    views = [
        ("swamp_wide_establishing.png", (-0.4, -6.2, 1.65), (0.0, 3.8, 1.35), 28.0),
        ("swamp_bush_peek.png", (-1.05, -3.55, 1.25), (0.0, 0.8, 0.95), 35.0),
        ("swamp_waterline_profile.png", (-3.4, 0.8, 0.35), (0.0, 0.8, 0.45), 50.0),
        ("swamp_overview_top3q.png", (7.5, -8.5, 6.8), (0.0, 2.2, 0.6), 32.0),
    ]
    C.PREVIEWS.mkdir(parents=True, exist_ok=True)
    for fname, loc, tgt, lens in views:
        cam_obj.location = loc
        cam_data.lens = lens
        C.look_at(cam_obj, tgt)
        sc.render.filepath = str(C.PREVIEWS / fname)
        bpy.ops.render.render(write_still=True)
        print("PREVIEW_RENDERED", fname)


if __name__ == "__main__":
    build()
