"""Shot-specific presentation adapter; all source scientific/UI evaluation stays unchanged."""
import bpy,importlib.util
from pathlib import Path
B=Path(__file__).resolve().parents[1];_OLD=None;_BUSY=False
FIELD_RADIUS_MULTIPLIER=1.6;FIELD_EMISSION_MULTIPLIER=1.5

def old():
 global _OLD
 if _OLD is None:
  sp=importlib.util.spec_from_file_location('qa10_original_runtime',B/'scripts/09_optimized_runtime.py');_OLD=importlib.util.module_from_spec(sp);sp.loader.exec_module(_OLD)
 return _OLD

def source():return old().source()
def apply_preset(name='FINAL',samples=None):return old().apply_preset(name,samples)
def prepare():
 field=source().load('09_integrate_scientific_fx').api().adapter().field_api();cfg=field.config()
 for key in ['baseline_object','dimmed_object']:
  obj=bpy.data.objects[cfg[key]];material=obj.data.materials[0]
  if material.name.startswith('QA10_'):continue
  material.use_fake_user=True;name='QA10_'+material.name;local=bpy.data.materials.get(name)
  if local is None:local=material.copy();local.name=name;local.use_fake_user=True
  obj.data.materials[0]=local

def evaluate_frame(frame=None):
 global _BUSY
 if _BUSY:return
 _BUSY=True
 try:
  result=old().evaluate_frame(frame)
  if result['trajectory']['shot']==4:
   api=source().load('09_integrate_scientific_fx').api().adapter().field_api();cfg=api.config();control=api.control();clean=api.get_field_state()['visualization_mode']==0
   radius=max(1e-6,control['field_line_thickness'])*(.75 if clean else 1.)*FIELD_RADIUS_MULTIPLIER
   for key in ['baseline_object','dimmed_object']:
    obj=bpy.data.objects[cfg[key]];obj.data.bevel_depth=radius
    p=next(n for n in obj.data.materials[0].node_tree.nodes if n.type=='BSDF_PRINCIPLED');p.inputs['Emission Strength'].default_value=(.65 if clean else 1.1)*FIELD_EMISSION_MULTIPLIER
  return result
 finally:_BUSY=False

def _temporalqa_frame_handler(scene,*args):
 if scene.get('production09'):evaluate_frame(scene.frame_current)
def initialize():
 old().initialize()
 for handlers in [bpy.app.handlers.frame_change_post,bpy.app.handlers.depsgraph_update_post,bpy.app.handlers.render_pre]:
  for h in list(handlers):
   if h.__name__.startswith(('_optimized_','_temporalqa_')):handlers.remove(h)
 prepare();bpy.app.handlers.frame_change_post.append(_temporalqa_frame_handler);return evaluate_frame()
if __name__=='__main__':initialize();print('TEMPORAL_QA_RUNTIME_INITIALIZED')
