"""Phase 4 FX, two outputs:
1) assets/CHR_ant_signal.blend  (S12) = CHR_ant_cutaway appended (source untouched) + FX_signal_pulse:
   glowing pulses that start in the THORAX fungal network (not the brain) and run out along each leg
   (body -> femur -> tibia). Near the leg tips the pulse flickers and breaks into a faint haze:
   the 'how' is unknown (claim c07 qualified -> VO "ilmuwan masih nyari tau"). ILLUSTRATIVE hypothesis.
   Controls on RIG_ant: pulse_t 0..1.2 (front of the pulse along the path), doubt 0..1 (break-up near tips).
2) assets/FX_daynight.blend (S13 time-lapse, S07 noon cue): CTRL_daynight['day_time'] in days
   (0 = midnight, 0.5 = noon, 1.5 = next noon) drives sun angle/colour/energy, a weak moon and the world colour.
Run: blender -b -P scripts/build_signal_daynight.py
"""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bmesh
import bpy
from mathutils import Matrix, Vector
from sz_common import *  # noqa
from sz_mech import cell_cloud, seeded_material, rand_dir

PROJ = pathlib.Path(__file__).resolve().parents[1]
rnd = random.Random(12)

# =============================== 1) SIGNAL PULSE ===============================
sc = reset()
with bpy.data.libraries.load(str(PROJ / "assets" / "CHR_ant_cutaway.blend"), link=False) as (src, dst):
    dst.collections = ["CHR_ant", "CHR_ant_internal"]
for c in dst.collections:
    sc.collection.children.link(c)
rig = bpy.data.objects["RIG_ant"]
fx = collection("FX_signal_pulse")
prop(rig, "pulse_t", 0.0, "posisi muka denyut di sepanjang jalur (0 dada -> 1 ujung kaki)", 0.0, 1.2)
prop(rig, "doubt", 1.0, "0 denyut mulus sampai ujung -> 1 pecah/berkedip di ujung (mekanisme belum diketahui)", 0.0, 1.0)


def to_bone(o, bname):
    bpy.context.view_layer.update()
    mw = o.matrix_world.copy()
    o.parent = rig; o.parent_type = "BONE"; o.parent_bone = bname
    bpy.context.view_layer.update()
    o.matrix_world = mw


def pulse_mat():
    m = bpy.data.materials.new("MAT_signal_pulse"); m.use_nodes = True
    nt, L = m.node_tree, m.node_tree.links
    for nd in list(nt.nodes):
        if nd.bl_idname != "ShaderNodeOutputMaterial":
            nt.nodes.remove(nd)
    out = nt.nodes["Material Output"]
    ua = nt.nodes.new("ShaderNodeAttribute"); ua.attribute_type = "GEOMETRY"; ua.attribute_name = "u"; ua.location = (-1400, 200)
    pa = nt.nodes.new("ShaderNodeAttribute"); pa.attribute_type = "OBJECT"; pa.attribute_name = "pulse_t"; pa.location = (-1400, 0)
    da = nt.nodes.new("ShaderNodeAttribute"); da.attribute_type = "OBJECT"; da.attribute_name = "doubt"; da.location = (-1400, -200)
    def M(op, a, b, x, y):
        nd = nt.nodes.new("ShaderNodeMath"); nd.operation = op; nd.location = (x, y)
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)):
                nd.inputs[i].default_value = v
            else:
                L.new(v, nd.inputs[i])
        return nd.outputs[0]
    # head of the pulse: bright band; tail: fading trail behind it
    diff = M("SUBTRACT", pa.outputs["Fac"], ua.outputs["Fac"], -1150, 100)          # >0 behind the front
    band = M("MAXIMUM", M("SUBTRACT", 1.0, M("MULTIPLY", M("ABSOLUTE", diff, 0, -1000, 200), 12.0, -850, 200), -700, 200), 0.0, -550, 200)
    trail = M("MULTIPLY", M("MAXIMUM", M("SUBTRACT", 1.0, M("MULTIPLY", diff, 3.0, -1000, -50), -850, -50), 0.0, -700, -50),
              M("GREATER_THAN", diff, 0.0, -850, -150), -550, -50)
    inten = M("ADD", M("MULTIPLY", band, 6.0, -400, 200), M("MULTIPLY", trail, 1.2, -400, -50), -250, 100)
    # doubt: beyond u=0.7 the signal flickers and weakens
    tc = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-1400, -500)
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.location = (-1150, -500); nz.inputs["Scale"].default_value = 40.0
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    nz.noise_dimensions = "4D"; L.new(pa.outputs["Fac"], nz.inputs["W"])
    flick = M("GREATER_THAN", nz.outputs["Fac"], 0.55, -950, -500)
    far = M("MAXIMUM", M("MINIMUM", M("MULTIPLY", M("SUBTRACT", ua.outputs["Fac"], 0.7, -1150, -300), 4.0, -1000, -300), 1.0, -850, -300), 0.0, -700, -300)
    cut = M("MULTIPLY", far, da.outputs["Fac"], -550, -300)                    # 0..1 how much doubt applies here
    keep = M("ADD", M("SUBTRACT", 1.0, cut, -400, -350), M("MULTIPLY", M("MULTIPLY", cut, flick, -550, -450), 0.5, -400, -450), -250, -350)
    final = M("MULTIPLY", inten, keep, -100, 100)
    em = nt.nodes.new("ShaderNodeEmission"); em.location = (100, 200); em.inputs["Color"].default_value = (1.0, 0.82, 0.38, 1)
    L.new(final, em.inputs["Strength"])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); tr.location = (100, 0)
    fac = M("MINIMUM", M("MULTIPLY", final, 2.0, 100, -150), 1.0, 250, -150)
    ms = nt.nodes.new("ShaderNodeMixShader"); ms.location = (400, 100)
    L.new(fac, ms.inputs[0]); L.new(tr.outputs[0], ms.inputs[1]); L.new(em.outputs[0], ms.inputs[2])
    L.new(ms.outputs[0], out.inputs["Surface"])
    m.diffuse_color = (1.0, 0.82, 0.38, 1)
    return m


