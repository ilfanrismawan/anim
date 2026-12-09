"""Existing Task08 camera instances, absolute restrained motion and shot isolation."""
import bpy,json,math,importlib.util
from pathlib import Path
from mathutils import Matrix,Vector
BASE=Path(__file__).resolve().parents[1];_U=None
def utilities():
 global _U
 if _U is None:
  s=importlib.util.spec_from_file_location('prod_cam08',BASE/'scripts/08_build_cameras.py');_U=importlib.util.module_from_spec(s);s.loader.exec_module(_U)
 return _U
def smooth(t):t=max(0.,min(1.,t));return t*t*(3-2*t)
def layer(lc,name):
 if lc.name==name:return lc
 for x in lc.children:
  r=layer(x,name)
  if r:return r
def animate_camera(frame,trajectory):
 cfg=json.loads(bpy.data.objects['ANIM_MasterRoot']['production_spec']);scene=bpy.context.scene;i=trajectory['shot']-1;s=cfg['storyboard']['shots'][i];t=(frame-s['start'])/max(1,s['end']-s['start']);u=utilities();cam=bpy.data.objects[cfg['shot_cameras'][i]];scene.camera=cam;cam.data.type='PERSP';cam.data.dof.use_dof=False;cam.data.clip_start=.001;cam.data.clip_end=400;R=bpy.data.objects[cfg['screen_reference']].matrix_world;direction=Vector([.18,-.45,1.8]);up=Vector((0,1,0));margin=1.22
 phone=[bpy.data.objects[n] for n in cfg['phone_objects']];pts=u.evaluated_points(phone);center=u.bounds_center(pts);finger=Vector(trajectory['actual_finger_world']);signal_sub='flow'
 if i==0:
  q=smooth((t-.25)/.7);direction=Vector((.2,-.35,2)).lerp(Vector((.35,1.2,1.5)),q);target=center.lerp(finger,q*.9);width=cfg['screen_width']*(1.28*(1-q)+.48*q);height=cfg['screen_height']*(1.12*(1-q)+.28*q);pts=[target+Vector((x*width/2,y*height/2,z*.12)) for x in [-1,1] for y in [-1,1] for z in [-1,1]]
 elif i==1:pts=u.evaluated_points([bpy.data.objects[n] for n in cfg['layers']]+phone);direction=Vector((1.4,-1.5,.9));up=Vector((0,0,1));margin=1.22
 elif i==2:pts=u.evaluated_points([bpy.data.objects[n] for n in cfg['grid_objects']+['SCREEN_TouchSensor','SCREEN_OLED_Substrate']]);direction=Vector((0,0,1));cam.data.type='ORTHO';margin=1.36
 elif i==3:
  target=R@Vector((cfg['touch_target'][0],cfg['touch_target'][1],.06));width=cfg['screen_width']*.78;height=width*1.5;pts=[target+Vector((x*width/2,y*height/2,z*.18)) for x in [-1,1] for y in [-1,1] for z in [-1,1]];direction=Vector((1.1,.4,1.2));margin=1.18
 elif i==4:
  if t<.20:pts=u.evaluated_points(phone+[bpy.data.objects['TOUCH_PCB_Substrate']]);direction=Vector((.2,-.25,1.6));signal_sub='flow'
  elif t<.32:pts=u.evaluated_points([bpy.data.objects['TOUCH_IC_Body']]);direction=Vector((.22,-.5,1.5));margin=2.;signal_sub='chip'
  elif t<.88:pts=u.evaluated_points([bpy.data.objects['TOUCH_DiagnosticPanel']]);direction=Vector((0,0,1));cam.data.type='ORTHO';margin=1.43;signal_sub='matrix'
  else:pts=u.evaluated_points(phone);direction=Vector((0,0,1));signal_sub='coordinate'
 elif i==5:direction=Vector((.015,-.02,1));margin=1.44
 elif i==6:direction=Vector((.12,-.3,1.8));margin=1.40+.16*smooth(t/.65)
 center=u.bounds_center(pts);target=bpy.data.objects[cfg['shot_targets'][i]];target.matrix_world=Matrix.Translation(center);tracking=[con for con in cam.constraints if con.type in ['DAMPED_TRACK','TRACK_TO']]
 for con in tracking:con.mute=True
 back=(R.to_quaternion()@direction).normalized();up=R.to_quaternion()@up;right=up.cross(back).normalized();vertical=back.cross(right);mat=Matrix((right,vertical,back)).transposed().to_4x4();mat.translation=center+back*20;cam.matrix_world=mat;bpy.context.view_layer.update();u.frame_points(cam,pts,margin,scene)
 for con in tracking:con.mute=False
 # Environment/lighting references reuse existing rigs, with no shader replacement.
 env='Everyday' if i in [0,6] else 'Product' if i==5 else 'Technical';lighting='Everyday' if i in [0,6] else 'Product' if i==5 else 'Technical';lightcfg=cfg['cinematic']['lights'][lighting]
 for name,description in cfg['cinematic']['environments'].items():layer(scene.view_layers[0].layer_collection,description['collection']).exclude=name!=env
 for name in cfg['cinematic']['lights']:layer(scene.view_layers[0].layer_collection,'LIGHT_'+name).exclude=name!=lighting
 scene.world=bpy.data.worlds[cfg['cinematic']['environments'][env]['world']];lightroot=bpy.data.objects[lightcfg['root']];lightroot.matrix_world=R.to_quaternion().to_matrix().to_4x4();lightroot.matrix_world.translation=center
 for n in cfg['guide_objects']:bpy.data.objects[n].hide_render=True
 # Editorial header is opt-in; the clean production default hides text and backing.
 if not scene.get('show_editorial_overlay',False):
  for name in cfg['labels'].values():
   ob=bpy.data.objects[name];ob.hide_render=True;ob.hide_viewport=True
  return {'camera':cam.name,'environment':env,'signal_subshot':signal_sub,'target':list(center)}
 for name in cfg['labels'].values():bpy.data.objects[name].hide_viewport=False
 labels=cfg['labels'];title=bpy.data.objects[labels['title']];subtitle=bpy.data.objects[labels['subtitle']];texts=[('SATU SENTUHAN','Apa yang sebenarnya dibaca layar?'),('DI BALIK KACA','Lapisan konseptual, bukan diagram manufaktur'),('JARINGAN SENSOR','TX + RX / lokasi pengukuran'),('KOPLING KAPASITIF','Medan ilustratif / bukan cahaya atau arus'),('PENGOLAHAN SINYAL','Respons relatif / model pendidikan'),('DARI KOORDINAT KE AKSI','Aplikasi terbuka setelah tap yang valid'),('TERASA SEDERHANA','Sensor, pengontrol, dan antarmuka bekerja bersama')];title.data.body=texts[i][0];subtitle.data.body=texts[i][1]
 for o,y,size in [(title,.455,.026),(subtitle,.416,.0145)]:
  o.parent=cam;o.location=(-.242,y,-1);o.rotation_euler=(0,0,0);o.data.size=size
  if cam.data.type=='PERSP':vf=cam.data.view_frame(scene=scene);x=max(abs(v.x/v.z) for v in vf);h=max(abs(v.y/v.z) for v in vf);o.location=(-x*.88,h*(.91 if o==title else .835),-1);o.data.size=h*(.054 if o==title else .035)
  else:h=cam.data.ortho_scale/2;o.location=(-h*9/16*.87,h*(.91 if o==title else .835),-1);o.data.size=h*(.054 if o==title else .035)
  o.hide_render=False
 panel=bpy.data.objects[labels['panel']];panel.parent=cam;panel.location=(0,0,-1.001);panel.rotation_euler=(0,0,0)
 if cam.data.type=='PERSP':vf=cam.data.view_frame(scene=scene);px=max(abs(v.x/v.z) for v in vf)*1.001;py=max(abs(v.y/v.z) for v in vf)*1.001
 else:py=cam.data.ortho_scale/2;px=py*9/16
 for vertex,co in zip(panel.data.vertices,[(-px,py*.78,0),(px,py*.78,0),(px,py,0),(-px,py,0)]):vertex.co=co
 panel.data.update()
 return {'camera':cam.name,'environment':env,'signal_subshot':signal_sub,'target':list(center)}
if __name__=='__main__':print('Camera module ready')
