"""Dipanggil render_penuh.py: blender -b --factory-startup -P scripts/render_frame.py -- S01 <folder frame>
Merender semua frame shot dengan setelan scene (1080x1920, sampel bawaan scene); frame yang sudah ada dilewati."""
import pathlib
import sys

import bpy

Q = pathlib.Path(__file__).resolve().parents[1]
s, tujuan = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.open_mainfile(filepath=str(Q / f"scenes/shot_{s}.blend"))
r = bpy.context.scene.render
assert (r.resolution_x, r.resolution_y, r.resolution_percentage, r.fps) == (1080, 1920, 100, 60)
r.use_persistent_data = True            # model dimuat sekali, jauh lebih cepat per frame
r.use_overwrite = r.use_placeholder = False
r.image_settings.file_format, r.image_settings.color_mode = "PNG", "RGB"
r.filepath = str(pathlib.Path(tujuan) / "f_")
bpy.ops.render.render(animation=True)
