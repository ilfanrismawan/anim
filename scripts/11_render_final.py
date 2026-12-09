"""Production render: one GPU process, resumable per-shot PNGs, exact-quality reuse only."""
import bpy,json,time,hashlib,importlib.util,sys,shutil,zlib,struct,os
from pathlib import Path
from array import array
B=Path(__file__).resolve().parents[1];OUT=B/'renders/11_final';REPORT=B/'reports/11_final';SCENE=B/'scenes/10_final_animation_temporal_qa.blend';RUNTIME=B/'scripts/10_temporal_qa_runtime.py'
REPORT.mkdir(parents=True,exist_ok=True);OUT.mkdir(parents=True,exist_ok=True)
def load(name):
 sp=importlib.util.spec_from_file_location('final11_'+name,B/'scripts'/f'{name}.py');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def atomic(path,data):
 temp=path.with_suffix('.tmp');temp.write_text(json.dumps(data,indent=2),encoding='utf-8');os.replace(temp,path)
def png_pixels_hash(path):
 # Identical decompressed PNG scanlines are a sufficient exact-pixel equality proof.
 raw=path.read_bytes();position=8;data=[]
 while position<len(raw):
  length,kind=struct.unpack('>I4s',raw[position:position+8]);value=raw[position+8:position+8+length];position+=12+length
  if kind==b'IDAT':data.append(value)
  if kind==b'IEND':break
 return hashlib.sha256(zlib.decompress(b''.join(data))).hexdigest()
def scalar(value):
 if isinstance(value,(str,int,float,bool)) or value is None:return value
 try:return list(value)
 except:return str(value)
def tree_state(tree,seen=None):
 if tree is None:return None
 seen=set() if seen is None else seen
 if tree.name in seen:return tree.name
 seen.add(tree.name);result=[]
 for n in tree.nodes:
  if n.type in ['ATTRIBUTE','TEX_IES','TEX_POINTDENSITY','TEX_ENVIRONMENT']:
   if n.type!='TEX_ENVIRONMENT':raise ValueError('Unsupported time/attribute texture for static reuse')
  record={'name':n.name,'type':n.bl_idname,'sockets':[],'properties':{}}
  for direction,sockets in [('in',n.inputs),('out',n.outputs)]:
   for socket in sockets:
    if hasattr(socket,'default_value'):record['sockets'].append([direction,socket.identifier,scalar(socket.default_value)])
  for prop in n.bl_rna.properties:
   if prop.identifier in ['rna_type','name','label','location','width','height','dimensions','select','show_options','show_preview','show_texture','parent']:continue
   if prop.type in ['BOOLEAN','INT','FLOAT','ENUM','STRING']:
    try:record['properties'][prop.identifier]=scalar(getattr(n,prop.identifier))
    except:pass
  for key in ['object','image','node_tree']:
   ref=getattr(n,key,None)
   if ref is None:continue
   if key=='object':record[key]=[ref.name,[list(row) for row in ref.matrix_world]]
   elif key=='node_tree':record[key]=tree_state(ref,seen)
   else:
    if ref.source not in ['FILE','GENERATED'] or ref.is_dirty:raise ValueError('Non-static image source')
    record[key]=[ref.name,ref.source,ref.colorspace_settings.name,ref.alpha_mode]
  if hasattr(n,'color_ramp'):record['ramp']=[[e.position,list(e.color)] for e in n.color_ramp.elements]
  result.append(record)
 return result

