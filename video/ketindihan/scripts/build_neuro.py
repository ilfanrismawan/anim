"""Build ASSET_neuro.blend - stylized, ILLUSTRATIVE neuro assets (not anatomical measurements).
Collections:
  NEURO_brain : cerebrum hemispheres, cerebellum, brainstem, brainstem 'hold' gate. Built in CHR_kid head space:
                BRAIN_Root = kid head centre (rest pose (0,0,1.01)); fits inside the kid head. Scale up for hero shots.
  NEURO_path  : spinal cord + motor nerve to the left thigh, in CHR_kid REST space (NPATH_Root = KID_Root).
                A cyan 'hold' pulse travels brainstem -> lumbar motor neuron; a gate sits on that motor neuron.
  NEURO_synapse: macro set (illustrative scale, ~1 BU = ~10 um) of a motor neuron in the spinal cord receiving
                'hold' messages (GABA/glycine, claim c04) from an inhibitory terminal; the gate on its axon start closes,
                so no pulse reaches the muscle fibres, which stay relaxed.
Controls are custom props on each root (keyframeable)."""
import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bmesh
import bpy
from mathutils import Vector
import kt_common as C
import kt_mats as M

deg = math.radians
C.reset()
sc = bpy.context.scene


def val_node(nt, name, loc, v=0.0):
    n = nt.nodes.new("ShaderNodeValue"); n.name = n.label = name; n.location = loc; n.outputs[0].default_value = v
    return n


def emissive(name, color, strength=0.0):
    return C.principled(name, color, rough=0.4, emit=color, emit_strength=strength)


# ============================ shared: gate ============================
def make_gate(prefix, coll, parent, loc, radius, root, prop="gate_closed", rot=(0, 0, 0)):
    """Ring + two sliding half-doors. root[prop] 0 = open, 1 = closed. Illustrative 'hold' symbol."""
    g = C.empty(f"{prefix}_Gate", coll, loc=loc, size=radius); g.parent = parent; g.rotation_euler = rot
    ring_m = emissive(f"MAT_{prefix}_GateRing", (0.3, 0.9, 1.0), 0.0)
    door_m = emissive(f"MAT_{prefix}_GateDoor", (0.25, 0.75, 1.0), 0.0)
    ring = C.prim("torus", f"{prefix}_GateRing", coll, major_radius=radius, minor_radius=radius * 0.16)
    ring.parent = g; ring.rotation_euler = (deg(90), 0, 0); C.assign(ring, ring_m)
    for s in (1, -1):
        d = C.prim("cyl", f"{prefix}_GateDoor{'R' if s > 0 else 'L'}", coll, vertices=32, radius=radius * 0.92, depth=radius * 0.12)
        bm = bmesh.new(); bm.from_mesh(d.data)
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0),
                               plane_no=(-s, 0, 0), clear_inner=True)
        bmesh.ops.holes_fill(bm, edges=bm.edges[:], sides=0)
        bm.to_mesh(d.data); bm.free()
        d.parent = g; d.rotation_euler = (deg(90), 0, 0); C.assign(d, door_m)
        C.drive(d, "location", 0, root, prop, f"{s}*{radius * 1.05}*(1-var)")
    C.drive(ring_m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], "default_value", None, root, prop, "0.3+3*var")
    C.drive(door_m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], "default_value", None, root, prop, "2*var")
    return g


# ============================ NEURO_brain ============================
bcol = C.collection("NEURO_brain")
broot = C.empty("BRAIN_Root", bcol, kind="SPHERE", size=0.03)
C.prop(broot, "dream_glow", 0.0, "Soft moving blue-violet glow = dreaming (illustrative)", 0.0, 1.0)
C.prop(broot, "awake_glow", 0.0, "Warm overall glow = mind awake (illustrative, no specific region claimed)", 0.0, 1.0)
C.prop(broot, "hold_signal", 0.0, "Cyan glow in the brainstem = sending the 'hold' message to motor neurons", 0.0, 1.0)
C.prop(broot, "gate_closed", 1.0, "Brainstem gate symbol 0=open 1=closed", 0.0, 1.0)
C.prop(broot, "cutaway", 0.0, "1 = hide the right hemisphere (medial view for side cross-section)", 0, 1)

