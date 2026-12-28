import bpy,json
from pathlib import Path
P=Path('D:/Anim/arsip/productions/wireless_story_v002');P.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath='D:/Anim/arsip/productions/wireless_story_v001/wireless_story_v001.blend',load_ui=False,use_scripts=False)
s=bpy.context.scene
report={'blender':bpy.app.version_string,'engine':s.render.engine,'eevee':{p.identifier:str(getattr(s.eevee,p.identifier)) for p in s.eevee.bl_rna.properties if any(q in p.identifier for q in ['sample','ray','ssr'])},'objects':[]}
for o in s.objects:
    if o.name.startswith(('POWER_','PAD_','FX_Heat','STORY_','ENV08')):report['objects'].append({'name':o.name,'type':o.type,'dimensions':list(o.dimensions),'location':list(o.location),'world_location':list(o.matrix_world.translation)})
with bpy.data.libraries.load('D:/Anim/Assets/08_cinematic_environment.blend',link=False) as (a,b):b.objects=[n for n in a.objects if n.startswith('ENV08_')]
report['environment_assets']=[{'name':o.name,'type':o.type,'dimensions':list(o.dimensions),'location':list(o.location),'materials':[m.name for m in getattr(o.data,'materials',[]) if m]} for o in b.objects if o]
(P/'asset_and_engine_audit.json').write_text(json.dumps(report,indent=2),encoding='utf8')
print('ENVIRONMENT_ASSETS',json.dumps(report['environment_assets']),flush=True)
print('EEVEE_SETTINGS',json.dumps(report['eevee']),flush=True)
