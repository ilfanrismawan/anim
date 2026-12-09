"""Build Phase 3 Mechanism Asset: SET_swamp_cutaway_macro.blend
Cross-section of swamp water, anaerobic mud bed, decaying leaves/twigs, and schematic microbes.
Units: calibrated macro cutaway scale (meters, Z-up; waterline at Z = 0.0, mud floor at Z = -1.25).
Microbes are conceptual enlarged illustrations (not real-world scale). Zero text/overlays.
Controls on CUTAWAY_Root:
  - front_cutaway_open (0..1, default 1.0): 1=front mud slab hidden for cross-section view
  - water_surface_alpha (0..1, default 0.45): fades water top plane cleanly during dive
  - microbe_pulse (0..10, default 0.0): deterministic gentle scale pulse on schematic microbes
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


def make_organic_mat(name, c1, c2, scale=12.0, rough=0.75, bump_str=0.25, coat=0.15):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    L = nt.links
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 6.0
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    r = nt.nodes.new("ShaderNodeValToRGB")
    r.color_ramp.elements[0].position = 0.25
    r.color_ramp.elements[0].color = (*c1, 1.0)
    r.color_ramp.elements[1].position = 0.80
    r.color_ramp.elements[1].color = (*c2, 1.0)
    L.new(nz.outputs["Fac"], r.inputs["Fac"])
    L.new(r.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = coat
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = bump_str
    bp.inputs["Distance"].default_value = 0.015
    L.new(nz.outputs["Fac"], bp.inputs["Height"])
    L.new(bp.outputs["Normal"], b.inputs["Normal"])
    m.diffuse_color = (*c1, 1.0)
    return m


def make_water_plane_mat(root):
    m = bpy.data.materials.new("MAT_CutawayWaterSurface")
    m.use_nodes = True
    nt = m.node_tree
    L = nt.links
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.04, 0.14, 0.18, 1.0)
    b.inputs["Roughness"].default_value = 0.08
    b.inputs["IOR"].default_value = 1.333
    b.inputs["Alpha"].default_value = 0.45
    m.surface_render_method = "BLENDED"
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 7.0
    nz.inputs["Detail"].default_value = 4.0
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.09
    bp.inputs["Distance"].default_value = 0.01
    L.new(nz.outputs["Fac"], bp.inputs["Height"])
    L.new(bp.outputs["Normal"], b.inputs["Normal"])
    C.drive(b.inputs["Alpha"], "default_value", None, root, "water_surface_alpha", "max(0.0, min(1.0, var))")
    return m


def make_microbe_mat():
    m = bpy.data.materials.new("MAT_MicrobeSchematic")
    m.use_nodes = True
    nt = m.node_tree
    L = nt.links
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.15, 0.62, 0.48, 1.0)
    b.inputs["Roughness"].default_value = 0.35
    b.inputs["Coat Weight"].default_value = 0.4
    # Soft fresnel rim glow so conceptual microbes pop against dark mud
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    r = nt.nodes.new("ShaderNodeValToRGB")
    r.color_ramp.elements[0].position = 0.2
    r.color_ramp.elements[0].color = (0.04, 0.18, 0.14, 1.0)
    r.color_ramp.elements[1].position = 0.85
    r.color_ramp.elements[1].color = (0.35, 0.95, 0.72, 1.0)
    L.new(lw.outputs["Facing"], r.inputs["Fac"])
    L.new(r.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 1.8
    return m


def build_leaf_mesh(name, length=0.36, width=0.17, curl=0.04):
    bm = bmesh.new()
    nx, ny = 8, 14
    grid = []
    for iy in range(ny + 1):
        v = iy / ny
        half_w = width * 0.5 * math.sin(v * math.pi) ** 0.75
        row = []
        for ix in range(nx + 1):
            u = (ix / nx) * 2.0 - 1.0
            x = u * half_w
            y = (v - 0.5) * length
            z = curl * (u * u) + 0.015 * math.sin(v * math.pi * 2.0)
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)
    bm.verts.ensure_lookup_table()
    for iy in range(ny):
        for ix in range(nx):
            f = bm.faces.new((grid[iy][ix], grid[iy][ix + 1], grid[iy + 1][ix + 1], grid[iy + 1][ix]))
            f.smooth = True
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def build():
    sc = C.reset(fps=30, width=1080, height=1920)
    col = C.collection("SET_swamp_cutaway_macro")
    root = C.empty("CUTAWAY_Root", col, loc=(0, 0, 0), kind="CUBE", size=0.45)

    C.prop(root, "front_cutaway_open", 1.0, "1=open front cutaway wall, 0=closed solid block", 0.0, 1.0)
    C.prop(root, "water_surface_alpha", 0.45, "Water surface alpha 0..1", 0.0, 1.0)
    C.prop(root, "microbe_pulse", 0.0, "Deterministic microbe pulse phase", 0.0, 10.0)

    # Underwater moody world
    w = bpy.data.worlds.new("WORLD_SwampUnder")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    rmp = nt.nodes.new("ShaderNodeValToRGB")
    rmp.color_ramp.elements[0].position = 0.0
    rmp.color_ramp.elements[0].color = (0.012, 0.024, 0.022, 1.0)
    rmp.color_ramp.elements[1].position = 0.85
    rmp.color_ramp.elements[1].color = (0.020, 0.052, 0.068, 1.0)
    nt.links.new(sep.outputs["Z"], rmp.inputs["Fac"])
    nt.links.new(rmp.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 0.85
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    mat_mud_top = make_organic_mat("MAT_CutawayMudTop", (0.055, 0.042, 0.028), (0.095, 0.072, 0.048), scale=7.0, rough=0.65, bump_str=0.35)
    mat_mud_wall = make_organic_mat("MAT_CutawayMudWall", (0.032, 0.025, 0.018), (0.062, 0.045, 0.030), scale=9.0, rough=0.88, bump_str=0.40)
    mat_leaf_dark = make_organic_mat("MAT_DecayingLeafDark", (0.16, 0.09, 0.035), (0.28, 0.16, 0.06), scale=16.0, rough=0.68, bump_str=0.28)
    mat_leaf_olive = make_organic_mat("MAT_DecayingLeafOlive", (0.14, 0.18, 0.055), (0.24, 0.19, 0.065), scale=14.0, rough=0.70, bump_str=0.28)
    mat_twig = make_organic_mat("MAT_SubmergedTwig", (0.09, 0.06, 0.035), (0.05, 0.035, 0.02), scale=18.0, rough=0.85)
    mat_water_surf = make_water_plane_mat(root)
    mat_water_glass = C.principled("MAT_WaterCrossGlass", (0.04, 0.16, 0.22), rough=0.12, alpha=0.18, ior=1.333)
    mat_microbe = make_microbe_mat()

    # Water surface plane (Z = 0.0) and cutaway water column side frame
    w_surf = C.prim("plane", "ENV_CutawayWaterSurface", col, size=6.0, location=(0.0, 0.0, 0.0))
    w_surf.visible_shadow = False
    C.assign(w_surf, mat_water_surf)
    C.keep_parent(w_surf, root)

    w_col = C.prim("cube", "ENV_CutawayWaterVolumeBox", col, size=1.0, location=(0.0, 0.3, -0.60))
    w_col.scale = (4.2, 3.6, 1.18)
    C.apply_scale(w_col)
    w_col.visible_shadow = False
    C.assign(w_col, mat_water_glass)
    C.keep_parent(w_col, root)

    # Main mud floor slab (Z in [-2.15, -1.25], open on -Y side at Y = -1.2)
    bm = bmesh.new()
    nx, ny = 42, 34
    wx, wy = 4.6, 3.6
    grid = []
    for iy in range(ny + 1):
        y = -1.2 + (iy / ny) * wy
        row = []
        for ix in range(nx + 1):
            x = -wx / 2 + (ix / nx) * wx
            z = -1.25 + 0.05 * math.sin(x * 1.8) * math.cos(y * 1.6) + 0.025 * math.sin(x * 4.2 + y * 3.1)
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)
    bm.verts.ensure_lookup_table()
    top_faces = []
    for iy in range(ny):
        for ix in range(nx):
            f = bm.faces.new((grid[iy][ix], grid[iy][ix + 1], grid[iy + 1][ix + 1], grid[iy + 1][ix]))
            f.smooth = True
            f.material_index = 0
            top_faces.append(f)
    # Extrude downward to Z = -2.15 for solid cross-section block
    ret = bmesh.ops.extrude_face_region(bm, geom=top_faces)
    ext_verts = [g for g in ret["geom"] if isinstance(g, bmesh.types.BMVert)]
    for v in ext_verts:
        v.co.z = -2.15
    for f in bm.faces:
        if f not in top_faces:
            f.material_index = 1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me_mud = bpy.data.meshes.new("ENV_CutawayMudBed")
    bm.to_mesh(me_mud)
    bm.free()
    me_mud.materials.append(mat_mud_top)
    me_mud.materials.append(mat_mud_wall)
    mud_obj = bpy.data.objects.new("ENV_CutawayMudBed", me_mud)
    col.objects.link(mud_obj)
    C.keep_parent(mud_obj, root)

    # Optional front wall cap for closed state (hidden when front_cutaway_open >= 0.5)
    front_cap = C.prim("cube", "ENV_CutawayFrontCap", col, size=1.0, location=(0.0, -1.45, -1.70))
    front_cap.scale = (4.6, 0.5, 0.90)
    C.apply_scale(front_cap)
    C.assign(front_cap, mat_mud_wall)
    C.keep_parent(front_cap, root)
    C.drive(front_cap, "hide_render", None, root, "front_cutaway_open", "var >= 0.5")
    C.drive(front_cap, "hide_viewport", None, root, "front_cutaway_open", "var >= 0.5")

    # Decaying leaves & twigs (ASSET_decaying_leaves) embedded in top mud & cross-section face
    rng = random.Random(77)
    leaf_root = C.empty("ASSET_decaying_leaves", col, loc=(0.0, 0.0, -1.24), parent=root, size=0.25)
    leaf_mesh = build_leaf_mesh("MESH_DecayingLeaf", length=0.40, width=0.19, curl=0.045)
    # Hero decaying leaf at ANCHOR_DecayHeroLeaf
    hero_leaf = bpy.data.objects.new("PROP_DecayLeaf_Hero", leaf_mesh.copy())
    hero_leaf.location = (0.15, 0.10, -1.20)
    hero_leaf.rotation_euler = (deg(6), deg(-8), deg(24))
    hero_leaf.scale = (1.35, 1.35, 1.2)
    col.objects.link(hero_leaf)
    C.assign(hero_leaf, mat_leaf_olive)
    C.keep_parent(hero_leaf, leaf_root)

    for i in range(28):
        lx = rng.uniform(-1.8, 1.8)
        # Keep leaves cleanly inside cutaway boundary (Y >= -0.95) so they don't poke awkwardly through front face
        ly = rng.uniform(-0.95, 1.2)
        lz = -1.21 + 0.05 * math.sin(lx * 1.8) * math.cos(ly * 1.6) + rng.uniform(-0.08, 0.04)
        lf = bpy.data.objects.new(f"PROP_DecayLeaf_{i:02d}", leaf_mesh)
        lf.location = (lx, ly, lz)
        lf.rotation_euler = (deg(rng.uniform(-16, 16)), deg(rng.uniform(-16, 16)), deg(rng.uniform(0, 360)))
        sc_l = rng.uniform(0.70, 1.25)
        lf.scale = (sc_l, sc_l, sc_l)
        col.objects.link(lf)
        C.assign(lf, mat_leaf_dark if i % 2 == 0 else mat_leaf_olive)
        C.keep_parent(lf, leaf_root)

    # Submerged twigs & roots reaching down from water column
    for i in range(9):
        tx = rng.uniform(-1.6, 1.6)
        ty = rng.uniform(-0.85, 1.1)
        tw = C.prim("cyl", f"PROP_SubmergedTwig_{i:02d}", col, vertices=10,
                    radius=rng.uniform(0.015, 0.032), depth=rng.uniform(0.45, 0.95),
                    location=(tx, ty, rng.uniform(-1.26, -1.08)))
        tw.rotation_euler = (deg(rng.uniform(68, 108)), deg(rng.uniform(-18, 18)), deg(rng.uniform(0, 180)))
        C.assign(tw, mat_twig)
        C.keep_parent(tw, leaf_root)

    # Schematic microbes (ASSET_microbe_schematic) on hero leaf (conceptual enlarged illustration)
    mic_root = C.empty("ASSET_microbe_schematic", col, loc=(0.15, 0.10, -1.16), parent=root, size=0.15)
    mic_specs = [
        (0.06, 0.04, -1.155, 0.024, 0.082, 14, 32),
        (0.18, 0.08, -1.150, 0.022, 0.078, -18, 108),
        (0.13, 0.19, -1.158, 0.024, 0.084, 10, -40),
        (0.01, 0.15, -1.162, 0.020, 0.070, -12, 72),
        (0.26, 0.01, -1.158, 0.021, 0.072, 22, 148),
    ]
    for idx, (mx, my, mz, mr, ml, rx, rz) in enumerate(mic_specs):
        mb = C.prim("sphere", f"MICROBE_Schematic_{idx:02d}", col, segments=32, ring_count=16,
                    radius=1.0, location=(mx, my, mz))
        mb.scale = (mr, ml * 0.5, mr)
        mb.rotation_euler = (deg(rx), 0.0, deg(rz))
        C.apply_scale(mb)
        C.assign(mb, mat_microbe)
        C.keep_parent(mb, mic_root)
        C.drive(mb, "scale", 0, root, "microbe_pulse", f"1.0 + 0.08 * sin(var + {idx * 1.1})")
        C.drive(mb, "scale", 2, root, "microbe_pulse", f"1.0 + 0.08 * sin(var + {idx * 1.1})")

    # Underwater moody lighting
    l_top = bpy.data.lights.new("LIGHT_SwampSunFilter", "AREA")
    l_top.energy = 140.0
    l_top.size = 4.0
    l_top.color = (0.35, 0.62, 0.85)
    l_top_obj = bpy.data.objects.new("LIGHT_SwampSunFilter", l_top)
    l_top_obj.location = (0.0, -0.4, 1.8)
    C.look_at(l_top_obj, (0.0, 0.0, -1.2))
    col.objects.link(l_top_obj)
    C.keep_parent(l_top_obj, root)

    l_side = bpy.data.lights.new("LIGHT_CutawayRim", "AREA")
    l_side.energy = 85.0
    l_side.size = 2.8
    l_side.color = (0.45, 0.78, 0.68)
    l_side_obj = bpy.data.objects.new("LIGHT_CutawayRim", l_side)
    l_side_obj.location = (2.2, -2.6, -0.75)
    C.look_at(l_side_obj, (0.0, 0.0, -1.25))
    col.objects.link(l_side_obj)
    C.keep_parent(l_side_obj, root)

    # Anchors
    C.empty("ANCHOR_WaterSurface", col, loc=(0.0, 0.0, 0.0), parent=root, size=0.25)
    C.empty("ANCHOR_MudFloor", col, loc=(0.0, 0.0, -1.25), parent=root, size=0.25)
    C.empty("ANCHOR_DecayHeroLeaf", col, loc=(0.15, 0.10, -1.20), parent=root, size=0.18)
    C.empty("ANCHOR_MicrobeCluster", col, loc=(0.15, 0.10, -1.16), parent=root, size=0.15)
    C.empty("ANCHOR_ColdGasSurface", col, loc=(0.0, 0.0, 0.05), parent=root, size=0.20)

    blend_path = C.ASSETS / "SET_swamp_cutaway_macro.blend"
    C.save_blend(blend_path)

    # Render 2 blocking previews (540x960, 16 Eevee samples)
    sc.render.resolution_x = 540
    sc.render.resolution_y = 960
    sc.eevee.taa_render_samples = 16
    sc.render.image_settings.file_format = "PNG"

    cam_d = bpy.data.cameras.new("_PREVIEW_Cam")
    cam = bpy.data.objects.new("_PREVIEW_Cam", cam_d)
    col.objects.link(cam)
    sc.camera = cam

    views = [
        ("cutaway_side_cross_section.png", (0.0, -3.5, -0.95), (0.0, 0.1, -1.18), 45.0),
        ("cutaway_microbe_macro.png", (0.12, -0.62, -0.92), (0.15, 0.10, -1.17), 75.0),
    ]
    C.PREVIEWS.mkdir(parents=True, exist_ok=True)
    for fname, loc, tgt, lens in views:
        cam.location = loc
        cam_d.lens = lens
        C.look_at(cam, tgt)
        sc.render.filepath = str(C.PREVIEWS / fname)
        bpy.ops.render.render(write_still=True)
        print("PREVIEW_RENDERED", fname)


if __name__ == "__main__":
    build()
