"""Prepare existing iPhone non-destructively. Run: blender -b --python this_file.py"""
import bpy, json, hashlib, math
from pathlib import Path
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
BASE=Path(__file__).resolve().parents[1]
SOURCE=BASE/'Assets/iphone-14-max-blend/source/iPhone 14 Max.blend'
OUT=BASE/'assets/01_existing_iphone_prepared.blend'
for p in [OUT.parent,BASE/'previews']:p.mkdir(parents=True,exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
source_hash=sha(SOURCE)
bpy.ops.wm.open_mainfile(filepath=str(SOURCE))
scene=bpy.context.scene
original=list(bpy.data.objects)
def mesh_hash(o):
 m=o.data
 return hashlib.sha256(repr(([tuple(v.co) for v in m.vertices],[(tuple(p.vertices),p.material_index) for p in m.polygons],[[tuple(x.uv) for x in l.data] for l in m.uv_layers],[x.name if x else None for x in m.materials])).encode()).hexdigest()
def matdump(m):
 return {'name':m.name,'nodes':[{'name':n.name,'type':n.type,'image':n.image.name if n.type=='TEX_IMAGE' and n.image else None,'inputs':{s.name:str(s.default_value) for s in n.inputs if hasattr(s,'default_value')}} for n in m.node_tree.nodes] if m.node_tree else [],'links':[(l.from_node.name,l.from_socket.name,l.to_node.name,l.to_socket.name) for l in m.node_tree.links] if m.node_tree else []}
materials=[matdump(m) for m in bpy.data.materials]
inventory=[]
for o in original:
 inventory.append({'name':o.name,'type':o.type,'data':o.data.name if o.data else None,'collections':[c.name for c in o.users_collection],'parent':o.parent.name if o.parent else None,'matrix_world':[list(r) for r in o.matrix_world],'matrix_basis':[list(r) for r in o.matrix_basis],'modifiers':[{'name':m.name,'type':m.type} for m in o.modifiers],'mesh_hash':mesh_hash(o) if o.type=='MESH' else None,'vertices':len(o.data.vertices) if o.type=='MESH' else None,'faces':len(o.data.polygons) if o.type=='MESH' else None,'uv_layers':[l.name for l in o.data.uv_layers] if o.type=='MESH' else [],'materials':[m.name if m else None for m in o.data.materials] if o.type=='MESH' else []})
# Discover the display from an image-textured material and broad planar polygon.
candidates=[]
for o in original:
 if o.type!='MESH':continue
 for p in o.data.polygons:
  m=o.data.materials[p.material_index] if o.data.materials else None
  if m and m.node_tree and any(n.type=='TEX_IMAGE' and n.image for n in m.node_tree.nodes):candidates.append((p.area,o,p))
assert candidates,'No image-textured display face found'
_,body,face=max(candidates,key=lambda x:x[0])
verts=[body.matrix_world@body.data.vertices[i].co for i in face.vertices]
normal=(body.matrix_world.to_3x3().inverted().transposed()@face.normal).normalized()
up=Vector((0,1,0));up=(up-normal*up.dot(normal)).normalized();right=up.cross(normal).normalized()
center=sum(verts,Vector())/len(verts)
# Center on the geometry bounds, rather than unevenly sampled rounded perimeter.
B=Matrix((right,up,normal)).transposed();q=[B.transposed()@v for v in verts]
lo=Vector([min(v[i] for v in q) for i in range(3)]);hi=Vector([max(v[i] for v in q) for i in range(3)])
center=B@((lo+hi)/2);frame=B.to_4x4();frame.translation=center
normalize=frame.inverted();local=[normalize@v for v in verts]
w=hi.x-lo.x;h=hi.y-lo.y
ref=bpy.data.collections.new('TOUCHSCREEN_Reference');scene.collection.children.link(ref)
def empty(name,loc=(0,0,0),parent=None,style='PLAIN_AXES'):
 o=bpy.data.objects.new(name,None);ref.objects.link(o);o.empty_display_type=style;o.empty_display_size=w*.06;o.parent=parent;o.location=loc;return o
root=empty('PHONE_AnimationRoot');bridge=empty('PHONE_SourceOrientation',parent=root);bridge.matrix_basis=normalize
for o in original:
 if not o.parent:o.parent=bridge # original local transforms and original hierarchy retained
screen=empty('SCREEN_Center',parent=root)
corners={}
for name,x,y in [('TopLeft',-1,1),('TopRight',1,1),('BottomLeft',-1,-1),('BottomRight',1,-1)]:
 target=Vector((x*w/2,y*h/2,0));v=min(local,key=lambda v:(v-target).length_squared)
 corners[name]=list(v);empty('SCREEN_'+name,v,root)
n=empty('SCREEN_Normal',parent=root,style='SINGLE_ARROW');n['direction_local']=[0.,0.,1.]
empty('SCREEN_TouchTarget',parent=root)
for name,purpose in [('FINGER_InteractionReference','Future finger: approach along -Z, contact at SCREEN_TouchTarget'),('SCREEN_EducationalAssemblyReference','Independent cutaway frame; no layer geometry created. Source display and body share mesh.'),('SENSOR_VisualizationReference','Future capacitive sensor visualization in XY; no grid created'),('FIELD_VisualizationReference','Future electric field visualization in outward +Z half-space')]:
 o=empty(name,parent=screen);o['purpose']=purpose
screen['width']=w;screen['height']=h;screen['source_object']=body.name;screen['source_polygon_index']=face.index
screen['corner_definition']='Actual rounded perimeter vertices nearest bounding rectangle corners; not fictitious rectangle corners'
# Preserve original images and make the working file self-contained.
images=[]
for im in bpy.data.images:
 if im.source=='FILE':
  path=Path(bpy.path.abspath(im.filepath));images.append({'name':im.name,'source_path':str(path),'exists':path.exists(),'packed_before':bool(im.packed_file)})
  if not im.packed_file:
   assert path.exists(),f'Missing texture {path}'
   im.pack()
# Preview setup uses only new camera/light data.
studio=bpy.data.collections.new('TOUCHSCREEN_Preview');scene.collection.children.link(studio)
def aim(o,t):
 back=(o.location-Vector(t)).normalized(); r=Vector((0,1,0)).cross(back).normalized(); u=back.cross(r); o.rotation_euler=Matrix((r,u,back)).transposed().to_euler()
def camera(name,pos,target,scale):
 d=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,d);studio.objects.link(o);o.location=pos;aim(o,target);d.type='ORTHO';d.ortho_scale=scale;d.clip_start=.001;d.clip_end=h*100;return o
