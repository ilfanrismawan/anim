"""Bake actual Task06 events for the unchanged Task07 gesture/replay implementation."""
import bpy,json,importlib.util
from pathlib import Path
BASE=Path(__file__).resolve().parents[1];_UI=None
def ui():
 global _UI
 if _UI is None:
  s=importlib.util.spec_from_file_location('prod_ui07',BASE/'scripts/07_animation_controls.py');_UI=importlib.util.module_from_spec(s);s.loader.exec_module(_UI)
 return _UI
def load(n):
 s=importlib.util.spec_from_file_location('prod_'+n,BASE/'scripts'/f'{n}.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def bake_events():
 cfg=json.loads(bpy.data.objects['ANIM_MasterRoot']['production_spec']);obj=load('09_animate_objects');science=load('09_integrate_scientific_fx');coord=load('07_coordinate_adapter');hit=load('07_hit_testing');scene=bpy.context.scene;events=[]
 for frame in range(cfg['touch_begin']-2,cfg['touch_end']+3):
  scene.frame_set(frame);obj.apply_hand(frame);state=science.update_scientific(frame,6,False,True);e=state['event'];m=coord.controller_to_ui(e['touch_x'],e['touch_y']);valid=bool(e['coordinates_valid'] and state['estimate']['valid'] and m['valid']);xy=[m['ui_x'],m['ui_y']] if valid else None;target=hit.get_icon_at_position(*xy) if valid else None;events.append({'frame':frame,'event':e['input_state'],'x':e['touch_x'],'y':e['touch_y'],'valid':valid,'detected':e['touch_detected'],'ui':xy,'target':target,'source':'Task06 TOUCH_OutputEvent + get_processing_state','estimate_valid':state['estimate']['valid']})
 a=ui();a.control()['show_annotations']=False;a.set_track(events,'FROM_CONTROLLER',[]);assert next(e for e in events if e['event']=='TOUCH_BEGIN')['target']==0;assert next(e for e in events if e['event']=='TOUCH_END')['target']==0;assert a.get_ui_state(cfg['touch_end']+60)['app_id']==0;(BASE/'reports/09_controller_event_track.json').write_text(json.dumps(events,indent=2));return events
def update_ui(frame):return ui().update_ui()
if __name__=='__main__':print(bake_events())
