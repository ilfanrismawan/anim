"""blender -b --python contact_sheet.py -- <project> : one BLOCKING still per shot (controls at the shot's midpoint) into
previews/contact_sheet/. Cameras here are rough blocking positions, not final cameras; nothing is saved to any .blend.
The user's hand model is not integrated yet: shots 01/20 stand the phone up via DUO_Root rotation as a stand-in."""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).parent))
from polish_common import ASSETS, eevee, make_cam, setp  # noqa: E402
from polish_render import RIG_SCALE, apply_rig  # noqa: E402

P = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
OUT = P / "previews" / "contact_sheet"
OUT.mkdir(parents=True, exist_ok=True)
plan = json.loads((P / "shot_plan.json").read_text(encoding="utf-8"))
STAND = (math.radians(70), 0, 0)
# shot: (camera position, target, lens mm or ("ortho", scale), root rotation or None)
CAM = {
    "SHOT_01": ((0.05, -0.30, -0.03), (0, 0, 0.0), 50, STAND),
    "SHOT_02": ((0.0, -0.03, 0.09), (0, 0.01, 0), 65, None),
    "SHOT_03": ((0.15, -0.20, 0.12), (0, 0, 0.03), 45, None),
    "SHOT_04": ((0.0, -0.35, 0.03), (0, 0, 0.03), 60, None),
    "SHOT_05": ((0.0, -0.01, 4.5), (0, 0, 0), 35, None),
    "SHOT_06": ((0.0, -6.0, 0.7), (0, 0, 0.0), ("ortho", 2.9), None),
    "SHOT_07": ((0.35, -2.4, 0.75), (0, -1.33, 0.05), 50, None),
    "SHOT_08": ((0.3, -3.4, 1.9), (0, -0.5, 1.0), 50, None),
    "SHOT_09": ((0.03, -0.06, -0.015), (0, -0.02, -0.002), 90, None),
    "SHOT_10": ((0.20, -0.02, 0.004), (0.16, 0, 0.0), 85, None),
    "SHOT_11": ((0.6, -2.2, 0.0), (0.6, 0, 0), 55, None),
    "SHOT_12": ((1.4, -1.8, 0.9), (0.6, 0, 0), 45, None),
    "SHOT_13": ((1.0, -5.0, 0.0), (1.0, 0, 0.0), ("ortho", 0.6), None),
    "SHOT_14": ((1.2, -1.3, 0.02), (1.2, 0, -0.03), 85, None),
    "SHOT_15": ((0.0, -6.0, 0.6), (0, 0, 0.6), ("ortho", 4.2), None),
    "SHOT_16": ((1.6, -2.0, 1.8), (0.45, 0, 1.3), 60, None),
    "SHOT_17": ((2.4, -2.0, 2.4), (0.9, 0, 0.4), 45, None),
    "SHOT_18": ((1.6, 2.6, 1.0), (0, 0, 0.5), 55, None),
    "SHOT_19": ((0.15, -0.22, 0.12), (0, 0, 0.03), 50, None),
    "SHOT_20": ((0.08, -0.45, 0.0), (0, 0, 0.0), 40, STAND),
}
HIDE = {"SHOT_06": ["HINGE_CoverCap_S", "HINGE_Gear_L1", "HINGE_Gear_L2", "HINGE_Gear_R1", "HINGE_Gear_R2", "HINGE_Tooth_L1_", "HINGE_Tooth_L2_", "HINGE_Tooth_R1_", "HINGE_Tooth_R2_", "HINGE_Gear_L3", "HINGE_Gear_R3", "HINGE_Tooth_L3_", "HINGE_Tooth_R3_", "HINGE_CoverCap_N"]}  # shot-scoped cutaway (prefixes allowed)
CLIP = {}
AID = {"duo_exterior_v2": "duo_exterior", "hinge_concept_v2": "hinge_concept", "fold_layers_concept_v2": "fold_layers_concept"}
log = {}
for s in plan["shots"]:
    aid = next(AID[a] for a in s["assets"] if a in AID)
    bpy.ops.wm.open_mainfile(filepath=str(P / "assets" / f"{aid}_v2.blend"))
    scene = bpy.context.scene
    eevee(scene, samples=16)
    scene.view_settings.view_transform = "Standard"
    apply_rig(scene, P, RIG_SCALE[aid])
    root = bpy.data.objects[ASSETS[aid]["root"]]
    pos, tgt, lens, rot = CAM[s["id"]]
    if rot:
        root.rotation_euler = rot
    for n in HIDE.get(s["id"], []):  # shot-scoped visibility; the asset file is never saved
        for o in bpy.data.objects:
            if o.name == n or (n.endswith("_") and o.name.startswith(n)):
                o.hide_render = True
    mid = {k: (v[0] + v[1]) / 2 for k, v in s["controls"].items()}
    setp(root, **mid)
    cam = make_cam(scene)
    cam.location = pos
    cam.data.clip_start, cam.data.clip_end = CLIP.get(s["id"], (0.001, 100))
    if isinstance(lens, tuple):
        cam.data.type, cam.data.ortho_scale = "ORTHO", lens[1]
    else:
        cam.data.lens = lens
    cam.rotation_euler = (Vector(tgt) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = str(OUT / f"{s['id']}.png")
    bpy.ops.render.render(write_still=True)
    log[s["id"]] = {"asset": aid, "camera": pos, "target": tgt, "lens": lens, "root_rotation_deg": [round(math.degrees(a)) for a in rot] if rot else None, "controls_midpoint": mid, "hidden_in_shot": HIDE.get(s["id"], [])}
(OUT / "blocking_cameras.json").write_text(json.dumps(log, indent=1))
print("CONTACT", len(log))
