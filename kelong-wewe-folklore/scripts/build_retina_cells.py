"""Phase 3 mechanism asset: ASSET_retina_cells (S12 crane-down over the cell field, S13 "ganti sif" sweep).
Run: blender -b -P scripts/build_retina_cells.py

A stylized photoreceptor field, giant scale (rod ~1.5 m tall). Hex lattice, spacing 0.3 m.
 - Rods (sel batang): long thin outer segment, glow pale grey  -> no colour information (claim c06).
 - Cones (sel kerucut): short tapering outer segment, glow red / green / blue (L/M/S, approx 60/30/10 %).
   Cones sit on the index-7 sub-lattice, so every cone is ringed by 6 rods (rods outnumber cones, as in the
   peripheral retina; the real ratio is far higher - stylized for readability).
Controls on CTRL_Shift (all drive the shared node group NG_ShiftLevel):
  light_level 0..1  1 = siang (kerucut menyala), ~0.5 = senja/mesopik (keduanya menyala, claim c05), 0 = malam (batang).
  sweep_mix   0..1  0 = use light_level everywhere; 1 = per-cell level from a moving day/night line along X.
  sweep_pos   m     X position of the line (cells with x < line are 'day').  sweep_width m: soft band width.
  glow        0..2  overall emission multiplier.
STYLIZED METAPHOR (not anatomy): in a real retina light crosses the other cell layers first and the photoreceptor
outer segments point AWAY from the light, toward the pigment layer. Here cells stand upright like 'workers'
under the light so a 7-year-old can see two teams change shift. Glow = "this cell type is doing the work".
"""
import math
import random
import sys
import pathlib

import bpy
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import kw_common as C  # noqa: E402

A = C.ASSETS
deg = math.radians
rng = random.Random(7)
SPACING = 0.3
HALF_X, HALF_Y = 9.0, 14.0

# lathe profiles (radius, z); glow mask is computed from z (outer segment glows, stalk does not)
ROD = [(0.0, -0.02), (0.035, 0.0), (0.035, 0.22), (0.06, 0.3), (0.082, 0.38), (0.085, 0.62), (0.07, 0.7),
       (0.072, 0.76), (0.072, 1.0), (0.071, 1.2), (0.07, 1.4), (0.055, 1.48), (0.03, 1.52), (0.0, 1.535)]
ROD_GLOW_FROM = 0.72
CONE = [(0.0, -0.02), (0.04, 0.0), (0.04, 0.18), (0.1, 0.27), (0.145, 0.38), (0.155, 0.48), (0.135, 0.6),
        (0.11, 0.66), (0.095, 0.72), (0.07, 0.82), (0.045, 0.92), (0.02, 0.99), (0.0, 1.01)]
CONE_GLOW_FROM = 0.64
# stylized heights: real cone outer segments are shorter than rods; lifted so cones stay visible at eye level
ROD = [(r, z * 0.85) for r, z in ROD]; ROD_GLOW_FROM *= 0.85
CONE = [(r * 1.1, z * 1.24) for r, z in CONE]; CONE_GLOW_FROM *= 1.24
CONE_COLORS = [((0.95, 0.12, 0.07), 0.6), ((0.15, 0.85, 0.22), 0.3), ((0.18, 0.35, 1.0), 0.1)]


def lathe(profile, sides):
    verts, faces = [], []
    for (r, z) in profile:
        if r == 0.0:
            verts.append((0.0, 0.0, z))
        else:
            for i in range(sides):
                a = 2 * math.pi * i / sides
                verts.append((r * math.cos(a), r * math.sin(a), z))
    idx, rings = 0, []
    for (r, z) in profile:
        rings.append([idx] if r == 0.0 else list(range(idx, idx + sides)))
        idx += len(rings[-1])
    for ra, rb in zip(rings[:-1], rings[1:]):
        if len(ra) == 1 and len(rb) > 1:
            faces += [(ra[0], rb[(i + 1) % sides], rb[i]) for i in range(sides)]
        elif len(rb) == 1 and len(ra) > 1:
            faces += [(ra[i], ra[(i + 1) % sides], rb[0]) for i in range(sides)]
        else:
            faces += [(ra[i], ra[(i + 1) % sides], rb[(i + 1) % sides], rb[i]) for i in range(sides)]
    return np.array(verts, dtype=np.float32), faces


