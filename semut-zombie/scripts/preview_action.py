"""Filmstrip of an Action on RIG_ant (does NOT save). blender -b assets/CHR_ant_actions.blend -P scripts/preview_action.py --
   --action ACT_walk_erratic --frames 1,17,33,49,65,81 --out previews/motion/x.png [--loc 1.6,-1.2,0.9] [--look 0,0,0.15] [--lens 50]"""
import math, os, sys
import bpy
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]
arg = lambda k, d=None: a[a.index(k) + 1] if k in a else d
vec = lambda s: Vector(tuple(float(v) for v in s.split(",")))
sc = bpy.context.scene
rig = bpy.data.objects["RIG_ant"]
act = bpy.data.actions[arg("--action")]
rig.animation_data.action = act
if act.slots:
    rig.animation_data.action_slot = act.slots[0]
sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = 16
sc.render.resolution_x, sc.render.resolution_y = 1080, 1080; sc.render.resolution_percentage = 30
cd = bpy.data.cameras.new("C"); cd.lens = float(arg("--lens", "50")); cd.clip_start = 0.01
cam = bpy.data.objects.new("C", cd); sc.collection.objects.link(cam); sc.camera = cam
cam.location = vec(arg("--loc", "1.6,-1.2,0.9")); look = vec(arg("--look", "0,0,0.15"))
cam.rotation_euler = (look - cam.location).to_track_quat("-Z", "Y").to_euler()
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.57, 0.58, 1)
s = bpy.data.objects.new("S", bpy.data.lights.new("S", "SUN")); sc.collection.objects.link(s); s.data.energy = 3; s.rotation_euler = (0.6, 0, 0.7)
g = bpy.data.objects.new("G", bpy.data.meshes.new("G"));
import bmesh
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=4); bm.to_mesh(g.data); sc.collection.objects.link(g)
out = os.path.abspath(arg("--out")); tmp = []
for f in [int(x) for x in arg("--frames").split(",")]:
    sc.frame_set(f)
    p = out.replace(".png", f"_f{f:03d}.png"); sc.render.filepath = p
    bpy.ops.render.render(write_still=True); tmp.append(p)
print("FRAMES", ";".join(tmp))
