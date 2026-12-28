"""Build ASSET_xray.blend - x-ray look for CHR_kid + illustrative breathing anatomy (S11, S13, S14, S15).
Everything is authored in CHR_kid REST space (XRAY_Root == KID_Root once attached by kt_xray.attach_xray_to_kid).
- MAT_KidXray   : cool fresnel 'glass' skin; per-object opacity via Attribute(OBJECT) 'fx_density'
- XRAY_Lung.L/R : soft translucent lungs that inflate with XRAY_Root.breath
- XRAY_Diaphragm: dome-shaped breathing muscle under the lungs; flattens/moves down when breathing in (claim c05)
- XRAY_Rib*, XRAY_Vert*: faint orientation hints (not an anatomical skeleton)
Illustrative, simplified anatomy - not to scale for medical use."""
import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bmesh
import bpy
from mathutils import Vector
import kt_common as C

deg = math.radians
C.reset()
col = C.collection("XRAY_body")
root = C.empty("XRAY_Root", col, kind="CUBE", size=0.05)
C.prop(root, "breath", 0.0, "0 = breathed out, 1 = breathed in (link to KID_Root.breath via kt_xray)", 0.0, 1.0)
C.prop(root, "diaphragm_glow", 0.6, "Warm glow on the diaphragm = 'still working' highlight", 0.0, 1.0)


def ghost_mat(name, edge, core, density_default_attr="fx_density", edge_strength=2.0, core_alpha=0.12):
    m = bpy.data.materials.new(name); m.use_nodes = True; m.use_fake_user = True
    m.surface_render_method = "BLENDED"; m.use_backface_culling = True
    nt = m.node_tree; L = nt.links; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (800, 0)
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35; lw.location = (-600, 0)
    col_r = C.ramp(nt, [(0.0, core), (1.0, edge)], name=f"{name}_Ramp", loc=(-300, 200))
    L.new(lw.outputs["Facing"], col_r.inputs["Fac"])
    em = nt.nodes.new("ShaderNodeEmission"); em.location = (100, 200); L.new(col_r.outputs["Color"], em.inputs["Color"])
    es = nt.nodes.new("ShaderNodeMath"); es.operation = "MULTIPLY_ADD"; es.location = (-100, 50)
    es.inputs[1].default_value = edge_strength; es.inputs[2].default_value = 0.15
    L.new(lw.outputs["Facing"], es.inputs[0]); L.new(es.outputs[0], em.inputs["Strength"])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); tr.location = (100, -50)
    a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_type = "OBJECT"; a.attribute_name = density_default_attr; a.location = (-600, -250)
    fac = nt.nodes.new("ShaderNodeMath"); fac.operation = "MULTIPLY_ADD"; fac.use_clamp = True; fac.location = (-300, -150)
    fac.inputs[1].default_value = 0.75; fac.inputs[2].default_value = core_alpha
    L.new(lw.outputs["Facing"], fac.inputs[0])
    fd = nt.nodes.new("ShaderNodeMath"); fd.operation = "MULTIPLY"; fd.use_clamp = True; fd.location = (-100, -200)
    L.new(fac.outputs[0], fd.inputs[0]); L.new(a.outputs["Fac"], fd.inputs[1])
    mix = nt.nodes.new("ShaderNodeMixShader"); mix.location = (500, 0)
    L.new(fd.outputs[0], mix.inputs[0]); L.new(tr.outputs[0], mix.inputs[1]); L.new(em.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], out.inputs["Surface"])
    m.diffuse_color = (*edge, 1)
    return m


SKIN_X = ghost_mat("MAT_KidXray", edge=(0.55, 0.8, 1.0), core=(0.08, 0.15, 0.3), edge_strength=1.6, core_alpha=0.05)
BONE_X = ghost_mat("MAT_XrayBone", edge=(0.92, 0.95, 1.0), core=(0.5, 0.6, 0.7), edge_strength=1.0, core_alpha=0.25)
LUNG = ghost_mat("MAT_XrayLung", edge=(1.0, 0.6, 0.65), core=(0.6, 0.2, 0.3), edge_strength=1.2, core_alpha=0.35)
DIA = C.principled("MAT_XrayDiaphragm", (0.75, 0.2, 0.2), rough=0.5, emit=(1.0, 0.45, 0.25), emit_strength=0.0)

# ---------------- lungs ----------------
for s, side in (("L", 1), ("R", -1)):
    lu = C.prim("sphere", f"XRAY_Lung.{s}", col, segments=40, ring_count=20, radius=1.0, location=(0.048 * side, 0.005, 0.765))
    lu.scale = (0.042, 0.048, 0.072)
    for v in lu.data.vertices:          # flatter medial side, narrower top
        if v.co.x * side < -0.3:
            v.co.x *= 0.6
        if v.co.z > 0.4:
            v.co.x *= 1 - 0.35 * (v.co.z - 0.4)
    C.assign(lu, LUNG); lu.parent = root; lu["fx_density"] = 0.85; lu.visible_shadow = False
    for ax, base in ((0, 0.042), (1, 0.048), (2, 0.072)):
        C.drive(lu, "scale", ax, root, "breath", f"{base}*(1+{0.16 if ax < 2 else 0.1}*var)")

# ---------------- diaphragm: dome shell under the lungs ----------------
dia = C.prim("sphere", "XRAY_Diaphragm", col, segments=48, ring_count=24, radius=1.0, location=(0, 0.005, 0.66))
bm = bmesh.new(); bm.from_mesh(dia.data)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.05], context="VERTS")
for v in bm.verts:                       # two gentle domes (left/right cupola) with a dip in the middle
    v.co.z *= 1 - 0.25 * math.exp(-(v.co.x / 0.25) ** 2)
bm.to_mesh(dia.data); bm.free()
dia.scale = (0.1, 0.075, 0.045)
sl = dia.modifiers.new("Solid", "SOLIDIFY"); sl.thickness = 0.06; sl.offset = -1
C.subsurf(dia, 1); C.assign(dia, DIA); dia.parent = root
C.drive(dia, "scale", 2, root, "breath", "0.045*(1-0.45*var)")          # breathing in: dome flattens
C.drive(dia, "location", 2, root, "breath", "0.66-0.012*var")          # ...and moves down
C.drive(DIA.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], "default_value", None, root, "diaphragm_glow", "0.8*var")

# ---------------- orientation hints: ribs + vertebrae ----------------
for i in range(6):
    z = 0.83 - i * 0.03
    r = C.prim("torus", f"XRAY_Rib{i}", col, major_radius=1.0, minor_radius=0.035, location=(0, 0.005, z),
               major_segments=48, minor_segments=6)
    r.scale = (0.11 - 0.004 * abs(i - 2), 0.085, 0.07); r.rotation_euler = (deg(-12), 0, 0)
    C.assign(r, BONE_X); r.parent = root; r["fx_density"] = 0.3; r.visible_shadow = False
for i in range(10):
    z = 0.6 + i * 0.03
    vt = C.prim("cyl", f"XRAY_Vert{i:02d}", col, vertices=16, radius=0.013, depth=0.022, location=(0, 0.075, z))
    C.assign(vt, BONE_X); vt.parent = root; vt["fx_density"] = 0.6; vt.visible_shadow = False

for n, loc in {"ANCHOR_LungL": (0.048, 0.005, 0.765), "ANCHOR_DiaphragmTop": (0, 0.005, 0.705),
               "ANCHOR_ChestSide": (0.14, 0.0, 0.72)}.items():
    C.empty(n, col, loc=loc, size=0.02).parent = root

C.stats(col)
C.save(C.ASSETS / "ASSET_xray.blend")
