"""Render QA: blender -b <aset>.blend --python-exit-code 1 -P scripts/render_qa.py -- [awalan nama view ...]
Hasil: qa/<nama file>/<view>.png"""
import math
import sys
from pathlib import Path
import bpy
from mathutils import Vector as V

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
FN = Path(bpy.data.filepath).stem
OUT = HERE.parent / "qa" / FN
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
S = bpy.context.scene
S.render.engine = "BLENDER_EEVEE"
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = 540, 960, 100
S.eevee.taa_render_samples = 16
S.view_settings.view_transform = "AgX"
S.view_settings.look = "AgX - Medium High Contrast"
SET = FN.startswith("SET_")
w = bpy.data.worlds.new("QA")
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (.10, .11, .15, 1) if not SET else (.016, .024, .060, 1)
S.world = w
rig = bpy.data.objects.new("QA_Rig", None)
S.collection.objects.link(rig)
if not SET:
    bpy.ops.mesh.primitive_plane_add(size=60)
    m = bpy.data.materials.new("QA_floor")
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.06, .065, .085, 1)
    bpy.context.object.data.materials.append(m)
    for loc, e, s, c in [((-1.5, -2.2, 2.5), 85, 1.1, (1, .92, .85)), ((1.9, -1.7, 1.3), 30, 1.6, (.65, .75, 1)), ((1.4, 1.9, 2.4), 100, .8, (.5, .68, 1))]:
        l = bpy.data.lights.new("qa", "AREA")
        l.energy, l.size, l.color = e, s, c
        o = bpy.data.objects.new("qa", l)
        o.location, o.parent = loc, rig
        o.rotation_euler = (V((0, 0, .7)) - V(loc)).to_track_quat("-Z", "Y").to_euler()
        S.collection.objects.link(o)
        l["e"] = e
cam = bpy.data.cameras.new("c")
co = bpy.data.objects.new("c", cam)
S.collection.objects.link(co)
S.camera = co
cam.clip_start = .005


def shot(n, tgt, dist, az=0, up=.15, lens=50, k=None, pre=None, **pr):
    """tgt titik bidik, up = tinggi kamera relatif thd jarak, k = skala rig lampu."""
    if ARGS and not any(n.startswith(a) for a in ARGS):
        return
    if pre:
        pre()
    roots = [o for o in bpy.data.objects if o.name.endswith("_Root")]
    old = []
    for key_, v in pr.items():
        for r in roots:
            if key_ in r.keys():
                old.append((r, key_, r[key_]))
                r[key_] = float(v)
                r.update_tag()
    t, a = V(tgt), math.radians(az)
    co.location = t + V((math.sin(a) * dist, -math.cos(a) * dist, up * dist))
    co.rotation_euler = (t - co.location).to_track_quat("-Z", "Y").to_euler()
    cam.lens = lens
    k = k or dist / 3
    rig.location, rig.scale, rig.rotation_euler.z = (t.x, t.y, max(0, t.z - .7 * k)), (k,) * 3, a
    for o in rig.children:
        o.data.energy = o.data["e"] * k * k
        o.data.size = o.data.size
    S.frame_set(1)
    S.render.filepath = str(OUT / f"{n}.png")
    bpy.ops.render.render(write_still=True)
    for r, key_, v in old:
        r[key_] = v
        r.update_tag()


exec((HERE / "qa_views.py").read_text(encoding="utf8"))
