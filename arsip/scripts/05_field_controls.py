"""Task 05: deterministic conceptual field controls. No physics solver or hand motion.
After reopening: run this module and initialize(), or use 05_field_integration.py.
update_field() reads the evaluated fingertip/cover, calculates every output absolutely,
and preserves the Task 04 shader/highlight logic. No previous-frame state is required.
"""
import bpy,json,math,types,importlib.util
from pathlib import Path
from mathutils import Vector
from bpy.app.handlers import persistent
_BUSY=False
_API4=None

def root():return next(o for o in bpy.data.objects if o.get('electric_field_fx_asset',False))
def config():return json.loads(root()['field_spec'])
def control():return bpy.data.objects[config()['master_control']]
def clamp(x,a=0.,b=1.):return max(a,min(b,float(x)))
def smooth(x):x=clamp(x);return x*x*(3-2*x)
def load_electrode_api():
 global _API4
 if _API4 is None:
  cfg=config();path=Path(cfg['electrode_script'])
  if path.exists():
   s=importlib.util.spec_from_file_location('field_task04_adapter',path);_API4=importlib.util.module_from_spec(s);s.loader.exec_module(_API4)
  else:
   _API4=types.ModuleType('field_task04_adapter');exec(bpy.data.texts['04_electrode_controls.py'].as_string(),_API4.__dict__)
  assert callable(_API4.get_nearest_sensor_nodes) and callable(_API4.set_touch_visualization)
 return _API4

def _inside(p,poly):
 x,y=p;flag=False
 for a,b in zip(poly,poly[1:]+poly[:1]):
  if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:flag=not flag
 return flag

def glass_frame(_depsgraph=None):
 cfg=config();dg=_depsgraph or bpy.context.evaluated_depsgraph_get();R=root().evaluated_get(dg).matrix_world.copy();cover=bpy.data.objects[cfg['cover_object']].evaluated_get(dg).matrix_world.copy();normal=(cover.to_3x3().inverted().transposed()@Vector((0,0,1))).normalized();origin=cover.translation.copy();local=R.inverted()@origin;scale=abs((R.to_3x3()@Vector((0,0,1))).dot(normal))
 return R,origin,normal,local.z,max(scale,1e-9)

def get_field_state(_depsgraph=None):
 """Read actual Blender state; all distances are sensor-local source units."""
 cfg=config();c=control();R,glass_origin,normal,gz,scale=glass_frame(_depsgraph);dg=_depsgraph or bpy.context.evaluated_depsgraph_get();actual=bpy.data.objects[cfg['finger_reference']].evaluated_get(dg).matrix_world.translation.copy();mode=c['tracking_mode']
 if mode=='FOLLOW_FINGER':
  p=R.inverted()@actual;x,y=p.x,p.y;distance=(actual-glass_origin).dot(normal)/scale;proximity=math.exp(-(max(0.,distance)/max(c['proximity_distance'],1e-9))**max(.1,c['proximity_falloff']))
 else:
  x=(c['touch_x']-.5)*cfg['width'];y=(c['touch_y']-.5)*cfg['height'];distance=float(c['manual_distance']);proximity=clamp(c['finger_proximity']);p=Vector((x,y,gz+distance))
 bounds=cfg['active_bounds'];edge=min(x-bounds[0],bounds[1]-x,y-bounds[2],bounds[3]-y);valid=edge>0 and _inside((x,y),cfg['footprint']);penetrating=distance < -1e-5;gate=smooth(edge/max(c['edge_fade'],1e-9)) if valid else 0.
 response=clamp(proximity)*clamp(c['touch_strength'])*gate if valid and not penetrating else 0.
 if response<1e-6:response=0.
 radius=max(c['interaction_radius'],1e-9);weights={};distances=[]
 for node in cfg['nodes']:
  q=node['local_coordinate'];d=math.hypot(q[0]-x,q[1]-y);weights[node['id']]=response*smooth(1-d/radius);distances.append((d,node['id']))
 distances.sort();nearest=distances[0][1] if valid else None
 focus=(x,y) if valid else tuple(cfg['default_focus'])
 focus_dist=sorted(math.hypot(n['local_coordinate'][0]-focus[0],n['local_coordinate'][1]-focus[1]) for n in cfg['nodes']);count=max(1,min(int(c['arc_count']),len(focus_dist)-1));cutoff=max(focus_dist[count],min(cfg['tx_pitch'],cfg['rx_pitch'])*.6)
 coupling_drop=clamp(c['coupling_reduction'])*response*cfg['maximum_relative_drop'];effective=clamp(1-coupling_drop)
 return {'tracking_mode':mode,'touch_local':[x,y,distance],'virtual_or_tracked_finger_local':list(p),'actual_finger_world':list(actual),'glass_origin_world':list(glass_origin),'screen_normal_world':list(normal),'glass_local_z':gz,'local_normal_world_scale':scale,'valid_active_region':valid,'penetration_detected':penetrating,'finger_proximity':proximity,'touch_strength':float(c['touch_strength']),'normalized_touch_response':response,'node_weights':weights,'sensor_response_gain':clamp(c['sensor_response']),'affected_node_count':sum(w*clamp(c['sensor_response'])>1e-4 for w in weights.values()),'nearest_node':nearest,'baseline_coupling_reference':1.,'illustrative_effective_coupling':effective,'relative_coupling_change':coupling_drop,'field_focus_local':list(focus),'field_sample_cutoff':cutoff,'visualization_mode':int(c['visualization_mode']),'field_visibility':clamp(c['field_visibility'])}

