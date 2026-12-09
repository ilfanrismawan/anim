"""Check the 60 fps time remap on a shot: camera AND frame-driven effects (bubbles/steam/tracer time) at
60 fps frame 2k must equal 30 fps frame k. Never saves.  blender -b scenes/shots/SHOT_XX.blend --python verify_timeremap.py"""
import sys, pathlib, json
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
import render_preset
sc = bpy.context.scene
m = {mk.name: mk.frame for mk in sc.timeline_markers}
watch = [o for o in bpy.data.objects if o.name.startswith(("FOOD_Bubble_0", "STEAM_Vent_0", "MICRO_Bubble_0"))][:6]
watch.append(sc.camera)
def snap():
    dg = bpy.context.evaluated_depsgraph_get()
    return [o.evaluated_get(dg).matrix_world.translation.copy() for o in watch]
probes = [m["IN"], (m["IN"] + m["OUT"]) // 2, m["OUT"]]
ref = {}
for k in probes:
    sc.frame_set(k); bpy.context.view_layer.update(); ref[k] = snap()
info = render_preset.apply(sc)
worst = {o.name: 0.0 for o in watch}
for k in probes:
    sc.frame_set(2 * k); bpy.context.view_layer.update()
    for o, a, b in zip(watch, ref[k], snap()):
        worst[o.name] = max(worst[o.name], (a - b).length)
print("TIMEREMAP", sc.get("shot_id"), json.dumps({k: round(v, 6) for k, v in worst.items()}), flush=True)
