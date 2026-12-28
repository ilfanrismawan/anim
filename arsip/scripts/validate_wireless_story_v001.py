import bpy,json,hashlib,math
from pathlib import Path
P=Path('D:/Anim/arsip/productions/wireless_story_v001')
bpy.ops.wm.open_mainfile(filepath=str(P/'wireless_story_v001.blend'),load_ui=False,use_scripts=False)
s=bpy.context.scene;fx=bpy.data.objects['FX_Master'];timeline=json.loads((P/'timeline.json').read_text(encoding='utf8'));shots=timeline['shots']
errors=[];samples=[]
if s.frame_end!=2020 or s.render.fps!=30:errors.append('timeline mismatch')
if any(a['end_frame']+1!=b['start_frame'] for a,b in zip(shots,shots[1:])):errors.append('scene gap or overlap')
for i,shot in enumerate(shots):
    f=(shot['start_frame']+shot['end_frame'])//2;s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get()
    samples.append({'scene':shot['id'],'frame':f,'camera':list(s.camera.location),'phase':fx['phase'],'phone':list(bpy.data.objects['STORY_Phone'].location),'rx':list(bpy.data.objects['STORY_RX'].location),'visible_meshes':sum(o.type=='MESH' and not o.hide_render for o in s.objects)})
    if not all(math.isfinite(v) for v in s.camera.matrix_world.translation):errors.append('invalid camera')
scrub=[]
for f in [510,535,510]:
    s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();o=bpy.data.objects['FX_FieldDirection_0_0_Reverse'].evaluated_get(dg)
    scrub.append({'frame':f,'phase':fx['phase'],'reverse':o.rotation_euler.x,'camera':list(s.camera.location)})
if scrub[0]!=scrub[2]:errors.append('non deterministic scrub')
for db in [bpy.data.objects,bpy.data.materials]:
    for obj in db:
        ids=[obj]
        if getattr(obj,'node_tree',None):ids.append(obj.node_tree)
        for id in ids:
            ad=id.animation_data
            if ad:
                for fc in ad.drivers:
                    if not fc.driver.is_valid:errors.append('invalid driver '+obj.name+' '+fc.data_path)
integrity=json.loads((P/'source_integrity.json').read_text(encoding='utf8'))
unchanged=all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in integrity['before'].items())
if not unchanged:errors.append('source changed')
report={'reopen_passed':True,'blender':bpy.app.version_string,'errors':errors,'sources_unchanged':unchanged,'scene_continuity_passed':not errors,'deterministic_scrub':scrub[0]==scrub[2],'samples':samples,'scrub_test':scrub,'scientific_caveat':s['scientific_status'],'final_rendered':False}
(P/'reopen_validation.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf8')
print('STORY_VALIDATION',json.dumps({'errors':errors,'sources_unchanged':unchanged,'scrub':scrub}),flush=True)
