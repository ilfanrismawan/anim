"""Helper bersama desa-anu-batu-ginyal (Blender 5.2, Eevee). Primitif clay dari live-uji-nyali/scripts/lu_clay.py."""
import math
import pathlib
import random
import sys

import bpy
from mathutils import Vector as V, noise

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
ASET = ROOT / "assets"
sys.path.insert(0, str(HERE))
sys.path.insert(1, r"D:\Anim\video\live-uji-nyali\scripts")
sys.path.insert(2, r"D:\Anim\video\foto-bertiga\scripts")
sys.path.insert(3, r"D:\Anim\.agents\skills\educational-3d-director\scripts")
import lu_clay as C  # noqa: E402

R = math.radians
clay, emit = C.make_clay_mat, C.make_emit_mat


def newcol(name):
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    return c


def pmat(name, build):
    """Material Principled kustom; build(nt, bsdf)."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    build(m.node_tree, m.node_tree.nodes["Principled BSDF"])
    return m


def ramp(nt, fac, stops):
    r = nt.nodes.new("ShaderNodeValToRGB")
    el = r.color_ramp.elements
    while len(el) < len(stops):
        el.new(.5)
    for e, (p, c) in zip(el, stops):
        e.position, e.color = p, (*c, 1)
    nt.links.new(fac, r.inputs[0])
    return r.outputs[0]


def tex(nt, kind, scale, coord="Object", vec_scale=None, **kw):
    n = nt.nodes.new(kind)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    src = tc.outputs[coord]
    if vec_scale:
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = vec_scale
        nt.links.new(src, mp.inputs[0])
        src = mp.outputs[0]
    nt.links.new(src, n.inputs["Vector"])
    n.inputs["Scale"].default_value = scale
    for k, v in kw.items():
        if k in n.inputs:
            n.inputs[k].default_value = v
        else:
            setattr(n, k, v)
    return n


def bump(nt, b, h, strength=.4, dist=.02):
    n = nt.nodes.new("ShaderNodeBump")
    n.inputs["Strength"].default_value, n.inputs["Distance"].default_value = strength, dist
    nt.links.new(h, n.inputs["Height"])
    nt.links.new(n.outputs[0], b.inputs["Normal"])


def batu(name="Batu", tint=(.40, .38, .36)):
    def f(nt, b):
        n = tex(nt, "ShaderNodeTexNoise", 7, Detail=8)
        v = tex(nt, "ShaderNodeTexVoronoi", 18)
        nt.links.new(ramp(nt, n.outputs[0], [(.3, tuple(c * .55 for c in tint)), (.7, tuple(min(1, c * 1.35) for c in tint))]), b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = .85
        ad = nt.nodes.new("ShaderNodeMath")
        nt.links.new(n.outputs[0], ad.inputs[0])
        nt.links.new(v.outputs[0], ad.inputs[1])
        bump(nt, b, ad.outputs[0], .55, .012)
    return pmat(name, f)


def mesh(name, verts, faces, mat, col, parent=None, smooth=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    o = bpy.data.objects.new(name, me)
    if mat:
        me.materials.append(mat)
    if smooth:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    o.parent = parent
    col.objects.link(o)
    return o


def ginyal_mesh(name, size, mat, col, parent, seed=0):
    """Batu ginyal: elipsoid ditekuk jadi bentuk kacang/ginjal, permukaan bernoise."""
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1)
    for v in bm.verts:
        p = v.co.copy()
        n = noise.noise(p * 1.6 + V((seed, 0, 0))) * .10 + noise.noise(p * 5 + V((0, seed, 0))) * .03
        p *= 1 + n
        x, y, z = p.x * (.62 + .12 * abs(p.z)), p.y * .62, p.z
        x += .62 * abs(z) ** 1.7 - .20            # tekuk: cekungan di sisi +X
        if x > 0:
            x -= .20 * math.exp(-(z / .38) ** 2) * min(1, x / .25)
        v.co = V((x, y, z + .95)) * size
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    o.parent = parent
    col.objects.link(o)
    return o


def save(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    for i in bpy.data.images:
        if i.source == "FILE" and not i.packed_file:
            i.pack()
    bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True)
    print("SAVED", path)
