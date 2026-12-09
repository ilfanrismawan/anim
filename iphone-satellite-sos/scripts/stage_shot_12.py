"""Stage SHOT_12 — "Jadi iPhone memberi pertanyaan singkat. Kamu cukup mengetuk jawabannya."
Top-down orthographic close-up of the iPhone 14 screen displaying the emergency questionnaire.
Demonstrates quick diegetic tap inputs without requiring manual typing:
  - Frames 1-45: Question prompt displayed with unselected pills ("Jadi iPhone memberi pertanyaan singkat...").
  - Frames 46-70: First tap selects emergency option (answer_2 highlights vibrant cyan).
  - Frames 71-135: Brief pause to read, then second tap selects detail option (answer_1 highlights cyan).
  - Frames 136-240: Progress indicator confirms questionnaire completed and ready for compression.
Frames 1-240 (4.0 s @ 60 fps). Eevee, no overlays.
Claim: sos-07 (structured questionnaire allows emergency details to be recorded by tapping).

blender -b --python scripts/stage_shot_12.py -> scenes/shot_12.blend
"""
import math, sys
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parent))
import shot_common as S

F1 = 240
sc = S.new_scene("SHOT_12", F1)
sc.render.fps = 60

# 1. Append Phone and PhoneUI_SOS
S.append("phone_ui_sos_v2.blend", ["ASSET_Phone", "ASSET_PhoneUI_SOS"])

proot = bpy.data.objects["PHONE_Root"]
proot.location = (0, 0, 0)
proot.rotation_euler = (0, 0, 0)

ui = bpy.data.objects["PHONEUI_SOS_Root"]

# Configure UI defaults
ui["nosignal_visible"] = 0.0
ui["pointing_visible"] = 0.0
ui["questions_visible"] = 1.0
ui["sent_visible"] = 0.0
ui["ui_glow"] = 1.0   # 3.0 blew the light background to pure white (card invisible)

# 2. Animate questionnaire taps and progress
# answer_2 (e.g. "Lost / Injured") tapped first at frame 50
for f, val in ((1, 0.0), (45, 0.0), (55, 1.0), (F1, 1.0)):
    ui["answer_2"] = val
    ui.keyframe_insert('["answer_2"]', frame=f)

# answer_1 (e.g. "Alone") tapped second at frame 130
for f, val in ((1, 0.0), (120, 0.0), (135, 1.0), (F1, 1.0)):
    ui["answer_1"] = val
    ui.keyframe_insert('["answer_1"]', frame=f)

# Progress bar advances
for f, p in ((1, 0.1), (55, 0.5), (135, 1.0), (F1, 1.0)):
    ui["progress"] = p
    ui.keyframe_insert('["progress"]', frame=f)

S.ease_all(ui)

# Card contrast: the shared Mat_Grey (emission 1.0) clips to pure white here, so the two question lines vanished
# and the card read as an empty white box. Give them (and the battery outline) a dark ink in this shot only.
ink = bpy.data.materials.new("SHOT12_CardInk"); ink.use_nodes = True
ib = ink.node_tree.nodes["Principled BSDF"]
ib.inputs["Base Color"].default_value = (0.10, 0.13, 0.24, 1)
ib.inputs["Emission Color"].default_value = (0.10, 0.13, 0.24, 1)
ib.inputs["Emission Strength"].default_value = 1.0
for nm in ("PHONEUI_SOS_QLine0", "PHONEUI_SOS_QLine1"):
    o = bpy.data.objects[nm]
    o.data = o.data.copy()
    o.data.materials.clear(); o.data.materials.append(ink)

# 3. Camera Setup: Top-down orthographic locked framing
cd = bpy.data.cameras.new("CAM_SHOT_12")
cd.type = "ORTHO"
cd.ortho_scale = 0.165  # Fills 9:16 portrait frame cleanly with phone bezel visible
cd.clip_start = 0.01
cd.clip_end = 10.0