def visible_hash():
 """Conservative complete evaluated visible geometry/material/light/camera signature.
 Any unsupported state disables reuse. No timeline motion is approximated or rounded.
 """
 s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get();h=hashlib.sha256();payload={'camera':[s.camera.name,[list(r) for r in s.camera.matrix_world],s.camera.data.type,s.camera.data.lens,s.camera.data.ortho_scale,s.camera.data.clip_start,s.camera.data.clip_end],'world':tree_state(s.world.node_tree),'objects':[],'materials':{}}
 if s.render.use_motion_blur or s.camera.data.dof.use_dof:raise ValueError('Blur disallows static reuse')
 for o in sorted(bpy.context.view_layer.objects,key=lambda x:x.name):
  if o.hide_render or o.hide_viewport or o.type not in ['MESH','CURVE','FONT','LIGHT']:continue
  if o.instance_type!='NONE':raise ValueError('Instance requires expanded audit')
  e=o.evaluated_get(dg);record={'name':o.name,'type':o.type,'matrix':[list(r) for r in e.matrix_world],'color':list(e.color)}
  if o.type=='LIGHT':record['light']={p.identifier:scalar(getattr(e.data,p.identifier)) for p in e.data.bl_rna.properties if p.type in ['BOOLEAN','INT','FLOAT','ENUM','STRING'] and p.identifier!='rna_type'}
  else:
   mesh=e.to_mesh(preserve_all_data_layers=True,depsgraph=dg)
   if mesh is None:raise ValueError('Unevaluated geometry')
   try:
    for seq,prop,n,kind in [(mesh.vertices,'co',3,'f'),(mesh.loops,'vertex_index',1,'i'),(mesh.polygons,'loop_total',1,'i'),(mesh.polygons,'material_index',1,'i')]:
     values=array(kind,[0])*(len(seq)*n);seq.foreach_get(prop,values);h.update(values.tobytes())
    if hasattr(mesh,'corner_normals'):
     values=array('f',[0])*(len(mesh.corner_normals)*3);mesh.corner_normals.foreach_get('vector',values);h.update(values.tobytes())
    for uv in mesh.uv_layers:
     values=array('f',[0])*(len(uv.data)*2);uv.data.foreach_get('uv',values);h.update(values.tobytes())
    for attr in mesh.color_attributes:
     values=array('f',[0])*(len(attr.data)*4);attr.data.foreach_get('color',values);h.update(values.tobytes())
   finally:e.to_mesh_clear()
   record['materials']=[m.name if m else None for m in e.data.materials]
   for m in e.data.materials:
    if m and m.name not in payload['materials']:payload['materials'][m.name]=tree_state(m.node_tree)
  payload['objects'].append(record)
 h.update(json.dumps(payload,sort_keys=True).encode());return h.hexdigest()