BR = bpy.data.materials.new("MAT_Brain"); BR.use_nodes = True
nt = BR.node_tree; L = nt.links
bsdf = nt.nodes["Principled BSDF"]; bsdf.location = (700, 0)
bsdf.inputs["Base Color"].default_value = (0.82, 0.55, 0.6, 1); bsdf.inputs["Roughness"].default_value = 0.45
bsdf.inputs["Emission Strength"].default_value = 1.0
tc = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-900, 200)
warp = nt.nodes.new("ShaderNodeTexNoise"); warp.location = (-1100, -500); warp.inputs["Scale"].default_value = 30.0
L.new(tc.outputs["Object"], warp.inputs["Vector"])
wmix = nt.nodes.new("ShaderNodeVectorMath"); wmix.operation = "MULTIPLY_ADD"; wmix.location = (-900, -500)
wmix.inputs[1].default_value = (0.006, 0.006, 0.006)
L.new(warp.outputs["Color"], wmix.inputs[0]); L.new(tc.outputs["Object"], wmix.inputs[2])
vor = nt.nodes.new("ShaderNodeTexNoise"); vor.location = (-700, -500)   # contour lines of fBm noise = meandering sulci
vor.inputs["Scale"].default_value = 40.0; vor.inputs["Detail"].default_value = 2.0; vor.inputs["Roughness"].default_value = 0.5
L.new(wmix.outputs[0], vor.inputs["Vector"])
def mth(op, loc, b=None, clamp=False):
    x = nt.nodes.new("ShaderNodeMath"); x.operation = op; x.location = loc; x.use_clamp = clamp
    if b is not None:
        x.inputs[1].default_value = b
    return x
k1 = mth("MULTIPLY", (-600, -650), 7.0); L.new(vor.outputs["Fac"], k1.inputs[0])
k2 = mth("FRACT", (-500, -650)); L.new(k1.outputs[0], k2.inputs[0])
k3 = mth("SUBTRACT", (-400, -650), 0.5); L.new(k2.outputs[0], k3.inputs[0])
k4 = mth("ABSOLUTE", (-300, -650)); L.new(k3.outputs[0], k4.inputs[0])
inv = mth("DIVIDE", (-200, -650), 0.22, clamp=True); L.new(k4.outputs[0], inv.inputs[0])   # 0 in the sulcus, 1 on the gyrus
sul = C.ramp(nt, [(0.0, (0.32, 0.1, 0.15)), (0.25, (0.76, 0.42, 0.48)), (1.0, (0.9, 0.6, 0.63))], name="Sulci", loc=(-400, -450))
L.new(inv.outputs[0], sul.inputs["Fac"]); L.new(sul.outputs["Color"], bsdf.inputs["Base Color"])
bump = nt.nodes.new("ShaderNodeBump"); bump.location = (-200, -600); bump.inputs["Strength"].default_value = 0.9
bump.inputs["Distance"].default_value = 0.004
L.new(inv.outputs[0], bump.inputs["Height"]); L.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
nz = nt.nodes.new("ShaderNodeTexNoise"); nz.noise_dimensions = "4D"; nz.location = (-700, 200)
nz.inputs["Scale"].default_value = 22.0; nz.inputs["Detail"].default_value = 2.0
L.new(tc.outputs["Object"], nz.inputs["Vector"])
C.drive(nz.inputs["W"], "default_value", None, broot, "dream_glow", "frame/30*0.35")
band = C.ramp(nt, [(0.5, (0, 0, 0)), (0.55, (0.45, 0.4, 1.0)), (0.6, (0, 0, 0))], name="DreamBands", loc=(-450, 200))
L.new(nz.outputs["Fac"], band.inputs["Fac"])
dv = val_node(nt, "DreamGlow", (-450, -50)); C.drive(dv.outputs[0], "default_value", None, broot, "dream_glow", "var*1.6")
av = val_node(nt, "AwakeGlow", (-450, -200)); C.drive(av.outputs[0], "default_value", None, broot, "awake_glow", "var*0.6")
m1 = nt.nodes.new("ShaderNodeVectorMath"); m1.operation = "SCALE"; m1.location = (-200, 150)
L.new(band.outputs["Color"], m1.inputs[0]); L.new(dv.outputs[0], m1.inputs["Scale"])
m2 = nt.nodes.new("ShaderNodeVectorMath"); m2.operation = "SCALE"; m2.location = (-200, -150)
m2.inputs[0].default_value = (1.0, 0.72, 0.45); L.new(av.outputs[0], m2.inputs["Scale"])
add = nt.nodes.new("ShaderNodeVectorMath"); add.operation = "ADD"; add.location = (100, 0)
L.new(m1.outputs[0], add.inputs[0]); L.new(m2.outputs[0], add.inputs[1]); L.new(add.outputs[0], bsdf.inputs["Emission Color"])
BR.diffuse_color = (0.82, 0.55, 0.6, 1)

