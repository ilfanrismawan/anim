"""CHR_ant_cutaway: NON-DESTRUCTIVE derivative of assets/CHR_ant.blend (appended, source file untouched).
Adds the internal mechanism for S08-S12 (claims c05, c06, c07, c17):
  - mandible closer muscles (fiber bundles, L/R) with atrophy control      -> c05 (lock-jaw)
  - leg (femur) + thorax muscles                                            -> c06 (fungus in legs)
  - brain (central body, optic lobes, mushroom-body calyces, antennal lobes) -> c06/c17 (NOT invaded)
  - fungal hyphal-body clouds in head / thorax / legs / gaster; a dense shell
    JUST OUTSIDE the brain and zero cells inside it                         -> c06
  - simple gut (oesophagus + crop) for orientation
New controls on RIG_ant (this file only):
  shell_reveal 0..1  x-ray fade of the exoskeleton (fresnel rim stays)
  explode      0..1  shell pieces drift outward (S09 exploded_flight)
  fungus_amount 0..1 fraction of fungal cells visible (seeded, deterministic)
  muscle_atrophy 0..1 mandible muscles shrink & darken (S08)
  brain_glow   0..1  cold-blue emission on the brain (S11 payoff)
SCALE NOTE: fungal cells are drawn ~10x larger than real (~10 um) so they read at ant scale. Illustrative.
Run: blender -b -P scripts/build_ant_cutaway.py
"""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bmesh
import bpy
from mathutils import Matrix, Vector
from sz_common import *  # noqa
from sz_mech import cell_cloud, seeded_material, xray_shell, in_ellipsoid, rand_in_ellipsoid, rand_dir

PROJ = pathlib.Path(__file__).resolve().parents[1]
sc = reset()
rnd = random.Random(2017)  # Fredericksen et al. 2017

with bpy.data.libraries.load(str(PROJ / "assets" / "CHR_ant.blend"), link=False) as (src, dst):
    dst.collections = ["CHR_ant"]
ant_coll = dst.collections[0]
sc.collection.children.link(ant_coll)
rig = bpy.data.objects["RIG_ant"]
inner = collection("CHR_ant_internal")
brain_c = collection("ASSET_ant_brain", inner)
fungus_c = collection("FX_fungus_cells", inner)


def to_bone(o, bname):
    bpy.context.view_layer.update()
    mw = o.matrix_world.copy()
    o.parent = rig; o.parent_type = "BONE"; o.parent_bone = bname
    bpy.context.view_layer.update()
    o.matrix_world = mw
    return o


# ---------------- controls ----------------
prop(rig, "shell_reveal", 0.0, "0 cangkang utuh -> 1 cangkang tembus (x-ray rim)", 0.0, 1.0)
prop(rig, "explode", 0.0, "0 rapat -> 1 cangkang terpisah ke luar (S09)", 0.0, 1.0)
prop(rig, "fungus_amount", 1.0, "fraksi sel jamur terlihat (0..1)", 0.0, 1.0)
prop(rig, "muscle_atrophy", 0.0, "0 otot rahang normal -> 1 atrofi (c05)", 0.0, 1.0)
prop(rig, "brain_glow", 0.0, "0 -> 1 otak berpendar biru dingin (S11)", 0.0, 1.0)

# ---------------- shell x-ray + explode ----------------
mats = {m.name: m for m in bpy.data.materials}
xr = {n: xray_shell(mats[n], n + "_xray") for n in ("MAT_ant_chitin", "MAT_ant_eye", "MAT_ant_joint", "MAT_ant_hair")}
body_c = Vector((0, 0.05, 0.16))
bpy.context.view_layer.update()
shell_objs = []
for o in list(ant_coll.all_objects):
    if o.type != "MESH" or not o.name.startswith("ant_") or o.name.startswith("ant_mandible"):
        continue
    for slot in o.material_slots:
        if slot.material and slot.material.name in xr:
            slot.material = xr[slot.material.name]
    o["shell_reveal"] = 0.0
    drive(o, '["shell_reveal"]', None, rig, "shell_reveal")
    # explode direction in the object's basis (bone) space
    wc = o.matrix_world.translation
    d = wc - body_c
    d = Vector((d.x * 1.6, d.y * 0.6, abs(d.z) + 0.05)).normalized()
    parent_m = (o.matrix_world @ o.matrix_basis.inverted()).to_3x3()
    dl = parent_m.inverted() @ d
    legs = any(k in o.name for k in ("coxa", "femur", "tibia", "tarsus", "knee", "antenna"))
    amt = 0.0 if legs else 0.18  # only the body capsule opens; limbs stay put (readable S09)
    for i in range(3):
        drive(o, "delta_location", i, rig, "explode", f"var*{amt * dl[i]:.5f}")
    shell_objs.append(o)

