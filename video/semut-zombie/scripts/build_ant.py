"""CHR_ant master: stylized-realistic carpenter ant (Camponotus worker), bone-parented rigid parts.
Scale: 1 BU = 1 cm real -> body length ~1.0 BU (~10 mm). Head points +Y, ground at Z=0.
Controls on the rig object (custom props, driven):
  mandible_open 0..1  (0 = closed/locked, 1 = wide)
  antenna_lift  -1..1
  gaster_tilt   -1..1
  infection     0..1  (chitin tint: healthy glossy brown -> dull, pale-flecked; used later by FX/shots)
Attachment empties (parented to bones): ATT_head_back (stalk emergence, claim c08), ATT_mandible_tip_L/R,
ATT_brain_center (Phase 3 brain), ATT_body_center, ATT_leg_tip_* (foot contact).
Run: blender -b -P scripts/build_ant.py
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
from mathutils import Vector
from sz_common import *  # noqa

sc = reset()
root = collection("CHR_ant")
geo = collection("CHR_ant_geo", root)
att = collection("CHR_ant_attach", root)


# ---------------- materials ----------------
def chitin():
    m = bpy.data.materials.new("MAT_ant_chitin"); m.use_nodes = True
    nt, L = m.node_tree, m.node_tree.links
    b = nt.nodes["Principled BSDF"]
    tc = node(nt, "ShaderNodeTexCoord", loc=(-1400, 0))
    attr = nt.nodes.new("ShaderNodeAttribute"); attr.attribute_type = "OBJECT"; attr.attribute_name = "infection"; attr.location = (-1100, 400)
    nz = node(nt, "ShaderNodeTexNoise", loc=(-1100, 0), Scale=40.0, Detail=6.0)
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    base = ramp(nt, [(0.0, (0.012, 0.007, 0.004)), (0.55, (0.035, 0.018, 0.009)), (1.0, (0.07, 0.035, 0.016))], loc=(-800, 100))
    L.new(nz.outputs["Fac"], base.inputs["Fac"])
    sick = ramp(nt, [(0.0, (0.05, 0.035, 0.02)), (0.55, (0.09, 0.065, 0.04)), (0.63, (0.6, 0.55, 0.42)), (1.0, (0.75, 0.7, 0.55))], loc=(-800, -200))
    L.new(nz.outputs["Fac"], sick.inputs["Fac"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.location = (-450, 100)
    L.new(attr.outputs["Fac"], mx.inputs["Factor"]); L.new(base.outputs["Color"], mx.inputs["A"]); L.new(sick.outputs["Color"], mx.inputs["B"])
    L.new(mx.outputs["Result"], b.inputs["Base Color"])
    rg = nt.nodes.new("ShaderNodeMapRange"); rg.location = (-450, -200)
    rg.inputs["To Min"].default_value = 0.28; rg.inputs["To Max"].default_value = 0.75
    L.new(attr.outputs["Fac"], rg.inputs["Value"]); L.new(rg.outputs["Result"], b.inputs["Roughness"])
    cw = nt.nodes.new("ShaderNodeMapRange"); cw.location = (-450, -450)
    cw.inputs["To Min"].default_value = 0.6; cw.inputs["To Max"].default_value = 0.0
    L.new(attr.outputs["Fac"], cw.inputs["Value"]); L.new(cw.outputs["Result"], b.inputs["Coat Weight"])
    b.inputs["Coat Roughness"].default_value = 0.15
    bp = node(nt, "ShaderNodeBump", loc=(-200, -600), Strength=0.25, Distance=0.004)
    L.new(nz.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"])
    m.diffuse_color = (0.12, 0.06, 0.025, 1)
    return m


M_CH = chitin()
M_EYE = principled("MAT_ant_eye", (0.01, 0.01, 0.012), rough=0.12, coat=1.0)
M_JOINT = principled("MAT_ant_joint", (0.08, 0.04, 0.02), rough=0.5)
M_MAND = principled("MAT_ant_mandible", (0.05, 0.018, 0.008), rough=0.25, coat=0.7)

# ---------------- armature ----------------
arm_d = bpy.data.armatures.new("RIG_ant")
rig = bpy.data.objects.new("RIG_ant", arm_d)
root.objects.link(rig)
rig.show_in_front = True
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
eb = arm_d.edit_bones


def bone(name, h, t, parent=None, conn=False):
    b = eb.new(name); b.head = h; b.tail = t
    if parent:
        b.parent = eb[parent]; b.use_connect = conn
    return name


bone("root", (0, 0, 0), (0, -0.25, 0))
bone("body", (0, -0.06, 0.15), (0, 0.24, 0.17), "root")
bone("head", (0, 0.27, 0.17), (0, 0.45, 0.17), "body")
bone("gaster", (0, -0.12, 0.15), (0, -0.5, 0.15), "body")
for s, side in ((1, "L"), (-1, "R")):
    bone(f"mandible.{side}", (s * 0.05, 0.46, 0.12), (s * 0.012, 0.565, 0.11), "head")
    bone(f"antenna_scape.{side}", (s * 0.045, 0.45, 0.2), (s * 0.16, 0.6, 0.33), "head")
    bone(f"antenna_fun.{side}", (s * 0.16, 0.6, 0.33), (s * 0.26, 0.84, 0.2), f"antenna_scape.{side}", True)
LEGS = {  # name: (attach y, dy forward, reach scale)
    "front": (0.17, 0.14, 0.95),
    "mid": (0.06, 0.0, 1.0),
    "hind": (-0.04, -0.17, 1.15),
}
LEGPTS = {}
for s, side in ((1, "L"), (-1, "R")):
    for lg, (y, dy, k) in LEGS.items():
        c0 = Vector((s * 0.035, y, 0.12)); c1 = Vector((s * 0.085, y + dy * 0.25, 0.085))
        knee = Vector((s * 0.27 * k, y + dy * 1.0, 0.23))
        ank = Vector((s * 0.42 * k, y + dy * 1.6, 0.035))
        toe = Vector((s * 0.52 * k, y + dy * 2.0, 0.0))
        LEGPTS[(lg, side)] = (c0, c1, knee, ank, toe)
        bone(f"femur_{lg}.{side}", c1, knee, "body")
        bone(f"tibia_{lg}.{side}", knee, ank, f"femur_{lg}.{side}", True)
        bone(f"tarsus_{lg}.{side}", ank, toe, f"tibia_{lg}.{side}", True)
bpy.ops.object.mode_set(mode="OBJECT")


def to_bone(o, bname):
    bpy.context.view_layer.update()
    mw = o.matrix_world.copy()
    o.parent = rig; o.parent_type = "BONE"; o.parent_bone = bname
    bpy.context.view_layer.update()
    o.matrix_world = mw
    return o


def part(name, p0, p1, r, bname, mat=M_CH, segs=32, sq=None):
    o = ellipsoid_between(name, geo, p0, p1, r, mat, segs=segs)
    if sq:
        o.scale = (o.scale[0] * sq[0], o.scale[1] * sq[1], o.scale[2])
    o["infection"] = 0.0
    return to_bone(o, bname)


# ---------------- body ----------------
head = prim("sphere", "ant_head", geo, segments=48, ring_count=24, radius=1, location=(0, 0.36, 0.165))
head.scale = (0.155, 0.13, 0.105)
# heart-shaped Camponotus head: widen the back, narrow toward the mouth
bpy.context.view_layer.update()
for v in head.data.vertices:
    yy = v.co.y
    v.co.x *= 1.0 + 0.18 * max(0.0, -yy) - 0.12 * max(0.0, yy)
    if yy < -0.6 and abs(v.co.x) < 0.25:  # shallow notch at the back of the head
        v.co.y += 0.12 * (1 - abs(v.co.x) / 0.25)
assign(head, M_CH); head["infection"] = 0.0; to_bone(head, "head")
part("ant_mesosoma", (0, 0.25, 0.175), (0, -0.05, 0.15), 0.075, "body")
part("ant_pronotum_hump", (0, 0.2, 0.2), (0, 0.1, 0.205), 0.06, "body")
part("ant_petiole", (0, -0.085, 0.13), (0, -0.115, 0.19), 0.03, "gaster", sq=(1.4, 0.8))
gaster = prim("sphere", "ant_gaster", geo, segments=48, ring_count=24, radius=1, location=(0, -0.32, 0.155))
gaster.scale = (0.155, 0.2, 0.125)
assign(gaster, M_CH); gaster["infection"] = 0.0; to_bone(gaster, "gaster")
for i, (yy, rr) in enumerate([(-0.2, 0.135), (-0.27, 0.152), (-0.35, 0.15), (-0.43, 0.115)]):  # tergite seams
    t = prim("torus", f"ant_gaster_seam_{i}", geo, major_radius=1, minor_radius=0.012, major_segments=48, minor_segments=8,
             location=(0, yy, 0.155), rotation=(deg(90), 0, 0))
    t.scale = (rr, rr * 0.82, 1)
    assign(t, M_CH); t["infection"] = 0.0; to_bone(t, "gaster")

for s, side in ((1, "L"), (-1, "R")):
    eye = prim("sphere", f"ant_eye.{side}", geo, segments=24, ring_count=12, radius=0.034, location=(s * 0.118, 0.39, 0.19))
    eye.scale = (0.7, 1.0, 0.85); assign(eye, M_EYE); to_bone(eye, "head")
    # mandible: flattened curved blade with 4 teeth
    md = prim("cone", f"ant_mandible.{side}", geo, vertices=16, radius1=0.048, radius2=0.007, depth=0.15,
              location=(s * 0.032, 0.52, 0.112))
    md.rotation_euler = (deg(-90), 0, deg(s * 28)); md.scale = (1.0, 0.45, 1.0)
    assign(md, M_MAND); md["infection"] = 0.0; to_bone(md, f"mandible.{side}")
    for k in range(4):
        tth = prim("cone", f"ant_mandible_tooth_{k}.{side}", geo, vertices=6, radius1=0.008, radius2=0.0, depth=0.02,
                   location=(s * (0.04 - 0.009 * k), 0.49 + 0.018 * k, 0.112), rotation=(0, deg(-s * 90), 0))
        assign(tth, M_MAND); to_bone(tth, f"mandible.{side}")
    part(f"ant_antenna_scape.{side}", (s * 0.045, 0.45, 0.2), (s * 0.16, 0.6, 0.33), 0.011, f"antenna_scape.{side}", segs=12)
    # funiculus: 11 beads (elbowed antenna)
    a0, a1 = Vector((s * 0.16, 0.6, 0.33)), Vector((s * 0.26, 0.84, 0.2))
    for k in range(11):
        f0 = a0.lerp(a1, k / 11); f1 = a0.lerp(a1, (k + 1) / 11)
        part(f"ant_antenna_seg_{k:02d}.{side}", f0, f1, 0.009 + 0.0015 * (k / 10), f"antenna_fun.{side}", segs=10)
    for lg in LEGS:
        c0, c1, knee, ank, toe = LEGPTS[(lg, side)]
        part(f"ant_coxa_{lg}.{side}", c0, c1, 0.03, "body", segs=16)
        part(f"ant_femur_{lg}.{side}", c1, knee, 0.02, f"femur_{lg}.{side}", segs=16)
        part(f"ant_tibia_{lg}.{side}", knee, ank, 0.014, f"tibia_{lg}.{side}", segs=12)
        for k in range(4):  # tarsal segments
            part(f"ant_tarsus_{lg}_{k}.{side}", ank.lerp(toe, k / 4), ank.lerp(toe, (k + 1) / 4), 0.009, f"tarsus_{lg}.{side}", segs=10)
        j = prim("sphere", f"ant_knee_{lg}.{side}", geo, segments=12, ring_count=6, radius=0.016, location=knee)
        assign(j, M_JOINT); to_bone(j, f"femur_{lg}.{side}")
        e = empty(f"ATT_leg_tip_{lg}.{side}", att, toe, size=0.03); to_bone(e, f"tarsus_{lg}.{side}")

# fine hairs on gaster/head (Camponotus are sparsely hairy) - short cones, deterministic placement
import random
rnd = random.Random(7)
hair_m = principled("MAT_ant_hair", (0.45, 0.36, 0.24), rough=0.5)
for tgt, n, bname in ((gaster, 40, "gaster"), (head, 18, "head")):
    me = tgt.data
    bpy.context.view_layer.update()
    verts = [v for v in me.vertices if v.normal.z > 0.2]
    for k in range(n):
        v = rnd.choice(verts)
        p = tgt.matrix_world @ v.co
        nrm = (tgt.matrix_world.to_3x3() @ v.normal).normalized()
        h = prim("cone", f"ant_hair_{bname}_{k:02d}", geo, smooth=False, vertices=4, radius1=0.002, radius2=0.0, depth=0.035,
                 location=p + nrm * 0.015)
        h.rotation_mode = "QUATERNION"; h.rotation_quaternion = (nrm + Vector((0, -0.6, 0))).to_track_quat("Z", "Y")
        assign(h, hair_m); to_bone(h, bname)

# attachment points
for nm, loc, b in (("ATT_head_back", (0, 0.27, 0.22), "head"), ("ATT_brain_center", (0, 0.35, 0.18), "head"),
                   ("ATT_body_center", (0, 0.0, 0.16), "body"),
                   ("ATT_mandible_tip.L", (0.012, 0.565, 0.11), "mandible.L"), ("ATT_mandible_tip.R", (-0.012, 0.565, 0.11), "mandible.R")):
    to_bone(empty(nm, att, loc, size=0.04), b)

# ---------------- controls ----------------
prop(rig, "mandible_open", 0.35, "0 = rahang tertutup/terkunci (death grip), 1 = terbuka lebar", 0.0, 1.0)
prop(rig, "antenna_lift", 0.0, "-1 turun, 1 naik", -1.0, 1.0)
prop(rig, "gaster_tilt", 0.0, "-1 turun, 1 naik", -1.0, 1.0)
prop(rig, "infection", 0.0, "0 sehat (kitin mengkilap) -> 1 terinfeksi (kusam, bercak pucat)", 0.0, 1.0)
pb = rig.pose.bones
for side, sgn in (("L", -1), ("R", 1)):
    p = pb[f"mandible.{side}"]; p.rotation_mode = "XYZ"
    drive(p, "rotation_euler", 2, rig, "mandible_open", f"{sgn}*(var-0.35)*0.9")  # rest pose = 0.35
    for bn in (f"antenna_scape.{side}",):
        q = pb[bn]; q.rotation_mode = "XYZ"
        drive(q, "rotation_euler", 0, rig, "antenna_lift", "var*0.5")
g = pb["gaster"]; g.rotation_mode = "XYZ"; drive(g, "rotation_euler", 0, rig, "gaster_tilt", "var*0.35")
for o in geo.objects:
    if "infection" in o.keys():
        drive(o, '["infection"]', None, rig, "infection")

rig["asset_scale"] = "1 BU = 1 cm nyata; panjang tubuh ~1.0 BU (~10 mm, pekerja Camponotus)"
rig["visualization"] = "stylized realistic; anatomi umum Camponotus, bukan rekonstruksi spesies C. leonardi"
stats(root)
save(pathlib.Path(__file__).resolve().parents[1] / "assets" / "CHR_ant.blend")
