"""QA Jule: blender -b --factory-startup --python-exit-code 1 -P scripts/render_qa_jule.py"""
import sys, math
from pathlib import Path
import bpy
sys.path.insert(0, str(Path(__file__).resolve().parent))
bpy.ops.wm.read_factory_settings(use_empty=True)
import jule_api as J
from mathutils import Vector as V
S = bpy.context.scene
S.render.engine = "BLENDER_EEVEE"
S.render.resolution_x, S.render.resolution_y = 720, 1280
S.eevee.taa_render_samples = 24
S.view_settings.view_transform = "AgX"
OUT = Path(__file__).resolve().parents[1] / "qa" / "chr_jule"
OUT.mkdir(parents=True, exist_ok=True)
w = bpy.data.worlds.new("QA"); S.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (.03, .035, .05, 1)
bpy.ops.mesh.primitive_plane_add(size=30)
fl = bpy.context.object; m = bpy.data.materials.new("fl"); m.use_nodes = True
m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.06, .06, .08, 1); fl.data.materials.append(m)
r = J.load_jule()
J.attach_kabel()
def area(loc, e, col, size=1.2):
    l = bpy.data.lights.new("a", "AREA"); l.energy, l.size, l.color = e, size, col
    o = bpy.data.objects.new("a", l); S.collection.objects.link(o); o.location = loc
    o.rotation_euler = (V((0, 0, 1)) - V(loc)).to_track_quat("-Z", "Y").to_euler()
area((-1.5, -2.2, 2.5), 160, (1, .9, .82)); area((1.9, -1.5, 1.3), 50, (.62, .72, 1)); area((1.2, 2, 2.2), 140, (.45, .62, 1))
cam = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cam); S.collection.objects.link(co); S.camera = co
P = bpy.data.objects["PROPS_Root"]
def shot(n, az, dist, z, tz, lens=50, pose="idle", ex="neutral", glow=0, sL=0, sR=0, sp=0, rotx=0, rz=0):
    J.pose(pose); J.expr(ex)
    r["glow"], r["sein_L"], r["sein_R"] = glow, sL, sR
    P["glow"], P["spark"] = glow, sp
    r.rotation_euler.x = rotx; r.location.z = rz
    a = math.radians(az)
    co.location = V((math.sin(a) * dist, -math.cos(a) * dist, z))
    co.rotation_euler = (V((0, 0, tz)) - co.location).to_track_quat("-Z", "Y").to_euler()
    cam.lens = lens
    S.frame_set(1)
    S.render.filepath = str(OUT / (n + ".png"))
    bpy.ops.render.render(write_still=True)
shot("01_idle", 0, 4.2, 1.0, .85, 50)
shot("02_colok_pusar", 25, 3.2, 1.0, .9, 50, "colok_pusar", "neutral", glow=0)
shot("03_glow", 0, 3.2, 1.0, .9, 50, "idle", "kaget", glow=1, sp=1)
shot("04_bersila", 30, 3.4, .8, .5, 50, "duduk_bersila", "jule_pout")
shot("05_panik", 0, 4.2, 1.0, .85, 50, "panik", "kaget")
shot("06_sein_kiri", 10, 1.3, 1.45, 1.42, 60, "idle", "neutral", sL=1)
shot("07_live", 20, 3.4, 1.0, .95, 50, "live", "ketawa", glow=.5)
shot("08_terkapar", 20, 4.2, 2.6, .2, 40, "terkapar", "cemberut", glow=1, sL=1, sR=1, rotx=-math.pi / 2, rz=.12)
shot("09_makro_pusar", 0, .45, .9, .86, 60, "idle", "neutral", glow=1, sp=1)
