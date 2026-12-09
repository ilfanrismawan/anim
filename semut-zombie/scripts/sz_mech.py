"""Mechanism helpers (Phase 3): seeded cell clouds + reveal materials.
Each 'cell cloud' is ONE mesh whose vertices carry a float attribute 'seed' (0..1, constant per cell).
Materials compare seed against an OBJECT custom property (e.g. 'fungus_amount'), so a single
driver grows/shrinks how many cells are visible, deterministically (no particles, no sim)."""
import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

from sz_common import node, ramp


def cell_cloud(name, coll, cells, segs=(10, 6)):
    """cells: list of (center Vector, direction Vector, length, radius, seed). Returns object at world origin."""
    bm = bmesh.new()
    lay = bm.verts.layers.float.new("seed")
    for c, d, ln, r, seed in cells:
        q = d.normalized().to_track_quat("Z", "Y")
        mat = Matrix.Translation(c) @ q.to_matrix().to_4x4() @ Matrix.Diagonal((r, r, ln / 2, 1))
        res = bmesh.ops.create_uvsphere(bm, u_segments=segs[0], v_segments=segs[1], radius=1.0, matrix=mat)
        for v in res["verts"]:
            v[lay] = seed
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(name, me); coll.objects.link(o)
    return o


def tube_cloud(name, coll, segs_list, radius, seeds, sides=6):
    """Thin straight tubes (e.g. fungal connection tubes / CATs) as one mesh with 'seed'."""
    bm = bmesh.new()
    lay = bm.verts.layers.float.new("seed")
    for (a, b), seed in zip(segs_list, seeds):
        d = b - a
        q = d.normalized().to_track_quat("Z", "Y")
        mat = Matrix.Translation((a + b) / 2) @ q.to_matrix().to_4x4() @ Matrix.Diagonal((radius, radius, d.length / 2, 1))
        res = bmesh.ops.create_cone(bm, cap_ends=True, segments=sides, radius1=1.0, radius2=1.0, depth=2.0, matrix=mat)
        for v in res["verts"]:
            v[lay] = seed
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); coll.objects.link(o)
    return o


def seeded_material(name, color, prop="fungus_amount", rough=0.45, emit=0.0, sss_color=None, soft=0.04):
    """Visible where seed < object[prop]. Soft edge so growth looks organic when animated."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt, L = m.node_tree, m.node_tree.links
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*color, 1); b.inputs["Emission Strength"].default_value = emit
    if sss_color:
        b.inputs["Subsurface Weight"].default_value = 0.4
        b.inputs["Subsurface Radius"].default_value = sss_color
    sa = nt.nodes.new("ShaderNodeAttribute"); sa.attribute_type = "GEOMETRY"; sa.attribute_name = "seed"; sa.location = (-900, 300)
    oa = nt.nodes.new("ShaderNodeAttribute"); oa.attribute_type = "OBJECT"; oa.attribute_name = prop; oa.location = (-900, 100)
    sub = nt.nodes.new("ShaderNodeMath"); sub.operation = "SUBTRACT"; sub.location = (-650, 200)
    L.new(oa.outputs["Fac"], sub.inputs[0]); L.new(sa.outputs["Fac"], sub.inputs[1])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.location = (-450, 200)
    mr.inputs["From Min"].default_value = 0.0; mr.inputs["From Max"].default_value = soft
    L.new(sub.outputs[0], mr.inputs["Value"])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); tr.location = (-200, 400)
    ms = nt.nodes.new("ShaderNodeMixShader"); ms.location = (300, 200)
    L.new(mr.outputs["Result"], ms.inputs[0]); L.new(tr.outputs[0], ms.inputs[1]); L.new(b.outputs[0], ms.inputs[2])
    L.new(ms.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    m.diffuse_color = (*color, 1)
    return m


def xray_shell(src, name, prop="shell_reveal", rim_color=(0.55, 0.75, 1.0)):
    """Copy of a shell material that fades to a thin fresnel rim as object[prop] -> 1 (cutaway without booleans)."""
    m = src.copy(); m.name = name
    nt, L = m.node_tree, m.node_tree.links
    out = nt.nodes["Material Output"]
    surf = out.inputs["Surface"].links[0].from_socket
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.location = (-200, -700); lw.inputs["Blend"].default_value = 0.25
    oa = nt.nodes.new("ShaderNodeAttribute"); oa.attribute_type = "OBJECT"; oa.attribute_name = prop; oa.location = (-200, -900)
    # alpha = 1 - reveal * (1 - 0.7*facing)
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "MULTIPLY_ADD"; inv.location = (0, -700)
    inv.inputs[1].default_value = -0.7; inv.inputs[2].default_value = 1.0
    L.new(lw.outputs["Facing"], inv.inputs[0])
    hide = nt.nodes.new("ShaderNodeMath"); hide.operation = "MULTIPLY"; hide.location = (150, -800)
    L.new(oa.outputs["Fac"], hide.inputs[0]); L.new(inv.outputs[0], hide.inputs[1])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); tr.location = (150, -550)
    em = nt.nodes.new("ShaderNodeEmission"); em.location = (150, -450)
    em.inputs["Color"].default_value = (*rim_color, 1)
    rimf = nt.nodes.new("ShaderNodeMath"); rimf.operation = "MULTIPLY"; rimf.location = (150, -350)
    L.new(lw.outputs["Facing"], rimf.inputs[0]); L.new(oa.outputs["Fac"], rimf.inputs[1])
    L.new(rimf.outputs[0], em.inputs["Strength"])
    add = nt.nodes.new("ShaderNodeAddShader"); add.location = (350, -500)
    L.new(tr.outputs[0], add.inputs[0]); L.new(em.outputs[0], add.inputs[1])
    ms = nt.nodes.new("ShaderNodeMixShader"); ms.location = (550, -300)
    L.new(hide.outputs[0], ms.inputs[0]); L.new(surf, ms.inputs[1]); L.new(add.outputs[0], ms.inputs[2])
    L.new(ms.outputs[0], out.inputs["Surface"])
    return m


def in_ellipsoid(p, c, r):
    d = p - c
    return (d.x / r[0]) ** 2 + (d.y / r[1]) ** 2 + (d.z / r[2]) ** 2


def rand_in_ellipsoid(rnd, c, r):
    while True:
        v = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)))
        if v.length <= 1:
            return Vector((c.x + v.x * r[0], c.y + v.y * r[1], c.z + v.z * r[2]))


def rand_dir(rnd):
    v = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1)))
    return v.normalized() if v.length > 1e-6 else Vector((0, 0, 1))
