"""blender -b --python integrate_hand.py -- <project> [probe]
Integration scene for SHOT_01 / SHOT_20: the user's rigged hand (Assets/02_human_hand.blend, APPENDED into a new scene; the file is
never modified) holds iPhone Duo v2. Output: scenes/duo_hand_integration.blend + previews/integration/*.png (blocking stills).
Hand units are arbitrary (hand ~4.4 long); it is scaled so the palm is about 85 mm wide. Poses are FK rotations of named phalanges."""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Euler, Matrix, Vector

sys.path.insert(0, str(Path(__file__).parent))
from polish_common import eevee, make_cam, setp  # noqa: E402
from polish_render import apply_rig  # noqa: E402

P = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
HAND = P.parent / "Assets" / "02_human_hand.blend"
OUT = P / "previews" / "integration"
(P / "scenes").mkdir(exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)
SCALE = 0.0425  # 2.0 hand units of palm width -> 85 mm

bpy.ops.wm.open_mainfile(filepath=str(P / "assets" / "duo_exterior_v2.blend"))
scene = bpy.context.scene
duo_root = bpy.data.objects["DUO_Root"]
with bpy.data.libraries.load(str(HAND), link=False) as (src, dst):
    dst.collections = ["HAND_Asset"]
    dst.objects = [n for n in src.objects if n in ("HAND_Rig", "HAND_Skin") or n.startswith("NAIL_")]
hand_coll = dst.collections[0]
scene.collection.children.link(hand_coll)
rig = bpy.data.objects["HAND_Rig"]
for o in dst.objects:  # objects not already inside the appended collection
    if o.name not in hand_coll.objects and o.name not in scene.collection.objects:
        scene.collection.objects.link(o)
mount = bpy.data.objects.new("HAND_Mount", None)
scene.collection.objects.link(mount)
rig.parent = mount
mount.scale = (SCALE,) * 3
# palm up: rotate 180 degrees about the fingers' axis (+Y); fingers still point +Y
mount.rotation_euler = (0, math.radians(180), 0)

CURL = {"INDEX": 1.0, "MIDDLE": 1.1, "RING": 1.2, "LITTLE": 1.3}  # fingers lie flat under the phone, only their tips bend up past its far edge
SEG = {"Base": 4, "Middle": 30, "Tip": 28}
THUMB = (-18, -12, -6)


def pose(curl_scale=1.0, sign=-1.0):
    for f, a in CURL.items():
        for part, deg in SEG.items():
            pb = rig.pose.bones[f"{f}_{part}"]
            pb.rotation_mode = "XYZ"
            pb.rotation_euler = (math.radians(sign * a * deg * curl_scale), 0, 0)
    for part, a in zip(("Base", "Middle", "Tip"), THUMB):
        pb = rig.pose.bones[f"THUMB_{part}"]
        pb.rotation_mode = "XYZ"
        pb.rotation_euler = (math.radians(sign * a * curl_scale), 0, 0)


pose(float(sys.argv[-1]) if sys.argv[-1].replace(".", "").replace("-", "").isdigit() else 1.0)
bpy.context.view_layer.update()
print("RIG", [round(x, 3) for x in rig.matrix_world.translation])
skin = bpy.data.objects["HAND_Skin"]
dg = bpy.context.evaluated_depsgraph_get()
pts = [skin.evaluated_get(dg).matrix_world @ v.co for v in skin.evaluated_get(dg).to_mesh().vertices]
print("SKIN_BBOX", [round(min(p[i] for p in pts), 4) for i in range(3)], [round(max(p[i] for p in pts), 4) for i in range(3)])
# palm centre: cast down from above onto the skin
palm_xy = Vector(((min(p.x for p in pts) + max(p.x for p in pts)) / 2, min(p.y for p in pts) + 0.075, 0))
ok, loc, nrm, idx, ob, mat = scene.ray_cast(dg, Vector((palm_xy.x, palm_xy.y, 1.0)), Vector((0, 0, -1)))
print("PALM_HIT", ok, [round(x, 4) for x in loc], ob.name if ob else None)
PALM_Z = loc.z if ok else max(p.z for p in pts)

# phone: folded (fold=1), lying on the palm, long axis along the fingers
setp(duo_root, fold=1.0)
duo_root.rotation_euler = (0, math.radians(90), 0)  # folded phone lies on its back: halves stacked, hinge edge along the fingers axis
duo_root.location = (palm_xy.x - 0.039, palm_xy.y - 0.040, PALM_Z + 0.0063 + 0.0005)  # 78 mm wide, 12.6 mm thick, centred on the palm
bpy.context.view_layer.update()

eevee(scene, samples=24)
scene.view_settings.view_transform = "Standard"
apply_rig(scene, P, 0.22)
cam = make_cam(scene)
VIEWS = {"hand_top": ((palm_xy.x, palm_xy.y - 0.10, PALM_Z + 0.40), (palm_xy.x, palm_xy.y, PALM_Z), 45),
         "hand_front": ((palm_xy.x + 0.05, palm_xy.y - 0.40, PALM_Z + 0.12), (palm_xy.x, palm_xy.y, PALM_Z + 0.02), 50),
         "hand_side": ((palm_xy.x + 0.40, palm_xy.y, PALM_Z + 0.08), (palm_xy.x, palm_xy.y, PALM_Z + 0.02), 50)}
for name, (pos, tgt, lens) in VIEWS.items():
    cam.location, cam.data.lens = pos, lens
    cam.data.clip_start = 0.005
    cam.rotation_euler = (Vector(tgt) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = str(OUT / f"{name}.png")
    bpy.ops.render.render(write_still=True)
if "probe" not in sys.argv:
    bpy.ops.wm.save_as_mainfile(filepath=str(P / "scenes" / "duo_hand_integration.blend"), check_existing=False)
print("INTEGRATED")
