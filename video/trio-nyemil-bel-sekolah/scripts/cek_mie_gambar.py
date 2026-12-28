"""Empat pose bawaan mie ayam -> qa/mie/"""
import bpy, math
from pathlib import Path
from mathutils import Vector as V
bpy.ops.wm.open_mainfile(filepath="D:/Anim/video/ketika-maneh-jadi-mie-ayam/assets/mie_ayam_tokoh/CHR_MieAyam.blend")
s = bpy.context.scene; r = bpy.data.objects["MIE_Rig"]; root = bpy.data.objects["MIE_Root"]
s.render.engine = "BLENDER_EEVEE"; s.eevee.taa_render_samples = 16
s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 480, 600, 100
C = s.collection
w = bpy.data.worlds.new("W"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.55, .62, .72, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .5
cd = bpy.data.cameras.new("K"); cam = bpy.data.objects.new("K", cd); C.objects.link(cam); s.camera = cam; cd.lens = 65
for i, (p, e) in enumerate((((-1.8, -2.4, 2.8), 150), ((2.2, -1.6, 1.6), 50), ((.8, 2, 2.6), 120))):
    l = bpy.data.lights.new(f"L{i}", "AREA"); l.energy, l.size = e, 1.2; o = bpy.data.objects.new(f"L{i}", l); C.objects.link(o); o.location = p; o.rotation_euler = (V((0, 0, 1.1)) - V(p)).to_track_quat("-Z", "Y").to_euler()
O = Path(__file__).resolve().parent.parent / "qa" / "mie"; O.mkdir(parents=True, exist_ok=True)
for i, (a, az, kk, t, lb) in enumerate((("POSE_Netral", 15, {}, .95, 2.0), ("POSE_Panik", 15, {"panic": 1, "noodle_shock": 1}, .95, 2.0), ("POSE_Netral", 80, {}, .95, 2.0), ("POSE_Netral", 8, {"smile": 1., "mouth_open": .7, "worry": 0., "blink": 0.}, 1.45, .95))):
    r.animation_data_create(); A = bpy.data.actions[a]; r.animation_data.action = A
    if A.slots: r.animation_data.action_slot = A.slots[0]
    for k, v in kk.items():
        if k in root: root[k] = float(v)
    root.update_tag(); s.frame_set(1); s.frame_set(2)
    T = V((0, 0, t)); d = lb * 65 / 36; R = math.radians(az)
    cam.location = T + V((math.sin(R) * d, -math.cos(R) * d, .1 * d)); cam.rotation_euler = (T - cam.location).to_track_quat("-Z", "Y").to_euler()
    print("QA tangan", a, [[round(x, 3) for x in r.matrix_world @ r.pose.bones[b].tail] for b in ("hand.R", "hand.L")], [round(x, 2) for x in r.pose.bones["hand.R"].vector])
    s.render.filepath = str(O / f"0{i+1}_{a}"); bpy.ops.render.render(write_still=True)
