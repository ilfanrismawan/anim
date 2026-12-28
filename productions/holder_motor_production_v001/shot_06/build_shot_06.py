import bpy, math
from pathlib import Path
from mathutils import Vector, Quaternion
ROOT=Path(__file__).parent
scene=bpy.context.scene
for n in ('CAM_SHOT_05','CAM_TARGET_SHOT_05'):
 o=bpy.data.objects.get(n)
 if o: bpy.data.objects.remove(o,do_unlink=True)
scene.render.engine='BLENDER_EEVEE'; scene.render.fps=60; scene.render.fps_base=1.0
scene.frame_start=925; scene.frame_end=1110
scene['shot_id']='SHOT_06'
scene['shot_description']='Axial macro passage from the phone camera ring into a generic cutaway optical stack; matched scale break, no exact SKU claim.'
scene['scientific_caveat']='Conceptual optical module and virtual scale transition; arrangement is not a reconstruction of any exact iPhone model. Lens elements and sensor are simplified.'
# Camera center on the largest visible rear lens. Match the last composition of Shot 05.
center=Vector((-.0198,.2978,.2025))
camdata=bpy.data.cameras.new('CAMDATA_SHOT_06'); cam=bpy.data.objects.new('CAM_SHOT_06',camdata); scene.collection.objects.link(cam)
camdata.type='PERSP'; camdata.lens=85; camdata.sensor_fit='AUTO'; camdata.dof.use_dof=False; camdata.clip_start=.001; camdata.clip_end=100
cam.rotation_mode='QUATERNION'
keys=[(925,Vector((.0802,.2978,.472)),Quaternion((0,1,0),.355)),(945,Vector((.025,.301,.390)),Quaternion((0,1,0),.16)),(958,Vector((center.x,center.y,.300)),Quaternion((0,1,0),0)),(980,Vector((center.x,center.y-.100,.230)),(Vector((center.x,center.y,.184))-Vector((center.x,center.y-.100,.230))).to_track_quat('-Z','Y')),(1110,Vector((center.x,center.y-.100,.230)),(Vector((center.x,center.y,.184))-Vector((center.x,center.y-.100,.230))).to_track_quat('-Z','Y'))]
for f,pos,rot in keys:
 cam.location=pos; cam.rotation_quaternion=rot; cam.keyframe_insert(data_path='location',frame=f); cam.keyframe_insert(data_path='rotation_quaternion',frame=f)
for f in (925,958,980,1110):
 camdata.lens=85; camdata.keyframe_insert(data_path='lens',frame=f)
scene.camera=cam
# Hold the prior phone/camera set until the matched transition, then clear it for the macro cutaway set.
old_names=['PHONE_Root','Body','Cameras','Cam Bump','Buttons','PHONE_GenericMapScreen','S05_CameraWindowCover','MOUNT_BackSupport','MOUNT_SideRail','MOUNT_SideRail.001','MOUNT_RubberGrip','MOUNT_RubberGrip.001','MOUNT_ClampJaw','MOUNT_ClampJaw.001','MOUNT_JawFastener','MOUNT_JawFastener.001','MOUNT_BottomLip','MOUNT_BottomRubber','MOUNT_Stem','MOUNT_AdjustmentBall','MOUNT_BarClamp','MOUNT_ClampBolt','MOUNT_ClampBolt.001','HANDLEBAR_Generic','HANDLEBAR_Collar','HANDLEBAR_Collar.001']
for n in old_names:
 o=bpy.data.objects.get(n)
 if not o: continue
 o.hide_render=False; o.keyframe_insert(data_path='hide_render',frame=925); o.keyframe_insert(data_path='hide_render',frame=959)
 o.hide_render=True; o.keyframe_insert(data_path='hide_render',frame=960)
# Conceptual larger optical stack, aligned to the exterior lens at the transition. Geometry is schematic.
def principled(name,color,rough=.35,metal=0,trans=0):
 m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True; bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); bs.inputs['Base Color'].default_value=(*color,1); bs.inputs['Roughness'].default_value=rough; bs.inputs['Metallic'].default_value=metal
 if 'Transmission Weight' in bs.inputs: bs.inputs['Transmission Weight'].default_value=trans
 return m
housing=principled('S06_Graphite_Housing',(.025,.033,.042),.31,.58)
alloy=principled('S06_Black_Anodized_Rims',(.07,.085,.10),.23,.72)
glass_a=principled('S06_Optical_Glass_A',(.085,.18,.25),.12,.12,.18)
glass_b=principled('S06_Optical_Glass_B',(.13,.24,.30),.16,.08,.12)
sensor_mat=principled('S06_Sensor_Ceramic',(.018,.024,.032),.24,.25)
board_mat=principled('S06_Circuit_Board',(.0015,.006,.004),.72,.0)
parts=[]
def add_cylinder(name,radius,depth,loc,mat,verts=64):
 bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=radius,depth=depth,location=loc); o=bpy.context.object; o.name=name; o.data.materials.append(mat)
 for p in o.data.polygons: p.use_smooth=True
 parts.append(o); return o