# ---------------- brain (c06/c17) ----------------
M_BRAIN = principled("MAT_ant_brain", (0.72, 0.8, 0.92), rough=0.35)
nb = M_BRAIN.node_tree.nodes["Principled BSDF"]
nb.inputs["Subsurface Weight"].default_value = 0.5; nb.inputs["Subsurface Radius"].default_value = (0.02, 0.03, 0.05)
nb.inputs["Emission Color"].default_value = (0.35, 0.6, 1.0, 1)
M_BRAIN["note"] = "Emission Strength driven by RIG_ant['brain_glow']"
_ei = [i for i, s in enumerate(nb.inputs) if s.name == "Emission Strength"][0]
fc = M_BRAIN.node_tree.driver_add(f'nodes["Principled BSDF"].inputs[{_ei}].default_value')  # Emission Strength
fc.driver.type = "SCRIPTED"
v = fc.driver.variables.new(); v.name = "var"; v.targets[0].id = rig; v.targets[0].data_path = '["brain_glow"]'
fc.driver.expression = "var*2.5"
BRAIN = [  # (name, center, radii)
    ("brain_central", Vector((0, 0.325, 0.195)), (0.042, 0.03, 0.032)),
    ("brain_calyx_L1", Vector((0.016, 0.305, 0.226)), (0.013, 0.012, 0.012)),
    ("brain_calyx_L2", Vector((0.03, 0.31, 0.22)), (0.012, 0.011, 0.011)),
    ("brain_calyx_R1", Vector((-0.016, 0.305, 0.226)), (0.013, 0.012, 0.012)),
    ("brain_calyx_R2", Vector((-0.03, 0.31, 0.22)), (0.012, 0.011, 0.011)),
    ("brain_optic_L", Vector((0.068, 0.355, 0.195)), (0.03, 0.018, 0.022)),
    ("brain_optic_R", Vector((-0.068, 0.355, 0.195)), (0.03, 0.018, 0.022)),
    ("brain_antennal_L", Vector((0.018, 0.355, 0.17)), (0.016, 0.016, 0.014)),
    ("brain_antennal_R", Vector((-0.018, 0.355, 0.17)), (0.016, 0.016, 0.014)),
    ("brain_subesoph", Vector((0, 0.335, 0.15)), (0.025, 0.02, 0.016)),
]
for nm, c, r in BRAIN:
    o = prim("sphere", nm, brain_c, segments=32, ring_count=16, radius=1, location=c)
    o.scale = r; assign(o, M_BRAIN); to_bone(o, "head")


def brain_d(p):
    return min(in_ellipsoid(p, c, r) for _, c, r in BRAIN)


def brain_gap(p):
    """Conservative metric clearance (BU) from point p to the nearest brain lobe surface."""
    return min((math.sqrt(in_ellipsoid(p, c, r)) - 1.0) * min(r) for _, c, r in BRAIN)


