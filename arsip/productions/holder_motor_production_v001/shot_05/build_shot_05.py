import bpy, math, bmesh
from pathlib import Path
from mathutils import Vector, Quaternion
ROOT=Path(__file__).parent
scene=bpy.context.scene
# Remove shot-specific rigs inherited from Shot 04 while preserving reusable phone, mount, and light assets.
for old in list(scene.objects):
 if old.name.startswith(('CAM_SHOT_04','CAM_TARGET_SHOT_04','CAM_SHOT_05','CAM_TARGET_SHOT_05','S05_')):
  bpy.data.objects.remove(old,do_unlink=True)
scene.render.engine='BLENDER_EEVEE'; scene.render.fps=60; scene.render.fps_base=1.0
scene.frame_start=733; scene.frame_end=924
scene['shot_id']='SHOT_05'
scene['shot_description']='Rear three-quarter reveal of the existing camera module through a local cutaway in the phone back; subtle shared holder/phone vibration.'
scene['scientific_caveat']='Existing camera cluster is a visual reference; internal OIS components are not represented or identified in this shot. Cutaway and vibration scale are illustrative.'
backdrop=bpy.data.objects.get('STUDIO_TexturedBackdrop')
if backdrop: backdrop.hide_render=True
rig=bpy.data.objects.get('RIG_MountVibration')
if rig:
 rig['vibration_enabled']=1.0
 rig['vibration_amplitude_m']=0.00055
 rig['vibration_frequency_hz']=2.5
phone=bpy.data.objects['PHONE_Root']; body=bpy.data.objects['Body']; cam_mesh=bpy.data.objects['Cameras']
# Shot-local body copy. Remove only the single back-glass ngon and rebuild its surface with a window around the camera cluster.
body.data=body.data.copy(); body.data.name='SHOT05_Body_CutawayMesh'
back_idx=next(i for i,m in enumerate(body.data.materials) if m and m.name=='Back Glass')
backmat=body.data.materials[back_idx].copy(); backmat.name='SHOT05_Matte_BackGlass'
for node in backmat.node_tree.nodes:
 if node.type=='BSDF_PRINCIPLED':
  node.inputs['Base Color'].default_value=(.055,.065,.075,1); node.inputs['Roughness'].default_value=.28; node.inputs['Metallic'].default_value=.08
body.data.materials[back_idx]=backmat
dg=bpy.context.evaluated_depsgraph_get(); dg.update()
world_verts=[body.matrix_world@v.co for v in body.data.vertices]
outer=(min(v.x for v in world_verts if v.z>0.2015),max(v.x for v in world_verts if v.z>0.2015),min(v.y for v in world_verts if v.z>0.2015),max(v.y for v in world_verts if v.z>0.2015))
camverts=[cam_mesh.matrix_world@v.co for v in cam_mesh.data.vertices]
window=(min(v.x for v in camverts)-.003,max(v.x for v in camverts)+.003,min(v.y for v in camverts)-.003,max(v.y for v in camverts)+.003)
# Keep an inset border to respect the phone's rounded silhouette.
ox0,ox1,oy0,oy1=outer; ox0+=.0025; ox1-=.0025; oy0+=.0025; oy1-=.0025
wx0,wx1,wy0,wy1=window
wx0=max(ox0+.001,wx0); wx1=min(ox1-.001,wx1); wy0=max(oy0+.001,wy0); wy1=min(oy1-.001,wy1)
# The source back is a single ngon. Replace it with four coplanar regions so the only opening is around the camera cluster.
bm=bmesh.new(); bm.from_mesh(body.data)
for f in list(bm.faces):
 if f.material_index==back_idx: bmesh.ops.delete(bm,geom=[f],context='FACES_ONLY')
localmat=body.matrix_world.inverted(); worldz=outer[1]*0+0.20208
patches=[[(ox0,oy0),(wx0,oy0),(wx0,oy1),(ox0,oy1)],[(wx1,oy0),(ox1,oy0),(ox1,oy1),(wx1,oy1)],[(wx0,oy0),(wx1,oy0),(wx1,wy0),(wx0,wy0)],[(wx0,wy1),(wx1,wy1),(wx1,oy1),(wx0,oy1)]]
for patch in patches:
 vs=[bm.verts.new(localmat@Vector((x,y,worldz))) for x,y in patch]
 try:
  face=bm.faces.new(vs); face.material_index=back_idx
 except ValueError: pass
