import bpy
from pathlib import Path
P=Path('D:/Anim/arsip/productions/wireless_story_v002')
bpy.ops.wm.open_mainfile(filepath=str(P/'wireless_story_v002.blend'),load_ui=False,use_scripts=False)
s=bpy.context.scene
for f in [85,908]:
    s.frame_set(f);s.render.filepath=str(P/f'focus_QA_1080_frame_{f:04d}.png');bpy.ops.render.render(write_still=True)
print('TWO_FINAL_RESOLUTION_FOCUS_STILLS_RENDERED')
