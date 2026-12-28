"""Reopen-check one asset .blend; append a JSON record to OUT.

blender -b assets/X.blend --python scripts/validate_assets.py -- OUT.json
Checks: Eevee engine, no TEXT/FONT objects, image files exist, zero-area faces, required anchors/controls/actions,
frame-independent driver evaluation (scrub 1 -> 120 -> 1 gives the same transforms).
"""
import json, sys
from pathlib import Path
import bpy

out = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
name = Path(bpy.data.filepath).stem.removesuffix("_v2")
REQ = {
    "env_mountain": {"objects": ["ENV_Root", "ANCHOR_HikerSpot", "ANCHOR_Boulder", "SKY_SatellitePoint", "ENV_Terrain"], "controls": {"ENV_Root": ["dusk", "sat_glow"]}},
    "char_hiker": {"objects": ["HIKER_Rig", "ANCHOR_PhoneGrip", "ANCHOR_Eyes"], "actions": ["POSE_Stand", "POSE_HoldPhone", "POSE_Sit", "ANIM_LookAround"]},
    "char_operator": {"objects": ["OPERATOR_Rig", "ANCHOR_Eyes"], "actions": ["POSE_SitDesk"]},
    "space_set": {"objects": ["SPACE_Root", "EARTH_Root", "SAT_Root", "SAT_Orbit", "ANCHOR_Indonesia", "ANCHOR_HikerLocation"],
                  "controls": {"SPACE_Root": ["earth_spin", "orbit_deg", "panel_deploy", "cloud_amount"]}},
    "fx_concepts": {"objects": ["FXB_Root", "PIPE_Root", "MSG_Root", "ANCHOR_SatDirection", "ANCHOR_MsgCenter"],
                    "controls": {"FXB_Root": ["ray_open", "ray_tree", "ray_hill", "ray_building"], "MSG_Root": ["compress", "icon_pin", "icon_altitude", "icon_battery"]}},
    "relay_room": {"objects": ["RELAY_Root", "OPERATOR_Rig", "ANCHOR_MainMonitor"], "controls": {"RELAY_Root": ["msg_on_screen", "screen_glow"]}},
    "phone_ui_sos": {"objects": ["PHONEUI_SOS_Root"], "controls": {"PHONEUI_SOS_Root": ["nosignal_visible", "pointing_visible", "questions_visible", "sent_visible", "connected", "progress"]}},
}.get(name, {})
errors, warnings = [], []
sc = bpy.context.scene
if "EEVEE" not in sc.render.engine:
    errors.append(f"render engine {sc.render.engine}")
fonts = [o.name for o in bpy.data.objects if o.type == "FONT"]
if fonts:
    errors.append(f"text objects present: {fonts}")
for img in bpy.data.images:
    if img.source == "FILE" and img.filepath and not Path(bpy.path.abspath(img.filepath)).exists():
        errors.append(f"missing image {img.filepath}")
for n in REQ.get("objects", []):
    if n not in bpy.data.objects:
        errors.append(f"missing object {n}")
for ob, props in REQ.get("controls", {}).items():
    o = bpy.data.objects.get(ob)
    for p in props:
        if not o or p not in o.keys():
            errors.append(f"missing control {ob}.{p}")
for a in REQ.get("actions", []):
    if a not in bpy.data.actions:
        errors.append(f"missing action {a}")
degenerate, meshes, tris = 0, 0, 0
for me in bpy.data.meshes:
    if not me.users:
        continue
    meshes += 1
    for p in me.polygons:
        tris += len(p.vertices) - 2
        if p.area < 1e-12:
            degenerate += 1
if degenerate:
    warnings.append(f"{degenerate} zero-area faces")
def snap():
    bpy.context.view_layer.update()
    return {o.name: [round(x, 5) for x in o.matrix_world.translation] for o in bpy.data.objects if o.type in ("MESH", "EMPTY")}
sc.frame_set(1); a = snap(); sc.frame_set(120); sc.frame_set(1); b = snap()
if a != b:
    errors.append("transforms differ after scrubbing 1->120->1")
rec = {"file": bpy.data.filepath, "blender": bpy.app.version_string, "engine": sc.render.engine, "objects": len(bpy.data.objects),
       "meshes": meshes, "triangles": tris, "collections": [c.name for c in bpy.data.collections], "actions": [x.name for x in bpy.data.actions],
       "errors": errors, "warnings": warnings, "status": "PASS" if not errors else "FAIL"}
data = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
data[name] = rec
out.write_text(json.dumps(data, indent=1), encoding="utf-8")
print("VALIDATE", name, rec["status"], errors, warnings)
