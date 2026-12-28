"""Runs INSIDE Blender (headless): exec an asset script, run geometry checks, render fixed review views, save .blend.
blender -b --factory-startup --python run_and_render.py -- SCRIPT.py OUT_DIR [resolution] [samples]
Writes OUT_DIR/result.json. Cameras/lights are chosen by this runner, never by the generated script, so the
critic always sees the asset from the same honest angles (prevents 'hide the flaw from the camera' hacks)."""
import json, math, pathlib, sys, time, traceback

import bmesh
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
script, out = pathlib.Path(argv[0]).resolve(), pathlib.Path(argv[1]).resolve()
res = int(argv[2]) if len(argv) > 2 else 512
samples = int(argv[3]) if len(argv) > 3 else 24
out.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "asset_lib"))
result = {"script": str(script), "ok": False, "error": None, "checks": {}, "renders": [], "blender": bpy.app.version_string}


def dump():
    (out / "result.json").write_text(json.dumps(result, indent=1), encoding="utf-8")


# ---------------------------------------------------------------------------- 1. execute
t0 = time.time()
try:
    code = script.read_text(encoding="utf-8")
    exec(compile(code, str(script), "exec"), {"__name__": "__asset__"})
    result["exec_seconds"] = round(time.time() - t0, 2)
except Exception:
    result["error"] = traceback.format_exc(limit=6)[-3000:]
    dump(); sys.exit(0)

coll = bpy.data.collections.get("ASSET")
if coll is None:
    result["error"] = "Script did not call am3d.new_asset(...) (no 'ASSET' collection)."
    dump(); sys.exit(0)

# ---------------------------------------------------------------------------- 2. geometry checks
dg = bpy.context.evaluated_depsgraph_get()
meshes = [o for o in coll.all_objects if o.type == "MESH"]
issues, polys, nonmanifold, degenerate = [], 0, 0, 0
pts = []
no_mat = []
for o in meshes:
    ev = o.evaluated_get(dg)
    me = ev.to_mesh()
    bm = bmesh.new(); bm.from_mesh(me)
    polys += len(bm.faces)
    nonmanifold += sum(1 for e in bm.edges if not e.is_manifold and not e.is_boundary)
    degenerate += sum(1 for f in bm.faces if f.calc_area() < 1e-10)
    mw = o.matrix_world
    pts += [mw @ v.co for v in bm.verts]
    bm.free(); ev.to_mesh_clear()
    if not o.data.materials or all(m is None for m in o.data.materials):
        no_mat.append(o.name)
if not meshes or not pts:
    result["error"] = "Asset has no mesh geometry."
    dump(); sys.exit(0)
lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
dims = hi - lo
root = next((o for o in coll.objects if o.parent is None and o.type == "EMPTY"), None)
unparented = [o.name for o in coll.all_objects if o.parent is None and o is not root]
if abs(lo.z) > 0.01:
    issues.append(f"Asset does not rest on the ground: lowest point z={lo.z:.3f} m (should be 0). "
                  f"Shift the parts that reach z={lo.z:.3f} by {-lo.z:+.3f} m in Z (move the parts, not the root).")
if no_mat:
    issues.append(f"{len(no_mat)} mesh object(s) without material: {no_mat[:6]}")
if unparented:
    issues.append(f"Objects not parented to the root: {unparented[:6]}")
if max(dims) > 50 or max(dims) < 0.01:
    issues.append(f"Implausible size {tuple(round(d, 3) for d in dims)} m.")
if degenerate:
    issues.append(f"{degenerate} degenerate (zero-area) faces: usually a bevel wider than half a part's thickness, "
                  "or two vertices at the same point. Reduce that bevel or make the part thicker; do not edit bmesh directly.")
if polys > 400_000:
    issues.append(f"Very heavy mesh: {polys} faces.")

# ---- floating parts: every part must be connected (touching/overlapping) to the ground through other parts ----
from mathutils.bvhtree import BVHTree

