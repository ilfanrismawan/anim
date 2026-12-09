import bpy,json,time,os,sys,importlib.util,cProfile,pstats,io,collections,hashlib
from pathlib import Path
B=Path('D:/Anim');bpy.ops.wm.open_mainfile(filepath=str(B/'scenes/09_final_animation_clean.blend'));s=bpy.context.scene
sp=importlib.util.spec_from_file_location('prod',B/'scripts/09_assemble_scene.py');a=importlib.util.module_from_spec(sp);sp.loader.exec_module(a);a.initialize();cfg=a.config()
def snap():
 mods=collections.Counter();sub=[];gn=[];particles=[]
 for o in s.objects:
  for m in o.modifiers:
   mods[m.type]+=1
   if m.type=='SUBSURF':sub.append({'object':o.name,'modifier':m.name,'viewport':m.levels,'render':m.render_levels,'show_render':m.show_render})
   if m.type=='NODES':gn.append({'object':o.name,'modifier':m.name,'group':m.node_group.name if m.node_group else None,'show_render':m.show_render})
  if o.particle_systems:particles.append(o.name)
 mats=[];vol=[]
 for m in bpy.data.materials:
  if not m.node_tree:continue
  transmission=[]
  for n in m.node_tree.nodes:
   if n.type=='BSDF_PRINCIPLED' and n.inputs.get('Transmission Weight'):transmission.append(float(n.inputs['Transmission Weight'].default_value))
  if any(n.type in ['VOLUME_PRINCIPLED','VOLUME_SCATTER','VOLUME_ABSORPTION'] for n in m.node_tree.nodes):vol.append(m.name)
  if any(v>0 for v in transmission) or any(n.type in ['BSDF_TRANSPARENT','MIX_SHADER'] for n in m.node_tree.nodes):mats.append({'name':m.name,'method':getattr(m,'surface_render_method',None),'transmission':transmission,'nodes':len(m.node_tree.nodes)})
 return {'modifiers':dict(mods),'subdivision':sub,'geometry_nodes':gn,'particles':particles,'transparent_materials':mats,'volume_materials':vol}
r={'blender_version':bpy.app.version_string,'engine':s.render.engine,'cycles_device':s.cycles.device,'resolution':[s.render.resolution_x,s.render.resolution_y],'samples':s.cycles.samples,'cycles':{k:getattr(s.cycles,k,None) for k in ['max_bounces','diffuse_bounces','glossy_bounces','transmission_bounces','transparent_max_bounces','use_denoising','use_adaptive_sampling','adaptive_threshold','use_animated_seed']},'motion_blur':getattr(s.render,'use_motion_blur',None),'cameras':[{'name':o.name,'dof':o.data.dof.use_dof,'fstop':o.data.dof.aperture_fstop} for o in s.objects if o.type=='CAMERA'],'objects':dict(collections.Counter(o.type for o in s.objects)),'viewlayer_objects':len(bpy.context.view_layer.objects),'compositor':None,'features':snap(),'frames':{},'source_scene_sha256':hashlib.sha256((B/'scenes/09_final_animation_clean.blend').read_bytes()).hexdigest()}
try:r['devices']=[(d.name,d.type) for typ in ['CPU','CUDA','HIP','ONEAPI'] for d in bpy.context.preferences.addons['cycles'].preferences.get_devices_for_type(typ)]
except Exception as e:r['device_probe_error']=str(e)
tree=getattr(s,'compositing_node_group',None)
if tree:r['compositor']=[n.bl_idname for n in tree.nodes]
for f in [163,435,688,937,1149,1269,1686]:
 t=time.perf_counter();s.frame_set(f);elapsed=time.perf_counter()-t;active=[o for o in bpy.context.view_layer.objects if o.type in ['MESH','CURVE','FONT'] and not o.hide_render and not o.hide_viewport];r['frames'][str(f)]={'frame_set_seconds':elapsed,'active_objects':dict(collections.Counter(o.type for o in active))}
 profiler=cProfile.Profile();profiler.enable();a.evaluate_frame(f);profiler.disable();out=io.StringIO();pstats.Stats(profiler,stream=out).sort_stats('cumtime').print_stats(22);(B/f'reports/optimization_profile_{f}.txt').write_text(out.getvalue())
 (B/'reports/render_performance_audit.json').write_text(json.dumps(r,indent=2));print('AUDIT_FRAME',f,round(elapsed,3),len(active),flush=True)
(B/'reports/render_performance_audit.json').write_text(json.dumps(r,indent=2));print('PERFORMANCE_AUDIT_DONE',flush=True)
