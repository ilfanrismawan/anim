"""Task07 scene API. UI state is pure replay of the persisted input track.
Run initialize() after reopening. Controller baking captures real Task06 events.
Manual test inputs are explicitly tagged and blocked in FROM_CONTROLLER mode.
"""
import bpy,json,importlib.util,math
from pathlib import Path
BASE=Path(__file__).resolve().parents[1];_CACHE={};_BUSY=False

def load(name):
 if name not in _CACHE:
  s=importlib.util.spec_from_file_location('ui_api_'+name,BASE/'scripts'/f'{name}.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m);_CACHE[name]=m
 return _CACHE[name]
def root():return next(o for o in bpy.data.objects if o.get('touch_response_ui_asset',False))
def config():return json.loads(root()['ui_spec'])
def control():return bpy.data.objects[config()['control_object']]
def track():return json.loads(root()['event_track'])
def commands():return json.loads(root()['command_track'])
def settings():return {k:control()[k] for k in ['tap_movement_threshold','tap_duration_threshold','press_animation_duration','release_animation_duration','open_animation_duration','close_animation_duration']}
def set_track(events,source='MANUAL',ui_commands=()):
 if source=='FROM_CONTROLLER' and any(e.get('source')!='Task06 TOUCH_OutputEvent + get_processing_state' for e in events):raise ValueError('Integrated input must be captured from the actual Task06 adapter')
 c=control();c['interaction_mode']=source;root()['event_track']=json.dumps(events);root()['command_track']=json.dumps(list(ui_commands));return update_ui()
def get_icon_at_position(x,y):return load('07_hit_testing').get_icon_at_position(x,y)
def get_ui_state(frame=None):return load('07_ui_state_machine').evaluate(track(),bpy.context.scene.frame_current if frame is None else frame,settings(),commands())
def _opacity(ob,a):ob.color=(*ob.color[:3],max(0.,min(1.,a)));ob.hide_render=a<=1e-5;ob.hide_viewport=a<=1e-5

def update_ui(*args):
 global _BUSY
 if _BUSY:return
 _BUSY=True
 try:
  cfg=config();c=control();s=get_ui_state();vis=max(0.,min(1.,c['ui_visibility']));p=s['press_progress']*c['touch_feedback'];op=s['open_progress'];sel=s['selected_icon'];app=s['app_id'];r=root()
  for key in ['selected_icon','press_progress','open_progress','close_progress']:c[key]=s[key]
  c['interaction_state']=s['state'];c['tap_eligible']=s['tap_eligible']
  for name in cfg['home_objects']:_opacity(bpy.data.objects[name],vis if name==cfg['home_objects'][0] else vis*(1-op))
  for icon in cfg['icons']:
   ob=bpy.data.objects[icon['object']];scale=1-.06*p if icon['id']==sel else 1.;ob.scale=(scale,scale,1);ob['pressed']=bool(icon['id']==sel and p>0);ob['press_amount']=p if icon['id']==sel else 0.;ob['hover_debug']=bool(c['show_debug'] and icon['id']==sel)
   for o in ob.children_recursive:_opacity(o,vis*(1-op)*(1-.12*p if icon['id']==sel else 1.))
  panel=bpy.data.objects[cfg['app_root']];chosen=next((i for i in cfg['icons'] if i['id']==app),None)
  panel.location=(0,0,cfg['app_z']);panel.scale=(1,1,1)
  if chosen:
   x,y=chosen['position'];panel.location=(x*(1-op),y*(1-op),cfg['app_z']);panel.scale=(chosen['visual_size']/cfg['width']*(1-op)+op,chosen['visual_size']/cfg['height']*(1-op)+op,1.)
  for icon in cfg['icons']:
   for name in icon['app_objects']:_opacity(bpy.data.objects[name],vis*min(1,op*5) if icon['id']==app else 0.)
  ripple=bpy.data.objects[cfg['ripple']];ripple.hide_render=True;ripple.hide_viewport=True
  if chosen is None and sel>=0 and p>0:
   icon=cfg['icons'][sel];ripple.location=(*icon['position'],cfg['feedback_z']);ripple.scale=(1+.08*(1-p),1+.08*(1-p),1);_opacity(ripple,vis*p*.18)
  debug=bpy.data.objects[cfg['debug']];debug.data.body=s['state']+' | '+s['cancel_reason'];debug.hide_render=True;debug.hide_viewport=not c['show_debug']
  c['touch_x']=.5;c['touch_y']=.5
  if s['touch_position']:
   x,y=s['touch_position'];c['touch_x']=x/cfg['width']+.5;c['touch_y']=y/cfg['height']+.5
  hud=bpy.data.objects[cfg['hud']];cam=bpy.context.scene.camera
  if cam:
   hud.parent=cam;hud.location=(-cam.data.ortho_scale*9/16*.43,cam.data.ortho_scale*.46,-.02);hud.rotation_euler=(0,0,0);hud.data.size=cam.data.ortho_scale*.016;hud.data.body='LUMA / FICTIONAL INTERFACE\n'+s['state'].replace('_',' ')+'  |  '+('CONTROLLER TRACK' if c['interaction_mode']=='FROM_CONTROLLER' else 'MANUAL TEST');hud.hide_render=not c['show_annotations'] or cam.name=='CAM_UI_Macro'
  return s
 finally:_BUSY=False

def set_interaction_mode(mode):
 if mode not in ['MANUAL','FROM_CONTROLLER']:raise ValueError(mode)
 control()['interaction_mode']=mode;root()['event_track']='[]';root()['command_track']='[]';return update_ui()
def receive_touch_event(event,x,y):
 if control()['interaction_mode']!='MANUAL':raise RuntimeError('Manual input blocked in integrated mode; capture actual controller events')
 if event not in ['NO_TOUCH','TOUCH_BEGIN','TOUCH_MOVE','TOUCH_END']:raise ValueError(event)
 a=load('07_coordinate_adapter').controller_to_ui(x,y);valid=a['valid'] and event!='NO_TOUCH';ui=[a['ui_x'],a['ui_y']] if valid else None;frame=bpy.context.scene.frame_current;e={'frame':frame,'event':event,'x':x,'y':y,'valid':valid,'ui':ui,'target':get_icon_at_position(*ui) if valid else None,'source':'EXPLICIT_MANUAL_TEST'}
 ev=[r for r in track() if r['frame']!=frame];ev.append(e);root()['event_track']=json.dumps(sorted(ev,key=lambda r:r['frame']));return update_ui()
def capture_controller_event():
 if control()['interaction_mode']!='FROM_CONTROLLER':raise RuntimeError('Set FROM_CONTROLLER first')
 e=load('07_controller_adapter').read_controller_event();ev=[r for r in track() if r['frame']!=e['frame']];ev.append(e);root()['event_track']=json.dumps(sorted(ev,key=lambda r:r['frame']));return update_ui()
def bake_controller_events(start=1,end=180):return set_track(load('07_controller_adapter').bake_controller_track(start,end),'FROM_CONTROLLER',commands())
def _icon(id):
 if type(id)!=int or not 0<=id<len(config()['icons']):raise ValueError(id)
 return config()['icons'][id]
def press_icon(icon_id):
 i=_icon(icon_id);return receive_touch_event('TOUCH_BEGIN',i['normalized'][0],i['normalized'][1])
def release_icon(icon_id):
 i=_icon(icon_id);return receive_touch_event('TOUCH_END',i['normalized'][0],i['normalized'][1])
def cancel_touch():return receive_touch_event('NO_TOUCH',None,None)
def open_app(icon_id):
 _icon(icon_id);s=get_ui_state()
 if s['app_id']!=icon_id or s['release_frame'] is None:raise RuntimeError('A valid completed tap is required before opening')
 return update_ui()
def close_app():
 s=get_ui_state()
 if s['app_id']<0:return update_ui()
 cmd=commands();cmd.append({'frame':bpy.context.scene.frame_current,'command':'CLOSE_APP','source':'explicit UI close command'});root()['command_track']=json.dumps(cmd);return update_ui()
def reset_ui_state():root()['event_track']='[]';root()['command_track']='[]';return update_ui()
def _ui_frame_handler(scene,*args):
 if any(o.get('touch_response_ui_asset') for o in bpy.data.objects):update_ui()
def initialize():
 for h in list(bpy.app.handlers.frame_change_post):
  if h.__name__=='_ui_frame_handler':bpy.app.handlers.frame_change_post.remove(h)
 bpy.app.handlers.frame_change_post.append(_ui_frame_handler);return update_ui()
def render_test_animation():
 initialize();scene=bpy.context.scene;folder=BASE/'_build/ui_animation_frames';folder.mkdir(parents=True,exist_ok=True);scene.render.resolution_x=360;scene.render.resolution_y=640;scene.render.resolution_percentage=100
 if hasattr(scene,'eevee'):scene.eevee.taa_render_samples=8
 for frame in range(1,181):
  scene.frame_set(frame);update_ui();bpy.context.view_layer.update();scene.render.filepath=str(folder/f'{frame:04d}.png');bpy.ops.render.render(write_still=True)
  if frame%15==0:print('UI_FRAME',frame,flush=True)
 return str(folder)
if __name__=='__main__':
 import sys
 print('UI_INITIALIZED',initialize())
 if '--render-animation' in sys.argv:render_test_animation()
