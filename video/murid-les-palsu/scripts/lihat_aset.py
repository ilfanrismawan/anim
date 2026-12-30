"""QA aset (gambar kecil): blender -b --factory-startup -P scripts/render_qa.py -- <file.blend> <bagian>/<jumlah> [koleksi,...]
Tanpa kamera ANCHOR/CAM_QA: tiap koleksi dibingkai otomatis. Set memakai objek kamera CAM_QA_*. Lembar kontak: python scripts/qa_lembar.py"""
import bpy, sys, math, pathlib
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; f = pathlib.Path(a[0]).resolve(); k, n = map(int, a[1].split("/")); pilih = a[2].split(",") if len(a) > 2 else None
bpy.ops.wm.open_mainfile(filepath=str(f)); sc = bpy.context.scene
out = pathlib.Path(__file__).resolve().parents[1] / "qa/tmp/aset"; out.mkdir(parents=True, exist_ok=True)
sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = 10; sc.render.resolution_x, sc.render.resolution_y = 324, 576; sc.render.resolution_percentage = 100
def shot(n): sc.render.filepath = str(out / f"{f.stem}__{n}.png"); bpy.ops.render.render(write_still=True); print("@@", n)
cams = sorted((o for o in bpy.data.objects if o.type == "CAMERA" and o.name.startswith("CAM_QA")), key=lambda o: o.name)
if cams:
    for c in cams[k::n]:
        if pilih and c.name not in pilih: continue
        for o in bpy.data.objects:
            if o.type == "LIGHT" and "preset" in o: o.hide_render = o["preset"] not in ("utama", c.get("preset", "utama"))
        bg = next(q for q in sc.world.node_tree.nodes if q.type == "BACKGROUND"); bg0 = globals().setdefault("bg0", tuple(bg.inputs[0].default_value)); w = c.get("dunia")
        bg.inputs[0].default_value = (*w, 1) if w else bg0
        for q in bpy.data.collections: q.hide_render = q.name in c.get('sembunyi', '').split(',')
        sc.camera = c; shot(c.name[7:])
else:
    sc.render.resolution_x, sc.render.resolution_y = (324, 480) if f.stem.startswith('CHR') else (400, 400); cs = [c for c in sc.collection.children if not pilih or c.name in pilih]
    cd = bpy.data.cameras.new("Q"); cd.lens = 60; cam = bpy.data.objects.new("Q", cd); sc.collection.objects.link(cam); sc.camera = cam
    L = []
    for e, col in ((1.0, (1, .93, .85)), (.35, (.7, .82, 1)), (.8, (.8, .9, 1))):
        ld = bpy.data.lights.new("Q", "AREA"); ld.color = col; o = bpy.data.objects.new("Q", ld); sc.collection.objects.link(o); L.append((o, e))
    for c in cs[k::n]:
        for q in sc.collection.children: q.hide_render = q is not c
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
        p = [o.evaluated_get(dg).matrix_world @ Vector(b) for o in c.all_objects if o.type in ("MESH", "CURVE") and not o.hide_render for b in o.bound_box]
        mn, mx = (Vector([fn(q[i] for q in p) for i in range(3)]) for fn in (min, max)); m = (mn + mx) / 2; r = (mx - mn).length / 2
        def arah(o, d, j): o.location = m + Vector(d).normalized() * j; o.rotation_euler = (m - o.location).to_track_quat("-Z", "Y").to_euler()
        arah(cam, c.get("arah_qa", (.55, -1, .55)), r * 3.9); cd.clip_start = r * .05; cd.clip_end = r * 50
        for (o, e), d in zip(L, ((-1, -.8, 1.2), (1.2, -.6, .4), (.3, 1.2, 1))): arah(o, d, r * 3); o.data.size = r * 1.6; o.data.energy = e * 150 * r * r
        shot(c.name)
