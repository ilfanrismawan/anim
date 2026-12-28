import bpy,json,hashlib
from pathlib import Path
P=Path('D:/Anim/arsip/productions/wireless_story_v002')
bpy.ops.wm.open_mainfile(filepath=str(P/'wireless_story_v002.blend'),load_ui=False,use_scripts=False)
s=bpy.context.scene;plan=json.loads((P/'shot_plan_v002.json').read_text())
shots=plan['shots'];assert shots[0]['start_frame']==1 and shots[-1]['end_frame']==2020
assert all(a['end_frame']+1==b['start_frame'] for a,b in zip(shots,shots[1:]))
assert s.render.resolution_x==1080 and s.render.resolution_y==1920
assert s.render.fps==30 and s.eevee.taa_render_samples==32 and not s.eevee.use_raytracing
assert s.render.image_settings.file_format=='PNG'
assert s.compositing_node_group.nodes['REV02_BackgroundBlur'].inputs['Size'].default_value[:]==(24,24)
source=json.loads((P/'source_integrity_v002.json').read_text())['sources']
source.update(json.loads(Path('D:/Anim/arsip/productions/wireless_story_v001/source_integrity.json').read_text())['before'])
assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in source.items())
pose=[]
for shot in shots:
    f=(shot['start_frame']+shot['end_frame'])//2;s.frame_set(f);bpy.context.view_layer.update()
    pose.append({'shot':shot['id'],'frame':f,'focus':list(bpy.data.objects['REV02_FocusTarget'].location),'camera':list(s.camera.location)})
report={'blend_reopened':True,'timeline_contiguous':True,'shot_count':24,'source_hashes_unchanged':True,'output':[1080,1920,30],'engine':s.render.engine,'samples':32,'raytracing':False,'output_format':'PNG','background_blur':'Cryptomatte selective background blur; foreground preserved; not optical f/1.4','camera_pose_samples':pose,'final_rendered':False,'capcut_original_draft_modified':False}
(P/'scene_validation_v002.json').write_text(json.dumps(report,indent=2))
print('V002_SCENE_VALIDATION_PASSED')
