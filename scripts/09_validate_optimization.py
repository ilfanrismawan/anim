"""Read-only, reopen-and-compare validation of original and optimized production."""
import bpy,json,hashlib,importlib.util,sys,time
from pathlib import Path
from array import array
B=Path(__file__).resolve().parents[1]
FRAMES=[163,435,688,937,1149,1229,1237,1254,1269,1290,1686,435,937,1]
def load(name):
 sp=importlib.util.spec_from_file_location('validate_'+name,B/'scripts'/f'{name}.py');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m

def hashed_geometry():
 result={}
 for m in bpy.data.meshes:
  h=hashlib.sha256()
  for collection,attribute,count,kind in [(m.vertices,'co',3,'f'),(m.edges,'vertices',2,'i'),(m.loops,'vertex_index',1,'i'),(m.polygons,'loop_total',1,'i')]:
   a=array(kind,[0])*(len(collection)*count);collection.foreach_get(attribute,a);h.update(a.tobytes())
  for uv in m.uv_layers:
   h.update(uv.name.encode());a=array('f',[0])*(len(uv.data)*2);uv.data.foreach_get('uv',a);h.update(a.tobytes())
  result[m.name]={'sha256':h.hexdigest(),'vertices':len(m.vertices),'uv_layers':[x.name for x in m.uv_layers]}
 for c in bpy.data.curves:
  curve_type='FONT' if hasattr(c,'body') else 'CURVE';payload={'type':curve_type,'resolution':c.resolution_u,'bevel_depth':c.bevel_depth,'extrude':c.extrude,'splines':[]}
  if curve_type=='FONT':payload.update(body=c.body,size=c.size,align_x=c.align_x,align_y=c.align_y)
  for spline in getattr(c,'splines',[]):
   payload['splines'].append({'type':spline.type,'cyclic':spline.use_cyclic_u,'points':[list(p.co) for p in spline.points],'bezier':[{'co':list(p.co),'left':list(p.handle_left),'right':list(p.handle_right)} for p in spline.bezier_points]})
  result['CURVE:'+c.name]={'sha256':hashlib.sha256(json.dumps(payload,sort_keys=True).encode()).hexdigest(),'curve_type':curve_type}
 return result

def metadata():
 roots={o.name:{k:o[k] for k in o.keys() if k.endswith('_spec') or k in ['event_track','event_track_json']} for o in bpy.data.objects if o.type=='EMPTY'}
 arms={a.name:[{'name':b.name,'parent':b.parent.name if b.parent else None,'matrix':[v for row in b.matrix_local for v in row],'length':b.length} for b in a.bones] for a in bpy.data.armatures}
 actions={}
 for a in bpy.data.actions:
  curves=[]
  for layer in a.layers:
   for strip in layer.strips:
    for bag in getattr(strip,'channelbags',[]):
     for fc in bag.fcurves:curves.append({'path':fc.data_path,'index':fc.array_index,'keys':[[*k.co,k.interpolation] for k in fc.keyframe_points]})
  actions[a.name]=curves
 return {'source_materials':{m.name:{'nodes':[(n.name,n.bl_idname,n.image.name if n.type=='TEX_IMAGE' and n.image else None,n.node_tree.name if n.type=='GROUP' and n.node_tree else None) for n in m.node_tree.nodes],'links':[(l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier) for l in m.node_tree.links]} for m in bpy.data.materials if not m.name.startswith('OPT_') and m.node_tree},'objects':sorted(o.name for o in bpy.data.objects),'collections':{c.name:{'objects':sorted(o.name for o in c.objects),'children':sorted(ch.name for ch in c.children)} for c in bpy.data.collections},'hierarchy':{o.name:o.parent.name if o.parent else None for o in bpy.data.objects},'arms':arms,'actions':actions,'root_metadata':roots}

def encode(value):return json.loads(json.dumps(value,default=lambda x:list(x)))
def compare(a,b,path='',errors=None):
 errors=[] if errors is None else errors
 if isinstance(a,(int,float)) and isinstance(b,(int,float)) and not isinstance(a,bool):
  if abs(a-b)>1e-4:errors.append({'path':path,'original':a,'optimized':b})
 elif isinstance(a,dict) and isinstance(b,dict):
  if a.keys()!=b.keys():errors.append({'path':path,'keys_mismatch':True})
  for k in a.keys()&b.keys():compare(a[k],b[k],path+'.'+str(k),errors)
 elif isinstance(a,list) and isinstance(b,list):
  if len(a)!=len(b):errors.append({'path':path,'length_mismatch':True})
  for i,(x,y) in enumerate(zip(a,b)):compare(x,y,path+f'[{i}]',errors)
 elif a!=b:errors.append({'path':path,'original':a,'optimized':b})
 return errors

