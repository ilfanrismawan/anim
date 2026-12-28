"""Read-only Blender audit. Never saves a blend, creates geometry or renders."""
import bpy, json, hashlib
from pathlib import Path
root=Path('D:/Anim/Assets')
out=Path('D:/Anim/arsip/reports/wireless_charging_60s')
out.mkdir(parents=True,exist_ok=True)
results=[]
for p in sorted(root.rglob('*.blend')):
    before=hashlib.sha256(p.read_bytes()).hexdigest()
    try:
        bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
        objects=[]
        for o in bpy.data.objects:
            objects.append(dict(name=o.name,type=o.type,parent=o.parent.name if o.parent else None,
                dimensions=[round(float(x),5) for x in o.dimensions],scale=list(o.scale),
                materials=[m.name if m else None for m in o.data.materials] if hasattr(o.data,'materials') else [],
                vertices=len(o.data.vertices) if o.type=='MESH' else None,
                polygons=len(o.data.polygons) if o.type=='MESH' else None,
                bones=len(o.data.bones) if o.type=='ARMATURE' else None,
                modifiers=[dict(name=m.name,type=m.type) for m in o.modifiers],
                controls=list(o.keys()),has_animation=bool(o.animation_data)))
        images=[]
        for i in bpy.data.images:
            packed=bool(i.packed_file or getattr(i,'packed_files',[]))
            resolved=bpy.path.abspath(i.filepath,library=i.library) if i.filepath else ''
            images.append(dict(name=i.name,source=i.source,path=i.filepath,resolved=resolved,packed=packed,
                missing_external=i.source=='FILE' and not packed and not Path(resolved).is_file()))
        libraries=[dict(path=l.filepath,exists=Path(bpy.path.abspath(l.filepath)).is_file()) for l in bpy.data.libraries]
        results.append(dict(path=str(p),read_success=True,blender_version=bpy.app.version_string,
            collections=[c.name for c in bpy.data.collections],objects=objects,images=images,libraries=libraries,
            scenes=[dict(name=s.name,engine=s.render.engine,resolution=[s.render.resolution_x,s.render.resolution_y],
            fps=s.render.fps,unit_system=s.unit_settings.system,unit_scale=s.unit_settings.scale_length) for s in bpy.data.scenes],
            sha256_before=before,sha256_after=hashlib.sha256(p.read_bytes()).hexdigest()))
    except Exception as e:
        results.append(dict(path=str(p),read_success=False,error=str(e),sha256_before=before,sha256_after=hashlib.sha256(p.read_bytes()).hexdigest()))
    print('AUDITED',str(p),flush=True)
output=dict(scope='Read-only data audit; no visual inspection, rendering, animation evaluation or license verification',blender_version=bpy.app.version_string,assets=results)
(out/'asset_audit_raw.json').write_text(json.dumps(output,indent=2),encoding='utf-8')
print('AUDIT_COMPLETE',len(results),flush=True)
