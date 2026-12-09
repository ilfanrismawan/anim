"""Clay pocong ('lucu-seram', no gore) + its AI-glitch twin -> assets/CHR_pocong.blend (Blender 5.2, Eevee).

Collections
  CHR_pocong        POC_Root (floor, between the feet; faces -Y). One fused clay shroud (feet bundle, body, shoulders,
                    head) + gathered cloth tuft on top, rope ties with bows (top / neck / knees / ankles), recessed
                    grey-green clay face with two glossy bead eyes (no mouth, no wounds). ~1.72 m.
                    Controls on POC_Root: eye_glow (0..1, faint), sway (-1..1 lean, drives a small tilt).
  FX_pocong_glitch  POCGL_Root (same origin/size as POC_Root). POCGL_Voxels: the shroud rebuilt from ~cubes on a
                    4.2 cm grid (per-voxel random attribute 'rnd'); POCGL_Wire: emissive wireframe shell.
                    Object property 'glitch' (0..1) on POCGL_Voxels / POCGL_Wire is read by the shaders
                    (Attribute node, OBJECT): 0 = white clay voxels, 1 = RGB-split emissive digital noise.
Shots animate: POC_Root hop/sway, swap POC -> POCGL voxels via per-object hide_render keys (never on collections).
Usage: blender -b --python scripts/build_pocong.py"""
import sys, pathlib, math, random
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import pk_build as C

deg = math.radians
C.reset()
col = C.collection("CHR_pocong")
root = C.empty("POC_Root", col, kind="CIRCLE", size=0.35)
root["height_m"] = 1.72
root["style"] = "clay/stylized pocong (cute-creepy), no face wounds, no gore"
lean = C.empty("POC_Lean", col, loc=(0, 0, 0.0), size=0.2, parent=root)
C.prop(root, "sway", 0.0, "Lean -1..1 (small side tilt, drives POC_Lean)", -1.0, 1.0)
C.drive(lean, "rotation_euler", 1, root, "sway", "var*0.12")
C.prop(root, "eye_glow", 0.0, "Faint eye glint 0..1 (never a jumpscare)", 0.0, 1.0)

CLOTH = C.clay("MAT_Poc_Cloth", (0.80, 0.78, 0.71), rough=0.78, bump=0.05, scale=40)
# extra folds: wave bands along Z on top of the clay bump
nt = CLOTH.node_tree; b = nt.nodes["Principled BSDF"]
bump = [n for n in nt.nodes if n.type == "BUMP"][0]
tc = C.node(nt, "ShaderNodeTexCoord", loc=(-1300, 200))
wv = C.node(nt, "ShaderNodeTexWave", loc=(-1100, 200), Scale=9.0, Distortion=4.0, Detail=2.0)
wv.wave_type = "BANDS"; wv.bands_direction = "Z"
nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
add = C.node(nt, "ShaderNodeMath", loc=(-420, -150)); add.operation = "MULTIPLY_ADD"
add.inputs[1].default_value = 0.6
nt.links.new(wv.outputs["Fac"], add.inputs[0])
nt.links.new(bump.inputs["Height"].links[0].from_socket, add.inputs[2])
nt.links.new(add.outputs[0], bump.inputs["Height"])
bump.inputs["Strength"].default_value = 0.12
FACE = C.clay("MAT_Poc_Face", (0.17, 0.2, 0.18), rough=0.7, bump=0.04)
ROPE = C.clay("MAT_Poc_Rope", (0.62, 0.53, 0.36), rough=0.8, bump=0.15, scale=150)
BEAD = C.principled("MAT_Poc_EyeBead", (0.006, 0.006, 0.007), rough=0.05, coat=1.0)
GLINT = C.principled("MAT_Poc_Glint", (1, 1, 1), rough=0.2, emit=(0.85, 0.95, 1.0), emit_strength=2.0)

PARTS = [
    ("ell", (0, 0, 0.16), (0.125, 0.115, 0.18)),      # feet bundle
    ("ell", (0, 0, 0.45), (0.15, 0.13, 0.36)),        # shins/knees
    ("ell", (0, 0, 0.78), (0.175, 0.145, 0.36)),      # hips/thighs
    ("ell", (0, 0, 1.08), (0.2, 0.155, 0.32)),        # torso
    ("ell", (0, 0, 1.28), (0.215, 0.155, 0.13)),      # shoulders
    ("ell", (0, 0, 1.41), (0.115, 0.11, 0.08)),       # neck gather
    ("ell", (0, 0.005, 1.53), (0.152, 0.148, 0.158)), # head
    ("ell", (0, 0.01, 1.69), (0.05, 0.05, 0.05)),     # top gather
]
body = C.fuse("POC_Shroud", col, PARTS, voxel=0.007, smooth_iter=40)
C.assign(body, CLOTH)
# pinch the cloth in at the ties so the ropes bite into it
TIES = {"top": 1.685, "neck": 1.405, "knee": 0.47, "ankle": 0.23}
for v in body.data.vertices:
    for z in TIES.values():
        k = math.exp(-((v.co.z - z) / 0.022) ** 2)
        v.co.x *= 1 - 0.12 * k; v.co.y *= 1 - 0.12 * k