def main():
 start=time.time();bpy.ops.wm.open_mainfile(filepath=str(SCENE));runtime=load('10_temporal_qa_runtime');runtime.initialize();runtime.apply_preset('FINAL',32);s=bpy.context.scene;s['show_editorial_overlay']=False;cfg=runtime.source().config();checker=load('09_render_optimized_shots');fingerprint={'scene_sha256':sha(SCENE),'runtime_sha256':sha(RUNTIME),'source_scripts':{str(p.relative_to(B)):sha(p) for p in sorted((B/'scripts').glob('0*.py'))}}
 # Use only native QA PNGs whose complete scene/runtime/source bindings match.
 qa={}
 for folder in (B/'previews/temporal_qa').iterdir():
  binding=folder/'render_configuration.json';times=folder/'render_times.json'
  if not binding.is_file() or not times.is_file():continue
  q=json.loads(binding.read_text());eligible=all(q.get(k)==fingerprint[k] for k in fingerprint)
  if eligible and q['preset']['resolution']==[1080,1920] and q['fps']==30:
   for row in json.loads(times.read_text()):
    p=folder/f"{row['frame']:04d}.png"
    if checker.valid_png(p,1080,1920):qa[(q['shot'],row['frame'],q['preset']['samples'])]=p
 parts=[]
 for i,shot in enumerate(cfg['storyboard']['shots'],1):
  ranges=[(shot['start'],shot['end'],32)] if i!=6 else [(1203,1259,32),(1260,1289,64),(1290,1378,32)]
  for first,last,samples in ranges:parts.append({'shot':i,'first':first,'last':last,'samples':samples,'folder':str(OUT/f'shot{i:02d}_{samples}s_{first:04d}_{last:04d}')})
 plan={'created_unix':start,'inputs':fingerprint,'resolution':[1080,1920],'fps':30,'overlay':False,'parts':parts,'total_frames':1800,'quality':'Exact approved scene and sample schedule. No resolution/fps/shader/geometry reduction. Static reuse requires matching evaluated state and exact PNG scanlines.'};atomic(REPORT/'render_plan.json',plan)
 completed=0;rendered=0;reused=0;skipped=0;timings=[];anchors={};copied={};disabled=set();recent=[]
 log=(REPORT/'frame_log.jsonl').open('a',encoding='utf-8')
 def status(frame,shot,mode,seconds=0.):
  nonlocal completed
  atomic(REPORT/'status.json',{'status':'rendering','frame':frame,'shot':shot,'completed_frames':completed,'total_frames':1800,'rendered_this_run':rendered,'reused_this_run':reused,'resumed_this_run':skipped,'last_mode':mode,'last_seconds':seconds,'elapsed_seconds':time.time()-start,'updated_unix':time.time()})
 def render(path):
  before=time.perf_counter();s.render.filepath=str(path);bpy.ops.render.render(write_still=True)
  if not checker.valid_png(path,1080,1920):raise RuntimeError('Invalid PNG '+str(path))
  return time.perf_counter()-before
 for part in parts:
  folder=Path(part['folder']);folder.mkdir(parents=True,exist_ok=True);binding=dict(fingerprint,preset={'engine':'BLENDER_EEVEE','resolution':[1080,1920],'samples':part['samples'],'raytracing':False},fps=30,shot=part['shot'],first=part['first'],last=part['last']);binding_file=folder/'render_configuration.json'
  if binding_file.exists() and json.loads(binding_file.read_text())!=binding:raise RuntimeError('Refusing mixed-input sequence '+str(folder))
  atomic(binding_file,binding);s.eevee.taa_render_samples=part['samples']
  for f in range(part['first'],part['last']+1):
   s.frame_set(f);label_names=cfg['labels'].values()
   if any(not bpy.data.objects[name].hide_render for name in label_names):raise RuntimeError('Editorial overlay unexpectedly visible')
   path=folder/f'{f:04d}.png';mode='render';seconds=0.;signature=None;hold='cutaway' if 427<=f<=514 else 'closing' if 1657<=f<=1800 else None
   if checker.valid_png(path,1080,1920):mode='resume';skipped+=1
   elif (part['shot'],f,part['samples']) in qa:shutil.copy2(qa[(part['shot'],f,part['samples'])],path);mode='qa_exact_inputs';reused+=1
   else:
    if hold and hold not in disabled:
     try:signature=visible_hash()
     except Exception as error:disabled.add(hold);print('STATIC_REUSE_DISABLED',hold,str(error),flush=True)
    anchor=anchors.get(hold)
    proof=bool(anchor and (f-anchor['frame']==1 or f%30==0 or f in [514,1800]))
    if anchor and signature==anchor['signature'] and anchor.get('verified') and not proof:
     shutil.copy2(anchor['path'],path);copied.setdefault(hold,[]).append(f);mode='static_exact_state';reused+=1
    else:
     seconds=render(path);rendered+=1;timings.append(seconds)
     if hold and signature:
      pixels=png_pixels_hash(path)
      if anchor and signature==anchor['signature']:
       if pixels==anchor['pixels']:anchor['verified']=True
       else:
        disabled.add(hold)
        # Never keep provisional held frames if any later pixel proof disagrees.
        for oldframe in copied.get(hold,[]):s.frame_set(oldframe);render(folder/f'{oldframe:04d}.png');rendered+=1;reused-=1
        copied[hold]=[];s.frame_set(f);print('STATIC_PROOF_MISMATCH_RERENDERED',hold,flush=True)
      elif not anchor:anchors[hold]={'frame':f,'path':path,'signature':signature,'pixels':pixels,'verified':False}
   completed+=1;row={'frame':f,'shot':part['shot'],'samples':part['samples'],'mode':mode,'render_seconds':seconds,'path':str(path)};log.write(json.dumps(row)+'\n');log.flush();status(f,part['shot'],mode,seconds);print('FINAL_FRAME',json.dumps(row),flush=True)
  atomic(folder/'complete.json',dict(part,verified_png_count=sum(checker.valid_png(folder/f'{f:04d}.png',1080,1920) for f in range(part['first'],part['last']+1))));print('FINAL_PART_COMPLETE',part['shot'],part['first'],part['last'],flush=True)
 log.close();atomic(REPORT/'status.json',{'status':'render_complete','completed_frames':completed,'total_frames':1800,'rendered_this_run':rendered,'reused_this_run':reused,'resumed_this_run':skipped,'elapsed_seconds':time.time()-start,'disabled_static_holds':list(disabled),'verified_static_holds':{k:{'anchor_frame':v['frame'],'verified':v.get('verified',False),'copied_frames':copied.get(k,[])} for k,v in anchors.items()},'updated_unix':time.time()});print('FINAL_RENDER_COMPLETE',completed,flush=True)
if __name__=='__main__':
 try:main()
 except Exception as error:
  atomic(REPORT/'failure.json',{'error':str(error),'updated_unix':time.time()});raise