def _set_prop(ob,key,val):
 old=ob.get(key)
 if old is None or isinstance(val,str) and old!=val or not isinstance(val,str) and abs(float(old)-float(val))>1e-7:ob[key]=val

def _set_vector(owner,attr,value,tol=1e-7):
 value=Vector(value)
 if (Vector(getattr(owner,attr))-value).length>tol:setattr(owner,attr,value)

def _bezier(spline,start,end,h1,h2,radius):
 a,b=spline.bezier_points
 for p,co in [(a,start),(b,end)]:
  _set_vector(p,'co',co)
  if abs(p.radius-radius)>1e-7:p.radius=radius
 _set_vector(a,'handle_right',h1);_set_vector(a,'handle_left',Vector(start)-(Vector(h1)-Vector(start)))
 _set_vector(b,'handle_left',h2);_set_vector(b,'handle_right',Vector(end)+(Vector(end)-Vector(h2)))

def update_field(*_,_depsgraph=None,_in_depsgraph=False):
 """Absolute, idempotent scene evaluation. Never moves/deforms the hand or electrodes."""
 global _BUSY
 if _BUSY:return None
 _BUSY=True
 try:
  cfg=config();c=control();s=get_field_state(_depsgraph);pitch=min(cfg['tx_pitch'],cfg['rx_pitch']);focus=Vector((*s['field_focus_local'],0));fp=Vector(s['virtual_or_tracked_finger_local']);gz=s['glass_local_z'];visibility=s['field_visibility'];debug=s['visualization_mode']==2;show=bool(c['show_field_lines']) and visibility>1e-6
  base=bpy.data.objects[cfg['baseline_object']];dim=bpy.data.objects[cfg['dimmed_object']];interaction=bpy.data.objects[cfg['interaction_object']]
  clean=s['visualization_mode']==0;density=.8 if clean else 1.;cut=s['field_sample_cutoff']*density
  txz=bpy.data.objects[cfg['tx_plane']].location.z;rxz=bpy.data.objects[cfg['rx_plane']].location.z
  for i,node in enumerate(cfg['nodes']):
   x,y,_=node['local_coordinate'];d=math.hypot(x-focus.x,y-focus.y);envelope=smooth(1-(d/max(cut,1e-9))**4);weight=s['node_weights'][node['id']];sy=-1 if node['rx_index']==cfg['rx_count']-1 else 1;sx=-1 if node['tx_index']==cfg['tx_count']-1 else 1
   A=Vector((x,y+sy*cfg['rx_pitch']*.50,txz));B=Vector((x+sx*cfg['tx_pitch']*.50,y,rxz));delta=B-A
   height=max(pitch*1.45,gz*1.45+pitch*.1)*max(.1,c['field_height_exaggeration']);nearheight=max(pitch*.06,min(height,fp.z*.85));distort=clamp(c['field_distortion'])*weight
   height=height*(1-distort*.80)+nearheight*distort*.80;shift=(focus-Vector((x,y,0)))*(.10*distort);shift.z=0
   h1=A+delta*.22+Vector((0,0,height))+shift;h2=B-delta*.22+Vector((0,0,height))+shift
   _bezier(base.data.splines[i],A,B,h1,h2,envelope*(1-clamp(c['coupling_reduction'])*weight*.45))
   A2=A+Vector((pitch*.05,-sy*pitch*.05,0));B2=B+Vector((-sx*pitch*.05,pitch*.05,0));D=B2-A2
   _bezier(dim.data.splines[i],A2,B2,A2+D*.23+Vector((0,0,height*.72)),B2-D*.23+Vector((0,0,height*.72)),envelope*.65*(1-clamp(c['coupling_reduction'])*weight*.94))
   start=A if (node['tx_index']+node['rx_index'])%2==0 else B;end=fp+Vector(((node['tx_index']%3-1)*pitch*.08,(node['rx_index']%3-1)*pitch*.06,-pitch*.025));end.z=max(txz+pitch*.03,end.z);D=end-start
   q1=start+D*.28+Vector((0,0,pitch*.07));q2=end-D*.22+Vector((0,0,pitch*.035));q1.z=min(q1.z,end.z);q2.z=min(q2.z,end.z)
   _bezier(interaction.data.splines[i],start,end,q1,q2,envelope*math.sqrt(max(0.,weight))*clamp(c['field_distortion'])*.9)
  for obj in [base,dim,interaction]:
   if obj.hide_render != (not show):obj.hide_render=not show
   if obj.hide_viewport != (not show):obj.hide_viewport=not show
   obj.color=(visibility,0,0,visibility);obj.data.bevel_depth=max(1e-6,c['field_line_thickness'])*(0.75 if clean else 1.);obj.data.bevel_factor_end=visibility
  for obj in [base,dim,interaction]:
   mat=obj.data.materials[0];p=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED');value=.65 if clean else 1.1
   if abs(p.inputs['Emission Strength'].default_value-value)>1e-6:p.inputs['Emission Strength'].default_value=value
  # Existing Task 04 API: adapter changes only its input controls, never shader topology.
  api=load_electrode_api();ec=api.controller();ex=clamp(s['touch_local'][0]/cfg['width']+.5);ey=clamp(s['touch_local'][1]/cfg['height']+.5);strength=s['normalized_touch_response']*clamp(c['sensor_response']) if c['show_sensor_heatmap'] else 0.
  changed=any(abs(ec[key]-val)>1e-6 for key,val in [('touch_x',ex),('touch_y',ey),('touch_strength',strength),('touch_radius',c['interaction_radius'])])
  if changed:
   ec['touch_radius']=c['interaction_radius']
   if _in_depsgraph:
    ec['touch_x']=ex;ec['touch_y']=ey;ec['touch_strength']=strength
    for node in cfg['nodes']:
     _set_prop(bpy.data.objects[node['id']],'touch_proximity_visualization_weight',s['node_weights'][node['id']]*clamp(c['sensor_response']) if c['show_sensor_heatmap'] else 0.)
    ec.update_tag()
   else:api.set_touch_visualization(s['touch_local'][0],s['touch_local'][1],strength)
  for name in ['PREVIEW_05_Title','PREVIEW_05_Subtitle','PREVIEW_05_CaptionPanel']:
   ob=bpy.data.objects.get(name)
   if ob:ob.hide_render=not bool(c.get('show_captions',True));ob.hide_viewport=not bool(c.get('show_captions',True))
  # Read-only tracking references (new objects only).
  projection=bpy.data.objects['FIELD_FingerProjection'];_set_vector(projection,'location',(s['touch_local'][0],s['touch_local'][1],gz))
  nearest=bpy.data.objects['FIELD_NearestSensorNode'];node=next((n for n in cfg['nodes'] if n['id']==s['nearest_node']),None)
  if node:_set_vector(nearest,'location',node['local_coordinate'])
  _set_vector(bpy.data.objects['FIELD_ContactReference'],'location',(s['field_focus_local'][0],s['field_focus_local'][1],gz))
  _set_vector(bpy.data.objects['FIELD_ViewFocus'],'location',(s['field_focus_local'][0],s['field_focus_local'][1],gz+pitch*.55))
  for name in cfg['debug_objects']:
   ob=bpy.data.objects[name];ob.hide_render=not debug;ob.hide_viewport=not debug
  panel=bpy.data.objects[cfg['debug_text']];panel.data.body=f"SENSOR XY  {s['touch_local'][0]:+.3f}, {s['touch_local'][1]:+.3f}\nGLASS GAP  {s['touch_local'][2]:.3f} source units\nPROXIMITY  {s['finger_proximity']:.3f}\nRESPONSE  {s['normalized_touch_response']:.3f}  /  NODES {s['affected_node_count']}\nNEAREST  {s['nearest_node'] or 'NONE'}\nMODE  {s['tracking_mode']}"
  for name in cfg['indicator_objects']:
   ob=bpy.data.objects[name];ob.hide_render=not bool(c['show_coupling_indicator']);ob.hide_viewport=not bool(c['show_coupling_indicator'])
  value=bpy.data.objects[cfg['indicator_value']];value.data.body=f"BASELINE 100% REF  |  RELATIVE {s['illustrative_effective_coupling']*100:.0f}%"
  bar=bpy.data.objects[cfg['indicator_bar']];bar.scale.x=s['illustrative_effective_coupling']
  for key,val in [('evaluated_finger_proximity',s['finger_proximity']),('normalized_touch_response',s['normalized_touch_response']),('evaluated_gap',s['touch_local'][2]),('illustrative_effective_coupling',s['illustrative_effective_coupling'])]:_set_prop(c,key,val)
  return s
 finally:_BUSY=False

