"""Build FX_dream.blend (meters, Z up). Lightweight Eevee FX, no volumetrics (APU-friendly).
- FX_ShadowFigure : blobby metaball silhouette (hallucination), smoky alpha material, no face.
- FX_ChestWeight  : flattened smoky blob that 'presses' on the chest (S06).
- FX_DreamStream  : Geometry Nodes particle stream between FX_Stream_Start and FX_Stream_End (S16).
- MAT_DreamGhost  : glowing translucent material for the dream projection of the kid (S10), see kt_fx.py.
Per-object controls are custom props read by the shaders through Attribute(OBJECT):
  fx_form 0..1 (0 = dissolved/invisible, 1 = solid shape), fx_density 0..1, fx_rim 0..1.
All of these visuals are illustrative metaphors, not depictions of real entities."""
import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
from mathutils import Vector
import kt_common as C

deg = math.radians
C.reset()
col = C.collection("FX_dream")
root = C.empty("FX_Root", col, kind="SPHERE", size=0.1)


def attr(nt, name, loc):
    a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_type = "OBJECT"; a.attribute_name = name
    a.location = loc
    return a


def math_node(nt, op, loc, a=None, b=None, clamp=False):
    n = nt.nodes.new("ShaderNodeMath"); n.operation = op; n.location = loc; n.use_clamp = clamp
    if a is not None:
        n.inputs[0].default_value = a
    if b is not None:
        n.inputs[1].default_value = b
    return n


# ---------------- smoke material (shadow figure + chest weight) ----------------
def smoke_material():
    m = bpy.data.materials.new("MAT_ShadowSmoke"); m.use_nodes = True
    m.surface_render_method = "BLENDED"; m.use_backface_culling = True
    try:
        m.use_transparency_overlap = False
    except AttributeError:
        pass
    nt = m.node_tree; L = nt.links
    bsdf = nt.nodes["Principled BSDF"]; bsdf.location = (600, 0)
    bsdf.inputs["Base Color"].default_value = (0.004, 0.005, 0.009, 1)
    bsdf.inputs["Roughness"].default_value = 1.0
    bsdf.inputs["Emission Color"].default_value = (0.35, 0.45, 0.9, 1)
    tc = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-900, 200)
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.location = (-650, 200); nz.name = "SmokeNoise"
    nz.noise_dimensions = "4D"
    nz.inputs["Scale"].default_value = 2.6; nz.inputs["Detail"].default_value = 4.0
    nz.inputs["Roughness"].default_value = 0.6
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    C.drive(nz.inputs["W"], "default_value", None, root, "time_scale", "frame/30*0.45*var")
    form = attr(nt, "fx_form", (-650, -100))
    dens = attr(nt, "fx_density", (-650, -250))
    rim = attr(nt, "fx_rim", (-650, -400))
    # mask = maprange(noise + form*0.6, 0.72..0.92)
    add = math_node(nt, "MULTIPLY_ADD", (-400, 150)); add.inputs[1].default_value = 0.6
    L.new(form.outputs["Fac"], add.inputs[0]); L.new(nz.outputs["Fac"], add.inputs[2])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.location = (-200, 150)
    mr.inputs["From Min"].default_value = 0.72; mr.inputs["From Max"].default_value = 0.92
    L.new(add.outputs[0], mr.inputs["Value"])
    # soft silhouette: core = (1 - facing)^0.8
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.location = (-650, -550); lw.inputs["Blend"].default_value = 0.35
    inv = math_node(nt, "SUBTRACT", (-400, -500), a=1.0, clamp=True); L.new(lw.outputs["Facing"], inv.inputs[1])
    pw = math_node(nt, "POWER", (-200, -500), b=0.8); L.new(inv.outputs[0], pw.inputs[0])
    a1 = math_node(nt, "MULTIPLY", (0, 50), clamp=True); L.new(mr.outputs["Result"], a1.inputs[0]); L.new(pw.outputs[0], a1.inputs[1])
    a2 = math_node(nt, "MULTIPLY", (200, 50), clamp=True); L.new(a1.outputs[0], a2.inputs[0]); L.new(dens.outputs["Fac"], a2.inputs[1])
    L.new(a2.outputs[0], bsdf.inputs["Alpha"])
    # faint cool rim so the silhouette separates from the dark wardrobe
    sq = math_node(nt, "POWER", (-200, -700), b=2.0); L.new(lw.outputs["Facing"], sq.inputs[0])
    rs = math_node(nt, "MULTIPLY", (200, -600)); L.new(sq.outputs[0], rs.inputs[0]); L.new(rim.outputs["Fac"], rs.inputs[1])
    rs2 = math_node(nt, "MULTIPLY", (400, -600), b=0.6); L.new(rs.outputs[0], rs2.inputs[0])
    L.new(rs2.outputs[0], bsdf.inputs["Emission Strength"])
    m.diffuse_color = (0.01, 0.01, 0.02, 1)
    return m


