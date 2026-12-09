"""Task08 absolute camera/environment adapter. Run initialize() after reopening.
Preview scenes share original asset datablocks. select_shot/update_scene applies each
scene's saved presentation inputs before rendering; source files/materials are untouched.
"""
import bpy,json,math,importlib.util
from pathlib import Path
from mathutils import Vector,Matrix
BASE=Path(__file__).resolve().parents[1];_CACHE={};_BUSY=False

def load(name):
 if name not in _CACHE:
  s=importlib.util.spec_from_file_location('cinematic_'+name,BASE/'scripts'/f'{name}.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m);_CACHE[name]=m
 return _CACHE[name]
def root():return bpy.data.objects['CINEMATIC_MasterRoot']
def config():return json.loads(root()['cinematic_spec'])
def control():return bpy.data.objects['CINEMATIC_MasterControl']
def frame_object(camera,obj,margin=1.15):return load('08_build_cameras').frame_object(camera,obj,margin)
def frame_collection(camera,col,margin=1.15):return load('08_build_cameras').frame_collection(camera,col,margin)
def set_camera_target(camera,target):return load('08_build_cameras').set_camera_target(camera,target)
def set_camera_dof(camera,enabled,focus_distance):return load('08_build_cameras').set_camera_dof(camera,enabled,focus_distance)
def validate_camera_framing(camera,targets):return load('08_build_cameras').validate_camera_framing(camera,targets)
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
def _layer(col,name):
 if col.name==name:return col
 for c in col.children:
  r=_layer(c,name)
  if r:return r

def _source_profile(kind):
 cfg=config();ex=bpy.data.objects[cfg['source']['explode_control']];ex['explode_factor']=.85 if kind=='cutaway' else 0.;ex['layer_opacity']=1.;ex.update_tag();ec=bpy.data.objects[cfg['source']['electrode_control']];ec['grid_opacity']=1.;ec['educational_contrast']=1.;ec.update_tag()
 if kind=='grid':ec['touch_x']=.5;ec['touch_y']=.5;ec['touch_strength']=.75;ec.update_tag()
 if kind in ['field','matrix']:
  f=load('05_field_controls');fc=f.control();fc['field_visibility']=1. if kind=='field' else 0.;fc['show_captions']=False;fc['show_coupling_indicator']=False;fc['show_sensor_heatmap']=True;fc['visualization_mode']=cfg['source']['field_original_mode'];fc['field_line_thickness']=cfg['screen_width']*.0016;f.set_tracking_mode('FOLLOW_FINGER') if kind=='field' else f.set_finger_position(0,0,f.config()['near_distance']);f.update_field()
  if kind=='matrix':
   a=load('06_animation_controls');c=a.control();c['tracking_mode']='MANUAL';c['manual_touch_x']=.5;c['manual_touch_y']=.5;c['manual_distance']=f.config()['near_distance'];c['processing_stage']=6;c['show_annotations']=False
   # Keep Task06's own HUD anchored to its original camera while sampling its data.
   old=bpy.context.scene.camera;bpy.context.scene.camera=bpy.data.objects[a.config()['cameras']['hero']];a.update_measurements();bpy.context.scene.camera=old
   # Restore only the original presentation parent/transform baselines, not its data output.
   for n,v in cfg['source_presentation'].items():
    ob=bpy.data.objects[n];ob.parent=bpy.data.objects.get(v['parent']);ob.matrix_basis=Matrix(v['matrix_basis'])
    if n in cfg['source_header_vertices']:
     for vertex,co in zip(ob.data.vertices,cfg['source_header_vertices'][n]):vertex.co=co
     ob.data.update()
 # Prior UI state and its event track are never evaluated or triggered here.
 bpy.context.view_layer.update()

def _shot_points(spec):
 camutil=load('08_build_cameras');cfg=config();R=bpy.data.objects[cfg['source']['screen_reference']].matrix_world
 if spec.get('region'):
  reg=spec['region'];center=bpy.data.objects[cfg['source']['finger_reference']].evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world.translation if reg=='finger' else R@Vector((0,0,.08))
  width=cfg['screen_width']*(.42 if reg=='finger' else .72);height=width*1.45;depth=width*.16
  return [center+R.to_3x3()@Vector((x*width/2,y*height/2,z*depth/2)) for x in [-1,1] for y in [-1,1] for z in [-1,1]]
 return camutil.evaluated_points([bpy.data.objects[n] for n in spec['frame_targets']])

def update_scene(scene=None):
 global _BUSY
 if _BUSY:return
 _BUSY=True
 try:
  s=scene or bpy.context.scene;cfg=config();c=control();key=s.get('cinematic_shot')
  if not key:return
  spec=dict(cfg['shots'][key]);
  for other,description in cfg['shots'].items():
   lc=_layer(s.view_layers[0].layer_collection,description['source_collection'])
   if lc:lc.exclude=other!=key
  bpy.context.view_layer.update()
  if c['camera_mode']=='Scientific' and c.get('scientific_preset','AUTO')!='AUTO':
   name=c['scientific_preset'];spec.update({'direction':{'SCIENTIFIC_Top':[0,0,1],'SCIENTIFIC_Side':[0,-1,.12],'SCIENTIFIC_ThreeQuarter':[.45,1.2,1.4]}[name],'projection':'ORTHO' if name=='SCIENTIFIC_Top' else 'PERSP'})
  _source_profile(spec['profile']);pts=_shot_points(spec);util=load('08_build_cameras');center=util.bounds_center(pts);mode=c['camera_mode'];rig=cfg['cameras'][mode];cam=bpy.data.objects[rig['camera']];target=bpy.data.objects[rig['target']];target.matrix_world=Matrix.Translation(center);s.camera=cam
  tracking=[con for con in cam.constraints if con.type in ['DAMPED_TRACK','TRACK_TO']]
  for con in tracking:con.mute=True
  # Every transform is recomputed absolutely from evaluated bounds and current controls.
  R=bpy.data.objects[cfg['source']['screen_reference']].matrix_world.to_quaternion();direction=R@Vector(spec['direction']);up=R@Vector(spec.get('up',[0,1,0]));rotation=Matrix.Rotation(math.radians(float(c['camera_orbit_angle'])),4,up);back=(rotation.to_3x3()@direction).normalized();right=up.cross(back).normalized();vertical=back.cross(right).normalized();mat=Matrix((right,vertical,back)).transposed().to_4x4();mat.translation=center+back*cfg['screen_height']*6;cam.matrix_world=mat;cam.data.type=spec.get('projection','PERSP');bpy.context.view_layer.update();fit=util.frame_points(cam,pts,spec.get('margin',1.18),s)
  mat=cam.matrix_world.copy();mat.translation=center+(mat.translation-center)*float(c['camera_distance'])+up*float(c['camera_height'])*cfg['screen_width'];cam.matrix_world=mat
  for con in tracking:con.mute=False
  focus=float(cam.get('cinematic_focus_override',c['camera_focus_distance']));focus_target=next((con.target for con in tracking if con.target),target);cam.data.dof.focus_object=focus_target if focus<=0 else None;cam.data.dof.focus_distance=focus if focus>0 else (cam.matrix_world.translation-center).length;cam.data.dof.use_dof=bool(cam.get('cinematic_dof_override',c['camera_dof_strength']>0));cam.data.dof.aperture_fstop=32-28*min(1,max(0,float(c['camera_dof_strength'])));camera_control=bpy.data.objects[rig['control']];cam.data.clip_start=max(.00001,float(camera_control.get('clip_start',.001)));cam.data.clip_end=max(cam.data.clip_start+.001,float(camera_control.get('clip_end',cfg['screen_height']*100)))
  for name in ['EverydayDesk','ProductStudio','TechnicalStudio']:
   lc=_layer(s.view_layers[0].layer_collection,'ENV_'+name)
   if lc:lc.exclude=('ENV_'+name)!=cfg['environments'][c['environment_mode']]['collection']
  for name in ['Everyday','Product','Technical','Macro']:
   lc=_layer(s.view_layers[0].layer_collection,'LIGHT_'+name)
   if lc:lc.exclude=name!=c['lighting_mode']
  lightcfg=cfg['lights'][c['lighting_mode']];bpy.data.objects[lightcfg['root']].matrix_world=R.to_matrix().to_4x4();bpy.data.objects[lightcfg['root']].matrix_world.translation=center;lighting=load('08_build_lighting')
  for n in lightcfg['lights']:
   ob=bpy.data.objects[n];ob.data.color=lighting.kelvin_rgb(ob['temperature']+float(c['lighting_temperature'])-6500)
  env=cfg['environments'][c['environment_mode']];s.world=bpy.data.worlds[env['world']];s.world.node_tree.nodes['Background'].inputs['Strength'].default_value=env['world_strength']*float(c['background_brightness']);load('08_render_presets').apply_look(env['look'],s)
  for n in cfg['guide_objects']:
   guide=bpy.data.objects[n];guide.parent=cam;guide.location=(0,0,-1);guide.hide_viewport=not c['show_composition_guides'];guide.hide_render=True;vf=cam.data.view_frame(scene=s);mx=max(abs(v.x) for v in vf);my=max(abs(v.y) for v in vf);coords=[(-mx*.84,-my*.84,0),(mx*.84,-my*.84,0),(mx*.84,my*.72,0),(-mx*.84,my*.72,0),(-mx*.84,-my*.84,0)]
   for point,co in zip(guide.data.splines[0].points,coords):point.co=(*co,1)
  cam.data.show_safe_areas=bool(c['show_composition_guides']);bpy.context.view_layer.update();return {'shot':key,'camera':cam.name,'target':list(center),'fit':fit}
 finally:_BUSY=False

def select_shot(name):
 cfg=config()
 if name not in cfg['shots']:raise ValueError(name)
 spec=cfg['shots'][name];s=bpy.data.scenes[spec['scene']];bpy.context.window.scene=s;c=control();c['camera_mode']=spec['camera'];c['lighting_mode']=spec['lighting'];c['environment_mode']=spec['environment'];c['camera_orbit_angle']=0.;c['camera_distance']=1.;c['camera_height']=0.;c['camera_focus_distance']=0.;c['camera_dof_strength']=spec.get('dof',0.);c['active_shot']=name;c['scientific_preset']='AUTO';return update_scene(s)

def set_scientific_preset(name):
 if name not in ['SCIENTIFIC_Top','SCIENTIFIC_Side','SCIENTIFIC_ThreeQuarter']:raise ValueError(name)
 select_shot('ElectrodeScientific');control()['scientific_preset']=name;return update_scene()
def set_controller_preset(name):
 return select_shot({'CONTROLLER_IC':'ControllerMacro','CONTROLLER_SignalFlow':'ControllerSignalFlow','CONTROLLER_Matrix':'ResponseMatrix','CONTROLLER_Output':'ControllerOutput'}[name])

def set_background_color(rgb,mode=None):
 cfg=config();mode=mode or control()['environment_mode'];env=cfg['environments'][mode];m=bpy.data.materials[env['background_material']];m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*rgb,1);return list(rgb)
