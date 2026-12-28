import bpy,time,json,gpu
from pathlib import Path
P=Path('D:/Anim/arsip/productions/wireless_final_v001/backend_probe');P.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath='D:/Anim/arsip/productions/wireless_story_v001/wireless_story_v001.blend',load_ui=False,use_scripts=False)
s=bpy.context.scene;s.render.resolution_x=1080;s.render.resolution_y=1920;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.compression=15
rows=[]
for f in [148,149,597,598]:
    s.frame_set(f);s.render.filepath=str(P/f'vulkan_{f:04d}.png');t=time.time();bpy.ops.render.render(write_still=True);rows.append({'frame':f,'seconds':time.time()-t});print('PROBE',rows[-1],flush=True)
(P/'vulkan_probe.json').write_text(json.dumps({'backend':gpu.platform.backend_type_get(),'device':gpu.platform.renderer_get(),'timings':rows},indent=2))
