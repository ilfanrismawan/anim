"""Absolute shared fingertip trajectory; existing rig and local disposable motion adapter."""
import bpy,json,math,importlib.util
from pathlib import Path
from mathutils import Vector,Quaternion
BASE=Path(__file__).resolve().parents[1];_CACHE={}
def load(n):
 if n not in _CACHE:
  sp=importlib.util.spec_from_file_location('production_'+n,BASE/'scripts'/f'{n}.py');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);_CACHE[n]=m
 return _CACHE[n]
def config():return json.loads(bpy.data.objects['ANIM_MasterRoot']['production_spec'])
def smooth(t):t=max(0.,min(1.,t));return t*t*(3-2*t)
def trajectory(frame):
 c=config();shots=c['storyboard']['shots'];i=next(i for i,s in enumerate(shots) if s['start']<=frame<=s['end']);s=shots[i];t=(frame-s['start'])/max(1,s['end']-s['start']);near=c['near_distance'];far=c['far_distance'];x,y=c['touch_target'];phase='hold';eventtime=1.
 if i==0:d=far+(near-far)*smooth((t-.12)/.72);eventtime=smooth((t-.12)/.72);phase='approach'
 elif i==3:d=far+(near-far)*smooth((t-.14)/.63);eventtime=smooth((t-.14)/.63);phase='same approach / expanded scientific replay'
 elif i==5:
  d=near if frame<=c['touch_end']+3 else near+(far-near)*smooth((frame-c['touch_end']-3)/36);phase='release';eventtime=1.+smooth((frame-c['touch_end']-3)/36)
 elif i==6:d=far;phase='released';eventtime=2.
 else:d=near
 # Small continuous approach drift settles onto the same original Gallery coordinate.
 drift=(1-min(1,eventtime))*c['screen_width']*.008;x+=drift;y+=drift*.4
 if frame>c['touch_end']+7:
  retreat=smooth((frame-c['touch_end']-7)/75);x-=c['screen_width']*.85*retreat;y-=c['screen_height']*.55*retreat
 return {'frame':frame,'shot':i+1,'normalized_x':x/c['screen_width']+.5,'normalized_y':y/c['screen_height']+.5,'x_local':x,'y_local':y,'distance':d,'contact_state':'near' if d<near*1.5 else 'approaching' if d<far*.9 else 'away','phase':phase,'normalized_event_time':eventtime}
def apply_hand(frame):
 c=config();tr=trajectory(frame);rig=bpy.data.objects[c['hand_rig']];dg=bpy.context.evaluated_depsgraph_get();finger=bpy.data.objects[c['finger_reference']];motion=bpy.data.objects[c['hand_motion']];motion.location=Vector(c['hand_base_location'])
 # Subtle additive local-pose anticipation; original rest bones and source actions unchanged.
 bend=.018*math.sin(math.pi*min(1,max(0,tr['normalized_event_time'])))
 for name,base in c['pose_quaternions'].items():
  p=rig.pose.bones[name];p.rotation_mode='QUATERNION';p.rotation_quaternion=Quaternion(base)@Quaternion((1,0,0),bend if name=='INDEX_Tip' else bend*.35)
 bpy.context.view_layer.update();actual=finger.evaluated_get(dg).matrix_world.translation.copy();offset=actual-rig.evaluated_get(dg).matrix_world.translation;R=bpy.data.objects[c['screen_reference']].matrix_world;normal=(R.to_3x3().inverted().transposed()@Vector((0,0,1))).normalized();desired=R@Vector((tr['x_local'],tr['y_local'],0))+normal*tr['distance'];motion.location=desired-offset;bpy.context.view_layer.update();actual=finger.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world.translation;tr['actual_finger_world']=list(actual);tr['actual_screen_local']=list(R.inverted()@actual);return tr
if __name__=='__main__':print(apply_hand(bpy.context.scene.frame_current))
