"""Disposable Task 05 hand-motion integration and headless entry point.
The field controller never moves the hand. This separate helper adds a new object-level
Copy Location constraint ONLY in the disposable preview, without editing armature data,
mesh data, source actions, or existing parenting. Main FX file is saved without it.
CLI: blender -b scenes/05_proximity_test.blend --python scripts/05_field_integration.py -- --render-animation
"""
import bpy,json,importlib.util,sys
from pathlib import Path
from mathutils import Vector,Matrix
BASE=Path(__file__).resolve().parents[1]
_FIELD_API=None
def bind_api(module):
 global _FIELD_API
 _FIELD_API=module
def api():
 global _FIELD_API
 if _FIELD_API is not None:return _FIELD_API
 spec=importlib.util.spec_from_file_location('field_preview_api',BASE/'scripts/05_field_controls.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

def create_preview_motion():
 a=api();cfg=a.config();rig=bpy.data.objects[cfg['hand_rig']];existing=bpy.data.objects.get('PREVIEW_HandMotion')
 if existing:return existing
 bpy.context.view_layer.update();fp=bpy.data.objects[cfg['finger_reference']].evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world.translation.copy();motion=bpy.data.objects.new('PREVIEW_HandMotion',None);bpy.data.collections[cfg['preview_collection']].objects.link(motion);motion.location=rig.matrix_world.translation;motion['source_rig_matrix']=json.dumps([list(r) for r in rig.matrix_world]);motion['contact_offset_world']=list(fp-rig.matrix_world.translation);motion['preview_only']=True
 constraint=rig.constraints.new('COPY_LOCATION');constraint.name='PREVIEW_ONLY_IndependentHandMotion';constraint.target=motion;constraint.owner_space='WORLD';constraint.target_space='WORLD';bpy.context.view_layer.update();return motion

def target_motion_location(x,y,distance):
 if distance<0:raise ValueError('Preview hand distance must be non-negative')
 a=api();R,origin,normal,gz,scale=a.glass_frame();motion=create_preview_motion();desired=R@Vector((x,y,gz))+normal*distance*scale
 return desired-Vector(motion['contact_offset_world'])

def set_preview_finger(x,y,distance):
 motion=create_preview_motion();motion.location=target_motion_location(x,y,distance);bpy.context.view_layer.update();return api().update_field()

def remove_preview_motion():
 a=api();cfg=a.config();rig=bpy.data.objects[cfg['hand_rig']];motion=bpy.data.objects.get('PREVIEW_HandMotion')
 if not motion:return
 restore=Matrix(json.loads(motion['source_rig_matrix']))
 for c in list(rig.constraints):
  if c.name=='PREVIEW_ONLY_IndependentHandMotion':rig.constraints.remove(c)
 bpy.data.objects.remove(motion,do_unlink=True);rig.matrix_world=restore;bpy.context.view_layer.update()

def create_test_animation():
 a=api();cfg=a.config();a.set_tracking_mode('FOLLOW_FINGER');motion=create_preview_motion();motion.animation_data_clear();x,y=cfg['default_focus'];near=cfg['near_distance'];far=cfg['far_distance']
 for frame,d in [(1,far),(20,far),(55,near),(80,near),(110,far),(120,far)]:motion.location=target_motion_location(x,y,d);motion.keyframe_insert(data_path='location',frame=frame,group='Disposable hand approach')
 action=motion.animation_data.action;action.name='05_TEST_IndependentHandApproach'
 if hasattr(action,'fcurves'):curves=action.fcurves
 else:curves=action.layers[0].strips[0].channelbag(motion.animation_data.action_slot).fcurves
 for fcurve in curves:
  for k in fcurve.keyframe_points:k.interpolation='BEZIER';k.handle_left_type='AUTO_CLAMPED';k.handle_right_type='AUTO_CLAMPED'
 scene=bpy.context.scene;scene.render.fps=30;scene.frame_start=1;scene.frame_end=120;scene.frame_set(1);a.initialize();return motion

def configure_lowres_animation():
 scene=bpy.context.scene
 try:scene.render.engine='INVALID_PROBE'
 except TypeError as e:
  import re
  scene.render.engine=next(x for x in re.findall(r"'([^']+)'",str(e)) if 'EEVEE' in x)
 # Opaque electrode / transparent-layer inspection mode avoids temporal dither noise.
 a=api();cfg=a.config();ec=bpy.data.objects[cfg['electrode_control']];ec['grid_opacity']=1.;ec['educational_contrast']=1.;bpy.data.objects[cfg['explode_controller']]['layer_opacity']=0.;ec.update_tag();bpy.data.objects[cfg['explode_controller']].update_tag();bpy.context.view_layer.update()
 if 'PREVIEW_05_Subtitle' in bpy.data.objects:bpy.data.objects['PREVIEW_05_Subtitle'].data.body='120 frames | 30 fps | glass hidden for inspection'
 scene.render.resolution_x=270;scene.render.resolution_y=480;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG'
 if hasattr(scene,'eevee') and hasattr(scene.eevee,'taa_render_samples'):scene.eevee.taa_render_samples=32
 folder=BASE/'_build/field_animation_frames';folder.mkdir(parents=True,exist_ok=True);scene.render.filepath=str(folder/'')+'/'
 return folder

def render_test_animation():
 a=api();a.initialize();folder=configure_lowres_animation();scene=bpy.context.scene
 for frame in range(1,121):
  scene.frame_set(frame);a.update_field();scene.render.filepath=str(folder/f'{frame:04d}.png');bpy.ops.render.render(write_still=True)
  if frame%10==0:print('FIELD_ANIMATION_FRAME',frame,flush=True)
 return str(folder)

if __name__=='__main__':
 a=api();a.initialize()
 if '--render-animation' in sys.argv:render_test_animation()
 elif '--render-frame' in sys.argv:
  f=int(sys.argv[sys.argv.index('--render-frame')+1]);bpy.context.scene.frame_set(f);a.update_field();bpy.ops.render.render(write_still=True)
 else:print('FIELD_FX_INITIALIZED',json.dumps(a.get_field_state()))