M_P = pulse_mat()


def path_tube(name, pts, u0, u1, r, bname):
    bm = bmesh.new(); lay = bm.verts.layers.float.new("u"); sides = 8
    rings = []
    n = len(pts)
    for k, p in enumerate(pts):
        tg = (pts[min(k + 1, n - 1)] - pts[max(k - 1, 0)]).normalized()
        a = tg.orthogonal().normalized(); b = tg.cross(a)
        ring = []
        for j in range(sides):
            ang = 2 * math.pi * j / sides
            v = bm.verts.new(p + (a * math.cos(ang) + b * math.sin(ang)) * r); v[lay] = u0 + (u1 - u0) * k / (n - 1)
            ring.append(v)
        rings.append(ring)
    for k in range(n - 1):
        for j in range(sides):
            bm.faces.new((rings[k][j], rings[k + 1][j], rings[k + 1][(j + 1) % sides], rings[k][(j + 1) % sides]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p_ in me.polygons:
        p_.use_smooth = True
    o = bpy.data.objects.new(name, me); fx.objects.link(o); assign(o, M_P)
    for k in ("pulse_t", "doubt"):
        o[k] = 0.0; drive(o, f'["{k}"]', None, rig, k)
    to_bone(o, bname)


def lerp_pts(a, b, n, wob=0.004):
    return [a.lerp(b, i / (n - 1)) + rand_dir(rnd) * (wob if 0 < i < n - 1 else 0) for i in range(n)]


src_pt = Vector((0, 0.06, 0.165))  # thorax fungal network (NOT the head)
haze_cells = []
for lg in ("front", "mid", "hind"):
    for sd in ("L", "R"):
        fb, tb = rig.data.bones[f"femur_{lg}.{sd}"], rig.data.bones[f"tibia_{lg}.{sd}"]
        c1, knee, ank = fb.head_local.copy(), fb.tail_local.copy(), tb.tail_local.copy()
        l0, l1, l2 = (c1 - src_pt).length, (knee - c1).length, (ank - knee).length
        tot = l0 + l1 + l2
        u_a, u_b = l0 / tot, (l0 + l1) / tot
        path_tube(f"pulse_body_{lg}.{sd}", lerp_pts(src_pt, c1, 8), 0.0, u_a, 0.006, "body")
        path_tube(f"pulse_femur_{lg}.{sd}", lerp_pts(c1, knee, 10), u_a, u_b, 0.005, f"femur_{lg}.{sd}")
        path_tube(f"pulse_tibia_{lg}.{sd}", lerp_pts(knee, ank, 10), u_b, 1.0, 0.004, f"tibia_{lg}.{sd}")
        cells = [(ank.lerp(knee, rnd.uniform(0, 0.4)) + rand_dir(rnd) * rnd.uniform(0.01, 0.05), rand_dir(rnd), 0.006, 0.003, rnd.random())
                 for _ in range(30)]
        hz = cell_cloud(f"pulse_haze_{lg}.{sd}", fx, cells, segs=(6, 4))
        haze_cells.append((hz, f"tibia_{lg}.{sd}"))
M_H = seeded_material("MAT_pulse_haze", (1.0, 0.85, 0.5), prop="haze", emit=2.0, soft=0.1)
for hz, bname in haze_cells:
    assign(hz, M_H); hz["haze"] = 0.0
    fc = hz.driver_add('["haze"]'); fc.driver.type = "SCRIPTED"
    for nm in ("p", "d"):
        v = fc.driver.variables.new(); v.name = nm; v.targets[0].id = rig
        v.targets[0].data_path = '["pulse_t"]' if nm == "p" else '["doubt"]'
    fc.driver.expression = "d*min(1,max(0,(p-0.85)/0.3))"   # haze appears only after the pulse reaches the tips
    to_bone(hz, bname)
rig["pulse_note"] = "ILUSTRASI hipotesis kendali periferal (c07, qualified). Asal denyut = jaringan jamur di dada, BUKAN otak."
stats(fx)
save(PROJ / "assets" / "CHR_ant_signal.blend")

# =============================== 2) DAY / NIGHT ===============================
sc = reset()
root = collection("LGT_daynight")
ctrl = empty("CTRL_daynight", root, (0, 0, 0), kind="SPHERE", size=2)
prop(ctrl, "day_time", 0.5, "hari: 0 tengah malam, 0.25 pagi, 0.5 tengah hari, 0.75 senja; >1 hari berikutnya", 0.0, 30.0)
prop(ctrl, "sun_heading", 0.6, "arah matahari (rad)", -6.3, 6.3)


def dn_driver(obj, path, index, expr, extra=()):
    fc = obj.driver_add(path, index) if index is not None else obj.driver_add(path)
    fc.driver.type = "SCRIPTED"
    for nm, dp in (("t", '["day_time"]'), ("hd", '["sun_heading"]')) + tuple(extra):
        v = fc.driver.variables.new(); v.name = nm; v.targets[0].id = ctrl; v.targets[0].data_path = dp
    fc.driver.expression = expr
    return fc


ELEV = "sin(6.2832*(t-0.25))"  # +1 noon, -1 midnight
sun = bpy.data.objects.new("LGT_sun", bpy.data.lights.new("LGT_sun", "SUN")); root.objects.link(sun)
sun.data.angle = math.radians(1.5)
dn_driver(sun, "rotation_euler", 0, f"1.5708 - 1.45*{ELEV}")       # tilt from zenith: ~5 deg off at noon (c04: noon)
dn_driver(sun, "rotation_euler", 2, "hd")
dn_driver(sun.data, "energy", None, f"4.5*max(0,{ELEV})**0.6")
for i, expr in enumerate(("1.0", f"0.55+0.45*max(0,{ELEV})", f"0.3+0.65*max(0,{ELEV})")):
    dn_driver(sun.data, "color", i, expr)
moon = bpy.data.objects.new("LGT_moon", bpy.data.lights.new("LGT_moon", "SUN")); root.objects.link(moon)
moon.data.color = (0.55, 0.65, 1.0)
moon.rotation_euler = (math.radians(35), 0, math.radians(-120))
dn_driver(moon.data, "energy", None, f"0.25*max(0,-{ELEV})**0.5")
w = bpy.data.worlds.new("WORLD_daynight"); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes["Background"]
for i, (day, night) in enumerate(((0.32, 0.012), (0.4, 0.016), (0.3, 0.035))):
    fc = w.node_tree.driver_add('nodes["Background"].inputs[0].default_value', i)
    fc.driver.type = "SCRIPTED"
    v = fc.driver.variables.new(); v.name = "t"; v.targets[0].id = ctrl; v.targets[0].data_path = '["day_time"]'
    fc.driver.expression = f"{night}+({day}-{night})*max(0,min(1,0.5+{ELEV}))"
fc = w.node_tree.driver_add('nodes["Background"].inputs[1].default_value')
fc.driver.type = "SCRIPTED"; v = fc.driver.variables.new(); v.name = "t"; v.targets[0].id = ctrl; v.targets[0].data_path = '["day_time"]'
fc.driver.expression = f"0.25+0.75*max(0,min(1,0.5+{ELEV}))"
ctrl["note"] = "Fase 7 boleh menambah fill/rim; rig ini hanya siklus hari untuk time-lapse S13 dan cue tengah hari S07."
stats(root)
save(PROJ / "assets" / "FX_daynight.blend")
