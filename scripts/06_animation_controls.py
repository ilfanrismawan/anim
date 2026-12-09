"""Actual Task 06 scene controls. Explicit initialization after reopening is required.
Numeric controls are keyframeable; frame evaluation is absolute and order-independent.
Manual inputs delegate to Task 05 rather than implementing another proximity model.
"""
import bpy,json,math,importlib.util
from pathlib import Path
from mathutils import Vector,Matrix
from bpy.app.handlers import persistent
BASE=Path(__file__).resolve().parents[1]
_ADAPTER=None
_BUSY=False
STAGES=['REFERENCE SAMPLING','TX EXCITATION','RX ACQUISITION','BASELINE COMPARISON','RESPONSE MATRIX','POSITION ESTIMATION','OUTPUT EVENT']
def adapter():
 global _ADAPTER
 if _ADAPTER is None:
  s=importlib.util.spec_from_file_location('controller_adapter',BASE/'scripts/06_sensor_adapter.py');_ADAPTER=importlib.util.module_from_spec(s);s.loader.exec_module(_ADAPTER)
 return _ADAPTER

def root():return adapter().root()
def config():return adapter().config()
def control():return adapter().control()
def _clip(x):return max(0.,min(1.,float(x)))
def _different(o,key,value):
 old=o.get(key)
 if old!=value:o[key]=value

def _calculate(sync_manual=False):
 a=adapter();c=control();f=a.field_api()
 if sync_manual and c['tracking_mode']=='MANUAL':
  cfg=config();fc=f.control();fc['touch_strength']=_clip(c['manual_touch_strength']);f.set_finger_position((c['manual_touch_x']-.5)*cfg['width'],(c['manual_touch_y']-.5)*cfg['height'],max(0.,c['manual_distance']))
 data=a.get_sensor_response_matrix();cfg=config();proc=a.load_module('06_signal_processing');estimate=proc.weighted_centroid(data['records'],cfg['width'],cfg['height'],c['minimum_node_change'],c['minimum_total_change'])
 if not data['source_state']['valid_active_region']:estimate['valid']=False
 tx=int(c['selected_tx_channel']);rx=int(c['selected_rx_channel'])
 if not 0<=tx<cfg['tx_count'] or not 0<=rx<cfg['rx_count']:raise IndexError('Selected TX/RX channel is outside the existing sensor matrix')
 selected=next(r for r in data['records'] if r['tx_index']==tx and r['rx_index']==rx);frame=bpy.context.scene.frame_current;stage=max(0,min(6,int(c['processing_stage'])));event=proc.preview_event(frame,stage,estimate,int(c['event_window_start']),int(c['event_window_end']))
 return {'processing_stage':stage,'stage_label':STAGES[stage],'selected_tx_channel':tx,'selected_rx_channel':rx,'matrix':data,'selected_measurement':selected,'estimate':estimate,'event':event,'frame':frame,'tracking_mode':c['tracking_mode'],'signal_progress':_clip(c['signal_progress']+c['Signal_Pulse_Progress'])}

def get_processing_state():return _calculate(False)
def _curve_points(ob,points):
 s=ob.data.splines[0]
 for p,co in zip(s.points,points):p.co=(*co,1)

def _flex_path(source,target,rank,height):
 # A smooth fan with a distinct routing height for TX and RX.
 mid=(source+target)*.5;mid.z=max(source.z,target.z)+height+rank*.0006
 return source,mid,target

def _set_bezier3(ob,points):
 s=ob.data.splines[0]
 for k,(bp,co) in enumerate(zip(s.bezier_points,points)):
  bp.co=co;bp.handle_left_type='AUTO';bp.handle_right_type='AUTO'

def _alpha(ob,value):
 ob.color=(ob.color[0],ob.color[1],ob.color[2],_clip(value));ob.hide_render=value<=1e-6