# ---------------- muscles ----------------
def muscle_mat(name, base=(0.55, 0.12, 0.1)):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt, L = m.node_tree, m.node_tree.links
    b = nt.nodes["Principled BSDF"]
    tc = node(nt, "ShaderNodeTexCoord", loc=(-1300, 0))
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.location = (-1000, 0); wv.bands_direction = "Z"
    wv.inputs["Scale"].default_value = 60.0; wv.inputs["Distortion"].default_value = 1.0
    L.new(tc.outputs["Generated"], wv.inputs["Vector"])
    r = ramp(nt, [(0.0, tuple(c * 0.7 for c in base)), (1.0, base)], loc=(-700, 0)); L.new(wv.outputs["Fac"], r.inputs["Fac"])
    oa = nt.nodes.new("ShaderNodeAttribute"); oa.attribute_type = "OBJECT"; oa.attribute_name = "muscle_atrophy"; oa.location = (-700, 300)
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.location = (-400, 100)
    mx.inputs["B"].default_value = (0.22, 0.1, 0.08, 1)
    L.new(oa.outputs["Fac"], mx.inputs["Factor"]); L.new(r.outputs["Color"], mx.inputs["A"]); L.new(mx.outputs["Result"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.4
    b.inputs["Subsurface Weight"].default_value = 0.3; b.inputs["Subsurface Radius"].default_value = (0.03, 0.01, 0.01)
    m.diffuse_color = (*base, 1)
    return m


M_MUSC = muscle_mat("MAT_ant_muscle")
M_TENDON = principled("MAT_ant_apodeme", (0.6, 0.5, 0.35), rough=0.4)
FIBERS = {"head": []}


def fiber_bundle(name, pairs, radius, bname, origin, atrophy=False):
    """pairs: list of (p0, p1) world points. One mesh, origin at `origin` (so scaling shrinks toward it)."""
    bm = bmesh.new()
    for p0, p1 in pairs:
        d = p1 - p0
        q = d.normalized().to_track_quat("Z", "Y")
        mat = Matrix.Translation((p0 + p1) / 2 - origin) @ q.to_matrix().to_4x4() @ Matrix.Diagonal((radius, radius, d.length / 2 + radius, 1))
        bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=8, radius=1.0, matrix=mat)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(name, me); inner.objects.link(o); o.location = origin
    assign(o, M_MUSC); o["muscle_atrophy"] = 0.0
    if atrophy:
        drive(o, '["muscle_atrophy"]', None, rig, "muscle_atrophy")
        for i in range(3):
            drive(o, "scale", i, rig, "muscle_atrophy", "1-0.42*var")
    to_bone(o, bname)
    return o


# mandible closer muscles: fibers from the posterior-lateral head wall to the apodeme near the mandible base
for s, side in ((1, "L"), (-1, "R")):
    apo = Vector((s * 0.045, 0.45, 0.13))
    pairs = []
    for k in range(170):
        u, w = rnd.random(), rnd.random()
        org = Vector((s * (0.06 + 0.07 * u), 0.255 + 0.1 * w, 0.095 + 0.13 * rnd.random()))
        if in_ellipsoid(org, Vector((0, 0.36, 0.165)), (0.135, 0.115, 0.09)) > 1.0 or brain_d(org) < 1.6:
            continue
        ins = apo + Vector((s * rnd.uniform(-0.012, 0.012), rnd.uniform(-0.03, 0.0), rnd.uniform(-0.015, 0.015)))
        pairs.append((org, ins))
        FIBERS["head"].append((org, ins))
    fiber_bundle(f"ant_mandible_muscle.{side}", pairs, 0.0095, "head", apo, atrophy=True)
    ap = prim("cone", f"ant_apodeme.{side}", inner, vertices=8, radius1=0.006, radius2=0.012, depth=0.06,
              location=apo + Vector((0, 0.01, 0)), rotation=(deg(-90), 0, 0))
    assign(ap, M_TENDON); to_bone(ap, f"mandible.{side}")

# femur muscles (+ fiber list for fungus placement)
LEGF = {}
for o in bpy.data.objects:
    if o.name.startswith("ant_femur_"):
        lg_side = o.name[len("ant_femur_"):]
        mw = o.matrix_world
        a = mw @ Vector((0, 0, -0.9)); b = mw @ Vector((0, 0, 0.9))
        LEGF[lg_side] = (a, b)
        pairs = [(a.lerp(b, 0.1) + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * 0.005,
                  a.lerp(b, 0.85) + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * 0.004) for _ in range(4)]
        fiber_bundle(f"ant_leg_muscle_{lg_side}", pairs, 0.0045, f"femur_{lg_side}", a)
# thorax: leg-moving muscles from mesosoma walls to coxae
tpairs = []
for k in range(30):
    s = 1 if k % 2 else -1
    org = Vector((s * rnd.uniform(0.0, 0.04), rnd.uniform(-0.04, 0.22), rnd.uniform(0.17, 0.22)))
    ins = Vector((s * 0.05, rnd.choice([0.17, 0.06, -0.04]) + rnd.uniform(-0.02, 0.02), 0.115))
    tpairs.append((org, ins))
fiber_bundle("ant_thorax_muscle", tpairs, 0.007, "body", Vector((0, 0.08, 0.15)))

# gut
M_GUT = principled("MAT_ant_gut", (0.75, 0.62, 0.4), rough=0.5)
eso = [Vector((0, 0.43, 0.15)), Vector((0, 0.33, 0.17)), Vector((0, 0.2, 0.16)), Vector((0, 0.0, 0.15)), Vector((0, -0.1, 0.16)), Vector((0, -0.2, 0.155))]
from sz_plants import _tube
g = _tube("ant_oesophagus", inner, eso, 0.007, 0.009, M_GUT, None); to_bone(g, "body")
crop = prim("sphere", "ant_crop", inner, segments=24, ring_count=12, radius=1, location=(0, -0.27, 0.155))
crop.scale = (0.07, 0.08, 0.06); assign(crop, M_GUT); to_bone(crop, "gaster")

# ---------------- fungal cells (c06) ----------------
M_FUNG = seeded_material("MAT_fungus_hyphal_body", (0.92, 0.84, 0.55), emit=0.15, sss_color=(0.02, 0.02, 0.01))
CL, CR = 0.016, 0.0045  # stylized hyphal body length / radius (~10x real)


def near_fiber_cells(fibers, n, spread):
    out = []
    for _ in range(n):
        p0, p1 = rnd.choice(fibers)
        t = rnd.random(); axis = (p1 - p0).normalized()
        perp = axis.cross(rand_dir(rnd)).normalized()
        c = p0.lerp(p1, t) + perp * rnd.uniform(0.6, 1.0) * spread
        d = (axis + rand_dir(rnd) * 0.35).normalized()  # cells align with fibers
        out.append((c, d))
    return out


def make_cloud(name, pts, bname, keep=lambda p: True):
    cells = []
    for c, d in pts:
        ln, r = CL * rnd.uniform(0.8, 1.25), CR * rnd.uniform(0.85, 1.15)
        ends = (c + d.normalized() * (ln / 2 + r), c - d.normalized() * (ln / 2 + r))
        if not keep(c) or any(brain_gap(e) < r + 0.004 for e in ends + (c,)):
            continue  # whole capsule must stay clear of every brain lobe (claim c06)
        cells.append((c, d, ln, r, rnd.random()))
    o = cell_cloud(name, fungus_c, cells)
    assign(o, M_FUNG); o["fungus_amount"] = 1.0
    drive(o, '["fungus_amount"]', None, rig, "fungus_amount")
    to_bone(o, bname)
    return len(cells)


HEAD_C, HEAD_R = Vector((0, 0.36, 0.165)), (0.13, 0.11, 0.088)
outside_brain = lambda p: brain_d(p) > 1.25 and in_ellipsoid(p, HEAD_C, HEAD_R) < 1.0
counts = {}
counts["head_muscle"] = make_cloud("fungus_head_muscle", near_fiber_cells(FIBERS["head"], 360, 0.016), "head", outside_brain)
# dense shell just outside the brain (cells 'concentrated directly outside the brain', s02)
shell = []
for _ in range(4000):
    p = rand_in_ellipsoid(rnd, HEAD_C, HEAD_R)
    bd = brain_d(p)
    if 0.011 < brain_gap(p) < 0.03:
        n = (p - Vector((0, 0.325, 0.195))).normalized()
        shell.append((p, n.cross(rand_dir(rnd)).normalized()))
counts["head_brain_border"] = make_cloud("fungus_brain_border", shell[:260], "head", outside_brain)
counts["thorax"] = make_cloud("fungus_thorax", near_fiber_cells(tpairs, 170, 0.014) +
                              [(rand_in_ellipsoid(rnd, Vector((0, 0.1, 0.165)), (0.055, 0.14, 0.05)), rand_dir(rnd)) for _ in range(60)], "body")
counts["gaster"] = make_cloud("fungus_gaster", [(rand_in_ellipsoid(rnd, Vector((0, -0.32, 0.155)), (0.13, 0.17, 0.1)), rand_dir(rnd)) for _ in range(240)],
                              "gaster", lambda p: in_ellipsoid(p, Vector((0, -0.27, 0.155)), (0.075, 0.085, 0.065)) > 1.0)
for ls, (a, b) in LEGF.items():
    pts = []
    for _ in range(26):
        t = rnd.uniform(0.08, 0.92); axis = (b - a).normalized()
        pts.append((a.lerp(b, t) + axis.cross(rand_dir(rnd)).normalized() * rnd.uniform(0.0, 0.011), (axis + rand_dir(rnd) * 0.3).normalized()))
    counts[f"femur_{ls}"] = make_cloud(f"fungus_femur_{ls}", pts, f"femur_{ls}")

# brain must contain ZERO fungal cells: verify on the built meshes
bpy.context.view_layer.update()
inside = 0
for o in fungus_c.objects:
    for v in list(o.data.vertices)[::12]:
        if brain_d(o.matrix_world @ v.co) < 1.0:
            inside += 1
print("FUNGUS COUNTS", counts, "| vertices inside brain:", inside)
assert inside == 0, "fungal cells inside brain - violates claim c06"

rig["source_asset"] = "assets/CHR_ant.blend (appended; source unchanged)"
rig["visualization"] = ("Ilustratif: sel jamur ~10x lebih besar dari aslinya; tata letak otot/otak = anatomi umum semut, "
                        "bukan rekonstruksi scan. Otak TIDAK berisi sel jamur (Fredericksen dkk. 2017).")
stats(ant_coll); stats(inner)
save(PROJ / "assets" / "CHR_ant_cutaway.blend")