def inspect(filename,optimized):
 bpy.ops.wm.open_mainfile(filepath=str(B/'scenes'/filename));m=load('09_optimized_runtime' if optimized else '09_assemble_scene');m.initialize();s=bpy.context.scene;states=[]
 for f in FRAMES:
  start=time.perf_counter();s.frame_set(f);state=m.evaluate_frame(f);cam=s.camera;states.append({'frame':f,'near_clip':cam.data.clip_start,'state':encode(state),'camera':{'name':cam.name,'matrix':[v for row in cam.matrix_world for v in row],'type':cam.data.type,'lens':cam.data.lens,'ortho_scale':cam.data.ortho_scale},'evaluation_seconds':time.perf_counter()-start})
  print('VALIDATED_FRAME',optimized,f,flush=True)
 seq=getattr(s,'sequence_editor',None);strips=getattr(seq,'strips',[]) if seq else []
 audio=[{'name':x.name,'type':x.type,'start':x.frame_start,'end':x.frame_final_end,'sound':bpy.path.abspath(x.sound.filepath) if getattr(x,'sound',None) else None} for x in strips]
 extras={'file_textures':[{'name':im.name,'available':bool(im.packed_file or Path(bpy.path.abspath(im.filepath)).is_file()),'packed':bool(im.packed_file)} for im in bpy.data.images if im.source=='FILE'],'world_volume_links':{w.name:bool(w.node_tree and any(n.type=='OUTPUT_WORLD' and n.inputs.get('Volume') and n.inputs['Volume'].is_linked for n in w.node_tree.nodes)) for w in bpy.data.worlds},'shader_material_count':len(bpy.data.materials),'local_adapters':json.loads(s.get('optimized_material_adapters','[]'))};(B/('reports/render_extra_audit_optimized.json' if optimized else 'reports/render_extra_audit_original.json')).write_text(json.dumps(extras,indent=2))
 return {'states':states,'geometry':hashed_geometry(),'metadata':metadata(),'timeline':[s.frame_start,s.frame_end,s.render.fps,s.render.fps_base],'file_textures':extras['file_textures'],'world_volume_links':extras['world_volume_links'],'color_management':[s.view_settings.view_transform,s.view_settings.look,s.view_settings.exposure,s.view_settings.gamma],'audio':audio,'overlay':s.get('show_editorial_overlay',False)}

def main():
 original=inspect('09_final_animation_clean.blend',False);optimized=inspect('09_final_animation_optimized.blend',True);errors=[]
 for side,data in [('original',original),('optimized',optimized)]:
  for im in data['file_textures']:
   if not im['available']:errors.append({'path':side+'.texture.'+im['name'],'missing':True})
 for i,(a,b) in enumerate(zip(original['states'],optimized['states'])):
  for key in ['state','camera']:compare(a[key],b[key],f"frame_{a['frame']}.{key}",errors)
 for key in ['geometry','metadata','timeline','audio','overlay','file_textures','world_volume_links','color_management']:compare(original[key],optimized[key],key,errors)
 audit=json.loads((B/'reports/render_performance_audit.json').read_text());actual=hashlib.sha256((B/'scenes/09_final_animation_clean.blend').read_bytes()).hexdigest();unchanged=actual==audit['source_scene_sha256'];report={'passed':not errors and unchanged,'source_unchanged':unchanged,'source_sha256':actual,'tolerance':.0001,'frames_in_test_order':FRAMES,'mesh_datablocks_compared':sum(not k.startswith('CURVE:') for k in original['geometry']),'curve_font_datablocks_compared':sum(k.startswith('CURVE:') for k in original['geometry']),'metadata_compared':['object_names','collection_membership','parent_hierarchy','armature_rest_bones','action_keyframes','root_specifications','timeline','audio_strips'],'errors':errors,'original_near_clip':[x['near_clip'] for x in original['states']],'optimized_near_clip':[x['near_clip'] for x in optimized['states']],'original_evaluation_seconds':[x['evaluation_seconds'] for x in original['states']],'optimized_evaluation_seconds':[x['evaluation_seconds'] for x in optimized['states']],'note':'Evaluation timings here include an explicit second evaluation and are validation overhead, not benchmark per-frame totals.'};(B/'reports/render_optimization_validation.json').write_text(json.dumps(report,indent=2));print('VALIDATION_RESULT',json.dumps(report),flush=True)
if __name__=='__main__':main()
