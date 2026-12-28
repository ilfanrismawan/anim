"""Pasfoto Jule untuk KTP parodi -> assets/textures/jule_foto.png
blender -b --factory-startup -P scripts/render_foto_jule.py"""
import sys
from pathlib import Path

import bpy
from mathutils import Vector as V

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import scene_lib as SL  # noqa: E402

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.engine = "BLENDER_EEVEE"
S.render.resolution_x, S.render.resolution_y = 600, 800
S.view_settings.view_transform = "AgX"
J = SL.load_jule()
J.expr("ketawa")
w = bpy.data.worlds.new("W")
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (.75, .08, .07, 1)   # latar merah pasfoto
S.world = w
SL.light("Key", "AREA", (0.8, -2.2, 2.0), (0, 0, 1.35), 260, size=2)
SL.light("Fill", "AREA", (-1.2, -1.8, 1.5), (0, 0, 1.35), 90, size=2)
cam = bpy.data.cameras.new("C")
cam.lens = 85
co = bpy.data.objects.new("C", cam)
S.collection.objects.link(co)
S.camera = co
co.location = (0, -2.9, 1.40)
co.rotation_euler = (V((0, 0, 1.36)) - co.location).to_track_quat("-Z", "Y").to_euler()
S.render.filepath = str(HERE.parent / "assets" / "textures" / "jule_foto.png")
bpy.ops.render.render(write_still=True)
