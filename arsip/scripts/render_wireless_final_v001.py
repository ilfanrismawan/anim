import bpy,json,hashlib,time,sys
from pathlib import Path
SRC=Path('D:/Anim/arsip/productions/wireless_story_v001');OUT=Path('D:/Anim/arsip/productions/wireless_final_v001');OUT.mkdir(parents=True,exist_ok=True)
source=SRC/'wireless_story_v001.blend'
bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
s=bpy.context.scene
# All screen overlays were composited outside Blender. Render the approved 3D directly.
original=hashlib.sha256(source.read_bytes()).hexdigest()
s.render.resolution_x=1080;s.render.resolution_y=1920;s.render.resolution_percentage=100;s.render.fps=30
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.compression=15
s.render.use_file_extension=True
shots=json.loads((SRC/'timeline.json').read_text(encoding='utf8'))['shots']
def fingerprint():
    h=hashlib.sha256()
    for a in bpy.data.actions:
        h.update(a.name.encode())
        for layer in a.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        h.update(repr((fc.data_path,fc.array_index,[(tuple(k.co),k.interpolation) for k in fc.keyframe_points])).encode())
    return h.hexdigest()
fp=fingerprint()
(OUT/'render_settings.json').write_text(json.dumps({'source':str(source),'source_sha256':original,'animation_fingerprint':fp,'resolution':[1080,1920],'fps':30,'engine':s.render.engine,'overlay_compositing':False,'eevee_settings':{p.identifier:str(getattr(s.eevee,p.identifier)) for p in s.eevee.bl_rna.properties if 'sample' in p.identifier} if hasattr(s,'eevee') else {}},indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'wireless_final_render.blend'))
test='--test' in sys.argv
animation='--animation' in sys.argv
records=[]
last_time=time.time()
def progress(scene):
    global last_time
    row={'shot':shot['id'],'frame':scene.frame_current,'seconds':round(time.time()-last_time,3)};last_time=time.time()
    with (OUT/'render_progress.jsonl').open('a') as log:log.write(json.dumps(row)+'\n')
    print('FINAL_FRAME',json.dumps(row),flush=True)
if animation:bpy.app.handlers.render_write.append(progress)
for shot in shots:
    folder=OUT/'frames'/shot['id'];folder.mkdir(parents=True,exist_ok=True)
    if animation:
        missing=[f for f in range(shot['start_frame'],shot['end_frame']+1) if not (folder/f'frame_{f:04d}.png').exists()]
        if missing:
            s.frame_start=missing[0];s.frame_end=shot['end_frame'];s.render.filepath=str(folder/'frame_####');s.render.use_overwrite=False
            if '--benchmark' in sys.argv:s.frame_end=min(s.frame_start+19,s.frame_end)
            last_time=time.time();bpy.ops.render.render(animation=True)
        if '--benchmark' in sys.argv:break
        (OUT/(shot['id']+'_render_complete.json')).write_text(json.dumps({'shot':shot['id'],'start_frame':shot['start_frame'],'end_frame':shot['end_frame'],'count':len(list(folder.glob('frame_*.png')))}))
        continue
    frames=[(shot['start_frame']+shot['end_frame'])//2] if test else range(shot['start_frame'],shot['end_frame']+1)
    for f in frames:
        p=folder/f'frame_{f:04d}.png'
        if p.exists() and p.stat().st_size>1000:continue
        start=time.time();s.frame_set(f);s.render.filepath=str(p);bpy.ops.render.render(write_still=True)
        row={'shot':shot['id'],'frame':f,'seconds':round(time.time()-start,3)};records.append(row)
        with (OUT/'render_progress.jsonl').open('a') as log:log.write(json.dumps(row)+'\n')
        print('FINAL_FRAME',json.dumps(row),flush=True)
    if not test:(OUT/(shot['id']+'_render_complete.json')).write_text(json.dumps({'shot':shot['id'],'start_frame':shot['start_frame'],'end_frame':shot['end_frame'],'count':len(list(folder.glob('frame_*.png')))}))
assert fingerprint()==fp
assert hashlib.sha256(source.read_bytes()).hexdigest()==original
print('FINAL_RENDER_TEST_COMPLETE' if test else 'FINAL_RENDER_ALL_COMPLETE',flush=True)