BS = emissive("MAT_Brainstem", (0.85, 0.62, 0.6), 0.0)
bsn = BS.node_tree.nodes["Principled BSDF"]
bsn.inputs["Emission Color"].default_value = (0.2, 0.85, 1.0, 1)
C.drive(bsn.inputs["Emission Strength"], "default_value", None, broot, "hold_signal", "var*3")

tex = bpy.data.textures.new("TEX_Gyri", "CLOUDS")   # gentle lumps only; sulci come from the shader
tex.noise_scale = 0.025; tex.noise_depth = 1
BC = Vector((0, 0.0, 0.02))   # cerebrum centre relative to head centre
for s, side in (("L", 1), ("R", -1)):
    h = C.prim("sphere", f"BRAIN_Hemisphere.{s}", bcol, segments=96, ring_count=48, radius=1.0, location=BC)
    h.scale = (0.083, 0.1, 0.068); C.apply_scale(h)
    for v in h.data.vertices:   # flat medial face + slight temporal bulge
        x = v.co.x * side
        if x < 0.004:
            v.co.x = 0.004 * side
        if v.co.z < -0.01 and -0.06 < v.co.y < 0.03:
            v.co.x *= 1.06
    C.subsurf(h, 2)
    d = h.modifiers.new("Gyri", "DISPLACE"); d.texture = tex; d.strength = 0.004; d.texture_coords = "LOCAL"; d.mid_level = 0.5
    C.assign(h, BR); C.keep_parent(h, broot)
    if s == "R":
        C.drive(h, "hide_render", None, broot, "cutaway"); C.drive(h, "hide_viewport", None, broot, "cutaway")
tex2 = bpy.data.textures.new("TEX_Folia", "WOOD"); tex2.wood_type = "BANDS"; tex2.noise_basis_2 = "SIN"; tex2.noise_scale = 0.008
cb = C.prim("sphere", "BRAIN_Cerebellum", bcol, segments=64, ring_count=32, radius=1.0, location=(0, 0.058, -0.04))
cb.scale = (0.062, 0.034, 0.026); C.apply_scale(cb)
d = cb.modifiers.new("Folia", "DISPLACE"); d.texture = tex2; d.strength = 0.004; d.texture_coords = "LOCAL"
C.assign(cb, BR); C.keep_parent(cb, broot)
stem = C.ellipsoid_between("BRAIN_Brainstem", bcol, (0, 0.022, -0.02), (0, 0.04, -0.125), 0.015, BS)
C.keep_parent(stem, broot)
pons = C.prim("sphere", "BRAIN_Pons", bcol, segments=32, ring_count=16, radius=1.0, location=(0, 0.014, -0.048))
pons.scale = (0.021, 0.018, 0.019); C.assign(pons, BS); C.keep_parent(pons, broot)
make_gate("BRAIN", bcol, broot, (0.03, 0.045, -0.13), 0.016, broot, rot=(0, 0, deg(90)))   # cervical motor-neuron gate, faces +X
for n, loc in {"ANCHOR_BrainTop": (0, 0, 0.09), "ANCHOR_BrainFront": (0, -0.1, 0.02), "ANCHOR_BrainstemHold": (0, 0.02, -0.06),
               "ANCHOR_SpinalTop": (0, 0.04, -0.125), "ANCHOR_CervicalGate": (0.03, 0.045, -0.13), "ANCHOR_BrainSide": (0.09, 0, 0)}.items():
    C.empty(n, bcol, loc=loc, size=0.01).parent = broot