def tile(name, coll, profile, sides, glow_from, cells, mat, colors=None):
    tv, tf = lathe(profile, sides)
    nv = len(tv)
    all_v = np.empty((nv * len(cells), 3), dtype=np.float32)
    faces = []
    cell_pos = np.empty((nv * len(cells), 3), dtype=np.float32)
    rand = np.empty(nv * len(cells), dtype=np.float32)
    glow = np.clip((tv[:, 2] - glow_from) / 0.12, 0, 1)
    glow_all = np.tile(glow, len(cells))
    col_all = np.empty((nv * len(cells), 4), dtype=np.float32) if colors is not None else None
    for k, (x, y) in enumerate(cells):
        h = rng.uniform(0.92, 1.08); tilt_x, tilt_y = rng.uniform(-0.05, 0.05), rng.uniform(-0.05, 0.05)
        v = tv.copy(); v[:, 2] *= h
        v[:, 0] += tilt_x * v[:, 2]; v[:, 1] += tilt_y * v[:, 2]   # slight lean, proportional to height
        v[:, 0] += x; v[:, 1] += y
        all_v[k * nv:(k + 1) * nv] = v
        cell_pos[k * nv:(k + 1) * nv] = (x, y, 0)
        rand[k * nv:(k + 1) * nv] = rng.random()
        if colors is not None:
            col_all[k * nv:(k + 1) * nv] = (*colors[k], 1.0)
        off = k * nv
        faces.extend(tuple(i + off for i in f) for f in tf)
    me = bpy.data.meshes.new(name)
    me.from_pydata(all_v.tolist(), [], faces)
    me.update()
    a = me.attributes.new("cell_pos", "FLOAT_VECTOR", "POINT"); a.data.foreach_set("vector", cell_pos.ravel())
    a = me.attributes.new("cell_rand", "FLOAT", "POINT"); a.data.foreach_set("value", rand)
    a = me.attributes.new("glow_mask", "FLOAT", "POINT"); a.data.foreach_set("value", glow_all.astype(np.float32))
    if colors is not None:
        a = me.attributes.new("cone_col", "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", col_all.ravel())
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(name, me); coll.objects.link(o)
    C.assign(o, mat)
    return o