bm.normal_update(); bm.to_mesh(body.data); bm.free(); body.data.update()
# A glossy rear-glass plug covers the opening at first, then contracts to expose the existing Cameras mesh.
center_world=Vector(((wx0+wx1)/2,(wy0+wy1)/2,max(v.z for v in camverts)+.001)); center=phone.matrix_world.inverted()@center_world
# Rounded rectangular local mesh, XY in phone coordinates; its object origin is at the camera-cluster center.
parent_scale=phone.matrix_world.to_scale().x; hx=(wx1-wx0)/2/parent_scale; hy=(wy1-wy0)/2/parent_scale; rad=min(.006/parent_scale,hx*.45,hy*.45); verts=[]
for cx,cy,a0 in ((hx-rad,-hy+rad,-90),(hx-rad,hy-rad,0),(-hx+rad,hy-rad,90),(-hx+rad,-hy+rad,180)):
 for j in range(9):
  a=math.radians(a0+j*90/8); verts.append((cx+rad*math.cos(a),cy+rad*math.sin(a),0))
mesh=bpy.data.meshes.new('SHOT05_CameraWindowCoverMesh'); mesh.from_pydata(verts,[],[list(range(len(verts)))]); mesh.materials.append(backmat)
cover=bpy.data.objects.new('S05_CameraWindowCover',mesh); scene.collection.objects.link(cover); cover.parent=phone; cover.matrix_parent_inverse=__import__('mathutils').Matrix.Identity(4); cover.location=center; cover.scale=(1,1,1)
for f,s in ((733,1.0),(755,1.0),(790,.001),(924,.001)):
 cover.scale=(s,s,1); cover.keyframe_insert(data_path='scale',frame=f)
# Remove obsolete map visuals inherited from Shot 03/04.
for n in list(scene.objects):
 if n.name.startswith(('SHOT03_Map','PHONE_MapRoute')): n.hide_render=True
# Camera target travels from device center to the rear camera cluster. Camera orbits ~20 degrees and pushes in.
target=bpy.data.objects.new('CAM_TARGET_SHOT_05',None); scene.collection.objects.link(target); target.parent=phone; target.matrix_parent_inverse=__import__('mathutils').Matrix.Identity(4); target.empty_display_type='SPHERE'; target.empty_display_size=.004
camdata=bpy.data.cameras.new('CAMDATA_SHOT_05'); cam=bpy.data.objects.new('CAM_SHOT_05',camdata); scene.collection.objects.link(cam); cam.parent=phone; cam.matrix_parent_inverse=__import__('mathutils').Matrix.Identity(4)
camdata.type='PERSP'; camdata.lens=50; camdata.sensor_fit='AUTO'; camdata.dof.use_dof=False; camdata.clip_start=.005; camdata.clip_end=100
cam.parent=None
# World-space camera path; target follows the phone rig so its tiny vibration reads in the frame.
targets={733:Vector((0,.235,.202)),924:Vector(((wx0+wx1)/2,(wy0+wy1)/2,cam_mesh.matrix_world.translation.z))}
for f,pt in targets.items():
 target.location=phone.matrix_world.inverted()@pt; target.keyframe_insert(data_path='location',frame=f)
camera_positions={733:Vector((0,.235,1.002)),924:Vector((targets[924].x+.100,targets[924].y,targets[924].z+.270))}
cam.rotation_mode='QUATERNION'
for f,pt in camera_positions.items():
 cam.location=pt; d=pt-targets[f]; theta=math.atan2(d.x,d.z); cam.rotation_quaternion=Quaternion((0,1,0),theta); cam.keyframe_insert(data_path='location',frame=f); cam.keyframe_insert(data_path='rotation_quaternion',frame=f)
for f,lens in ((733,50),(924,85)):
 camdata.lens=lens; camdata.keyframe_insert(data_path='lens',frame=f)
scene.camera=cam
scene.render.image_settings.file_format='PNG'; scene.render.image_settings.color_mode='RGB'; scene.render.image_settings.color_depth='8'
scene.render.resolution_x=1080; scene.render.resolution_y=1920; scene.render.resolution_percentage=100
if hasattr(scene,'eevee') and hasattr(scene.eevee,'taa_render_samples'): scene.eevee.taa_render_samples=32
frames=ROOT/'full_frames'; frames.mkdir(parents=True,exist_ok=True); scene.render.filepath=str(frames/'S05_')
scene.frame_set(733)
out=ROOT/'shot_05_full_60fps_1080.blend'; bpy.ops.wm.save_as_mainfile(filepath=str(out)); print('SHOT05_SCENE',out,'ENGINE',scene.render.engine,'RANGE',scene.frame_start,scene.frame_end,'OUTER',outer,'WINDOW',window,'CAMERA_MESH_BOUNDS',[(min(v[i] for v in camverts),max(v[i] for v in camverts)) for i in range(3)])
qa=ROOT/'qa'; qa.mkdir(parents=True,exist_ok=True); scene.render.resolution_x=540; scene.render.resolution_y=960; scene.render.resolution_percentage=100
if hasattr(scene,'eevee') and hasattr(scene.eevee,'taa_render_samples'): scene.eevee.taa_render_samples=16
for f in (733,765,790,850,924):
 scene.frame_set(f); scene.render.filepath=str(qa/f'S05_QA_{f:04d}.png'); bpy.ops.render.render(write_still=True); print('QA_STILL',f)







