"""blender -b --python build_preview_lighting.py -- <project> : writes assets/preview_lighting.blend
One reusable 3-light rig (key / fill / rim, area lights) + neutral dark world, built at unit scale around the origin.
Use: append objects LIGHT_* and world PREVIEW_World_Dark, scale LIGHT_RigRoot to the asset and multiply each
light's `energy_ref` custom property by scale**2 to get its energy (see apply_rig in polish_render.py)."""
import math
import sys
from pathlib import Path

import bpy

P = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
col = bpy.data.collections.new("PREVIEW_Lighting")
scene.collection.children.link(col)
root = bpy.data.objects.new("LIGHT_RigRoot", None)
col.objects.link(root)


def area(name, pos, energy, size, colour, shape="RECTANGLE"):
    d = bpy.data.lights.new(name, "AREA")
    d.shape, d.size = shape, size
    if shape == "RECTANGLE":
        d.size_y = size * 0.6
    d.energy, d.color = energy, colour
    ob = bpy.data.objects.new(name, d)
    ob["energy_ref"] = energy
    ob.location = pos
    ob.parent = root
    col.objects.link(ob)
    c = ob.constraints.new("TRACK_TO")  # always aim at the rig origin
    c.target, c.track_axis, c.up_axis = root, "TRACK_NEGATIVE_Z", "UP_Y"
    return ob


area("LIGHT_Key", (-1.1, -1.3, 1.5), 55.0, 3.4, (1.0, 0.97, 0.92))   # soft warm key, upper left front
area("LIGHT_Fill", (1.5, -1.0, 0.5), 40.0, 2.6, (0.85, 0.92, 1.0))     # dim cool fill, right
area("LIGHT_Rim", (0.4, 1.6, 1.2), 90.0, 1.8, (1.0, 1.0, 1.0))       # rim from behind to separate silhouettes
w = bpy.data.worlds.new("PREVIEW_World_Dark")
w.use_nodes = True
bg = w.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.022, 0.023, 0.026, 1)  # neutral dark grey, no colour cast
bg.inputs[1].default_value = 1.0
scene.world = w
bpy.ops.wm.save_as_mainfile(filepath=str(P / "assets" / "preview_lighting.blend"), check_existing=False)
print("SAVED lighting")
