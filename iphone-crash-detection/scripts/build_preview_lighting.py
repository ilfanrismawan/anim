"""Polish phase: reusable preview lighting rig -> assets/preview_lighting.blend

Run:  blender --background --python scripts/build_preview_lighting.py -- <project_dir>

Contents (append, do not link-edit):
  collection PREVIEW_LightRig   three sun lamps (Key, Fill, Rim) under LIGHTRIG_Root; suns are scale-free, so the
                                same rig works for the phone (centimetres), the macro sensor sets and the road (metres)
  world PREVIEW_World_DarkNeutral   dark neutral grey with a soft vertical gradient so metals have something to reflect
  world PREVIEW_World_Sky           muted sky for outdoor/in-car context shots
  scene PREVIEW_Lighting            carries the colour management (Standard, medium-high contrast; keeps UI/marker colours saturated) to copy into preview scenes
No cameras, no text, no geometry.
"""
import math
import sys
from pathlib import Path

import bpy

PROJECT = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.name = "PREVIEW_Lighting"
for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try:
        sc.render.engine = eng
        break
    except Exception:
        continue
sc.view_settings.view_transform = "Standard"
for look in ("Medium High Contrast",):
    try:
        sc.view_settings.look = look
        break
    except Exception:
        continue
sc.view_settings.exposure = 0.0

col = bpy.data.collections.new("PREVIEW_LightRig")
sc.collection.children.link(col)
root = bpy.data.objects.new("LIGHTRIG_Root", None)
col.objects.link(root)
for name, energy, rot, angle, colour in (("Key", 3.2, (48, 0, -35), 20, (1.0, 0.96, 0.90)),
                                         ("Fill", 1.2, (65, 0, 145), 35, (0.80, 0.88, 1.0)),
                                         ("Rim", 2.2, (-58, 0, 25), 10, (1.0, 1.0, 1.0))):
    L = bpy.data.lights.new(f"LIGHTRIG_{name}", "SUN")
    L.energy, L.angle, L.color = energy, math.radians(angle), colour
    ob = bpy.data.objects.new(f"LIGHTRIG_{name}", L)
    ob.rotation_euler = tuple(math.radians(a) for a in rot)
    ob.parent = root
    col.objects.link(ob)
root["note"] = "Key/Fill/Rim suns; same rig for every mechanism preview. Do not add emission-heavy fills."


def gradient_world(name, bottom, top, strength):
    w = bpy.data.worlds.new(name)
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    rng = nt.nodes.new("ShaderNodeMapRange")
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    rng.inputs["From Min"].default_value, rng.inputs["From Max"].default_value = -0.2, 0.9
    mix.inputs[6].default_value = (*bottom, 1)
    mix.inputs[7].default_value = (*top, 1)
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], rng.inputs["Value"])
    nt.links.new(rng.outputs["Result"], mix.inputs["Factor"])
    nt.links.new(mix.outputs[2], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength
    w.use_fake_user = True
    return w


sc.world = gradient_world("PREVIEW_World_DarkNeutral", (0.010, 0.010, 0.011), (0.075, 0.077, 0.082), 1.0)
gradient_world("PREVIEW_World_Sky", (0.42, 0.56, 0.72), (0.22, 0.42, 0.78), 0.9)
out = PROJECT / "assets" / "preview_lighting.blend"
bpy.ops.wm.save_as_mainfile(filepath=str(out), check_existing=False)
print("SAVED", out)
