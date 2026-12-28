"""SET_forest_floor: 1 m x 1 m patch of humid tropical forest floor (1 BU = 1 cm) + background collection.
- Gentle undulating soil (height = ground_z(x, y), same function used to seat litter/pebbles/twigs).
- Leaf litter (deterministic scatter, linked mesh data, 4 colour states), twigs, pebbles.
- A cleared ANT TRAIL band along PATH_ant_trail (S04/S14 'jalan semut') with no litter on it.
- SET_rainforest_bg: distant trunks, buttress roots, fern clumps for depth (stylized, out-of-focus use).
Empties: ATT_sapling_spot (where PROP_sapling is placed), ATT_trail_start/end, ATT_nest_entrance.
Run: blender -b -P scripts/build_forest_floor.py
"""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bmesh
import bpy
from mathutils import Matrix, Vector
from sz_common import *  # noqa
from sz_plants import leaf_material, vein_material, make_leaf, _tube

sc = reset()
rnd = random.Random(42)
root = collection("SET_forest_floor")
litter = collection("SET_forest_floor_litter", root)
att = collection("SET_forest_floor_attach", root)
bg = collection("SET_rainforest_bg")

SIZE = 100.0  # 1 m


def ground_z(x, y):
    return (0.9 * math.sin(x * 0.045 + 0.7) * math.cos(y * 0.038) + 0.45 * math.sin(x * 0.13 + y * 0.09)
            + 0.18 * math.sin(x * 0.41) * math.sin(y * 0.37))


# trail: gentle S-curve across the patch (centre line in XY)
def trail_xy(t):
    return Vector((-55 + 110 * t, 14 * math.sin(t * math.pi * 1.4) - 10, 0))


TRAIL_PTS = [trail_xy(k / 60) for k in range(61)]


def trail_dist(x, y):
    return min((Vector((x, y, 0)) - p).length for p in TRAIL_PTS[::2])