cam = bpy.data.objects.new("CAM_SHOT_12", cd)
sc.collection.objects.link(cam)
sc.camera = cam

# Position directly in front of the screen (along -Y looking towards +Y)
cam.location = (0.0, -0.40, 0.0)
cam.rotation_euler = (math.pi / 2, 0, 0)

# 4. Subtle haptic click micro-reaction on phone
for f, dy in ((1, 0.0), (52, 0.0006), (58, 0.0), (132, 0.0006), (138, 0.0), (F1, 0.0)):
    proot.location.y = dy
    proot.keyframe_insert("location", index=1, frame=f)
S.ease_all(proot)

# 5. Lighting: Clean studio product lighting
world = bpy.data.worlds.new("SHOT_12_World")
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
if bg:
    bg.inputs["Color"].default_value = (0.04, 0.04, 0.06, 1.0)
    bg.inputs["Strength"].default_value = 1.0
sc.world = world

for name, energy, col, rot in (
    ("SHOT12_FrontKey", 2.2, (1.0, 0.98, 0.95), (60, 0, 30)),
    ("SHOT12_RimL", 1.2, (0.6, 0.8, 1.0), (45, 0, -120)),
    ("SHOT12_RimR", 1.2, (0.8, 0.9, 1.0), (-45, 0, 120)),
):
    L = bpy.data.lights.new(name, "SUN")
    L.energy, L.color, L.angle = energy, col, math.radians(10)
    o = bpy.data.objects.new(name, L)
    o.rotation_euler = tuple(math.radians(a) for a in rot)
    sc.collection.objects.link(o)

S.macro_shadows(max_res=0.0001, filter_radius=2.0, pool="512")

# thumb taps answer 2, then answer 1 (pill highlights already keyed at f45-55 and f120-135)
skin = bpy.data.materials.new("SHOT12_Skin"); skin.use_nodes = True
sb = skin.node_tree.nodes["Principled BSDF"]; sb.inputs["Base Color"].default_value = (0.62, 0.42, 0.30, 1); sb.inputs["Roughness"].default_value = 0.6
thumb_root = S.empty("SHOT12_Thumb")