def _hud(cam,state):
 cfg=config();c=control();is_diag=cam and cam.name==cfg['cameras']['matrix']
 for name in cfg['hud_objects']:bpy.data.objects[name].hide_render=is_diag or not c['show_annotations']
 if cam is None or is_diag:return
 W=cam.data.ortho_scale*(9/16);H=cam.data.ortho_scale;depth=.01
 for name in cfg['hud_objects']:
  o=bpy.data.objects[name];o.parent=cam;o.rotation_euler=(0,0,0)
 title=bpy.data.objects[cfg['hud_title']];sub=bpy.data.objects[cfg['hud_subtitle']];value=bpy.data.objects[cfg['hud_value']]
 title.data.body='CONCEPTUAL TOUCH CONTROLLER' if cam.name in [cfg['cameras']['hero'],cfg['cameras']['macro']] else 'CONCEPTUAL POSITION ESTIMATION' if cam.name==cfg['cameras']['coordinate'] else 'SENSOR / CONTROLLER CONNECTION'
 sub.data.body='Generic package | fictional marking' if cam.name in [cfg['cameras']['hero'],cfg['cameras']['macro']] else f"TX{state['selected_tx_channel']:02d} / RX{state['selected_rx_channel']:02d} | timing window visualization"
 e=state['estimate'];value.data.body=f"X {e['x_normalized']:.3f}   Y {e['y_normalized']:.3f}   |   {state['event']['input_state']}" if e['valid'] else 'NORMALIZED SCAN BUFFER | NO TOUCH'
 for o,textsize,y in [(title,.025,.457),(sub,.014,.416),(value,.015,-.464)]:o.data.size=H*textsize;o.location=(-W*.44,H*y,-depth)
 panel=bpy.data.objects[cfg['hud_panel']];panel.location=(0,0,-depth-.0001)
 coords=[(-W/2,H*.391,0),(W/2,H*.391,0),(W/2,H*.5,0),(-W/2,H*.5,0),(-W/2,-H*.5,0),(W/2,-H*.5,0),(W/2,-H*.434,0),(-W/2,-H*.434,0)]
 for v,co in zip(panel.data.vertices,coords):v.co=co
 panel.data.update()

