"""Helper aset trio-nyemil-bel (di dalam Blender 5.2). Memakai lib_nisan; simpan ke folder video ini. Meter, Z atas, depan -Y."""
import re
import sys
from pathlib import Path
import bpy
from mathutils import Matrix, Vector as V  # noqa: F401
sys.path.insert(0, r"D:\Anim\video\jule-nyemil-batu-nisan\scripts")
from lib_nisan import *  # noqa: E402,F401,F403
from lib_nisan import bsdf, clay, mesh, relink  # noqa: E402
ROOT = Path(__file__).resolve().parent.parent


def drv(owner, path, root, expr, index=-1):
    """Seperti lib_nisan.drv, tapi nama kontrol dicocokkan utuh; `frame` boleh dipakai."""
    d = (owner.driver_add(path, index) if index >= 0 else owner.driver_add(path)).driver
    d.type = "SCRIPTED"
    for k in root.keys():
        if isinstance(root[k], float) and re.search(rf"\b{k}\b", expr):
            v = d.variables.new()
            v.name = k
            v.targets[0].id, v.targets[0].data_path = root, f'["{k}"]'
    d.expression = expr


def show_if(o, root, cond):
    for p in ("hide_render", "hide_viewport"):
        drv(o, p, root, f"0 if {cond} else 1")


def clayb(n, c, rough=.65, bump=.18, scale=60., **k):
    """Clay dengan bekas jari halus."""
    if bpy.data.materials.get(n):
        return bpy.data.materials[n]
    m = clay(n, c, rough, **k)
    nt = m.node_tree
    tc, t, b = (nt.nodes.new(x) for x in ("ShaderNodeTexCoord", "ShaderNodeTexNoise", "ShaderNodeBump"))
    t.inputs["Scale"].default_value = scale
    b.inputs["Strength"].default_value, b.inputs["Distance"].default_value = bump, .004
    nt.links.new(tc.outputs["Object"], t.inputs["Vector"])
    nt.links.new(t.outputs[0], b.inputs["Height"])
    nt.links.new(b.outputs[0], bsdf(m).inputs["Normal"])
    return m


def putar(n, prof, m, col, par=None, seg=64, local=False):
    """Benda putar; prof = [(r, z)] berurutan, r=0 menutup ujung. Sumbu Z."""
    vs, fs, ring = [], [], []
    for r, z in prof:
        ring.append((len(vs), 1 if r == 0 else seg))
        vs += [(0, 0, z)] if r == 0 else [(r * math.cos(math.tau * i / seg), r * math.sin(math.tau * i / seg), z) for i in range(seg)]
    for (a, na), (b, nb) in zip(ring, ring[1:]):
        for i in range(seg):
            j = (i + 1) % seg
            f = [a + (i if na > 1 else 0), a + (j if na > 1 else 0), b + (j if nb > 1 else 0), b + (i if nb > 1 else 0)]
            fs.append(tuple(dict.fromkeys(f)))
    o = mesh(n, vs, fs, m, col, par, local=local)
    import bmesh
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    return o


def save(rel):
    p = ROOT / "assets" / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(p), compress=True)
    print("SAVED", p, {c.name: len(c.all_objects) for c in bpy.data.collections})
