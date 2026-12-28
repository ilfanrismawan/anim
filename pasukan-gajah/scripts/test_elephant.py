import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
import elephant
t = time.time(); E = elephant.Elephant(); print("BANGUN", round(time.time() - t, 1), len(E.p), flush=True)
S = bpy.context.scene; S.render.engine = 'BLENDER_EEVEE'; S.eevee.taa_render_samples = 16
W = bpy.data.worlds.new("w"); S.world = W; N = nt(W); N.n('ShaderNodeOutputWorld', {'Surface': N.n('ShaderNodeBackground', {'Color': (.40, .46, .55, 1), 'Strength': .55}).outputs[0]})
g = mk("lantai", [(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], [(0, 1, 2, 3)], simple_mat("tanah", (.25, .17, .10), (.36, .25, .16), 2))
l = bpy.data.objects.new("s", bpy.data.lights.new("s", 'SUN')); S.collection.objects.link(l); l.data.energy = 4; l.data.color = (1, .8, .6); l.data.angle = .02; l.rotation_euler = Vector((-.55, -.75, -.62)).to_track_quat('-Z', 'Y').to_euler()
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); S.collection.objects.link(cam); S.camera = cam
def shot(name, loc, at, lens, w=640, h=520):
    cam.location = loc; cam.data.lens = lens; cam.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); S.render.resolution_x, S.render.resolution_y = w, h
    S.render.filepath = os.path.join(ROOT, "qa", "ele_" + name + ".png"); bpy.ops.render.render(write_still=True); print("OK", name, round(time.time() - t, 1), flush=True)
which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["a", "b", "c", "d", "e", "f"]
if "a" in which: shot("a", (1, 11, 2.2), (.4, 0, 1.6), 50)
if "b" in which: shot("b", (9, 6, 2.0), (.9, 0, 1.8), 50)
if "c" in which: E.walk(.15); shot("c", (1, 11, 1.2), (.4, 0, 1.6), 50)
if "d" in which: E.kneel(.6); shot("d", (1, 11, 1.6), (.4, 0, 1.4), 50)
if "e" in which: E.kneel(1.0); shot("e", (8, 7, 1.6), (.8, 0, 1.2), 50)
if "f" in which: E.pose(); shot("f", (3.6, 2.4, 2.75), (2.36, .38, 2.74), 85)
