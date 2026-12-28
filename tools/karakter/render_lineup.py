"""Render QA lineup semua tokoh di Assets/characters/CHR_Seri.blend (tanpa menyimpan perubahan).

  blender -b Assets/characters/CHR_Seri.blend --python tools/karakter/render_lineup.py

Hasil: Assets/dokumen/karakter/img/lineup_chr_seri.png (kamera ortografis, skala antartokoh bisa dibandingkan).
"""
import bpy
from pathlib import Path
from mathutils import Vector

REPO = Path(bpy.data.filepath).resolve().parents[2]
OUT = REPO / "Assets" / "dokumen" / "karakter" / "img" / "lineup_chr_seri.png"
ORDER = ["CHR_maneh", "CHR_jule", "CHR_jule_kerudung", "CHR_asep", "CHR_Abel", "CHR_Deyan_Bonteng", "CHR_indung",
         "CHR_PakWowo", "CHR_Sundel_Baddie", "CHR_Kunti_Baddie", "CHR_Kuyang_Introvert", "CHR_MieAyam"]
GAP = 1.05

sc = bpy.context.scene
bpy.context.view_layer.update()
x = 0.0
top = 0.0
for name in ORDER:
    col = bpy.data.collections[name]
    xs = []
    for o in col.all_objects:
        if o.type == "MESH" and o.visible_get():
            for c in o.bound_box:
                w = o.matrix_world @ Vector(c)
                xs.append(w.x)
                top = max(top, w.z)
    cx = (min(xs) + max(xs)) / 2
    inst = bpy.data.objects.new(f"QA_{name}", None)
    inst.instance_type = "COLLECTION"
    inst.instance_collection = col
    inst.location = (x - cx, 0, 0)
    sc.collection.objects.link(inst)
    x += GAP
# sembunyikan tokoh asli; yang dirender hanya instance-nya
for lc in bpy.context.view_layer.layer_collection.children:
    lc.exclude = True
width = x - GAP

cam_data = bpy.data.cameras.new("QA_Cam")
cam_data.type = "ORTHO"
cam_data.ortho_scale = max(width + 1.0, (top + 0.4) * 16 / 6)
cam = bpy.data.objects.new("QA_Cam", cam_data)
sc.collection.objects.link(cam)
cam.location = (width / 2, -12, (top + 0.2) / 2)
cam.rotation_euler = (1.5708, 0, 0)
sc.camera = cam

for nm, rot, energy in [("Key", (0.9, 0.3, 0.6), 4.0), ("Fill", (1.1, -0.4, -0.9), 1.5)]:
    ld = bpy.data.lights.new(nm, "SUN")
    ld.energy = energy
    lo = bpy.data.objects.new(nm, ld)
    lo.rotation_euler = rot
    sc.collection.objects.link(lo)

if sc.world is None:
    sc.world = bpy.data.worlds.new("QA_World")
sc.world.use_nodes = True
bg = sc.world.node_tree.nodes.get("Background")
if bg:
    bg.inputs[0].default_value = (0.75, 0.75, 0.78, 1)
    bg.inputs[1].default_value = 0.8

bpy.ops.mesh.primitive_plane_add(size=60, location=(width / 2, 0, 0))

sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x = 2400
sc.render.resolution_y = 900
sc.render.film_transparent = False
sc.render.filepath = str(OUT)
OUT.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.render.render(write_still=True)
print(f"[qa] {OUT}")