def create_camera_orbit(camera,center,radius):
 cam=bpy.data.objects[camera] if isinstance(camera,str) else camera;
 if radius<=0:raise ValueError('Orbit radius must be positive')
 target=next((con.target for con in cam.constraints if con.type in ['DAMPED_TRACK','TRACK_TO'] and con.target and con.target.get('cinematic_owned_target',False)),None)
 if target is None:
  target=bpy.data.objects.new(cam.name+'_OrbitTarget',None);bpy.data.collections['CINEMATIC_Controls'].objects.link(target);target['cinematic_owned_target']=True;set_camera_target(cam,target)
 target.matrix_world=Matrix.Translation(Vector(center));cam['motion_spec']=json.dumps({'kind':'ORBIT','center':list(center),'radius':float(radius)});return cam['motion_spec']
def create_camera_dolly(camera,start,end):
 cam=bpy.data.objects[camera] if isinstance(camera,str) else camera;cam['motion_spec']=json.dumps({'kind':'DOLLY','start':list(start),'end':list(end)});return cam['motion_spec']
def evaluate_motion(camera,progress):
 cam=bpy.data.objects[camera] if isinstance(camera,str) else camera;p=smooth(progress);spec=json.loads(cam['motion_spec']);m=cam.matrix_world.copy()
 if spec['kind']=='DOLLY':m.translation=Vector(spec['start']).lerp(Vector(spec['end']),p)
 else:
  c=Vector(spec['center']);m.translation=c+Vector((math.sin(p*math.tau)*spec['radius'],-math.cos(p*math.tau)*spec['radius'],spec['radius']*.65))
 cam.matrix_world=m;return list(m.translation)
