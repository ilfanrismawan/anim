"""FX_flashlight_trails: glowing trails of the searchers' flashlights in SET_kebun_kuburan (S18 aerial crane-up).
Run: blender -b -P scripts/build_fx_flashlight_trails.py -> assets/FX_flashlight_trails.blend (collection FX_flashlight_trails)

Story beat (claim c14/c15 'lost children may hide / not answer; found close to searched places'): three search paths
pass within ~1-2 m of ANCHOR_KidHide (-2.0, 3.55) without stopping. Trails are like a long-exposure photo: the path
'draws itself' as progress goes 0 -> 1, a flashlight head (spot light) rides on the front of each trail.
Ground heights are ray-cast on SET_kebun_kuburan (read only, not saved into this file).
Controls on CTRL_Trails: progress 0..1 (trails grow, staggered per searcher), glow 0..2, beam 0..1 (head spot lights).
Coordinates are kebun-set space: append this collection into a scene that contains SET_kebun_kuburan at the origin.
"""
import math
import sys
import pathlib

import bpy
from mathutils import Vector

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import kw_common as C  # noqa: E402

deg = math.radians
KID_HIDE = (-2.0, 3.55)
PATHS = {
    "VIL1": [(-7, -5), (-5, -1), (-3.4, 1.8), (-3.1, 3.6), (-3.8, 6.5), (-6, 9.5)],
    "VIL2": [(6, -4), (3, -0.5), (0.6, 2.6), (-0.4, 4.9), (1.5, 8), (4, 10)],
    "VIL3": [(-9, 7), (-5.5, 6.0), (-3.0, 5.9), (-0.1, 2.3), (2.5, -1.5), (4, -5)],
}


def catmull(pts, step=0.35):
    P = [Vector(pts[0]) * 2 - Vector(pts[1])] + [Vector(p) for p in pts] + [Vector(pts[-1]) * 2 - Vector(pts[-2])]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        n = max(2, int((p2 - p1).length / step))
        for k in range(n):
            t = k / n
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(P[-2])
    return out


def sample_heights():
    bpy.ops.wm.open_mainfile(filepath=str(C.ASSETS / "SET_kebun_kuburan.blend"))
    sc = bpy.context.scene
    for o in sc.objects:   # only the terrain should be hit (not banana leaves / bushes / fog)
        if o.name != "ENV_Terrain":   # includes collection-instance empties (banana, bush)
            o.hide_viewport = True
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    res = {}
    for k, pts in PATHS.items():
        dense = catmull(pts)
        row = []
        for p in dense:
            hit, loc, *_ = sc.ray_cast(dg, Vector((p.x, p.y, 60)), Vector((0, 0, -1)))
            row.append((p.x, p.y, (loc.z if hit else 0.0) + 0.06))
        res[k] = row
    return res


def main():
    heights = sample_heights()
    C.reset()
    root_c = C.collection("FX_flashlight_trails")
    R = C.empty("FX_FlashTrails_Root", root_c, kind="ARROWS", size=0.8)
    ctrl = C.empty("CTRL_Trails", root_c, loc=(0, -7, 2.5), parent=R, kind="SPHERE", size=0.25)
    C.prop(ctrl, "progress", 0.0, "0 = belum ada jejak .. 1 = semua jalur pencarian tergambar", 0.0, 1.0)
    C.prop(ctrl, "glow", 1.0, "Terang jejak", 0.0, 2.0)
    C.prop(ctrl, "beam", 1.0, "Lampu senter di ujung jejak", 0.0, 1.0)
    mat = C.principled("MAT_FlashTrail", (1.0, 0.85, 0.55), 0.5, emit=(1.0, 0.72, 0.36), emit_strength=2.5)
    C.drive(mat.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], "default_value", None, ctrl, "glow", "2.5*var")
    report = {}
    for i, (who, pts) in enumerate(heights.items()):
        cu = bpy.data.curves.new(f"FX_Trail_{who}", "CURVE"); cu.dimensions = "3D"
        cu.bevel_depth = 0.035; cu.bevel_resolution = 2; cu.use_path = True; cu.path_duration = 100
        cu.bevel_factor_mapping_end = "SPLINE"
        sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
        for k, p in enumerate(pts):
            sp.points[k].co = (*p, 1.0)
        o = bpy.data.objects.new(f"FX_Trail_{who}", cu); root_c.objects.link(o); C.assign(o, mat)
        o.visible_shadow = False
        stagger = f"min(1, max(0, var*1.35 - {0.15 * i:.2f}))"
        C.drive(cu, "bevel_factor_end", None, ctrl, "progress", stagger)
        # flashlight head riding the front of the trail
        head = C.empty(f"FX_TrailHead_{who}", root_c, size=0.15)
        fp = head.constraints.new("FOLLOW_PATH"); fp.target = o; fp.use_fixed_location = True; fp.use_curve_follow = True
        fp.forward_axis = "FORWARD_Y"; fp.up_axis = "UP_Z"
        C.drive(fp, "offset_factor", None, ctrl, "progress", stagger)
        ld = bpy.data.lights.new(f"FX_Senter_{who}", "SPOT"); ld.color = (1.0, 0.93, 0.8); ld.spot_size = deg(38); ld.spot_blend = 0.4
        ld.shadow_soft_size = 0.05
        lo = bpy.data.objects.new(f"FX_Senter_{who}", ld); root_c.objects.link(lo)
        lo.parent = head; lo.location = (0, 0, 1.2); lo.rotation_euler = (deg(-58), 0, 0)   # held at chest height, aimed ahead & down
        fc = ld.driver_add("energy"); d = fc.driver; d.type = "SCRIPTED"
        for nm, path in (("b", '["beam"]'), ("p", '["progress"]')):
            v = d.variables.new(); v.name = nm; v.type = "SINGLE_PROP"; v.targets[0].id = ctrl; v.targets[0].data_path = path
        d.expression = f"250*b*(1 if p*1.35 - {0.15 * i:.2f} > 0.01 else 0)"
        for ob in (o, head):
            ob.parent = R
        hide = Vector((*KID_HIDE, 0))
        report[who] = round(min((Vector((p[0], p[1], 0)) - hide).length for p in pts), 2)
    print("TRAIL closest distance to KidHide (m):", report)
    R["closest_to_kid_m"] = str(report)
    R["note"] = __doc__
    C.stats(root_c)
    C.save(C.ASSETS / "FX_flashlight_trails.blend")


main()