C.prop(root, "time_scale", 1.0, "Speed multiplier of the smoke churn (all smoke materials)", 0.0, 5.0)
SMOKE = smoke_material()


def fx_props(o, form=1.0, density=0.95, rim=0.4):
    C.prop(o, "fx_form", form, "0 = dissolved/invisible, 1 = solid shape", 0.0, 1.0)
    C.prop(o, "fx_density", density, "overall opacity", 0.0, 1.0)
    C.prop(o, "fx_rim", rim, "faint cool edge glow for readability", 0.0, 1.0)


def metaball(name, elems, loc, res=0.04):
    mb = bpy.data.metaballs.new(name); mb.resolution = res; mb.render_resolution = res * 0.7
    o = bpy.data.objects.new(name, mb); col.objects.link(o); o.location = loc; o.parent = root
    for (p, r, kind, size, stiff) in elems:
        e = mb.elements.new(type=kind); e.co = p; e.radius = r; e.stiffness = stiff
        if size:
            e.size_x, e.size_y, e.size_z = size
    mb.materials.append(SMOKE)
    o.visible_shadow = False
    return o


# ---------------- shadow figure (~1.75 m, slightly hunched, leaning toward +Y/+X = the bed) ----------------
FIG = [   # (pos, radius, type, ellipsoid size, stiffness); radii large enough that elements merge
    ((0, 0.04, 1.6), 0.24, "BALL", None, 2.0),                    # head (no face)
    ((0, 0.0, 1.38), 0.3, "ELLIPSOID", (1.5, 0.7, 0.7), 2.0),     # shoulders
    ((0, -0.02, 1.12), 0.34, "ELLIPSOID", (1.0, 0.6, 1.2), 2.0),  # torso
    ((0, -0.02, 0.78), 0.32, "ELLIPSOID", (0.85, 0.55, 1.2), 2.0),  # lower body
    ((0.0, 0.0, 0.45), 0.26, "ELLIPSOID", (0.7, 0.5, 1.3), 1.8),  # trailing smoke
    ((0.04, -0.03, 0.2), 0.18, "BALL", None, 1.4),
    ((-0.05, 0.02, 0.06), 0.12, "BALL", None, 1.0),
    ((0.33, 0.04, 1.05), 0.12, "ELLIPSOID", (0.7, 0.7, 3.2), 2.0),   # long arm L
    ((-0.33, 0.04, 1.05), 0.12, "ELLIPSOID", (0.7, 0.7, 3.2), 2.0),  # long arm R
]
fig = metaball("FX_ShadowFigure", FIG, (0, 0, 0))
fig.rotation_euler = (deg(-8), 0, 0)   # forward hunch (toward -Y local = toward the viewer/bed when aimed)
fx_props(fig)
C.empty("ANCHOR_FigureHead", col, loc=(0, 0.02, 1.58), size=0.06).parent = fig

# ---------------- chest weight blob ----------------
CW = [((0, 0, 0), 0.22, "ELLIPSOID", (1.4, 1.1, 0.5), 2.0),
      ((0.13, 0.08, 0.03), 0.16, "BALL", None, 1.6),
      ((-0.14, -0.05, 0.02), 0.15, "BALL", None, 1.6),
      ((0.02, -0.13, 0.05), 0.13, "BALL", None, 1.4)]
cw = metaball("FX_ChestWeight", CW, (1.5, 0, 0.3), res=0.025)
fx_props(cw, density=0.9, rim=0.25)