def shift_group(ctrl):
    """NG_ShiftLevel: per-cell light level -> (cone_on, rod_on). Drivers live here (one place for both materials)."""
    g = bpy.data.node_groups.new("NG_ShiftLevel", "ShaderNodeTree")
    g.interface.new_socket("cell_x", in_out="INPUT", socket_type="NodeSocketFloat")
    g.interface.new_socket("cone_on", in_out="OUTPUT", socket_type="NodeSocketFloat")
    g.interface.new_socket("rod_on", in_out="OUTPUT", socket_type="NodeSocketFloat")
    g.interface.new_socket("level", in_out="OUTPUT", socket_type="NodeSocketFloat")
    n, L = g.nodes, g.links
    gi = n.new("NodeGroupInput"); gi.location = (-900, 0)
    go = n.new("NodeGroupOutput"); go.location = (600, 0)
    val = {}
    for i, key in enumerate(("light_level", "sweep_mix", "sweep_pos", "sweep_width", "glow")):
        v = n.new("ShaderNodeValue"); v.name = v.label = f"CTRL_{key}"; v.location = (-900, -200 - 120 * i)
        C.drive(v.outputs[0], "default_value", None, ctrl, key)
        val[key] = v
    lo = n.new("ShaderNodeMath"); lo.operation = "SUBTRACT"; lo.location = (-650, -250)
    L.new(val["sweep_pos"].outputs[0], lo.inputs[0]); L.new(val["sweep_width"].outputs[0], lo.inputs[1])
    hi = n.new("ShaderNodeMath"); hi.operation = "ADD"; hi.location = (-650, -400)
    L.new(val["sweep_pos"].outputs[0], hi.inputs[0]); L.new(val["sweep_width"].outputs[0], hi.inputs[1])
    sw = n.new("ShaderNodeMapRange"); sw.interpolation_type = "SMOOTHSTEP"; sw.location = (-400, 0)
    sw.inputs["To Min"].default_value = 1.0; sw.inputs["To Max"].default_value = 0.0   # left of the line = day
    L.new(gi.outputs["cell_x"], sw.inputs["Value"]); L.new(lo.outputs[0], sw.inputs["From Min"]); L.new(hi.outputs[0], sw.inputs["From Max"])
    mix = n.new("ShaderNodeMix"); mix.data_type = "FLOAT"; mix.location = (-150, 0)
    L.new(val["sweep_mix"].outputs[0], mix.inputs["Factor"])
    L.new(val["light_level"].outputs[0], mix.inputs["A"]); L.new(sw.outputs["Result"], mix.inputs["B"])

    def curve(a, b, c, d, loc):
        m = n.new("ShaderNodeMapRange"); m.interpolation_type = "SMOOTHSTEP"; m.location = loc
        m.inputs["From Min"].default_value = a; m.inputs["From Max"].default_value = b
        m.inputs["To Min"].default_value = c; m.inputs["To Max"].default_value = d
        L.new(mix.outputs["Result"], m.inputs["Value"])
        return m
    # c05: wide overlap (0.25..0.7) where BOTH teams work - no sudden switch
    cone = curve(0.2, 0.75, 0.0, 1.0, (100, 150))
    rod = curve(0.3, 0.85, 1.0, 0.02, (100, -100))   # rods ~saturated (resting) in bright light
    for src, sock, loc in ((cone, "cone_on", 350), (rod, "rod_on", -50)):
        m = n.new("ShaderNodeMath"); m.operation = "MULTIPLY"; m.location = (350, loc)
        L.new(src.outputs["Result"], m.inputs[0]); L.new(val["glow"].outputs[0], m.inputs[1])
        L.new(m.outputs[0], go.inputs[sock])
    L.new(mix.outputs["Result"], go.inputs["level"])
    return g


