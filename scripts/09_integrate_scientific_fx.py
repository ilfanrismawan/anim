"""Actual Task05 -> Task06 chain. Never synthesizes electrode measurements/XY."""
import bpy,json,importlib.util
from pathlib import Path
BASE=Path(__file__).resolve().parents[1];_API=None
def api():
 global _API
 if _API is None:
  s=importlib.util.spec_from_file_location('prod_sensor06',BASE/'scripts/06_animation_controls.py');_API=importlib.util.module_from_spec(s);s.loader.exec_module(_API)
 return _API
def update_scientific(frame,stage=6,field_visible=False,update_geometry=True):
 a=api();c=a.control();r=json.loads(bpy.data.objects['ANIM_MasterRoot']['production_spec']);f=a.adapter().field_api();fc=f.control();fc['tracking_mode']='FOLLOW_FINGER';fc['field_visibility']=1. if field_visible else 0.;fc['show_captions']=False;fc['show_coupling_indicator']=False;fc['show_sensor_heatmap']=True;fc['field_line_thickness']=r['screen_width']*.0015;fc['field_height_exaggeration']=1.25;fc.update_tag();state=f.get_field_state();nodes=a.config()['nodes'];nearest=min(nodes,key=lambda n:(n['local_coordinate'][0]-state['touch_local'][0])**2+(n['local_coordinate'][1]-state['touch_local'][1])**2);c['selected_tx_channel']=nearest['tx_index'];c['selected_rx_channel']=nearest['rx_index'];c['tracking_mode']='FROM_SENSOR';c['processing_stage']=stage;c['event_window_start']=r['touch_begin'];c['event_window_end']=r['touch_end']-1;c['show_annotations']=False;c['matrix_visibility']=1.;c['coordinate_visibility']=1.;c['signal_progress']=((frame-r['storyboard']['shots'][4]['start'])%60)/59 if frame>=r['storyboard']['shots'][4]['start'] else 0.
 if field_visible and update_geometry:f.update_field()
 # Task06's own generated HUD stays on its source preview camera while sampling.
 s=bpy.context.scene;old=s.camera;s.camera=bpy.data.objects[a.config()['cameras']['hero']]
 try:state=a.update_measurements() if update_geometry else a.get_processing_state()
 finally:s.camera=old
 return state
if __name__=='__main__':print(update_scientific(bpy.context.scene.frame_current)['estimate'])
