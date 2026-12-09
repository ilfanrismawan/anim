"""Build floating_objects.blend (pen, notebook, water blob) and ball.blend (meters).
Each prop has its own *_Root empty at its center of mass so shots can drift/spin it deterministically."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
import am_common as C
from am_common import deg

# ================= floating objects =================
C.reset()
col = C.collection("PROPS_floating")
M_PEN = C.principled("MAT_Prop_PenBody", (0.85, 0.12, 0.08), rough=0.35, coat=0.6)
M_PENCAP = C.principled("MAT_Prop_PenCap", (0.06, 0.06, 0.07), rough=0.3)
M_TIP = C.principled("MAT_Prop_PenTip", (0.7, 0.7, 0.72), rough=0.25, metal=1.0)
M_COVER = C.principled("MAT_Prop_NotebookCover", (0.08, 0.45, 0.5), rough=0.6)
M_PAGES = C.principled("MAT_Prop_NotebookPages", (0.92, 0.91, 0.86), rough=0.85)
M_WATER = C.principled("MAT_Prop_Water", (0.7, 0.86, 1.0), rough=0.03, transmission=0.85, ior=1.33, coat=1.0)
M_WATER.surface_render_method = "DITHERED"
try:
    M_WATER.use_raytrace_refraction = True
except AttributeError:
    pass

pen_root = C.empty("PROP_Pen_Root", col, loc=(-0.25, 0, 0), size=0.05)
body = C.prim("cyl", "PROP_Pen_Body", col, vertices=24, radius=0.0055, depth=0.12, location=(-0.25, 0, 0),
              rotation=(0, deg(90), 0))
C.assign(body, M_PEN); C.keep_parent(body, pen_root)
cap = C.prim("cyl", "PROP_Pen_Cap", col, vertices=24, radius=0.0062, depth=0.04, location=(-0.25 + 0.055, 0, 0),
             rotation=(0, deg(90), 0))
C.assign(cap, M_PENCAP); C.keep_parent(cap, pen_root)
clip = C.prim("cube", "PROP_Pen_Clip", col, size=1.0, location=(-0.25 + 0.05, 0, 0.0075))
clip.scale = (0.03, 0.002, 0.0015); C.apply_scale(clip); C.assign(clip, M_TIP); C.keep_parent(clip, pen_root)
tip = C.prim("cone", "PROP_Pen_Tip", col, vertices=24, radius1=0.0055, radius2=0.001, depth=0.014,
             location=(-0.25 - 0.067, 0, 0), rotation=(0, deg(-90), 0))
C.assign(tip, M_TIP); C.keep_parent(tip, pen_root)

nb_root = C.empty("PROP_Notebook_Root", col, loc=(0, 0, 0), size=0.08)
cov = C.prim("cube", "PROP_Notebook_Cover", col, size=1.0, location=(0, 0, 0))
cov.scale = (0.152, 0.212, 0.014); C.apply_scale(cov); C.bevel(cov, 0.002, 2); C.assign(cov, M_COVER)
C.keep_parent(cov, nb_root)
pg = C.prim("cube", "PROP_Notebook_Pages", col, size=1.0, location=(0.003, 0, 0))
pg.scale = (0.15, 0.205, 0.0105); C.apply_scale(pg); C.assign(pg, M_PAGES); C.keep_parent(pg, nb_root)
band = C.prim("cube", "PROP_Notebook_Band", col, size=1.0, location=(0.05, 0, 0))
band.scale = (0.006, 0.214, 0.0155); C.apply_scale(band); C.assign(band, M_PENCAP); C.keep_parent(band, nb_root)

w_root = C.empty("PROP_WaterBlob_Root", col, loc=(0.25, 0, 0), size=0.05)
C.prop(w_root, "wobble", 0.0, "Surface wobble amount (0-1), keyframe per shot", 0.0, 1.0)
blob = C.prim("sphere", "PROP_WaterBlob", col, segments=48, ring_count=24, radius=0.035, location=(0.25, 0, 0))
C.assign(blob, M_WATER)
disp_tex = bpy.data.textures.new("TEX_WaterWobble", "CLOUDS"); disp_tex.noise_scale = 0.03
dm = blob.modifiers.new("Wobble", "DISPLACE"); dm.texture = disp_tex; dm.texture_coords = "OBJECT"; dm.strength = 0.0
C.drive(dm, "strength", None, w_root, "wobble", "var*0.012")
C.keep_parent(blob, w_root)
blob["science_note"] = "Water in microgravity pulls into a rounded blob by surface tension (stylized)"

C.stats(col)
C.save(C.ASSETS / "floating_objects.blend")

# ================= ball =================
C.reset()
col = C.collection("BALL")
root = C.empty("BALL_Root", col, kind="SPHERE", size=0.12)
ball = C.prim("sphere", "BALL_Mesh", col, segments=48, ring_count=24, radius=0.11)
m = C.principled("MAT_Ball", (0.9, 0.12, 0.08), rough=0.4, coat=0.3)
nt = m.node_tree; b = nt.nodes["Principled BSDF"]
tc = C.node(nt, "ShaderNodeTexCoord", loc=(-800, 200))
sep = C.node(nt, "ShaderNodeSeparateXYZ", loc=(-600, 200)); nt.links.new(tc.outputs["Object"], sep.inputs[0])
ab = C.node(nt, "ShaderNodeMath", loc=(-450, 200)); ab.operation = "ABSOLUTE"; nt.links.new(sep.outputs["Z"], ab.inputs[0])
r = C.ramp(nt, [(0.0, (0.95, 0.95, 0.92)), (0.028, (0.95, 0.95, 0.92)), (0.032, (0.9, 0.12, 0.08)),
                (0.075, (0.9, 0.12, 0.08)), (0.079, (0.1, 0.25, 0.75))], "BallBands", (-300, 200), interp="CONSTANT")
nt.links.new(ab.outputs[0], r.inputs["Fac"]); nt.links.new(r.outputs["Color"], b.inputs["Base Color"])
C.assign(ball, m); C.keep_parent(ball, root)
ball.rotation_euler = (deg(25), deg(10), 0)    # tilt bands so spin reads on camera
C.stats(col)
C.save(C.ASSETS / "ball.blend")
