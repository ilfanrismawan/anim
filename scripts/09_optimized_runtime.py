"""Non-destructive performance adapter; source scripts and source assets are unchanged."""
import bpy,json,importlib.util,time,math,sys
from pathlib import Path
from mathutils import Vector
BASE=Path(__file__).resolve().parents[1];_SOURCE=None;_BUSY=False
PRESETS={'DRAFT':(360,640,16),'PREVIEW':(540,960,32),'FINAL':(1080,1920,32)}
def source():
 global _SOURCE
 if _SOURCE is None:
  sp=importlib.util.spec_from_file_location('optimized_source09',BASE/'scripts/09_assemble_scene.py');_SOURCE=importlib.util.module_from_spec(sp);sp.loader.exec_module(_SOURCE)
  # These metadata functions are read-only; avoid decoding the same large JSON repeatedly.
  cfg=_SOURCE.config();_SOURCE.config=lambda:cfg
  objects=_SOURCE.load('09_animate_objects');objects.config=lambda:cfg
  ui=_SOURCE.load('09_integrate_ui').ui();ui_spec=ui.config();ui.config=lambda:ui_spec
  controller=_SOURCE.load('09_integrate_scientific_fx').api();adapter=controller.adapter();controller_spec=adapter.config();adapter.config=lambda:controller_spec
  field=adapter.field_api();field_spec=field.config();field.config=lambda:field_spec
  grid=field.load_electrode_api();grid_spec=grid.config();grid.config=lambda:grid_spec
 return _SOURCE

def eevee_engine():
 try:bpy.context.scene.render.engine='OPT_PROBE'
 except TypeError as e:
  import re
  return next(n for n in re.findall(r"'([^']+)'",str(e)) if 'EEVEE' in n)

def apply_preset(name='FINAL',samples=None):
 s=bpy.context.scene;w,h,count=PRESETS[name];s.render.engine=eevee_engine();s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100;s.render.fps=30;s.eevee.taa_render_samples=samples or count;s.eevee.use_raytracing=False;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.compression=40;s.render.use_sequencer=False;s.render.use_motion_blur=False;s.render.use_simplify=True;s.render.simplify_subdivision_render=1
 return {'preset':name,'resolution':[w,h],'samples':s.eevee.taa_render_samples,'raytracing':False}

def simplify_materials(ui_depth_fix=True):
 """Local copies only; transmission-free thin-glass preview approximation.
 UI DITHERED writes depth unlike BLENDED, resolving origin-sorted screen occlusion.
 Existing UI alpha/footprint-mask and all controller drivers remain in use.
 """
 swaps={};details=[]
 for material in list(bpy.data.materials):
  if material.name.startswith('OPT_') or not material.node_tree:continue
  is_ui=material.name.startswith('MAT_UI_');glass=[]
  for node in material.node_tree.nodes:
   if node.type=='BSDF_PRINCIPLED' and node.inputs.get('Transmission Weight') and node.inputs['Transmission Weight'].default_value>.5:glass.append(node.name)
  if not glass and not is_ui:continue
  material.use_fake_user=True
  local=material.copy();local.name='OPT_'+material.name
  if is_ui and ui_depth_fix:local.surface_render_method='DITHERED'
  if hasattr(local,'use_transparent_shadow'):local.use_transparent_shadow=False
  for name in glass:
   p=local.node_tree.nodes[name];p.inputs['Transmission Weight'].default_value=0.;p.inputs['Roughness'].default_value=max(.15,p.inputs['Roughness'].default_value)
  if glass:
   for node in local.node_tree.nodes:
    if node.type=='MIX_SHADER':
     path=node.inputs[0].path_from_id('default_value');anim=local.node_tree.animation_data;driver=next((d for d in anim.drivers if d.data_path==path),None) if anim else None
     if driver:driver.driver.expression='('+driver.driver.expression+')*0.28'
     elif not node.inputs[0].is_linked:node.inputs[0].default_value*=.28
   local.surface_render_method='BLENDED'
  swaps[material.name]=local;details.append({'source':material.name,'local_copy':local.name,'ui_depth_fix':is_ui,'thin_glass':bool(glass)})
 # Appended production datablocks are local to this new file; only material slots change.
 for mesh in bpy.data.meshes:
  for i,material in enumerate(mesh.materials):
   if material and material.name in swaps:mesh.materials[i]=swaps[material.name]
 for curve in bpy.data.curves:
  for i,material in enumerate(curve.materials):
   if material and material.name in swaps:curve.materials[i]=swaps[material.name]
 bpy.context.scene['optimized_material_adapters']=json.dumps(details);return details

def evaluate_frame(frame=None):
 global _BUSY
 if _BUSY:return
 _BUSY=True
 try:
  # Preserve the production dependency order: driver-controlled cover geometry must
  # update before its old shot collection is excluded. Early exclusion was rejected
  # because it left stale glass transforms in the sensor estimator.
  a=source();s=bpy.context.scene;f=int(s.frame_current if frame is None else frame)
  result=a.evaluate_frame(f);cfg=a.config();idx=result['trajectory']['shot']-1
  cam=s.camera;target=bpy.data.objects[cfg['shot_targets'][idx]].matrix_world.translation
  distance=(cam.matrix_world.translation-target).length
  cam.data.clip_start=max(.01,min(1.,distance*.1))
  return result
 finally:_BUSY=False

def _optimized_frame_handler(scene,*args):
 if scene.get('production09'):evaluate_frame(scene.frame_current)
def initialize():
 for hs in [bpy.app.handlers.frame_change_post,bpy.app.handlers.depsgraph_update_post,bpy.app.handlers.render_pre]:
  for h in list(hs):
   if h.__name__.startswith(('_production_','_optimized_','_cinematic_','_field_fx_','_touch_processing_','_ui_frame_')):hs.remove(h)
 bpy.app.handlers.frame_change_post.append(_optimized_frame_handler);return evaluate_frame()
if __name__=='__main__':print('OPTIMIZED_INITIALIZED',initialize())
