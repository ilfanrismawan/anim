"""FX_spores: deterministic Geometry-Nodes spore FX (no particle sim, scrub-safe). 1 BU = 1 cm.
Two emitters sharing one node group GN_spores:
  FX_spores_discharge  - S14: spores shot DOWN from the ascoma onto the forest floor below (claim c09).
                          Parent it to ATT_ascoma (CHR_ant_dead_stalk) in the shot.
  FX_spores_drift      - S03: a few spores drifting/settling in still air (conceptual; entry route NOT shown, c18).
Controls (object custom props, drive the modifier):  spore_time (seconds since start), plus per-emitter presets.
Physics is stylized: initial speed, drag-free fall with a little turbulence; NOT measured ballistics.
Run: blender -b -P scripts/build_fx_spores.py
"""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
from sz_common import *  # noqa

PROJ = pathlib.Path(__file__).resolve().parents[1]
sc = reset()
root = collection("FX_spores")

ng = bpy.data.node_groups.new("GN_spores", "GeometryNodeTree")
I = ng.interface
def sock(name, typ="NodeSocketFloat", default=None, io="INPUT"):
    s = I.new_socket(name, in_out=io, socket_type=typ)
    if default is not None:
        s.default_value = default
    return s
sock("Geometry", "NodeSocketGeometry")
P = {}
for nm, dv in (("Time", 0.0), ("Count", 400), ("Release Window", 2.0), ("Speed", 6.0), ("Cone", 0.35), ("Gravity", 4.0),
               ("Turbulence", 0.4), ("Lifetime", 4.0), ("Size", 0.02), ("Stretch", 3.0), ("Seed", 1),
               ("Spawn Radius", 0.03), ("Drift Down", 0.0), ("Floor", -1000.0)):
    typ = "NodeSocketInt" if nm in ("Count", "Seed") else "NodeSocketFloat"
    P[nm] = sock(nm, typ, dv)
sock("Spore Material", "NodeSocketMaterial")
sock("Geometry", "NodeSocketGeometry", io="OUTPUT")

N, L = ng.nodes, ng.links
gi = N.new("NodeGroupInput"); gi.location = (-1600, 0)
go = N.new("NodeGroupOutput"); go.location = (1600, 0)
def n(kind, x, y, **kw):
    nd = N.new(kind); nd.location = (x, y)
    for k, v in kw.items():
        setattr(nd, k, v)
    return nd
def math_(op, a, b, x, y):
    m = n("ShaderNodeMath", x, y, operation=op)
    for i, v in enumerate((a, b)):
        if isinstance(v, (int, float)):
            m.inputs[i].default_value = v
        else:
            L.new(v, m.inputs[i])
    return m.outputs[0]

pts = n("GeometryNodePoints", -1300, 300); L.new(gi.outputs["Count"], pts.inputs["Count"])
idx = n("GeometryNodeInputIndex", -1400, -300)
def rnd(kind, lo, hi, seed_off, x, y):
    r = n("FunctionNodeRandomValue", x, y, data_type=kind)
    want = "NodeSocketFloat" if kind == "FLOAT" else "NodeSocketVector"
    av = lambda s: getattr(s, "is_available", getattr(s, "enabled", True))
    mn = [s for s in r.inputs if s.name == "Min" and av(s) and s.bl_idname.startswith(want)][0]
    mx = [s for s in r.inputs if s.name == "Max" and av(s) and s.bl_idname.startswith(want)][0]
    mn.default_value = lo; mx.default_value = hi
    L.new(idx.outputs[0], r.inputs["ID"])
    sd = math_("ADD", gi.outputs["Seed"], float(seed_off), x - 200, y - 120)
    L.new(sd, r.inputs["Seed"])
    return [s for s in r.outputs if av(s) and s.bl_idname.startswith(want)][0]