def _update_now():
 bpy.context.view_layer.update();return update_field()
def set_field_visibility(value):control()['field_visibility']=clamp(value);return _update_now()
def set_finger_position(x,y,distance):
 """Manual virtual input only. This function never moves the hand rig."""
 if distance<0:raise ValueError('Manual fingertip distance must be non-negative')
 cfg=config();c=control();c['tracking_mode']='MANUAL';c['touch_x']=clamp(x/cfg['width']+.5);c['touch_y']=clamp(y/cfg['height']+.5);c['manual_distance']=float(distance);c['finger_proximity']=math.exp(-(distance/max(c['proximity_distance'],1e-9))**max(.1,c['proximity_falloff']));return _update_now()
def set_field_distortion(strength):control()['field_distortion']=clamp(strength);return _update_now()
def set_coupling_reduction(strength):control()['coupling_reduction']=clamp(strength);return _update_now()
def set_sensor_response(strength):control()['sensor_response']=clamp(strength);return _update_now()
def set_tracking_mode(mode):
 if mode not in ['MANUAL','FOLLOW_FINGER']:raise ValueError('tracking_mode must be MANUAL or FOLLOW_FINGER')
 control()['tracking_mode']=mode;return _update_now()
def reset_field_state():
 c=control();cfg=config()
 for key,val in cfg['default_controls'].items():c[key]=val
 c['tracking_mode']='MANUAL';c['finger_proximity']=0.;c['manual_distance']=cfg['far_distance'];return _update_now()

