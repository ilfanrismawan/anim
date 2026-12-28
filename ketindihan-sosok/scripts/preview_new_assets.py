"""QA stills for the 3 new ketindihan-sosok assets (Eevee, 540x960, preview samples, 60 fps scene).

Writes previews/assets/new_*.png, then build the sheet with ffmpeg (see bottom of file docstring in README/manifest).
Usage: blender -b --factory-startup --python scripts/preview_new_assets.py
"""
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
PROJECT = HERE.parent
sys.path.insert(0, str(PROJECT.parent / "ketindihan" / "scripts"))

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
import kt_pose as P  # noqa: E402
import kt_look  # noqa: E402
import kt_neuro as N  # noqa: E402
import kt_fx as F  # noqa: E402

OUT = PROJECT / "previews" / "assets"
OUT.mkdir(parents=True, exist_ok=True)
ASSETS = PROJECT / "assets"
FPS = 60


def append_local(blend, coll):
    with bpy.data.libraries.load(str(ASSETS / blend), link=False) as (src, dst):
        dst.collections = [coll]
    c = bpy.data.collections[coll]
    bpy.context.scene.collection.children.link(c)
    return c


def new_scene(mood):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = 540, 960
    kt_look.apply_look(sc, mood)
    sc.render.fps, sc.render.fps_base = FPS, 1.0
    cd = bpy.data.cameras.new("QA")
    cam = bpy.data.objects.new("QA", cd)
    sc.collection.objects.link(cam)
    sc.camera = cam
    return sc, cam


def studio_world(sc, color=(0.012, 0.014, 0.022)):
    w = bpy.data.worlds.new("W")
    sc.world = w
    if w.node_tree is None:
        w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (*color, 1)


def area(name, loc, target, energy, size=0.5, color=(1, 1, 1)):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy, ld.size, ld.color = energy, size, color
    o = bpy.data.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(o)
    o.location = Vector(loc)
    o.rotation_euler = (Vector(target) - o.location).to_track_quat("-Z", "Y").to_euler()
    return o


def shoot(sc, cam, name, loc, target, lens, frame=1):
    sc.frame_set(frame)
    cam.location = Vector(loc)
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    cam.data.clip_start = 0.005
    bpy.context.view_layer.update()
    sc.render.filepath = str(OUT / f"new_{name}.png")
    bpy.ops.render.render(write_still=True)
    print("WROTE", sc.render.filepath)


# ---------- 1. cat, studio 3/4 ----------
sc, cam = new_scene("studio")
studio_world(sc)
bpy.ops.mesh.primitive_plane_add(size=4)
fl = bpy.context.active_object
m = bpy.data.materials.new("Floor")
m.diffuse_color = (0.25, 0.22, 0.2, 1)
m.use_nodes = True
m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.25, 0.22, 0.2, 1)
fl.data.materials.append(m)
append_local("PROP_cat_clay.blend", "PROP_cat_clay")
area("Key", (-0.5, -0.6, 0.7), (0, 0, 0.05), 25, 0.4, (1.0, 0.92, 0.82))
area("Rim", (0.5, 0.6, 0.5), (0, 0, 0.06), 18, 0.3, (0.6, 0.7, 1.0))
shoot(sc, cam, "cat_studio", (-0.42, -0.55, 0.32), (0, -0.04, 0.06), 50)

# ---------- 2. cat (kitten scale 0.6) under the bed, S08 framing ----------
sc, cam = new_scene("night")
P.append_collection("SET_bedroom.blend", "SET_bedroom")
P.set_world_from("SET_bedroom.blend", "WORLD_Night")
append_local("PROP_cat_clay.blend", "PROP_cat_clay")
cat = bpy.data.objects["CAT_Root"]
cat.location = (0.32, 0.32, 0.0)
cat.rotation_euler = (0, 0, math.radians(-90))     # cat front (-Y) -> faces -X (camera side)
cat.scale = (0.6, 0.6, 0.6)                        # bed frame clearance is only 0.10 m
area("UnderBedFill", (-0.35, 0.05, 0.08), (0.3, 0.32, 0.04), 1.2, 0.25, (0.55, 0.65, 1.0))
shoot(sc, cam, "cat_underbed_S08", (-0.42, 0.26, 0.055), (0.3, 0.32, 0.045), 30)