# ============================ NEURO_path (kid rest space) ============================
pcol = C.collection("NEURO_path")
proot = C.empty("NPATH_Root", pcol, kind="CUBE", size=0.05)
C.prop(proot, "signal_pos", 0.0, "Position of the cyan 'hold' pulse along brainstem->lumbar motor neuron (0..1)", 0.0, 1.0)
C.prop(proot, "signal_on", 1.0, "Pulse visibility/brightness", 0.0, 1.0)
C.prop(proot, "motor_activity", 0.0, "Warm glow on the motor nerve to the thigh (1 = would move the leg)", 0.0, 1.0)
C.prop(proot, "gate_closed", 1.0, "Gate on the lumbar motor neuron 0=open 1=closed", 0.0, 1.0)
CORD = emissive("MAT_SpinalCord", (0.92, 0.85, 0.75), 0.0)
CORD.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (0.2, 0.8, 1.0, 1)
C.drive(CORD.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], "default_value", None, proot, "signal_on", "0.15*var")
MN = emissive("MAT_MotorNerve", (0.95, 0.8, 0.55), 0.0)
MN.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1.0, 0.6, 0.25, 1)
C.drive(MN.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], "default_value", None, proot, "motor_activity", "3*var")


def tube(name, pts, radius, mat, coll, parent, radii=None):
    cd = bpy.data.curves.new(name, "CURVE"); cd.dimensions = "3D"; cd.bevel_depth = radius; cd.bevel_resolution = 4
    cd.use_fill_caps = True
    sp = cd.splines.new("BEZIER"); sp.bezier_points.add(len(pts) - 1)
    for i, (bp, p) in enumerate(zip(sp.bezier_points, pts)):
        bp.co = p; bp.handle_left_type = bp.handle_right_type = "AUTO"
        if radii:
            bp.radius = radii[i]
    o = bpy.data.objects.new(name, cd); coll.objects.link(o); o.parent = parent
    cd.materials.append(mat)
    return o


HEAD = Vector((0, 0, 1.01))
cord = tube("NPATH_SpinalCord", [HEAD + Vector((0, 0.04, -0.125)), (0, 0.045, 0.83), (0, 0.06, 0.72), (0, 0.055, 0.62)],
            0.009, CORD, pcol, proot)
LUMBAR = Vector((0, 0.055, 0.62))
nerve = tube("NPATH_MotorNerve.L", [LUMBAR, (0.035, 0.03, 0.57), (0.065, -0.02, 0.5), (0.075, -0.035, 0.42)], 0.005, MN, pcol, proot)
# target muscle patch on the front of the left thigh (illustrative)
mus = C.prim("sphere", "NPATH_ThighMuscle.L", pcol, segments=32, ring_count=16, radius=1.0, location=(0.075, -0.03, 0.42))
mus.scale = (0.035, 0.025, 0.09); C.assign(mus, emissive("MAT_ThighMuscle", (0.75, 0.25, 0.25), 0.0)); C.keep_parent(mus, proot)
C.drive(mus.active_material.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], "default_value", None, proot, "motor_activity", "1.5*var")
mn_body = C.prim("ico", "NPATH_MotorNeuron.L", pcol, subdivisions=2, radius=0.012, location=LUMBAR + Vector((0.012, -0.004, 0)))
C.assign(mn_body, MN); C.keep_parent(mn_body, proot)
make_gate("NPATH", pcol, proot, LUMBAR + Vector((0.026, -0.008, -0.006)), 0.01, proot, rot=(0, deg(35), deg(90)))
# pulse that follows the cord
PULSE = emissive("MAT_HoldPulse", (0.25, 0.9, 1.0), 6.0)
pulse = C.prim("sphere", "NPATH_HoldPulse", pcol, segments=24, ring_count=12, radius=0.018, location=(0, 0, 0))
C.assign(pulse, PULSE); pulse.parent = proot; pulse.visible_shadow = False
cord.data.use_path = True; cord.data.path_duration = 100
fp = pulse.constraints.new("FOLLOW_PATH"); fp.target = cord; fp.use_fixed_location = True
C.drive(fp, "offset_factor", None, proot, "signal_pos")
C.drive(pulse, "hide_render", None, proot, "signal_on", "var<0.01")
C.drive(PULSE.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], "default_value", None, proot, "signal_on", "6*var")
for n, loc in {"ANCHOR_PathTop": HEAD + Vector((0, 0.04, -0.125)), "ANCHOR_Lumbar": LUMBAR, "ANCHOR_ThighMuscle": (0.075, -0.03, 0.42)}.items():
    C.empty(n, pcol, loc=loc, size=0.02).parent = proot