body.data.update()
C.keep_parent(body, lean)

# gathered tuft above the top tie (candy-wrapper ears of cloth)
tuft_parts = [("cap", (0, 0.01, 1.69), (0.035, 0.0, 1.80), 0.03), ("cap", (0, 0.01, 1.69), (-0.035, 0.012, 1.79), 0.028),
              ("cap", (0, 0.01, 1.69), (0.0, 0.04, 1.78), 0.026)]
tuft = C.fuse("POC_Tuft", col, tuft_parts, voxel=0.004, smooth_iter=8)
C.assign(tuft, CLOTH); C.keep_parent(tuft, lean)


def section(z):
    """measured shroud half-width (x) and half-depth (y) at height z"""
    rx = ry = 0.0
    for v in body.data.vertices:
        if abs(v.co.z - z) < 0.006:
            rx, ry = max(rx, abs(v.co.x)), max(ry, abs(v.co.y))
    return rx, ry


for nm, z in TIES.items():
    rx, ry = section(z)
    t = C.prim("torus", f"POC_Tie_{nm}", col, major_radius=rx + 0.004, minor_radius=0.0085, major_segments=48,
               minor_segments=10, location=(0, 0, z))
    for vv in t.data.vertices:
        vv.co.y *= (ry + 0.004) / (rx + 0.004)
    C.assign(t, ROPE); C.subsurf(t, 1); C.keep_parent(t, lean)
    # little bow at the front
    fy = -(ry + 0.008)
    for s in (1, -1):
        lp = C.prim("torus", f"POC_Bow_{nm}.{'L' if s > 0 else 'R'}", col, major_radius=0.022, minor_radius=0.006,
                    major_segments=24, minor_segments=8, location=(0.022 * s, fy, z + 0.008),
                    rotation=(deg(90), deg(25 * s), 0))
        C.assign(lp, ROPE); C.keep_parent(lp, lean)
    kn = C.prim("sphere", f"POC_Knot_{nm}", col, segments=16, ring_count=8, radius=0.012, location=(0, fy, z))
    C.assign(kn, ROPE); C.keep_parent(kn, lean)
    if nm != "top":
        for s in (1, -1):
            end = C.ellipsoid_between(f"POC_RopeEnd_{nm}.{'L' if s > 0 else 'R'}", col, (0.004 * s, fy - 0.004, z - 0.005),
                                      (0.018 * s, fy - 0.01, z - 0.06), 0.0055, ROPE, segs=12)
            C.keep_parent(end, lean)

# face: recessed oval (cloth opening) with a grey-green clay face, bead eyes, faint glints
HZ = 1.53
fr_y = -0.147
face = C.prim("sphere", "POC_Face", col, segments=48, ring_count=24, radius=1.0, location=(0, fr_y + 0.03, HZ - 0.01))
face.scale = (0.083, 0.035, 0.1); C.apply_scale(face); C.assign(face, FACE); C.keep_parent(face, lean)
rim = C.prim("torus", "POC_FaceRim", col, major_radius=0.088, minor_radius=0.016, major_segments=64, minor_segments=12,
             location=(0, fr_y + 0.006, HZ - 0.01), rotation=(deg(90), 0, 0))
for vv in rim.data.vertices:
    vv.co.y *= 0.105 / 0.088
C.assign(rim, CLOTH); C.subsurf(rim, 1); C.keep_parent(rim, lean)
for s, nm in ((1, "L"), (-1, "R")):
    e = C.prim("sphere", f"POC_Eye.{nm}", col, segments=24, ring_count=12, radius=0.017, location=(0.034 * s, fr_y - 0.0, HZ + 0.008))
    e.scale = (1, 0.7, 1.08); C.assign(e, BEAD); C.keep_parent(e, lean)
    g = C.prim("sphere", f"POC_EyeGlint.{nm}", col, segments=12, ring_count=6, radius=0.0042,
               location=(0.034 * s - 0.006 * s, fr_y - 0.012, HZ + 0.016))
    C.assign(g, GLINT); g.visible_shadow = False; C.keep_parent(g, lean)
    C.drive(g, "scale", 0, root, "eye_glow", "0.6+0.6*var"); C.drive(g, "scale", 1, root, "eye_glow", "0.6+0.6*var")
    C.drive(g, "scale", 2, root, "eye_glow", "0.6+0.6*var")

