"""Render the in-story 'hoax video' still used as the phone video thumbnail -> assets/tex/hoax_thumb.png
(a re-made clay version, NOT the real viral video): night alley, pocong at house A's door, shot from across the alley
like a shaky phone video, warm porch bulb, slight grain via low samples + film noise in the compositor-free way
(we just keep samples low). 4:5 portrait, 720x900.
Usage: blender -b assets/SET_gang.blend --python scripts/render_thumb.py"""
import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
from mathutils import Vector
import pk_pose as P

deg = math.radians
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 720, 900, 100
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - High Contrast"; sc.view_settings.exposure = -0.4
sc.eevee.taa_render_samples = 4
sc.eevee.use_raytracing = True
P.append_collection("CHR_pocong.blend", "CHR_pocong")
r = bpy.data.objects["POC_Root"]; r.location = (0.98, -0.12, 0.12); r.rotation_euler = (0, 0, deg(115))
r["sway"] = 0.35
for n in bpy.data.objects:
    if n.name.startswith("LIGHT_Porch_") and n.name != "LIGHT_Porch_A":
        n.data.energy *= 0.5
cd = bpy.data.cameras.new("THUMB"); cam = bpy.data.objects.new("THUMB", cd); sc.collection.objects.link(cam)
cd.lens = 30; cam.location = (-0.85, -1.9, 1.35)
cam.rotation_euler = (Vector((1.2, 0.05, 1.05)) - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.rotation_euler.y += deg(4)                  # hand-held tilt
cd.dof.use_dof = True; cd.dof.focus_distance = 2.4; cd.dof.aperture_fstop = 2.2
sc.camera = cam
out = P.PROJECT / "assets" / "tex" / "hoax_thumb.png"
out.parent.mkdir(parents=True, exist_ok=True)
sc.render.filepath = str(out)
bpy.ops.render.render(write_still=True)
print("WROTE", out)