# ============================ NEURO_synapse (macro, illustrative scale) ============================
scol = C.collection("NEURO_synapse")
sroot = C.empty("SYN_Root", scol, kind="CUBE", size=0.3)
C.prop(sroot, "hold_release", 0.0, "Cyan 'hold' messages travel from the inhibitory terminal onto the motor neuron (0..1)", 0.0, 1.0)
C.prop(sroot, "gate_closed", 0.0, "Gate at the start of the motor axon 0=open 1=closed", 0.0, 1.0)
C.prop(sroot, "motor_pulse", 0.0, "Position of an activity pulse along the motor axon (0..1); keep 0 when the gate is closed", 0.0, 1.0)
C.prop(sroot, "motor_pulse_on", 0.0, "Activity pulse visibility", 0.0, 1.0)
C.prop(sroot, "muscle_relax", 1.0, "1 = relaxed fibres (long/thin), 0 = contracted (short/thick)", 0.0, 1.0)
NEUR = M.skin("MAT_SynNeuron", (0.93, 0.74, 0.52), sss=0.3)
INH = emissive("MAT_SynInhibitory", (0.35, 0.75, 0.95), 0.4)
MSC = bpy.data.materials.new("MAT_SynMuscle"); MSC.use_nodes = True
nt = MSC.node_tree; L = nt.links; mb = nt.nodes["Principled BSDF"]
mb.inputs["Roughness"].default_value = 0.55
tc = nt.nodes.new("ShaderNodeTexCoord"); wv = nt.nodes.new("ShaderNodeTexWave"); wv.bands_direction = "X"
wv.inputs["Scale"].default_value = 3.0; wv.inputs["Distortion"].default_value = 0.5
L.new(tc.outputs["Object"], wv.inputs["Vector"])
rr = C.ramp(nt, [(0.0, (0.45, 0.08, 0.1)), (0.6, (0.8, 0.25, 0.25)), (1.0, (0.9, 0.4, 0.38))], name="Striations", loc=(-200, 0))
L.new(wv.outputs["Fac"], rr.inputs["Fac"]); L.new(rr.outputs["Color"], mb.inputs["Base Color"])
MSC.diffuse_color = (0.75, 0.2, 0.2, 1)

SOMA = Vector((0, 0, 1.6))
soma = C.prim("ico", "SYN_MotorSoma", scol, subdivisions=3, radius=0.38, location=SOMA)
for v in soma.data.vertices:
    v.co *= 1.0 + 0.08 * math.sin(v.co.x * 9) * math.cos(v.co.y * 7)
C.subsurf(soma, 1); C.assign(soma, NEUR); C.keep_parent(soma, sroot)
nuc = C.prim("sphere", "SYN_Nucleus", scol, radius=0.14, location=SOMA + Vector((0.05, -0.2, 0.05)))
C.assign(nuc, C.principled("MAT_SynNucleus", (0.6, 0.4, 0.55), rough=0.4)); C.keep_parent(nuc, sroot)
for i, (dx, dz) in enumerate([(-0.9, 0.7), (-0.4, 1.1), (0.6, 1.0), (1.0, 0.4), (-1.1, -0.1)]):   # dendrites
    tube(f"SYN_Dendrite{i}", [SOMA, SOMA + Vector((dx * 0.5, 0.05, dz * 0.5)), SOMA + Vector((dx, 0.1 * i, dz))], 0.07, NEUR, scol, sroot,
         radii=[1.4, 0.8, 0.25])
