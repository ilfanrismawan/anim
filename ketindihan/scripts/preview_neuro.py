"""QA stills for ASSET_neuro: hero brain (S09/S14 looks), brain+path fitted in the lying kid (S11 look),
synapse macro (S12 hold vs active contrast). Usage: blender -b --python scripts/preview_neuro.py"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
from mathutils import Vector
import kt_pose as P
import kt_look
import kt_neuro as N

OUT = P.PROJECT / "previews" / "assets"


def fresh(studio=True):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"; sc.render.resolution_x, sc.render.resolution_y = 540, 960
    sc.eevee.taa_render_samples = 16; sc.view_settings.view_transform = "AgX"; sc.render.fps = 30
    if studio:
        w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
        w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.01, 0.012, 0.03, 1)
        for name, loc, e, c in (("Key", (2, -3, 3), 1200, (1, 0.95, 0.9)), ("Rim", (-3, 3, 2), 900, (0.5, 0.6, 1.0))):
            ld = bpy.data.lights.new(name, "AREA"); ld.energy = e; ld.color = c; ld.size = 2
            o = bpy.data.objects.new(name, ld); sc.collection.objects.link(o); o.location = loc
            o.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    kt_look.apply_look(sc, "studio" if studio else "night")
    cd = bpy.data.cameras.new("QA"); cam = bpy.data.objects.new("QA", cd); sc.collection.objects.link(cam); sc.camera = cam
    return sc, cam


def shot(sc, cam, name, loc, target, lens, frame=30):
    sc.frame_set(frame)
    cam.location = Vector(loc)
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens; cam.data.clip_start = 0.005
    bpy.context.view_layer.update()
    sc.render.filepath = str(OUT / f"neuro_{name}.png")
    bpy.ops.render.render(write_still=True); print("WROTE", sc.render.filepath)


# 1) hero brain, scaled x10 (S09 dream / S14 awake+hold)
sc, cam = fresh()
N.append_brain()
br = bpy.data.objects["BRAIN_Root"]; br.scale = (10, 10, 10)
br["dream_glow"] = 1.0; br["cutaway"] = 1; br["hold_signal"] = 0.0; br["gate_closed"] = 0.0
shot(sc, cam, "s09_side_dream", (4.2, 0.1, 0.0), (0, 0.15, -0.3), 40)
br["dream_glow"] = 0.0; br["cutaway"] = 0; br["awake_glow"] = 1.0; br["hold_signal"] = 1.0; br["gate_closed"] = 1.0
shot(sc, cam, "s14_awake_hold", (3.0, -1.9, 0.0), (0, 0.25, -0.6), 40)
br["awake_glow"] = 0.0; br["hold_signal"] = 0.0
shot(sc, cam, "brain_plain_34", (-2.6, -3.0, 1.8), (0, 0, 0), 45)

# 2) brain + path inside the lying kid in the bedroom (S11 look; x-ray kid not built yet -> head shell hidden)
sc, cam = fresh(studio=False)
P.append_collection("SET_bedroom.blend", "SET_bedroom"); P.set_world_from("SET_bedroom.blend", "WORLD_Night")
P.append_collection("CHR_kid.blend", "CHR_kid"); P.place_kid_lying()
N.append_brain(); N.append_path(); N.attach_brain_to_kid(); N.attach_path_to_kid(); N.hide_head_shell()
for o in bpy.data.objects:   # shot-scoped: hide body + blanket so the nerve path is visible (x-ray stand-in)
    if o.name.startswith("KID_") and o.type == "MESH" and not o.hide_render:
        o.hide_render = True
bpy.data.objects["BED_Blanket"].hide_render = True
pr = bpy.data.objects["NPATH_Root"]; pr["signal_pos"] = 0.55
bpy.data.objects["BRAIN_Root"]["hold_signal"] = 1.0
bpy.data.objects["SET_Root"]["front_wall_visible"] = 0
mid = (bpy.data.objects["ANCHOR_Lumbar"].matrix_world.translation + bpy.data.objects["BRAIN_Root"].matrix_world.translation) / 2
shot(sc, cam, "s11_path_iso", mid + Vector((0.9, -0.9, 0.8)), mid, 35)

# 3) synapse macro: hold (gate closed, relaxed) vs active (gate open, pulse, contracted)
sc, cam = fresh()
N.append_synapse()
sr = bpy.data.objects["SYN_Root"]; sr.location = (0, 0, 0)
sr["hold_release"] = 0.8; sr["gate_closed"] = 1.0; sr["motor_pulse_on"] = 0.0; sr["muscle_relax"] = 1.0
shot(sc, cam, "s12_hold", (0.6, -4.6, 0.9), (0.1, 0, 0.6), 30)
sr["hold_release"] = 0.0; sr["gate_closed"] = 0.0; sr["motor_pulse_on"] = 1.0; sr["motor_pulse"] = 0.6; sr["muscle_relax"] = 0.0
shot(sc, cam, "s12_active_contrast", (0.6, -4.6, 0.9), (0.1, 0, 0.6), 30)