def cell_material(name, g, kind):
    m = C.principled(name, (0.5, 0.5, 0.5), 0.42)
    nt, L = m.node_tree, m.node_tree.links
    b = nt.nodes["Principled BSDF"]
    b.inputs["Subsurface Weight"].default_value = 0.15
    pos = nt.nodes.new("ShaderNodeAttribute"); pos.attribute_name = "cell_pos"; pos.location = (-1100, 200)
    rnd = nt.nodes.new("ShaderNodeAttribute"); rnd.attribute_name = "cell_rand"; rnd.location = (-1100, -50)
    gm = nt.nodes.new("ShaderNodeAttribute"); gm.attribute_name = "glow_mask"; gm.location = (-1100, -250)
    sx = nt.nodes.new("ShaderNodeSeparateXYZ"); sx.location = (-900, 200); L.new(pos.outputs["Vector"], sx.inputs[0])
    gn = nt.nodes.new("ShaderNodeGroup"); gn.node_tree = g; gn.location = (-700, 200)
    L.new(sx.outputs["X"], gn.inputs["cell_x"])
    on = gn.outputs["cone_on" if kind == "cone" else "rod_on"]
    var = nt.nodes.new("ShaderNodeMapRange"); var.location = (-700, -50)
    var.inputs["To Min"].default_value = 0.75; var.inputs["To Max"].default_value = 1.2
    L.new(rnd.outputs["Fac"], var.inputs["Value"])
    s1 = nt.nodes.new("ShaderNodeMath"); s1.operation = "MULTIPLY"; s1.location = (-450, 100)
    L.new(on, s1.inputs[0]); L.new(var.outputs["Result"], s1.inputs[1])
    s2 = nt.nodes.new("ShaderNodeMath"); s2.operation = "MULTIPLY"; s2.location = (-250, 100)
    L.new(s1.outputs[0], s2.inputs[0]); L.new(gm.outputs["Fac"], s2.inputs[1])
    s3 = nt.nodes.new("ShaderNodeMath"); s3.operation = "MULTIPLY"; s3.location = (-80, 100)
    s3.inputs[1].default_value = 6.0 if kind == "cone" else 1.5
    L.new(s2.outputs[0], s3.inputs[0]); L.new(s3.outputs[0], b.inputs["Emission Strength"])
    if kind == "cone":
        col = nt.nodes.new("ShaderNodeAttribute"); col.attribute_name = "cone_col"; col.location = (-700, 450)
        L.new(col.outputs["Color"], b.inputs["Emission Color"])
        # body keeps a hint of its colour when asleep (night) - a dark, desaturated version
        dk = nt.nodes.new("ShaderNodeMix"); dk.data_type = "RGBA"; dk.location = (-350, 450)
        dk.inputs["Factor"].default_value = 0.75; dk.inputs["B"].default_value = (0.08, 0.08, 0.09, 1)
        L.new(col.outputs["Color"], dk.inputs["A"]); L.new(dk.outputs["Result"], b.inputs["Base Color"])
    else:
        b.inputs["Base Color"].default_value = (0.1, 0.1, 0.11, 1)     # resting rods stay dark
        b.inputs["Emission Color"].default_value = (0.78, 0.82, 0.9, 1)   # pale grey: no colour info
    m["note"] = "Glow = this cell type is doing the work (stylized). Driven by NG_ShiftLevel / CTRL_Shift."
    return m


