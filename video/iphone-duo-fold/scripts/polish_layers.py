"""blender -b --python polish_layers.py -- <project> : assets/fold_layers_concept.blend -> assets/fold_layers_concept_v2.blend
Geometry, shape keys and drivers are untouched (they carry the validated bend). Polish = layered materials plus marker lines
that are glued to each layer, so the sliding of the layers against each other is visible. Conceptual illustration only."""
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).parent))
from polish_mats import N, emission_color, link, ramp, stripes, surface  # noqa: E402

P = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
bpy.ops.wm.open_mainfile(filepath=str(P / "assets" / "fold_layers_concept.blend"))
M = bpy.data.materials
MARK = dict(count=16, axis=0, width=0.06)

# brushed titanium plate: streaks along the length
surface(M["FOLD_Mat_TitaniumPlate"], color=(0.72, 0.68, 0.60), color_var=0.10, rough=0.45, rough_var=0.12, scale=30, aniso=(0.03, 1, 1), bump=0.5, bump_dist=0.01, metallic=0.8)
stripes(M["FOLD_Mat_TitaniumPlate"], dark=0.55, **MARK)
# adhesive: warm amber, clearly different from everything else; emission stays driven by adhesive_glow
for i in (1, 2, 3):
    m = M[f"FOLD_Mat_Adhesive_{i}"]
    surface(m, color=(0.95, 0.52, 0.06), rough=0.22, rough_var=0.08, scale=18, bump=0.15, bump_dist=0.004, metallic=0.0)
    stripes(m, dark=0.45, **MARK)
    stripes(m, dark=0.5, socket="Emission Color", **MARK)
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Emission Color"].default_value = (1.0, 0.45, 0.04, 1)
# glass: pale cyan, mirror-smooth with a coat so reflections read
for n in ("FOLD_Mat_GlassBottom", "FOLD_Mat_GlassTop"):
    m = M[n]
    surface(m, color=(0.40, 0.74, 0.90), rough=0.05, rough_var=0.02, scale=6, bump=0.04, bump_dist=0.002, metallic=0.0, coat=0.8, coat_rough=0.02)
    stripes(m, dark=0.6, **MARK)
# folding panel: dark glass with a blue gradient glow along its length (strength still driven by panel_glow)
m = M["FOLD_Mat_FoldingPanel"]
nt = m.node_tree
b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
tc = N(nt, "ShaderNodeTexCoord", -900, 300)
sp = N(nt, "ShaderNodeSeparateXYZ", -700, 300)
link(nt, tc.outputs["Generated"], sp.inputs["Vector"])
g = ramp(nt, sp.outputs["X"], (0.04, 0.25, 0.85), (0.02, 0.10, 0.45), -450, 300)
emission_color(m, g.outputs["Color"])
b.inputs["Base Color"].default_value = (0.01, 0.015, 0.04, 1)
b.inputs["Roughness"].default_value = 0.18
stripes(m, dark=0.15, socket="Emission Color", **MARK)
# polymer cover: frosted nano-texture, matt and visibly different from glass
surface(M["FOLD_Mat_PolymerCover"], color=(0.28, 0.30, 0.36), color_var=0.05, rough=0.72, rough_var=0.12, scale=140, bump=0.35, bump_dist=0.004, metallic=0.0)
stripes(M["FOLD_Mat_PolymerCover"], dark=0.6, **MARK)

bpy.ops.wm.save_as_mainfile(filepath=str(P / "assets" / "fold_layers_concept_v2.blend"), check_existing=False)
print("SAVED layers v2")
