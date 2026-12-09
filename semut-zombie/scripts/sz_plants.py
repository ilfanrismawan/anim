"""Procedural leaves for semut-zombie (1 BU = 1 cm). Leaves are built flat in leaf space
(x = width, y = length from petiole, z = up) then bent by one deform() so blade, midrib and veins stay glued.
The midrib and secondary veins are real geometry on the UNDERSIDE (abaxial) because the death-grip
close-ups (claims c03/c05) need a vein the mandibles can bite."""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector

from sz_common import assign, node, ramp


def leaf_material(name, top=(0.05, 0.16, 0.03), under=(0.16, 0.26, 0.09), dry=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt, L = m.node_tree, m.node_tree.links
    b = nt.nodes["Principled BSDF"]
    tc = node(nt, "ShaderNodeTexCoord", loc=(-1400, 0))
    nz = node(nt, "ShaderNodeTexNoise", loc=(-1100, 0), Scale=6.0, Detail=5.0)
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    def tone(c, f):
        return tuple(min(1.0, x * f) for x in c)
    rt = ramp(nt, [(0.3, tone(top, 0.8)), (0.7, tone(top, 1.15))], loc=(-800, 200)); L.new(nz.outputs["Fac"], rt.inputs["Fac"])
    ru = ramp(nt, [(0.3, tone(under, 0.85)), (0.7, tone(under, 1.1))], loc=(-800, -100)); L.new(nz.outputs["Fac"], ru.inputs["Fac"])
    geo = nt.nodes.new("ShaderNodeNewGeometry"); geo.location = (-800, 400)
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.location = (-450, 100)
    L.new(geo.outputs["Backfacing"], mx.inputs["Factor"]); L.new(rt.outputs["Color"], mx.inputs["A"]); L.new(ru.outputs["Color"], mx.inputs["B"])
    col = mx.outputs["Result"]
    if dry > 0:
        dr = nt.nodes.new("ShaderNodeMix"); dr.data_type = "RGBA"; dr.location = (-250, 100)
        dr.inputs["Factor"].default_value = dry; dr.inputs["B"].default_value = (0.32, 0.18, 0.07, 1)
        L.new(col, dr.inputs["A"]); col = dr.outputs["Result"]
    L.new(col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.45
    b.inputs["Subsurface Weight"].default_value = 0.0
    try:
        b.inputs["Transmission Weight"].default_value = 0.0
    except KeyError:
        pass
    # thin-leaf translucency for backlit noon shots: add a little emission-free translucent mix
    tr = nt.nodes.new("ShaderNodeBsdfTranslucent"); tr.location = (0, -300)
    L.new(col, tr.inputs["Color"])
    ms = nt.nodes.new("ShaderNodeMixShader"); ms.location = (300, 0)
    ms.inputs[0].default_value = 0.25
    out = nt.nodes["Material Output"]
    L.new(b.outputs[0], ms.inputs[1]); L.new(tr.outputs[0], ms.inputs[2]); L.new(ms.outputs[0], out.inputs["Surface"])
    bp = node(nt, "ShaderNodeBump", loc=(-200, -500), Strength=0.15, Distance=0.02)
    L.new(nz.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"])
    m.diffuse_color = (*top, 1)
    return m


def vein_material(name, color=(0.2, 0.3, 0.1)):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Roughness"].default_value = 0.5
    m.diffuse_color = (*color, 1)
    return m


def leaf_width(t, shape):
    """t in 0..1 along the blade; returns half-width factor."""
    if shape == "lance":
        return math.sin(math.pi * t) ** 0.9 * (1 - 0.35 * t)
    return math.sin(math.pi * t) ** 0.7 * (1 - 0.15 * t)  # ovate


def make_leaf(name, coll, length=10.0, width=4.0, droop=1.5, cup=0.35, curl=0.0, shape="ovate",
              veins=True, n_sec=7, mat=None, vmat=None, res=(48, 14), thickness=0.03):
    """Return (blade_obj, deform_fn). Leaf origin = petiole joint, length along +Y."""
    nu, nv = res

    def deform(x, y, z):
        t = y / length
        zz = z - droop * t * t + cup * (abs(x) / (width / 2)) ** 2 * math.sin(math.pi * min(t * 1.2, 1.0))
        if curl:
            zz += curl * (x / (width / 2)) ** 3
        return Vector((x, y, zz))

    bm = bmesh.new()
    grid = []
    for i in range(nu + 1):
        t = i / nu
        hw = max(leaf_width(t, shape), 0.0) * width / 2
        row = []
        for j in range(nv + 1):
            s = -1 + 2 * j / nv
            row.append(bm.verts.new(deform(s * hw, t * length, 0)))
        grid.append(row)
    for i in range(nu):
        for j in range(nv):
            bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(name, me); coll.objects.link(o)
    sol = o.modifiers.new("Solidify", "SOLIDIFY"); sol.thickness = thickness; sol.offset = 0
    if mat:
        assign(o, mat)
    o["leaf_length"] = length
    if veins:
        _veins(name, coll, o, length, width, shape, n_sec, deform, vmat, thickness)
    return o, deform


def _tube(name, coll, pts, r0, r1, mat, parent):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"
    cu.bevel_depth = 1.0; cu.bevel_resolution = 3; cu.use_fill_caps = True
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for k, p in enumerate(pts):
        sp.points[k].co = (*p, 1); sp.points[k].radius = r0 + (r1 - r0) * k / max(1, len(pts) - 1)
    o = bpy.data.objects.new(name, cu); coll.objects.link(o)
    if mat:
        cu.materials.append(mat)
    o.parent = parent
    return o


def _veins(name, coll, blade, length, width, shape, n_sec, deform, vmat, thick):
    under = -thick / 2 - 0.02
    mid = [deform(0, length * k / 40, under) for k in range(41)]
    _tube(f"{name}_midrib", coll, mid, 0.11, 0.015, vmat, blade)
    for i in range(n_sec):
        t0 = 0.12 + 0.72 * i / max(1, n_sec - 1)
        for s in (1, -1):
            pts = []
            for k in range(13):
                u = k / 12
                t = min(t0 + 0.22 * u, 0.98)
                hw = leaf_width(t, shape) * width / 2 * 0.88
                pts.append(deform(s * hw * u, t * length, under * (1 - 0.6 * u)))
            _tube(f"{name}_vein_{i}{'L' if s > 0 else 'R'}", coll, pts, 0.045, 0.008, vmat, blade)
    # 'bite point' on the midrib underside at ~45% of length (used by ATT_bite_vein)
    blade["bite_t"] = 0.45


def place(obj, loc, rot_z=0.0, pitch=0.0, roll=0.0):
    obj.matrix_world = Matrix.Translation(loc) @ Matrix.Rotation(rot_z, 4, "Z") @ Matrix.Rotation(pitch, 4, "X") @ Matrix.Rotation(roll, 4, "Y")