def apply_motion_preset(name,progress):
 c=control();p=smooth(progress)
 if name in ['Slow Dolly In','Macro Push In']:c['camera_distance']=1.16-.16*p
 elif name=='Slow Dolly Out':c['camera_distance']=1+.16*p
 elif name=='Smooth Orbit':c['camera_orbit_angle']=-8+16*p
 elif name=='Controlled Technical Pan':c['camera_height']=.08*(p-.5)
 elif name=='Exploded Assembly Reframe':c['camera_distance']=1.08-.08*p
 elif name=='Static Technical Hold':c['camera_distance']=1.
 else:raise ValueError(name)
 return update_scene()
def object_follow(camera,obj):
 camera=bpy.data.objects[camera] if isinstance(camera,str) else camera;obj=bpy.data.objects[obj] if isinstance(obj,str) else obj;target=next(c.target for c in camera.constraints if c.type in ['TRACK_TO','DAMPED_TRACK']);con=target.constraints.new('COPY_LOCATION');con.name='CINEMATIC_ObjectFollow';con.target=obj;return con

def update_camera_test(frame=None):
 f=int(bpy.context.scene.frame_current if frame is None else frame);cfg=config();s=bpy.data.scenes[cfg['test_scene']];key='ProductHero' if f<=30 else 'MacroFinger' if f<=60 else 'ScreenCutaway' if f<=90 else 'ElectrodeScientific';spec=cfg['shots'][key];c=control();c['camera_mode']=spec['camera'];c['lighting_mode']=spec['lighting'];c['environment_mode']=spec['environment'];c['camera_orbit_angle']=0.;c['camera_distance']=1.;c['camera_height']=0.;c['camera_dof_strength']=0.;c['camera_focus_distance']=0.;s['cinematic_shot']=key
 # A small technical test only: four reusable rigs, no source action/keyframe edits.
 p=(f-1)/29 if f<=30 else (f-31)/29 if f<=60 else (f-61)/29 if f<=90 else (f-91)/29
 if f<=30:c['camera_orbit_angle']=-7+14*smooth(p)
 elif f<=60:c['camera_distance']=1.20-.20*smooth(p)
 elif f<=90:c['camera_distance']=1.10-.10*smooth(p)
 else:c['camera_height']=.025*(smooth(p)-.5)
 return update_scene(s)
