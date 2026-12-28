"""QA tokoh pendukung: blender -b assets/chr_pendukung/CHR_Pendukung.blend --python-exit-code 1 -P scripts/render_qa_pendukung.py"""
import math
from pathlib import Path
import bpy
from mathutils import Vector as V
S = bpy.context.scene
S.render.engine = "BLENDER_EEVEE"
S.render.resolution_x, S.render.resolution_y = 720, 1280
S.eevee.taa_render_samples = 24
S.view_settings.view_transform = "AgX"
OUT = Path(__file__).resolve().parents[1] / "qa" / "chr_pendukung"
OUT.mkdir(parents=True, exist_ok=True)
w = bpy.data.worlds.new("QA"); S.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (.03, .035, .05, 1)
bpy.ops.mesh.primitive_plane_add(size=30)
for loc, e, col in (((-1.5, -2.2, 2.5), 160, (1, .9, .82)), ((1.9, -1.5, 1.3), 50, (.62, .72, 1)), ((1.2, 2, 2.2), 140, (.45, .62, 1))):
    l = bpy.data.lights.new("a", "AREA"); l.energy, l.size, l.color = e, 1.2, col
    o = bpy.data.objects.new("a", l); S.collection.objects.link(o); o.location = loc
    o.rotation_euler = (V((0, 0, 1)) - V(loc)).to_track_quat("-Z", "Y").to_euler()
cam = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cam); S.collection.objects.link(co); S.camera = co
CAT = bpy.data.objects["CAT_Root"]
def shot(n, cam_loc, tgt, lens=50, kac=False, ser=False, **pr):
    for c, on in (("CAT_Kacamata", kac), ("CAT_Seragam", ser)):
        bpy.data.collections[c].hide_render = not on
    for k, v in pr.items():
        CAT[k] = v
    co.location = V(cam_loc); co.rotation_euler = (V(tgt) - V(cam_loc)).to_track_quat("-Z", "Y").to_euler(); cam.lens = lens
    S.frame_set(1); S.render.filepath = str(OUT / (n + ".png")); bpy.ops.render.render(write_still=True)
    for k in pr: CAT[k] = 0.
shot("01_kucing", (1.0, -.9, .6), (.1, 0, .3), 50)
shot("02_kucing_kacamata", (1.1, -.5, .5), (.2, 0, .36), 60, kac=True)
shot("03_kucing_shock", (1.0, -.9, .6), (.1, 0, .3), 50, puff=1.0)
shot("04_kucing_seragam", (1.0, -.9, .6), (.1, 0, .3), 50, ser=True)
shot("05_kucing_tidur", (1.0, -.9, .6), (.1, 0, .3), 50, loaf=1.0, blink=1.0)
shot("06_pakrt_ibu", (1.5, -5.0, 1.2), (1.5, 0, .9), 40)
