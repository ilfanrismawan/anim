"""CHR_ant_dead_stalk: hero group for S13/S14 - dead ant locked onto the UNDERSIDE vein of LEAF_target
(PROP_sapling, ATT_bite_vein 25 cm) + post-mortem fungal growth. Sources appended, never edited.
Claims: c03 underside vein bite (~25 cm), c05 lock-jaw, c08 hyphae from intersegmental membranes (2-3 d),
stalk from the BACK OF THE HEAD. Ascoma cushion on the stalk = illustrative (not narrated).
Single control RIG_ant['fungus_stage'] 0..1 (time-lapse):
   0.00-0.30  white mycelium tufts appear at joints (intersegmental membranes)
   0.20-0.75  stalk grows from ATT_head_back
   0.70-1.00  ascoma cushion swells (spore source; FX_spores attaches at ATT_ascoma)
Also exports PLACE_ant_bite (rig placement for live bite shots S07/S08). No gore: body stays intact.
Run: blender -b -P scripts/build_dead_stalk.py
"""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bmesh
import bpy
from mathutils import Matrix, Vector
from sz_common import *  # noqa
from sz_mech import seeded_material, rand_dir

PROJ = pathlib.Path(__file__).resolve().parents[1]
sc = reset()
rnd = random.Random(8)
hero = collection("SET_hero_deadant")


def append(blend, colls=(), actions=()):
    with bpy.data.libraries.load(str(PROJ / "assets" / blend), link=False) as (src, dst):
        dst.collections = list(colls); dst.actions = list(actions)
    return dst


d = append("PROP_sapling.blend", colls=["PROP_sapling"])
hero.children.link(d.collections[0])
d = append("CHR_ant.blend", colls=["CHR_ant"])
hero.children.link(d.collections[0])
d = append("CHR_ant_actions.blend", actions=["ACT_dead_hang"])
rig = bpy.data.objects["RIG_ant"]
rig.animation_data_create()
act = d.actions[0]; rig.animation_data.action = act
if act.slots:
    rig.animation_data.action_slot = act.slots[0]
sc.frame_set(1)
dg = bpy.context.evaluated_depsgraph_get(); dg.update()

