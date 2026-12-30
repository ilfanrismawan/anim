"""Foto profil channel: Jule, Asep, dan Abel selfie bertiga (1:1, aman dipotong lingkaran). Library tidak disimpan ulang.

  blender -b Assets/characters/CHR_Seri.blend -P tools/karakter/render_foto_profil.py -- <keluaran.png> [ukuran_px]

Kamera = HP yang dipegang Asep: tangan kirinya terulur ke arah lensa dan keluar dari bingkai.
"""
import math
import sys
from pathlib import Path
import bpy
from mathutils import Matrix, Quaternion, Vector as V

REPO = Path(bpy.data.filepath).resolve().parents[2]
sys.path.insert(0, str(REPO / "video/foto-bertiga/scripts"))
from build_characters import apply_pose, set_expression, set_fx  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:]
OUT, PX = str(Path(args[0]).resolve()), int(args[1]) if len(args) > 1 else 720
R = math.radians
O = bpy.data.objects
sc = bpy.context.scene
up = bpy.context.view_layer.update

TOKOH = {"CHR_jule_kerudung", "CHR_asep", "CHR_Abel"}


def bersihkan(lc):
    for c in lc.children:
        isi = {c.name} | {x.name for x in c.collection.children_recursive}
        if c.name in TOKOH:
            c.exclude = False
        elif isi & TOKOH:
            bersihkan(c)
        else:
            c.exclude = True


bersihkan(bpy.context.view_layer.layer_collection)


def arah(nama, d, putar=0):
    """Arahkan ruas lengan clay (sumbu -Z) ke arah dunia d."""
    o = O[nama]
    up()
    lokal = o.parent.matrix_world.to_3x3().normalized().inverted() @ V(d).normalized()
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = V((0, 0, -1)).rotation_difference(lokal) @ Quaternion((0, 0, 1), R(putar))
    up()


# ---- Asep: pemegang HP, kanan layar
apply_pose("ASEP", "idle")
set_expression("ASEP", "ketawa")
a = O["ASEP_Root"]
a.location, a.rotation_euler = (.33, .02, .0), (R(6), R(-5), R(-3))
O["ASEP_Head"].rotation_euler = (R(2), R(-7), R(-6))
arah("ASEP_Shoulder_L", (.42, -.85, -.12))
arah("ASEP_Elbow_L", (.22, -1, .02))
arah("ASEP_Shoulder_R", (-.5, .5, -.6))

# ---- Jule: depan tengah, bibir manyun, dua jari
apply_pose("JULEK", "idle")
set_expression("JULEK", "jule_pout")
set_fx("JULEK", "finger_up", True)
j = O["JULEK_Root"]
j.location, j.rotation_euler = (.03, -.24, -.33), (R(-2), R(0), R(0))
O["JULEK_Head"].rotation_euler = (R(-10), R(7), R(2))
arah("JULEK_Shoulder_R", (-.50, -.80, .22))
arah("JULEK_Elbow_R", (.12, .05, 1), 90)
f1 = O["JULEK_IndexFinger_R"]
f2 = f1.copy()
f1.users_collection[0].objects.link(f2)
f1.location.x, f2.location.x = -.020, .020
f1.rotation_euler, f2.rotation_euler = (0, R(16), 0), (0, R(-16), 0)

# rapikan sambungan kerudung dari dekat: bibir kerudung ditebalkan ke luar, blush tidak menembus
rim = O["JULEK_HijabRim"]
rim2 = rim.copy()
rim.users_collection[0].objects.link(rim2)
rim2.scale = [v * k for v, k in zip(rim.scale, (1.13, 1.10, 1.6))]
rim2.location.y += .012
for sd in "LR":
    O[f"JULEK_Blush_{sd}"].location.x *= .78
    O[f"JULEK_Blush_{sd}"].location.y -= .012

# ---- Abel: kiri layar, mata sayu, gehu diangkat ikut foto
ab, rig = O["ABEL_Root"], O["ABEL_Rig"]
ab.location, ab.rotation_euler = (-.33, .02, .0), (R(6), R(5), R(4))
for k, v in dict(blink=0.0, smile=.8, mouth_open=.4, brow_up=1.0).items():
    ab[k] = v
gh = O["GEHU_Root"]
gh.scale *= .88
for k, v in dict(wave=1.0, smile=1.0).items():
    gh[k] = v


def putar_tulang(nama, sumbu, derajat):
    """Putar tulang di ruang dunia terhadap pangkalnya."""
    up()
    b = rig.pose.bones[nama]
    m = rig.matrix_world @ b.matrix
    p = m.translation.copy()
    b.matrix = rig.matrix_world.inverted() @ (Matrix.Translation(p) @ Matrix.Rotation(R(derajat), 4, V(sumbu)) @ Matrix.Translation(-p) @ m)
    up()