cams=[camera('PREVIEW_Front',(0,0,h*2),(0,0,0),h*1.18),camera('PREVIEW_ThreeQuarter',(h*.8,h*.30,h*1.5),(0,0,-.05),h*1.25),camera('PREVIEW_ScreenMacro',(0,h*.12,w),(0,h*.12,0),w*.65)]
for name,pos,power,size in [('Key',(-w,h*.4,h),1100,h),('Fill',(w,-h*.3,h*.7),650,h*.8),('Rim',(0,h,h*.25),850,w)]:
 d=bpy.data.lights.new('PREVIEW_'+name,'AREA');o=bpy.data.objects.new(d.name,d);studio.objects.link(o);o.location=pos;aim(o,(0,0,0));d.energy=power;d.shape='DISK';d.size=size
world=bpy.data.worlds.new('TOUCHSCREEN_PreviewWorld');world.use_nodes=True;world.node_tree.nodes.get('Background').inputs[0].default_value=(.11,.13,.18,1);world.node_tree.nodes.get('Background').inputs[1].default_value=.5;scene.world=world
try:scene.render.engine='CYCLES_INVALID_PROBE'
except TypeError as e:
 import re
 engines=re.findall(r"'([^']+)'",str(e));eevee=next(x for x in engines if 'EEVEE' in x);scene.render.engine=eevee
scene.render.resolution_x=800;scene.render.resolution_y=1000;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.film_transparent=False
bpy.context.view_layer.update()
# Bounds use normalized world mesh vertices.
points=[o.matrix_world@v.co for o in original if o.type=='MESH' for v in o.data.vertices]
pmin=[min(v[i] for v in points) for i in range(3)];pmax=[max(v[i] for v in points) for i in range(3)]
bvh=BVHTree.FromPolygons(local,[list(range(len(local)))],all_triangles=False)
checks={name:bvh.find_nearest(Vector(p))[3] for name,p in corners.items()}
assert all(d is not None and d<1e-5 for d in checks.values())
assert all(mesh_hash(bpy.data.objects[x['name']])==x['mesh_hash'] for x in inventory if x['mesh_hash'])
assert materials==[matdump(m) for m in bpy.data.materials]
scene.camera=cams[0]
bpy.ops.wm.save_as_mainfile(filepath=str(OUT))
manifest={'source':{'path':str(SOURCE),'sha256_before':source_hash,'sha256_after':sha(SOURCE),'unmodified':source_hash==sha(SOURCE),'blender_version':bpy.app.version_string},'units':{'system':scene.unit_settings.system,'scale_length':scene.unit_settings.scale_length,'interpretation':'Uncalibrated source Blender units, preserved. No claim of real iPhone dimensions.'},'phone_dimensions':{'width':pmax[0]-pmin[0],'height':pmax[1]-pmin[1],'depth_including_camera_bump':pmax[2]-pmin[2],'bounds_min':pmin,'bounds_max':pmax},'screen_dimensions':{'width':w,'height':h,'thickness':0,'definition':'Image-textured display polygon bounds; rounded corners'},'coordinate_orientation':{'local_X':'screen right','local_Y':'screen top','local_Z':'outward normal','source_outward_normal':list(normal),'source_screen_center':list(center),'source_to_normalized':[list(r) for r in normalize]},'screen_corners':corners,'screen_geometry':{'object':body.name,'material':body.data.materials[face.material_index].name,'polygon_index':face.index,'polygon_vertex_indices':list(face.vertices),'separate_glass':False,'body_and_display_share_mesh':True,'cutaway_suitability':'No internal layers; independent educational assembly reference prepared as Empty only.'},'original_inventory':inventory,'material_dependencies':materials,'image_dependencies':images,'objects':list(bpy.data.objects.keys()),'collections':[{'name':c.name,'objects':[o.name for o in c.objects]} for c in bpy.data.collections],'attachment_points':{o.name:{'parent':o.parent.name if o.parent else None,'matrix_local':[list(r) for r in o.matrix_local],'matrix_world':[list(r) for r in o.matrix_world]} for o in ref.objects},'validation':{'mesh_uv_material_slot_hashes_unchanged':True,'material_nodes_links_inputs_unchanged':True,'corners_surface_distance':checks,'center_surface_distance':bvh.find_nearest(Vector((0,0,0)))[3],'all_file_images_available_or_packed':True},'preview_engine':scene.render.engine,'outputs':[str(OUT),'scripts/01_prepare_existing_iphone.py','previews/01_front.png','previews/01_angle.png','previews/01_screen_macro.png']}
(BASE/'asset_manifest.json').write_text(json.dumps(manifest,indent=2))
for cam,name in zip(cams,['01_front','01_angle','01_screen_macro']):
 scene.camera=cam;scene.render.filepath=str(BASE/'previews'/f'{name}.png');bpy.ops.render.render(write_still=True)
print('PREPARATION_COMPLETE',json.dumps(manifest['phone_dimensions']))