TOUCH = 0.003            # parts closer than 3 mm count as connected
SAMPLE = 1500            # max vertices sampled per part for distance queries
parts = []
for o in meshes:
    ev = o.evaluated_get(dg)
    me = ev.to_mesh()
    bm = bmesh.new(); bm.from_mesh(me); bm.transform(o.matrix_world)
    bm.verts.ensure_lookup_table()
    if len(bm.verts):
        step = max(1, len(bm.verts) // SAMPLE)
        parts.append({"name": o.name, "bvh": BVHTree.FromBMesh(bm),
                      "pts": [bm.verts[i].co.copy() for i in range(0, len(bm.verts), step)],
                      "minz": min(v.co.z for v in bm.verts)})
    bm.free(); ev.to_mesh_clear()

n = len(parts)
gap = [[float("inf")] * n for _ in range(n)]
for i in range(n):
    for j in range(i + 1, n):
        if parts[i]["bvh"].overlap(parts[j]["bvh"]):
            d = 0.0
        else:
            d = min((parts[j]["bvh"].find_nearest(p)[3] for p in parts[i]["pts"]), default=float("inf"))
            d = min(d, min((parts[i]["bvh"].find_nearest(p)[3] for p in parts[j]["pts"]), default=float("inf")))
        gap[i][j] = gap[j][i] = d
grounded = {i for i in range(n) if parts[i]["minz"] - lo.z <= TOUCH}
frontier = list(grounded)
while frontier:
    i = frontier.pop()
    for j in range(n):
        if j not in grounded and gap[i][j] <= TOUCH:
            grounded.add(j); frontier.append(j)
floating = []
for i in range(n):
    if i not in grounded:
        j = min((k for k in range(n) if k != i), key=lambda k: gap[i][k], default=None)
        floating.append({"part": parts[i]["name"], "nearest": parts[j]["name"] if j is not None else None,
                         "gap_m": round(gap[i][j], 4) if j is not None else None})
for f in floating:
    issues.append(f"Part '{f['part']}' floats: not connected to the rest of the asset. Nearest part is "
                  f"'{f['nearest']}', {f['gap_m'] * 1000:.0f} mm away. Move or resize it so it touches that part.")
try:
    import am3d as _am3d
    warnings = list(dict.fromkeys(getattr(_am3d, "IGNORED", [])))
except Exception:
    warnings = []
result["checks"] = {"warnings": warnings, "objects": len(list(coll.all_objects)), "meshes": len(meshes), "faces": polys,
                    "nonmanifold_edges": nonmanifold, "bbox_min": [round(v, 4) for v in lo],
                    "bbox_max": [round(v, 4) for v in hi], "dims_m": [round(v, 4) for v in dims],
                    "no_material": no_mat, "floating_parts": floating, "issues": issues}

# ---------------------------------------------------------------------------- 3. fixed studio + review renders
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"
sc.eevee.taa_render_samples = samples
sc.render.resolution_x = sc.render.resolution_y = res
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast" if "AgX - Medium High Contrast" in [
    i.identifier for i in sc.view_settings.bl_rna.properties["look"].enum_items] else "None"
world = bpy.data.worlds.new("Studio"); sc.world = world; world.use_nodes = True
bg = world.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (0.35, 0.37, 0.4, 1); bg.inputs["Strength"].default_value = 0.6
studio = bpy.data.collections.new("_STUDIO"); sc.collection.children.link(studio)
center = (lo + hi) / 2; radius = max(dims.length / 2, 0.05)
# seamless floor
bpy.ops.mesh.primitive_plane_add(size=radius * 40, location=(center.x, center.y, lo.z))
floor = bpy.context.active_object; floor.name = "_Floor"
fm = bpy.data.materials.new("_FloorMat"); fm.use_nodes = True
fm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.55, 0.55, 0.56, 1)
fm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.8
floor.data.materials.append(fm)
for c in list(floor.users_collection): c.objects.unlink(floor)
studio.objects.link(floor)


def light(name, kind, energy, loc, size=1.0, color=(1, 1, 1)):
    d = bpy.data.lights.new(name, kind); d.energy = energy; d.color = color
    if kind == "AREA": d.size = size
    o = bpy.data.objects.new(name, d); studio.objects.link(o)
    o.location = loc
    o.rotation_euler = (center - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


r = radius
light("_Key", "AREA", 400 * r * r, center + Vector((-2.2 * r, -2.6 * r, 2.8 * r)), size=2 * r, color=(1.0, 0.96, 0.9))
light("_Fill", "AREA", 120 * r * r, center + Vector((2.8 * r, -1.5 * r, 1.2 * r)), size=3 * r, color=(0.85, 0.9, 1.0))
light("_Rim", "AREA", 300 * r * r, center + Vector((0.5 * r, 3.0 * r, 2.5 * r)), size=1.5 * r)

cd = bpy.data.cameras.new("_Cam"); cd.lens = 50; cd.clip_start = r / 100; cd.clip_end = r * 200
cam = bpy.data.objects.new("_Cam", cd); studio.objects.link(cam); sc.camera = cam
fov = 2 * math.atan(18 / 50)
dist = r / math.sin(fov / 2) * 1.08
VIEWS = [("front34", -35, 18), ("side", 90, 8), ("back34", 150, 22), ("top34", -20, 55)]
for name, az, el in VIEWS:
    a, e = math.radians(az), math.radians(el)
    cam.location = center + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * dist
    cam.rotation_euler = (center - cam.location).to_track_quat("-Z", "Y").to_euler()
    p = out / f"view_{name}.png"
    sc.render.filepath = str(p)
    bpy.ops.render.render(write_still=True)
    result["renders"].append(str(p))

# ---------------------------------------------------------------------------- 4. save the asset (without studio)
bpy.data.collections.remove(studio)
bpy.ops.wm.save_as_mainfile(filepath=str(out / "asset.blend"), compress=True)
result["blend"] = str(out / "asset.blend")
result["ok"] = True
result["total_seconds"] = round(time.time() - t0, 2)
dump()
print("RUN_OK", out)