def main():
    sc = C.reset()
    root_c = C.collection("ASSET_retina_cells")
    cell_c = C.collection("RET_Cells", root_c)
    env_c = C.collection("RET_Environment", root_c)
    anc_c = C.collection("RET_Anchors", root_c)
    R = C.empty("ASSET_retina_cells_Root", root_c, kind="ARROWS", size=1.0)
    R["scale_note"] = "Stylized giant scale: rod ~1.5 m. Real photoreceptors are a few micrometres wide."
    ctrl = C.empty("CTRL_Shift", anc_c, loc=(0, -HALF_Y - 1.5, 2.0), parent=R, kind="SPHERE", size=0.3)
    C.prop(ctrl, "light_level", 1.0, "1 = siang (kerucut), 0.5 = senja/mesopik (dua-duanya), 0 = malam (batang)", 0.0, 1.0)
    C.prop(ctrl, "sweep_mix", 0.0, "0 = light_level rata; 1 = garis siang/malam bergerak di sumbu X", 0.0, 1.0)
    C.prop(ctrl, "sweep_pos", 0.0, "Posisi X garis siang/malam (x lebih kecil = siang)", -12.0, 12.0)
    C.prop(ctrl, "sweep_width", 2.5, "Lebar pita senja (m)", 0.1, 10.0)
    C.prop(ctrl, "glow", 1.0, "Pengali emisi keseluruhan", 0.0, 2.0)

    # hex lattice in axial coords; cones on the index-7 sub-lattice ((q + 3r) % 7 == 0)
    rods, cones, cone_cols = [], [], []
    rmax = int(HALF_Y / (SPACING * math.sqrt(3) / 2)) + 1
    for r in range(-rmax, rmax + 1):
        for q in range(-80, 81):
            x = SPACING * (q + r / 2.0); y = SPACING * (math.sqrt(3) / 2) * r
            if abs(x) > HALF_X or abs(y) > HALF_Y:
                continue
            jx, jy = rng.uniform(-0.015, 0.015), rng.uniform(-0.015, 0.015)
            if (q + 3 * r) % 7 == 0:
                cones.append((x + jx, y + jy))
                t = rng.random(); acc = 0
                for col, w in CONE_COLORS:
                    acc += w
                    if t <= acc:
                        cone_cols.append(col); break
            else:
                rods.append((x + jx, y + jy))
    g = shift_group(ctrl)
    rod_o = tile("RET_Rods", cell_c, ROD, 10, ROD_GLOW_FROM, rods, cell_material("MAT_Rod", g, "rod"))
    cone_o = tile("RET_Cones", cell_c, CONE, 14, CONE_GLOW_FROM, cones, cell_material("MAT_Cone", g, "cone"), cone_cols)
    for o in (rod_o, cone_o):
        C.keep_parent(o, R)
    print("CELLS rods", len(rods), "cones", len(cones), "ratio", round(len(rods) / len(cones), 2))

    # pigment layer (RPE) floor
    fl = C.prim("plane", "RET_PigmentFloor", env_c, size=1, location=(0, 0, 0)); fl.scale = (HALF_X * 2 + 30, HALF_Y * 2 + 30, 1)
    C.apply_scale(fl)
    mf = C.principled("MAT_RetPigment", (0.07, 0.022, 0.018), 0.7)
    nt = mf.node_tree; tc = C.node(nt, "ShaderNodeTexCoord", loc=(-800, 0))
    vor = C.node(nt, "ShaderNodeTexVoronoi", loc=(-600, 0), Scale=3.3)
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    bump = C.node(nt, "ShaderNodeBump", loc=(-300, -200), Strength=0.4)
    nt.links.new(vor.outputs["Distance"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], nt.nodes["Principled BSDF"].inputs["Normal"])
    C.assign(fl, mf); C.keep_parent(fl, R)

    # lights: warm 'day' key fades with light_level, cool 'night' rim rises
    day_d = bpy.data.lights.new("LIGHT_RetDay", "SUN"); day_d.color = (1.0, 0.9, 0.75); day_d.angle = deg(10)
    day = bpy.data.objects.new("LIGHT_RetDay", day_d); env_c.objects.link(day); day.rotation_euler = (deg(30), 0, deg(25))
    C.drive(day_d, "energy", None, ctrl, "light_level", "0.08 + 0.55*var")
    nite_d = bpy.data.lights.new("LIGHT_RetNight", "SUN"); nite_d.color = (0.55, 0.65, 1.0); nite_d.angle = deg(15)
    nite = bpy.data.objects.new("LIGHT_RetNight", nite_d); env_c.objects.link(nite); nite.rotation_euler = (deg(55), 0, deg(-140))
    C.drive(nite_d, "energy", None, ctrl, "light_level", "0.25*(1-var) + 0.03")
    for o in (day, nite):
        C.keep_parent(o, R)
    w = bpy.data.worlds.new("WORLD_Retina"); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (0.03, 0.008, 0.012, 1)
    C.drive(bg.inputs["Strength"], "default_value", None, ctrl, "light_level", "0.3 + 0.3*var")

    for n, p in {"ANCHOR_FieldCenter": (0, 0, 0), "ANCHOR_CamTopHigh": (0, 0, 24), "ANCHOR_CamTopLow": (0, -0.5, 5.5),
                 "ANCHOR_CamEyeLevel": (0.3, -HALF_Y - 1.2, 1.7), "ANCHOR_CamPullback": (0, -HALF_Y - 6, 7.5),
                 "ANCHOR_SampleCone": (cones[len(cones) // 2][0], cones[len(cones) // 2][1], 1.0)}.items():
        C.empty(n, anc_c, loc=p, parent=R, size=0.3)
    sc.eevee.taa_render_samples = 32
    C.stats(root_c)
    C.save(A / "ASSET_retina_cells.blend")


main()
