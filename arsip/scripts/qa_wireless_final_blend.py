import bpy,json,hashlib
from pathlib import Path
P=Path('D:/Anim/arsip/productions/wireless_final_v001');S=Path('D:/Anim/arsip/productions/wireless_story_v001')
shots=json.loads((S/'timeline.json').read_text(encoding='utf8'))['shots']
def inspect(path):
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    frames=[];projections=[]
    for shot in shots:
        bpy.context.scene.frame_set((shot['start_frame']+shot['end_frame'])//2)
        frames.append({o.name:{'matrix':[round(v,6) for row in o.matrix_world for v in row],'visible':not o.hide_render} for o in bpy.context.scene.objects})
        c=bpy.context.scene.camera.data;projections.append((c.type,round(c.ortho_scale,6),round(c.lens,6)))
    h=hashlib.sha256()
    for mesh in sorted(bpy.data.meshes,key=lambda m:m.name):
        h.update(mesh.name.encode());h.update(str(len(mesh.vertices)).encode())
        for v in mesh.vertices:h.update(repr(tuple(v.co)).encode())
        for p in mesh.polygons:h.update(repr(tuple(p.vertices)).encode())
    for curve in sorted(bpy.data.curves,key=lambda c:c.name):
        h.update(repr((curve.name,curve.bl_rna.identifier,curve.bevel_depth,curve.bevel_resolution,curve.resolution_u)).encode())
        if hasattr(curve,'body'):h.update(repr((curve.body,curve.size,curve.extrude)).encode())
        for sp in getattr(curve,'splines',[]):
            h.update(repr((sp.type,sp.use_cyclic_u,sp.order_u)).encode())
            for p in sp.points:h.update(repr((tuple(p.co),p.radius,p.tilt)).encode())
            for p in sp.bezier_points:h.update(repr((tuple(p.co),tuple(p.handle_left),tuple(p.handle_right),p.radius,p.tilt)).encode())
    lights={o.name:(o.data.type,o.data.energy,list(o.data.color),getattr(o.data,'size',None)) for o in bpy.context.scene.objects if o.type=='LIGHT'}
    return {'frames':frames,'geometry_sha256':h.hexdigest(),'lights':lights,'camera_projections':projections}
approved=inspect(S/'wireless_story_v001.blend');final=inspect(P/'wireless_final_render.blend')
assert approved==final,'Final scene differs from approved geometry, lights, transforms or visibility'
s=bpy.context.scene;s['final_render_authorized']=True;s['preview_approved_by_user']=True;s['screen_overlays_enabled']=False
s['approved_source']='D:/Anim/arsip/productions/wireless_story_v001/wireless_story_v001.blend'
s.frame_set(100);bpy.ops.wm.save_as_mainfile(filepath=str(P/'wireless_final_render.blend'))
integrity=json.loads((S/'source_integrity.json').read_text(encoding='utf8'))
source_assets_unchanged=all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in integrity['before'].items())
assert source_assets_unchanged
report={'reopen_passed':True,'geometry_matches_approved':True,'curve_geometry_included':True,'camera_projection_matches':True,'motion_visibility_matches_at_nine_shots':True,'lighting_matches_approved':True,'geometry_sha256':final['geometry_sha256'],'source_assets_unchanged':True,'render_resolution':[s.render.resolution_x,s.render.resolution_y],'fps':s.render.fps,'metadata_only_update':'User approval and removed-overlay flags; source file untouched.'}
(P/'final_blend_validation.json').write_text(json.dumps(report,indent=2),encoding='utf8')
print('FINAL_BLEND_QA_PASSED',json.dumps(report),flush=True)
