"""Deret teman KKN di sebelah Deyan. sh scripts/run.sh qa_teman asal|jadi|panik|mangkok|telunjuk|tabur|belakang|muka -> qa/teman_<mode>.png"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib_siluman import *  # noqa
m = sys.argv[sys.argv.index("--") + 1]; start(); s = bpy.context.scene; s.render.resolution_x, s.render.resolution_y = 1300, 760; s.eevee.taa_render_samples = 16
muat(DEYAN, "CHR_Deyan_Siluman"); bpy.data.objects["DEYAN_Root"].location.x = -1.0
if m == "asal":
    muat(LIBR / "kelong-wewe-folklore/assets/CHR_villagers.blend", "CHR_villagers"); [setattr(bpy.data.objects[f"VIL{i}_Root"].location, "x", (i - 1) * .75) for i in (1, 2, 3)]
    b = LIBR / "kesurupan-massal-sekolah/assets/CHR_students.blend"
    with bpy.data.libraries.load(str(b)) as (a, _): print("QA siswa", list(a.collections), "| aksi", list(a.actions)[:12]); n = [c for c in a.collections if c.startswith("CHR_")][:9]
else:
    muat(TEMAN, *[f"CHR_Teman{i}" for i in (1, 2, 3)]); P = dict(panik="Panik", mangkok="Mangkok", telunjuk="Telunjuk").get(m, "Netral")
    with bpy.data.libraries.load(str(TEMAN)) as (a, d): d.actions = [x for x in a.actions if x not in bpy.data.actions]
    for i in (1, 2, 3):
        r = bpy.data.objects[f"TMN{i}_Root"]; r.location.x = (i - 1) * .75; rg = bpy.data.objects[f"TMN{i}_Rig"].animation_data; rg.action = bpy.data.actions[f"TMN{i}_POSE_{P}"]; rg.action_slot = rg.action.slots[0]; r["smile"] = .8
        if P == "Panik": r["mouth_open"], r["brow_up"], r["smile"] = 1., 1., 0.
        if m == "belakang": r.rotation_euler.z = math.pi
        r.update_tag()
        if P == "Mangkok":
            K = muat(PROPS, "PROP_Mangkok")[0]; k = next(o for o in K.all_objects if o.name.startswith("MANGKOK_Root")); k.parent = r; k.location = (0, -.335, .955)
        if m == "telunjuk": r["telunjuk"] = 1.; K = muat(PROPS, "PROP_Mangkok")[0]; k = next(o for o in K.all_objects if o.name.startswith("MANGKOK_Root")); k.parent = r; k.location = (.085, -.335, .975)
        if m == "tabur":                                        # tiga saat dari satu gerakan
            f = (8, 22, 33)[i - 1]; rg.action = bpy.data.actions[f"TMN{i}_POSE_Tabur"]; rg.action_slot = rg.action.slots[0]
            nl = rg.nla_tracks.new().strips.new("x", 1, rg.action); rg.action = None; nl.action_frame_start = nl.action_frame_end = f; nl.frame_end = 200; nl.extrapolation = "HOLD"
            K = muat(PROPS, "PROP_Garam")[0]; k = next(o for o in K.all_objects if o.name.startswith("GARAM_Root")); k.parent = r; k.location = (.085, -.325, .975)
            if i == 3: muat(PROPS, "PROP_GaramTabur"); k = bpy.data.objects["TABUR_Root"]; k.parent = r; k.location = (-.19, -.52, 1.36); k["tabur"] = .12
    s.frame_set(9)
if m in ("telunjuk", "tabur"): bpy.data.objects["DEYAN_Root"].location.x = -9
w = bpy.data.worlds.new("W"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.55, .62, .72, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .5
C = newcol("QA"); bpy.ops.mesh.primitive_plane_add(size=30); bpy.context.object.data.materials.append(clay("QA_L", (150, 170, 178), .9))
cd = bpy.data.cameras.new("K"); cam = bpy.data.objects.new("K", cd); C.objects.link(cam); s.camera = cam; cd.lens = 60; t = V((.2, 0, .95)); cam.location = (.5, -6.2, 1.3); cam.rotation_euler = (t - cam.location).to_track_quat("-Z", "Y").to_euler()
lamp("A", "AREA", (-3, -4, 4), t, 420, (1, .93, .84), 2.5, C); lamp("B", "AREA", (4, -2, 3), t, 160, (.8, .9, 1), 3, C); lamp("D", "AREA", (1, 4, 4), t, 300, (1, .95, .9), 2, C)

if m in ("telunjuk", "tabur"): t = V((.75, 0, 1.0)); cam.location = (-1.6, -5.4, 1.35); cd.lens = 68; cam.rotation_euler = (t - cam.location).to_track_quat("-Z", "Y").to_euler()
if m == "muka": cd.lens = 135; t = V((.75, 0, 1.42)); cam.location = (.9, -6.2, 1.5); cam.rotation_euler = (t - cam.location).to_track_quat("-Z", "Y").to_euler()
s.render.filepath = str(ROOT / f"qa/teman_{m}"); bpy.ops.render.render(write_still=True)