def _cinematic_frame_handler(scene,*args):
 if scene.get('cinematic_test'):update_camera_test(scene.frame_current)
 elif scene.get('cinematic_shot') and not scene.get('cinematic_test'):update_scene(scene)
def _cinematic_render_handler(scene,*args):
 if scene.get('cinematic_shot') and not scene.get('cinematic_test'):update_scene(scene)
def initialize():
 for handlers,callback in [(bpy.app.handlers.frame_change_post,_cinematic_frame_handler),(bpy.app.handlers.render_pre,_cinematic_render_handler)]:
  for h in list(handlers):
   if h.__name__==callback.__name__:handlers.remove(h)
  handlers.append(callback)
 return update_camera_test() if bpy.context.scene.get('cinematic_test') else update_scene()
def render_camera_test():
 cfg=config();s=bpy.data.scenes[cfg['test_scene']];bpy.context.window.scene=s;initialize();p=BASE/'_build/camera08_frames';p.mkdir(parents=True,exist_ok=True);load('08_render_presets').apply_render_preset('PREVIEW_PRESET',s);s.render.resolution_x=270;s.render.resolution_y=480;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=4;s.cycles.use_denoising=True
 for frame in range(1,121):
  s.frame_set(frame);s.render.filepath=str(p/f'{frame:04d}.png');bpy.ops.render.render(write_still=True)
  if frame%15==0:print('CAMERA08_FRAME',frame,flush=True)
 return str(p)
if __name__=='__main__':
 import sys
 print('CINEMATIC_INITIALIZED',initialize())
 if '--render-animation' in sys.argv:render_camera_test()
