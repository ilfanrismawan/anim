"""Generic full motorcycle built around the SHOT_13 front assembly (holder + phone untouched).

Axes (inherited from the holder asset): X = left/right, +Y = up, +Z = forward.
Bike centreline X = XC. Ground plane at y = GROUND.
Used by SHOT_17/18 (wide shots). Generic concept, not any real model.
"""
import bpy, math
from mathutils import Vector

XC = -0.11
GROUND = -1.115
F_AXLE = Vector((XC, -0.80, 0.53))
R_AXLE = Vector((XC, -0.80, -0.93))


def mat(name, color, rough=.4, metallic=0.0, coat=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1); m.use_nodes = True
    bs = m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value = (*color, 1); bs.inputs['Roughness'].default_value = rough
    bs.inputs['Metallic'].default_value = metallic
    if coat and bs.inputs.get('Coat Weight'):
        bs.inputs['Coat Weight'].default_value = coat; bs.inputs['Coat Roughness'].default_value = .08
    return m


def _finish(o, material, bevel, parent, smooth=True):
    o.data.materials.append(material)
    if bevel:
        b = o.modifiers.new('Edge', 'BEVEL'); b.width = bevel; b.segments = 3; b.limit_method = 'ANGLE'
    if smooth:
        for p in o.data.polygons: p.use_smooth = True
        o.modifiers.new('WN', 'WEIGHTED_NORMAL')
    if parent: o.parent = parent
    return o


def tube(name, a, b, r, material, parent=None, verts=40, bevel=0):
    a, b = Vector(a), Vector(b); d = b - a
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d.length, location=(a + b) / 2)
    o = bpy.context.object; o.name = name
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y')
    return _finish(o, material, bevel, parent)