# ---------------- dream ghost material (projection of the kid) ----------------
g = bpy.data.materials.new("MAT_DreamGhost"); g.use_nodes = True; g.use_fake_user = True
g.surface_render_method = "BLENDED"; g.use_backface_culling = True
nt = g.node_tree; L = nt.links; nt.nodes.clear()
out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (700, 0)
em = nt.nodes.new("ShaderNodeEmission"); em.location = (300, 100)
tr = nt.nodes.new("ShaderNodeBsdfTransparent"); tr.location = (300, -100)
mix = nt.nodes.new("ShaderNodeMixShader"); mix.location = (500, 0)
lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.location = (-500, 0); lw.inputs["Blend"].default_value = 0.4
col_r = C.ramp(nt, [(0.0, (0.35, 0.55, 1.0)), (1.0, (1.0, 0.85, 0.55))], name="GhostColor", loc=(-200, 200))
L.new(lw.outputs["Facing"], col_r.inputs["Fac"])
L.new(col_r.outputs["Color"], em.inputs["Color"])
es = math_node(nt, "MULTIPLY_ADD", (-200, -50)); es.inputs[1].default_value = 3.0; es.inputs[2].default_value = 0.6
L.new(lw.outputs["Facing"], es.inputs[0]); L.new(es.outputs[0], em.inputs["Strength"])
dens = attr(nt, "fx_density", (-500, -250))
fac = math_node(nt, "MULTIPLY_ADD", (-200, -250), clamp=True); fac.inputs[1].default_value = 0.6; fac.inputs[2].default_value = 0.15
L.new(lw.outputs["Facing"], fac.inputs[0])
fd = math_node(nt, "MULTIPLY", (100, -250), clamp=True); L.new(fac.outputs[0], fd.inputs[0]); L.new(dens.outputs["Fac"], fd.inputs[1])
L.new(tr.outputs[0], mix.inputs[1]); L.new(em.outputs[0], mix.inputs[2]); L.new(fd.outputs[0], mix.inputs[0])
L.new(mix.outputs[0], out.inputs["Surface"])

# ---------------- dream particle material ----------------
pm = bpy.data.materials.new("MAT_DreamParticle"); pm.use_nodes = True
nt = pm.node_tree; L = nt.links; nt.nodes.clear()
out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (500, 0)
em = nt.nodes.new("ShaderNodeEmission"); em.location = (250, 0)
oi = nt.nodes.new("ShaderNodeObjectInfo"); oi.location = (-400, 0)
r = C.ramp(nt, [(0.0, (0.45, 0.6, 1.0)), (0.6, (0.75, 0.7, 1.0)), (1.0, (1.0, 0.82, 0.5))], name="ParticleColor", loc=(-150, 50))
L.new(oi.outputs["Random"], r.inputs["Fac"]); L.new(r.outputs["Color"], em.inputs["Color"])
em.inputs["Strength"].default_value = 1.6
L.new(em.outputs[0], out.inputs["Surface"])

# ---------------- dream stream (Geometry Nodes) ----------------
st = C.empty("FX_Stream_Start", col, loc=(0, 0, 1.0), size=0.05); st.parent = root
en = C.empty("FX_Stream_End", col, loc=(-1.2, -1.2, 1.3), size=0.05); en.parent = root
ng = bpy.data.node_groups.new("GN_DreamStream", "GeometryNodeTree")
I = ng.interface
def sock(name, io, kind, default=None, mn=None, mx=None):
    s = I.new_socket(name, in_out=io, socket_type=kind)
    if default is not None:
        s.default_value = default
    if mn is not None:
        s.min_value = mn
    if mx is not None:
        s.max_value = mx
    return s