def update_measurements(*_,sync_manual=True):
 global _BUSY
 if _BUSY:return None
 _BUSY=True
 try:
  cfg=config();c=control();s=_calculate(sync_manual);a=adapter();f=a.field_api();stage=s['processing_stage'];vis=_clip(c['signal_visibility']);tx=s['selected_tx_channel'];rx=s['selected_rx_channel'];p=s['signal_progress'];inv=root().matrix_world.inverted();dg=bpy.context.evaluated_depsgraph_get()
  # Actual channel references; a selected timing slot is emphasized, not simultaneous RX acquisition.
  ec=bpy.data.objects[cfg['electrode_control']];ec_changed=False
  for fam,count,chosen,gain in [('tx',cfg['tx_count'],tx,c['tx_excitation']),('rx',cfg['rx_count'],rx,c['rx_measurement'])]:
   for i in range(count):
    key=f'{fam}_{i:02d}_highlight';value=max(cfg['source_channel_highlights'][key],vis*_clip(gain) if i==chosen else 0.)
    if abs(ec[key]-value)>1e-6:ec[key]=value;ec_changed=True
  if ec_changed:ec.update_tag()
  selected_paths={}
  for path in cfg['paths']:
   ob=bpy.data.objects[path['object']];source=inv@bpy.data.objects[path['source_port']].evaluated_get(dg).matrix_world.translation;target=Vector(path['connector_local']);height=cfg['board_width']*(.18 if path['family']=='TX' else .28)
   points=_flex_path(source,target,path['index'],height)
   if path['family']=='TX':points=tuple(reversed(points))
   _set_bezier3(ob,points);chosen=path['index']==(tx if path['family']=='TX' else rx);gain=_clip(c['TX_Path_Visibility'] if path['family']=='TX' else c['RX_Path_Visibility']);_alpha(ob,vis*gain*(.8 if chosen else c['inactive_path_opacity']))
   if chosen:selected_paths[path['family']]=points
  for family in ['TX','RX']:
   pulse=bpy.data.objects[cfg['pulse_objects'][family]];_set_bezier3(pulse,selected_paths[family]);pulse.data.bevel_factor_start=max(0.,p-.13);pulse.data.bevel_factor_end=p;_alpha(pulse,vis*_clip(c['TX_Path_Visibility'] if family=='TX' else c['RX_Path_Visibility']))
  # Normalized illustrative TX and RX windows, both tied to the selected real channel pair.
  for name,amplitude,phase in [(cfg['wave_tx'],_clip(c['tx_excitation']),p+c['tx_signal_progress']),(cfg['wave_rx'],s['selected_measurement']['current']*_clip(c['rx_measurement']),p+c['rx_signal_progress']),(cfg['wave_baseline'],1.,p+c['rx_signal_progress'])]:
   ob=bpy.data.objects[name];points=[]
   for i in range(97):
    u=i/96;envelope=math.sin(math.pi*u)**.35;points.append(((u-.5)*cfg['wave_width'],math.sin(math.tau*(3*u-phase))*cfg['wave_height']*amplitude*envelope,cfg['wave_height']*(.05 if name==cfg['wave_rx'] else .02)))
   _curve_points(ob,points)
  _alpha(bpy.data.objects[cfg['wave_tx']],vis*c['tx_excitation_visibility']);_alpha(bpy.data.objects[cfg['wave_rx']],vis*c['rx_measurement_visibility']);_alpha(bpy.data.objects[cfg['wave_baseline']],vis*c['rx_measurement_visibility']*.55)
  for key in ['baseline','current','change']:
   value=s['selected_measurement'][key];bpy.data.objects[cfg['bars'][key]['fill']].scale.x=value;bpy.data.objects[cfg['bars'][key]['value']].data.body=f'{value:.3f}'
   _alpha(bpy.data.objects[cfg['bars'][key]['fill']],_clip(c['baseline_comparison']))
  # One batched visualization mesh; no source sensor nodes or electrode geometry are copied.
  mesh=bpy.data.objects[cfg['matrix_object']].data;attr=mesh.attributes['response_value'];enabled=c['response_visualization_enabled'];alpha=_clip(c['matrix_visibility']) if enabled else 0.
  for k,record in enumerate(s['matrix']['records']):
   value=record['change'] if enabled else 0.
   for j in range(8):attr.data[k*8+j].value=value*alpha
   for j in range(4,8):mesh.vertices[k*8+j].co.z=cfg['matrix_base_z']+cfg['matrix_height_gain']*value*alpha
  mesh.update()
  # Canonical marker: root-local compensation keeps it aligned to the source glass.
  estimate=s['estimate'];marker=bpy.data.objects[cfg['position_marker']];show=bool(estimate['valid'] and c['coordinate_visibility']>0 and stage>=5)
  marker.hide_render=not show;marker.hide_viewport=not show
  if estimate['valid']:
   R,origin,normal,gz,scale=f.glass_frame();marker.matrix_world=R@Matrix.Translation((estimate['x_local'],estimate['y_local'],gz+cfg['marker_clearance']))
  diag_marker=bpy.data.objects[cfg['matrix_marker']];diag_marker.hide_render=not show;diag_marker.hide_viewport=not show
  if estimate['valid']:
   xx=(estimate['x_local']-cfg['node_bounds'][0])/(cfg['node_bounds'][1]-cfg['node_bounds'][0]);yy=(estimate['y_local']-cfg['node_bounds'][2])/(cfg['node_bounds'][3]-cfg['node_bounds'][2]);diag_marker.location=(cfg['matrix_x0']+xx*(cfg['matrix_width']-cfg['matrix_width']/cfg['tx_count']),cfg['matrix_y0']+yy*(cfg['matrix_height']-cfg['matrix_height']/cfg['rx_count']),cfg['matrix_base_z']+cfg['matrix_height_gain']*.7)
  # Scene-backed output event and normalized readouts.
  event=bpy.data.objects[cfg['event_object']]
  for key,value in [('touch_detected',s['event']['touch_detected']),('touch_x',s['event']['touch_x'] if s['event']['touch_x'] is not None else 0.),('touch_y',s['event']['touch_y'] if s['event']['touch_y'] is not None else 0.),('input_state',s['event']['input_state']),('coordinates_valid',s['event']['coordinates_valid'])]:_different(event,key,value)
  bpy.data.objects[cfg['stage_text']].data.body=f"{stage}/6  {s['stage_label']}"
  bpy.data.objects[cfg['selection_text']].data.body=f"TX{tx:02d} / RX{rx:02d}  |  NORMALIZED WINDOW"
  bpy.data.objects[cfg['coordinate_text']].data.body=f"X {estimate['x_normalized']:.3f}   Y {estimate['y_normalized']:.3f}" if estimate['valid'] else 'X --     Y --'
  bpy.data.objects[cfg['event_text']].data.body=s['event']['input_state'];bpy.data.objects[cfg['matrix_caption']].data.body=f"SCAN BUFFER  |  {cfg['tx_count']} TX x {cfg['rx_count']} RX"
  bpy.data.objects[cfg['debug_text']].data.body=f"WEIGHT {estimate['total_weight']:.4f} | NODES {estimate['meaningful_nodes']} | {s['tracking_mode']}";bpy.data.objects[cfg['debug_text']].hide_render=not c['show_debug']
  for key,val in [('estimated_x',estimate['x_normalized'] if estimate['valid'] else 0.),('estimated_y',estimate['y_normalized'] if estimate['valid'] else 0.),('touch_valid',estimate['valid']),('measured_current',s['selected_measurement']['current']),('measured_change',s['selected_measurement']['change'])]:_different(c,key,val)
  _hud(bpy.context.scene.camera,s)
  return s
 finally:_BUSY=False