delay = math_("MULTIPLY", rnd("FLOAT", 0.0, 1.0, 1, -1200, -100), gi.outputs["Release Window"], -1000, -100)
t = math_("SUBTRACT", gi.outputs["Time"], delay, -850, -100)                # local time per spore
# direction: downward cone (-Z of the emitter) widened by Cone
vx = math_("MULTIPLY", rnd("FLOAT", -1.0, 1.0, 2, -1200, -400), gi.outputs["Cone"], -1000, -400)
vy = math_("MULTIPLY", rnd("FLOAT", -1.0, 1.0, 3, -1200, -550), gi.outputs["Cone"], -1000, -550)
dirv = n("ShaderNodeCombineXYZ", -850, -450); L.new(vx, dirv.inputs[0]); L.new(vy, dirv.inputs[1]); dirv.inputs[2].default_value = -1.0
norm = n("ShaderNodeVectorMath", -700, -450, operation="NORMALIZE"); L.new(dirv.outputs[0], norm.inputs[0])
spd = math_("MULTIPLY", gi.outputs["Speed"], rnd("FLOAT", 0.6, 1.2, 4, -1000, -700), -850, -700)
tpos = math_("MAXIMUM", t, 0.0, -700, -100)
dist = math_("MULTIPLY", spd, tpos, -550, -650)
vel = n("ShaderNodeVectorMath", -400, -450, operation="SCALE"); L.new(norm.outputs[0], vel.inputs[0]); L.new(dist, vel.inputs["Scale"])
# gravity + slow settling: z -= 0.5 g t^2 + driftdown*t
t2 = math_("MULTIPLY", tpos, tpos, -550, -900)
gz = math_("MULTIPLY", t2, gi.outputs["Gravity"], -400, -900)
gz = math_("MULTIPLY", gz, -0.5, -250, -900)
dd = math_("MULTIPLY", tpos, gi.outputs["Drift Down"], -400, -1050)
gz = math_("SUBTRACT", gz, dd, -100, -950)
gvec = n("ShaderNodeCombineXYZ", 50, -900); L.new(gz, gvec.inputs[2])
# turbulence: noise sampled at (index, time)
ncoord = n("ShaderNodeCombineXYZ", -550, -1250)
fid = math_("MULTIPLY", idx.outputs[0], 0.37, -700, -1250); L.new(fid, ncoord.inputs[0]); L.new(math_("MULTIPLY", tpos, 0.6, -700, -1350), ncoord.inputs[1])
nz = n("ShaderNodeTexNoise", -400, -1250); nz.noise_dimensions = "3D"; L.new(ncoord.outputs[0], nz.inputs["Vector"]); nz.inputs["Scale"].default_value = 1.0
cen = n("ShaderNodeVectorMath", -200, -1250, operation="SUBTRACT"); L.new(nz.outputs["Color"], cen.inputs[0]); cen.inputs[1].default_value = (0.5, 0.5, 0.5)
turb = n("ShaderNodeVectorMath", 0, -1250, operation="SCALE"); L.new(cen.outputs[0], turb.inputs[0])
L.new(math_("MULTIPLY", gi.outputs["Turbulence"], tpos, -200, -1400), turb.inputs["Scale"])
# spawn offset (small sphere around emitter)
sp = rnd("FLOAT_VECTOR", (-1, -1, -1), (1, 1, 1), 5, -1200, -1550)
spo = n("ShaderNodeVectorMath", -1000, -1550, operation="SCALE"); L.new(sp, spo.inputs[0]); L.new(gi.outputs["Spawn Radius"], spo.inputs["Scale"])
s1 = n("ShaderNodeVectorMath", 200, -600, operation="ADD"); L.new(vel.outputs[0], s1.inputs[0]); L.new(gvec.outputs[0], s1.inputs[1])
s2 = n("ShaderNodeVectorMath", 350, -700, operation="ADD"); L.new(s1.outputs[0], s2.inputs[0]); L.new(turb.outputs[0], s2.inputs[1])
s3 = n("ShaderNodeVectorMath", 500, -800, operation="ADD"); L.new(s2.outputs[0], s3.inputs[0]); L.new(spo.outputs[0], s3.inputs[1])
# land on the floor (object-space Z) and stay there
sep = n("ShaderNodeSeparateXYZ", 560, -900); L.new(s3.outputs[0], sep.inputs[0])
zc = n("ShaderNodeMath", 560, -1050, operation="MAXIMUM"); L.new(sep.outputs[2], zc.inputs[0]); L.new(gi.outputs["Floor"], zc.inputs[1])
cmb = n("ShaderNodeCombineXYZ", 600, -800); L.new(sep.outputs[0], cmb.inputs[0]); L.new(sep.outputs[1], cmb.inputs[1]); L.new(zc.outputs[0], cmb.inputs[2])
setp = n("GeometryNodeSetPosition", 650, 300); L.new(pts.outputs[0], setp.inputs["Geometry"]); L.new(cmb.outputs[0], setp.inputs["Position"])
# alive = 0 < t < lifetime
c1 = n("FunctionNodeCompare", 300, 100, data_type="FLOAT", operation="LESS_EQUAL"); L.new(t, c1.inputs[0]); c1.inputs[1].default_value = 0.0
c2 = n("FunctionNodeCompare", 300, -50, data_type="FLOAT", operation="GREATER_THAN"); L.new(t, c2.inputs[0]); L.new(gi.outputs["Lifetime"], c2.inputs[1])
dead = n("FunctionNodeBooleanMath", 450, 50, operation="OR"); L.new(c1.outputs[0], dead.inputs[0]); L.new(c2.outputs[0], dead.inputs[1])
dl = n("GeometryNodeDeleteGeometry", 850, 300); L.new(setp.outputs[0], dl.inputs["Geometry"]); L.new(dead.outputs[0], dl.inputs["Selection"])
# instance: small elongated spore aligned to its velocity
ico = n("GeometryNodeMeshUVSphere", 850, 0); ico.inputs["Segments"].default_value = 8; ico.inputs["Rings"].default_value = 5
ico.inputs["Radius"].default_value = 1.0
align = n("FunctionNodeAlignRotationToVector", 850, -200); align.axis = "Z"; L.new(s1.outputs[0], align.inputs["Vector"])
scl = n("ShaderNodeCombineXYZ", 850, -400)
L.new(gi.outputs["Size"], scl.inputs[0]); L.new(gi.outputs["Size"], scl.inputs[1]); L.new(math_("MULTIPLY", gi.outputs["Size"], gi.outputs["Stretch"], 700, -500), scl.inputs[2])
inst = n("GeometryNodeInstanceOnPoints", 1050, 200); L.new(dl.outputs[0], inst.inputs["Points"]); L.new(ico.outputs["Mesh"], inst.inputs["Instance"])
L.new(align.outputs[0], inst.inputs["Rotation"]); L.new(scl.outputs[0], inst.inputs["Scale"])
real = n("GeometryNodeRealizeInstances", 1250, 200); L.new(inst.outputs[0], real.inputs[0])
smat = n("GeometryNodeSetMaterial", 1400, 200); L.new(real.outputs[0], smat.inputs["Geometry"]); L.new(gi.outputs["Spore Material"], smat.inputs["Material"])
L.new(smat.outputs[0], go.inputs[0])

