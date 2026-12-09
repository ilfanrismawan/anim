"""Task 06 adapter: reads Task 05 and the existing Task 04 node mapping, unchanged."""
import bpy,json,importlib.util,types
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
_CACHE={}
def load_module(name):
 if name not in _CACHE:
  path=BASE/'scripts'/f'{name}.py'
  if path.exists():
   spec=importlib.util.spec_from_file_location('controller_'+name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
  else:
   m=types.ModuleType(name);m.__file__=str(path);exec(bpy.data.texts[name+'.py'].as_string(),m.__dict__)
  _CACHE[name]=m
 return _CACHE[name]
def field_api():return load_module('05_field_controls')
def root():return next(o for o in bpy.data.objects if o.get('touch_controller_asset',False))
def config():return json.loads(root()['controller_spec'])
def control():return bpy.data.objects[config()['control_object']]
def source_bindings():
 f=field_api();assert callable(f.get_field_state) and callable(f.set_tracking_mode);fc=f.config();g=f.load_electrode_api();gc=g.config()
 return f,fc,g,gc

def get_sensor_response_matrix(_depsgraph=None):
 f,fc,g,gc=source_bindings();s=f.get_field_state(_depsgraph);c=control();gain=max(0.,min(1.,c['measurement_response']));records=[];matrix=[[0. for _ in range(gc['rx_count'])] for _ in range(gc['tx_count'])]
 for node in gc['nodes']:
  response=max(0.,min(1.,s['node_weights'][node['id']]*s['sensor_response_gain']*gain));delta=.65*response
  record={**node,'response':response,'baseline':1.,'current':1.-delta,'change':delta};records.append(record);matrix[node['tx_index']][node['rx_index']]=delta
 return {'shape':[gc['tx_count'],gc['rx_count']],'matrix_tx_major':matrix,'records':records,'source_state':s,'width':gc['width'],'height':gc['height'],'acquisition':'conceptual completed-scan buffer; selected TX/RX slot shown separately'}

def update_response_visualization():
 c=control();c['response_visualization_enabled']=True;return load_module('06_animation_controls').update_measurements()
def reset_response_visualization():
 c=control();c['response_visualization_enabled']=False;return load_module('06_animation_controls').update_measurements()
