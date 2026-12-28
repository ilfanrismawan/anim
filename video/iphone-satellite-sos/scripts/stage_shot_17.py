"""Stage SHOT_17 — "Sayangnya, fitur ini belum ada di Indonesia."
Orbital view of Earth centered on the Indonesian archipelago.
A generic LEO satellite glides overhead along its orbital path across the equatorial region,
with dormant/inactive communication indicators, visualising the regional service limitation:
  - Frames 1-60: Earth slowly rotates, bringing Indonesia (Sumatra, Java, Kalimantan, Sulawesi, Papua) into central view.
  - Frames 61-120: Satellite glides smoothly across the top of the orbit arc ("Sayangnya, fitur ini belum ada di Indonesia.").
  - Frames 121-180: Satellite continues orbital pass; Earth atmosphere glows gently.
Frames 1-180 (3.0 s @ 60 fps). Eevee, no overlays.
Claim: sos-12 (Emergency SOS via satellite is not yet available in Indonesia; regional coverage restrictions apply).

blender -b --python scripts/stage_shot_17.py -> scenes/shot_17.blend
"""
import math, sys
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parent))
import shot_common as S

F1 = 180
sc = S.new_scene("SHOT_17", F1)
sc.render.fps = 60

# 1. Append space set collections
S.append("space_set_v2.blend", ["SPACE_Earth", "SPACE_Light", "SPACE_Satellite"])

root = bpy.data.objects["SPACE_Root"]
# space_set_v2 orbit fix (see SHOT_05): XYZ euler applied tilt before the orbit angle -> orbit always equatorial
if "SAT_OrbitPivot" in bpy.data.objects:
    bpy.data.objects["SAT_OrbitPivot"].rotation_mode = "ZXY"
# earth_spin: 0 deg puts Indonesia facing sunlight
root["earth_spin"] = 0.0
root["orbit_deg"] = 15.0

# 2+3. Camera faces Indonesia (lit side), Indonesia in the lower half, space + satellite pass in the top third.
# (PREVIEW_CAM_Indonesia lives in PREVIEW_Space, which is not appended: the old fallback put the camera ~0.9 above the
#  surface and the shot showed only a limb close-up.)
from bpy_extras.object_utils import world_to_camera_view
root["earth_spin"] = 0.0
root.update_tag(); bpy.context.view_layer.update()  # appended objects: matrix_world is stale (0,0,0) until the depsgraph runs
indo = bpy.data.objects["ANCHOR_Indonesia"].matrix_world.translation.copy()
nI = indo.normalized()
up = (Vector((0, 0, 1)) - nI * nI.z).normalized()
side = nI.cross(up).normalized()
cam = S.camera("CAM_SHOT_17", 38.0, clip_start=0.5, clip_end=1000)
tgt = S.empty("CAM_SHOT_17_Target")
con = cam.constraints.new("TRACK_TO"); con.target = tgt
con.track_axis, con.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
# slow pan: camera slides sideways a little while the aim drifts across the archipelago
for f, k in ((1, -1.0), (F1, 1.0)):
    cam.location = nI * 25.0 + up * 1.5 + side * (0.9 * k)
    tgt.location = indo + up * 2.6 + side * (0.6 * k)
    cam.keyframe_insert("location", frame=f); tgt.keyframe_insert("location", frame=f)
S.ease_all(cam); S.ease_all(tgt)

# The asset orbit is inclined 52 deg with its node on +X: it never passes over Indonesia's lit face from this view.
# Re-seat the orbit pivot under a frame empty whose node line sits 90 deg west of Indonesia, so the satellite reaches
# its highest latitude just north of Indonesia and crosses the top third of the frame. Illustrative, not a real orbit.
sat = bpy.data.objects["SAT_Orbit"]
piv = bpy.data.objects["SAT_OrbitPivot"]
lon_indo = math.degrees(math.atan2(nI.y, nI.x))
frame_e = S.empty("SHOT17_OrbitFrame")
frame_e.rotation_euler = (0, 0, math.radians(lon_indo - 90.0))
frame_e.parent = piv.parent
piv.parent = frame_e
sc.frame_set(F1 // 2)
hits, incl = [], None
for i_deg in (12, 16, 20, 25, 30, 35):
    piv.rotation_euler[0] = math.radians(i_deg)
    hits = []
    for k in range(0, 1440):
        root["orbit_deg"] = k / 4.0
        root.update_tag(); bpy.context.view_layer.update()
        pw = sat.matrix_world.translation
        v = world_to_camera_view(sc, cam, pw)
        if pw.dot(nI) > 0 and 0.0 < v.x < 1.0 and 0.62 < v.y < 0.9 and v.z > 0:
            hits.append((k / 4.0, v.x, v.y))
    run = [h for h in hits if 0.15 <= h[1] <= 0.85]
    if len(run) > 4 and max(h[1] for h in run) - min(h[1] for h in run) > 0.5:
        incl = i_deg
        break
assert incl is not None, "no inclination puts the satellite pass in the top third"
run.sort(key=lambda h: h[1])
d0, d1 = run[0][0], run[-1][0]
print("SAT INCL", incl)
print("SAT ORBIT", d0, "->", d1, "x", round(run[0][1], 2), "->", round(run[-1][1], 2), "y", round(run[0][2], 2), round(run[-1][2], 2))
for f, deg in ((1, d0), (F1, d1)):
    root["orbit_deg"] = deg
    root.keyframe_insert(data_path='["orbit_deg"]', frame=f)
for fc in (root.animation_data.action.fcurves if hasattr(root.animation_data.action, "fcurves") else []):
    for kp in fc.keyframe_points:
        kp.interpolation = "LINEAR"
root.update_tag(); bpy.context.view_layer.update()

# 4. GPU Optimization (AMD Vega iGPU / 2 GB VRAM)
# Disable shadow casting on heavy volumetric atmosphere & cloud spheres to prevent black frames
for name in ("EARTH_Clouds", "EARTH_Atmosphere"):
    if name in bpy.data.objects:
        bpy.data.objects[name].visible_shadow = False
# satellite is enlarged for readability: its shadow on the ocean reads as a big black blot
for o in bpy.data.collections["SPACE_Satellite"].all_objects:
    o.visible_shadow = False

for o in bpy.data.objects:
    if o.type == "LIGHT":
        o.data.shadow_maximum_resolution = 0.02
        o.data.shadow_filter_radius = 2.0

sc.eevee.shadow_pool_size = "256"
sc.eevee.shadow_resolution_scale = 1.0

sc["shot_id"] = "SHOT_17"
sc["claims"] = "sos-12"
sc["fps"] = 60
S.save("shot_17")
