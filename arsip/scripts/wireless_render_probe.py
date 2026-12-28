import bpy,json,time
from pathlib import Path
out=Path('D:/Anim/arsip/productions/wireless_story_v001');out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath='D:/Anim/Assets/WirelessChargingTX/wireless_charging_tx_v001.blend',load_ui=False,use_scripts=False)
s=bpy.context.scene;s.render.resolution_x=270;s.render.resolution_y=480;s.render.resolution_percentage=100
s.render.engine='BLENDER_EEVEE'
if hasattr(s,'eevee') and hasattr(s.eevee,'taa_render_samples'):s.eevee.taa_render_samples=8
s.render.filepath=str(out/'eevee_probe.png');start=time.time();bpy.ops.render.render(write_still=True)
(out/'render_probe.json').write_text(json.dumps(dict(engine=s.render.engine,seconds=time.time()-start,blender=bpy.app.version_string)))
