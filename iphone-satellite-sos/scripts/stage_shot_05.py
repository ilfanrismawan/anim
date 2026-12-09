"""Stage SHOT_05 — "Satelit itu sangat jauh di atas Bumi."
Multiscale pullback in the space set: starts just above the land where the hiker is, marked by a
small warm beacon, then pulls back and up until the Earth's curve sits at the bottom of the frame and the satellite
hangs in the top third, directly above that beacon. The orbit position and Earth spin are solved so the satellite is
over the hiker's spot and on the day side. Frames 1-180 (3.0 s @ 60 fps, PROVISIONAL until VO). Eevee, no overlays.
Claim: sos-03 (satellites are far from Earth). Distances/sizes NOT to scale (Earth radius 10 units, satellite enlarged).

blender -b --python scripts/stage_shot_05.py -> scenes/shot_05.blend
"""
import math, sys
from pathlib import Path
import bpy
from mathutils import Vector, Matrix
sys.path.insert(0, str(Path(__file__).resolve().parent))
import shot_common as S

F1 = 180
RE = 10.0
sc = S.new_scene("SHOT_05", F1)
sc.render.fps = 60
d = S.append("space_set_v2.blend", ["SPACE_Earth", "SPACE_Satellite", "SPACE_Light"], ["SPACE_World"])
sc.world = d.worlds[0]
sc.view_settings.view_transform = "AgX"
root = bpy.data.objects["SPACE_Root"]
anchor = bpy.data.objects["ANCHOR_HikerLocation"]
sat = bpy.data.objects["SAT_Orbit"]
sun_dir = (bpy.data.objects["SPACE_Sun"].matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()


def latlon(v):
    v = v.normalized()
    return math.degrees(math.asin(v.z)), math.degrees(math.atan2(v.y, v.x))


bpy.data.objects["SAT_OrbitPivot"].rotation_mode = "ZXY"

hlat, hlon0 = 38.0, -105.0
best = None
for k in range(0, 720):
    root["orbit_deg"] = k / 2.0
    root.update_tag(); bpy.context.view_layer.update()
    p = sat.matrix_world.translation
    la, lo = latlon(p)
    score = abs(la - hlat) * 10 - p.normalized().dot(sun_dir) * 5
    if best is None or score < best[0]:
        best = (score, k / 2.0, lo)
root["orbit_deg"] = best[1]
root["earth_spin"] = best[2] - hlon0
root["cloud_amount"] = 0.45
root.update_tag(); bpy.context.view_layer.update()
P = anchor.matrix_world.translation.copy()
n = P.normalized()
sat_pos = sat.matrix_world.translation.copy()

sr = bpy.data.objects["SAT_Root"]

# Beacon
bm = bpy.data.materials.new("SHOT05_Beacon"); bm.use_nodes = True
b = bm.node_tree.nodes["Principled BSDF"]
b.inputs["Base Color"].default_value = (1, 0.6, 0.2, 1)
b.inputs["Emission Color"].default_value = (1.0, 0.55, 0.15, 1)
b.inputs["Emission Strength"].default_value = 8.0
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.025, location=P + n * 0.06, segments=16, ring_count=8)
beacon = bpy.context.active_object; beacon.name = "SHOT05_Beacon"; beacon.data.materials.append(bm)
beacon.visible_shadow = False
for f, s in ((1, 1.0), (40, 1.4), (80, 1.0), (120, 1.4), (F1, 1.2)):
    beacon.scale = (s, s, s)
    beacon.keyframe_insert("scale", frame=f)

# Camera
t = n.cross(Vector((0, 0, 1))).normalized()
if t.length < 0.1:
    t = n.cross(Vector((1, 0, 0))).normalized()
cam = S.camera("CAM_SHOT_05", 24.0, clip_start=0.005, clip_end=1000)
cam.rotation_mode = "QUATERNION"


def look(pos, target, up):
    zc = (pos - target).normalized(); xc = up.cross(zc).normalized(); yc = zc.cross(xc)
    return Matrix((xc, yc, zc)).transposed().to_quaternion()


start_pos = P + n * 0.9
start_q = look(start_pos, P, t)
LENS = 24.0
vt = math.tan(math.atan(18.0 / LENS))
ht = vt * 1080 / 1920
R_ATM = RE * 1.035


def project(pos, q, p):
    v = q.to_matrix().transposed() @ (p - pos)
    if v.z >= 0:
        return None
    return (v.x / -v.z) / ht, (v.y / -v.z) / vt


def earth_bottom_fraction(pos, q):
    rot = q.to_matrix(); hits = 0
    for i in range(41):
        y = -1 + 2 * i / 40
        d = (rot @ Vector((0, y * vt, -1))).normalized()
        b_ = pos.dot(d); c = pos.length_squared - R_ATM ** 2
        hits += (b_ * b_ - c > 0 and -b_ > 0)
    return hits / 41


best = None
for h in (11.5, 12.0, 12.5, 13.0, 13.5):
    for back in (4.0, 5.0, 6.0, 7.0, 8.0):
        pos = n * h - t * back
        up = pos.normalized()
        aim0 = (sat_pos - pos); aim0 = (aim0 - aim0.dot(up) * up).normalized()
        for pd in range(-45, 31):
            pitch = math.radians(pd)
            fwd = (aim0 * math.cos(pitch) + up * math.sin(pitch)).normalized()
            q = look(pos, pos + fwd, up)
            sp = project(pos, q, sat_pos)
            if sp is None or abs(sp[0]) > 0.35:
                continue
            ef = earth_bottom_fraction(pos, q)
            score = abs(ef - 0.27) * 4 + abs(sp[1] - 0.45) + abs(sp[0]) + 0.02 * back
            if best is None or score < best[0]:
                best = (score, pos.copy(), q.copy(), h, back, pd, ef, sp)
_, end_pos, end_q, h, back, pd, ef, sp = best
if start_q.dot(end_q) < 0:
    end_q.negate()
for f, pos, q in ((1, start_pos, start_q), (F1, end_pos, end_q)):
    cam.location = pos; cam.rotation_quaternion = q
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_quaternion", frame=f)
S.ease_all(cam)
S.ease_all(beacon)

for o in bpy.data.objects:
    if o.type == "LIGHT":
        o.data.shadow_maximum_resolution = 0.02
sc.eevee.shadow_pool_size = "256"
for n_ in ("EARTH_Clouds", "EARTH_Atmosphere"):
    bpy.data.objects[n_].visible_shadow = False

sc["shot_id"] = "SHOT_05"
sc["fps"] = 60
sc["claims"] = "sos-03"
sc["scale_note"] = "Earth radius 10 units; orbit radius 14.5; satellite enlarged. Not to scale."
S.save("shot_05")
