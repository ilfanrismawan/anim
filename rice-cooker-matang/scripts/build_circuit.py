"""Phase 5: schematic current tracer -> assets/circuit_tracer.blend (cooker space).
A glowing dashed sleeve that runs over the wires, across the bridge contact and around the heating element.
It is an explanatory overlay (schematic), NOT visible electrons; it stops everywhere the moment the bridge opens.
Controls on TRACE_Root: flow (0..1 brightness/visibility), speed (dash travel multiplier), cutaway (element part only).
Run: blender -b --python build_circuit.py"""
import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy, bmesh
from mathutils import Vector
import rc_common as C
import rc_layout as L

STEP, DASH = 0.0015, 0.012
RADIUS = {"wire": 0.0017, "contact": 0.0020, "terminal": 0.0045, "element": 0.0066}

C.reset()
col = C.collection("ASSET_CircuitTracer")
root = C.empty("TRACE_Root", col, size=0.05)
C.prop(root, "flow", 1.0, "Current shown 0..1 (driven by SENS attached: bridge closed = 1)", 0.0, 1.0)
C.prop(root, "speed", 1.0, "Dash travel speed multiplier (schematic)", 0.0, 4.0)
C.prop(root, "cutaway", 0, "1 = cut the element part at x<0 (matches heater cutaway)", 0, 1)

path, length = L.full_path(STEP)
n_dash = max(1, round(length / DASH))

# ---- material: travelling dashes + faint core, alpha-blended (no overlay compositing; it is in-scene geometry)
m = bpy.data.materials.new("MAT_TRACE_Current"); m.use_nodes = True
m.surface_render_method = "BLENDED"
nt = m.node_tree
for n in list(nt.nodes):
    nt.nodes.remove(n)
out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (900, 0)
uv = nt.nodes.new("ShaderNodeUVMap"); uv.location = (-1200, 0)
sep = nt.nodes.new("ShaderNodeSeparateXYZ"); sep.location = (-1000, 0); nt.links.new(uv.outputs["UV"], sep.inputs["Vector"])
tval = nt.nodes.new("ShaderNodeValue"); tval.name = tval.label = "TraceTime"; tval.location = (-1000, -250)
fc = tval.outputs[0].driver_add("default_value"); d = fc.driver; d.type = "SCRIPTED"
v = d.variables.new(); v.name = "sp"; v.targets[0].id = root; v.targets[0].data_path = '["speed"]'
d.expression = "frame*0.06*sp"
fval = nt.nodes.new("ShaderNodeValue"); fval.name = fval.label = "TraceFlow"; fval.location = (-200, -350)
C.drive_socket(fval.outputs[0], root, "flow")
mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = n_dash; mul.location = (-800, 0)
nt.links.new(sep.outputs["X"], mul.inputs[0])
sub = nt.nodes.new("ShaderNodeMath"); sub.operation = "SUBTRACT"; sub.location = (-650, 0)
nt.links.new(mul.outputs[0], sub.inputs[0]); nt.links.new(tval.outputs[0], sub.inputs[1])
fr = nt.nodes.new("ShaderNodeMath"); fr.operation = "FRACT"; fr.location = (-500, 0); nt.links.new(sub.outputs[0], fr.inputs[0])
# soft-edged dash: rises over 0.15, full till 0.45, falls by 0.6 (a comet with a short tail)
ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.location = (-350, 0)
cr = ramp.color_ramp
cr.elements[0].position = 0.0; cr.elements[0].color = (0, 0, 0, 1)
cr.elements[1].position = 0.15; cr.elements[1].color = (1, 1, 1, 1)
e = cr.elements.new(0.45); e.color = (1, 1, 1, 1)
e = cr.elements.new(0.62); e.color = (0, 0, 0, 1)
nt.links.new(fr.outputs[0], ramp.inputs["Fac"])
core = nt.nodes.new("ShaderNodeMath"); core.operation = "MAXIMUM"; core.inputs[1].default_value = 0.10; core.location = (-100, 0)
nt.links.new(ramp.outputs["Color"], core.inputs[0])
amul = nt.nodes.new("ShaderNodeMath"); amul.operation = "MULTIPLY"; amul.location = (100, -100)
nt.links.new(core.outputs[0], amul.inputs[0]); nt.links.new(fval.outputs[0], amul.inputs[1])
em = nt.nodes.new("ShaderNodeEmission"); em.location = (100, 150)
em.inputs["Color"].default_value = (1.0, 0.82, 0.18, 1)
emul = nt.nodes.new("ShaderNodeMath"); emul.operation = "MULTIPLY"; emul.inputs[1].default_value = 7.0; emul.location = (-50, 250)
nt.links.new(amul.outputs[0], emul.inputs[0]); nt.links.new(emul.outputs[0], em.inputs["Strength"])
tr = nt.nodes.new("ShaderNodeBsdfTransparent"); tr.location = (100, 300)
mix = nt.nodes.new("ShaderNodeMixShader"); mix.location = (500, 0)
nt.links.new(amul.outputs[0], mix.inputs["Fac"]); nt.links.new(tr.outputs["BSDF"], mix.inputs[1]); nt.links.new(em.outputs["Emission"], mix.inputs[2])
nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
m.diffuse_color = (1.0, 0.82, 0.18, 1)


