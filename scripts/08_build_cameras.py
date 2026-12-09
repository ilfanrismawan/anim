"""Geometry-based framing and six stable camera rigs; no asset parenting changes."""
import bpy,math
from mathutils import Vector,Matrix
from bpy_extras.object_utils import world_to_camera_view

def objects(value):
 if isinstance(value,str):value=bpy.data.collections.get(value) or bpy.data.objects.get(value)
 if isinstance(value,bpy.types.Collection):return [o for o in value.all_objects if o.type in ['MESH','CURVE','FONT','SURFACE','META']]
 if isinstance(value,bpy.types.Object):return [value]
 return list(value)
def evaluated_points(targets):
 dg=bpy.context.evaluated_depsgraph_get();out=[]
 for obj in objects(targets):
  if obj.hide_render or obj.hide_viewport:continue
  if obj.type=='EMPTY':out.append(obj.evaluated_get(dg).matrix_world.translation.copy());continue
  e=obj.evaluated_get(dg)
  if e.type in ['MESH','CURVE','FONT','SURFACE','META']:
   mesh=e.to_mesh()
   if mesh and len(mesh.vertices):
    lo=[min(v.co[k] for v in mesh.vertices) for k in range(3)];hi=[max(v.co[k] for v in mesh.vertices) for k in range(3)];out.extend(e.matrix_world@Vector((x,y,z)) for x in [lo[0],hi[0]] for y in [lo[1],hi[1]] for z in [lo[2],hi[2]])
   e.to_mesh_clear()
 if not out:raise ValueError('No geometry bounds found')
 return out
def bounds_center(points):return Vector([(min(p[k] for p in points)+max(p[k] for p in points))/2 for k in range(3)])
def frame_points(camera,points,margin=1.15,scene=None):
 s=scene or bpy.context.scene;target=bounds_center(points);rot=camera.matrix_world.to_quaternion();right=rot@Vector((1,0,0));up=rot@Vector((0,1,0));back=rot@Vector((0,0,1));local=[Vector(((p-target).dot(right),(p-target).dot(up),(p-target).dot(back))) for p in points];aspect=s.render.resolution_x/s.render.resolution_y
 if camera.data.type=='ORTHO':
  camera.data.ortho_scale=max(max(abs(p.y)*2 for p in local),max(abs(p.x)*2/aspect for p in local))*margin;distance=max(5,camera.data.ortho_scale*2)
 else:
  frame=camera.data.view_frame(scene=s);tx=max(abs(v.x/v.z) for v in frame);ty=max(abs(v.y/v.z) for v in frame);distance=max(p.z+max(abs(p.x)/tx,abs(p.y)/ty)*margin for p in local);distance=max(distance,.2)
 world=camera.matrix_world.copy();world.translation=target+back*distance;camera.matrix_world=world;return {'center':list(target),'distance':distance,'ortho_scale':camera.data.ortho_scale}
def set_camera_target(camera,target):
 camera=bpy.data.objects[camera] if isinstance(camera,str) else camera;target=bpy.data.objects[target] if isinstance(target,str) else target;c=next((c for c in camera.constraints if c.type in ['TRACK_TO','DAMPED_TRACK']),None) or camera.constraints.new('DAMPED_TRACK');c.name='CINEMATIC_StableTarget';c.target=target;c.track_axis='TRACK_NEGATIVE_Z';camera.data.dof.focus_object=target;return target

def frame_object(camera,obj,margin=1.15):
 camera=bpy.data.objects[camera] if isinstance(camera,str) else camera;pts=evaluated_points(obj);center=bounds_center(pts);constraint=next((c for c in camera.constraints if c.type in ['TRACK_TO','DAMPED_TRACK']),None)
 if constraint:
  if not constraint.target or not constraint.target.get('cinematic_owned_target',False):
   target=bpy.data.objects.new(camera.name+'_FramingTarget',None);(bpy.data.collections.get('CINEMATIC_Controls') or bpy.context.scene.collection).objects.link(target);target['cinematic_owned_target']=True;set_camera_target(camera,target);constraint.target=target
  constraint.target.matrix_world=Matrix.Translation(center)
 bpy.context.view_layer.update();return frame_points(camera,pts,margin)
def frame_collection(camera,collection,margin=1.15):return frame_object(camera,collection,margin)
def set_camera_dof(camera,enabled,focus_distance):
 camera=bpy.data.objects[camera] if isinstance(camera,str) else camera;camera['cinematic_dof_override']=bool(enabled);camera['cinematic_focus_override']=max(.001,float(focus_distance));camera.data.dof.use_dof=bool(enabled);camera.data.dof.focus_object=None;camera.data.dof.focus_distance=max(.001,float(focus_distance));return camera.data.dof.focus_distance

def validate_camera_framing(camera,targets,margin=0.):
 camera=bpy.data.objects[camera] if isinstance(camera,str) else camera;pts=evaluated_points(targets);s=bpy.context.scene;p=[world_to_camera_view(s,camera,v) for v in pts];return {'valid':all(v.z>camera.data.clip_start and v.z<camera.data.clip_end and margin<=v.x<=1-margin and margin<=v.y<=1-margin for v in p),'bounds_xy':[[min(v[k] for v in p),max(v[k] for v in p)] for k in [0,1]],'depth_range':[min(v.z for v in p),max(v.z for v in p)]}
def build_cameras(root,cols,w,h):
 out={}
 for mode in ['Hero','Macro','Cutaway','Scientific','Controller','UI']:
  col=cols['CAM_'+mode+'Rig'];rig=bpy.data.objects.new('CAM_'+mode+'_Control',None);col.objects.link(rig);rig.parent=root;rig['clip_start']=.001;rig['clip_end']=h*100;target=bpy.data.objects.new('CAM_'+mode+'_Target',None);col.objects.link(target);target.parent=root;target['cinematic_owned_target']=True;target.empty_display_size=w*.06;d=bpy.data.cameras.new('CAM_'+mode);cam=bpy.data.objects.new(d.name,d);col.objects.link(cam);cam.parent=rig;d.lens=100 if mode=='Macro' else 75 if mode in ['Hero','UI'] else 85;d.sensor_fit='VERTICAL';d.sensor_height=36;d.clip_start=.001;d.clip_end=h*100;d.dof.aperture_fstop=32;set_camera_target(cam,target);out[mode]={'camera':cam.name,'control':rig.name,'target':target.name}
 return out
if __name__=='__main__':print('Framing utilities and build_cameras ready')
