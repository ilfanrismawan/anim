"""PROP_ruler: 30 cm wooden school ruler (diegetic prop for S06, NOT an overlay). 1 BU = 1 cm.
Lies along +X from origin (0 cm mark), face up +Z. Engraved mm/cm ticks + numbers 0..30 as mesh.
Run: blender -b -P scripts/build_ruler.py
"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bmesh
import bpy
from sz_common import *  # noqa
from sz_mats import wood_grain

sc = reset()
root = collection("PROP_ruler")
L_, W, T, M = 31.0, 3.0, 0.25, 0.5  # length, width, thickness, margin before the 0 mark
body = prim("cube", "ruler_body", root, size=1, location=(L_ / 2 - M, W / 2, T / 2))
body.scale = (L_, W, T); apply_scale(body); bevel(body, 0.04, 2)
assign(body, wood_grain("MAT_ruler_wood", (0.62, 0.42, 0.22), rough=0.45, scale=1.0))
ink = principled("MAT_ruler_ink", (0.02, 0.02, 0.02), rough=0.6)

bm = bmesh.new()
for mm in range(0, 301):
    x = mm / 10
    h = 0.9 if mm % 10 == 0 else (0.6 if mm % 5 == 0 else 0.35)
    bmesh.ops.create_cube(bm, size=1.0, matrix=__import__("mathutils").Matrix.LocRotScale(
        (x, W - h / 2, T + 0.004), None, (0.025, h, 0.01)))
me = bpy.data.meshes.new("ruler_ticks"); bm.to_mesh(me); bm.free()
ticks = bpy.data.objects.new("ruler_ticks", me); root.objects.link(ticks); assign(ticks, ink)

nums = []
for cm in range(0, 31):
    cu = bpy.data.curves.new(f"num_{cm}", "FONT"); cu.body = str(cm); cu.size = 0.55; cu.align_x = "CENTER"
    o = bpy.data.objects.new(f"num_{cm}", cu); root.objects.link(o)
    o.location = (cm, W - 1.45, T + 0.006); nums.append(o)
bpy.ops.object.select_all(action="DESELECT")
for o in nums:
    o.select_set(True)
bpy.context.view_layer.objects.active = nums[0]
bpy.ops.object.convert(target="MESH")
bpy.ops.object.join()
n = bpy.context.active_object; n.name = n.data.name = "ruler_numbers"; assign(n, ink)
for o in (ticks, n):
    o.parent = body; o.matrix_parent_inverse = body.matrix_world.inverted()
body["mark_25cm_x"] = 25.0
body["asset_scale"] = "1 BU = 1 cm nyata; tanda 0 cm di x=0"
stats(root)
save(pathlib.Path(__file__).resolve().parents[1] / "assets" / "PROP_ruler.blend")