sock("Geometry", "INPUT", "NodeSocketGeometry")
sock("Geometry", "OUTPUT", "NodeSocketGeometry")
S = {
    "Count": sock("Count", "INPUT", "NodeSocketInt", 160, 1, 2000),
    "Speed": sock("Speed", "INPUT", "NodeSocketFloat", 0.25, 0.0, 5.0),
    "Grow": sock("Grow", "INPUT", "NodeSocketFloat", 1.0, 0.0, 1.0),
    "Arc": sock("Arc", "INPUT", "NodeSocketFloat", 0.25, -2.0, 2.0),
    "Spread": sock("Spread", "INPUT", "NodeSocketFloat", 0.06, 0.0, 1.0),
    "Size": sock("Size", "INPUT", "NodeSocketFloat", 0.008, 0.0, 0.2),
}
N = ng.nodes; L = ng.links
gi = N.new("NodeGroupInput"); gi.location = (-1600, 0)
go = N.new("NodeGroupOutput"); go.location = (900, 0)
def n(kind, loc, **props):
    x = N.new(kind); x.location = loc
    for k, v in props.items():
        setattr(x, k, v)
    return x
def vin(node, name, typ):
    return next(s for s in node.inputs if s.name == name and s.type == typ)
def vout(node, name, typ):
    return next(s for s in node.outputs if s.name == name and s.type == typ)

os_ = n("GeometryNodeObjectInfo", (-1350, 300), transform_space="RELATIVE"); os_.inputs["Object"].default_value = st
oe = n("GeometryNodeObjectInfo", (-1350, 100), transform_space="RELATIVE"); oe.inputs["Object"].default_value = en
os_.name = "StartInfo"; oe.name = "EndInfo"
mid = n("ShaderNodeVectorMath", (-1100, 200), operation="MULTIPLY_ADD")   # (S+E)*0.5 + up*arc
add = n("ShaderNodeVectorMath", (-1250, 200), operation="ADD")
L.new(os_.outputs["Location"], add.inputs[0]); L.new(oe.outputs["Location"], add.inputs[1])
comb = n("ShaderNodeCombineXYZ", (-1250, 0)); L.new(gi.outputs["Arc"], comb.inputs["Z"])
half = n("ShaderNodeVectorMath", (-1100, 50), operation="SCALE"); half.inputs["Scale"].default_value = 0.5
L.new(add.outputs[0], half.inputs[0])
upd = n("ShaderNodeVectorMath", (-950, 100), operation="ADD"); L.new(half.outputs[0], upd.inputs[0]); L.new(comb.outputs[0], upd.inputs[1])
N.remove(mid)
bez = n("GeometryNodeCurveQuadraticBezier", (-800, 250)); bez.inputs["Resolution"].default_value = 48
L.new(os_.outputs["Location"], bez.inputs["Start"]); L.new(upd.outputs[0], bez.inputs["Middle"]); L.new(oe.outputs["Location"], bez.inputs["End"])

line = n("GeometryNodeMeshLine", (-1100, -300)); L.new(gi.outputs["Count"], line.inputs["Count"])
pts = n("GeometryNodeMeshToPoints", (-900, -300)); L.new(line.outputs["Mesh"], pts.inputs["Mesh"])
idx = n("GeometryNodeInputIndex", (-1100, -500))
tm = n("GeometryNodeInputSceneTime", (-1100, -650))
toF = n("ShaderNodeMath", (-900, -500), operation="DIVIDE"); L.new(idx.outputs[0], toF.inputs[0]); L.new(gi.outputs["Count"], toF.inputs[1])
spd = n("ShaderNodeMath", (-900, -650), operation="MULTIPLY"); L.new(tm.outputs["Seconds"], spd.inputs[0]); L.new(gi.outputs["Speed"], spd.inputs[1])
tsum = n("ShaderNodeMath", (-700, -550), operation="ADD"); L.new(toF.outputs[0], tsum.inputs[0]); L.new(spd.outputs[0], tsum.inputs[1])
t = n("ShaderNodeMath", (-550, -550), operation="FRACT"); L.new(tsum.outputs[0], t.inputs[0])
samp = n("GeometryNodeSampleCurve", (-350, 200))
try:
    samp.mode = "FACTOR"
except Exception:
    pass