# ---------- 3./4. alarm glow, brain medial view (2 pulse phases) ----------
sc, cam = new_scene("studio")
studio_world(sc)
N.append_brain()
br = bpy.data.objects["BRAIN_Root"]
br["cutaway"] = 1.0
# The 'cutaway' driver on hide_render is NOT honoured at render time and also overrides manual values.
# Shot-scoped fix on the appended copy (source asset untouched): drop the driver, then hide explicitly.
hr = bpy.data.objects["BRAIN_Hemisphere.R"]
for path in ("hide_render", "hide_viewport"):
    hr.driver_remove(path)
hr.hide_render = hr.hide_viewport = True
br["dream_glow"] = 0.3
br["awake_glow"] = 0.0
append_local("FX_alarm_glow.blend", "FX_alarm_glow")
al = bpy.data.objects["ALARM_Root"]
al.location = (-0.03, 0.0, 0.0)   # in front of the displaced medial face (right hemisphere hidden)
area("Key", (-0.35, -0.3, 0.25), (0, 0, 0), 2.5, 0.3, (0.75, 0.8, 1.0))   # dimmer, cool: S11 is a night/dream mood
area("Rim", (0.2, 0.35, 0.25), (0, 0, 0), 3, 0.3, (0.5, 0.6, 1.0))
shoot(sc, cam, "alarm_brain_phaseA", (-0.42, -0.02, 0.05), (-0.01, 0.0, 0.0), 50, frame=1)
shoot(sc, cam, "alarm_brain_phaseB", (-0.30, -0.05, 0.03), (-0.03, 0.0, 0.0), 60, frame=25)

# ---------- 5. silhouettes lineup vs FX_ShadowFigure (studio) ----------
sc, cam = new_scene("night")
studio_world(sc, (0.02, 0.025, 0.045))
bpy.ops.mesh.primitive_plane_add(size=8)
fl = bpy.context.active_object
fm = bpy.data.materials.new("Floor2")
fm.use_nodes = True
fm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.18, 0.2, 0.26, 1)
fl.data.materials.append(fm)
append_local("FX_culture_silhouettes.blend", "FX_culture_silhouettes")
F.append_fx()
fig = bpy.data.objects["FX_ShadowFigure"]
fig.location = (0, 0.3, 0)
bpy.data.objects["FX_ChestWeight"].hide_render = True
bpy.data.objects["FX_DreamStream"].hide_render = True
area("Moon", (2.5, -2.0, 3.0), (0, 0, 1), 220, 1.5, (0.55, 0.65, 1.0))
area("Back", (0, 3.0, 2.5), (0, 0, 1), 260, 2.5, (0.7, 0.8, 1.0))
shoot(sc, cam, "silhouettes_lineup", (0, -4.6, 1.15), (0, 0, 0.95), 30)

# ---------- 6. Karabasan in the bedroom dark corner (S07A-style) ----------
sc, cam = new_scene("night")
P.append_collection("SET_bedroom.blend", "SET_bedroom")
P.set_world_from("SET_bedroom.blend", "WORLD_Night")
P.append_collection("CHR_kid.blend", "CHR_kid")
P.place_kid_lying()
append_local("FX_culture_silhouettes.blend", "FX_culture_silhouettes")
corner = bpy.data.objects["ANCHOR_DarkCorner"].matrix_world.translation.copy()
k = bpy.data.objects["SIL_Karabasan"]
k.parent = None
k.location = (corner.x + 0.15, corner.y + 0.25, 0)
d = bpy.data.objects["ANCHOR_SleepHead"].matrix_world.translation - k.location
k.rotation_euler = (math.radians(-14), 0, math.atan2(d.x, -d.y))
bpy.data.objects["SIL_Pandafeche"].hide_render = True
shoot(sc, cam, "karabasan_bedroom", (1.55, 1.45, 2.45), (-0.3, -0.6, 0.8), 16)