C.empty("POC_ANCHOR_Head", col, loc=(0, 0, HZ), size=0.08, parent=lean)
C.empty("POC_ANCHOR_FaceFront", col, loc=(0, fr_y - 0.02, HZ), size=0.05, parent=lean)
C.stats(col)

# ---------------------------------------------------------------- AI-glitch twin
gcol = C.collection("FX_pocong_glitch")
groot = C.empty("POCGL_Root", gcol, kind="CIRCLE", size=0.35)
dg = bpy.context.evaluated_depsgraph_get()
bvh = BVHTree.FromObject(body, dg)
STEP = 0.042
rnd = random.Random(11)
bm = bmesh.new()
lay = bm.faces.layers.float.new("rnd")
mw = body.matrix_world
inv = mw.inverted()
n_vox = 0
z = 0.02
while z < 1.76:
    y = -0.2
    while y < 0.2:
        x = -0.26
        while x < 0.26:
            p = inv @ Vector((x, y, z))
            hit = bvh.find_nearest(p)
            if hit[0] is not None and (hit[0] - p).dot(hit[1]) > 0:
                r = rnd.random()
                h = STEP * (0.46 if r > 0.08 else 0.36)
                res = bmesh.ops.create_cube(bm, size=2 * h)
                for v in res["verts"]:
                    v.co += Vector((x, y, z))
                for f in {f for v in res["verts"] for f in v.link_faces}:
                    f[lay] = r
                n_vox += 1
            x += STEP
        y += STEP
    z += STEP
me = bpy.data.meshes.new("POCGL_Voxels"); bm.to_mesh(me); bm.free()
vox = bpy.data.objects.new("POCGL_Voxels", me); gcol.objects.link(vox); vox.parent = groot
vox["glitch"] = 0.0
vox.id_properties_ui("glitch").update(min=0.0, max=1.0, description="0 = white clay voxels, 1 = RGB-split digital noise")
print("VOXELS", n_vox)

G = bpy.data.materials.new("MAT_PocGL_Voxel"); G.use_nodes = True
nt = G.node_tree; b = nt.nodes["Principled BSDF"]
b.inputs["Roughness"].default_value = 0.5
at_r = C.node(nt, "ShaderNodeAttribute", loc=(-1100, 100)); at_r.attribute_type = "GEOMETRY"; at_r.attribute_name = "rnd"
at_g = C.node(nt, "ShaderNodeAttribute", loc=(-1100, -150)); at_g.attribute_type = "OBJECT"; at_g.attribute_name = "glitch"
cr = C.ramp(nt, [(0.0, (0.0, 0.9, 1.0)), (0.33, (1.0, 0.1, 0.75)), (0.66, (0.15, 1.0, 0.35)), (1.0, (1.0, 1.0, 1.0))],
            loc=(-820, 150), interp="CONSTANT")
nt.links.new(at_r.outputs["Fac"], cr.inputs["Fac"])
mixc = nt.nodes.new("ShaderNodeMix"); mixc.data_type = "RGBA"; mixc.location = (-520, 200)
mixc.inputs["A"].default_value = (0.80, 0.78, 0.71, 1)
nt.links.new(at_g.outputs["Fac"], mixc.inputs["Factor"]); nt.links.new(cr.outputs["Color"], mixc.inputs["B"])
nt.links.new(mixc.outputs["Result"], b.inputs["Base Color"])
nt.links.new(cr.outputs["Color"], b.inputs["Emission Color"])
es = C.node(nt, "ShaderNodeMath", loc=(-520, -150)); es.operation = "MULTIPLY"; es.inputs[1].default_value = 2.2
nt.links.new(at_g.outputs["Fac"], es.inputs[0]); nt.links.new(es.outputs[0], b.inputs["Emission Strength"])
vox.data.materials.append(G)

wire = body.copy(); wire.data = body.data.copy(); wire.name = wire.data.name = "POCGL_Wire"
gcol.objects.link(wire); wire.parent = groot; wire.matrix_world = mw.copy()
for mdf in list(wire.modifiers):
    wire.modifiers.remove(mdf)
dc = wire.modifiers.new("Decimate", "DECIMATE"); dc.ratio = 0.04
wf = wire.modifiers.new("Wire", "WIREFRAME"); wf.thickness = 0.004; wf.use_replace = True
wire["glitch"] = 0.0
WM = C.emissive("MAT_PocGL_Wire", (0.1, 0.95, 1.0), 2.2)
wire.data.materials.clear(); wire.data.materials.append(WM)
C.empty("POCGL_ANCHOR_Head", gcol, loc=(0, 0, HZ), size=0.08, parent=groot)
C.stats(gcol)
C.save(C.ASSETS / "CHR_pocong.blend")