def tube(name, samples, u0, ring=10):
    """Sweep a circle along samples [(pos, kind)], UV.x = global arc-length fraction (continuous across parts)."""
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    rings, us = [], []
    for i, (p, kind) in enumerate(samples):
        a = samples[max(0, i - 1)][0]; b = samples[min(len(samples) - 1, i + 1)][0]
        t = (b - a).normalized() if (b - a).length > 1e-9 else Vector((1, 0, 0))
        n = t.orthogonal().normalized(); bn = t.cross(n)
        r = RADIUS[kind]
        rings.append([bm.verts.new(p + r * (math.cos(2 * math.pi * k / ring) * n + math.sin(2 * math.pi * k / ring) * bn))
                      for k in range(ring)])
        us.append(u0 + i * STEP / length)
    for i in range(len(rings) - 1):
        for k in range(ring):
            k2 = (k + 1) % ring
            f = bm.faces.new((rings[i][k], rings[i + 1][k], rings[i + 1][k2], rings[i][k2]))
            for loop, (uu, vv) in zip(f.loops, ((us[i], k / ring), (us[i + 1], k / ring), (us[i + 1], (k + 1) / ring), (us[i], (k + 1) / ring))):
                loop[uvl].uv = (uu, vv)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for poly in me.polygons:
        poly.use_smooth = True
    o = bpy.data.objects.new(name, me); col.objects.link(o); o.parent = root
    o.data.materials.append(m)
    o.visible_shadow = False
    return o

# split into contiguous parts: element (+terminals) gets the cutaway, wires/contact do not
parts, cur, cur_el, start = [], [], None, 0
for i, (p, k) in enumerate(path):
    el = k in ("element", "terminal")
    if cur and el != cur_el:
        parts.append((cur_el, start, cur + [(p, k)]))   # overlap one sample so the sleeve is continuous
        cur, start = [], i
    if not cur:
        start = i
    cur.append((p, k)); cur_el = el
parts.append((cur_el, start, cur))
cutter = C.make_cutter("CUT_TRACE", col, root)
cutter.data.materials[0] = m
for j, (el, s0, samples) in enumerate(parts):
    o = tube(f"TRACE_{'Element' if el else 'Wire'}_{j}", samples, s0 * STEP / length)
    if el:
        C.cutaway(o, cutter, root, solver="FLOAT")
        # cut faces must stay invisible: transfer the tracer's own (alpha) material
root["science_note"] = ("Schematic current path (yellow dashes) over wires, bridge contact and heating element. "
                        "Explanatory overlay inside the 3D scene, not visible electrons; stops when the bridge opens (claim C4).")
root["path_length_m"] = round(length, 4); root["dash_count"] = n_dash
C.anchor("ANCHOR_TraceContact", col, (0, L.CONTACT_Y, L.MOV_Z), root, 0.006)
C.anchor("ANCHOR_TraceElement", col, (0, -L.ELEMENT_R, L.ELEMENT_Z), root, 0.006)
C.stats(col)
C.save(C.ASSETS / "circuit_tracer.blend")
print("PHASE5_DONE", round(length, 3), "m", n_dash, "dashes", len(parts), "parts")