@persistent
def _field_fx_frame_handler(scene,*args):
 try:update_field()
 except StopIteration:pass
@persistent
def _field_fx_depsgraph_handler(scene,depsgraph):
 if _BUSY:return
 # Only input changes trigger geometry evaluation; repeated absolute writes settle idempotently.
 try:
  cfg=config();watched=[cfg['master_control'],cfg['finger_reference'],cfg['hand_rig'],cfg['cover_object'],cfg['screen_root']]
  if any(u.id and (u.id.name in watched or u.id.name.startswith('PREVIEW_HandMotion')) for u in depsgraph.updates):update_field(_depsgraph=depsgraph,_in_depsgraph=True)
 except StopIteration:pass

def initialize():
 """Run once after load; safe to repeat. Required for scrubbing/headless evaluation."""
 for handlers,callback in [(bpy.app.handlers.frame_change_post,_field_fx_frame_handler),(bpy.app.handlers.depsgraph_update_post,_field_fx_depsgraph_handler)]:
  for old in list(handlers):
   if old.__name__==callback.__name__:handlers.remove(old)
  handlers.append(callback)
 return _update_now()
def remove_handlers():
 for handlers in [bpy.app.handlers.frame_change_post,bpy.app.handlers.depsgraph_update_post]:
  for old in list(handlers):
   if old.__name__.startswith('_field_fx_'):handlers.remove(old)

# Examples (execute in Blender after importing this module):
# initialize(); set_field_visibility(.6)                     # reveal / fade curves
# set_finger_position(0,0,.12)                               # manual virtual point
# set_field_distortion(.8); set_coupling_reduction(.9)        # separate effects
# set_sensor_response(.7); set_tracking_mode('FOLLOW_FINGER') # real fingertip
# print(get_field_state()); reset_field_state()               # inspect / baseline

if __name__=='__main__':
 state=initialize()
 print('FIELD_FX_INITIALIZED',state['tracking_mode'],state['normalized_touch_response'])