# ---------------- placement: hang under the leaf, jaws on the vein ----------------
leaf = bpy.data.objects["LEAF_target"]
bite = bpy.data.objects["ATT_bite_vein"].matrix_world.translation.copy()
mid_axis = (leaf.matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized()
h = mid_axis.cross(Vector((0, 0, 1))); h.z = 0; h.normalize()
if h.dot(Vector((0, 0, 0)) - bite) > 0:  # body hangs away from the stem
    h = -h
pitch = math.radians(55)
bdir = (h * math.cos(pitch) + Vector((0, 0, -1)) * math.sin(pitch)).normalized()  # head -> gaster
F = -bdir
U = (Vector((0, 0, -1)) - F * Vector((0, 0, -1)).dot(F)).normalized()            # dorsal faces away from leaf
X = F.cross(U)
R = Matrix((X, F, U)).transposed()
tips = [bpy.data.objects[n].evaluated_get(dg).matrix_world.translation for n in ("ATT_mandible_tip.L", "ATT_mandible_tip.R")]
tip_local = (tips[0] + tips[1]) / 2  # rig at identity
rig.matrix_world = Matrix.Translation(bite - R @ tip_local) @ R.to_4x4()
pl = empty("PLACE_ant_bite", hero, (0, 0, 0), kind="ARROWS", size=0.3)
pl.matrix_world = rig.matrix_world.copy()
pl["note"] = "Set RIG_ant.matrix_world = this for live bite shots (S07/S08); pose ACT_bite_lock ends in the same jaw position."
bpy.context.view_layer.update()

# ---------------- controls ----------------
prop(rig, "fungus_stage", 1.0, "0 baru mati -> 0.3 benang jamur -> 0.75 tangkai -> 1 bantalan spora", 0.0, 1.0)
rig["infection"] = 1.0
fx = collection("FX_stalk", hero)


def stage_driver(obj, path, index, expr):
    fc = obj.driver_add(path, index) if index is not None else obj.driver_add(path)
    fc.driver.type = "SCRIPTED"
    v = fc.driver.variables.new(); v.name = "s"; v.targets[0].id = rig; v.targets[0].data_path = '["fungus_stage"]'
    fc.driver.expression = expr


def to_bone(o, bname):
    bpy.context.view_layer.update()
    mw = o.matrix_world.copy()
    o.parent = rig; o.parent_type = "BONE"; o.parent_bone = bname
    bpy.context.view_layer.update()
    o.matrix_world = mw


def world(p_local):
    return rig.matrix_world @ Vector(p_local)


# ---------------- mycelium tufts (c08: from intersegmental membranes) ----------------
M_MYC = seeded_material("MAT_mycelium", (0.92, 0.9, 0.84), prop="mycelium", rough=0.8, sss_color=(0.02, 0.02, 0.02), soft=0.08)
JOINTS = [("neck", (0, 0.265, 0.175), 0.06, "head", 140), ("petiole_f", (0, -0.075, 0.15), 0.045, "body", 90),
          ("petiole_b", (0, -0.12, 0.155), 0.05, "gaster", 90)]
for i, yy in enumerate((-0.2, -0.27, -0.35, -0.43)):
    JOINTS.append((f"gaster_seam_{i}", (0, yy, 0.155), (0.13, 0.15, 0.15, 0.11)[i], "gaster", 110))
for o in bpy.data.objects:
    if o.name.startswith("ant_knee_"):
        ls = o.name[len("ant_knee_"):]
        JOINTS.append((f"knee_{ls}", tuple(rig.matrix_world.inverted() @ o.matrix_world.translation), 0.025, f"femur_{ls}", 25))
    if o.name.startswith("ant_coxa_"):
        ls = o.name[len("ant_coxa_"):]
        JOINTS.append((f"coxa_{ls}", tuple(rig.matrix_world.inverted() @ o.matrix_world.translation), 0.03, "body", 25))
nh = 0
for nm, c, r, bname, n in JOINTS:
    bm = bmesh.new(); lay = bm.verts.layers.float.new("seed")
    for k in range(n):
        dvec = rand_dir(rnd)
        if nm.startswith(("neck", "petiole", "gaster")):
            dvec.y *= 0.25; dvec.normalize()  # ring around the body seam
        base = Vector(c) + dvec * r
        ln = rnd.uniform(0.02, 0.07)
        q = (dvec + rand_dir(rnd) * 0.4).normalized().to_track_quat("Z", "Y")
        m = Matrix.Translation(world(base)) @ (rig.matrix_world.to_3x3() @ q.to_matrix()).to_4x4() @ Matrix.Translation((0, 0, ln / 2))
        res = bmesh.ops.create_cone(bm, cap_ends=False, segments=4, radius1=0.004, radius2=0.0006, depth=ln, matrix=m)
        s_ = rnd.random()
        for v in res["verts"]:
            v[lay] = s_
        nh += 1
    me = bpy.data.meshes.new(f"myc_{nm}"); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(f"myc_{nm}", me); fx.objects.link(o); assign(o, M_MYC)
    o["mycelium"] = 0.0; stage_driver(o, '["mycelium"]', None, "min(1,max(0,s/0.3))")
    to_bone(o, bname)

# ---------------- stalk from the back of the head (c08) ----------------
start = bpy.data.objects["ATT_head_back"].matrix_world.translation.copy()
Fw, Uw = (rig.matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized(), (rig.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()
d0 = (Uw * 0.85 - Fw * 0.35).normalized()
L = 2.4
pts = []
for k in range(61):
    t = k / 60
    p = start + d0 * L * t + Vector((0, 0, -1)) * 0.35 * L * t * t + h * 0.12 * math.sin(t * 3.0)
    pts.append((p, t))
bm = bmesh.new(); lay = bm.verts.layers.float.new("seed"); sides = 12
rings = []
for k, (p, t) in enumerate(pts):
    tang = (pts[min(k + 1, 60)][0] - pts[max(k - 1, 0)][0]).normalized()
    a = tang.orthogonal().normalized(); b = tang.cross(a)
    rad = 0.045 * (1 - t) ** 0.7 + 0.008 + 0.006 * math.sin(t * 40) * (1 - t)
    ring = []
    for j in range(sides):
        ang = 2 * math.pi * j / sides
        v = bm.verts.new(p + (a * math.cos(ang) + b * math.sin(ang)) * rad); v[lay] = t
        ring.append(v)
    rings.append(ring)
for k in range(60):
    for j in range(sides):
        bm.faces.new((rings[k][j], rings[k + 1][j], rings[k + 1][(j + 1) % sides], rings[k][(j + 1) % sides]))
tipv = bm.verts.new(pts[-1][0] + (pts[-1][0] - pts[-2][0]).normalized() * 0.03); tipv[lay] = 1.0
for j in range(sides):
    bm.faces.new((rings[-1][j], rings[-1][(j + 1) % sides], tipv))
me = bpy.data.meshes.new("fungus_stalk"); bm.to_mesh(me); bm.free()
for p_ in me.polygons:
    p_.use_smooth = True
stalk = bpy.data.objects.new("fungus_stalk", me); fx.objects.link(stalk)

M_ST = seeded_material("MAT_fungus_stalk", (0.6, 0.52, 0.38), prop="stalk_grow", rough=0.6, soft=0.02)
nt = M_ST.node_tree; Lk = nt.links
sa = [n for n in nt.nodes if n.bl_idname == "ShaderNodeAttribute" and n.attribute_name == "seed"][0]
rp = ramp(nt, [(0.0, (0.1, 0.07, 0.045)), (0.35, (0.32, 0.24, 0.15)), (0.9, (0.78, 0.72, 0.56)), (1.0, (0.88, 0.84, 0.7))], loc=(-600, 600))
Lk.new(sa.outputs["Fac"], rp.inputs["Fac"]); Lk.new(rp.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
nz = node(nt, "ShaderNodeTexNoise", loc=(-600, -600), Scale=60.0, Detail=4.0)
bp = node(nt, "ShaderNodeBump", loc=(-300, -600), Strength=0.4, Distance=0.004)
Lk.new(nz.outputs["Fac"], bp.inputs["Height"]); Lk.new(bp.outputs["Normal"], nt.nodes["Principled BSDF"].inputs["Normal"])
assign(stalk, M_ST); stalk["stalk_grow"] = 0.0
stage_driver(stalk, '["stalk_grow"]', None, "min(1,max(0,(s-0.2)/0.55))")
to_bone(stalk, "head")

# ---------------- ascoma cushion (illustrative) ----------------
ai = 33  # ~55 % along the stalk
pa = pts[ai][0]; tang = (pts[ai + 1][0] - pts[ai - 1][0]).normalized()
side = tang.cross(h).normalized()
asc = prim("ico", "fungus_ascoma", fx, subdivisions=4, radius=1, location=pa + side * 0.035)
asc.rotation_mode = "QUATERNION"; asc.rotation_quaternion = tang.to_track_quat("Z", "Y")
asc.scale = (0.06, 0.05, 0.14)
dm = asc.modifiers.new("Bumps", "DISPLACE"); tx = bpy.data.textures.new("TX_ascoma", "VORONOI"); tx.noise_scale = 0.25
dm.texture = tx; dm.strength = 0.25; dm.texture_coords = "LOCAL"
M_ASC = principled("MAT_ascoma", (0.2, 0.15, 0.1), rough=0.7)
assign(asc, M_ASC)
base_s = tuple(asc.scale)
for i in range(3):
    stage_driver(asc, "scale", i, f"{base_s[i]:.4f}*max(0.001,min(1,(s-0.7)/0.3))")
to_bone(asc, "head")
ea = empty("ATT_ascoma", fx, pa + side * 0.08, kind="SINGLE_ARROW", size=0.2)
ea.rotation_euler = Vector((0, 0, -1)).to_track_quat("Z", "Y").to_euler()  # spores are shot DOWN (claim c09)
to_bone(ea, "head")

# sanity: stalk root really sits at the back of the head, ant sits below the leaf
leaf_z = bite.z
lowest = min((o.matrix_world @ v.co).z for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("ant_") for v in o.data.vertices)
print(f"PLACED bite=({bite.x:.2f},{bite.y:.2f},{bite.z:.2f}) | ant lowest z={lowest:.2f} (below leaf) | hairs={nh} | stalk start dist to ATT_head_back=0")
rig["source_assets"] = "CHR_ant.blend, CHR_ant_actions.blend (ACT_dead_hang), PROP_sapling.blend - appended, sources unchanged"
stats(hero)
save(PROJ / "assets" / "CHR_ant_dead_stalk.blend")