L.new(bez.outputs["Curve"], samp.inputs["Curves"]); L.new(t.outputs[0], samp.inputs["Factor"])
# taper = sin(pi*t)
tp = n("ShaderNodeMath", (-350, -700), operation="MULTIPLY"); tp.inputs[1].default_value = math.pi; L.new(t.outputs[0], tp.inputs[0])
taper = n("ShaderNodeMath", (-200, -700), operation="SINE"); L.new(tp.outputs[0], taper.inputs[0])
rv = n("FunctionNodeRandomValue", (-350, -300), data_type="FLOAT_VECTOR")
vin(rv, "Min", "VECTOR").default_value = (-1, -1, -1); vin(rv, "Max", "VECTOR").default_value = (1, 1, 1)
L.new(idx.outputs[0], vin(rv, "ID", "INT"))
sp = n("ShaderNodeMath", (-200, -500), operation="MULTIPLY"); L.new(gi.outputs["Spread"], sp.inputs[0]); L.new(taper.outputs[0], sp.inputs[1])
off = n("ShaderNodeVectorMath", (-50, -300), operation="SCALE"); L.new(vout(rv, "Value", "VECTOR"), off.inputs[0]); L.new(sp.outputs[0], off.inputs["Scale"])
pos = n("ShaderNodeVectorMath", (100, 0), operation="ADD"); L.new(samp.outputs["Position"], pos.inputs[0]); L.new(off.outputs[0], pos.inputs[1])
setp = n("GeometryNodeSetPosition", (250, -200)); L.new(pts.outputs["Points"], setp.inputs["Geometry"]); L.new(pos.outputs[0], setp.inputs["Position"])
gt = n("ShaderNodeMath", (250, -450), operation="GREATER_THAN"); L.new(t.outputs[0], gt.inputs[0]); L.new(gi.outputs["Grow"], gt.inputs[1])
dele = n("GeometryNodeDeleteGeometry", (420, -200)); dele.domain = "POINT"
L.new(setp.outputs["Geometry"], dele.inputs["Geometry"]); L.new(gt.outputs[0], dele.inputs["Selection"])
ico = n("GeometryNodeMeshIcoSphere", (250, -650)); ico.inputs["Subdivisions"].default_value = 1; ico.inputs["Radius"].default_value = 1.0
smat = n("GeometryNodeSetMaterial", (420, -650)); L.new(ico.outputs["Mesh"], smat.inputs["Geometry"]); smat.name = "SetParticleMat"; smat.inputs["Material"].default_value = pm
rs = n("FunctionNodeRandomValue", (250, -850), data_type="FLOAT")
vin(rs, "Min", "VALUE").default_value = 0.4; vin(rs, "Max", "VALUE").default_value = 1.0
L.new(idx.outputs[0], vin(rs, "ID", "INT"))
sc1 = n("ShaderNodeMath", (420, -850), operation="MULTIPLY"); L.new(vout(rs, "Value", "VALUE"), sc1.inputs[0]); L.new(gi.outputs["Size"], sc1.inputs[1])
tsq = n("ShaderNodeMath", (420, -1000), operation="POWER"); tsq.inputs[1].default_value = 0.5; L.new(taper.outputs[0], tsq.inputs[0])
sc2 = n("ShaderNodeMath", (580, -900), operation="MULTIPLY"); L.new(sc1.outputs[0], sc2.inputs[0]); L.new(tsq.outputs[0], sc2.inputs[1])
inst = n("GeometryNodeInstanceOnPoints", (650, -200))
L.new(dele.outputs["Geometry"], inst.inputs["Points"]); L.new(smat.outputs["Geometry"], inst.inputs["Instance"]); L.new(sc2.outputs[0], inst.inputs["Scale"])
L.new(inst.outputs["Instances"], go.inputs["Geometry"])

me = bpy.data.meshes.new("FX_DreamStream"); so = bpy.data.objects.new("FX_DreamStream", me); col.objects.link(so)
so.visible_shadow = False
mod = so.modifiers.new("GN_DreamStream", "NODES"); mod.node_group = ng
ident = {it.name: it.identifier for it in ng.interface.items_tree if getattr(it, "in_out", "") == "INPUT"}
for k in ("Count", "Speed", "Grow", "Arc", "Spread", "Size"):
    getattr(mod.properties.inputs, ident[k]).value = S[k].default_value   # Blender 5.2: properties.inputs.<id>.value
so["gn_inputs"] = str(ident)

C.stats(col)
C.save(C.ASSETS / "FX_dream.blend")