MYE = bpy.data.materials.new("MAT_SynMyelin"); MYE.use_nodes = True
_nt = MYE.node_tree; _b = _nt.nodes["Principled BSDF"]; _b.inputs["Roughness"].default_value = 0.35
_tc = _nt.nodes.new("ShaderNodeTexCoord"); _wv = _nt.nodes.new("ShaderNodeTexWave"); _wv.wave_profile = "SAW"
_wv.bands_direction = "Z"; _wv.inputs["Scale"].default_value = 7.0
_nt.links.new(_tc.outputs["Generated"], _wv.inputs["Vector"])
_mr = C.ramp(_nt, [(0.0, (0.55, 0.42, 0.3)), (0.08, (0.95, 0.93, 0.88)), (0.92, (0.95, 0.93, 0.88)), (1.0, (0.55, 0.42, 0.3))], name="MyelinBands")
_nt.links.new(_wv.outputs["Fac"], _mr.inputs["Fac"]); _nt.links.new(_mr.outputs["Color"], _b.inputs["Base Color"])
MYE.diffuse_color = (0.95, 0.93, 0.88, 1)
axon = tube("SYN_MotorAxon", [SOMA + Vector((0.1, 0, -0.3)), (0.2, 0, 0.7), (0.0, 0, 0.1), (-0.1, 0, -0.35)], 0.08, MYE, scol, sroot)
make_gate("SYN", scol, sroot, SOMA + Vector((0.12, -0.05, -0.47)), 0.24, sroot, rot=(0, deg(10), 0))
# inhibitory terminal coming from upper right, bouton touching the soma
tube("SYN_InhibitoryAxon", [(1.8, 0.2, 2.9), (1.2, 0.1, 2.4), SOMA + Vector((0.55, 0.0, 0.42))], 0.05, INH, scol, sroot)
bout = C.prim("sphere", "SYN_InhibitoryBouton", scol, radius=0.15, location=SOMA + Vector((0.4, 0, 0.3)))
C.assign(bout, INH); C.keep_parent(bout, sroot)
MSG = emissive("MAT_HoldMessage", (0.3, 0.95, 1.0), 5.0)
for i in range(14):   # 'hold' messages: drift from bouton into the soma as hold_release goes 0->1
    a = i * 2.39996
    start = SOMA + Vector((0.4, 0, 0.3)) + Vector((0.06 * math.cos(a), 0.06 * math.sin(a), 0.03 * math.sin(2 * a)))
    end = SOMA + Vector((0.22, 0, 0.16)) + Vector((0.12 * math.cos(a), 0.12 * math.sin(a), 0.05 * math.cos(a)))
    d = C.prim("sphere", f"SYN_HoldMsg{i:02d}", scol, segments=12, ring_count=6, radius=0.045, location=start)
    C.assign(d, MSG); d.parent = sroot; d.visible_shadow = False
    lag = (i % 5) * 0.08
    for ax in range(3):
        C.drive(d, "location", ax, sroot, "hold_release",
                f"{start[ax]:.4f}+({end[ax] - start[ax]:.4f})*min(1,max(0,(var-{lag:.2f})/0.6))")
    C.drive(d, "hide_render", None, sroot, "hold_release", "var<0.01")
# muscle fibres (along X) below; motor end plates on top fibres
FIB = []
for i in range(9):
    y = (i % 3 - 1) * 0.26; z = -0.6 - (i // 3) * 0.26
    f = C.prim("cyl", f"SYN_Fiber{i}", scol, vertices=24, radius=0.12, depth=3.6, location=(0, y, z), rotation=(0, deg(90), 0))
    C.assign(f, MSC); C.keep_parent(f, sroot); FIB.append(f)
    C.drive(f, "scale", 0, sroot, "muscle_relax", "1.45-0.45*var")   # thicker when contracted (local X/Y = radius)
    C.drive(f, "scale", 1, sroot, "muscle_relax", "1.45-0.45*var")
    C.drive(f, "scale", 2, sroot, "muscle_relax", "0.8+0.2*var")   # longer when relaxed
plate = C.prim("cyl", "SYN_EndPlate", scol, vertices=32, radius=0.16, depth=0.04, location=(-0.1, 0, -0.45))
C.assign(plate, NEUR); C.keep_parent(plate, sroot)
mp = emissive("MAT_MotorPulse", (1.0, 0.65, 0.25), 6.0)
mpo = C.prim("sphere", "SYN_MotorPulse", scol, radius=0.15); C.assign(mpo, mp); mpo.parent = sroot; mpo.visible_shadow = False
axon.data.use_path = True
fp = mpo.constraints.new("FOLLOW_PATH"); fp.target = axon; fp.use_fixed_location = True
C.drive(fp, "offset_factor", None, sroot, "motor_pulse")
C.drive(mpo, "hide_render", None, sroot, "motor_pulse_on", "var<0.01")
for n, loc in {"ANCHOR_Soma": SOMA, "ANCHOR_Bouton": SOMA + Vector((0.4, 0, 0.3)), "ANCHOR_Gate": SOMA + Vector((0.12, 0, -0.45)),
               "ANCHOR_EndPlate": (-0.1, 0, -0.45), "ANCHOR_Fibers": (0, 0, -0.86)}.items():
    C.empty(n, scol, loc=loc, size=0.1).parent = sroot
# keep the macro set away from the origin-based sets so the three never overlap if appended together
sroot.location = (10, 0, 0)

sc.render.engine = "BLENDER_EEVEE"
for c in (bcol, pcol, scol):
    C.stats(c)
C.save(C.ASSETS / "ASSET_neuro.blend")