M_SP = principled("MAT_spore", (0.95, 0.9, 0.7), rough=0.5, emit=(1.0, 0.85, 0.5), emit_strength=1.2)


def emitter(name, preset):
    me = bpy.data.meshes.new(name); o = bpy.data.objects.new(name, me); root.objects.link(o)
    md = o.modifiers.new("GN_spores", "NODES"); md.node_group = ng
    ids = {it.name: it.identifier for it in ng.interface.items_tree if getattr(it, "in_out", "") == "INPUT"}
    inp = md.properties.inputs  # Blender 5.x: modifier inputs live here (no ID-props)
    for k, v in preset.items():
        getattr(inp, ids[k]).value = v
    getattr(inp, ids["Spore Material"]).value = M_SP
    prop(o, "spore_time", 0.0, "detik sejak spora mulai keluar (animasikan di shot)", 0.0, 60.0)
    fc = o.driver_add(f'modifiers["GN_spores"].properties.inputs.{ids["Time"]}.value')
    fc.driver.type = "SCRIPTED"; v = fc.driver.variables.new(); v.name = "t"
    v.targets[0].id = o; v.targets[0].data_path = '["spore_time"]'; fc.driver.expression = "t"
    return o


dis = emitter("FX_spores_discharge", {"Count": 600, "Release Window": 3.0, "Speed": 9.0, "Cone": 0.45, "Gravity": 2.0,
                                      "Turbulence": 1.2, "Lifetime": 40.0, "Size": 0.012, "Stretch": 4.0, "Seed": 7, "Spawn Radius": 0.03,
                                      "Floor": -23.5})
dis["note"] = ("Ditembakkan ke BAWAH (sumbu -Z lokal). Tempel ke ATT_ascoma; jatuh ~2-3 dtk lalu diam di lantai. "
              "Set input Floor = -(tinggi ATT_ascoma di atas tanah) bila posisi berbeda.")
drf = emitter("FX_spores_drift", {"Count": 60, "Release Window": 0.5, "Speed": 0.25, "Cone": 1.5, "Gravity": 0.0, "Drift Down": 0.35,
                                  "Turbulence": 0.8, "Lifetime": 12.0, "Size": 0.03, "Stretch": 2.0, "Seed": 3, "Spawn Radius": 1.5})
drf.location = (3, 0, 0)
drf["note"] = "S03: spora melayang turun pelan. Rute masuk ke tubuh semut TIDAK digambarkan (klaim c18 belum terverifikasi)."
stats(root)
save(PROJ / "assets" / "FX_spores.blend")