def build_thumb():
    """Tapered thumb (oval section, rounded tip, slight knuckle swell) plus a thin nail lying on its back.
    Tip at the root origin, shaft running off-frame bottom-right; nail faces the camera (-Y)."""
    import bmesh
    u = Vector((0.075, -0.012, -0.11)).normalized()          # tip -> base
    n = (Vector((0, -1, 0)) - u * u.dot(Vector((0, -1, 0)))).normalized()  # dorsal (towards camera)
    w = u.cross(n).normalized()
    SEG = 32

    def rw(t):  # half-width along the shaft (m)
        pts = ((0.0, 0.0094), (0.012, 0.0102), (0.026, 0.0106), (0.034, 0.0113), (0.044, 0.0108), (0.09, 0.0118), (0.14, 0.0128))
        for (t0, r0), (t1, r1) in zip(pts, pts[1:]):
            if t <= t1:
                k = (t - t0) / (t1 - t0); k = k * k * (3 - 2 * k)
                return r0 + (r1 - r0) * k
        return pts[-1][1]

    def centre(t):  # slight bend at the joint
        return u * t + n * (max(0.0, t - 0.03) ** 2 * 0.9)

    def ring(t, scale=1.0):
        c, r = centre(t), rw(max(t, 0.0)) * scale
        return [c + w * (r * math.cos(a)) + n * (0.82 * r * math.sin(a) + (0.0012 if math.sin(a) < 0 else 0) * math.sin(a))
                for a in (2 * math.pi * i / SEG for i in range(SEG))]

    bm = bmesh.new(); rings = []
    R0 = 0.0094
    for k in range(1, 9):                       # rounded tip cap
        th = (math.pi / 2) * k / 8
        rings.append([centre(0) + (p - centre(0)) * math.sin(th) - u * (R0 * math.cos(th)) for p in ring(0.0)])
    t = 0.004
    while t <= 0.14:
        rings.append(ring(t)); t += 0.004 if t < 0.05 else 0.012
    vr = [[bm.verts.new(p) for p in r] for r in rings]
    apex = bm.verts.new(centre(0) - u * R0)
    for i in range(SEG):
        bm.faces.new((apex, vr[0][(i + 1) % SEG], vr[0][i]))
    for a, b in zip(vr, vr[1:]):
        for i in range(SEG):
            bm.faces.new((a[i], a[(i + 1) % SEG], b[(i + 1) % SEG], b[i]))
    bm.faces.new(list(reversed(vr[-1])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("SHOT12_ThumbMesh"); bm.to_mesh(me); bm.free()
    for pl in me.polygons:
        pl.use_smooth = True
    me.materials.append(skin)
    ob = bpy.data.objects.new("SHOT12_ThumbMesh", me); sc.collection.objects.link(ob)
    ob.modifiers.new("Sub", "SUBSURF").levels = 1
    ob.modifiers["Sub"].render_levels = 2

    # nail: patch following the dorsal surface, rounded outline, tiny lift + solidify
    nail = bpy.data.materials.new("SHOT12_Nail"); nail.use_nodes = True
    nb = nail.node_tree.nodes["Principled BSDF"]
    nb.inputs["Base Color"].default_value = (0.86, 0.64, 0.56, 1); nb.inputs["Roughness"].default_value = 0.28
    NS, NA = 14, 12
    bm = bmesh.new(); grid = []
    for i in range(NS + 1):
        s_ = i / NS; tt = 0.003 + 0.017 * s_
        hw = math.radians(40) * (0.5 + 0.5 * math.sqrt(max(0.0, 1 - abs(2 * s_ - 1) ** 4)))  # blunt ends: no degenerate corners
        c, r = centre(tt), rw(tt)
        row = []
        for j in range(NA + 1):
            a = math.pi / 2 + hw * (2 * j / NA - 1)
            radial = w * math.cos(a) + n * (0.82 * math.sin(a))
            row.append(bm.verts.new(c + radial * (r + 0.0003)))
        grid.append(row)
    for i in range(NS):
        for j in range(NA):
            bm.faces.new((grid[i][j], grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j]))
    me = bpy.data.meshes.new("SHOT12_ThumbNail"); bm.to_mesh(me); bm.free()
    for pl in me.polygons:
        pl.use_smooth = True
    me.materials.append(nail)
    nl = bpy.data.objects.new("SHOT12_ThumbNail", me); sc.collection.objects.link(nl)
    so = nl.modifiers.new("Solid", "SOLIDIFY"); so.thickness = 0.0006; so.offset = -1.0; so.use_even_offset = True
    nl.modifiers.new("Sub", "SUBSURF").render_levels = 2

    # keep the old contact point: the pad's most screen-ward (+Y) point sits at y = +0.0102
    ymax = max((ob.matrix_world @ v.co).y for v in ob.data.vertices)
    for o in (ob, nl):
        o.location.y += 0.0102 - ymax
        o.parent = thumb_root


build_thumb()
OUT = (0.075, -0.05, -0.11)
for f, loc in ((1, OUT), (24, OUT), (40, (0.003, -0.026, -0.012)), (48, (0.003, -0.0165, -0.012)), (58, (0.003, -0.028, -0.010)),
               (100, (0.003, -0.026, 0.008)), (124, (0.003, -0.0165, 0.008)), (134, (0.003, -0.028, 0.010)), (170, OUT), (F1, OUT)):
    thumb_root.location = loc; thumb_root.keyframe_insert("location", frame=f)
S.ease_all(thumb_root)

sc["shot_id"] = "SHOT_12"
sc["claims"] = "sos-07"
sc["fps"] = 60
S.save("shot_12")
