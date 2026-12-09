"""Non-destructive adapter to actual unchanged Task06 API and scene-backed output."""
import bpy,json,importlib.util,hashlib
from pathlib import Path
BASE=Path(__file__).resolve().parents[1];_CACHE={}
def load(name):
 if name not in _CACHE:
  s=importlib.util.spec_from_file_location('ui_'+name,BASE/'scripts'/f'{name}.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m);_CACHE[name]=m
 return _CACHE[name]
def controller():return load('06_animation_controls')
def read_controller_event(frame=None,refresh=True):
 a=controller()
 if refresh:
  scene=bpy.context.scene;old_camera=scene.camera;scene.camera=bpy.data.objects[a.config()['cameras']['hero']]
  try:a.update_measurements()
  finally:scene.camera=old_camera
 s=a.get_processing_state();o=bpy.data.objects[a.config()['event_object']];valid=bool(o['coordinates_valid'] and s['estimate']['valid']);kind=o['input_state'];x=o['touch_x'] if valid else None;y=o['touch_y'] if valid else None
 mapped=load('07_coordinate_adapter').controller_to_ui(x,y);valid=valid and mapped['valid'];ui=[mapped['ui_x'],mapped['ui_y']] if valid else None;hit=load('07_hit_testing').get_icon_at_position(*ui) if valid else None
 return {'frame':int(bpy.context.scene.frame_current if frame is None else frame),'event':kind,'x':x,'y':y,'valid':valid,'detected':bool(o['touch_detected']),'ui':ui,'target':hit,'source':'Task06 TOUCH_OutputEvent + get_processing_state','estimate_valid':bool(s['estimate']['valid'])}
def bake_controller_track(start=1,end=180):
 a=controller();scene=bpy.context.scene;old=scene.frame_current;old_camera=scene.camera;scene.camera=bpy.data.objects[a.config()['cameras']['hero']];events=[]
 # Absolute batch evaluation avoids duplicate frame/depsgraph callback work.
 removed=[]
 for handlers in [bpy.app.handlers.frame_change_post,bpy.app.handlers.depsgraph_update_post]:
  for h in list(handlers):
   if h.__name__.startswith(('_field_fx_','_touch_processing_','_ui_frame_')):removed.append((handlers,h));handlers.remove(h)
 try:
  for frame in range(start,end+1):
   scene.frame_set(frame);bpy.context.view_layer.update();a.update_measurements();events.append(read_controller_event(frame,False))
   if frame%30==0:print('UI_CONTROLLER_CAPTURE',frame,flush=True)
 finally:
  scene.frame_set(old);a.update_measurements();scene.camera=old_camera
  for handlers,h in removed:
   if h not in handlers:handlers.append(h)
 return events
if __name__=='__main__':print(read_controller_event())