def box(name, loc, dims, material, parent=None, bevel=.004, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return _finish(o, material, bevel, parent)


def blob(name, loc, scale, material, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = scale
    return _finish(o, material, 0, parent)


def torus(name, loc, major, minor, axis, material, parent=None):
    bpy.ops.mesh.primitive_torus_add(major_segments=96, minor_segments=24, major_radius=major, minor_radius=minor, location=loc)
    o = bpy.context.object; o.name = name
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector(axis).to_track_quat('Z', 'Y')
    return _finish(o, material, 0, parent)


def wheel(tag, axle, parent, M):
    torus(f'BIKE | {tag} tyre', axle, .265, .050, (1, 0, 0), M['tyre'], parent)
    torus(f'BIKE | {tag} rim', axle, .212, .012, (1, 0, 0), M['rim'], parent)
    tube(f'BIKE | {tag} hub', axle + Vector((-.05, 0, 0)), axle + Vector((.05, 0, 0)), .045, M['alloy'], parent, 48, .004)
    for i in range(5):  # five cast spokes
        a = 2 * math.pi * i / 5
        tip = axle + Vector((0, .205 * math.sin(a), .205 * math.cos(a)))
        tube(f'BIKE | {tag} spoke {i}', axle, tip, .011, M['rim'], parent, 16)
    tube(f'BIKE | {tag} brake disc', axle + Vector((.052, 0, 0)), axle + Vector((.057, 0, 0)), .15, M['steel'], parent, 64)


def build(scene, rig_frame, rig_engine):
    """Adds wheels, engine, tank, seat, swingarm, exhaust, lights and ground. Returns materials."""
    M = dict(
        tyre=mat('BIKE | tyre rubber', (.012, .012, .013), .82),
        rim=mat('BIKE | black cast rim', (.02, .022, .026), .35, .6),
        alloy=mat('BIKE | cast aluminium', (.42, .43, .44), .42, .85),
        steel=mat('BIKE | brushed steel', (.55, .56, .58), .3, 1.0),
        paint=mat('BIKE | deep teal tank paint', (.02, .10, .12), .25, .2, coat=.8),
        frame=bpy.data.materials.get('S13 | satin black frame paint') or mat('BIKE | frame', (.012, .014, .018), .38),
        seat=mat('BIKE | seat leather', (.02, .018, .017), .6),
        fin=mat('BIKE | black finned barrel', (.02, .022, .026), .55, .1),
        chrome=mat('BIKE | chrome exhaust', (.75, .76, .78), .12, 1.0),
        lamp=mat('BIKE | headlamp lens', (.85, .88, .9), .05, .0),
        orange=bpy.data.materials.get('S13 | orange accent joint') or mat('BIKE | orange accent', (.95, .32, .05), .42),
        ground=mat('BIKE | studio floor', (.018, .024, .034), .6, .0),
    )
    # wheels: front one rides with the steering rig parent (frame rig suffices for a parked bike)
    wheel('front', F_AXLE, rig_frame, M); wheel('rear', R_AXLE, rig_frame, M)
    # (flat fenders removed: read as planks at wide framing)
    pass  # box('BIKE | front fender', F_AXLE + Vector((0, .29, .02)), (.13, .02, .40), M['paint'], rig_frame, .008)
    # rear frame, swingarm, shocks
    piv = Vector((XC, -0.60, -0.47))
    for s in (-1, 1):
        o = Vector((s * .085, 0, 0))
        tube('BIKE | swingarm %s' % s, piv + o, R_AXLE + o, .022, M['frame'], rig_frame)
        tube('BIKE | rear shock %s' % s, R_AXLE + o + Vector((0, .04, .12)), Vector((XC + s * .085, -0.25, -0.82)), .016, M['steel'], rig_frame)
        tube('BIKE | shock spring %s' % s, R_AXLE + o + Vector((0, .09, .10)), Vector((XC + s * .085, -0.33, -0.84)), .022, M['orange'], rig_frame, 24)
        tube('BIKE | subframe rail %s' % s, Vector((XC + s * .075, -0.26, -0.45)), Vector((XC + s * .075, -0.22, -1.12)), .014, M['frame'], rig_frame)
    tube('BIKE | swingarm pivot', piv + Vector((-.11, 0, 0)), piv + Vector((.11, 0, 0)), .018, M['steel'], rig_frame)
    tube('BIKE | frame cradle', Vector((XC, -0.86, -0.12)), piv, .022, M['frame'], rig_frame)
    tube('BIKE | frame spine to pivot', Vector((XC, -0.24, -0.48)), piv, .024, M['frame'], rig_frame)
    # bodywork
    blob('BIKE | fuel tank', (XC, -0.07, -0.22), (.15, .115, .30), M['paint'], rig_frame)
    box('BIKE | seat', (XC, -0.19, -0.74), (.24, .075, .46), M['seat'], rig_frame, .03)
    box('BIKE | tail cowl', (XC, -0.20, -1.06), (.20, .07, .16), M['paint'], rig_frame, .02)
    pass  # box('BIKE | rear fender', R_AXLE + Vector((0, .30, -.06)), (.13, .02, .34), M['paint'], rig_frame, .008)
    tube('BIKE | headlamp shell', (XC, -0.115, 0.36), (XC, -0.115, 0.45), .085, M['frame'], rig_frame, 64, .006)
    tube('BIKE | headlamp lens', (XC, -0.115, 0.449), (XC, -0.115, 0.455), .078, M['lamp'], rig_frame, 64)
    box('BIKE | tail lamp', (XC, -0.18, -1.145), (.10, .03, .012), mat('BIKE | tail lamp red', (.5, .02, .02), .2), rig_frame)
    # big V-twin engine on its own rig (it vibrates)
    cc = Vector((XC, -0.74, -0.25))
    tube('BIKE | crankcase', cc + Vector((-.13, 0, 0)), cc + Vector((.13, 0, 0)), .15, M['alloy'], rig_engine, 96, .012)
    tube('BIKE | primary cover', cc + Vector((.13, 0, .02)), cc + Vector((.16, 0, .02)), .11, M['alloy'], rig_engine, 96, .008)
    for k, ang in (('front', math.radians(32)), ('rear', math.radians(-30))):
        axis = Vector((0, math.cos(ang), math.sin(ang)))
        base = cc + axis * .12
        tube(f'BIKE | {k} cylinder barrel', base, base + axis * .20, .055, M['fin'], rig_engine, 48)
        for i in range(8):
            c = base + axis * (.03 + i * .022)
            tube(f'BIKE | {k} fin {i}', c - axis * .0035, c + axis * .0035, .092 - abs(i - 3.5) * .003, M['fin'], rig_engine, 48, .002)
        tube(f'BIKE | {k} head', base + axis * .20, base + axis * .27, .080, M['alloy'], rig_engine, 48, .01)
    # exhaust on the +X side
    ex = [cc + Vector((.10, .25, .17)), cc + Vector((.15, .05, .26)), cc + Vector((.17, -.20, .10)),
          cc + Vector((.18, -.25, -.30)), Vector((XC + .18, -0.70, -0.80))]
    for i in range(len(ex) - 1):
        tube(f'BIKE | exhaust pipe {i}', ex[i], ex[i + 1], .024, M['chrome'], rig_engine, 32)
    tube('BIKE | muffler', Vector((XC + .18, -0.70, -0.72)), Vector((XC + .19, -0.62, -1.10)), .055, M['chrome'], rig_engine, 48, .01)
    # ground
    bpy.ops.mesh.primitive_circle_add(vertices=96, radius=6, fill_type='NGON', location=(XC, GROUND, -0.2), rotation=(math.pi / 2, 0, 0))
    g = bpy.context.object; g.name = 'BIKE | studio floor'; g.data.materials.append(M['ground'])
    return M