# ---------- soil ----------
def soil_mat():
    m = bpy.data.materials.new("MAT_soil"); m.use_nodes = True
    nt, L = m.node_tree, m.node_tree.links
    b = nt.nodes["Principled BSDF"]
    tc = node(nt, "ShaderNodeTexCoord", loc=(-1400, 0))
    n1 = node(nt, "ShaderNodeTexNoise", loc=(-1100, 200), Scale=0.08, Detail=8.0, Roughness=0.6)
    n2 = node(nt, "ShaderNodeTexVoronoi", loc=(-1100, -200), Scale=1.5)
    L.new(tc.outputs["Object"], n1.inputs["Vector"]); L.new(tc.outputs["Object"], n2.inputs["Vector"])
    r = ramp(nt, [(0.3, (0.025, 0.017, 0.01)), (0.55, (0.06, 0.04, 0.022)), (0.75, (0.09, 0.075, 0.04))], loc=(-800, 200))
    L.new(n1.outputs["Fac"], r.inputs["Fac"])
    # moss tint in low spots (vertex colour 'moss' painted below)
    va = nt.nodes.new("ShaderNodeVertexColor"); va.layer_name = "moss"; va.location = (-800, 450)
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.location = (-450, 300)
    mx.inputs["B"].default_value = (0.05, 0.1, 0.02, 1)
    sep = nt.nodes.new("ShaderNodeSeparateColor"); sep.location = (-650, 450)
    L.new(va.outputs["Color"], sep.inputs[0]); L.new(sep.outputs[0], mx.inputs["Factor"])
    L.new(r.outputs["Color"], mx.inputs["A"]); L.new(mx.outputs["Result"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.85
    mg = nt.nodes.new("ShaderNodeMath"); mg.operation = "MULTIPLY"; mg.location = (-650, -200); mg.inputs[1].default_value = 1.0
    L.new(n2.outputs["Distance"], mg.inputs[0])
    bp = node(nt, "ShaderNodeBump", loc=(-200, -400), Strength=0.6, Distance=0.15)
    L.new(mg.outputs[0], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"])
    m.diffuse_color = (0.05, 0.035, 0.02, 1)
    return m


bm = bmesh.new()
N = 160
vs = [[bm.verts.new((-SIZE / 2 + SIZE * i / N, -SIZE / 2 + SIZE * j / N, 0)) for j in range(N + 1)] for i in range(N + 1)]
for i in range(N):
    for j in range(N):
        bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
for v in bm.verts:
    x, y = v.co.x, v.co.y
    d = trail_dist(x, y)
    tr = max(0.0, 1 - d / 3.0)  # trail is a slightly worn groove
    v.co.z = ground_z(x, y) - 0.15 * tr
me = bpy.data.meshes.new("forest_soil"); bm.to_mesh(me); bm.free()
for p in me.polygons:
    p.use_smooth = True
soil = bpy.data.objects.new("forest_soil", me); root.objects.link(soil); assign(soil, soil_mat())
ca = me.color_attributes.new("moss", "FLOAT_COLOR", "POINT")
for k, v in enumerate(me.vertices):
    m_ = max(0.0, -v.co.z) * 0.9 * (0.5 + 0.5 * math.sin(v.co.x * 0.3) * math.cos(v.co.y * 0.27))
    if trail_dist(v.co.x, v.co.y) < 3.5:
        m_ = 0.0
    ca.data[k].color = (min(1.0, m_), 0, 0, 1)

# ---------- leaf litter ----------
lit_mats = [leaf_material("MAT_litter_brown", (0.1, 0.05, 0.02), (0.13, 0.07, 0.03)),
            leaf_material("MAT_litter_dark", (0.06, 0.035, 0.018), (0.08, 0.05, 0.03)),
            leaf_material("MAT_litter_yellow", (0.22, 0.14, 0.04), (0.26, 0.17, 0.06)),
            leaf_material("MAT_litter_green_old", (0.06, 0.07, 0.025), (0.09, 0.09, 0.04), dry=0.5)]
vm = vein_material("MAT_litter_vein", (0.2, 0.13, 0.06))
protos = []
for k in range(6):
    ln = rnd.uniform(5.0, 12.0)
    o, _ = make_leaf(f"litter_proto_{k}", litter, length=ln, width=ln * rnd.uniform(0.35, 0.5), droop=rnd.uniform(-0.6, 0.8),
                     cup=rnd.uniform(0.5, 1.4), curl=rnd.uniform(-0.9, 0.9), shape=rnd.choice(["ovate", "lance"]),
                     veins=False, res=(24, 8), thickness=0.02, mat=lit_mats[0])
    o.hide_render = o.hide_viewport = True
    protos.append(o)
count = 0
for k in range(520):
    x, y = rnd.uniform(-SIZE / 2 + 3, SIZE / 2 - 3), rnd.uniform(-SIZE / 2 + 3, SIZE / 2 - 3)
    p = rnd.choice(protos)
    if trail_dist(x, y) < 2.5 + p["leaf_length"] * 0.55:  # whole leaf must stay off the trail
        continue
    o = bpy.data.objects.new(f"litter_{k:03d}", p.data.copy() if k % 9 == 0 else p.data)
    litter.objects.link(o)
    o.modifiers.new("Solidify", "SOLIDIFY").thickness = 0.02
    mat = lit_mats[2] if k % 11 == 0 else rnd.choice([lit_mats[0], lit_mats[1], lit_mats[1], lit_mats[3]])
    o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = mat
    ln = p["leaf_length"]
    o.matrix_world = (Matrix.Translation((x, y, ground_z(x, y) + 0.05 + 0.03 * (k % 5)))
                      @ Matrix.Rotation(rnd.uniform(0, 6.283), 4, "Z") @ Matrix.Rotation(rnd.uniform(-0.12, 0.12), 4, "X")
                      @ Matrix.Translation((0, -ln / 2, 0)))
    count += 1

# ---------- twigs & pebbles ----------
M_TWIG = principled("MAT_twig", (0.1, 0.07, 0.04), rough=0.8)
M_PEB = principled("MAT_pebble", (0.18, 0.16, 0.13), rough=0.75)
for k in range(28):
    x, y = rnd.uniform(-45, 45), rnd.uniform(-45, 45)
    if trail_dist(x, y) < 4:
        continue
    a = rnd.uniform(0, 6.283); ln = rnd.uniform(4, 18)
    pts = []
    for s in range(9):
        u = s / 8
        px, py = x + math.cos(a) * ln * u, y + math.sin(a) * ln * u + 0.6 * math.sin(u * 5 + k)
        pts.append(Vector((px, py, ground_z(px, py) + 0.25)))
    _tube(f"twig_{k:02d}", root, pts, rnd.uniform(0.15, 0.35), 0.08, M_TWIG, None)
for k in range(45):
    x, y = rnd.uniform(-48, 48), rnd.uniform(-48, 48)
    if trail_dist(x, y) < 2.5:
        continue
    o = prim("ico", f"pebble_{k:02d}", root, subdivisions=2, radius=1, location=(x, y, ground_z(x, y)))
    s_ = rnd.uniform(0.2, 0.9); o.scale = (s_, s_ * rnd.uniform(0.7, 1.1), s_ * 0.55)
    o.rotation_euler = (0, 0, rnd.uniform(0, 3)); assign(o, M_PEB)

# ---------- trail path + attachment points ----------
cu = bpy.data.curves.new("PATH_ant_trail", "CURVE"); cu.dimensions = "3D"
sp = cu.splines.new("POLY"); sp.points.add(len(TRAIL_PTS) - 1)
for k, p in enumerate(TRAIL_PTS):
    sp.points[k].co = (p.x, p.y, ground_z(p.x, p.y) - 0.15 + 0.12, 1)
path = bpy.data.objects.new("PATH_ant_trail", cu); att.objects.link(path); path.hide_render = True
for nm, t in (("ATT_trail_start", 0.0), ("ATT_trail_end", 1.0)):
    p = trail_xy(t); empty(nm, att, (p.x, p.y, ground_z(p.x, p.y)), size=2)
ne = trail_xy(0.02); empty("ATT_nest_entrance", att, (ne.x, ne.y, ground_z(ne.x, ne.y)), kind="CIRCLE", size=2.5)
sx, sy = 8.0, 6.0  # sapling stands next to the trail (spores fall onto it, claim c12)
empty("ATT_sapling_spot", att, (sx, sy, ground_z(sx, sy)), kind="ARROWS", size=4)

# ---------- background rainforest (depth layers) ----------
M_FERN = leaf_material("MAT_fern", (0.04, 0.12, 0.03), (0.08, 0.16, 0.05))
M_BARK = principled("MAT_bark", (0.09, 0.075, 0.055), rough=0.9)
nt = M_BARK.node_tree
bn = node(nt, "ShaderNodeTexNoise", loc=(-900, -300), Scale=0.05, Detail=6.0)
bmp = node(nt, "ShaderNodeBump", loc=(-400, -400), Strength=0.8, Distance=3.0)
nt.links.new(bn.outputs["Fac"], bmp.inputs["Height"]); nt.links.new(bmp.outputs["Normal"], nt.nodes["Principled BSDF"].inputs["Normal"])
M_MOSS = principled("MAT_bg_moss", (0.06, 0.12, 0.03), rough=0.9)
TRUNKS = [(-160, 320, 28), (90, 420, 45), (260, 260, 22), (-330, 520, 60), (40, 700, 80), (-90, 220, 14),
          (180, 900, 55), (-220, 1100, 70), (420, 600, 35), (-480, 300, 25)]
for k, (x, y, r) in enumerate(TRUNKS):
    # flared trunk: radius grows toward the ground (smooth buttress silhouette instead of boxes)
    bmt = bmesh.new()
    rings, segs, Ht = 28, 28, 1600
    prev = None
    for i in range(rings + 1):
        z = Ht * (i / rings) ** 1.6
        flare = 1 + 1.6 * math.exp(-z / (r * 1.2))
        ring = []
        for j in range(segs):
            a = 2 * math.pi * j / segs
            lobes = 1 + 0.35 * math.exp(-z / (r * 0.9)) * max(0.0, math.cos(4 * a + k))  # 4 root lobes near base
            rr = r * flare * lobes * (1 - 0.15 * i / rings)
            ring.append(bmt.verts.new((x + math.cos(a) * rr, y + math.sin(a) * rr, z - 2)))
        if prev:
            for j in range(segs):
                bmt.faces.new((prev[j], prev[(j + 1) % segs], ring[(j + 1) % segs], ring[j]))
        prev = ring
    me_t = bpy.data.meshes.new(f"bg_trunk_{k}"); bmt.to_mesh(me_t); bmt.free()
    for p in me_t.polygons:
        p.use_smooth = True
    t = bpy.data.objects.new(f"bg_trunk_{k}", me_t); bg.objects.link(t); assign(t, M_BARK)
    if k % 2 == 0:  # hanging vine
        pts = [Vector((x + r * 0.9 + 6 * math.sin(s * 0.7), y - r * 0.5, 1400 - s * 85)) for s in range(16)]
        _tube(f"bg_vine_{k}", bg, pts, 1.6, 1.0, M_MOSS, None)

# far ground: same height function, coarse, slightly below the hero patch (seamless continuation)
bmg = bmesh.new(); NG, GS = 90, 3600.0
gv = [[bmg.verts.new((-GS / 2 + GS * i / NG, -GS / 2 + GS * j / NG + 1200, 0)) for j in range(NG + 1)] for i in range(NG + 1)]
for i in range(NG):
    for j in range(NG):
        bmg.faces.new((gv[i][j], gv[i + 1][j], gv[i + 1][j + 1], gv[i][j + 1]))
for v in bmg.verts:
    inside = max(abs(v.co.x), abs(v.co.y)) < SIZE / 2
    v.co.z = ground_z(v.co.x, v.co.y) - (0.6 if inside else 0.05) + 0.004 * max(0.0, v.co.y - 200) ** 1.0 * 0
me_g = bpy.data.meshes.new("bg_ground"); bmg.to_mesh(me_g); bmg.free()
for p in me_g.polygons:
    p.use_smooth = True
gnd = bpy.data.objects.new("bg_ground", me_g); bg.objects.link(gnd); assign(gnd, soil.data.materials[0])
# sparse litter on the far ground (linked data, cheap)
for k in range(900):
    x, y = rnd.uniform(-600, 600), rnd.uniform(-300, 900)
    if max(abs(x), abs(y)) < SIZE / 2 + 2:
        continue
    p = rnd.choice(protos)
    o = bpy.data.objects.new(f"bg_litter_{k:03d}", p.data); bg.objects.link(o)
    o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = rnd.choice(lit_mats[:2] + lit_mats[3:])
    o.matrix_world = (Matrix.Translation((x, y, ground_z(x, y) + 0.05)) @ Matrix.Rotation(rnd.uniform(0, 6.283), 4, "Z")
                      @ Matrix.Diagonal((1.6, 1.6, 1.6, 1)))
fern_proto, _ = make_leaf("bg_fern_frond", bg, length=60, width=14, droop=20, cup=2, shape="lance", veins=False, res=(30, 6), thickness=0.2, mat=M_FERN)
fern_proto.hide_render = fern_proto.hide_viewport = True
for k in range(26):
    cx, cy = rnd.uniform(-260, 260), rnd.uniform(70, 420)
    for j in range(7):
        o = bpy.data.objects.new(f"bg_fern_{k:02d}_{j}", fern_proto.data); bg.objects.link(o)
        o.matrix_world = (Matrix.Translation((cx, cy, 0)) @ Matrix.Rotation(j * 0.9 + k, 4, "Z")
                          @ Matrix.Rotation(-0.6, 4, "X"))

# preview world: humid green-grey haze (Phase 7 replaces lighting)
w = bpy.data.worlds.new("WORLD_forest_preview"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.32, 0.38, 0.3, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.9
sun = bpy.data.objects.new("LGT_preview_sun", bpy.data.lights.new("LGT_preview_sun", "SUN")); root.objects.link(sun)
sun.data.energy = 3.0; sun.data.color = (1.0, 0.95, 0.85); sun.rotation_euler = (math.radians(25), 0, math.radians(30))
sun["note"] = "preview only; Phase 7 owns lighting"

print(f"LITTER {count}")
stats(root); stats(bg)
save(pathlib.Path(__file__).resolve().parents[1] / "assets" / "SET_forest_floor.blend")
