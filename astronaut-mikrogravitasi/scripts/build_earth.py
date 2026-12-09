"""Build earth_stylized.blend. Scale: 1 BU = 1000 km (schematic orbital set).
Stylized procedural continents: NOT an accurate map of Earth."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
import am_common as C

R_EARTH = 6.371          # 6371 km
R_LEO = 6.371 + 0.42     # ~420 km altitude (NASA: ISS orbits ~400 km up)

C.reset()
col = C.collection("EARTH_stylized")
root = C.empty("EARTH_Root", col, kind="SPHERE", size=7)
C.prop(root, "spin_deg", 0.0, "Earth spin about its axis (degrees, keyframe per shot)")
C.prop(root, "atmo_strength", 1.0, "Atmosphere rim glow multiplier", 0.0, 5.0)
C.prop(root, "cloud_opacity", 1.0, "Cloud layer opacity", 0.0, 1.0)
C.prop(root, "show_orbit_guide", 0, "1 = render the faint 3D orbit ring", 0, 1)
root["scale_note"] = "1 BU = 1000 km; LEO altitude ~420 km shown to scale vs radius"
spin = C.empty("EARTH_Spin", col, parent=root, size=6.6)
C.drive(spin, "rotation_euler", 2, root, "spin_deg", "var*0.0174533")

# ---- surface ---------------------------------------------------------------
surf = C.prim("sphere", "EARTH_Surface", col, segments=160, ring_count=80, radius=R_EARTH)
C.keep_parent(surf, spin)
m = bpy.data.materials.new("MAT_Earth_Surface"); m.use_nodes = True
nt = m.node_tree; bsdf = nt.nodes["Principled BSDF"]
tc = C.node(nt, "ShaderNodeTexCoord", loc=(-1400, 0))
n1 = C.node(nt, "ShaderNodeTexNoise", "LandNoise", (-1150, 200), Scale=0.17, Detail=11.0, Roughness=0.6)
n1.noise_dimensions = "3D"
nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
land = C.ramp(nt, [(0.535, (0, 0, 0)), (0.545, (1, 1, 1))], "LandMask", (-900, 250))
nt.links.new(n1.outputs["Fac"], land.inputs["Fac"])
shelf = C.ramp(nt, [(0.47, (0.008, 0.035, 0.11)), (0.535, (0.02, 0.16, 0.30))], "OceanDepth", (-900, 0))
nt.links.new(n1.outputs["Fac"], shelf.inputs["Fac"])
n2 = C.node(nt, "ShaderNodeTexNoise", "BiomeNoise", (-1150, -250), Scale=0.9, Detail=6.0)
nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])
biome = C.ramp(nt, [(0.38, (0.05, 0.16, 0.04)), (0.52, (0.16, 0.24, 0.07)), (0.62, (0.48, 0.38, 0.20))], "Biome", (-900, -250))
nt.links.new(n2.outputs["Fac"], biome.inputs["Fac"])
mix_lo = C.node(nt, "ShaderNodeMix", "LandOcean", (-600, 100)); mix_lo.data_type = "RGBA"
nt.links.new(land.outputs["Color"], mix_lo.inputs[0])
nt.links.new(shelf.outputs["Color"], mix_lo.inputs[6]); nt.links.new(biome.outputs["Color"], mix_lo.inputs[7])
# polar ice from |z| of normalized object coords
sep = C.node(nt, "ShaderNodeSeparateXYZ", loc=(-1150, -550))
norm = C.node(nt, "ShaderNodeVectorMath", loc=(-1300, -550)); norm.operation = "NORMALIZE"
nt.links.new(tc.outputs["Object"], norm.inputs[0]); nt.links.new(norm.outputs[0], sep.inputs[0])
absz = C.node(nt, "ShaderNodeMath", loc=(-950, -550)); absz.operation = "ABSOLUTE"
nt.links.new(sep.outputs["Z"], absz.inputs[0])
icen = C.node(nt, "ShaderNodeMath", loc=(-800, -650)); icen.operation = "MULTIPLY_ADD"
nt.links.new(n2.outputs["Fac"], icen.inputs[0]); icen.inputs[1].default_value = 0.12; icen.inputs[2].default_value = 0.0
addz = C.node(nt, "ShaderNodeMath", loc=(-700, -550)); addz.operation = "ADD"
nt.links.new(absz.outputs[0], addz.inputs[0]); nt.links.new(icen.outputs[0], addz.inputs[1])
ice = C.ramp(nt, [(0.90, (0, 0, 0)), (0.93, (1, 1, 1))], "IceMask", (-550, -550))
nt.links.new(addz.outputs[0], ice.inputs["Fac"])
mix_ice = C.node(nt, "ShaderNodeMix", "Ice", (-300, 0)); mix_ice.data_type = "RGBA"
nt.links.new(ice.outputs["Color"], mix_ice.inputs[0]); nt.links.new(mix_lo.outputs[2], mix_ice.inputs[6])
mix_ice.inputs[7].default_value = (0.85, 0.9, 0.95, 1)
nt.links.new(mix_ice.outputs[2], bsdf.inputs["Base Color"])
rough = C.node(nt, "ShaderNodeMix", "Rough", (-300, -250)); rough.data_type = "FLOAT"
nt.links.new(land.outputs["Color"], rough.inputs[0]); rough.inputs[2].default_value = 0.22; rough.inputs[3].default_value = 0.85
nt.links.new(rough.outputs[0], bsdf.inputs["Roughness"])
bump = C.node(nt, "ShaderNodeBump", loc=(-300, -450), Strength=0.15)
nt.links.new(n2.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs[0], bsdf.inputs["Normal"])
C.assign(surf, m)

# ---- clouds ----------------------------------------------------------------
cl = C.prim("sphere", "EARTH_Clouds", col, segments=160, ring_count=80, radius=R_EARTH * 1.008)
C.keep_parent(cl, spin)
mc = bpy.data.materials.new("MAT_Earth_Clouds"); mc.use_nodes = True
mc.surface_render_method = "DITHERED"
nt = mc.node_tree; b = nt.nodes["Principled BSDF"]
b.inputs["Base Color"].default_value = (0.95, 0.96, 1.0, 1); b.inputs["Roughness"].default_value = 0.9
tc = C.node(nt, "ShaderNodeTexCoord", loc=(-1000, 0))
mp = C.node(nt, "ShaderNodeMapping", loc=(-850, 0)); mp.inputs["Scale"].default_value = (1, 1, 2.2)
nt.links.new(tc.outputs["Object"], mp.inputs[0])
cn = C.node(nt, "ShaderNodeTexNoise", "CloudNoise", (-650, 0), Scale=0.75, Detail=12.0, Roughness=0.62, Distortion=0.6)
nt.links.new(mp.outputs[0], cn.inputs["Vector"])
cr = C.ramp(nt, [(0.56, (0, 0, 0)), (0.72, (1, 1, 1))], "CloudCover", (-450, 0))
nt.links.new(cn.outputs["Fac"], cr.inputs["Fac"])
op = C.node(nt, "ShaderNodeMath", "CloudOpacity", (-200, 0)); op.operation = "MULTIPLY"
nt.links.new(cr.outputs["Color"], op.inputs[0])
nt.links.new(op.outputs[0], b.inputs["Alpha"])
C.assign(cl, mc)
# driver: root.cloud_opacity -> node input
C.drive(op.inputs[1], "default_value", None, root, "cloud_opacity")

# ---- atmosphere (lit rim, faces sun direction control) -----------------------
at = C.prim("sphere", "EARTH_Atmosphere", col, segments=128, ring_count=64, radius=R_EARTH * 1.03)
C.keep_parent(at, root)
ma = bpy.data.materials.new("MAT_Earth_Atmosphere"); ma.use_nodes = True
ma.surface_render_method = "BLENDED"; ma.use_backface_culling = True
nt = ma.node_tree; nt.nodes.clear()
out = C.node(nt, "ShaderNodeOutputMaterial", loc=(600, 0))
lw = C.node(nt, "ShaderNodeLayerWeight", loc=(-800, 200), Blend=0.5)
rim = C.ramp(nt, [(0.0, (0, 0, 0)), (0.82, (0.02, 0.02, 0.02)), (0.95, (0.35, 0.35, 0.35)), (1.0, (1, 1, 1))], "RimProfile", (-600, 200))
nt.links.new(lw.outputs["Facing"], rim.inputs["Fac"])
geo = C.node(nt, "ShaderNodeNewGeometry", loc=(-800, -150))
sun = C.node(nt, "ShaderNodeCombineXYZ", "SunDir", (-800, -350), X=1.0, Y=-0.4, Z=0.3)
dot = C.node(nt, "ShaderNodeVectorMath", loc=(-600, -200)); dot.operation = "DOT_PRODUCT"
nsun = C.node(nt, "ShaderNodeVectorMath", loc=(-650, -350)); nsun.operation = "NORMALIZE"
nt.links.new(sun.outputs[0], nsun.inputs[0])
nt.links.new(geo.outputs["Normal"], dot.inputs[0]); nt.links.new(nsun.outputs[0], dot.inputs[1])
lit = C.node(nt, "ShaderNodeMapRange", loc=(-400, -200))
lit.inputs["From Min"].default_value = -0.35; lit.inputs["From Max"].default_value = 0.6
lit.inputs["To Min"].default_value = 0.0
nt.links.new(dot.outputs["Value"], lit.inputs["Value"])
mul = C.node(nt, "ShaderNodeMath", loc=(-200, 0)); mul.operation = "MULTIPLY"
nt.links.new(rim.outputs["Color"], mul.inputs[0]); nt.links.new(lit.outputs["Result"], mul.inputs[1])
st = C.node(nt, "ShaderNodeMath", "AtmoStrength", (-50, -150)); st.operation = "MULTIPLY"
nt.links.new(mul.outputs[0], st.inputs[0]); st.inputs[1].default_value = 1.0
C.drive(st.inputs[1], "default_value", None, root, "atmo_strength", "var*4.0")
em = C.node(nt, "ShaderNodeEmission", loc=(150, 100))
em.inputs["Color"].default_value = (0.22, 0.5, 1.0, 1)
nt.links.new(st.outputs[0], em.inputs["Strength"])
tr = C.node(nt, "ShaderNodeBsdfTransparent", loc=(150, -100))
add = C.node(nt, "ShaderNodeAddShader", loc=(400, 0))
nt.links.new(em.outputs[0], add.inputs[0]); nt.links.new(tr.outputs[0], add.inputs[1])
nt.links.new(add.outputs[0], out.inputs["Surface"])
C.assign(at, ma)
at.visible_shadow = False

# ---- orbit guide + anchors ---------------------------------------------------
bpy.ops.curve.primitive_bezier_circle_add(radius=R_LEO)
og = bpy.context.active_object; og.name = "EARTH_OrbitGuide"; C._link(og, col)
og.data.bevel_depth = 0.008; og.data.resolution_u = 64
C.assign(og, C.principled("MAT_OrbitGuide", (1, 1, 1), emit=(0.7, 0.85, 1.0), emit_strength=3.0))
C.keep_parent(og, root)
C.drive(og, "hide_render", None, root, "show_orbit_guide", "1-var")
C.drive(og, "hide_viewport", None, root, "show_orbit_guide", "1-var")
C.empty("ANCHOR_Center", col, parent=root, size=0.5)
C.empty("ANCHOR_LEO_Orbit", col, loc=(R_LEO, 0, 0), parent=root, kind="ARROWS", size=0.2)
C.empty("ANCHOR_NorthPole", col, loc=(0, 0, R_EARTH), parent=root, size=0.2)

C.stats(col)
C.save(C.ASSETS / "earth_stylized.blend")