putar_tulang("head", (0, 1, 0), 6)
putar_tulang("upperarm.R", (1, 0, 0), -8)
putar_tulang("forearm.R", (0, 0, 1), 42)
putar_tulang("forearm.R", (1, 0, 0), -16)
putar_tulang("hand.R", (0, 0, 1), -30)

# pangkal lengan di dalam kaos menembus bahu saat lengan diangkat: buang bagian yang tertutup lengan baju
import bmesh  # noqa: E402
arm = O["ABL_Arm_R"]
bm = bmesh.new()
bm.from_mesh(arm.data)
atas = [v for v in bm.verts if (arm.matrix_world @ v.co).z > 1.19]
print("QA lengan", len(atas), "dari", len(bm.verts), "vert dibuang")
if len(atas) < len(bm.verts):
    bmesh.ops.delete(bm, geom=atas, context="VERTS")
    bm.to_mesh(arm.data)
bm.free()

for o in [x for c in TOKOH for x in bpy.data.collections[c].all_objects]:
    o.update_tag()
up()

# ---- kamera HP
cd = bpy.data.cameras.new("FP_Cam")
cd.lens_unit, cd.angle = "FOV", R(45.5)
cam = O.new("FP_Cam", cd)
sc.collection.objects.link(cam)
cam.location = (.10, -1.62, 1.62)
cam.rotation_euler = ((V((-.06, 0, 1.29)) - cam.location).to_track_quat("-Z", "Y").to_matrix() @ Matrix.Rotation(R(3), 3, "Z")).to_euler()
sc.camera = cam

# ---- latar gradasi, menempel di belakang bingkai
me = bpy.data.meshes.new("FP_Latar")
s = 3.2
me.from_pydata([(-s, -s, -4), (s, -s, -4), (s, s, -4), (-s, s, -4)], [], [(0, 1, 2, 3)])
bg = O.new("FP_Latar", me)
sc.collection.objects.link(bg)
bg.parent = cam
bg.visible_shadow = False
mt = bpy.data.materials.new("FP_Latar")
mt.use_nodes = True
nt = mt.node_tree
nt.nodes.clear()
N = lambda t: nt.nodes.new(t)  # noqa: E731
tc, mp, gr, rp, em, ou = (N(t) for t in ("ShaderNodeTexCoord", "ShaderNodeMapping", "ShaderNodeTexGradient", "ShaderNodeValToRGB",
                                       "ShaderNodeEmission", "ShaderNodeOutputMaterial"))
gr.gradient_type = "SPHERICAL"
mp.inputs["Location"].default_value = (0, -.12, 1.0 * 4 / 2.3)
mp.inputs["Scale"].default_value = (1 / 2.3,) * 3
rp.color_ramp.elements[0].color = (.93, .16, .10, 1)
rp.color_ramp.elements[1].color = (1.0, .55, .28, 1)
for x, y in ((tc.outputs["Object"], mp.inputs[0]), (mp.outputs[0], gr.inputs[0]), (gr.outputs[0], rp.inputs[0]),
             (rp.outputs[0], em.inputs[0]), (em.outputs[0], ou.inputs[0])):
    nt.links.new(x, y)
me.materials.append(mt)


def lampu(n, pos, target, e, ukuran, warna):
    d = bpy.data.lights.new(n, "AREA")
    d.energy, d.size, d.color = e, ukuran, warna
    o = O.new(n, d)
    sc.collection.objects.link(o)
    o.location = pos
    o.rotation_euler = (V(target) - V(pos)).to_track_quat("-Z", "Y").to_euler()


lampu("Kunci", (-1.5, -2.2, 2.9), (0, 0, 1.35), 66, 1.6, (1, .95, .88))
lampu("Isi", (1.9, -1.9, 1.5), (0, 0, 1.35), 52, 2.0, (.85, .92, 1))
lampu("Tepi_L", (-1.7, 1.3, 2.3), (-.2, 0, 1.45), 60, .7, (1, .85, .65))
lampu("Tepi_R", (1.7, 1.3, 2.3), (.2, 0, 1.45), 60, .7, (1, .85, .65))
w = bpy.data.worlds.new("FP_World")
sc.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (1, .86, .80, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = .35

sc.render.engine = "BLENDER_EEVEE"
sc.eevee.taa_render_samples = 64 if PX > 1000 else 24
sc.eevee.use_raytracing = True
sc.view_settings.view_transform = "Standard"
sc.view_settings.look = "None"
sc.render.film_transparent = False
sc.render.resolution_x = sc.render.resolution_y = PX
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = "PNG"
sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print("SAVED", OUT)