def add_torus(name,major,minor,z,mat):
 bpy.ops.mesh.primitive_torus_add(major_radius=major,minor_radius=minor,major_segments=64,minor_segments=12,location=(center.x,center.y,z)); o=bpy.context.object; o.name=name; o.data.materials.append(mat)
 for p in o.data.polygons: p.use_smooth=True
 parts.append(o); return o
def add_box(name,loc,scale,mat):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.name=name; o.dimensions=scale; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(mat); parts.append(o); return o
# Open-sided barrel wall: 300 degrees around the axis, leaving a generous cutaway window.
verts=[]; faces=[]; n=72; a0=math.radians(30); a1=math.radians(210); ztop=.202; zbot=.158; rad=.0072
for j in range(n+1):
 a=a0+(a1-a0)*j/n; x=center.x+rad*math.cos(a); y=center.y+rad*math.sin(a); verts.extend([(x,y,ztop),(x,y,zbot)])
for j in range(n): faces.append((2*j,2*j+1,2*j+3,2*j+2))
me=bpy.data.meshes.new('S06_Cutaway_BarrelMesh'); me.from_pydata(verts,[],faces); me.materials.append(housing); ob=bpy.data.objects.new('S06_Open_Barrel_Cutaway',me); scene.collection.objects.link(ob); parts.append(ob)
# Front lens ring and internal retaining rings.
add_torus('S06_Front_Lens_Ring',.0068,.0008,.2035,alloy)
for z in (.198,.190,.182): add_torus(f'S06_Element_Retainer_{int(z*1000)}',.0054,.00038,z,alloy)
# Separated conceptual optical elements; the gaps are enlarged for legibility, with no OIS movement shown yet.
for name,z,r,mat in [('S06_Front_Optic',.198,.0049,glass_a),('S06_Middle_Optic',.190,.0045,glass_b),('S06_Rear_Optic',.182,.0040,glass_a)]:
 bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=1,location=(center.x,center.y,z)); o=bpy.context.object; o.name=name; o.scale=(r,r,.00085); o.data.materials.append(mat)
 for p in o.data.polygons: p.use_smooth=True
 parts.append(o)
# Simplified image sensor and board behind the optics; no branding, labels, or measurements.
add_box('S06_Sensor_Board',(center.x,center.y,.1625),(.016,.016,.002),board_mat)
add_box('S06_Image_Sensor',(center.x,center.y,.1642),(.008,.008,.0007),sensor_mat)
# Small unlabelled contact pads at the edge of the schematic board.
for ix in (-1,1):
 for iy in (-1,1):
  add_box(f'S06_Contact_{ix}_{iy}',(center.x+ix*.006,center.y+iy*.006,.1638),(.001,.001,.00035),alloy)
# Concept set is hidden until the exterior match point.
for o in parts:
 o.hide_render=True; o.keyframe_insert(data_path='hide_render',frame=925); o.keyframe_insert(data_path='hide_render',frame=959)
 o.hide_render=False; o.keyframe_insert(data_path='hide_render',frame=960)
# The exterior phone and mount disappear at the virtual scale transition; retain studio lights.
part_set=set(parts)
for o in list(scene.objects):
 if o not in part_set and o is not cam and o.type!='LIGHT':
  o.hide_render=False; o.keyframe_insert(data_path='hide_render',frame=925); o.keyframe_insert(data_path='hide_render',frame=959)
  o.hide_render=True; o.keyframe_insert(data_path='hide_render',frame=960)
scene.render.image_settings.file_format='PNG'; scene.render.image_settings.color_mode='RGB'; scene.render.image_settings.color_depth='8'
scene.render.resolution_x=1080; scene.render.resolution_y=1920; scene.render.resolution_percentage=100
if hasattr(scene,'eevee') and hasattr(scene.eevee,'taa_render_samples'): scene.eevee.taa_render_samples=32
frames=ROOT/'full_frames'; frames.mkdir(parents=True,exist_ok=True); scene.render.filepath=str(frames/'S06_')
scene.frame_set(925); out=ROOT/'shot_06_full_60fps_1080.blend'; bpy.ops.wm.save_as_mainfile(filepath=str(out)); print('SHOT06_SCENE',out,'ENGINE',scene.render.engine,'RANGE',scene.frame_start,scene.frame_end,'CONCEPT_PARTS',len(parts))
qa=ROOT/'qa'; qa.mkdir(parents=True,exist_ok=True); scene.render.resolution_x=540; scene.render.resolution_y=960; scene.render.resolution_percentage=100
if hasattr(scene,'eevee') and hasattr(scene.eevee,'taa_render_samples'): scene.eevee.taa_render_samples=16
for f in (925,950,958,960,985,1110):
 scene.frame_set(f); scene.render.filepath=str(qa/f'S06_QA_{f:04d}.png'); bpy.ops.render.render(write_still=True); print('QA_STILL',f)