def update_response_visualization():return adapter().update_response_visualization()
def reset_response_visualization():return adapter().reset_response_visualization()
def estimate_touch_position():return update_measurements()['estimate']
def set_processing_stage(stage):
 if not 0<=int(stage)<=6:raise ValueError('stage must be 0..6')
 control()['processing_stage']=int(stage);return update_measurements()
def set_selected_tx_channel(index):
 if not 0<=int(index)<config()['tx_count']:raise IndexError(index)
 control()['selected_tx_channel']=int(index);return update_measurements()
def set_selected_rx_channel(index):
 if not 0<=int(index)<config()['rx_count']:raise IndexError(index)
 control()['selected_rx_channel']=int(index);return update_measurements()
def set_signal_progress(value):control()['signal_progress']=_clip(value);return update_measurements()
def set_tracking_mode(mode):
 if mode not in ['MANUAL','FROM_SENSOR']:raise ValueError(mode)
 control()['tracking_mode']=mode
 if mode=='FROM_SENSOR':adapter().field_api().set_tracking_mode('FOLLOW_FINGER')
 return update_measurements()
def set_manual_touch(x,y,distance=.013,strength=1.):
 c=control();c['tracking_mode']='MANUAL';c['manual_touch_x']=_clip(x);c['manual_touch_y']=_clip(y);c['manual_distance']=max(0.,distance);c['manual_touch_strength']=_clip(strength);return update_measurements()
def reset_processing_state():
 c=control()
 for key,val in config()['default_controls'].items():c[key]=val
 c['processing_stage']=0;c['matrix_visibility']=0.;c['coordinate_visibility']=0.;return update_measurements()

@persistent
def _touch_processing_frame_handler(scene,*args):
 try:update_measurements(sync_manual=True)
 except StopIteration:pass

def initialize():
 f=adapter().field_api();f.initialize()
 for callback in list(bpy.app.handlers.frame_change_post):
  if callback.__name__=='_touch_processing_frame_handler':bpy.app.handlers.frame_change_post.remove(callback)
 bpy.app.handlers.frame_change_post.append(_touch_processing_frame_handler);return update_measurements()
def remove_handlers():
 for callback in list(bpy.app.handlers.frame_change_post):
  if callback.__name__=='_touch_processing_frame_handler':bpy.app.handlers.frame_change_post.remove(callback)

def render_test_animation():
 initialize();scene=bpy.context.scene;folder=BASE/'_build/controller_animation_frames';folder.mkdir(parents=True,exist_ok=True)
 scene.render.resolution_x=270;scene.render.resolution_y=480;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG'
 for frame in range(1,181):
  scene.frame_set(frame);update_measurements();bpy.context.view_layer.update();scene.render.filepath=str(folder/f'{frame:04d}.png');bpy.ops.render.render(write_still=True)
  if frame%15==0:print('CONTROLLER_ANIMATION_FRAME',frame,flush=True)
 return str(folder)

if __name__=='__main__':
 import sys
 s=initialize();print('TOUCH_PROCESSING_INITIALIZED',s['estimate'],s['event'])
 if '--render-animation' in sys.argv:render_test_animation()

